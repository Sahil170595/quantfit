# Interchange ordinary PEFT linear LoRA adapters

The committed aggregate was generated on Windows x86-64, CPython 3.12, using a wheel built from this candidate. Install the wheel with its weightspace extra, then run `python -I tools/ci_weightspace_peft.py`. Hosted Linux runs the same installed-wheel program on CPU.

CPU Torch 2.13.0, PEFT 0.22.0 and Transformers 5.17.0 load and merge native and exported adapters on a 3 by 5 layer. The fixture covers ordinary linear LoRA inference with untouched bias, not other adapter variants or end-model quality.
