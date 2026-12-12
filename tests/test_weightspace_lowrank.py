import json

import numpy as np
import pytest
from safetensors.numpy import load_file

from quantfit.weightspace import WeightspaceError, decode, encode


def test_rank_and_bias(tmp_path):
    base = {"weight": np.zeros((3, 4)), "bias": np.zeros(3), "unchanged": np.zeros((2, 2))}
    target = dict(base, weight=np.diag([7.0, 3.0, 1.0, 0.0])[:3], bias=np.array([1.0, 2.0, 3.0]))
    out = tmp_path / "bundle"
    receipt = encode(base, target, out, codec="low-rank-v1", rank=2)
    doc = json.loads((out / "manifest.json").read_text())
    assert doc["metadata"]["matrix_errors"]["weight"]["frobenius_error"] == 1
    assert receipt["max_abs_error"] == 1
    decode(base, out / "manifest.json", tmp_path / "checkpoint")
    actual = load_file(tmp_path / "checkpoint")
    np.testing.assert_array_equal(actual["bias"], target["bias"])
    assert np.linalg.matrix_rank(actual["weight"]) == 2
    with pytest.raises(WeightspaceError):
        encode(base, target, tmp_path / "bad", codec="low-rank-v1", rank=True)
    doc["codec"]["parameters"]["rank"] = 1
    (out / "manifest.json").write_text(json.dumps(doc))
    with pytest.raises(WeightspaceError):
        decode(base, out / "manifest.json", tmp_path / "bad-decoded")
    assert not (tmp_path / "bad-decoded").exists()


def test_zero_and_layout(tmp_path):
    base = {"w": np.zeros((2, 2), dtype="f4")}
    out = tmp_path / "zero"
    encode(base, base, out, codec="low-rank-v1", rank=4)
    decode(base, out / "manifest.json", tmp_path / "result")
    np.testing.assert_array_equal(load_file(tmp_path / "result")["w"], base["w"])
    with pytest.raises(WeightspaceError, match="matrix"):
        encode({"x": np.zeros((1, 2, 3))}, {"x": np.ones((1, 2, 3))}, tmp_path / "bad", codec="low-rank-v1", rank=2)


@pytest.mark.parametrize("magnitude", [1e-180, 1e180])
def test_frobenius_relative_scale(tmp_path, magnitude):
    base = {"w": np.zeros((32, 32))}
    target = {"w": np.eye(32) * magnitude}
    out = tmp_path / "bundle"
    encode(base, target, out, codec="low-rank-v1", rank=1)
    meta = json.loads((out / "manifest.json").read_text())["metadata"]
    assert meta["matrix_errors"]["w"]["frobenius_error"] / magnitude == pytest.approx(np.sqrt(31))
