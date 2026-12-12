"""Stream indexed SafeTensors and XOR deltas with a bounded tensor-data working set."""

from __future__ import annotations

import hashlib
import math
import os
import re
import stat
import struct
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

import numpy as np

from quantfit.bundle import _no_links, _read

from ._tensors import DTYPES, MAX_MANIFEST_BYTES, canonical, read_json, require, sha
from .codec import _public_io

SCHEMA = "quantfit-indexed-xor/v1"
DEFAULT_BUFFER = 4 * 1024**2
INDEX = "model.safetensors.index.json"


def _check_buffer(value):
    require(type(value) is int and 3 <= value <= 256 * 1024**2, "buffer_bytes must be between 3 and 268435456")
    return value // 3


def _open(path):
    _no_links(path)
    descriptor = os.open(
        path, os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    )
    stream = os.fdopen(descriptor, "rb", buffering=0)
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        stream.close()
        require(False, "shard must be a regular file")
    return stream


@dataclass(frozen=True)
class Span:
    file: Path
    offset: int
    size: int
    dtype: str
    shape: list
    signature: tuple

    def record(self, name, digest):
        return {"name": name, "dtype": self.dtype, "shape": self.shape, "sha256": digest}


def _signature(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def _shard(path, remaining_header):
    with _open(path) as stream:
        observed = os.fstat(stream.fileno())
        signature = _signature(observed)
        size = observed.st_size
        raw = stream.read(8)
        require(len(raw) == 8, "truncated shard prefix")
        n = int.from_bytes(raw, "little")
        require(1 <= n <= min(remaining_header, size - 8), "invalid or oversized shard header")
        header = read_json(stream.read(n))
    metadata = header.pop("__metadata__", {})
    require(isinstance(metadata, dict) and all(isinstance(v, str) for v in metadata.values()), "invalid shard metadata")
    spans = {}
    for key, item in header.items():
        require(
            key and isinstance(item, dict) and item.keys() == {"dtype", "shape", "data_offsets"},
            "invalid tensor header",
        )
        dtype, shape, offsets = item["dtype"], item["shape"], item["data_offsets"]
        require(
            isinstance(dtype, str)
            and dtype in DTYPES
            and isinstance(shape, list)
            and len(shape) <= 64
            and all(type(d) is int and 0 <= d <= 2**63 - 1 for d in shape),
            "invalid tensor layout",
        )
        require(
            isinstance(offsets, list) and len(offsets) == 2 and all(type(d) is int for d in offsets),
            "invalid tensor offsets",
        )
        begin, end = offsets
        width = 2 if dtype == "BF16" else np.dtype(DTYPES[dtype]).itemsize
        require(
            0 <= begin <= end <= size - 8 - n and end - begin == math.prod(shape) * width,
            "tensor offsets disagree with shape",
        )
        spans[key] = Span(path, 8 + n + begin, end - begin, dtype, shape, signature)
    cursor = 8 + n
    for span in sorted(spans.values(), key=lambda s: (s.offset, s.size)):
        require(span.offset == cursor, "overlapping or noncontiguous shard data")
        cursor += span.size
    require(cursor == size, "unclaimed shard bytes")
    return spans, n


def _inventory(index):
    p = Path(index)
    mapping = read_json(_read(p, MAX_MANIFEST_BYTES)).get("weight_map")
    require(isinstance(mapping, dict) and 0 < len(mapping) <= 50000, "invalid or oversized indexed inventory")
    by_file = {}
    for name, file in mapping.items():
        require(
            name
            and name != "__metadata__"
            and isinstance(file, str)
            and re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9._-]*\.safetensors", file)
            and not PureWindowsPath(file).is_reserved(),
            "unsafe or invalid shard name",
        )
        by_file.setdefault(file, set()).add(name)
    require(len({f.casefold() for f in by_file}) == len(by_file), "aliased shard paths")
    inventory = {}
    remaining = MAX_MANIFEST_BYTES
    for file, names in by_file.items():
        spans, n = _shard(p.parent / file, remaining)
        require(spans.keys() == names, "shard contents disagree with index ownership")
        inventory.update(spans)
        remaining -= n
    return inventory


@contextmanager
def _stage(output):
    from quantfit.evidence import _promoter

    out = Path(output).absolute()
    _no_links(out)
    require(not out.exists(), "output already exists")
    promote = _promoter()
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".quantfit-shards-") as temp:
        stage = Path(temp) / "contents"
        stage.mkdir()
        yield stage
        _no_links(out)
        promote(stage, out)


