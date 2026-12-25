# Bounded SQL evaluation

[Aggregate measurements](functional.json) from the installed 0.92.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.92.0-py3-none-any.whl
python -I tools/ci_weightspace_sql.py
```

The deterministic synthetic causal checkpoints exercise autoregressive emission, SQL execution, equivalent filters, malformed projections, row limits and token exhaustion. They are not trained text-to-SQL models. These counts cannot establish general language understanding or safety.
