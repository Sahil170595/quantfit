"""Grouped task codes with one optional shared, quantized task mean."""

from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

from quantfit.bundle import _read
from quantfit.bundle_transport import _publish_archive

from . import _lowbit
from ._donors import _delta, _donors
from ._tensors import (
    MAX_FILE_BYTES,
    MAX_MANIFEST_BYTES,
    SCHEMA,
    Tensor,
    canonical,
    checkpoint,
    identity,
    read_json,
    require,
    serialize,
    sha,
    unpack,
)
from ._vectors import FLOAT, apply, values
from .codec import _artifacts, _public_io, file_record, publish

RESIDUAL = "residual-grouped-int-v1"


def _declaration(bits, group_size, shared_bits, shared_group_size):
    params = _lowbit.parameters(bits, group_size)
    _lowbit.parameters(bits if shared_bits is None else shared_bits, shared_group_size)
    params.update(shared_bits=0 if shared_bits is None else shared_bits, shared_group_size=shared_group_size)
    return {"id": RESIDUAL, "exact": False, "parameters": params}


def _mean(deltas):
    # Recover small residuals on opposed donors without a Python loop over
    # every coordinate in the common case.
    with np.errstate(over="ignore", invalid="ignore"):
        avg = deltas.mean(axis=0)
        peak = np.max(abs(deltas), axis=0)
    retry = ~np.isfinite(avg) | ((peak > 0) & (abs(avg) <= len(deltas) * np.finfo(float).eps * peak))
    for index in np.flatnonzero(retry):
        column = deltas[:, index]
        try:
            avg[index] = math.fsum(column) / len(column)
        except OverflowError:
            avg[index] = math.fsum(column / peak[index]) / len(column) * peak[index]
    require(np.isfinite(avg).all(), "invalid shared mean")
    return avg


def _store(payload, prefix, index, flat, bits, group):
    require(np.isfinite(flat).all(), "offset exceeds float64 range")
    codes, packed, scales = _lowbit.quantize(flat, bits, group)
    payload[f"{prefix}.codes.{index}"] = Tensor("U8", packed.shape, packed.tobytes())
    payload[f"{prefix}.scales.{index}"] = Tensor("F64", scales.shape, scales.tobytes())
    return _lowbit._expand(codes, scales, group, flat.shape)


def _charge(payload, prefix, items, bits):
    codes = sum(len(t.data) for k, t in payload.items() if k.startswith(prefix + ".codes."))
    scales = sum(len(t.data) for k, t in payload.items() if k.startswith(prefix + ".scales."))
    return {"code_bytes": codes, "scale_bytes": scales, "padding_bits": 8 * codes - bits * items}


@_public_io
def encode_residual(
    base, donors, out, *, bits=4, group_size=64, shared_bits=8, shared_group_size=64, max_bytes=MAX_FILE_BYTES
) -> dict:
    """Encode multiple updates together. Set shared_bits=None for the direct baseline."""
    declaration = _declaration(bits, group_size, shared_bits, shared_group_size)
    original, models, names, ids = _donors(base, donors, max_bytes)
    restored = {label: dict(original) for label in models}
    errors = dict.fromkeys(models, 0.0)
    payload = {}
    items = 0
    for index, name in enumerate(names):
        a = original[name]
        deltas = np.stack([_delta(a, model[name]).ravel() for model in models.values()])
        items += deltas.shape[1]
        shared = 0.0
        if shared_bits is not None:
            shared = _store(payload, "shared", index, _mean(deltas), shared_bits, shared_group_size)
        for i, label in enumerate(models):
            with np.errstate(over="ignore"):
                offset = _store(payload, f"offset.{i}", index, deltas[i] - shared, bits, group_size)
                result = apply(a, (shared + offset).reshape(a.shape), 1.0)
                error = np.max(abs(values(result) - values(models[label][name])), initial=0.0)
            require(np.isfinite(error), "nonfinite reconstruction error")
            restored[label][name] = result
            errors[label] = max(errors[label], float(error))
    ids["reconstructed"] = {k: identity(v) for k, v in restored.items()}
    files = {"base.safetensors": serialize(original), "delta.safetensors": serialize(payload)}
    require(max(map(len, files.values())) <= max_bytes, "serialized component exceeds byte budget")
    manifest = {
        "schema": SCHEMA,
        "codec": declaration,
        "identities": ids,
        "files": [
            file_record(name, raw, role, ["decode"]) for (name, raw), role in zip(files.items(), ("base", "payload"))
        ],
    }
    receipt = publish(out, manifest, files)
    return {
        **receipt,
        "max_abs_error": errors,
        "accounting": {
            "base_bytes": len(files["base.safetensors"]),
            "manifest_bytes": receipt["cold_bytes"] - sum(map(len, files.values())),
            "payload_header_bytes": len(files["delta.safetensors"]) - sum(len(t.data) for t in payload.values()),
            "shared": _charge(payload, "shared", items, shared_bits or 0),
            "offsets": {k: _charge(payload, f"offset.{i}", items, bits) for i, k in enumerate(models)},
        },
    }


