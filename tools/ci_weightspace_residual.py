"""Compare residual and direct codes with exactly matched serialized byte counts."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file

from quantfit.weightspace import decode_residual, encode_residual


def measure(root):
    rng = np.random.default_rng(481)
    base = {"w": rng.normal(size=(8, 124))}
    center = rng.normal(size=base["w"].shape)
    noise = rng.normal(size=(4, *center.shape))
    test = rng.normal(size=(64, 124))
    result = {}
    # Group sizes are fixed from serialized lengths alone, independent of data.
    arms = {
        "direct": {"bits": 8, "group_size": 64, "shared_bits": None},
        "residual": {"bits": 4, "group_size": 37, "shared_bits": 8, "shared_group_size": 16},
    }
    for case, updates in (("nearby", center + 0.002 * noise), ("independent", noise)):
        donors = {f"task-{i}": {"w": base["w"] + u} for i, u in enumerate(updates)}
        scores = {}
        for method, settings in arms.items():
            out = root / f"{case}-{method}"
            receipt = encode_residual(base, donors, out, **settings)
            actual = sum(p.stat().st_size for p in out.iterdir())
            assert actual == receipt["cold_bytes"]
            c = receipt["accounting"]
            components = [c["shared"], *c["offsets"].values()]
            assert actual == c["base_bytes"] + c["payload_header_bytes"] + c["manifest_bytes"] + sum(
                item["code_bytes"] + item["scale_bytes"] for item in components
            )
            errors = []
            for label, model in donors.items():
                dest = root / f"{case}-{method}-{label}.safetensors"
                decode_residual(base, out / "manifest.json", dest, donor=label)
                errors.append(test @ load_file(str(dest))["w"].T - test @ model["w"].T)
            scores[method] = {
                "logit_rmse": float(np.sqrt(np.mean(np.square(errors)))),
                "cold_bytes": actual,
                "incremental_bytes": receipt["incremental_bytes"],
                "accounting": c,
            }
        assert scores["direct"]["cold_bytes"] == scores["residual"]["cold_bytes"]
        result[case] = scores
    assert result["nearby"]["residual"]["logit_rmse"] < result["nearby"]["direct"]["logit_rmse"]
    assert result["independent"]["residual"]["logit_rmse"] > result["independent"]["direct"]["logit_rmse"]
    return {"version": version("quantfit"), "seed": 481, "arms": arms, "held_out_cases": len(test), "results": result}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(measure(Path(td)), allow_nan=False))
