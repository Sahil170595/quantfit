# Stream indexed checkpoint deltas through bounded buffers

The committed aggregate was generated on Windows x86-64, CPython 3.12, using a wheel built from this candidate. Install the wheel with its weightspace extra, then run `python -I tools/ci_weightspace_shards.py`. Hosted Linux runs the same installed-wheel program on CPU.

The isolated process encodes and decodes 64 MiB of tensor data, with a 48 MiB tensor, 192 KiB of data buffers and a 24 MiB peak-growth limit. Linux additionally enforces 24 MiB virtual-address headroom, Windows records observed peak working set. Library loading and index metadata are separate from the tensor buffer. These synthetic dimensions do not measure throughput on production checkpoints.
