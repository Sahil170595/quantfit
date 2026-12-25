# Weight edits and quantization

[Aggregate measurements](functional.json) from the installed 0.95.0 wheel.
Windows x64, Intel Core i9-13980HX, Python 3.12.13, NumPy 2.4.6,
SafeTensors 0.8.0. The hosted installed-distribution job
repeats the assertions. From this source revision with the locked tools/ci
runtime, numerical and tooling groups active, run

```sh
python -m pip wheel --no-deps --no-build-isolation -w dist .
python -m pip install --no-deps --force-reinstall dist/quantfit-0.95.0-py3-none-any.whl
python -I tools/ci_weightspace_factorial.py
```

The installed checker evaluates additive and interacting one-hot classifier fixtures. It cross-checks each count with a scalar rounding rule and verifies that dropping a cell suppresses the contrast. These are synthetic controls for execution and arithmetic without evidence for larger models or other quantizers.
