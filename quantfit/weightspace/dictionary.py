"""Translate a new family’s linear head using paired donor/recipient parameter examples."""

import numpy as np

from . import _regression
from ._tensors import require
from .codec import _public_io
from .head import contract, load_spec, numeric, publish_head

SCHEMA = "quantfit-head-dictionary/v1"


def _head(weight, bias, classes):
    w, b = numeric(weight, 2, "head weights"), numeric(bias, 1, "head bias")
    require(len(w) == len(b) == classes, "head class dimensions disagree")
    return np.column_stack((w, b))


@_public_io
def fit_head_dictionary(pairs, out, *, held_out_families, vocabulary, labels, lowercase=True, ridge=1.0e-6):
    """Fit a reusable affine parameter translator for a declared held-out family set."""
    transform, classes = contract(vocabulary, labels, lowercase)
    keys = {"family", "labels", "donor_weight", "donor_bias", "recipient_weight", "recipient_bias"}
    require(
        isinstance(pairs, list) and len(pairs) >= 2 and all(isinstance(p, dict) and p.keys() == keys for p in pairs),
        "expected at least two complete paired heads",
    )
    training = [p["family"] for p in pairs]
    _regression.families(training, held_out_families)
    xs, ys, fingerprints = [], [], []
    for p in pairs:
        require(p["labels"] == labels, "paired class order differs")
        x = _head(p["donor_weight"], p["donor_bias"], len(labels))
        y = _head(p["recipient_weight"], p["recipient_bias"], len(labels))
        require(
            y.shape[1] == len(vocabulary) + 1 < x.shape[1] and (not xs or xs[0].shape == x.shape),
            "paired head widths must agree and recipients must be narrower",
        )
        xs.append(x)
        ys.append(y)
        fingerprints.append(_regression.fingerprint(x))
    require(len(set(fingerprints)) == len(pairs), "duplicate source donor heads")
    model = _regression.fit(np.vstack(xs), np.vstack(ys), ridge)
    doc = {
        "schema": SCHEMA,
        "transform": transform,
        "classes": classes,
        "training_families": sorted(set(training)),
        "held_out_families": held_out_families,
        "source_donors": fingerprints,
        "ridge": ridge,
        "predictor": model,
    }
    return dict(_regression.write_model(out, doc), source_pairs=len(pairs), training_families=len(set(training)))


@_public_io
def translate_head(dictionary, out, *, family, donor_weight, donor_bias, labels):
    """Write a standalone word-count classifier, using no target examples or logits."""
    doc = load_spec(dictionary)
    require(
        doc.get("schema") == SCHEMA and isinstance(doc.get("classes"), dict) and isinstance(doc.get("transform"), dict),
        "invalid head dictionary",
    )
    tf, cl = doc["transform"], doc["classes"]
    transform, classes = contract(tf.get("vocabulary"), cl.get("labels"), tf.get("lowercase"))
    require(transform == tf and classes == cl and labels == classes["labels"], "target class order differs")
    training, held = doc.get("training_families"), doc.get("held_out_families")
    require(isinstance(training, list), "invalid training family list")
    _regression.families(training, held)
    require(isinstance(family, str) and family in held, "target family was not held out")
    source = _head(donor_weight, donor_bias, len(labels))
    seen = doc.get("source_donors")
    require(isinstance(seen, list) and _regression.fingerprint(source) not in seen, "target donor used in archive")
    result = _regression.project(doc.get("predictor"), source)
    require(
        result.shape == (len(labels), len(tf["vocabulary"]) + 1) and result.shape[1] < source.shape[1],
        "invalid recipient width",
    )
    return dict(
        publish_head(result[:, :-1], result[:, -1], transform, classes, out),
        source_pairs=len(seen),
        target_family=family,
        target_queries=0,
    )
