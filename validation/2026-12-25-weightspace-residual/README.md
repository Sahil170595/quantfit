# Shared residual quantization

[Aggregate measurements](functional.json) from the installed 0.88.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.88.0-py3-none-any.whl
python -I tools/ci_weightspace_residual.py
```

Group sizes match exact on-disk lengths using the tensor dimensions alone. No labels or held-out inputs select them. The synthetic affine heads show both benefit and harm at equal bytes. Logit error is neither classification accuracy nor a model-safety measure.
