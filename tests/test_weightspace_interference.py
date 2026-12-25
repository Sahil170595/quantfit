import json

import numpy as np
import pytest
from safetensors.numpy import save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, interference


def pair(a, b, rank=1):
    return interference({"x": np.zeros_like(a)}, {"b": {"x": b}, "a": {"x": a}}, rank=rank)


@pytest.mark.parametrize("factor", [1.0, 1e-180, 1e180])
def test_projector_overlap_and_sign_are_scale_free(factor):
    a = np.array([[3.0, 4.0], [0.0, 0.0]])
    b = np.array([[-3.0, 4.0], [-3.0, 4.0]])
    row = pair(a * factor, b)["rows"][0]
    assert row["donors"] == ["a", "b"]
    assert row["joint_nonzero"] == 2
    assert row["opposed"] == 1
    assert row["sign_disagreement"] == 0.5
    assert row["cosine"] == pytest.approx(7 / (25 * 2**0.5))
    assert row["left_overlap"] == pytest.approx(0.5)
    assert row["right_overlap"] == pytest.approx((7 / 25) ** 2)


def test_ties_and_rank_deficiency():
    a = np.eye(3)
    b = np.diag([1.0, 0.0, 0.0])
    row = pair(a, b)["rows"][0]
    assert row["subspaces"] == ["tied_cutoff", "defined"]
    assert row["left_overlap"] is row["right_overlap"] is None
    row = pair(a, b, rank=9)["rows"][0]
    assert row["effective_ranks"] == [3, 1]
    assert row["left_overlap"] == row["right_overlap"] == pytest.approx(1 / 3)


def test_zero_empty_nonmatrix_disjoint_and_orthogonal_roundoff():
    for a in (np.array(0.0), np.empty((0, 3)), np.zeros(5)):
        row = pair(a, a)["rows"][0]
        assert row["cosine"] is row["left_overlap"] is row["sign_disagreement"] is None
    row = pair(np.array([1.0, 0.0]), np.array([0.0, 1.0]))["rows"][0]
    assert row["cosine"] == 0 and row["sign_disagreement"] is None
    assert row["subspaces"] == ["nonmatrix", "nonmatrix"]
    report = pair(np.array([1.0, 1.0, 2.0]), np.array([-3.0, 1.0, 1.0]))
    assert abs(report["rows"][0]["cosine"]) <= report["rows"][0]["alignment_tolerance"]
    assert not report["negative_alignment"]


def test_cli_and_sdk_agree_and_skip_unchanged_integer_buffer(tmp_path, capsys):
    paths = {}
    for label, value in (("base", 1.0), ("west", 0.0), ("east", 2.0)):
        path = tmp_path / (label + ".safetensors")
        save_file({"a": np.array([value]), "counter": np.array(1)}, str(path))
        paths[label] = str(path)
    base = paths.pop("base")
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"donors": paths}))
    assert main(["weightspace", "interference", "--base", base, "--spec", str(spec), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)["result"]
    assert report == interference(base, paths)
    assert report["negative_alignment"] == [{"tensor": "a", "donors": ["east", "west"]}]


def test_reject_invalid_donor_sets():
    base = {"k": np.zeros(2), "count": np.array(0)}
    for bad in (
        None,
        {},
        {"a": base},
        {"": base, "b": base},
        {"a": base, "b": {}},
        {"a": base, "b": base | {"count": np.array(1)}},
        *(
            {"a": base, "b": base | {"k": item}}
            for item in (np.zeros(1), np.ones(2, dtype=np.float32), np.full(2, np.inf))
        ),
    ):
        with pytest.raises(WeightspaceError):
            interference(base, bad)
    with pytest.raises(WeightspaceError):
        interference(base, {"a": base, "b": base}, rank=True)
