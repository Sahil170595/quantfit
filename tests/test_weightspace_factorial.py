import hashlib
import itertools
import json

import numpy as np
import pytest
from safetensors.numpy import save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, evaluate_factorial, factorial_effects


def model(row):
    return {"weight": np.array([[0.0, 0, 0, 0], row]), "bias": np.zeros(2)}


BASE = model([7, 0.25, -1, 2])
EDIT = model([7, 1, 1, 2])
SPEC = {"inputs": np.eye(4).tolist(), "labels": [1] * 4}


def cells(n=4, counts=(3, 2, 4, 4)):
    return [
        {
            "edited": i >= 2,
            "quantized": bool(i % 2),
            "cases": n,
            "correct": k,
            "model_sha256": str(i) * 64,
            "base_sha256": "0" * 64,
            "edited_sha256": "2" * 64,
            "quantizer_sha256": "a" * 64,
            "runtime_sha256": "b" * 64,
            "probe_sha256": "c" * 64,
        }
        for i, k in enumerate(counts)
    ]


def test_full_and_incomplete_designs():
    reference = factorial_effects(cells())
    assert reference["effects"] == {"edit": 0.375, "quantization": -0.125, "interaction": 0.25}
    for order in itertools.permutations(cells()):
        assert factorial_effects(list(order)) == reference
    for present in itertools.product([True, False], repeat=4):
        if all(present):
            continue
        result = factorial_effects([cell for cell, keep in zip(cells(), present) if keep])
        assert result["status"] == "unresolved" and result["effects"] is None
        assert result["missing"] == [format(i, "02b") for i, keep in enumerate(present) if not keep]


def test_integer_contrasts_and_receipt_snapshot():
    n = 2**62
    rows = cells(n, (n, n - 1, n, n))
    report = factorial_effects(rows)
    assert report["effects"] == {"edit": 0.5 / n, "quantization": -0.5 / n, "interaction": 1 / n}
    rows[0]["correct"] = 0
    assert report["cells"][0]["correct"] == n


@pytest.mark.parametrize("key", ["base_sha256", "edited_sha256", "runtime_sha256", "quantizer_sha256", "probe_sha256"])
def test_must_share_each_condition(key):
    sample = cells()
    sample[1][key] = "d" * 64
    with pytest.raises(WeightspaceError, match="conditions"):
        factorial_effects(sample)


@pytest.mark.parametrize(
    "change",
    [
        {"correct": True},
        {"cases": -1},
        {"cases": 5},
        {"correct": 5},
        {"edited": 0},
        {"quantized": 1},
        {"model_sha256": "0" * 64},
        {"model_sha256": "invalid"},
        {"unknown": 0},
    ],
)
def test_bad_cells(change):
    sample = cells()
    sample[1].update(change)
    with pytest.raises(WeightspaceError):
        factorial_effects(sample)


def test_duplicate_mismatched_and_conflicting():
    sample = cells()
    with pytest.raises(WeightspaceError, match="duplicate"):
        factorial_effects([sample[0], sample[0]])
    with pytest.raises(WeightspaceError, match="dense"):
        factorial_effects([sample[0] | {"model_sha256": "a" * 64}])
    with pytest.raises(WeightspaceError, match="quantized"):
        factorial_effects([sample[i] | {"edited_sha256": "0" * 64} for i in (1, 3)])


@pytest.mark.parametrize(
    "spec", [{"inputs": [[1, 2]]}, {"labels": [False] * 4}, {"labels": [1, 2, 0, 1]}, {"bits": 3}, {"group_size": True}]
)
def test_bad_design(spec):
    with pytest.raises(WeightspaceError):
        evaluate_factorial(BASE, EDIT, **(SPEC | spec))


@pytest.mark.parametrize(
    "value",
    [
        [[2**55, 2**55 + 1]],
        [[0.0, 2**55 + 1]],
        [[0, True]],
        [[0, np.bool_(True)]],
        np.array([[0, 2**55 + 1]], "u8"),
        np.array([[0, -(2**63)]], "i8"),
    ],
)
def test_no_probe_aliases(value):
    model = {"weight": np.array([[0.0, 0.0], [-1.0, 1.0]]), "bias": np.zeros(2)}
    with pytest.raises(WeightspaceError):
        evaluate_factorial(model, model, value, [1])


def test_matched_cpu_models(tmp_path, capsys):
    with pytest.raises(WeightspaceError, match="incompatible"):
        evaluate_factorial(BASE, EDIT | {"weight": np.zeros((2, 4), "f4")}, **SPEC)
    report = evaluate_factorial(BASE, EDIT, **SPEC)
    assert report["effects"] == factorial_effects(cells())["effects"]
    assert [x["correct"] for x in report["cells"]] == [3, 2, 4, 4]
    assert report["missing"] == []
    for desc, field in (("runtime", "runtime_sha256"), ("quantizer", "quantizer_sha256"), ("probes", "probe_sha256")):
        pin = hashlib.sha256(json.dumps(report[desc], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        assert all(cell[field] == pin for cell in report["cells"])
    inverted = evaluate_factorial(BASE, EDIT, SPEC["inputs"], [0] * 4)
    assert report["manifest_sha256"] == inverted["manifest_sha256"]
    assert report["cells"][0]["probe_sha256"] != inverted["cells"][0]["probe_sha256"]
    assert inverted["effects"] == {k: -v for k, v in report["effects"].items()}
    no_edit = evaluate_factorial(BASE, BASE, **SPEC)
    assert no_edit["effects"]["edit"] == no_edit["effects"]["interaction"] == 0
    save_file(BASE, str(tmp_path / "base"))
    save_file(EDIT, str(tmp_path / "edit"))
    path = tmp_path / "spec"
    path.write_text(json.dumps(SPEC))
    assert (
        main(
            [
                "weightspace",
                "evaluate-factorial",
                "--base",
                str(tmp_path / "base"),
                "--target",
                str(tmp_path / "edit"),
                "--spec",
                str(path),
                "--json",
            ]
        )
        == 0
    )
    live = json.loads(capsys.readouterr().out)["result"]
    assert live["cells"] == report["cells"]
    path.write_text(json.dumps({"cells": live["cells"][:-1]}))
    assert main(["weightspace", "factorial-effects", "--spec", str(path), "--json"]) == 0
    replay = json.loads(capsys.readouterr().out)["result"]
    assert replay["missing"] == ["11"] and replay["effects"] is None
