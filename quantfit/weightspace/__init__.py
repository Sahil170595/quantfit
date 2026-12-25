"""CPU checkpoint codecs and verification of logical model commitments."""

from ._tensors import WeightspaceError
from .benchmark import benchmark_heads
from .codec import decode, encode
from .dictionary import fit_head_dictionary, translate_head
from .head import compile_head, predict_head
from .interference import interference
from .lora import export_lora, import_lora
from .shallow import decode_shallow, fit_shallow_encoder, predict_shallow, shallow_features
from .shards import decode_shards, encode_shards
from .ties import merge_ties

__all__ = [
    "WeightspaceError",
    "benchmark_heads",
    "compile_head",
    "decode",
    "decode_shallow",
    "decode_shards",
    "encode",
    "encode_shards",
    "export_lora",
    "fit_head_dictionary",
    "fit_shallow_encoder",
    "import_lora",
    "interference",
    "merge_ties",
    "predict_head",
    "predict_shallow",
    "shallow_features",
    "translate_head",
]
