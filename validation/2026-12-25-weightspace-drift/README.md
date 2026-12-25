# Paired token drift

[Aggregate measurements](functional.json) from the installed 0.91.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.91.0-py3-none-any.whl
python -I tools/ci_weightspace_drift.py
```

The installed run compares a seeded causal CPU network with its grouped 4-bit reconstruction on paired prefixes. A separate scalar calculation checks KL and an identical arm checks zero. These synthetic probes cannot establish downstream quality or safety.
