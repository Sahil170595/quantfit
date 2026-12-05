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
    # Every family has a distinct sign/support pattern, with independently perturbed
    # coefficients and thresholds. The complete last three patterns are withheld.
    patterns = {
        "alpha": [1, 0, 0],
        "beta": [0, 1, 0],
        "gamma": [0, 0, 1],
        "alpha-beta-sum": [1, 1, 0],
        "beta-gamma-sum": [0, 1, 1],
        "alpha-gamma-sum": [1, 0, 1],
        "all-positive": [1, 1, 1],
        "alpha-vs-beta": [1, -1, 0],
        "gamma-vs-others": [-1, -1, 1],
    }
    held = ["all-positive", "alpha-vs-beta", "gamma-vs-others"]
    tasks = []
    for family, pattern in patterns.items():
        for repeat, threshold in enumerate((2.25, 4.75)):
            direction = np.array(pattern) * rng.uniform(0.75, 1.25, 3)
            bias = -threshold * direction.sum() + 0.23 * (repeat + 1)
            tasks.append((family, f"{family}-{repeat}", np.r_[direction, bias]))
    archive = [archive_pair(family, weights, train) for family, _, weights in tasks if family not in held]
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
    for family, task, weights in tasks:
        if family not in held:
            continue
        train_labels = np.where(design(train) @ weights >= 0, 1.0, -1.0)
        d = fitted(donor_features(train), train_labels)
        truth = (design(cases) @ weights >= 0).astype(int)
        results = {}
        for arm, model in (("dictionary", dictionary), ("shuffled_pairs", wrong)):
            out = root / f"{task}-{arm}"
            translate_head(model, out, family=family, labels=LABELS, donor_weight=d[:, :-1], donor_bias=d[:, -1])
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
                    "held_out_task": task,
                    "arm": arm,
                    "cases": len(cases),
                    "correct": int(np.sum(predictions == truth)),
                    "archive_pairs_available": len(archive),
                    "shared_anchor_inputs_available": len(anchors),
                    "uses_cached_source_fingerprints": arm == "output_fingerprint",
                    "target_score_queries": len(anchors) if arm.startswith("output_") else 0,
                    "target_labels_for_translation": 0,
                }
            )
    return {
        "version": version("quantfit"),
        "fixture": "synthetic word-count classification",
        "seed": 47,
        "training_families": sorted({p["family"] for p in archive}),
        "coefficient_sign_and_support": patterns,
        "training_task_ids": [t for f, t, _ in tasks if f not in held],
        "held_out_task_ids": [t for f, t, _ in tasks if f in held],
        "held_out_families": held,
        "archive_creation": {
            "shared_unique_training_inputs": len(train),
            "source_family_label_pairs": len(archive) * len(train),
            "cached_fingerprint_score_queries_once": len(archive) * len(anchors),
            "donor_fits": len(archive),
            "recipient_fits": len(archive),
        },
        "per_target_donor_creation": {
            "labeled_training_inputs": len(train),
            "donor_fits": 1,
            "recipient_fits": 0,
            "shared_target_scores_computed_once": len(anchors),
        },
        "results": records,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(evaluate(Path(td))))
