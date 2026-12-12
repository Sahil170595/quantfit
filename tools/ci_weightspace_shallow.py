"""Evaluate planted symmetries and complete predicted classifiers on withheld synthetic task families."""

import json
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np

from quantfit.weightspace import decode_shallow, fit_shallow_encoder, predict_shallow, shallow_features

KEYS = ("w1", "b1", "w2", "b2")
SOURCE = ("x_axis", "y_axis", "sum", "difference")
HELD = ("radial", "bilinear")
SOURCE_DONOR_SEEDS = (17, 43)
TARGET_DONOR_SEEDS = (61, 89)
RIDGE = 0.01


def labels(family, task, x):
    a, b = x.T
    scores = {
        "x_axis": a,
        "y_axis": b,
        "sum": a + b,
        "difference": a - b,
        "radial": a * a + b * b - 1.0,
        "bilinear": a * b,
    }
    return np.where(scores[family] >= (-0.25, 0.25)[task], 1.0, -1.0)


def train(h, seed, x, y):
    rng = np.random.default_rng(seed)
    w = rng.normal(scale=0.65, size=(h, 2))
    b = rng.normal(scale=0.25, size=h)
    u = rng.normal(scale=0.4, size=h)
    c = np.array([0.0])
    for _ in range(160):
        z = x @ w.T + b
        act = np.maximum(z, 0)
        derivative = 2 * (act @ u + c[0] - y) / len(y)
        dz = (derivative[:, None] * u) * (z > 0)
        w -= 0.04 * (dz.T @ x)
        b -= 0.04 * dz.sum(axis=0)
        u -= 0.04 * (act.T @ derivative)
        c -= 0.04 * derivative.sum()
    return {"w1": w, "b1": b, "w2": u, "b2": c}


def flatten(n):
    return np.concatenate([n[k].ravel() for k in KEYS])


def restore(v):
    return {"w1": v[:6].reshape(3, 2), "b1": v[6:9], "w2": v[9:12], "b2": v[12:13]}


def regression(x, y, target):
    mx, my = x.mean(axis=0), y.mean(axis=0)
    centered = x - mx
    return (target - mx) @ np.linalg.solve(
        centered.T @ centered + RIDGE * np.eye(x.shape[1]), centered.T @ (y - my)
    ) + my


def logits(n, x):
    return np.maximum(x @ n["w1"].T + n["b1"], 0) @ n["w2"] + n["b2"][0]


