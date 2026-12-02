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


def verify(path_a: str | Path, path_b: str | Path) -> dict[str, Any]:
    a = load(path_a); b = load(path_b)
    cmp = compare(a["data"], b["data"])
    # resolve matching-byte count
    matching = sum(1 for i in range(min(len(a["data"]), len(b["data"]))) if a["data"][i] == b["data"][i])
    return {
        "a": {"path": a["path"], "size": a["size"], "sha256": a["sha256"]},
        "b": {"path": b["path"], "size": b["size"], "sha256": b["sha256"]},
        "sizes_equal": a["size"] == b["size"],
        "hashes_equal": a["sha256"] == b["sha256"],
        "matching_bytes": matching,
        "comparison": cmp,
        "entropy_a": round(entropy(a["data"]), 4),
        "entropy_b": round(entropy(b["data"]), 4),
        "boundary_a": boundary_analysis(a["data"]),
        "boundary_b": boundary_analysis(b["data"]),
    }


def statistics(data: bytes) -> dict[str, Any]:
    from collections import Counter
    n = len(data)
    c = Counter(data)
    # chi-square vs uniform
    expected = n / 256.0
    chi2 = sum((v - expected) ** 2 / expected for v in c.values()) if expected else 0.0
    # serial correlation (lag 1)
    if n > 1:
        mean = sum(data) / n
        num = sum((data[i] - mean) * (data[(i+1) % n] - mean) for i in range(n))
        den = sum((x - mean) ** 2 for x in data)
        serial = num / den if den else 0.0
    else:
        serial = 0.0
    # runs of identical bytes
    runs = 1
    for i in range(1, n):
        if data[i] != data[i-1]:
            runs += 1
    return {
        "size": n,
        "unique_bytes": len(c),
        "entropy": round(entropy(data), 4),
        "chi_square_uniform": round(chi2, 2),
        "serial_correlation": round(serial, 6),
        "runs": runs,
        "most_common": c.most_common(5),
    }


def characterize_region(data: bytes, start: int, end: int) -> dict[str, Any]:
    chunk = data[start:end+1]
    return {
        "start": start, "end": end, "length": len(chunk),
        "entropy": round(entropy(chunk), 4),
        "unique_bytes": len(set(chunk)),
        "statistics": statistics(chunk),
    }


def register_acquisition(path: str | Path, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
    a = load(path)
    md = dict(metadata or {})
    md.setdefault("ecu_model", "UNKNOWN")
    md.setdefault("ecu_variant", "UNKNOWN")
    md.setdefault("physical_ecu", "UNKNOWN")
    md.setdefault("power_cycled", "UNKNOWN")
    md.setdefault("acquisition_session", "UNKNOWN")
    return {
        "acquisition_id": None,
        "path": a["path"],
        "size": a["size"],
        "sha256": a["sha256"],
        "metadata": md,
        "data": a["data"],
    }


def classify_stability(values: list[bytes | int]) -> str:
    # values: list of per-acquisition values for one offset/block
    if not values:
        return "UNKNOWN"
    if len(set(v if not isinstance(v, (bytes, bytearray)) else bytes(v) for v in values)) == 1:
        # all same
        if len(values) == 1:
            return "CONSTANT_SINGLE"
        return "CONSTANT_ACROSS_ALL"
    # changes
    if len(set(type(v).__name__ for v in values)) > 1:
        return "UNKNOWN"
    return "CHANGES_BETWEEN_READS"


def compare_series(acquisitions: list[dict[str, Any]], block_size: int = 1) -> dict[str, Any]:
    if not acquisitions:
        return {"acquisitions": 0, "blocks": []}
    n = len(acquisitions)
    data_list = [a["data"] for a in acquisitions]
    length = min(len(d) for d in data_list)
    # per-offset classification
    offset_classes = {}
    counts = {}
    for i in range(length):
        vals = [d[i] for d in data_list]
        c = "CONSTANT_ACROSS_ALL" if len(set(vals)) == 1 else "CHANGES_BETWEEN_READS"
        offset_classes[i] = c
        counts[c] = counts.get(c, 0) + 1
    # block-level
    blocks = []
    if block_size > 1:
        nb = length // block_size
        for bi in range(nb):
            off = bi * block_size
            chunks = [d[off:off+block_size] for d in data_list]
            stable = all(chunks[0] == c for c in chunks[1:])
            blocks.append({"offset": off, "length": block_size,
                           "stable": stable,
                           "classification": "CONSTANT_ACROSS_ALL" if stable else "CHANGES_BETWEEN_READS"})
    return {
        "acquisition_count": n,
        "compared_length": length,
        "offset_counts": counts,
        "block_size": block_size,
        "blocks": blocks,
    }


def region_history(acquisitions: list[dict[str, Any]], start: int, end: int) -> dict[str, Any]:
    out = []
    for a in acquisitions:
        d = a["data"]
        chunk = d[start:end+1]
        out.append({
            "path": a.get("path", a.get("acquisition_id")),
            "sha256": a.get("sha256"),
            "region_entropy": round(entropy(chunk), 4),
            "region_hex_prefix": chunk[:16].hex(),
        })
    # stability
    chunks = [a["data"][start:end+1] for a in acquisitions]
    stable = all(chunks[0] == c for c in chunks[1:]) if len(chunks) > 1 else None
    return {"start": start, "end": end, "length": end - start + 1,
            "stable_across_all": stable, "acquisitions": out}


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