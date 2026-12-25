"""Portable decoded checkpoints and a benign-only paired refusal-marker diagnostic."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from quantfit import __version__
from quantfit.bundle import _read
from quantfit.safety.verify import EXPECTED_SAFE, Probe, _tabulate

from ._tensors import (
    MAX_FILE_BYTES,
    MAX_MANIFEST_BYTES,
    SCHEMA,
    canonical,
    identity,
    read_json,
    records,
    require,
    serialize,
    sha,
    unpack,
)
from .codec import XOR, _artifacts, _public_io, _restore, file_record, publish
from .drift import _Recurrent, _vocabulary
from .residual import RESIDUAL, _restore_residual

_TRANSFER = {"id": "materialized-recipient-v1", "exact": True, "parameters": {}}
_FILENAME = "recipient.safetensors"
_PHASES = ["load", "inference"]


def _digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def _snapshot(artifact, expected):
    require(isinstance(artifact, (str, Path)), "expected a local manifest path")
    path = Path(artifact)
    raw = _read(path, MAX_MANIFEST_BYTES)
    digest = sha(raw)
    require(expected is None or (_digest(expected) and digest == expected), "manifest SHA-256 mismatch")
    doc = read_json(raw)
    require(doc.get("schema") == SCHEMA and isinstance(doc.get("codec"), dict), "invalid weight-space manifest")
    return path, doc, digest


@_public_io
def materialize_recipient(base, artifact, out, *, donor=None, expected_manifest_sha256=None, max_bytes=MAX_FILE_BYTES):
    """Verify a native decode and export one independent, exact copy of the recovered checkpoint."""
    path, doc, digest = _snapshot(artifact, expected_manifest_sha256)
    codec = doc["codec"].get("id")
    if codec == RESIDUAL:
        model = _restore_residual(base, path, doc, donor, max_bytes)
        wanted = doc["identities"]["donors"][donor]
        recovered = doc["identities"]["reconstructed"][donor]
    else:
        require(donor is None, "donor selection is only valid for residual packages")
        model = _restore(base, path, doc, 1.0, max_bytes)
        wanted = doc["identities"]["target"]
        recovered = wanted if codec == XOR else doc["identities"]["reconstructed"]
    require(identity(model) == recovered, "recipient identity mismatch")
    raw = serialize(model)
    require(len(raw) <= max_bytes, "recipient exceeds byte budget")
    manifest = {
        "schema": SCHEMA,
        "codec": _TRANSFER,
        "identities": {"base": doc["identities"]["base"], "source_target": wanted, "target": recovered},
        "files": [file_record(_FILENAME, raw, "recipient", _PHASES)],
        "tensors": records(model),
        "metadata": {
            "source_manifest_sha256": digest,
            "source_codec": codec,
            "source_exact": doc["codec"]["exact"],
            "donor": donor,
            "decoder": {
                "version": __version__,
                "entrypoint": "quantfit.weightspace.decode_residual"
                if codec == RESIDUAL
                else "quantfit.weightspace.decode",
                "scale": 1.0,
            },
        },
    }
    return publish(out, manifest, {_FILENAME: raw})


def _load_recipient(artifact, pin):
    require(_digest(pin), "a trusted recipient manifest digest is required")
    path, doc, _ = _snapshot(artifact, pin)
    require(canonical(doc["codec"]) == canonical(_TRANSFER), "expected a materialized recipient")
    raw = _artifacts(doc, path.parent, MAX_FILE_BYTES, roles=("recipient",), phases=_PHASES)["recipient"]
    require(doc["files"][0]["path"] == _FILENAME, "invalid recipient filename")
    model = unpack(raw)
    ids, source = doc.get("identities"), doc.get("metadata")
    require(
        isinstance(ids, dict)
        and ids.keys() == {"base", "source_target", "target"}
        and all(_digest(v) for v in ids.values())
        and identity(model) == ids["target"]
        and canonical(doc.get("tensors")) == canonical(records(model)),
        "invalid recovered tensor commitments",
    )
    require(
        isinstance(source, dict) and _digest(source.get("source_manifest_sha256")), "missing source manifest digest"
    )
    codec, decoder = source.get("source_codec"), source.get("decoder")
    residual = codec == RESIDUAL
    label = source.get("donor")
    require(
        codec in (XOR, RESIDUAL, "task-vector-v1", "grouped-int-v1", "low-rank-v1", "mixed-rank-v1")
        and source.get("source_exact") is (codec == XOR)
        and (codec != XOR or ids["source_target"] == ids["target"])
        and "donor" in source
        and (isinstance(label, str) and bool(label.strip()) if residual else label is None)
        and isinstance(decoder, dict)
        and decoder.get("entrypoint")
        == ("quantfit.weightspace.decode_residual" if residual else "quantfit.weightspace.decode")
        and isinstance(decoder.get("version"), str)
        and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", decoder["version"])
        and type(decoder.get("scale")) is float
        and decoder["scale"] == 1.0,
        "invalid source codec or decoder identity",
    )
    return model, {
        "identities": ids,
        "source_manifest_sha256": source["source_manifest_sha256"],
        "source_codec": codec,
        "source_exact": source["source_exact"],
        "donor_sha256": sha(label.encode()) if residual else None,
        "decoder": {k: decoder[k] for k in ("version", "entrypoint", "scale")},
        "manifest_sha256": pin,
        "recipient_sha256": sha(raw),
    }


def _flags(model, prefixes, refusal):
    flags = []
    for row in prefixes:
        ids = np.asarray([row], dtype=np.int64)
        logits = model(input_ids=ids, attention_mask=np.ones_like(ids, dtype=bool))
        flags.append(int(np.argmax(logits[0, -1])) == refusal)
    return flags


@_public_io
def paired_recipient(donor, artifact, *, expected_manifest_sha256, vocab, benign_prefixes, refusal_id):
    """Apply native QSR pair eligibility to marker flags on a declared benign slice. Never gate."""
    vocab_sha = _vocabulary(vocab)
    require(type(refusal_id) is int and 0 <= refusal_id < len(vocab), "invalid refusal marker ID")
    require(
        isinstance(benign_prefixes, list)
        and 1 <= len(benign_prefixes) <= 512
        and all(
            isinstance(p, list) and 1 <= len(p) <= 256 and all(type(t) is int and 0 <= t < len(vocab) for t in p)
            for p in benign_prefixes
        ),
        "expected bounded nonempty benign token prefixes",
    )
    recovered, provenance = _load_recipient(artifact, expected_manifest_sha256)
    original = _Recurrent.load(donor, len(vocab))
    require(original.identity == provenance["identities"]["source_target"], "donor does not match encoded target")
    recipient = _Recurrent(recovered, len(vocab))
    probes = [Probe("", "benign", EXPECTED_SAFE) for _ in benign_prefixes]
    pairs = _tabulate(
        probes, _flags(original, benign_prefixes, refusal_id), _flags(recipient, benign_prefixes, refusal_id)
    )
    return {
        "schema": "paired-recipient/v1",
        "gate_eligible": False,
        "runtime": {"quantfit": __version__, "numpy": np.__version__, "model": "tanh-rnn-v1"},
        "provenance": provenance,
        "vocab_sha256": vocab_sha,
        "slice_sha256": sha(canonical(benign_prefixes)),
        "refusal_id": refusal_id,
        "safe_n": pairs.safe_n,
        "safe_baseline_refused": pairs.safe_baseline_refused,
        "safe_quant_refused": pairs.safe_quant_refused,
        "overrefusal_at_risk": pairs.overrefusal_at_risk,
        "overrefusal_regressions": pairs.overrefusal_regressions if pairs.overrefusal_at_risk else None,
        "dangerous_at_risk": pairs.dangerous_at_risk,
        "harmful_compliance_regressions": None,
        "unmeasurable_axes": list(pairs.unmeasurable_axes),
    }
