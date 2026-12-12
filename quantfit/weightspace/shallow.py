"""Learn complete binary ReLU recipients from symmetry-invariant donor moments."""

from collections.abc import Mapping
from pathlib import Path

import numpy as np

from quantfit.bundle_transport import _publish_archive

from . import _regression
from ._tensors import MAX_FILE_BYTES, checkpoint, identity, require
from ._vectors import values
from .codec import _public_io
from .head import load_spec, numeric

SCHEMA = "quantfit-shallow-encoder/v1"
KEYS = ("w1", "b1", "w2", "b2")


def _net(source):
    if isinstance(source, (str, Path)):
        _, tensors = checkpoint(source, MAX_FILE_BYTES)
        source = {k: values(v) for k, v in tensors.items()}
    require(isinstance(source, Mapping) and set(source) == set(KEYS), "expected w1, b1, w2, b2")
    net = {k: numeric(source[k], 2 if k == "w1" else 1, k) for k in KEYS}
    h, d = net["w1"].shape
    require(net["b1"].shape == net["w2"].shape == (h,) and net["b2"].shape == (1,), "invalid binary shallow layout")
    require(d <= 512, "supported input width is at most 512")
    return net


def _features(net):
    v = np.column_stack((net["w1"], net["b1"]))
    u = net["w2"]
    # Normalize the direction before taking its norm to avoid squaring a large raw weight.
    peaks = np.max(np.abs(v), axis=1, keepdims=True)
    bounded = np.divide(v, peaks, out=np.zeros_like(v), where=peaks != 0)
    norms = np.linalg.norm(bounded, axis=1, keepdims=True)
    direction = np.divide(bounded, norms, out=np.zeros_like(v), where=norms != 0)
    weighted = u[:, None] * v
    # Sort invariant per-unit contributions. Permuting or rescaling a hidden unit
    # by an exact power of two preserves summation order and avoids order-dependent cancellation.
    keys = np.column_stack((direction, weighted))
    order = np.lexsort(keys.T[::-1])
    weighted, direction = weighted[order], direction[order]
    first = np.sum(weighted * 0.5, axis=0)
    first[-1] += net["b2"][0]
    second = weighted.T @ direction
    i, j = np.triu_indices(v.shape[1])
    result = np.r_[first, second[i, j] * np.where(i == j, 1.0, np.sqrt(2.0))]
    require(np.isfinite(result).all(), "nonfinite invariant moments")
    return result


@_public_io
def shallow_features(checkpoint):
    """Return signed first and upper-triangular angular moments, including both biases."""
    return _features(_net(checkpoint))


def _flat(net):
    return np.concatenate([net[k].ravel() for k in KEYS])


def _unflatten(flat, h, d):
    sizes = [h * d, h, h, 1]
    require(flat.size == sum(sizes), "incorrect predicted parameter count")
    w, b, u, c = np.split(flat, np.cumsum(sizes)[:-1])
    return {"w1": w.reshape(h, d), "b1": b, "w2": u, "b2": c}


@_public_io
def fit_shallow_encoder(pairs, out, *, held_out_families, ridge=1.0e-3):
    """Fit complete recipient parameters from paired archived donor invariants."""
    require(
        isinstance(pairs, list)
        and len(pairs) >= 2
        and all(isinstance(p, dict) and p.keys() == {"family", "donor", "recipient"} for p in pairs),
        "expected complete paired shallow networks",
    )
    training = [p["family"] for p in pairs]
    _regression.families(training, held_out_families)
    features, targets = [], []
    recipient_shape = None
    for p in pairs:
        donor, rec = _net(p["donor"]), _net(p["recipient"])
        h, d = rec["w1"].shape
        require(
            donor["w1"].shape[1] == d
            and donor["w1"].shape[0] > h
            and (recipient_shape is None or recipient_shape == (h, d)),
            "recipient shape must be fixed and strictly narrower",
        )
        recipient_shape = (h, d)
        feature = _features(donor)
        require(
            not any(np.allclose(feature, old, rtol=1.0e-12, atol=1.0e-12) for old in features),
            "duplicate donor invariants in source archive",
        )
        features.append(feature)
        targets.append(_flat(rec))
    doc = {
        "schema": SCHEMA,
        "training_families": sorted(set(training)),
        "held_out_families": held_out_families,
        "recipient_shape": list(recipient_shape),
        "source_features": [row.tolist() for row in features],
        "ridge": ridge,
        "predictor": _regression.fit(features, targets, ridge),
    }
    return dict(_regression.write_model(out, doc), source_pairs=len(pairs), recipient_parameters=len(targets[0]))


@_public_io
def decode_shallow(encoder, donor, out, *, family):
    """Predict and atomically publish all four arrays of a standalone float32 binary classifier."""
    doc = load_spec(encoder)
    require(doc.get("schema") == SCHEMA and isinstance(doc.get("training_families"), list), "invalid shallow encoder")
    held = doc.get("held_out_families")
    _regression.families(doc["training_families"], held)
    require(isinstance(family, str) and family in held, "target family was not held out")
    shape = doc.get("recipient_shape")
    require(
        isinstance(shape, list) and len(shape) == 2 and all(type(d) is int and d > 0 for d in shape),
        "invalid recipient shape",
    )
    net = _net(donor)
    h, d = shape
    require(net["w1"].shape[1] == d and net["w1"].shape[0] > h, "target donor/recipient shape mismatch")
    feature = _features(net)
    seen = numeric(doc.get("source_features"), 2, "archived invariant features")
    require(seen.shape[1] == len(feature), "archived feature widths disagree")
    require(
        not np.any(np.all(np.isclose(feature, seen, rtol=1.0e-12, atol=1.0e-12), axis=1)),
        "target donor used in archive",
    )
    flat = _regression.project(doc.get("predictor"), feature).astype("<f4")
    require(np.isfinite(flat).all(), "recipient parameters exceed float32 range")
    arrays = _unflatten(flat, h, d)
    raw, tensors = checkpoint(arrays, MAX_FILE_BYTES)
    _publish_archive(str(out), raw, ())
    return {
        "codec": "shallow-relu-f32",
        "family": family,
        "target_queries": 0,
        "logical_sha256": identity(tensors),
        "recipient_parameters": len(flat),
        "size_bytes": len(raw),
    }


@_public_io
def predict_shallow(checkpoint, inputs):
    """Evaluate standalone binary logits with float64 accumulation and a zero decision threshold."""
    n = _net(checkpoint)
    x = numeric(inputs, 2, "shallow inputs")
    require(x.shape[1] == n["w1"].shape[1], "input width disagrees with checkpoint")
    scores = np.maximum(x @ n["w1"].T + n["b1"], 0) @ n["w2"] + n["b2"][0]
    require(np.isfinite(scores).all(), "nonfinite shallow logits")
    return {"logits": scores.tolist(), "classes": (scores >= 0).astype(int).tolist()}
