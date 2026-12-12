"""Use native CPU PEFT to score, save, import, reload and merge a rectangular Linear adapter."""

import json
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch
from peft import LoraConfig, PeftModel, get_peft_model
from safetensors.numpy import load_file

from quantfit.weightspace import decode, export_lora, import_lora


class Rectangular(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = torch.nn.Linear(5, 3)
        with torch.no_grad():
            self.proj.weight.copy_(torch.arange(15).reshape(3, 5) / 10)
            self.proj.bias.copy_(torch.tensor([0.25, -0.5, 0.75]))

    def forward(self, x):
        return self.proj(x)


def compare(left, right, tol):
    diff = float(torch.max(torch.abs(left - right)))
    assert diff <= tol, (diff, tol)
    return diff


@torch.inference_mode()
def measure(root):
    x = torch.arange(30, dtype=torch.float32).reshape(6, 5) / 10 - 1.0
    base = {key: item.detach().numpy().copy() for key, item in Rectangular().state_dict().items()}
    model = get_peft_model(Rectangular(), LoraConfig(r=2, lora_alpha=6, target_modules=["proj"])).eval()
    layer = model.get_base_model().proj
    layer.lora_A.default.weight.copy_(torch.tensor([[0.25, 0.5, -0.25, 0, 0.75], [-0.5, 1, 0.25, 0.5, 0]]))
    layer.lora_B.default.weight.copy_(torch.tensor([[0.5, 0.25], [-0.5, 1.0], [0.75, -1.0]]))
    expected = model(x)
    model.save_pretrained(root / "native", safe_serialization=True)
    merged_error = compare(expected, model.merge_and_unload()(x), 1.0e-5)
    import_lora(base, root / "native", root / "vector")
    decode(base, root / "vector/manifest.json", root / "target.safetensors")
    target = load_file(root / "target.safetensors")
    reconstructed = Rectangular()
    reconstructed.load_state_dict({k: torch.from_numpy(v.copy()) for k, v in target.items()})
    imported_error = compare(expected, reconstructed(x), 1.0e-5)
    export_lora(base, target, root / "exported", rank=2, alpha=4)
    reloaded = PeftModel.from_pretrained(Rectangular(), str(root / "exported")).eval()
    export_error = compare(expected, reloaded(x), 1.0e-5)
    reload_merged = compare(expected, reloaded.merge_and_unload()(x), 1.0e-5)
    np.testing.assert_array_equal(base["proj.bias"], target["proj.bias"])
    return {
        "torch": torch.__version__,
        "peft": version("peft"),
        "transformers": version("transformers"),
        "shape": [3, 5],
        "rank": 2,
        "input_rows": len(x),
        "max_logit_tolerance": 1.0e-5,
        "native_merge_max_error": merged_error,
        "imported_max_error": imported_error,
        "exported_max_error": export_error,
        "exported_merge_max_error": reload_merged,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps({"version": version("quantfit"), **measure(Path(td))}))
