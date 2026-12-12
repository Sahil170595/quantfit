"""Measure a rectangular known spectrum and independently score a loaded affine layer."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file

from quantfit.weightspace import decode, encode


def trial(root, rank):
    target = {
        "w": np.diag([7.0, 3.0, 1.0, 0.0]).astype("f4")[:3],
        "b": np.array([1.0, -2.0, 3.0], dtype="f4"),
        "zero": np.zeros((3, 2), dtype="f4"),
    }
    base = {name: np.zeros_like(value) for name, value in target.items()}
    folder = root / str(rank)
    result = encode(base, target, folder, codec="low-rank-v1", rank=rank)
    path = root / f"loaded-{rank}.safetensors"
    decode(base, folder / "manifest.json", path)
    loaded = load_file(path)
    error = float(np.linalg.norm(target["w"] - loaded["w"]))
    expected = 1.0 if rank == 2 else 0.0
    assert error == expected
    examples = np.eye(4, dtype="f4")
    max_logit_error = float(
        np.max(np.abs((examples @ loaded["w"].T + loaded["b"]) - (examples @ target["w"].T + target["b"])))
    )
    assert max_logit_error <= expected
    np.testing.assert_array_equal(loaded["zero"], target["zero"])
    np.testing.assert_array_equal(loaded["b"], target["b"])
    record = json.loads((folder / "manifest.json").read_text())["metadata"]["matrix_errors"]["w"]
    assert record["frobenius_error"] == error
    assert record["rank"] == min(rank, 3)
    assert result["cold_bytes"] == sum(p.stat().st_size for p in folder.iterdir())
    return {
        **record,
        "requested_rank": rank,
        "loaded_max_logit_error": max_logit_error,
        "declared_logit_tolerance": expected,
        "cold_bytes": result["cold_bytes"],
        "incremental_bytes": result["incremental_bytes"],
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(
            json.dumps(
                {
                    "version": version("quantfit"),
                    "numpy": version("numpy"),
                    "trials": [trial(Path(td), k) for k in (2, 4)],
                }
            )
        )
