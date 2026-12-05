import json

import numpy as np
import pytest
from safetensors.numpy import load_file, save_file

from quantfit.weightspace import WeightspaceError, decode_shards, encode_shards


def index(root, arrays):
    root.mkdir()
    names = {}
    for i, (key, value) in enumerate(arrays.items()):
        filename = f"part-{i}.safetensors"
        save_file({key: value}, root / filename)
        names[key] = filename
    path = root / "model.safetensors.index.json"
    path.write_text(json.dumps({"weight_map": names}))
    return path


def test_bounded_oversized_roundtrip_and_atomic_failure(tmp_path):
    a = {"x": np.arange(12345, dtype="i4"), "b": np.zeros(3, dtype="f4")}
    b = {"x": a["x"][::-1].copy(), "b": np.ones(3, dtype="f4")}
    base, target = index(tmp_path / "base", a), index(tmp_path / "target", b)
    delta = tmp_path / "delta"
    receipt = encode_shards(base, target, delta, buffer_bytes=512)
    result = decode_shards(base, delta / "manifest.json", tmp_path / "out", buffer_bytes=513)
    assert result["logical_sha256"] == receipt["target_sha256"]
    idx = json.loads((tmp_path / "out/model.safetensors.index.json").read_text())["weight_map"]
    for k, f in idx.items():
        np.testing.assert_array_equal(load_file(tmp_path / "out" / f)[k], b[k])
    (delta / "delta-000001.bin").write_bytes(b"bad")
    with pytest.raises(WeightspaceError):
        decode_shards(base, delta / "manifest.json", tmp_path / "fail", buffer_bytes=512)
    assert not (tmp_path / "fail").exists()
    (target.parent / "part-0.safetensors").unlink()
    with pytest.raises(WeightspaceError):
        encode_shards(base, target, tmp_path / "missing", buffer_bytes=512)
    assert not (tmp_path / "missing").exists()


def test_refuses_replaced_shard_after_header_scan(tmp_path, monkeypatch):
    from quantfit.weightspace import shards

    base = index(tmp_path / "base", {"x": np.array([1, 2], dtype="i4")})
    target = index(tmp_path / "target", {"x": np.array([2, 3], dtype="i4")})
    original = shards._process

    def replace(a, b, destination, chunk):
        replacement = b.file.with_suffix(".tmp")
        save_file({"x": np.array([8, 9], dtype="i4")}, replacement)
        replacement.replace(b.file)
        return original(a, b, destination, chunk)

    monkeypatch.setattr(shards, "_process", replace)
    with pytest.raises(WeightspaceError, match="source changed"):
        encode_shards(base, target, tmp_path / "output")
    assert not (tmp_path / "output").exists()
