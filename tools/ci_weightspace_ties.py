"""Replay TIES arithmetic and measure two synthetic source tasks and a held-out task."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file, save_file

from quantfit.weightspace import merge_ties


def measure(root):
    base = {"w": np.zeros(6)}
    donors = {
        "a": {"w": np.array([6.0, -4.0, 3.0, 1.0, 0.0, 0.0])},
        "b": {"w": np.array([-2.0, 4.0, 5.0, 0.0, 0.1, 0.0])},
    }
    out = root / "hand.safetensors"
    hand = merge_ties(base, donors, out, keep=0.5)
    actual = load_file(str(out))["w"]
    np.testing.assert_array_equal(actual, [6.0, 0.0, 4.0, 0.0, 0.0, 0.0])
    assert (hand["conflicting"], hand["tied_mass"], hand["all_zero"]) == (2, 1, 3)
    rng = np.random.default_rng(801)
    # Each source solves an independent binary least-squares task.
    directions = {
        "source_x": np.array([1.0, 0.25, 0.0, 0.0, 0.0, 0.0]),
        "source_y": np.array([-0.35, 1.0, 0.0, 0.0, 0.0, 0.0]),
        "held_control": np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.0]),
    }
    initial = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.25])
    fits = {}
    for name in ("source_x", "source_y"):
        x = rng.normal(size=(128, 6))
        y = np.sign(x @ directions[name])
        fits[name] = {"w": np.linalg.lstsq(x, y, rcond=None)[0]}
    weights = dict.fromkeys(fits, 0.5)
    path = root / "merged.safetensors"
    receipt = merge_ties({"w": initial}, fits, path, keep=0.5, weights=weights)
    reference = initial + sum(weights[k] * (model["w"] - initial) for k, model in fits.items())
    plain = root / "plain.safetensors"
    save_file({"w": reference}, str(plain))
    test = rng.normal(size=(512, 6))
    scores = {}
    for method, checkpoint in (("ties", path), ("weighted_addition", plain)):
        prediction = (test @ load_file(str(checkpoint))["w"]) >= 0
        scores[method] = {key: int(np.sum(prediction == ((test @ v) >= 0))) for key, v in directions.items()}
    return {
        "version": version("quantfit"),
        "fixture": "independent Gaussian source fits and unseen control direction",
        "seed": 801,
        "train_per_source": 128,
        "test_per_task": len(test),
        "correct": scores,
        "merge": receipt,
        "hand_check": {"max_abs_error": float(abs(actual - [6.0, 0.0, 4.0, 0.0, 0.0, 0.0]).max()), "receipt": hand},
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td)), allow_nan=False))
