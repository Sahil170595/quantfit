"""Trim, elect by signed mass and merge only aligned nonzero coordinates."""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping
from fractions import Fraction

import numpy as np

from quantfit.bundle_transport import _publish_archive

from ._donors import _delta, _donors
from ._tensors import MAX_FILE_BYTES, identity, require, serialize, sha
from ._vectors import apply
from .codec import _public_io


def _number(value):
    return type(value) in (int, float) and abs(value) <= sys.float_info.max


def _combine(trimmed, weights):
    with np.errstate(over="ignore", invalid="ignore"):
        mass = trimmed * weights
        election = mass.sum(axis=0)
        amplitude = abs(mass).sum(axis=0)
    require(np.isfinite(amplitude).all(), "weighted task mass exceeds float64")
    require(np.all((mass != 0) | (trimmed == 0)), "weighted task mass underflows float64")
    conflicts = (trimmed > 0).any(axis=0) & (trimmed < 0).any(axis=0)
    # A small donor between opposed large updates can disappear in a naive sum.
    uncertain = conflicts & (abs(election) <= (len(weights) * np.finfo(float).eps) * amplitude)
    for index in np.flatnonzero(uncertain):
        election[index] = math.fsum(mass[:, index])
    aligned = ((trimmed > 0) & (election > 0)) | ((trimmed < 0) & (election < 0))
    numerator = np.where(aligned, mass, 0).sum(axis=0)
    with np.errstate(over="ignore"):
        denominator = np.where(aligned, weights, 0).sum(axis=0)
    require(np.isfinite(denominator).all(), "aligned weights exceed float64")
    merged = np.divide(numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0)
    counts = {
        "conflicting": int(conflicts.sum()),
        "tied_mass": int((conflicts & (election == 0)).sum()),
        "all_zero": int((amplitude == 0).sum()),
        "merged_nonzero": int((merged != 0).sum()),
    }
    return merged, counts


@_public_io
def merge_ties(base, donors, out, *, keep=0.2, weights=None, scale=1.0, max_bytes=MAX_FILE_BYTES) -> dict:
    """Write a standalone TIES checkpoint. Keep a global fraction per donor."""
    require(_number(keep) and 0 <= keep <= 1, "keep must be a fraction in [0, 1]")
    require(_number(scale), "scale must be finite")
    original, models, names, ids = _donors(base, donors, max_bytes)
    if weights is None:
        weights = dict.fromkeys(models, 1.0)
    require(isinstance(weights, Mapping) and weights.keys() == models.keys(), "weights must cover every donor")
    require(all(_number(w) and w > 0 for w in weights.values()), "expected positive finite weights")
    ordered = {k: float(weights[k]) for k in models}
    size = sum(math.prod(original[k].shape) for k in names)
    kept = math.ceil(Fraction(str(keep)) * size)
    trimmed = np.empty((len(models), size), dtype=np.float64)
    for row, model in zip(trimmed, models.values()):
        row[:] = np.concatenate([_delta(original[k], model[k]).ravel() for k in names])
        if kept < size:
            row[np.argsort(-abs(row), kind="stable")[kept:]] = 0
    merged, counts = _combine(trimmed, np.array(list(ordered.values()))[:, None])
    result = dict(original)
    start = 0
    for name in names:
        a = original[name]
        stop = start + math.prod(a.shape)
        d = merged[start:stop].reshape(a.shape)
        if np.any(d):
            result[name] = apply(a, d, float(scale))
        start = stop
    raw = serialize(result)
    require(len(raw) <= max_bytes, "merged checkpoint exceeds byte budget")
    _publish_archive(str(out), raw, ())
    return {
        "codec": "ties-merge-v1",
        "identities": {**ids, "merged": identity(result)},
        "sha256": sha(raw),
        "bytes": len(raw),
        "keep": keep,
        "retained_slots_per_donor": kept,
        "coordinates": size,
        "weights": ordered,
        "scale": scale,
        **counts,
    }
