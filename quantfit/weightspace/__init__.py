"""CPU checkpoint codecs and verification of logical model commitments."""

from ._tensors import WeightspaceError
from .benchmark import benchmark_heads
from .codec import decode, encode
from .dictionary import fit_head_dictionary, translate_head
from .drift import logit_drift, token_drift
from .evaluate import evaluate
from .factorial import evaluate_factorial, factorial_effects
from .head import compile_head, predict_head
from .interference import interference
from .lora import export_lora, import_lora
from .mixed import encode_mixed_rank
from .paired import paired_interval
from .recipient import materialize_recipient, paired_recipient
from .residual import decode_residual, encode_residual
from .shallow import decode_shallow, fit_shallow_encoder, predict_shallow, shallow_features
from .shards import decode_shards, encode_shards
from .sql import score_sql, sql_drift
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
    "evaluate_factorial",
    "export_lora",
    "factorial_effects",
    "fit_head_dictionary",
    "fit_shallow_encoder",
    "import_lora",
    "interference",
    "logit_drift",
    "materialize_recipient",
    "merge_ties",
    "paired_interval",
    "paired_recipient",
    "predict_head",
    "predict_shallow",
    "score_sql",
    "shallow_features",
    "sql_drift",
    "token_drift",
    "translate_head",
]
