"""Exact rate allocation across independently serialized SVD layers."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from . import _lowrank, _vectors
from ._tensors import (
    MAX_FILE_BYTES,
    SCHEMA,
    WeightspaceError,
    canonical,
    checkpoint,
    identity,
    records,
    require,
    serialize,
    unpack,
)
from .codec import _artifacts, _public_io, file_record, manifest_bytes, publish

DECLARATION = {"id": "mixed-rank-v1", "exact": False, "parameters": {"nonmatrix": "dense-f64"}}


@dataclass(frozen=True)
class _Choice:
    rank: int
    error: float
    cost: int

    def record(self):
        return {"rank": self.rank, "squared_error": self.error}


def _error(restored, target):
    with np.errstate(over="ignore", invalid="ignore"):
        diff = _vectors.values(restored) - _vectors.values(target)
        loss = float(np.sum(np.square(diff)))
    require(math.isfinite(loss) and (loss > 0 or not np.any(diff)), "squared error outside float64 range")
    return loss


def _factors(left, right, k):
    return serialize({"left": _lowrank.tensor(left[:, :k]), "right": _lowrank.tensor(right[:k])})


def _options(delta, a, b, limit, fixed, max_bytes):
    try:
        u, s, vh = np.linalg.svd(_vectors.values(delta), full_matrices=False)
    except np.linalg.LinAlgError as exc:
        raise WeightspaceError("rank allocation SVD did not converge") from exc
    stop = min(len(s), limit) if limit is not None else len(s)
    if fixed is not None:
        require(type(fixed) is int and 0 <= fixed <= stop, "rank outside matrix dimensions")
        stop = fixed
    left = u[:, :stop] * s[:stop]
    right = vh[:stop]
    current = np.zeros(delta.shape)
    choices = []
    for k in range(stop + 1):
        if k:
            current += np.outer(left[:, k - 1], right[k - 1])
        if fixed is not None and k != fixed:
            continue
        try:
            error = _error(_vectors.apply(a, current, 1.0), b)
        except WeightspaceError:
            if fixed is not None:
                raise
            continue
        size = len(_factors(left, right, k))
        if size > max_bytes:
            continue
        # Only these integer/float fields and payload bytes vary. File digests
        # have fixed width, even when the actual matrix or reconstruction changes.
        cost = size + len(str(size)) + len(str(k)) + len(str(error))
        choices.append(_Choice(k, error, cost))
    require(bool(choices), "no representable rank fits the component byte limit")
    return (left, right), choices


def _select(options, available):
    # Keep the best rank tuple for a given cost, then discard states dominated
    # by cheaper ones. Exact sums avoid losing small layer differences to rounding.
    states = {0: (Fraction(0), ())}
    for choices in options:
        candidates = {}
        for choice in choices:
            loss = Fraction(choice.error)
            for cost, (total, prefix) in states.items():
                amount = cost + choice.cost
                if amount > available:
                    continue
                value = (total + loss, prefix + (choice.rank,))
                if amount not in candidates or value < candidates[amount]:
                    candidates[amount] = value
        states = {}
        best = None
        for cost in sorted(candidates):
            if best is None or candidates[cost][0] < best:
                states[cost] = candidates[cost]
                best = candidates[cost][0]
    return min((loss, cost, ranks) for cost, (loss, ranks) in states.items())


@_public_io
def encode_mixed_rank(base, target, out, *, budget_bytes=None, ranks=None, max_rank=None, max_bytes=MAX_FILE_BYTES):
    """Minimize measured squared error within an on-disk budget, or encode a fixed map."""
    require((ranks is None) != (budget_bytes is None), "supply a byte budget or a fixed rank map")
    if ranks is None:
        require(type(budget_bytes) is int and budget_bytes >= 0, "expected nonnegative byte budget")
        require(max_rank is None or (type(max_rank) is int and max_rank >= 0), "invalid max_rank")
    else:
        require(isinstance(ranks, Mapping) and max_rank is None, "fixed ranks require a map and no max_rank")
    raw, original = checkpoint(base, max_bytes)
    _, wanted = checkpoint(target, max_bytes)
    require(bool(original) and original.keys() == wanted.keys(), "incompatible or empty tensor inventory")
    changes, meta, _ = _vectors.extract(original, wanted)
    matrices = sorted(name for name, t in changes.items() if len(t.shape) == 2)
    if ranks is not None:
        require(
            ranks.keys() == set(matrices) and all(type(v) is int for v in ranks.values()),
            "expected all changed matrix ranks",
        )
    dense = {name: t for name, t in changes.items() if len(t.shape) != 2}
    dense_raw = serialize(dense)
    require(len(dense_raw) <= max_bytes, "dense component exceeds byte limit")
    reconstructed = dict(original)
    dense_errors = []
    for name, t in dense.items():
        reconstructed[name] = _vectors.apply(original[name], _vectors.values(t), 1.0)
        dense_errors.append(_error(reconstructed[name], wanted[name]))
    factors = {}
    options = {}
    for name in matrices:
        factors[name], options[name] = _options(
            changes[name], original[name], wanted[name], max_rank, None if ranks is None else ranks[name], max_bytes
        )

    def bundle(selected):
        files = {"base.safetensors": raw, "dense.safetensors": dense_raw}
        roles = ["base", "dense"]
        errors = {}
        for i, (name, c) in enumerate(zip(matrices, selected)):
            left, right = factors[name]
            files[f"matrix.{i}.safetensors"] = _factors(left, right, c.rank)
            roles.append(f"matrix.{i}")
            update = _lowrank.product(left[:, : c.rank], right[: c.rank])
            reconstructed[name] = _vectors.apply(original[name], update, 1.0)
            errors[name] = c.record()
        document = {
            "schema": SCHEMA,
            "codec": DECLARATION,
            "identities": {
                "base": identity(original),
                "target": identity(wanted),
                "reconstructed": identity(reconstructed),
            },
            "files": [file_record(key, data, role, ["decode"]) for (key, data), role in zip(files.items(), roles)],
            "tensors": records(wanted),
            "metadata": {"unchanged": meta["unchanged"], "matrix_errors": errors},
        }
        return document, files, len(manifest_bytes(document)) + sum(map(len, files.values()))

    selected = [min(opts, key=lambda c: c.cost) for opts in options.values()]
    document, files, minimum = bundle(selected)
    if budget_bytes is not None:
        require(budget_bytes >= minimum, f"infeasible budget, minimum cold bytes = {minimum}")
        constant = minimum - sum(c.cost for c in selected)
        _, variable, chosen = _select(options.values(), budget_bytes - constant)
        selected = [next(c for c in opts if c.rank == k) for opts, k in zip(options.values(), chosen)]
        document, files, actual = bundle(selected)
        require(actual == constant + variable and actual <= budget_bytes, "serialized cost diverged from allocation")
    try:
        loss = math.fsum([*dense_errors, *(c.error for c in selected)])
    except OverflowError as exc:
        raise WeightspaceError("total squared error exceeds float64 range") from exc
    receipt = publish(out, document, files)
    return {
        **receipt,
        "squared_error": loss,
        "ranks": {name: c.rank for name, c in zip(matrices, selected)},
        "budget_bytes": budget_bytes,
        "minimum_cold_bytes": minimum if budget_bytes is not None else None,
    }


def restore_mixed(base, path, doc, scale, max_bytes):
    require(canonical(doc["codec"]) == canonical(DECLARATION), "invalid mixed-rank declaration")
    meta = doc.get("metadata")
    require(isinstance(meta, dict) and isinstance(meta.get("matrix_errors"), dict), "missing matrix errors")
    errors = meta["matrix_errors"]
    _, original = checkpoint(base, max_bytes)
    require(len(errors) <= len(original), "unexpected matrix count")
    roles = ("base", "dense", *(f"matrix.{i}" for i in range(len(errors))))
    files = _artifacts(doc, path.parent, max_bytes, roles=roles)
    ids = doc.get("identities")
    require(
        isinstance(ids, dict) and ids.get("base") == identity(original) == identity(unpack(files["base"])),
        "wrong decode base",
    )
    changes = unpack(files["dense"])
    require(all(len(t.shape) != 2 for t in changes.values()), "unexpected dense matrix")
    for i, name in enumerate(sorted(errors)):
        require(name in original and len(original[name].shape) == 2, "unknown matrix")
        m, n = original[name].shape
        row = errors[name]
        require(isinstance(row, dict), "invalid matrix record")
        k, error = row.get("rank"), row.get("squared_error")
        require(
            type(k) is int and 0 <= k <= min(m, n) and type(error) is float and error >= 0,
            "invalid matrix rank or error",
        )
        pair = unpack(files[f"matrix.{i}"])
        require(pair.keys() == {"left", "right"}, "missing matrix factor")
        left, right = pair["left"], pair["right"]
        require(
            left.dtype == right.dtype == "F64" and left.shape == (m, k) and right.shape == (k, n),
            "invalid matrix factors",
        )
        changes[name] = _lowrank.tensor(_lowrank.product(_vectors.values(left), _vectors.values(right)))
    return _vectors.restore(original, changes, doc, scale)
