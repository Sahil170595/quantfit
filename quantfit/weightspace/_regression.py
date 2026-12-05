"""Finite affine ridge regression across archived checkpoints."""

import math

import numpy as np

from ._tensors import MAX_MANIFEST_BYTES, WeightspaceError, canonical, require, sha
from .head import numeric


def fit(inputs, outputs, penalty):
    require(
        type(penalty) in (float, int) and math.isfinite(penalty) and penalty > 0, "ridge must be finite and positive"
    )
    x, y = numeric(inputs, 2, "archive features"), numeric(outputs, 2, "archive recipients")
    require(len(x) == len(y) and len(x) >= 2, "at least two paired observations required")
    mx, my = x.mean(axis=0), y.mean(axis=0)
    try:
        u, s, v = np.linalg.svd(x - mx, full_matrices=False)
    except np.linalg.LinAlgError as exc:
        raise WeightspaceError("dictionary SVD failed") from exc
    gains = np.zeros_like(s)
    active = s > 0
    gains[active] = 1 / (s[active] + penalty / s[active])
    matrix = (v.T * gains) @ (u.T @ (y - my))
    offset = my - mx @ matrix
    require(np.isfinite(matrix).all() and np.isfinite(offset).all(), "nonfinite fitted predictor")
    return {"matrix": matrix.tolist(), "offset": offset.tolist()}


def project(fit, features):
    require(isinstance(fit, dict) and fit.keys() == {"matrix", "offset"}, "invalid fitted predictor")
    matrix = numeric(fit["matrix"], 2, "dictionary matrix")
    offset = numeric(fit["offset"], 1, "dictionary offset")
    require(features.shape[-1] == matrix.shape[0] and len(offset) == matrix.shape[1], "dictionary dimensions disagree")
    result = features @ matrix + offset
    require(np.isfinite(result).all(), "nonfinite predicted parameters")
    return result


def fingerprint(arr):
    return sha(canonical(list(arr.shape)) + arr.astype("<f8", copy=False).tobytes())


def write_model(out, doc):
    from quantfit.bundle_transport import _publish_archive

    raw = canonical(doc)
    require(len(raw) <= MAX_MANIFEST_BYTES, "fitted model exceeds size limit")
    _publish_archive(str(out), raw, ())
    return {"codec": doc["schema"], "sha256": sha(raw), "model_bytes": len(raw)}


def families(training, held):
    require(
        isinstance(held, list) and held and all(isinstance(x, str) and x for x in held) and len(set(held)) == len(held),
        "invalid held-out families",
    )
    require(
        training and all(isinstance(x, str) and x for x in training) and set(training).isdisjoint(held),
        "training and held-out families must be disjoint",
    )
