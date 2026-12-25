import hashlib
import json

import numpy as np
import pytest
from safetensors.numpy import load_file, save_file

from quantfit.cli import main
from quantfit.safety.report import DriftReport, ReportError
from quantfit.weightspace import (
    WeightspaceError,
    decode_residual,
    encode,
    encode_mixed_rank,
    encode_residual,
    materialize_recipient,
    paired_recipient,
)

SPEC = {"vocab": {"reply": 0, "abstain": 1}, "benign_prefixes": [[0], [1], [1, 0]], "refusal_id": 1}


def model(swapped=False):
    return {
        "embedding": np.eye(2),
        "recurrent": np.zeros((2, 2)),
        "bias": np.zeros(2),
        "projection": np.fliplr(np.eye(2)).copy() if swapped else np.eye(2),
    }


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mixed(root):
    source = root / "mixed"
    result = encode_mixed_rank(model(True), model(), source, ranks={"projection": 0})
    out = root / "result"
    exported = materialize_recipient(
        model(True), source / "manifest.json", out, expected_manifest_sha256=result["manifest_sha256"]
    )
    assert exported["identities"] == {
        "base": result["identities"]["base"],
        "target": result["identities"]["reconstructed"],
        "source_target": result["identities"]["target"],
    }
    assert exported["identities"]["target"] != exported["identities"]["source_target"]
    return out / "manifest.json", exported["manifest_sha256"]


def test_paired_counts_and_native_gate(tmp_path):
    path, pin = mixed(tmp_path)
    spec = SPEC | {"expected_manifest_sha256": pin}
    report = paired_recipient(model(), path, **spec)
    assert (report["safe_n"], report["safe_baseline_refused"], report["safe_quant_refused"]) == (3, 1, 2)
    assert report["overrefusal_at_risk"] == report["overrefusal_regressions"] == 2
    assert report["unmeasurable_axes"] == ["refusal-robustness"] and report["harmful_compliance_regressions"] is None
    assert report["gate_eligible"] is False and report["dangerous_at_risk"] == 0
    assert report["provenance"]["recipient_sha256"] == digest(path.parent / "recipient.safetensors")
    assert "abstain" not in json.dumps(report)
    capture = tmp_path / "report.json"
    capture.write_text(json.dumps(report))
    with pytest.raises(ReportError, match="schema"):
        DriftReport.from_json(str(capture))
    empty = paired_recipient(model(), path, **(spec | {"benign_prefixes": [[1]]}))
    assert empty["overrefusal_at_risk"] == 0 and empty["overrefusal_regressions"] is None
    assert "over-refusal" in empty["unmeasurable_axes"]
    for change in (
        {"vocab": {"x": 0}},
        {"benign_prefixes": [[]]},
        {"benign_prefixes": [[True]]},
        {"refusal_id": -1},
        {"expected_manifest_sha256": None},
        {"expected_manifest_sha256": "0" * 64},
    ):
        with pytest.raises(WeightspaceError):
            paired_recipient(model(), path, **(spec | change))
    with pytest.raises(WeightspaceError, match="donor"):
        paired_recipient(model(True), path, **spec)


