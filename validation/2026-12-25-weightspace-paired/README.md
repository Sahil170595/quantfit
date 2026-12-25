# Paired uncertainty across families

[Aggregate measurements](functional.json) from the installed 0.94.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.94.0-py3-none-any.whl
python -I tools/ci_weightspace_paired.py
```

The installed checker compares ordered enumeration and fixed-seed bootstrap against a separate frequency-count calculation. It also duplicates examples inside one family and exercises the unresolved case. These small synthetic controls check arithmetic and grouping only. They cannot establish statistical coverage or real model transfer.