def measure(root):
    rng = np.random.default_rng(73)
    train_x, anchors, test = (rng.uniform(-1.5, 1.5, size=(n, 2)) for n in (128, 8, 96))
    pairs = []
    for family in SOURCE:
        for task in range(2):
            y = labels(family, task, train_x)
            recipient = train(3, 31, train_x, y)
            for seed in SOURCE_DONOR_SEEDS:
                pairs.append({"family": family, "donor": train(7, seed, train_x, y), "recipient": recipient})
    enc = root / "encoder.json"
    fit_shallow_encoder(pairs, enc, held_out_families=list(HELD), ridge=RIDGE)
    scrambled = [p | {"recipient": pairs[(i + 5) % len(pairs)]["recipient"]} for i, p in enumerate(pairs)]
    wrong = root / "shuffled.json"
    fit_shallow_encoder(scrambled, wrong, held_out_families=list(HELD), ridge=RIDGE)
    raw = np.array([flatten(p["donor"]) for p in pairs])
    fp = np.array([logits(p["donor"], anchors) for p in pairs])
    targets = np.array([flatten(p["recipient"]) for p in pairs])
    target_donors = {
        (f, t, seed): train(7, seed, train_x, labels(f, t, train_x))
        for f in HELD
        for t in range(2)
        for seed in TARGET_DONOR_SEEDS
    }
    trials = []
    for family in HELD:
        for task in range(2):
            truth = labels(family, task, test) >= 0
            for seed in TARGET_DONOR_SEEDS:
                donor = target_donors[family, task, seed]
                perm = rng.permutation(7)
                scales = 2.0 ** rng.integers(-3, 4, 7)
                sym = {
                    "w1": donor["w1"][perm] * scales[:, None],
                    "b1": donor["b1"][perm] * scales,
                    "w2": donor["w2"][perm] / scales,
                    "b2": donor["b2"],
                }
                feat_error = float(np.max(np.abs(shallow_features(donor) - shallow_features(sym))))
                donor_error = float(np.max(np.abs(logits(donor, test) - logits(sym, test))))
                assert max(feat_error, donor_error) < 1e-10
                name = f"{family}-{task}-{seed}"
                path = root / f"{name}.safetensors"
                decode_shallow(enc, donor, path, family=family)
                pred = np.array(predict_shallow(path, test)["logits"])
                planted = root / f"{name}-planted.safetensors"
                decode_shallow(enc, sym, planted, family=family)
                sym_error = float(np.max(np.abs(pred - np.array(predict_shallow(planted, test)["logits"]))))
                assert sym_error < 1e-6
                shuffled = root / f"{name}-shuffle.safetensors"
                decode_shallow(wrong, donor, shuffled, family=family)
                wrong_family = HELD[1 - HELD.index(family)]
                wrong_path = root / f"{name}-wrong-donor.safetensors"
                decode_shallow(enc, target_donors[wrong_family, task, seed], wrong_path, family=wrong_family)
                # Path-strength ranking treats compensated ReLU rescalings consistently.
                strength = abs(donor["w2"]) * np.linalg.norm(np.column_stack((donor["w1"], donor["b1"])), axis=1)
                keep = np.argsort(-strength, kind="stable")[:3]
                pruned = {k: donor[k][keep] for k in ("w1", "b1", "w2")} | {"b2": donor["b2"]}
                output = restore(regression(fp, targets, logits(donor, anchors)))
                raw_rec = restore(regression(raw, targets, flatten(donor)))
                controls = {
                    "invariant": pred,
                    "shuffled_pairs": predict_shallow(shuffled, test)["logits"],
                    "shuffled_target_donor": predict_shallow(wrong_path, test)["logits"],
                    "raw_weights": logits(raw_rec, test),
                    "magnitude_pruning": logits(pruned, test),
                    "output_fingerprint": logits(output, test),
                }
                fresh = False
                if not trials:
                    cmd = "import json,sys;from quantfit.weightspace import predict_shallow; print(json.dumps(predict_shallow(sys.argv[1],json.load(sys.stdin))['logits']))"
                    external = subprocess.run(
                        [sys.executable, "-I", "-c", cmd, str(path)],
                        input=json.dumps(test.tolist()),
                        text=True,
                        capture_output=True,
                        check=True,
                        cwd=root,
                    )
                    np.testing.assert_allclose(json.loads(external.stdout), pred, rtol=1e-12, atol=1e-12)
                    fresh = True
                trials.append(
                    {
                        "family": family,
                        "task": task,
                        "donor_initialization_seed": seed,
                        "shuffled_target_donor_family": wrong_family,
                        "cases": len(test),
                        "fresh_process_prediction_checked": fresh,
                        "planted_donor_max_logit_error": donor_error,
                        "planted_feature_max_abs_error": feat_error,
                        "planted_recipient_max_logit_error": sym_error,
                        "arms": {
                            arm: {
                                "correct": int(np.sum((np.asarray(scores) >= 0) == truth)),
                                "archive_pairs_available": len(pairs),
                                "target_queries": len(anchors) if arm == "output_fingerprint" else 0,
                            }
                            for arm, scores in controls.items()
                        },
                    }
                )
    return {
        "version": version("quantfit"),
        "fixture": "synthetic 2-D binary boundaries",
        "seed": 73,
        "source_families": list(SOURCE),
        "source_donor_initialization_seeds": list(SOURCE_DONOR_SEEDS),
        "held_out_donor_initialization_seeds": list(TARGET_DONOR_SEEDS),
        "total_held_out_donor_fits": len(target_donors),
        "held_out_families": list(HELD),
        "tasks_per_family": 2,
        "archive_creation": {
            "donor_fits": len(pairs),
            "recipient_fits": len(SOURCE) * 2,
            "training_inputs_per_task": len(train_x),
            "unique_task_input_labels": len(SOURCE) * 2 * len(train_x),
            "output_fingerprint_calls_once": len(pairs) * len(anchors),
        },
        "target_donor_training_inputs_per_task": len(train_x),
        "target_labels_for_decode": 0,
        "donor_width": 7,
        "recipient_width": 3,
        "recipient_parameter_count": 13,
        "trials": trials,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td))))
