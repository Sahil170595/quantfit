"""CPU checkpoint codecs and verification of logical model commitments."""

from ._tensors import WeightspaceError
from .benchmark import benchmark_heads
from .codec import decode, encode
from .dictionary import fit_head_dictionary, translate_head
from .evaluate import evaluate
from .head import compile_head, predict_head
from .interference import interference
from .lora import export_lora, import_lora
from .mixed import encode_mixed_rank
from .residual import decode_residual, encode_residual
from .shallow import decode_shallow, fit_shallow_encoder, predict_shallow, shallow_features
from .shards import decode_shards, encode_shards
from .ties import merge_ties

__all__ = [
    "WeightspaceError",
    "benchmark_heads",
    "compile_head",
    "decode",
    "decode_residual",
    "decode_shallow",
    "decode_shards",
    "encode",
    "encode_mixed_rank",
    "encode_residual",
    "encode_shards",
    "evaluate",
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
