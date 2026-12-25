"""Exhaustively check post-serialization objective, budget and infeasibility on CPU."""

import json
import tempfile
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file

from quantfit.weightspace import WeightspaceError, decode, encode_mixed_rank


def measure(root):
    target = {"head": np.diag([9.0, 0.25]), "proj": np.diag([5.0, 3.0, 1.0]), "bias": np.array([2.0])}
    base = {k: np.zeros_like(v) for k, v in target.items()}
    trials = []
    for i, ranks in enumerate(product(range(3), range(4))):
        out = root / f"fixed-{i}"
        encode_mixed_rank(base, target, out, ranks=dict(zip(("head", "proj"), ranks)))
        size = sum(p.stat().st_size for p in out.iterdir())
        dest = root / f"decoded-{i}"
        decode(base, out / "manifest.json", dest)
        model = load_file(str(dest))
        loss = sum(float(np.sum((model[k] - v) ** 2)) for k, v in target.items())
        assert loss == sum(x * x for x in (9.0, 0.25)[ranks[0] :] + (5.0, 3.0, 1.0)[ranks[1] :])
        trials.append((loss, size, ranks))
    floor = min(t[1] for t in trials)
    checks = []
    for budget in sorted({t[1] for t in trials}):
        best = min(t for t in trials if t[1] <= budget)
        out = root / f"budget-{budget}"
        result = encode_mixed_rank(base, target, out, budget_bytes=budget)
        measured = sum(p.stat().st_size for p in out.iterdir())
        assert (result["squared_error"], measured, tuple(result["ranks"].values())) == best
        assert result["cold_bytes"] == measured <= budget
        assert result["minimum_cold_bytes"] == floor
        checks.append(
            {"budget_bytes": budget, "cold_bytes": measured, "squared_error": best[0], "ranks": result["ranks"]}
        )
    try:
        encode_mixed_rank(base, target, root / "impossible", budget_bytes=floor - 1)
    except WeightspaceError as exc:
        assert f"minimum cold bytes = {floor}" in str(exc)
    else:
        raise AssertionError("impossible budget accepted")
    assert not (root / "impossible").exists()
    return {
        "version": version("quantfit"),
        "assignment_count": len(trials),
        "minimum_cold_bytes": floor,
        "infeasible_budget_bytes": floor - 1,
        "verified_transition_budgets": checks,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td)), allow_nan=False))
