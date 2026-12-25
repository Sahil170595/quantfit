# Conflict-aware merging

[Aggregate measurements](functional.json) from the installed 0.87.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.87.0-py3-none-any.whl
python -I tools/ci_weightspace_ties.py
```

The hand check fixes the trim, conflict, abstention and zero cases. The behavioral comparison measures two synthetic source tasks and a control direction excluded from fitting. These counts cannot establish a general advantage or model safety.

The aggregate counts show a tradeoff. TIES improves the first source task here and loses correct predictions on the second source and the held-out control relative to equal weighted addition.
