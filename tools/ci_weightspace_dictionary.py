"""Frozen family split on independently fitted synthetic token-count specialists."""

import itertools
import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np

from quantfit.weightspace import fit_head_dictionary, predict_head, translate_head

LABELS = ["negative", "positive"]
VOCAB = ["alpha", "beta", "gamma"]


def donor_features(counts):
    a, b, c = counts.T
    return np.column_stack((counts, a + 2 * b, a - c, np.ones(len(a))))


def design(counts):
    return np.column_stack((counts, np.ones(len(counts))))


def two_class(weights):
    return np.stack((-weights, weights))


def fitted(x, labels):
    return two_class(np.linalg.lstsq(x, labels, rcond=None)[0])


def archive_pair(family, coeff, counts):
    labels = np.where(design(counts) @ coeff >= 0, 1.0, -1.0)
    d = fitted(donor_features(counts), labels)
    r = fitted(design(counts), labels)
    return {
        "family": family,
        "labels": LABELS,
        "donor_weight": d[:, :-1],
        "donor_bias": d[:, -1],
        "recipient_weight": r[:, :-1],
        "recipient_bias": r[:, -1],
    }


def matrix(p, side):
    return np.column_stack((p[side + "_weight"], p[side + "_bias"]))


def evaluate(root):
    rng = np.random.default_rng(47)
    grid = np.array(list(itertools.product(range(8), repeat=3)), dtype=float)
    grid = grid[rng.permutation(len(grid))]
    train, anchors, cases = grid[:96], grid[96:100], grid[100:180]
    coeff = rng.normal(size=(15, 4))
    coeff[:, -1] = -3.4 * coeff[:, :3].sum(axis=1)
    held = [f"task-{i}" for i in range(12, 15)]
    archive = [archive_pair(f"task-{i}", coeff[i], train) for i in range(12)]
    dictionary = root / "dictionary.json"
    fit_head_dictionary(archive, dictionary, held_out_families=held, vocabulary=VOCAB, labels=LABELS)
    scrambled = [
        p | {k: archive[(i + 5) % len(archive)][k] for k in ("recipient_weight", "recipient_bias")}
        for i, p in enumerate(archive)
    ]
    wrong = root / "shuffled.json"
    fit_head_dictionary(scrambled, wrong, held_out_families=held, vocabulary=VOCAB, labels=LABELS)
    texts = [" ".join(token for token, n in zip(VOCAB, row) for _ in range(int(n))) for row in cases]
    records = []
    archived_donors = np.array([matrix(p, "donor") for p in archive])
    archived_recipients = np.array([matrix(p, "recipient") for p in archive])
    # Same source pairs for the parameter, nearest-neighbor and output-fingerprint arms.
    anchor_design = donor_features(anchors)
    source_fp = (archived_donors @ anchor_design.T).reshape(len(archive), -1)
    source_fp = np.column_stack((source_fp, np.ones(len(archive))))
    fp_decoder = np.linalg.lstsq(source_fp, archived_recipients.reshape(len(archive), -1), rcond=None)[0]
    for i, family in enumerate(held, 12):
        p = archive_pair(family, coeff[i], train)
        d = matrix(p, "donor")
        truth = (design(cases) @ coeff[i] >= 0).astype(int)
        results = {}
        for arm, model in (("dictionary", dictionary), ("shuffled_pairs", wrong)):
            out = root / f"{family}-{arm}"
            translate_head(
                model, out, family=family, labels=LABELS, donor_weight=p["donor_weight"], donor_bias=p["donor_bias"]
            )
            results[arm] = [predict_head(out / "manifest.json", text)["class_index"] for text in texts]
        nearest = int(np.argmin(np.linalg.norm(archived_donors - d, axis=(1, 2))))
        target_outputs = anchor_design @ d.T
        output_rec = (np.r_[target_outputs.T.ravel(), 1.0] @ fp_decoder).reshape(2, 4)
        direct_rec = np.linalg.lstsq(design(anchors), target_outputs, rcond=None)[0].T
        for arm, r in (
            ("nearest_archived", archived_recipients[nearest]),
            ("output_fingerprint", output_rec),
            ("output_projection", direct_rec),
        ):
            results[arm] = np.argmax(design(cases) @ r.T, axis=1)
        for arm, predictions in results.items():
            records.append(
                {
                    "held_out_family": family,
                    "arm": arm,
                    "cases": len(cases),
                    "correct": int(np.sum(predictions == truth)),
                    "archive_pairs_available": len(archive),
                    "shared_anchor_inputs_available": len(anchors),
                    "archive_score_queries": len(archive) * len(anchors) if arm == "output_fingerprint" else 0,
                    "target_score_queries": len(anchors) if arm.startswith("output_") else 0,
                    "target_labels_for_translation": 0,
                }
            )
    return {
        "version": version("quantfit"),
        "fixture": "synthetic word-count classification",
        "seed": 47,
        "training_families": [p["family"] for p in archive],
        "held_out_families": held,
        "archive_creation": {
            "shared_unique_training_inputs": len(train),
            "source_family_label_pairs": len(archive) * len(train),
            "donor_fits": len(archive),
            "recipient_fits": len(archive),
        },
        "per_target_donor_creation": {"labeled_training_inputs": len(train), "donor_fits": 1},
        "results": records,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(evaluate(Path(td))))
