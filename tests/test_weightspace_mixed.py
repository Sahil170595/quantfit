import json
from itertools import product

import numpy as np
import pytest
from safetensors.numpy import load_file, save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, decode, encode_mixed_rank


def problem():
    target = {
        "a": np.array([[0.1, 1.3], [0.2, -0.8]], np.float32),
        "b": np.diag([9.0, 0.6, 1.0]),
        "bias": np.array([2.0, 1.0]),
    }
    base = {name: np.ones_like(t) for name, t in target.items()}
    return base, target


def test_match_exhaustive_serialized_optimum_at_every_transition(tmp_path):
    base, target = problem()
    measured = []
    for idx, ranks in enumerate(product(range(3), range(4))):
        out = tmp_path / f"fixed{idx}"
        record = encode_mixed_rank(base, target, out, ranks=dict(zip(("a", "b"), ranks)))
        total = sum(p.stat().st_size for p in out.iterdir())
        assert total == record["cold_bytes"]
        path = tmp_path / f"result{idx}"
        decode(base, out / "manifest.json", path)
        actual = load_file(str(path))
        np.testing.assert_array_equal(actual["bias"], target["bias"])
        loss = sum(float(np.sum((actual[k].astype(float) - v) ** 2)) for k, v in target.items())
        assert loss == pytest.approx(record["squared_error"])
        measured.append((loss, total, ranks))
    floor = min(x[1] for x in measured)
    for budget in sorted({size for _, size, _ in measured}):
        expected = min(x for x in measured if x[1] <= budget)
        out = tmp_path / f"budget{budget}"
        result = encode_mixed_rank(base, target, out, budget_bytes=budget)
        assert result["minimum_cold_bytes"] == floor
        assert result["cold_bytes"] == expected[1] == sum(p.stat().st_size for p in out.iterdir())
        assert result["squared_error"] == pytest.approx(expected[0])
        assert tuple(result["ranks"].values()) == expected[2]
    with pytest.raises(WeightspaceError, match=f"minimum cold bytes = {floor}"):
        encode_mixed_rank(base, target, tmp_path / "fail", budget_bytes=floor - 1)
    assert not (tmp_path / "fail").exists()


def test_tied_optimum_rank_zero_capped_and_scaled_decoding(tmp_path):
    target = {"a": np.array([[1.0]]), "b": np.array([[1.0]])}
    base = {k: np.zeros_like(v) for k, v in target.items()}
    one = encode_mixed_rank(base, target, tmp_path / "one", ranks={"a": 1, "b": 0})
    auto = encode_mixed_rank(base, target, tmp_path / "auto", budget_bytes=one["cold_bytes"])
    assert auto["ranks"] == {"a": 0, "b": 1}
    decode(base, tmp_path / "auto" / "manifest.json", tmp_path / "scaled", scale=0.5)
    assert load_file(str(tmp_path / "scaled"))["b"].item() == 0.5
    with pytest.raises(WeightspaceError, match="scale"):
        decode(base, tmp_path / "auto" / "manifest.json", tmp_path / "overflow", scale=10**1000)
    capped = encode_mixed_rank(base, target, tmp_path / "zero", budget_bytes=one["cold_bytes"], max_rank=0)
    assert capped["ranks"] == {"a": 0, "b": 0}


def test_no_changed_matrix_and_dense_nd(tmp_path):
    base = {"x": np.zeros((2, 3, 4)), "w": np.eye(3)}
    target = base | {"x": np.ones((2, 3, 4))}
    out = tmp_path / "model"
    report = encode_mixed_rank(base, target, out, budget_bytes=100000)
    assert report["ranks"] == {} and report["squared_error"] == 0
    decode(base, out / "manifest.json", tmp_path / "result")
    np.testing.assert_array_equal(load_file(str(tmp_path / "result"))["x"], target["x"])


@pytest.mark.parametrize(
    "bad",
    [
        {},
        {"budget_bytes": False},
        {"ranks": {}},
        {"ranks": {"a": True, "b": 1}},
        {"ranks": {"a": -1, "b": 1}},
        {"ranks": {"a": 1, "b": 4}},
        {"budget_bytes": 9000, "max_rank": -1},
        {"budget_bytes": 9000, "ranks": {}},
    ],
)
def test_bad_budget_or_assignment(tmp_path, bad):
    with pytest.raises(WeightspaceError):
        encode_mixed_rank(*problem(), tmp_path / "bad", **bad)


@pytest.mark.parametrize("field", ["rank", "file", "declaration", "record", "reconstructed"])
def test_reject_invalid_factor_metadata_and_corruption(tmp_path, field):
    base, target = problem()
    out = tmp_path / "model"
    encode_mixed_rank(base, target, out, ranks={"a": 1, "b": 1})
    path = out / "manifest.json"
    doc = json.loads(path.read_bytes())
    if field == "rank":
        doc["metadata"]["matrix_errors"]["a"]["rank"] = 2
    elif field == "file":
        (out / "matrix.0.safetensors").write_bytes(b"x")
    elif field == "declaration":
        doc["codec"]["exact"] = True
    elif field == "record":
        doc["metadata"]["matrix_errors"]["z"] = {}
    else:
        doc["identities"][field] = "0" * 64
    path.write_text(json.dumps(doc))
    with pytest.raises(WeightspaceError):
        decode(base, path, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_cli_fixed_ranks(tmp_path, capsys):
    options = ["weightspace", "encode-mixed-rank"]
    for flag, model in zip(("base", "target"), problem()):
        save_file(model, str(tmp_path / flag))
        options.extend(["--" + flag, str(tmp_path / flag)])
    spec = tmp_path / "spec"
    spec.write_text(json.dumps({"ranks": {"b": 2, "a": 0}}))
    assert main(options + ["--spec", str(spec), "--out", str(tmp_path / "out"), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["ranks"] == {"a": 0, "b": 2}
