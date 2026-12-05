"""Truncated SVD for changed matrices with lossless float64 vector delta storage."""

from __future__ import annotations

import math

import numpy as np

from ._tensors import Tensor, WeightspaceError, require
from ._vectors import apply, values

LOWRANK = "low-rank-v1"


def parameters(rank):
    require(type(rank) is int and 1 <= rank <= 65536, "rank must be an integer from 1 through 65536")
    return {"rank": rank, "vector_policy": "dense-f64"}


def tensor(array):
    return Tensor("F64", array.shape, array.astype("<f8", copy=False).tobytes())


def product(left, right):
    # Fixed operation order also makes the decode commitment independent of BLAS.
    result = np.zeros((left.shape[0], right.shape[1]), dtype="<f8")
    for k in range(right.shape[0]):
        result += np.outer(left[:, k], right[k])
    require(np.isfinite(result).all(), "nonfinite low-rank reconstruction")
    return result


def pack(original, wanted, changes, metadata, rank):
    payload, errors, reconstructed = {}, {}, dict(original)
    worst = 0.0
    for i, name in enumerate(sorted(changes)):
        delta = values(changes[name])
        require(delta.ndim <= 2, "low-rank updates support matrix, vector and scalar tensors")
        if delta.ndim == 2:
            k = min(rank, *delta.shape)
            try:
                u, s, vh = np.linalg.svd(delta, full_matrices=False)
            except np.linalg.LinAlgError as exc:
                raise WeightspaceError("SVD did not converge") from exc
            left, right = u[:, :k] * s[:k], vh[:k]
            payload[f"left.{i}"], payload[f"right.{i}"] = tensor(left), tensor(right)
            delta = product(left, right)
        else:
            payload[f"dense.{i}"] = changes[name]
        reconstructed[name] = apply(original[name], delta, 1.0)
        error = values(reconstructed[name]) - values(wanted[name])
        worst = max(worst, float(np.max(np.abs(error), initial=0.0)))
        if delta.ndim == 2:
            peak = float(np.max(np.abs(error), initial=0.0))
            norm = peak * float(np.linalg.norm(error / peak)) if peak else 0.0
            require(math.isfinite(norm), "matrix error exceeds float64 range")
            errors[name] = {"rank": k, "frobenius_error": norm, "factor_bytes": left.nbytes + right.nbytes}
    return payload, dict(metadata, matrix_errors=errors, max_abs_error=worst), reconstructed


def unpack(original, payload, metadata, rank):
    require(isinstance(metadata, dict) and isinstance(metadata.get("unchanged"), list), "invalid low-rank metadata")
    unchanged = metadata["unchanged"]
    require(all(isinstance(x, str) for x in unchanged), "invalid unchanged name")
    changes, used, matrices = {}, set(), set()
    errors = metadata.get("matrix_errors")
    require(isinstance(errors, dict), "missing matrix error records")
    for i, name in enumerate(sorted(original.keys() - set(unchanged))):
        shape = original[name].shape
        require(len(shape) <= 2, "invalid low-rank base shape")
        if len(shape) == 2:
            k = min(rank, *shape)
            a, b = f"left.{i}", f"right.{i}"
            require(a in payload and b in payload, "missing low-rank factors")
            left, right = payload[a], payload[b]
            require(
                left.dtype == right.dtype == "F64" and left.shape == (shape[0], k) and right.shape == (k, shape[1]),
                "invalid factor layout",
            )
            m = errors.get(name)
            require(
                isinstance(m, dict)
                and type(m.get("rank")) is int
                and m["rank"] == k
                and type(m.get("factor_bytes")) is int
                and m["factor_bytes"] == len(left.data) + len(right.data)
                and type(m.get("frobenius_error")) in (float, int)
                and math.isfinite(m["frobenius_error"])
                and m["frobenius_error"] >= 0,
                "invalid matrix error record",
            )
            changes[name] = tensor(product(values(left), values(right)))
            used.update([a, b])
            matrices.add(name)
        else:
            key = f"dense.{i}"
            require(key in payload, "missing dense vector or scalar")
            changes[name] = payload[key]
            used.add(key)
    require(payload.keys() == used and errors.keys() == matrices, "low-rank payload inventory mismatch")
    return changes
