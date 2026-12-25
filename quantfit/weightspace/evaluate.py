"""Behavioral rate-distortion sweeps on local multiclass affine classifiers."""

from __future__ import annotations

import math
import tempfile
from collections.abc import Mapping
from pathlib import Path

import numpy as np

from ._tensors import MAX_FILE_BYTES, WeightspaceError, checkpoint, identity, require, sha
from ._vectors import values
from .codec import _public_io, decode, encode
from .head import numeric
from .mixed import _error, encode_mixed_rank


def _frontier(rows, cost):
    # Keep every nondominated arm, including equal triples, in sweep order.
    metrics = [(r[cost], -r["correct"], r["squared_error"]) for r in rows]
    return [
        i
        for i, p in enumerate(metrics)
        if not any(other != p and all(a <= b for a, b in zip(other, p)) for other in metrics)
    ]


def _score(model, x, y):
    with np.errstate(over="ignore", invalid="ignore"):
        logits = x @ values(model["weight"]).T + values(model["bias"])
    require(np.isfinite(logits).all(), "nonfinite classifier logits")
    correct = int(np.sum(np.argmax(logits, axis=1) == y))
    return {"correct": correct, "accuracy": correct / len(y)}


def _arm(setting, base, target, out, max_bytes):
    # This boundary deliberately has no access to evaluation examples or labels.
    require(isinstance(setting, dict) and isinstance(setting.get("codec"), str), "invalid encoder setting")
    setting = dict(setting)
    if isinstance(setting.get("ranks"), Mapping):
        setting["ranks"] = dict(setting["ranks"])
    codec = setting["codec"]
    options = {
        "dense": set(),
        "xor-bytes-v1": set(),
        "task-vector-v1": set(),
        "grouped-int-v1": {"bits", "group_size"},
        "low-rank-v1": {"rank"},
        "mixed-rank-v1": {"budget_bytes", "max_rank", "ranks"},
    }
    require(codec in options and setting.keys() <= options[codec] | {"codec"}, "unsupported encoder setting")
    if codec == "dense":
        size = target.stat().st_size
        return checkpoint(target, max_bytes)[1], {"cold_bytes": size, "incremental_bytes": size, "settings": setting}
    if codec == "mixed-rank-v1":
        params = {k: v for k, v in setting.items() if k != "codec"}
        receipt = encode_mixed_rank(base, target, out, max_bytes=max_bytes, **params)
    else:
        settings = {"bits": 4, "group_size": 64} | setting if codec == "grouped-int-v1" else setting
        require(all(v is not None for v in settings.values()), "expected concrete encoder settings")
        receipt = encode(base, target, out, max_bytes=max_bytes, **settings)
        setting = settings
    total = sum(f.stat().st_size for f in out.iterdir())
    require(total == receipt["cold_bytes"], "incorrect serialized cost")
    dest = out.with_suffix(".safetensors")
    decode(base, out / "manifest.json", dest, max_bytes=max_bytes)
    return checkpoint(dest, max_bytes)[1], {
        "cold_bytes": total,
        "incremental_bytes": total - base.stat().st_size,
        "settings": setting,
        "manifest_sha256": receipt["manifest_sha256"],
        **({"ranks": receipt["ranks"]} if codec == "mixed-rank-v1" else {}),
    }


def _classifier_inputs(original, wanted, inputs, labels):
    require(original.keys() == wanted.keys() == {"weight", "bias"}, "expected weight and bias tensors")
    for name, t in wanted.items():
        a = original[name]
        require((a.dtype, a.shape) == (t.dtype, t.shape), "incompatible classifier checkpoints")
        values(a)
        values(t)
    shape = wanted["weight"].shape
    require(
        len(shape) == 2 and shape[0] >= 2 and wanted["bias"].shape == (shape[0],),
        "expected multiclass affine classifier",
    )
    # Validate before dtype inference. Mixed lists otherwise silently turn
    # booleans into 0/1 or lose a low integer bit before the probe is hashed.
    if isinstance(inputs, np.ndarray):
        if inputs.size and inputs.dtype.kind in "iu":
            require(
                int(inputs.min()) >= -(2**53) and int(inputs.max()) <= 2**53,
                "integer inputs exceed exact float64 range",
            )
        if inputs.dtype.kind == "f":
            require(inputs.dtype.itemsize <= 8, "expected at most float64 inputs")
    else:
        try:
            raw = np.asarray(inputs, dtype=object)
        except (ValueError, TypeError, OverflowError) as exc:
            raise WeightspaceError("invalid classifier inputs") from exc
        for v in raw.flat:
            require(
                type(v) in (int, float)
                or (isinstance(v, np.generic) and v.dtype.kind in "iuf" and v.dtype.itemsize <= 8),
                "expected real classifier inputs",
            )
            if isinstance(v, (int, np.integer)):
                require(abs(int(v)) <= 2**53, "integer inputs exceed exact float64 range")
    x = numeric(inputs, 2, "inputs")
    require(x.shape[1] == shape[1], "input feature dimension mismatch")
    require(
        isinstance(labels, (tuple, list, np.ndarray))
        and (not isinstance(labels, np.ndarray) or labels.ndim == 1)
        and len(labels) == len(x)
        and all(
            (type(v) is int or (isinstance(v, np.integer) and v.dtype.kind in "iu")) and 0 <= v < shape[0]
            for v in labels
        ),
        "expected one valid integer class index per case",
    )
    return x, np.array(labels, dtype="<i8")


@_public_io
def evaluate(base, target, inputs, labels, *, settings, max_bytes=MAX_FILE_BYTES):
    """Measure physical storage, reconstruction error and independent label accuracy."""
    require(isinstance(settings, list) and 1 <= len(settings) <= 128, "expected 1 to 128 encoder settings")
    base_raw, original = checkpoint(base, max_bytes)
    target_raw, wanted = checkpoint(target, max_bytes)
    x, y = _classifier_inputs(original, wanted, inputs, labels)
    rows = []
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # Read each input once. Every codec sees the same checkpoint bytes.
        source = root / "base.safetensors"
        goal = root / "target.safetensors"
        source.write_bytes(base_raw)
        goal.write_bytes(target_raw)
        for setting in settings:
            with tempfile.TemporaryDirectory(dir=root) as arm:
                model, row = _arm(setting, source, goal, Path(arm) / "bundle", max_bytes)
            try:
                loss = math.fsum(_error(model[k], v) for k, v in wanted.items())
            except OverflowError as exc:
                raise WeightspaceError("total squared error exceeds float64") from exc
            rows.append({**row, "reconstructed": identity(model), "squared_error": loss, **_score(model, x, y)})
    return {
        "schema": "weightspace-evaluation/v1",
        "identities": {"base": identity(original), "target": identity(wanted)},
        "cases": len(y),
        "evaluation_sha256": sha(x.astype("<f8", copy=False).tobytes() + y.tobytes()),
        "target": _score(wanted, x, y),
        "rows": rows,
        "frontiers": {k: _frontier(rows, k) for k in ("cold_bytes", "incremental_bytes")},
    }
