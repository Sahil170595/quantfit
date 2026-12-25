"""Pairwise task-vector diagnostics, before any merge or model inference."""

from __future__ import annotations

from collections.abc import Mapping
from itertools import combinations

import numpy as np

from ._tensors import MAX_FILE_BYTES, WeightspaceError, checkpoint, identity, require
from ._vectors import FLOAT, values
from .codec import _public_io


def _donors(base, donors, max_bytes):
    require(isinstance(donors, Mapping) and 2 <= len(donors) <= 64, "expected 2 to 64 named donors")
    require(all(isinstance(k, str) and k.strip() for k in donors), "expected nonempty donor names")
    _, original = checkpoint(base, max_bytes)
    names = sorted(k for k, v in original.items() if v.dtype in FLOAT or v.dtype == "BF16")
    require(bool(names), "base has no floating tensors")
    models = {}
    for label in sorted(donors):
        _, model = checkpoint(donors[label], max_bytes)
        require(model.keys() == original.keys(), "incompatible donor inventory")
        for key, a in original.items():
            b = model[key]
            require((a.dtype, a.shape) == (b.dtype, b.shape), f"incompatible layout for {key}")
            if a.dtype not in FLOAT and a.dtype != "BF16":
                require(b.data == a.data, f"changed non-floating buffer {key}")
        models[label] = model
    ids = {"base": identity(original), "donors": {label: identity(model) for label, model in models.items()}}
    return original, models, names, ids


def _delta(a, b):
    with np.errstate(over="ignore", invalid="ignore"):
        d = values(b) - values(a)
    require(np.isfinite(d).all(), "task delta exceeds float64 range")
    return d


def _describe(delta, rank):
    peak = np.max(abs(delta), initial=0.0)
    if not peak:
        return None, None, "zero"
    # Independently rescale before squaring. Keep raw deltas for support tests.
    scaled = delta / peak
    unit = scaled.ravel() / np.linalg.norm(scaled.ravel())
    if scaled.ndim != 2:
        return unit, None, "nonmatrix"
    try:
        u, s, vt = np.linalg.svd(scaled, full_matrices=False)
    except np.linalg.LinAlgError as exc:
        raise WeightspaceError("task SVD did not converge") from exc
    tol = np.finfo(float).eps * max(delta.shape) * s[0]
    k = min(rank, int(np.count_nonzero(s > tol)))
    if k < len(s) and s[k - 1] - s[k] <= tol:
        return unit, None, "tied_cutoff"
    return unit, (u[:, :k], vt[:k].T), "defined"


def _compare(x, y, a, b):
    joint = (x != 0) & (y != 0)
    count = int(joint.sum())
    opposed = int((joint & (np.signbit(x) != np.signbit(y))).sum())
    cosine = left = right = None
    if a[0] is not None and b[0] is not None:
        cosine = float(np.clip(a[0] @ b[0], -1, 1))
    if a[1] is not None and b[1] is not None:
        left, right = (
            float(np.clip(np.sum((p.T @ q) ** 2) / max(p.shape[1], q.shape[1]), 0, 1)) for p, q in zip(a[1], b[1])
        )
    return {
        "cosine": cosine,
        "alignment_tolerance": float(8 * np.finfo(float).eps * max(x.size, 1)),
        "joint_nonzero": count,
        "opposed": opposed,
        "sign_disagreement": opposed / count if count else None,
        "left_overlap": left,
        "right_overlap": right,
        "subspaces": [a[2], b[2]],
        "effective_ranks": [d[1][0].shape[1] if d[1] is not None else None for d in (a, b)],
    }


@_public_io
def interference(base, donors, *, rank: int = 1, max_bytes: int = MAX_FILE_BYTES) -> dict:
    """Compare each pair of named local checkpoints relative to the common base."""
    require(type(rank) is int and rank > 0, "rank must be a positive integer")
    original, models, names, ids = _donors(base, donors, max_bytes)
    rows = []
    for key in names:
        updates = {label: _delta(original[key], model[key]) for label, model in models.items()}
        info = {label: _describe(d, rank) for label, d in updates.items()}
        for i, j in combinations(models, 2):
            metrics = _compare(updates[i], updates[j], info[i], info[j])
            rows.append({"tensor": key, "donors": [i, j], **metrics})
    return {
        "schema": "task-interference/v1",
        "rank": rank,
        "identities": ids,
        "rows": rows,
        "negative_alignment": [
            {"tensor": row["tensor"], "donors": row["donors"]}
            for row in rows
            if row["cosine"] is not None and row["cosine"] < -row["alignment_tolerance"]
        ],
    }
