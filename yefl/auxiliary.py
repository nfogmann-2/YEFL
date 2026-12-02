"""Auxiliary 81,984-byte ECU dump analysis (Phase 7)."""
from __future__ import annotations
import hashlib, math
from collections import Counter
from pathlib import Path
from typing import Any


def load(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    data = p.read_bytes()
    return {"path": str(p), "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "data": data}


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    c = Counter(data)
    n = len(data)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def sliding_entropy(data: bytes, window: int = 256, step: int = 128) -> list[dict]:
    out = []
    for off in range(0, max(1, len(data) - window + 1), step):
        chunk = data[off:off + window]
        if len(chunk) < window:
            break
        out.append({"offset": off, "entropy": round(entropy(chunk), 4)})
    return out


def compare(a: bytes, b: bytes) -> dict[str, Any]:
    n = min(len(a), len(b))
    identical_runs = []
    diff_runs = []
    # identical runs
    start = None
    for i in range(n):
        if a[i] == b[i]:
            if start is None:
                start = i
        else:
            if start is not None:
                identical_runs.append((start, i - 1))
                start = None
    if start is not None:
        identical_runs.append((start, n - 1))
    # diff runs
    start = None
    for i in range(n):
        if a[i] != b[i]:
            if start is None:
                start = i
        else:
            if start is not None:
                diff_runs.append((start, i - 1))
                start = None
    if start is not None:
        diff_runs.append((start, n - 1))
    identical_bytes = sum(r[1] - r[0] + 1 for r in identical_runs)
    return {
        "len_a": len(a), "len_b": len(b), "compared": n,
        "identical_bytes": identical_bytes,
        "differing_bytes": n - identical_bytes,
        "identical_runs": [{"start": r[0], "end": r[1], "length": r[1]-r[0]+1} for r in identical_runs],
        "diff_runs": [{"start": r[0], "end": r[1], "length": r[1]-r[0]+1} for r in diff_runs],
    }


def boundary_analysis(data: bytes) -> dict[str, Any]:
    # 64-byte excess hypothesis: file = 0x14000 + 0x40
    return {
        "size": len(data),
        "size_hex": hex(len(data)),
        "excess_over_0x14000": len(data) - 0x14000,
        "first_64_sha256": hashlib.sha256(data[:64]).hexdigest(),
        "last_64_sha256": hashlib.sha256(data[-64:]).hexdigest(),
        "first_64_entropy": round(entropy(data[:64]), 4),
        "last_64_entropy": round(entropy(data[-64:]), 4),
    }


def candidate_strings(data: bytes, min_len: int = 4) -> list[dict]:
    out = []
    cur = bytearray()
    start = 0
    for i, byte in enumerate(data + b"\x00"):
        if 32 <= byte < 127:
            if not cur:
                start = i
            cur.append(byte)
        else:
            if len(cur) >= min_len:
                out.append({"offset": start, "length": len(cur), "value": cur.decode("ascii", "replace")})
            cur = bytearray()
    return out


COMPRESSION_SIGNATURES = [
    (b"\x78\x9c", "zlib default"),
    (b"\x78\x01", "zlib low"),
    (b"\x78\xda", "zlib best"),
    (b"\x1f\x8b", "gzip"),
    (b"\xfd7zXZ", "xz"),
    (b"PK\x03\x04", "zip"),
    (b"BZh", "bzip2"),
    (b"\x89PNG", "png"),
]


def compression_scan(data: bytes) -> list[dict]:
    out = []
    for sig, name in COMPRESSION_SIGNATURES:
        off = 0
        while True:
            i = data.find(sig, off)
            if i < 0:
                break
            out.append({"offset": i, "signature": name})
            off = i + 1
    return out


def correlate(firmware: bytes, auxiliary: bytes, min_len: int = 16) -> list[dict]:
    """Find exact byte sequences from auxiliary present in firmware."""
    out = []
    # slide over auxiliary in chunks
    found_offsets = set()
    skip_until = 0
    for off in range(0, len(auxiliary) - min_len + 1):
        if off < skip_until:
            continue
        chunk = auxiliary[off:off + min_len]
        # skip trivial (all same byte)
        if len(set(chunk)) == 1:
            continue
        idx = firmware.find(chunk)
        if idx >= 0:
            j = 0
            while (off + min_len + j < len(auxiliary) and idx + min_len + j < len(firmware)
                   and auxiliary[off + min_len + j] == firmware[idx + min_len + j]):
                j += 1
            if j + min_len >= min_len + 4:
                out.append({"aux_offset": off, "fw_offset": idx, "length": min_len + j})
                skip_until = off + min_len + j
    return out