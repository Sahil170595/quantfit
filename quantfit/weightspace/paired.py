"""Paired recipient-minus-donor intervals with crossed family and seed resampling."""

from __future__ import annotations

import hashlib
import math
import random
from fractions import Fraction
from itertools import product

from ._tensors import WeightspaceError, canonical, require

_MAX_DRAWS = 100_000
_MAX_VISITS = 20_000_000


def _seed(value):
    return type(value) is int and 0 <= value < 2**64


def _cells(records):
    require(isinstance(records, list) and 1 <= len(records) <= 100_000, "expected 1 to 100000 paired records")
    pairs = {}
    for row in records:
        require(
            isinstance(row, dict) and row.keys() == {"family", "seed", "example", "donor", "recipient"},
            "invalid paired record fields",
        )
        family, seed, example = row["family"], row["seed"], row["example"]
        require(
            _seed(seed) and all(isinstance(s, str) and s.strip() and len(s) <= 128 for s in (family, example)),
            "invalid family, experiment seed or example ID",
        )
        key = (family, seed, example)
        require(key not in pairs, "duplicate family/seed/example")
        scores = (row["donor"], row["recipient"])
        require(all(type(x) in (int, float) and 0 <= x <= 1 for x in scores), "expected finite paired scores in [0,1]")
        pairs[key] = scores
    groups = {}
    digest = hashlib.sha256()
    for (family, seed, example), scores in sorted(pairs.items()):
        try:
            digest.update(canonical([family, seed, example, *scores]) + b"\n")
        except UnicodeError as exc:
            raise WeightspaceError("invalid family or example encoding") from exc
        groups.setdefault((family, seed), {})[example] = scores
    families = sorted({f for f, _ in groups})
    seeds = sorted({s for _, s in groups})
    require(len(groups) == len(families) * len(seeds), "all families must share the same experiment seeds")
    table = []
    for family in families:
        reference = groups[family, seeds[0]].keys()
        cells = []
        for seed in seeds:
            sample = groups[family, seed]
            require(sample.keys() == reference, "each family must repeat the same examples for every seed")
            # Accumulate signed terms together. Subtracting separately rounded arm
            # means can erase small paired changes in an otherwise balanced cell.
            cells.append(math.fsum(x for a, b in sample.values() for x in (b, -a)) / len(sample))
        table.append(cells)
    return table, digest.hexdigest()


def _selections(method, seed, n, f, s):
    if method == "enumerate":
        for families in product(range(f), repeat=f):
            for seeds in product(range(s), repeat=s):
                yield families, seeds
    else:
        rng = random.Random(seed)
        for _ in range(n):
            yield [rng.randrange(f) for _ in range(f)], [rng.randrange(s) for _ in range(s)]


def paired_interval(records, *, confidence=0.95, draws=None, seed=0, method="bootstrap"):
    """Equal family/seed weight with joint draws across both arms. One family gives no interval."""
    require(type(confidence) in (int, float) and 0 < confidence < 1, "confidence must be in (0,1)")
    require(_seed(seed), "expected an unsigned 64-bit resampling seed")
    require(isinstance(method, str) and method in ("bootstrap", "enumerate"), "unknown paired interval method")
    require(
        draws is None or (method == "bootstrap" and type(draws) is int and 100 <= draws <= _MAX_DRAWS),
        "draws must be 100 to 100000 and apply only to bootstrap",
    )
    cells, digest = _cells(records)
    f, s = len(cells), len(cells[0])
    estimate = math.fsum(x for row in cells for x in row) / (f * s)
    report = {
        "schema": "paired-interval/v1",
        "contrast": "recipient-minus-donor",
        "records_sha256": digest,
        "observations": len(records),
        "examples": len(records) // s,
        "families": f,
        "seeds": s,
        "seed_scope": "conditional" if s == 1 else "crossed",
        "confidence": confidence,
        "method": method,
        "seed": seed if method == "bootstrap" else None,
        "draws": 0,
        "estimate": estimate,
        "status": "unresolved",
        "interval": None,
    }
    if f < 2:
        return {**report, "reason": "insufficient-families"}
    n = 2000 if draws is None else draws
    if method == "enumerate":
        # Avoid constructing a giant integer just to reject an oversized request.
        require(max(f, s) < 7, "enumeration exceeds draw limit")
        n = f**f * s**s
    require(n <= _MAX_DRAWS and n * f * s <= _MAX_VISITS, "resampling exceeds work limit")
    distribution = sorted(
        math.fsum(cells[i][j] for i in fs for j in ss) / (f * s) for fs, ss in _selections(method, seed, n, f, s)
    )
    tail = (1 - Fraction(str(confidence))) / 2
    bounds = [distribution[math.ceil(n * q) - 1] for q in (tail, 1 - tail)]
    return {**report, "status": "measured", "interval": bounds, "draws": n}
