"""Interchange with ordinary PEFT Linear LoRA adapters, independent of PyTorch."""

import json
import math
import re
import tempfile
from pathlib import Path

import numpy as np

from quantfit.bundle import _read
from quantfit.bundle_transport import _publish_flat_bundle

from . import _lowrank
from ._tensors import (
    MAX_FILE_BYTES,
    MAX_MANIFEST_BYTES,
    Tensor,
    WeightspaceError,
    checkpoint,
    read_json,
    require,
    serialize,
)
from ._vectors import TASK, apply, extract, values
from .codec import _public_io, encode

_PREFIX = "base_model.model."
_MODULE = re.compile(r"[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*")
# Accepted neutral values in a standard PEFT 0.22.0 saved LoraConfig.
_NEUTRAL = {
    "fan_in_fan_out": False,
    "bias": "none",
    "use_rslora": False,
    "modules_to_save": None,
    "layers_to_transform": None,
    "layers_pattern": None,
    "rank_pattern": {},
    "alpha_pattern": {},
    "megatron_config": None,
    "megatron_core": "megatron.core",
    "trainable_token_indices": None,
    "loftq_config": {},
    "eva_config": None,
    "corda_config": None,
    "astra_config": None,
    "lora_ga_config": None,
    "use_dora": False,
    "velora_config": None,
    "alora_invocation_tokens": None,
    "use_qalora": False,
    "qalora_group_size": 16,
    "monteclora_config": None,
    "layer_replication": None,
    "lora_bias": False,
    "target_parameters": None,
    "use_bdlora": None,
    "arrow_config": None,
    "kasa_config": None,
    "ensure_weight_tying": False,
    "exclude_modules": None,
}
_INFO = {
    "peft_type",
    "task_type",
    "auto_mapping",
    "peft_version",
    "base_model_name_or_path",
    "revision",
    "inference_mode",
    "r",
    "lora_alpha",
    "target_modules",
    "lora_dropout",
    "init_lora_weights",
}


def _settings(rank, alpha):
    _lowrank.parameters(rank)
    require(
        type(alpha) in (float, int) and math.isfinite(alpha) and alpha > 0, "LoRA alpha must be finite and positive"
    )
    return alpha / rank


def _selection(targets, inventory):
    require(
        isinstance(targets, list)
        and bool(targets)
        and all(isinstance(m, str) and _MODULE.fullmatch(m) for m in targets)
        and len(set(targets)) == len(targets),
        "expected explicit linear target module names",
    )
    modules = {key[:-7] for key in inventory if key.endswith(".weight")}
    matched = {m for m in modules if any(m == t or m.endswith("." + t) for t in targets)}
    require(
        all(any(m == t or m.endswith("." + t) for m in matched) for t in targets), "target module missing from base"
    )
    return matched


@_public_io
def import_lora(base, adapter, out, *, max_bytes=MAX_FILE_BYTES):
    """Import ordinary LoRA inference updates as a portable arithmetic task vector."""
    path = Path(adapter)
    cfg = read_json(_read(path / "adapter_config.json", MAX_MANIFEST_BYTES))
    require(cfg.get("peft_type") == "LORA" and cfg.keys() <= _INFO | _NEUTRAL.keys(), "unsupported PEFT configuration")
    for key, expected in _NEUTRAL.items():
        require(
            key not in cfg or (type(cfg[key]) is type(expected) and cfg[key] == expected),
            f"unsupported PEFT option {key}",
        )
    scale = _settings(cfg.get("r"), cfg.get("lora_alpha"))
    _, original = checkpoint(base, max_bytes)
    modules = _selection(cfg.get("target_modules"), original)
    _, factors = checkpoint(path / "adapter_model.safetensors", max_bytes)
    updated, consumed = dict(original), set()
    for module in sorted(modules):
        key = module + ".weight"
        name_a = f"{_PREFIX}{module}.lora_A.weight"
        name_b = f"{_PREFIX}{module}.lora_B.weight"
        require(name_a in factors and name_b in factors, "missing adapter factor")
        a, b = values(factors[name_a]), values(factors[name_b])
        shape = original[key].shape
        require(
            len(shape) == 2 and a.shape == (cfg["r"], shape[1]) and b.shape == (shape[0], cfg["r"]),
            "invalid linear adapter layout",
        )
        updated[key] = apply(original[key], _lowrank.product(b, a), scale)
        consumed.update([name_a, name_b])
    require(consumed == factors.keys(), "unsupported adapter tensors or extra weight keys")
    with tempfile.TemporaryDirectory() as scratch:
        target = Path(scratch) / "target.safetensors"
        target.write_bytes(serialize(updated))
        return encode(base, target, out, codec=TASK, max_bytes=max_bytes)


@_public_io
def export_lora(base, target, out, *, rank, alpha=None, max_bytes=MAX_FILE_BYTES):
    """Write a CPU-loadable, float32 PEFT adapter for changed ordinary Linear weights."""
    alpha = rank if alpha is None else alpha
    scale = _settings(rank, alpha)
    _, original = checkpoint(base, max_bytes)
    _, wanted = checkpoint(target, max_bytes)
    require(original.keys() == wanted.keys(), "incompatible tensor inventory")
    changes, _, _ = extract(original, wanted)
    require(bool(changes), "no changed linear matrix weights")
    factors, modules, errors = {}, [], {}
    for name in sorted(changes):
        diff = values(changes[name])
        module = name.removesuffix(".weight")
        require(
            name.endswith(".weight") and _MODULE.fullmatch(module) and diff.ndim == 2,
            "only ordinary linear matrix weights can change",
        )
        require(rank <= min(diff.shape), "rank exceeds a linear weight dimension")
        try:
            u, s, vh = np.linalg.svd(diff, full_matrices=False)
        except np.linalg.LinAlgError as exc:
            raise WeightspaceError("adapter SVD did not converge") from exc
        a = vh[:rank].astype("<f4")
        b = (u[:, :rank] * (s[:rank] / scale)).astype("<f4")
        require(np.isfinite(a).all() and np.isfinite(b).all(), "adapter factors exceed float32")
        for side, arr in (("A", a), ("B", b)):
            factors[f"{_PREFIX}{module}.lora_{side}.weight"] = Tensor("F32", arr.shape, arr.tobytes())
        restored = apply(original[name], _lowrank.product(b.astype("f8"), a.astype("f8")), scale)
        errors[name] = float(np.max(np.abs(values(restored) - values(wanted[name])), initial=0.0))
        modules.append(module)
    require(_selection(modules, original) == set(modules), "ambiguous PEFT suffix would target unchanged modules")
    cfg = {
        "peft_type": "LORA",
        "r": rank,
        "lora_alpha": alpha,
        "target_modules": modules,
        "bias": "none",
        "inference_mode": True,
    }
    raw = serialize(factors)
    require(len(raw) <= max_bytes, "adapter exceeds byte budget")
    files = {"adapter_config.json": (json.dumps(cfg, indent=2) + "\n").encode(), "adapter_model.safetensors": raw}
    _publish_flat_bundle(Path(out), files, order=tuple(files))
    return {
        "codec": "peft-linear-lora",
        "modules": modules,
        "rank": rank,
        "alpha": alpha,
        "max_abs_errors": errors,
        "size_bytes": sum(map(len, files.values())),
    }
