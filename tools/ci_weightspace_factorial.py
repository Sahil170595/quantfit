"""Check additive and interacting four-arm contrasts with real grouped reconstruction."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import save_file

from quantfit.weightspace import evaluate_factorial, factorial_effects


def measure(root):
    def checkpoint(name, row):
        path = root / f"{name}.safetensors"
        save_file({"weight": np.array([[0.0, 0.0, 0.0, 0.0], row]), "bias": np.zeros(2)}, str(path))
        return path

    source = [7, 0.25, -1, 2]
    base = checkpoint("base", source)
    results = {}
    for name, changed, reference in (
        ("additive", [7, 0.25, 1, 2], {"edit": 0.25, "quantization": -0.25, "interaction": 0.0}),
        ("interacting", [7, 1, 1, 2], {"edit": 0.375, "quantization": -0.125, "interaction": 0.25}),
    ):
        edited = checkpoint(name, changed)
        result = evaluate_factorial(base, edited, np.eye(4), [1] * 4, bits=4, group_size=64)
        # A single signed group has peak 7 and scale 1. The one-hot
        # inputs select individual columns, ties predict class zero.
        correct = [
            sum((round(x) if quantized else x) > 0 for x in row)
            for row in (source, changed)
            for quantized in (False, True)
        ]
        assert [cell["correct"] for cell in result["cells"]] == correct
        assert result["effects"] == reference and result["missing"] == []
        results[name] = result
    missing = factorial_effects(results["interacting"]["cells"][:-1])
    assert missing["missing"] == ["11"] and missing["effects"] is None
    return {
        "version": version("quantfit"),
        **results,
        "incomplete": {k: missing[k] for k in ("status", "effects", "missing")},
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(measure(Path(tmp)), allow_nan=False))
