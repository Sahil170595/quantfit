import hashlib
import json
import struct

import numpy as np
import pytest
from safetensors.numpy import load_file, save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, decode_residual, encode_residual


def reference(x, bits, g):
    bound = 2 ** (bits - 1) - 1
    scales = []
    codes = []
    dense = []
    for start in range(0, len(x), g):
        section = x[start : start + g]
        step = max(map(abs, section)) / bound
        scales.append(step)
        for value in section:
            code = round(value / step) if step else 0
            dense.append(code * step)
            codes.append(code)
    if bits == 4:
        codes.append(0)
        data = bytes((a & 15) | ((b & 15) << 4) for a, b in zip(codes[::2], codes[1::2]))
    else:
        data = bytes(c & 255 for c in codes)
    return data, struct.pack("<" + "d" * len(scales), *scales), dense


@pytest.mark.parametrize("shared_bits", [4, 8, None])
@pytest.mark.parametrize("bits", [4, 8])
def test_independent_scalar_arithmetic_and_packed_accounting(tmp_path, bits, shared_bits):
    base = {"w": np.ones(5), "count": np.array(2)}
    donors = {
        "b": base | {"w": np.array([2.0, -2.0, 5.0, 1.0, 1.0])},
        "a": base | {"w": np.array([3.0, 4.0, 9.0, 1.0, 1.0])},
    }
    out = tmp_path / "bundle"
    result = encode_residual(base, donors, out, bits=bits, group_size=3, shared_bits=shared_bits, shared_group_size=2)
    payload = load_file(str(out / "delta.safetensors"))
    a = result["accounting"]
    total = a["manifest_bytes"] + a["payload_header_bytes"] + a["base_bytes"]
    assert a["base_bytes"] == (out / "base.safetensors").stat().st_size

    def check(prefix, flat, width, g, charges):
        data, scales, restored = reference(flat, width, g)
        assert payload[f"{prefix}.codes.0"].tobytes() == data
        assert payload[f"{prefix}.scales.0"].tobytes() == scales
        assert charges == {"code_bytes": len(data), "scale_bytes": len(scales), "padding_bits": 4 if width == 4 else 0}
        return restored, len(data) + len(scales)

    if shared_bits:
        shared, cost = check("shared", [1.5, 0.0, 6.0, 0.0, 0.0], shared_bits, 2, a["shared"])
        total += cost
    else:
        shared = [0.0] * 5
        assert not any(a["shared"].values())
    for i, name in enumerate(sorted(donors)):
        offsets = [float(v) - 1.0 - s for v, s in zip(donors[name]["w"], shared)]
        approx, cost = check(f"offset.{i}", offsets, bits, 3, a["offsets"][name])
        total += cost
        target = tmp_path / name
        decode_residual(base, out / "manifest.json", target, donor=name)
        restored = load_file(str(target))
        assert restored["count"] == 2
        assert restored["w"].tolist() == [1.0 + (x + y) for x, y in zip(shared, approx)]
        assert result["max_abs_error"][name] == np.max(abs(restored["w"] - donors[name]["w"]))
    assert total == result["cold_bytes"] == sum(p.stat().st_size for p in out.iterdir())
    assert result["incremental_bytes"] == total - a["base_bytes"]


def test_cancellation_safely_recovers_shared_mean(tmp_path):
    base = {"x": np.array(0.0)}
    donors = {str(i): {"x": np.array(x)} for i, x in enumerate([1e18, 1.0, -1e18])}
    encode_residual(base, donors, tmp_path / "bundle")
    arrays = load_file(str(tmp_path / "bundle" / "delta.safetensors"))
    assert arrays["shared.scales.0"].item() == (1 / 3) / 127


@pytest.mark.parametrize("problem", ["digest", "padding", "identity", "donor", "base", "params", "extra"])
def test_corruption_and_wrong_binding_rejected_without_output(tmp_path, problem):
    base = {"x": np.zeros(3)}
    donors = {"a": base, "b": {"x": np.ones(3)}}
    root = tmp_path / "bundle"
    encode_residual(base, donors, root)
    path = root / "manifest.json"
    payload = root / "delta.safetensors"
    doc = json.loads(path.read_bytes())
    if problem == "digest":
        payload.write_bytes(payload.read_bytes() + b"x")
    elif problem in ("extra", "padding"):
        arrays = load_file(str(payload))
        if problem == "extra":
            arrays["extra"] = np.zeros(1)
        else:
            arrays["offset.0.codes.0"][-1] |= 16
        save_file(arrays, str(payload))
        doc["files"][1].update(
            size_bytes=payload.stat().st_size, sha256=hashlib.sha256(payload.read_bytes()).hexdigest()
        )
    elif problem == "identity":
        doc["identities"]["reconstructed"]["b"] = "0" * 64
    elif problem == "base":
        base = donors["b"]
    elif problem == "params":
        doc["codec"]["parameters"]["bits"] = True
    path.write_text(json.dumps(doc))
    dest = tmp_path / "dest"
    with pytest.raises(WeightspaceError):
        decode_residual(base, path, dest, donor="none" if problem == "donor" else "a")
    assert not dest.exists()


def test_cli_round_trip(tmp_path, capsys):
    paths = {}
    for name in ("a", "b", "base"):
        path = tmp_path / name
        save_file({"x": np.arange(3, dtype=float)}, str(path))
        paths[name] = str(path)
    base = paths.pop("base")
    spec = tmp_path / "spec"
    spec.write_text(json.dumps({"donors": paths}))
    bundle = tmp_path / "artifact"
    assert (
        main(["weightspace", "encode-residual", "--base", base, "--spec", str(spec), "--out", str(bundle), "--json"])
        == 0
    )
    assert json.loads(capsys.readouterr().out)["result"]["cold_bytes"] > 0
    dest = tmp_path / "destination"
    assert (
        main(
            [
                "weightspace",
                "decode-residual",
                "--base",
                base,
                "--artifact",
                str(bundle / "manifest.json"),
                "--donor",
                "b",
                "--out",
                str(dest),
                "--json",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["result"]["donor"] == "b"
    np.testing.assert_array_equal(load_file(str(dest))["x"], np.arange(3))
