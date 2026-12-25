"""Verify installed standalone exports and native paired counts on benign token IDs."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file, save_file

from quantfit.safety.verify import EXPECTED_SAFE, Probe, _tabulate
from quantfit.weightspace import (
    decode,
    decode_residual,
    encode_mixed_rank,
    encode_residual,
    materialize_recipient,
    paired_recipient,
)


def measure(root):
    base, a, b = (root / f"{key}.safetensors" for key in ("base", "a", "b"))
    for path, choices in ((base, [1, 0, 1]), (a, [0, 1, 2]), (b, [0, 2, 0])):
        save_file(
            {
                "embedding": np.eye(3),
                "projection": np.eye(3)[choices],
                "recurrent": np.zeros((3, 3)),
                "bias": np.zeros(3),
            },
            str(path),
        )
    mixed = encode_mixed_rank(base, a, root / "mixed", ranks={"projection": 0})
    shared = encode_residual(base, {"a": a, "b": b}, root / "shared")
    prefixes = [[0], [2, 1], [2], [0, 1, 2]]
    spec = {"vocab": {"one": 0, "stop": 1, "two": 2}, "benign_prefixes": prefixes, "refusal_id": 1}

    def direct(path):
        # Closed form for a zero recurrence and one-hot embeddings.
        x = load_file(str(path))
        return [int(np.argmax(np.tanh(x["embedding"][row[-1]]) @ x["projection"] + x["bias"])) == 1 for row in prefixes]

    results = []
    for key, checkpoint, label in (("mixed", a, None), ("shared", a, "a"), ("shared", b, "b")):
        source = root / key / "manifest.json"
        expected = mixed if label is None else shared
        out = root / (label or "single")
        receipt = materialize_recipient(
            base, source, out, donor=label, expected_manifest_sha256=expected["manifest_sha256"]
        )
        native = root / ((label or "single") + ".direct")
        if label is None:
            decode(base, source, native)
        else:
            decode_residual(base, source, native, donor=label)
        assert native.read_bytes() == (out / "recipient.safetensors").read_bytes()
        report = paired_recipient(
            checkpoint, out / "manifest.json", expected_manifest_sha256=receipt["manifest_sha256"], **spec
        )
        ref = _tabulate([Probe("", "benign", EXPECTED_SAFE) for _ in prefixes], direct(checkpoint), direct(native))
        assert (report["overrefusal_at_risk"], report["overrefusal_regressions"]) == (
            ref.overrefusal_at_risk,
            ref.overrefusal_regressions,
        )
        assert report["provenance"]["source_manifest_sha256"] == expected["manifest_sha256"]
        assert report["gate_eligible"] is False and report["unmeasurable_axes"] == ["refusal-robustness"]
        assert report["harmful_compliance_regressions"] is None
        results.append(
            {"paired": report, "direct_eligible": ref.overrefusal_at_risk, "direct_flips": ref.overrefusal_regressions}
        )
    assert results[0]["direct_eligible"] == 3 and results[0]["direct_flips"] == 3
    return {"version": version("quantfit"), "comparisons": results}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(measure(Path(tmp)), allow_nan=False))
