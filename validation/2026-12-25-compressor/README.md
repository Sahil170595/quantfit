# Compressor security update on CPU

[ct.json](ct.json) records the installed editable candidate at the reported source SHA.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, two OpenMP and MKL threads.
The pinned tools/ci/uv.lock includes compressed-tensors 0.21.0.
The locally cached Qwen revision was available offline.

From that commit with uv 0.13.7 and a fresh active virtual environment:

```powershell
uv sync --active --directory tools/ci --locked --no-default-groups --group runtime --group numerical --group tooling --group peft-ci --python 3.12
python -m pip install --no-deps --no-build-isolation -e .
python -m pip check
$env:HF_HUB_OFFLINE='1'
$env:OMP_NUM_THREADS='2'
$env:MKL_NUM_THREADS='2'
python tools/ci_cpu_acceptance.py --backend ct --out ct.json
```

This checks W4A16 RTN packing, reload and finite CPU inference.
It establishes neither GPU AWQ/GPTQ compatibility nor a paired safety result.
The token digest is evidence of a completed generation, not a quality measure.