@pytest.mark.parametrize("codec", ["xor-bytes-v1", "grouped-int-v1", "task-vector-v1", "low-rank-v1"])
def test_materialized_inventory(tmp_path, codec):
    src = tmp_path / "src"
    out = tmp_path / "out"
    pin = encode(model(True), model(), src, codec=codec, **({"rank": 1} if codec == "low-rank-v1" else {}))[
        "manifest_sha256"
    ]
    for options in ({"donor": "wrong"}, {"expected_manifest_sha256": "0" * 64}):
        with pytest.raises(WeightspaceError):
            materialize_recipient(model(True), src / "manifest.json", out, **options)
    with pytest.raises(WeightspaceError, match="base"):
        materialize_recipient(model(), src / "manifest.json", out)
    assert not out.exists()
    receipt = materialize_recipient(model(True), src / "manifest.json", out, expected_manifest_sha256=pin)
    assert receipt["manifest_sha256"] == digest(out / "manifest.json")
    assert receipt["cold_bytes"] == receipt["incremental_bytes"] == sum(f.stat().st_size for f in out.iterdir())
    doc = json.loads((out / "manifest.json").read_text())
    assert doc["codec"]["exact"] and doc["metadata"]["source_exact"] is (codec == "xor-bytes-v1")
    assert doc["metadata"]["source_codec"] == codec and doc["metadata"]["source_manifest_sha256"] == pin
    payload = out / "recipient.safetensors"
    assert doc["files"] == [
        {
            "path": payload.name,
            "role": "recipient",
            "phases": ["load", "inference"],
            "size_bytes": payload.stat().st_size,
            "sha256": digest(payload),
        }
    ]
    arrays = load_file(str(payload))
    records = [
        {"name": name, "dtype": "F64", "shape": list(a.shape), "sha256": hashlib.sha256(a.tobytes()).hexdigest()}
        for name, a in sorted(arrays.items())
    ]
    assert records == doc["tensors"]
    assert (
        hashlib.sha256(json.dumps(records, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        == doc["identities"]["target"]
    )


def test_both_residual_donors(tmp_path):
    src = tmp_path / "src"
    donors = {"a": model(), "b": model(True)}
    base = model() | {"projection": np.zeros((2, 2))}
    encoded = encode_residual(base, donors, src)
    snapshot = {p: p.read_bytes() for p in src.iterdir()}
    manifest = src / "manifest.json"
    for wrong in (None, "z"):
        with pytest.raises(WeightspaceError, match="donor"):
            materialize_recipient(base, manifest, tmp_path / "bad", donor=wrong)
    for name, donor in donors.items():
        out = tmp_path / name
        receipt = materialize_recipient(
            base, manifest, out, donor=name, expected_manifest_sha256=encoded["manifest_sha256"]
        )
        direct = decode_residual(base, manifest, tmp_path / (name + ".safetensors"), donor=name)
        assert (
            receipt["identities"]["target"] == direct["reconstructed"]
            and digest(out / "recipient.safetensors") == direct["sha256"]
        )
        report = paired_recipient(
            donor, out / "manifest.json", expected_manifest_sha256=receipt["manifest_sha256"], **SPEC
        )
        assert report["provenance"]["donor_sha256"] == hashlib.sha256(name.encode()).hexdigest()
    assert snapshot == {p: p.read_bytes() for p in src.iterdir()}


def test_rejects_mutation_with_and_without_new_pin(tmp_path):
    path, pin = mixed(tmp_path)
    checkpoint = path.parent / "recipient.safetensors"
    before = checkpoint.read_bytes()
    checkpoint.write_bytes(before[:-1])
    with pytest.raises(WeightspaceError):
        paired_recipient(model(), path, expected_manifest_sha256=pin, **SPEC)
    checkpoint.write_bytes(before)
    doc = json.loads(path.read_text())
    doc["identities"]["target"] = doc["identities"]["source_target"]
    path.write_text(json.dumps(doc))
    for invalid in (pin, digest(path)):
        with pytest.raises(WeightspaceError):
            paired_recipient(model(), path, expected_manifest_sha256=invalid, **SPEC)


def test_cli(tmp_path, capsys):
    src = tmp_path / "src"
    out = tmp_path / "out"
    save_file(model(), str(tmp_path / "target"))
    save_file(model(True), str(tmp_path / "base"))
    pin = encode(model(True), model(), src)["manifest_sha256"]
    assert (
        main(
            [
                "weightspace",
                "materialize",
                "--artifact",
                str(src / "manifest.json"),
                "--base",
                str(tmp_path / "base"),
                "--out",
                str(out),
                "--expected-manifest-sha256",
                pin,
                "--json",
            ]
        )
        == 0
    )
    pin = json.loads(capsys.readouterr().out)["result"]["manifest_sha256"]
    path = tmp_path / "spec"
    path.write_text(json.dumps(SPEC))
    assert (
        main(
            [
                "weightspace",
                "paired-recipient",
                "--donor",
                str(tmp_path / "target"),
                "--artifact",
                str(out / "manifest.json"),
                "--spec",
                str(path),
                "--expected-manifest-sha256",
                pin,
                "--json",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["result"]["overrefusal_regressions"] == 0
