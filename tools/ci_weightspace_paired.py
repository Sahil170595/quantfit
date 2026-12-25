"""Reproduce a crossed bootstrap with a count-based independent oracle."""

import json
import random
from importlib.metadata import version

from quantfit.weightspace import paired_interval


def measure():
    rows = []
    for family, deltas in (("a", (-1, 0.5)), ("b", (0, 1))):
        for seed, change in enumerate(deltas):
            rows.append(
                {
                    "family": family,
                    "seed": seed,
                    "example": "held-out",
                    "donor": max(-change, 0),
                    "recipient": max(change, 0),
                }
            )

    # i counts sampled b families. j counts occurrences of the second seed.
    def estimate(i, j):
        return ((2 - i) * (-(2 - j) + 0.5 * j) + i * j) / 4

    counts = (0, 1, 1, 2)
    exact = sorted(estimate(i, j) for i in counts for j in counts)
    measured = paired_interval(rows, method="enumerate", confidence=0.625)
    assert measured["draws"] == len(exact) and measured["interval"] == [exact[2], exact[12]]
    assert measured["estimate"] == estimate(1, 1)
    rng = random.Random(2791)

    def draw():
        return int(rng.choice([False, True])) + int(rng.choice([False, True]))

    sampled = sorted(estimate(draw(), draw()) for _ in range(1000))
    opts = {"confidence": 0.625, "seed": 2791, "draws": 1000}
    replay = paired_interval(rows, **opts)
    assert replay["interval"] == [sampled[187], sampled[812]]
    copies = paired_interval(rows + [r | {"example": "replica"} for r in rows[:2]], **opts)
    assert all(copies[k] == replay[k] for k in ("estimate", "interval", "families", "seeds"))
    unresolved = paired_interval(rows[:2], **opts)
    assert unresolved["interval"] is None and unresolved["status"] == "unresolved"
    return {
        "version": version("quantfit"),
        "enumerated": measured,
        "seeded": replay,
        "unequal_family_sizes": copies,
        "one_family": unresolved,
    }


if __name__ == "__main__":
    print(json.dumps(measure(), allow_nan=False))