def _process(a, b, destination, chunk):
    require(a.size == b.size, "incompatible tensor byte counts")
    hashes = [hashlib.sha256() for _ in range(3)]
    # Allocate three byte buffers once. Unbuffered I/O and readinto avoid full-tensor copies.
    left, right, out = (bytearray(min(chunk, a.size)) for _ in range(3))
    with _open(a.file) as fa, _open(b.file) as fb:
        require(
            _signature(os.fstat(fa.fileno())) == a.signature and _signature(os.fstat(fb.fileno())) == b.signature,
            "source changed after indexing",
        )
        fa.seek(a.offset)
        fb.seek(b.offset)
        remaining = a.size
        while remaining:
            length = min(chunk, remaining)
            lx, rx, ox = (memoryview(v)[:length] for v in (left, right, out))
            require(fa.readinto(lx) == fb.readinto(rx) == length, "truncated tensor or delta")
            np.bitwise_xor(np.frombuffer(lx, "u1"), np.frombuffer(rx, "u1"), out=np.frombuffer(ox, "u1"))
            for h, buf in zip(hashes, (lx, rx, ox)):
                h.update(buf)
            require(destination.write(ox) == length, "incomplete shard write")
            remaining -= length
        require(
            _signature(os.fstat(fa.fileno())) == a.signature and _signature(os.fstat(fb.fileno())) == b.signature,
            "source changed during streaming",
        )
    return [h.hexdigest() for h in hashes]


@_public_io
def encode_shards(base_index, target_index, out, *, buffer_bytes=DEFAULT_BUFFER):
    """Encode indexed files into an exclusive directory, streaming even a single large tensor."""
    chunk = _check_buffer(buffer_bytes)
    base, target = _inventory(base_index), _inventory(target_index)
    require(base.keys() == target.keys(), "indexed names differ")
    rows, base_records, target_records = [], [], []
    total = 0
    with _stage(out) as stage:
        for i, name in enumerate(sorted(base)):
            a, b = base[name], target[name]
            require((a.dtype, a.shape) == (b.dtype, b.shape), "indexed tensor layouts differ")
            filename = f"delta-{i:06}.bin"
            with (stage / filename).open("xb", buffering=0) as f:
                ha, hb, hx = _process(a, b, f, chunk)
            base_records.append(a.record(name, ha))
            target_records.append(b.record(name, hb))
            rows.append({"name": name, "file": filename, "size": a.size, "delta_sha256": hx})
            total += a.size
        doc = {
            "schema": SCHEMA,
            "base_sha256": sha(canonical(base_records)),
            "target_sha256": sha(canonical(target_records)),
            "tensors": rows,
        }
        raw = canonical(doc)
        require(len(raw) <= MAX_MANIFEST_BYTES, "indexed manifest exceeds limit")
        (stage / "manifest.json").write_bytes(raw)
    return {
        "codec": SCHEMA,
        "base_sha256": doc["base_sha256"],
        "target_sha256": doc["target_sha256"],
        "tensor_count": len(rows),
        "incremental_bytes": total + len(raw),
        "buffer_bytes": buffer_bytes,
    }


@_public_io
def decode_shards(base_index, artifact, out, *, buffer_bytes=DEFAULT_BUFFER):
    """Verify and reconstruct a new standard SafeTensors index and one shard per tensor."""
    chunk = _check_buffer(buffer_bytes)
    base = _inventory(base_index)
    artifact = Path(artifact)
    doc = read_json(_read(artifact, MAX_MANIFEST_BYTES))
    rows = doc.get("tensors")
    require(
        doc.get("schema") == SCHEMA and isinstance(rows, list) and len(rows) == len(base),
        "invalid indexed delta declaration",
    )
    base_records, target_records, mapping = [], [], {}
    total = 0
    with _stage(out) as stage:
        for i, (name, row) in enumerate(zip(sorted(base), rows)):
            a = base[name]
            expected = f"delta-{i:06}.bin"
            require(
                isinstance(row, dict)
                and row.get("name") == name
                and row.get("file") == expected
                and type(row.get("size")) is int
                and row["size"] == a.size,
                "invalid indexed delta member",
            )
            path = artifact.parent / expected
            _no_links(path)
            observed = path.stat()
            require(observed.st_size == a.size, "incorrect delta size")
            delta = Span(path, 0, a.size, a.dtype, a.shape, _signature(observed))
            filename = f"model-{i:06}.safetensors"
            header = canonical({name: {"dtype": a.dtype, "shape": a.shape, "data_offsets": [0, a.size]}})
            header += b" " * (-len(header) % 8)
            with (stage / filename).open("xb", buffering=0) as f:
                f.write(struct.pack("<Q", len(header)) + header)
                ha, hx, hb = _process(a, delta, f, chunk)
            require(hx == row.get("delta_sha256"), "delta digest mismatch")
            base_records.append(a.record(name, ha))
            target_records.append(a.record(name, hb))
            mapping[name] = filename
            total += a.size
        digest = sha(canonical(target_records))
        require(
            sha(canonical(base_records)) == doc.get("base_sha256") and digest == doc.get("target_sha256"),
            "indexed checkpoint commitment mismatch",
        )
        (stage / INDEX).write_bytes(canonical({"metadata": {"total_size": total}, "weight_map": mapping}))
    return {
        "codec": SCHEMA,
        "logical_sha256": digest,
        "tensor_count": len(rows),
        "data_bytes": total,
        "buffer_bytes": buffer_bytes,
    }
