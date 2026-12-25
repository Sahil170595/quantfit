"""Run causal CPU forwards and compare aggregate KL with an independent scalar calculation."""

import json
import math
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np

from quantfit.weightspace import WeightspaceError, decode, encode, logit_drift, token_drift


def probabilities(row):
    exp = [math.exp(float(v) - max(row)) for v in row]
    return [v / sum(exp) for v in exp]


def measure(root):
    rng = np.random.default_rng(491)
    vocab = {str(i): i for i in range(9)}
    config = {
        "input_ids": [[0, 1, 2, 3], [4, 5, 6, 7]],
        "attention_mask": [[1, 1, 1, 0], [0, 1, 1, 1]],
        "donor_vocab": vocab,
        "recipient_vocab": vocab,
    }
    target = {
        name: rng.normal(scale=0.4, size=shape)
        for name, shape in (("embedding", (9, 5)), ("recurrent", (5, 5)), ("projection", (5, 9)), ("bias", (9,)))
    }
    base = {name: np.zeros_like(v) for name, v in target.items()}
    encode(base, target, root / "bundle", codec="grouped-int-v1", bits=4, group_size=8)
    recovered = root / "decoded.safetensors"
    decode(base, root / "bundle" / "manifest.json", recovered)
    identical = token_drift(target, target, **config)
    drift = token_drift(target, recovered, **config)
    assert identical["mean_kl_nats"] <= 1e-14 < drift["mean_kl_nats"]
    assert [r["count"] for r in drift["by_position"]] == [0, 1, 2, 1]
    assert [r["count"] for r in drift["by_sequence"]] == [2, 2]
    a, b = rng.normal(size=(2, 2, 4, 9))
    positions = [(0, 0), (0, 1), (1, 1), (1, 2)]
    oracle = sum(
        sum(p * math.log(p / q) for p, q in zip(probabilities(a[i, j]), probabilities(b[i, j]))) for i, j in positions
    ) / len(positions)
    measured = logit_drift(a, b, **config)["mean_kl_nats"]
    assert abs(measured - oracle) < 1e-12
    try:
        token_drift(target, target, **(config | {"recipient_vocab": vocab | {"1": 0, "0": 1}}))
    except WeightspaceError:
        pass
    else:
        raise AssertionError("accepted misaligned vocabulary IDs")
    return {
        "version": version("quantfit"),
        "seed": 491,
        "identical_mean_kl_nats": identical["mean_kl_nats"],
        "scalar_reference_abs_error": abs(measured - oracle),
        "quantized": drift,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td)), allow_nan=False))
