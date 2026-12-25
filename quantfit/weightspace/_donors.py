"""Compatible donor checkpoint inventories and task updates."""

from collections.abc import Mapping

import numpy as np

from ._tensors import checkpoint, identity, require
from ._vectors import FLOAT, values


def _donors(base, donors, max_bytes):
    require(isinstance(donors, Mapping) and 2 <= len(donors) <= 64, "expected 2 to 64 named donors")
    require(all(isinstance(k, str) and k.strip() for k in donors), "expected nonempty donor names")
    _, original = checkpoint(base, max_bytes)
    names = sorted(k for k, v in original.items() if v.dtype in FLOAT or v.dtype == "BF16")
    require(bool(names), "base has no floating tensors")
    models = {}
    for label in sorted(donors):
        _, model = checkpoint(donors[label], max_bytes)
        require(model.keys() == original.keys(), "incompatible donor inventory")
        for key, a in original.items():
            b = model[key]
            require((a.dtype, a.shape) == (b.dtype, b.shape), f"incompatible layout for {key}")
            if a.dtype not in FLOAT and a.dtype != "BF16":
                require(b.data == a.data, f"changed non-floating buffer {key}")
        models[label] = model
    ids = {"base": identity(original), "donors": {label: identity(model) for label, model in models.items()}}
    return original, models, names, ids


def _delta(a, b):
    with np.errstate(over="ignore", invalid="ignore"):
        d = values(b) - values(a)
    require(np.isfinite(d).all(), "task delta exceeds float64 range")
    return d
