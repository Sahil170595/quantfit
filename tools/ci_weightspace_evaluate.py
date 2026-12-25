"""Hold out independent classifier labels and verify all measured dominance relations."""

import json
from importlib.metadata import version

import numpy as np

from quantfit.weightspace import evaluate


def measure():
    rng = np.random.default_rng(144)
    classes = 16
    teacher = rng.normal(size=(classes, 64))
    train = rng.normal(size=(512, 64))
    test = rng.normal(size=(256, 64))
    train_labels = (train @ teacher.T).argmax(axis=1)
    targets = np.eye(classes)[train_labels]
    design = np.column_stack([train, np.ones(len(train))])
    fit = np.linalg.solve(design.T @ design + np.eye(design.shape[1]), design.T @ targets)
    target = {"weight": fit[:-1].T.copy(), "bias": fit[-1].copy()}
    base = {k: np.zeros_like(v) for k, v in target.items()}
    settings = [
        {"codec": "dense"},
        {"codec": "task-vector-v1"},
        *({"codec": "grouped-int-v1", "bits": bits, "group_size": g} for bits in (4, 8) for g in (16, 64)),
        *({"codec": "low-rank-v1", "rank": r} for r in (1, 4, 8, 16)),
    ]
    labels = (test @ teacher.T).argmax(axis=1)
    report = evaluate(base, target, test, labels, settings=settings)
    rows = report["rows"]
    exact = int(((np.column_stack([test, np.ones(len(test))]) @ fit).argmax(axis=1) == labels).sum())
    assert exact == report["target"]["correct"] == rows[0]["correct"] == rows[1]["correct"]
    assert rows[0]["squared_error"] == rows[1]["squared_error"] == 0.0
    for field, indices in report["frontiers"].items():
        remaining = set(range(len(rows)))
        for i, x in enumerate(rows):
            for j, y in enumerate(rows):
                if (
                    x[field] <= y[field]
                    and x["correct"] >= y["correct"]
                    and x["squared_error"] <= y["squared_error"]
                    and (x[field] < y[field] or x["correct"] > y["correct"] or x["squared_error"] < y["squared_error"])
                ):
                    remaining.discard(j)
        assert indices == sorted(remaining)
    return {
        "version": version("quantfit"),
        "seed": 144,
        "source_train_cases": len(train),
        "classes": classes,
        "report": report,
    }


if __name__ == "__main__":
    print(json.dumps(measure(), allow_nan=False))
