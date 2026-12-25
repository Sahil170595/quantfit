import json
import math

import pytest

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, paired_interval


def row(family="a", seed=1, example="item", donor=0, recipient=1):
    return {"family": family, "seed": seed, "example": example, "donor": donor, "recipient": recipient}


def clustered():
    return [row("a", 1, donor=1, recipient=0), row("a", 2, recipient=0.5), row("b", 1, recipient=0), row("b", 2)]


def test_exact_cluster_weighting_and_pairing():
    rows = clustered()
    expected = paired_interval(rows, confidence=0.625, method="enumerate")
    # Binomial (1,2,1) multiplicities in each crossed dimension. At
    # confidence .625 the 3rd and 13th of 16 ordered draws are retained.
    assert expected["interval"] == [-0.5, 0.5]
    assert expected["estimate"] == 0.125
    assert expected["draws"] == 16
    assert expected["families"] == expected["seeds"] == expected["examples"] == 2
    assert expected["status"] == "measured" and expected["seed_scope"] == "crossed"
    assert paired_interval(rows[::-1], confidence=0.625, method="enumerate") == expected
    bigger = rows + [r | {"example": "another"} for r in rows[:2]]
    other = paired_interval(bigger, confidence=0.625, method="enumerate")
    assert other["examples"] == 3 and other["observations"] == 6
    for key in ("families", "seeds", "estimate", "interval"):
        assert other[key] == expected[key]
    same = paired_interval([r | {"donor": r["recipient"]} for r in rows])
    assert same["interval"] == [0, 0] and same["estimate"] == 0


def test_seed_replay_and_cli(tmp_path, capsys):
    spec = {"records": clustered(), "confidence": 0.625, "draws": 1000, "seed": 2791}
    a = paired_interval(**spec)
    assert a["interval"] == [-0.25, 0.75]
    assert paired_interval(**(spec | {"seed": 0}))["interval"] == [-0.5, 0.75]
    assert a == paired_interval(**(spec | {"records": clustered()[::-1]}))
    path = tmp_path / "paired.json"
    path.write_text(json.dumps(spec))
    assert main(["weightspace", "paired-interval", "--spec", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"] == a
    assert "item" not in json.dumps(a)


def test_insufficient_groups_and_conditional_seed():
    one = paired_interval(clustered()[:2])
    assert one["interval"] is None and one["status"] == "unresolved" and one["draws"] == 0
    assert one["estimate"] == -0.25
    two = paired_interval([row("a"), row("b")])
    assert two["seed_scope"] == "conditional" and two["interval"] == [1, 1]


def test_tiny_difference_survives_arm_cancellation():
    changes = [row(example="x"), row(example="y", donor=1, recipient=0), row(example="z", recipient=2**-70)]
    assert paired_interval(changes)["estimate"] == 2**-70 / 3


@pytest.mark.parametrize(
    "records",
    [
        [],
        [row(), row()],
        clustered()[:-1],
        clustered() + [row(example="extra")],
        [row(family=" ")],
        [row(seed=True)],
        [row(example="")],
        [row(recipient=math.inf)],
        [row(donor=math.nan)],
        [row(recipient=False)],
        [row(donor=10**1000)],
        [row(donor=-0.001)],
        [row() | {"unexpected": 1}],
        [row(family="\ud800")],
    ],
)
def test_invalid_records(records):
    with pytest.raises(WeightspaceError):
        paired_interval(records)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"method": "alternate"},
        {"method": "enumerate", "draws": 200},
        {"seed": True},
        {"seed": -1},
        {"draws": 99},
        {"draws": 100001},
        {"confidence": 0},
        {"confidence": 1},
        {"confidence": math.nan},
    ],
)
def test_invalid_method(kwargs):
    with pytest.raises(WeightspaceError):
        paired_interval(clustered(), **kwargs)


def test_limits():
    rows = [row(str(i)) for i in range(201)]
    with pytest.raises(WeightspaceError, match="limit"):
        paired_interval(rows, draws=100000)
    with pytest.raises(WeightspaceError, match="limit"):
        paired_interval(rows, method="enumerate")
