import json
from decimal import localcontext
from itertools import permutations

import numpy as np
import pytest
from safetensors.numpy import load_file, save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, merge_ties


def model(x):
    return {"head": np.asarray(x, dtype=np.float64), "count": np.array(5)}


def test_trim_does_not_depend_on_ambient_decimal_context(tmp_path):
    with localcontext() as context:
        context.prec = 2
        result = merge_ties(
            model(np.zeros(10)), {"a": model(np.ones(10)), "b": model(np.ones(10))}, tmp_path / "out", keep=0.301
        )
    assert result["retained_slots_per_donor"] == 4


@pytest.mark.parametrize("bad", [{"keep": 10**1000}, {"scale": 10**1000}, {"weights": {"a": 1, "b": 10**1000}}])
def test_huge_integer_arguments_have_domain_errors(tmp_path, bad):
    with pytest.raises(WeightspaceError):
        merge_ties(model([0]), {"a": model([1]), "b": model([2])}, tmp_path / "out", **bad)


def test_global_trim_stable_ties_and_decimal_ceil(tmp_path):
    base = {"z": np.zeros(99), "a": np.array(0.0)}
    donor = {"z": np.ones(99), "a": np.array(-1.0)}
    out = tmp_path / "model"
    info = merge_ties(base, {"a": donor, "b": base}, out, keep=0.07)
    tensors = load_file(str(out))
    assert info["retained_slots_per_donor"] == 7
    assert tensors["a"] == -1
    assert tensors["z"].tolist() == [1.0] * 6 + [0.0] * 93


@pytest.mark.parametrize("items", list(permutations((1e18, 1.0, -1e18))))
def test_election_survives_near_cancellation(tmp_path, items):
    out = tmp_path / "model"
    info = merge_ties(model([0]), {str(i): model([v]) for i, v in enumerate(items)}, out, keep=1)
    assert info["conflicting"] == 1 and not info["tied_mass"]
    assert load_file(str(out))["head"].item() == 5e17


def test_weighted_mass_aligned_mean_and_tie_abstain(tmp_path):
    base = model([1, 1, 1, 1, 1])
    donors = {"a": model([3, 7, 1, -1, 5]), "b": model([0, -1, 7, -4, 1])}
    out = tmp_path / "merged"
    info = merge_ties(base, donors, out, keep=1, weights={"a": 1, "b": 2}, scale=0.5)
    assert info["tied_mass"] == 1
    result = load_file(str(out))
    np.testing.assert_allclose(result["head"], [1.0, 4.0, 4.0, -1.0, 3.0])
    assert result["count"] == 5
    assert out.stat().st_size == info["bytes"]
    with pytest.raises(WeightspaceError):
        merge_ties(base, donors, out)


@pytest.mark.parametrize("kwargs", [{"keep": 0}, {"scale": 0}])
def test_identity_controls(tmp_path, kwargs):
    base = model([-0.0, 1.0])
    out = tmp_path / "merged"
    info = merge_ties(base, {"a": model([1.0, 2.0]), "b": base}, out, **kwargs)
    assert info["identities"]["base"] == info["identities"]["merged"]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"keep": True},
        {"keep": 1.01},
        {"scale": float("inf")},
        {"scale": True},
        {"weights": {"a": 1}},
        {"weights": {"a": 0, "b": 1}},
        {"weights": {"a": 1, "b": float("nan")}},
        {"weights": {"a": 1e308, "b": 1}},
        {"weights": {"a": 1e-250, "b": 1}},
    ],
)
def test_reject_unrepresentable_or_invalid_inputs(tmp_path, kwargs):
    out = tmp_path / "merged"
    with pytest.raises(WeightspaceError):
        merge_ties(model([0, 0]), {"a": model([2, 1e-100]), "b": model([-1, 0])}, out, **({"keep": 1} | kwargs))
    assert not out.exists()


def test_cli_standalone_checkpoint(tmp_path, capsys):
    paths = {}
    for k, v in (("base", 0), ("a", 1), ("b", 4)):
        path = tmp_path / k
        save_file(model([v]), str(path))
        paths[k] = str(path)
    base = paths.pop("base")
    spec = tmp_path / "donors.json"
    spec.write_text(json.dumps({"donors": paths, "weights": {"a": 2, "b": 1}}))
    out = tmp_path / "merged"
    assert (
        main(
            [
                "weightspace",
                "merge-ties",
                "--base",
                base,
                "--spec",
                str(spec),
                "--out",
                str(out),
                "--keep",
                "1",
                "--scale",
                "2",
                "--json",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["result"]["scale"] == 2
    assert load_file(str(out))["head"].item() == 4
