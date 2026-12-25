"""Matched 2×2 accuracy contrasts for a weight edit and full-model quantization."""

from __future__ import annotations

import platform
import re
import tempfile
from pathlib import Path

import numpy as np

from quantfit import __version__

from . import _lowbit
from ._tensors import MAX_FILE_BYTES, Tensor, canonical, checkpoint, identity, require, serialize, sha
from .codec import _public_io
from .evaluate import _arm, _classifier_inputs, _score

_KEYS = ("00", "01", "10", "11")
_CONDITIONS = ("base_sha256", "edited_sha256", "quantizer_sha256", "runtime_sha256", "probe_sha256")


def factorial_effects(cells):
    """Check declared conditions and compute accuracy contrasts only on a complete design."""
    require(isinstance(cells, list) and len(cells) <= 4, "expected up to four factorial cells")
    seen = {}
    by_model = {}
    common = None
    quantized = {}
    for cell in cells:
        require(
            isinstance(cell, dict)
            and cell.keys() == {*_CONDITIONS, "edited", "quantized", "model_sha256", "correct", "cases"},
            "invalid factorial cell fields",
        )
        a, b, n, k = cell["edited"], cell["quantized"], cell["cases"], cell["correct"]
        require(type(a) is bool and type(b) is bool, "expected boolean edit and quantization switches")
        key = f"{int(a)}{int(b)}"
        require(key not in seen, "duplicate factorial cell")
        require(type(n) is int and type(k) is int and 0 <= k <= n and 1 <= n < 2**63, "invalid factorial counts")
        require(
            all(
                isinstance(cell[name], str) and re.fullmatch("[0-9a-f]{64}", cell[name])
                for name in (*_CONDITIONS, "model_sha256")
            ),
            "invalid factorial digest",
        )
        conditions = (n, *(cell[name] for name in _CONDITIONS))
        if common is None:
            common = conditions
        require(common == conditions, "mismatched factorial conditions")
        original = cell["edited_sha256"] if a else cell["base_sha256"]
        model = cell["model_sha256"]
        if b:
            require(quantized.setdefault(original, model) == model, "inconsistent quantized identity for one source")
        else:
            require(model == original, "dense model identity mismatch")
        require(by_model.setdefault(model, k) == k, "contradictory counts for identical models")
        seen[key] = dict(cell)
    missing = [key for key in _KEYS if key not in seen]
    report = {"schema": "factorial-accuracy/v1", "cells": [seen[key] for key in sorted(seen)], "missing": missing}
    if missing:
        return {**report, "status": "unresolved", "effects": None}
    # Take differences on integer counts first, even for almost equal large proportions.
    c00, c01, c10, c11 = (seen[key]["correct"] for key in _KEYS)
    n = seen["00"]["cases"]
    effects = {
        "edit": ((c10 - c00) + (c11 - c01)) / (2 * n),
        "quantization": ((c01 - c00) + (c11 - c10)) / (2 * n),
        "interaction": ((c11 - c10) - (c01 - c00)) / n,
    }
    return {**report, "status": "measured", "effects": effects}


@_public_io
def evaluate_factorial(base, edited, inputs, labels, *, bits=4, group_size=64, max_bytes=MAX_FILE_BYTES):
    """Score two compatible dense classifiers and their separately quantized reconstructions."""
    setting = {"codec": _lowbit.LOWBIT, **_lowbit.parameters(bits, group_size)}
    base_raw, original = checkpoint(base, max_bytes)
    edited_raw, wanted = checkpoint(edited, max_bytes)
    x, y = _classifier_inputs(original, wanted, inputs, labels)
    # The common zero anchor makes the encoded change the full weight or bias,
    # avoiding an unquantized base in the fourth arm.
    zero = {k: Tensor(t.dtype, t.shape, bytes(len(t.data))) for k, t in original.items()}
    quantizer = {**setting, "anchor_sha256": identity(zero)}
    runtime = {
        "engine": "numpy-affine-f64-first-argmax-v1",
        "quantfit": __version__,
        "numpy": np.__version__,
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
    }
    probes = {
        "cases": len(y),
        "features": x.shape[1],
        "classes": original["weight"].shape[0],
        "inputs_sha256": sha(x.astype("<f8", copy=False).tobytes()),
        "labels_sha256": sha(y.tobytes()),
    }
    conditions = {
        "base_sha256": identity(original),
        "edited_sha256": identity(wanted),
        "cases": len(y),
        "quantizer_sha256": sha(canonical(quantizer)),
        "runtime_sha256": sha(canonical(runtime)),
        "probe_sha256": sha(canonical(probes)),
    }
    cells = []
    manifests = {}
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        anchor = root / "zero.safetensors"
        anchor.write_bytes(serialize(zero))
        for switch, (raw, source) in enumerate(((base_raw, original), (edited_raw, wanted))):
            target = root / f"source-{switch}.safetensors"
            target.write_bytes(raw)
            quantized, receipt = _arm(setting, anchor, target, root / f"arm-{switch}", max_bytes)
            manifests[f"{switch}1"] = receipt["manifest_sha256"]
            for bit, model in enumerate((source, quantized)):
                cells.append(
                    {
                        **conditions,
                        "edited": bool(switch),
                        "quantized": bool(bit),
                        "model_sha256": identity(model),
                        "correct": _score(model, x, y)["correct"],
                    }
                )
    return {
        **factorial_effects(cells),
        "quantizer": quantizer,
        "runtime": runtime,
        "probes": probes,
        "manifest_sha256": manifests,
    }
