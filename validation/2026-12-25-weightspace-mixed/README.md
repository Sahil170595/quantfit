# Mixed rank budgets

[Aggregate measurements](functional.json) from the installed 0.89.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.89.0-py3-none-any.whl
python -I tools/ci_weightspace_mixed.py
```

The installed run enumerates fixed assignments on two planted diagonal matrices plus a dense bias. At every serialized cost transition it checks the independently decoded optimum, including the first infeasible byte below the minimum. It cannot establish task performance or scalability.
