"""Run three causal CPU checkpoints and an independent result-equivalence control."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import save_file

from quantfit.weightspace import score_sql, sql_drift


def measure(root):
    rows = [[1, "red", 5], [2, "blue", 3], [3, "red", 2], [4, "green", 8]]
    vocab = {
        token: i
        for i, token in enumerate(
            (
                "q0",
                "q1",
                "q2",
                "SELECT COUNT(*)",
                "SELECT MAX(amount)",
                "SELECT SUM(amount)",
                " FROM items",
                "eos",
                "SELECT id",
                "SELECT missing",
            )
        )
    }
    cases = [{"prefix": [i], "reference": [3 + i, 6]} for i in range(3)]
    paths = []
    for label, choices in (("donor", [3, 4, 5]), ("recipient", [3, 5, 5]), ("control", [9, 8, 2])):
        projection = np.zeros((10, 10))
        for i, j in enumerate(choices):
            projection[i, j] = 4.0
        projection[[3, 4, 5, 8, 9], 6] = 4.0
        projection[6, 7] = 4.0
        path = root / (label + ".safetensors")
        save_file(
            {"embedding": np.eye(10), "recurrent": np.zeros((10, 10)), "projection": projection, "bias": np.zeros(10)},
            str(path),
        )
        paths.append(path)
    report = sql_drift(*paths, rows=rows, cases=cases, vocab=vocab, eos_id=7, max_tokens=3, row_limit=2)
    # Independent fixture results. The second recipient answer is a sum rather than a maximum.
    amounts = [row[2] for row in rows]
    assert [len(rows), max(amounts), sum(amounts)] == [4, 8, 18]
    assert [report["arms"][arm]["correct"] for arm in ("donor", "recipient", "control")] == [3, 2, 0]
    assert report["arms"]["control"]["invalid"] == 1 and report["arms"]["control"]["over_budget"] == 2
    assert report["token_drift"]["recipient"]["count"] == 9
    assert report["token_drift"]["recipient"]["mean_kl_nats"] > 0
    equivalent = score_sql(
        rows,
        ["SELECT id FROM items WHERE category='red'"],
        {
            key: ["SELECT id FROM items WHERE category='red' ORDER BY id DESC"]
            for key in ("donor", "recipient", "control")
        },
    )
    assert all(arm["correct"] == 1 for arm in equivalent["arms"].values())
    return {"version": version("quantfit"), "measured": report, "equivalence_control": equivalent}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td)), allow_nan=False))