def _read_block(payload, prefix, layout, bits, group):
    entries = {k.removeprefix(prefix + "."): payload.pop(k) for k in list(payload) if k.startswith(prefix + ".")}
    return _lowbit.unpack(layout, entries, {"unchanged": []}, bits, group)


@_public_io
def decode_residual(base, artifact, out, *, donor, max_bytes=MAX_FILE_BYTES) -> dict:
    """Verify a shared package and write a standalone checkpoint for one donor."""
    path = Path(artifact)
    doc = read_json(_read(path, MAX_MANIFEST_BYTES))
    selected = _restore_residual(base, path, doc, donor, max_bytes)
    raw = serialize(selected)
    require(len(raw) <= max_bytes, "restored checkpoint exceeds byte budget")
    _publish_archive(str(out), raw, ())
    return {
        "codec": RESIDUAL,
        "donor": donor,
        "reconstructed": identity(selected),
        "bytes": len(raw),
        "sha256": sha(raw),
    }


def _restore_residual(base, path, doc, donor, max_bytes):
    declaration = doc.get("codec")
    require(doc.get("schema") == SCHEMA and isinstance(declaration, dict), "invalid residual manifest")
    p = declaration.get("parameters")
    require(isinstance(p, dict), "missing residual parameters")
    expected = _declaration(
        p.get("bits"), p.get("group_size"), p.get("shared_bits") or None, p.get("shared_group_size")
    )
    require(canonical(declaration) == canonical(expected), "unsupported residual declaration")
    _, original = checkpoint(base, max_bytes)
    files = _artifacts(doc, path.parent, max_bytes)
    ids = doc.get("identities")
    require(
        isinstance(ids, dict) and ids.get("base") == identity(original) == identity(unpack(files["base"])),
        "wrong decode base",
    )
    targets, restored = ids.get("donors"), ids.get("reconstructed")
    require(
        isinstance(targets, dict)
        and isinstance(restored, dict)
        and restored.keys() == targets.keys()
        and 2 <= len(targets) <= 64
        and all(name.strip() and isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v) for name, v in targets.items()),
        "invalid residual identities",
    )
    require(isinstance(donor, str) and donor in targets, "unknown donor")
    layout = {k: v for k, v in original.items() if v.dtype in FLOAT or v.dtype == "BF16"}
    require(bool(layout), "base has no floating tensors")
    payload = unpack(files["payload"])
    shared = {}
    if p["shared_bits"]:
        shared = _read_block(payload, "shared", layout, p["shared_bits"], p["shared_group_size"])
    for i, label in enumerate(sorted(targets)):
        offset = _read_block(payload, f"offset.{i}", layout, p["bits"], p["group_size"])
        result = dict(original)
        for name, t in layout.items():
            with np.errstate(over="ignore"):
                update = values(offset[name]) + (values(shared[name]) if shared else 0.0)
            result[name] = apply(t, update, 1.0)
        require(identity(result) == restored[label], "residual reconstruction commitment mismatch")
        if label == donor:
            selected = result
    require(not payload, "unexpected residual payload tensors")
    return selected
