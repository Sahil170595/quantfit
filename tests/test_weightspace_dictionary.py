import numpy as np
import pytest

from quantfit.weightspace import WeightspaceError, fit_head_dictionary, predict_head, translate_head


def test_translated_standalone_and_family_guards(tmp_path):
    pairs = []
    for i in range(1, 5):
        w = np.array([[-i, 0], [i, 0]], float)
        pairs.append(
            {
                "family": f"family-{i}",
                "labels": ["a", "b"],
                "donor_weight": w,
                "donor_bias": [0, 0],
                "recipient_weight": w[:, :1],
                "recipient_bias": [0, 0],
            }
        )
    path = tmp_path / "dictionary.json"
    fit_head_dictionary(pairs, path, held_out_families=["unseen"], vocabulary=["x"], labels=["a", "b"])
    options = {
        "dictionary": path,
        "family": "unseen",
        "donor_weight": [[-5, 0], [5, 0]],
        "donor_bias": [0, 0],
        "labels": ["a", "b"],
    }
    translate_head(**options, out=tmp_path / "model")
    assert predict_head(tmp_path / "model/manifest.json", "x")["label"] == "b"
    for change in ({"family": "family-1"}, {"labels": ["b", "a"]}, {"donor_weight": pairs[0]["donor_weight"]}):
        with pytest.raises(WeightspaceError):
            translate_head(**(options | change), out=tmp_path / "bad")
    with pytest.raises(WeightspaceError):
        fit_head_dictionary(
            pairs, tmp_path / "bad", held_out_families=["family-2"], vocabulary=["x"], labels=["a", "b"]
        )
