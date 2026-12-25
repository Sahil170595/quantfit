"""Teacher-forced next-token KL on strictly aligned vocabulary IDs."""

from __future__ import annotations

import math
from collections.abc import Mapping

import numpy as np

from ._tensors import MAX_FILE_BYTES, WeightspaceError, canonical, checkpoint, identity, require, sha
from ._vectors import values
from .codec import _public_io


def _vocabulary(vocab):
    require(
        isinstance(vocab, Mapping)
        and len(vocab) > 1
        and all(isinstance(word, str) and word and type(i) is int for word, i in vocab.items())
        and set(vocab.values()) == set(range(len(vocab))),
        "expected unique contiguous vocabulary IDs",
    )
    try:
        return sha(canonical(dict(vocab)))
    except UnicodeError as exc:
        raise WeightspaceError("invalid vocabulary encoding") from exc


def _array(value, name):
    try:
        if name == "logits" and not isinstance(value, np.ndarray):
            # A mixed nested list can silently round an integer during NumPy
            # dtype inference, even if its float occurs only in a padding row.
            for v in np.asarray(value, dtype=object).flat:
                if isinstance(v, (int, np.integer)):
                    require(abs(int(v)) <= 2**53, "integer logits exceed exact float64 range")
        return np.asarray(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise WeightspaceError(f"invalid {name} array") from exc


def _alignment(input_ids, attention_mask, donor_vocab, recipient_vocab):
    vocab = _vocabulary(donor_vocab)
    require(vocab == _vocabulary(recipient_vocab), "incompatible vocabulary IDs")
    ids = _array(input_ids, "token IDs")
    mask = _array(attention_mask, "attention mask")
    if not isinstance(input_ids, np.ndarray):
        require(
            not any(isinstance(v, (bool, np.bool_)) for v in np.asarray(input_ids, dtype=object).flat),
            "boolean token IDs are invalid",
        )
    require(
        ids.ndim == 2
        and ids.shape == mask.shape
        and ids.dtype.kind in "iu"
        and np.all((ids >= 0) & (ids < len(donor_vocab))),
        "invalid token IDs or alignment",
    )
    require(mask.dtype.kind in "biu" and np.all((mask == 0) | (mask == 1)), "expected a binary attention mask")
    mask = mask.astype(bool)
    require(np.any(mask[:, :-1] & mask[:, 1:]), "no active next-token pairs")
    return ids.astype("<i8"), mask, vocab


class _Recurrent:
    """Small local causal model. Masked tokens preserve the preceding hidden state."""

    @classmethod
    def load(cls, source, vocab_size):
        return cls(checkpoint(source, MAX_FILE_BYTES)[1], vocab_size)

    def __init__(self, model, vocab_size):
        require(model.keys() == {"embedding", "recurrent", "projection", "bias"}, "expected recurrent model tensors")
        shape = model["embedding"].shape
        require(len(shape) == 2 and shape[0] == vocab_size and shape[1] > 0, "invalid embedding layout")
        width = shape[1]
        require(
            model["recurrent"].shape == (width, width)
            and model["projection"].shape == (width, vocab_size)
            and model["bias"].shape == (vocab_size,),
            "invalid recurrent model layout",
        )
        self.identity = identity(model)
        self.embedding = values(model["embedding"])
        self.recurrent = values(model["recurrent"])
        self.projection = values(model["projection"])
        self.bias = values(model["bias"])

    def __call__(self, *, input_ids, attention_mask):
        batch, steps = input_ids.shape
        require(batch * steps * len(self.bias) <= MAX_FILE_BYTES // 8, "logit buffer exceeds byte limit")
        state = np.zeros((batch, self.recurrent.shape[0]))
        out = np.empty((batch, steps, len(self.bias)))
        with np.errstate(over="ignore", invalid="ignore"):
            for t in range(steps):
                active = attention_mask[:, t]
                h = self.embedding[input_ids[active, t]] + state[active] @ self.recurrent
                require(np.isfinite(h).all(), "nonfinite recurrent state")
                state[active] = np.tanh(h)
                out[:, t] = state @ self.projection + self.bias
        require(np.isfinite(out).all(), "nonfinite model logits")
        return out


def _log_probs(x):
    with np.errstate(over="ignore", invalid="ignore"):
        shifted = x - np.max(x, axis=1, keepdims=True)
        log_p = shifted - np.logaddexp.reduce(shifted, axis=1, keepdims=True)
    require(np.isfinite(log_p).all(), "log probabilities exceed float64 range")
    return log_p


def _summary(x):
    n = x.size
    peak = float(np.max(x, initial=0.0))
    mean = peak * (math.fsum(float(v) / peak for v in x.ravel()) / n) if peak else 0.0
    return {"count": n, "mean_kl_nats": mean if n else None}


def _report(left, right, ids, mask, vocab, width):
    active = mask[:, :-1] & mask[:, 1:]
    arrays = []
    for data in (left, right):
        raw = _array(data, "logits")
        require(raw.dtype.kind in "fiu" and raw.shape == (*ids.shape, width), "invalid aligned logit shape or dtype")
        scored = raw[:, :-1][active]
        if raw.dtype.kind in "iu":
            require(np.all((scored >= -(2**53)) & (scored <= 2**53)), "integer logits exceed exact float64 range")
        arrays.append(scored.astype("<f8"))
    p, q = map(_log_probs, arrays)
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        kl = np.sum(np.exp(p) * (p - q), axis=1)
    require(np.isfinite(kl).all(), "KL exceeds float64 range")
    # The theoretical divergence is nonnegative. Roundoff may cross zero.
    kl = np.maximum(kl, 0)
    cells = np.zeros(ids.shape)
    eligible = np.zeros_like(mask)
    eligible[:, 1:] = active
    cells[eligible] = kl
    return {
        "schema": "token-drift/v1",
        "direction": "donor_to_recipient",
        "vocab_sha256": vocab,
        "alignment_sha256": sha(canonical(list(ids.shape)) + ids.tobytes() + mask.tobytes()),
        "scored_logits_sha256": {"donor": sha(arrays[0].tobytes()), "recipient": sha(arrays[1].tobytes())},
        **_summary(kl),
        "by_position": [_summary(x[m]) for x, m in zip(cells.T, eligible.T)],
        "by_sequence": [_summary(x[m]) for x, m in zip(cells, eligible)],
    }


def logit_drift(donor_logits, recipient_logits, *, input_ids, attention_mask, donor_vocab, recipient_vocab):
    """Score supplied [batch, position, vocabulary] logits. Position t predicts t+1."""
    ids, mask, vocab = _alignment(input_ids, attention_mask, donor_vocab, recipient_vocab)
    return _report(donor_logits, recipient_logits, ids, mask, vocab, len(donor_vocab))


@_public_io
def token_drift(donor, recipient, *, input_ids, attention_mask, donor_vocab, recipient_vocab):
    """Compare local recurrent checkpoints or two aligned causal forward functions."""
    ids, mask, vocab = _alignment(input_ids, attention_mask, donor_vocab, recipient_vocab)
    outputs = []
    identities = {}
    for label, source in (("donor", donor), ("recipient", recipient)):
        model = source if callable(source) else _Recurrent.load(source, len(donor_vocab))
        if isinstance(model, _Recurrent):
            identities[label] = model.identity
        # Snapshot the return before a second adapter can reuse its scratch buffer.
        outputs.append(_array(model(input_ids=ids.copy(), attention_mask=mask.copy()), "logits").copy())
    return {**_report(*outputs, ids, mask, vocab, len(donor_vocab)), "identities": identities}
