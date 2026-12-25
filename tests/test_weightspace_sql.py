import itertools
import json

import numpy as np
import pytest
from safetensors.numpy import save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, score_sql, sql_drift

ROWS = [[1, "x", 3], [2, "x", 5], [3, "y", 4]]
COUNT = "SELECT COUNT(*) FROM items"


def all_arms(candidates):
    return dict.fromkeys(("donor", "control", "recipient"), candidates)


def test_duplicate_counts_empty_arity_null_and_invalid_are_distinct():
    refs = [
        "SELECT category FROM items",
        "SELECT category FROM items",
        "SELECT id FROM items WHERE id=4",
        "SELECT SUM(amount) FROM items WHERE id=4",
        COUNT,
    ]
    candidates = [
        "SELECT category FROM items ORDER BY id DESC",
        "SELECT category FROM items WHERE id>1",
        "SELECT id,amount FROM items WHERE id=4",
        "SELECT MAX(amount) FROM items WHERE id=4",
        "SELECT unknown FROM items",
    ]
    report = score_sql(ROWS, refs, all_arms(refs) | {"recipient": candidates})
    assert report["arms"]["recipient"] == {"accuracy": 0.4, "correct": 2, "cases": 5, "invalid": 1, "over_budget": 0}
    assert report["paired"]["recipient"] == {"lost": 3, "gained": 0}
    assert "SELECT" not in json.dumps(report)


def test_execution_limits_and_equivalent_filters():
    rows = [[i, "same", i] for i in range(80)]
    candidates = ["SELECT id FROM items", "SELECT SUM(amount) FROM items", " " * 513, COUNT]
    stats = score_sql(rows, [COUNT] * 4, all_arms(candidates), row_limit=3, step_limit=40)
    assert stats["arms"]["recipient"]["over_budget"] == 3
    assert stats["arms"]["recipient"]["correct"] == 1
    result = score_sql(
        ROWS, ["SELECT id FROM items WHERE category='x'"], all_arms(["select id from items where id<=2;"])
    )
    assert result["arms"]["control"]["accuracy"] == 1.0


def test_ordered_reference_requires_row_order_with_deterministic_id_ties():
    descending = "SELECT id FROM items ORDER BY id DESC"
    refs = ["SELECT id FROM items", "SELECT id FROM items ORDER BY id", "SELECT id FROM items ORDER BY category"]
    result = score_sql(ROWS, refs, all_arms([descending, descending, "SELECT id FROM items ORDER BY id"]))
    assert result["arms"]["recipient"]["correct"] == 2


@pytest.mark.parametrize(
    "overrides",
    [
        {"rows": []},
        {"rows": ROWS * 2},
        {"rows": [[True, "x", 1]]},
        {"rows": [[1, "x", 2**40]]},
        {"row_limit": False},
        {"references": ["SELECT amount FROM items"], "row_limit": 1},
        {"step_limit": 0},
        {"outputs": {}},
        {"references": ["SELECT amount FROM items WHERE id=2147483648"]},
        {"references": [None]},
    ],
)
def test_invalid_setup_fails_before_reporting(overrides):
    with pytest.raises(WeightspaceError):
        score_sql(**({"rows": ROWS, "references": [COUNT], "outputs": all_arms([COUNT])} | overrides))


def transitions(seq, size):
    matrix = np.zeros((size, size))
    for i, j in itertools.pairwise(seq):
        matrix[i, j] = 5.0
    return {"embedding": np.eye(size), "recurrent": np.zeros_like(matrix), "projection": matrix, "bias": np.zeros(size)}


def test_sql_task_uses_only_prefix_for_decoding_and_scores_eos(tmp_path, capsys):
    spec = {
        "rows": ROWS,
        "vocab": {"question": 0, "SELECT ": 1, "COUNT(*)": 2, " FROM items": 3, "eos": 4, "amount": 5},
        "cases": [{"prefix": [0], "reference": [1, 2, 3]}],
        "eos_id": 4,
        "max_tokens": 4,
    }
    source = transitions([0, 1, 2, 3, 4], 6)
    other = transitions([0, 1, 5, 3, 4], 6)
    control = transitions([0, 0], 6)
    report = sql_drift(source, other, control, **spec)
    assert report["arms"]["control"]["over_budget"] == 1
    assert report["arms"]["donor"]["correct"] == 1
    assert report["paired"]["recipient"] == {"lost": 1, "gained": 0}
    assert report["token_drift"]["recipient"]["count"] == 4
    assert report["token_drift"]["recipient"]["mean_kl_nats"] > 0
    assert "SELECT" not in json.dumps(report)
    options = ["weightspace", "sql-drift"]
    for flag, tensors in (("donor", source), ("recipient", other), ("control", control)):
        save_file(tensors, str(tmp_path / flag))
        options.extend(["--" + flag, str(tmp_path / flag)])
    path = tmp_path / "spec"
    path.write_text(json.dumps(spec))
    assert main(options + ["--spec", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"] == report
    for bad in ({"eos_id": False}, {"max_tokens": 0}, {"cases": []}, {"cases": [{"prefix": [4], "reference": [1]}]}):
        with pytest.raises(WeightspaceError):
            sql_drift(source, other, control, **(spec | bad))


def test_supplied_outputs_cli(tmp_path, capsys):
    path = tmp_path / "spec"
    path.write_text(json.dumps({"rows": ROWS, "references": [COUNT], "outputs": all_arms([COUNT])}))
    assert main(["weightspace", "score-sql", "--spec", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["arms"]["control"]["correct"] == 1
