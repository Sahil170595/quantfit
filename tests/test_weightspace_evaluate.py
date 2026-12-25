import json

import numpy as np
import pytest
from safetensors.numpy import save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, evaluate
from quantfit.weightspace.evaluate import _frontier


def problem():
    target = {"weight": np.array([[1.0, 0.2], [-2.0, 0.3]]), "bias": np.array([0.2, -0.2])}
    base = {k: np.zeros_like(v) for k, v in target.items()}
    return base, target, [[1.0, 0.0], [-1.0, 0.0], [0.0, 0.0]], [0, 1, 0]


SETTINGS = [
    {"codec": "dense"},
    {"codec": "grouped-int-v1"},
    {"codec": "low-rank-v1", "rank": 1},
    {"codec": "xor-bytes-v1"},
    {"codec": "task-vector-v1"},
    {"codec": "mixed-rank-v1", "budget_bytes": 100000},
]


def test_labels_only_affect_scores_and_frontier():
    base, target, inputs, y = problem()
    first = evaluate(base, target, inputs, y, settings=SETTINGS)
    second = evaluate(base, target, inputs, [1 - x for x in y], settings=SETTINGS)
    assert first["target"]["accuracy"] == 1 and second["target"]["correct"] == 0
    assert first["evaluation_sha256"] != second["evaluation_sha256"]
    for a, b in zip(first["rows"], second["rows"]):
        assert a["correct"] + b["correct"] == len(y)
        for key in a.keys() - {"accuracy", "correct"}:
            assert a[key] == b[key]
    assert first["frontiers"]["cold_bytes"] == [0]
    assert first["rows"][0]["cold_bytes"] == first["rows"][0]["incremental_bytes"]
    for arm in first["rows"][1:]:
        assert arm["cold_bytes"] - arm["incremental_bytes"] == first["rows"][0]["cold_bytes"]
    assert first["rows"][1]["settings"] == {"codec": "grouped-int-v1", "bits": 4, "group_size": 64}
    assert first["rows"][2]["squared_error"] > 0
    for key in ("inputs", "labels", "logits", "predictions"):
        assert f'"{key}"' not in json.dumps(first)


def test_frontiers_with_exact_duplicates_and_distinct_tradeoffs():
    data = [(8, 8, 4, 0), (10, 2, 4, 1), (9, 1, 3, 1), (9, 1, 3, 1), (11, 3, 4, 4), (11, 1, 5, 2)]
    rows = [{"cold_bytes": a, "incremental_bytes": b, "correct": c, "squared_error": d} for a, b, c, d in data]
    assert _frontier(rows, "cold_bytes") == [0, 5]
    assert _frontier(rows, "incremental_bytes") == [0, 1, 2, 3, 5]


def test_receipts_do_not_alias_mutable_sweep_parameters():
    settings = [{"codec": "low-rank-v1", "rank": 1}, {"codec": "mixed-rank-v1", "ranks": {"weight": 1}}]
    rows = evaluate(*problem(), settings=settings)["rows"]
    settings[0]["rank"] = 2
    settings[1]["ranks"]["weight"] = 0
    assert rows[0]["settings"]["rank"] == rows[1]["settings"]["ranks"]["weight"] == 1


@pytest.mark.parametrize(
    "settings",
    [
        [],
        [{}],
        [{"codec": "unknown"}],
        [{"codec": "dense", "bits": 4}],
        [{"codec": "low-rank-v1"}],
        [{"codec": "grouped-int-v1", "bits": None}],
        [{"codec": "mixed-rank-v1", "budget_bytes": 1}],
    ],
)
def test_bad_settings(settings):
    with pytest.raises(WeightspaceError):
        evaluate(*problem(), settings=settings)


@pytest.mark.parametrize(
    "bad",
    [
        [],
        [0, 1, 2],
        [0, 1, -1],
        [0.0, 1.0, 0.0],
        [True, 1, 0],
        np.array(1),
        [0, 1],
        [0, np.timedelta64(1, "ns"), 1],
        [0, np.timedelta64(1, "D"), 1],
    ],
)
def test_reject_bad_labels(bad):
    base, target, inputs, _ = problem()
    with pytest.raises(WeightspaceError):
        evaluate(base, target, inputs, bad, settings=SETTINGS)


def test_input_and_layout_validation_and_tie_policy():
    base, target, inputs, y = problem()
    dense = [{"codec": "dense"}]
    assert evaluate(base, base, inputs, y, settings=dense)["target"]["correct"] == 2
    for invalid in ([], [[1.0, 2.0, 3.0]], [[np.inf, 0.0]], [["bad", 2]]):
        with pytest.raises(WeightspaceError):
            evaluate(base, target, invalid, [0], settings=dense)
    for model in ({"weight": base["weight"]}, base | {"weight": np.ones(3)}, base | {"bias": np.ones(1)}):
        with pytest.raises(WeightspaceError):
            evaluate(model, model, inputs, y, settings=dense)
    with pytest.raises(WeightspaceError, match="logits"):
        evaluate(base, target, [[1e308, 0.0]], [1], settings=dense)


def test_cli_json_scored_after_reload(tmp_path, capsys):
    base, target, x, y = problem()
    args = ["weightspace", "evaluate"]
    for k, v in (("base", base), ("target", target)):
        path = tmp_path / k
        save_file(v, str(path))
        args.extend(["--" + k, str(path)])
    spec = tmp_path / "spec"
    spec.write_text(json.dumps({"inputs": x, "labels": y, "settings": SETTINGS[:2]}))
    assert main(args + ["--spec", str(spec), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)["result"]
    assert data["target"]["correct"] == 3
    assert data["rows"][0]["cold_bytes"] == (tmp_path / "target").stat().st_size
