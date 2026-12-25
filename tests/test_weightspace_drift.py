import json
import math

import numpy as np
import pytest
from safetensors.numpy import save_file

from quantfit.cli import main
from quantfit.weightspace import WeightspaceError, logit_drift, token_drift

VOCAB = {"a": 0, "b": 1}
ARGS = {
    "donor_vocab": VOCAB,
    "recipient_vocab": VOCAB,
    "input_ids": [[0, 1, 1, 0], [1, 0, 1, 0]],
    "attention_mask": [[1, 1, 1, 0], [0, 1, 1, 0]],
}


def model():
    return {"embedding": np.eye(2), "recurrent": np.eye(2) * 0.25, "projection": np.eye(2) * 1.5, "bias": np.zeros(2)}


def test_direction_pairing_and_token_weighted_denominator():
    a = np.zeros((2, 4, 2))
    b = np.full_like(a, np.nan)
    a[0, 0] = [math.log(3), 0]
    b[0, 0] = 0
    b[0, 1] = 0
    b[1, 1] = [math.log(3), 0]
    report = logit_drift(a, b, **ARGS)
    first = 0.75 * math.log(1.5) + 0.25 * math.log(0.5)
    second = 0.5 * math.log(2 / 3) + 0.5 * math.log(2.0)
    assert report["count"] == 3
    assert report["mean_kl_nats"] == pytest.approx((first + second) / 3)
    assert [r["count"] for r in report["by_position"]] == [0, 1, 2, 0]
    assert report["by_position"][0]["mean_kl_nats"] is None
    assert report["by_position"][1]["mean_kl_nats"] == pytest.approx(first)
    assert report["by_position"][2]["mean_kl_nats"] == pytest.approx(second / 2)
    assert report["by_sequence"][0]["mean_kl_nats"] == pytest.approx(first / 2)


def test_stable_offsets_extreme_gaps_and_empty_sequence():
    a = np.full((2, 4, 2), 1e18)
    b = np.zeros_like(a)
    kwargs = ARGS | {"attention_mask": [[1, 1, 1, 1], [0, 0, 0, 0]]}
    report = logit_drift(a, b, **kwargs)
    assert report["mean_kl_nats"] == 0
    assert report["by_sequence"][1] == {"count": 0, "mean_kl_nats": None}
    b[:, :, 0] = -2000
    assert logit_drift(a, b, **kwargs)["mean_kl_nats"] == pytest.approx(1000 - math.log(2))


def test_callback_cannot_mutate_next_input_or_reuse_buffer():
    storage = np.zeros((2, 4, 2))

    def left(input_ids, attention_mask):
        attention_mask[:] = False
        input_ids[:] = 0
        return storage

    def right(input_ids, attention_mask):
        assert input_ids.tolist() == ARGS["input_ids"] and attention_mask.sum() == 5
        storage[:, :, 0] = 3
        return storage

    assert token_drift(left, right, **ARGS)["mean_kl_nats"] > 0


def test_live_checkpoints_mask_hidden_state_and_cli(tmp_path, capsys):
    a, b = model(), model()
    b["bias"][0] = 0.5
    first = token_drift(a, b, **ARGS)
    second = token_drift(a, b, **(ARGS | {"input_ids": [[0, 1, 1, 1], [0, 0, 1, 0]]}))
    assert first["by_sequence"] == second["by_sequence"]
    assert first["by_sequence"][1]["mean_kl_nats"] == pytest.approx(first["by_position"][1]["mean_kl_nats"])
    options = ["weightspace", "token-drift"]
    for flag, tensors in (("donor", a), ("recipient", b)):
        save_file(tensors, str(tmp_path / flag))
        options.extend(["--" + flag, str(tmp_path / flag)])
    path = tmp_path / "spec"
    path.write_text(json.dumps(ARGS))
    assert main(options + ["--spec", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["result"] == first


@pytest.mark.parametrize(
    "bad",
    [
        {"recipient_vocab": {"a": 1, "b": 0}},
        {"donor_vocab": {"a": 0, "b": 0}},
        {"donor_vocab": {}},
        {"recipient_vocab": {"a": False, "b": 1}},
        {"input_ids": [[0, -1, 0, 0], [0, 0, 0, 0]]},
        {"input_ids": np.ones((2, 4))},
        {"input_ids": [[0, 0, 0, 0], [1, 2, 0, 0]]},
        {"attention_mask": [[1, 2, 1, 0], [0, 1, 1, 0]]},
        {"attention_mask": [[0, 1, 0, 1], [1, 0, 1, 0]]},
        {"attention_mask": [[1], [1, 1]]},
    ],
)
def test_alignment_rejected_before_model_call(bad):
    def unexpected(**kwargs):
        pytest.fail("did a forward on invalid input")

    with pytest.raises(WeightspaceError):
        token_drift(unexpected, unexpected, **(ARGS | bad))


def test_bad_model_and_active_nonfinite_scores():
    with pytest.raises(WeightspaceError):
        token_drift(model(), model() | {"bias": np.ones(5)}, **ARGS)
    for logits in (np.zeros((2, 4, 3)), np.full((2, 4, 2), np.nan)):
        with pytest.raises(WeightspaceError):
            logit_drift(logits, logits, **ARGS)


def test_reject_ambiguous_ids_and_logits_and_rescale_large_means():
    with pytest.raises(WeightspaceError):
        token_drift(model(), model(), **(ARGS | {"input_ids": [[True, 1, 0, 0], [0, 1, 1, 0]]}))
    big = [[[2**55 + 1, 2**55]] * 4] * 2
    with pytest.raises(WeightspaceError):
        logit_drift(big, big, **ARGS)
    mixed = [[[2**55 + 1, 2**55], [0.0, 0.0]]]
    config = ARGS | {"input_ids": [[0, 1]], "attention_mask": [[1, 1]]}
    with pytest.raises(WeightspaceError):
        logit_drift(mixed, mixed, **config)

    def adapter(**_):
        return mixed

    with pytest.raises(WeightspaceError):
        token_drift(adapter, adapter, **config)
    donor = np.tile([0.0, -1000.0], (2, 4, 1))
    maxval = np.finfo(float).max
    recipient = np.tile([-maxval, 0.0], (2, 4, 1))
    assert logit_drift(donor, recipient, **ARGS)["mean_kl_nats"] == maxval
