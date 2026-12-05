import numpy as np
import pytest
from safetensors.numpy import load_file

from quantfit.weightspace import (
    WeightspaceError,
    decode_shallow,
    fit_shallow_encoder,
    predict_shallow,
    shallow_features,
)


def net(seed, h):
    rng = np.random.default_rng(seed)
    return {"w1": rng.normal(size=(h, 2)), "b1": rng.normal(size=h), "w2": rng.normal(size=h), "b2": rng.normal(size=1)}


def test_invariant_complete_decoder(tmp_path):
    pairs = [{"family": str(i), "donor": net(i, 4), "recipient": net(i + 45, 2)} for i in range(6)]
    donor = net(23, 4)
    perm = [2, 3, 1, 0]
    scale = np.array([2.0, 0.125, 4.0, 0.25])
    other = {
        "w1": donor["w1"][perm] * scale[:, None],
        "b1": donor["b1"][perm] * scale,
        "w2": donor["w2"][perm] / scale,
        "b2": donor["b2"],
    }
    np.testing.assert_allclose(shallow_features(donor), shallow_features(other), rtol=1e-12, atol=1e-12)
    encoder = tmp_path / "encoder.json"
    fit_shallow_encoder(pairs, encoder, held_out_families=["new"])
    for n, v in (("first", donor), ("second", other)):
        decode_shallow(encoder, v, tmp_path / n, family="new")
        assert set(load_file(tmp_path / n)) == {"w1", "b1", "w2", "b2"}
    x = [[1, 2], [2, 1]]
    np.testing.assert_allclose(
        predict_shallow(tmp_path / "first", x)["logits"], predict_shallow(tmp_path / "second", x)["logits"]
    )
    with pytest.raises(WeightspaceError):
        decode_shallow(encoder, donor, tmp_path / "bad", family="0")
