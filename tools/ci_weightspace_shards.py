"""Compare streaming logical identity to one-shot and measure an isolated worker's peak RSS."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import numpy as np
import psutil
from safetensors import safe_open
from safetensors.numpy import save_file

from quantfit.evidence import _promoter
from quantfit.weightspace import WeightspaceError, decode_shards, encode_shards
from quantfit.weightspace._tensors import MAX_FILE_BYTES, checkpoint, identity

MIB = 1024**2
BUFFER = 192 * 1024
HEADROOM = 24 * MIB


def peak():
    if os.name == "nt":
        return psutil.Process().memory_info().peak_wset
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def worker(root):
    _promoter()
    before = peak()
    if sys.platform.startswith("linux"):
        import resource

        cap = psutil.Process().memory_info().vms + HEADROOM
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    else:
        cap = None
    base, target = (root / d / "index.json" for d in ("base", "target"))
    rec = encode_shards(base, target, root / "delta", buffer_bytes=BUFFER)
    result = decode_shards(base, root / "delta/manifest.json", root / "restored", buffer_bytes=BUFFER)
    after = peak()
    assert after - before <= HEADROOM, (before, after)
    return {
        "buffer_bytes": BUFFER,
        "rss_high_water_before_bytes": before,
        "rss_high_water_after_bytes": after,
        "peak_rss_growth_bytes": max(0, after - before),
        "growth_limit_bytes": HEADROOM,
        "linux_address_space_cap_bytes": cap,
        "logical_sha256": result["logical_sha256"],
        "incremental_bytes": rec["incremental_bytes"],
    }


def published_digest(root):
    mapping = json.loads((root / "model.safetensors.index.json").read_text())["weight_map"]
    records = []
    for name, member in sorted(mapping.items()):
        with safe_open(root / member, framework="numpy") as native:
            assert native.keys() == [name]
            data = native.get_slice(name)
            shape, dtype = data.get_shape(), data.get_dtype()
            assert len(shape) == 1 and dtype == "U32"
            digest = hashlib.sha256()
            count = BUFFER // np.dtype("<u4").itemsize
            for i in range(0, shape[0], count):
                digest.update(data[i : min(shape[0], i + count)])
        records.append({"name": name, "dtype": dtype, "shape": shape, "sha256": digest.hexdigest()})
    return hashlib.sha256(json.dumps(records, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def measure(root):
    expected = None
    for d in ("base", "target"):
        path = root / d
        path.mkdir()
        arrays = {"large": np.arange(12 * MIB, dtype="<u4"), "other": np.arange(4 * MIB, dtype="<u4")}
        if d == "target":
            for arr in arrays.values():
                arr ^= np.uint32(0x845F)
            expected = identity(checkpoint(arrays, MAX_FILE_BYTES)[1])
        mapping = {}
        for i, (name, value) in enumerate(arrays.items()):
            file = f"part-{i}.safetensors"
            save_file({name: value}, path / file)
            mapping[name] = file
        (path / "index.json").write_text(json.dumps({"weight_map": mapping}))
        del arrays, value
    raw = subprocess.check_output([sys.executable, "-I", __file__, "--worker", str(root)], text=True)
    result = json.loads(raw)
    observed = published_digest(root / "restored")
    assert observed == result["logical_sha256"] == expected
    (root / "target/part-1.safetensors").unlink()
    try:
        encode_shards(root / "base/index.json", root / "target/index.json", root / "missing", buffer_bytes=BUFFER)
    except WeightspaceError:
        assert not (root / "missing").exists()
    else:
        raise AssertionError("accepted missing shard")
    return {
        "version": version("quantfit"),
        "platform": sys.platform,
        "checkpoint_data_bytes": 64 * MIB,
        "largest_tensor_bytes": 48 * MIB,
        "one_shot_sha256": expected,
        "published_shards_sha256": observed,
        "missing_shard_published": False,
        **result,
    }


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        print(json.dumps(worker(Path(sys.argv[2]))))
    else:
        with tempfile.TemporaryDirectory() as td:
            print(json.dumps(measure(Path(td))))
