"""Check a planted tensor collision, independent of any model task or calibration set."""

import json
from importlib.metadata import version

import numpy as np

from quantfit.weightspace import interference


def measure():
    zero = np.zeros((2, 2))
    x = np.diag([1.0, 0.0])
    y = np.diag([0.0, 1.0])
    base = {"shared": zero, "head": zero.copy()}
    donors = {
        name: {"shared": x, "head": v.copy()}
        for name, v in (("anchor", x), ("parallel", 2 * x), ("orthogonal", y), ("opposed", -x), ("zero", zero))
    }
    report = interference(base, donors)
    assert len(report["rows"]) == 20
    assert report["negative_alignment"] == [
        {"tensor": "head", "donors": ["anchor", "opposed"]},
        {"tensor": "head", "donors": ["opposed", "parallel"]},
    ]
    for row in report["rows"]:
        pair = row["donors"]
        if row["tensor"] == "shared":
            expected = (1.0, 0.0, 1.0)
        elif "zero" in pair:
            expected = (None, None, None)
        elif "orthogonal" in pair:
            expected = (0.0, None, 0.0)
        elif "opposed" in pair:
            expected = (-1.0, 1.0, 1.0)
        else:
            expected = (1.0, 0.0, 1.0)
        assert (row["cosine"], row["sign_disagreement"], row["left_overlap"]) == expected
        assert row["right_overlap"] == expected[-1]
    return {"version": version("quantfit"), "fixture": "axis-aligned rank-one updates", "report": report}


if __name__ == "__main__":
    print(json.dumps(measure(), allow_nan=False))
