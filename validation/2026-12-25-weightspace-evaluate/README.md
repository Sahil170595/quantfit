# Behavioral rate distortion

[Aggregate measurements](functional.json) from the installed 0.90.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.90.0-py3-none-any.whl
python -I tools/ci_weightspace_evaluate.py
```

The synthetic teacher supplies labels for independent training and held-out draws. Only training labels fit the affine target. Each codec runs on that same checkpoint. This measures one synthetic task and cannot establish general model quality, safety or latency.
