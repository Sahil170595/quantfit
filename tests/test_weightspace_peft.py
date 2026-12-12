import json

import numpy as np
import pytest
from safetensors.numpy import load_file

from quantfit.weightspace import WeightspaceError, decode, export_lora, import_lora


def test_rectangular_native_layout_and_bias_policy(tmp_path):
    base = {"proj.weight": np.zeros((2, 3), "f4"), "proj.bias": np.ones(2, "f4")}
    target = dict(base, **{"proj.weight": np.array([[1, 2, 3], [-1, -2, -3]], "f4")})
    adapter = tmp_path / "adapter"
    export_lora(base, target, adapter, rank=1, alpha=3)
    factors = load_file(adapter / "adapter_model.safetensors")
    assert sorted(a.shape for a in factors.values()) == [(1, 3), (2, 1)]
    artifact = tmp_path / "artifact"
    import_lora(base, adapter, artifact)
    decode(base, artifact / "manifest.json", tmp_path / "model")
    loaded = load_file(tmp_path / "model")
    np.testing.assert_allclose(loaded["proj.weight"], target["proj.weight"], atol=2e-6)
    np.testing.assert_array_equal(loaded["proj.bias"], base["proj.bias"])
    cfg = json.loads((adapter / "adapter_config.json").read_text())
    cfg["use_dora"] = True
    (adapter / "adapter_config.json").write_text(json.dumps(cfg))
    with pytest.raises(WeightspaceError, match="use_dora"):
        import_lora(base, adapter, tmp_path / "bad")
    with pytest.raises(WeightspaceError, match="matrix weights"):
        export_lora(base, dict(target, **{"proj.bias": np.zeros(2, "f4")}), tmp_path / "bad", rank=1)
