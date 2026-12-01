#!/usr/bin/env python3
"""Read-only exploratory inspector for firmware dumps.

This tool never writes to the source directory. It prints JSON-safe data only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

ASCII_STRING = re.compile(rb"[ -~]{5,}")
UTF16LE_STRING = re.compile(rb"(?:[ -~]\x00){4,}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def hexdump(data: bytes, offset: int = 0, width: int = 16) -> list[str]:
    lines = []
    for i in range(0, len(data), width):
        chunk = data[i:i + width]
        hexpart = " ".join(f"{b:02X}" for b in chunk)
        asciipart = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{offset + i:08X}  {hexpart:<47}  |{asciipart}|")
    return lines


def strings(data: bytes, pattern: re.Pattern[bytes], encoding: str, limit: int) -> list[str]:
    out: list[str] = []
    for match in pattern.finditer(data):
        try:
            text = match.group(0).decode(encoding)
        except UnicodeDecodeError:
            continue
        out.append(text)
        if len(out) >= limit:
            break
    return out


def detect_format(data: bytes, name: str) -> str:
    stripped = data.lstrip()
    if stripped.startswith(b":"):
        return "INTEL_HEX"
    if stripped[:1] in (b"S", b"s"):
        return "SRECORD"
    if data[:4] == b"\x7fELF":
        return "ELF"
    if data[:2] == b"MZ":
        return "PE"
    if data[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"):
        return "ZIP"
    if name.lower().endswith((".bin", ".rom", ".fw", ".hex")):
        return "RAW_OR_TEXT_CANDIDATE"
    return "UNKNOWN_RAW"


def inspect_file(path: Path, string_limit: int, dump_prefix: int) -> dict[str, Any]:
    stat = path.stat()
    with path.open("rb") as f:
        prefix = f.read(dump_prefix)
        f.seek(0)
        data = f.read()
    counts = Counter(data)
    total = len(data) or 1
    top = [{"byte": f"0x{b:02X}", "count": c, "percent": round(100.0 * c / total, 3)} for b, c in counts.most_common(12)]
    return {
        "path": str(path),
        "name": path.name,
        "size": stat.st_size,
        "sha256": sha256_file(path),
        "format_guess": detect_format(data, path.name),
        "entropy_shannon": round(entropy(data), 6),
        "unique_byte_values": len(counts),
        "top_bytes": top,
        "first_256_hexdump": hexdump(prefix[:256]),
        "ascii_strings_first_100": strings(data, ASCII_STRING, "ascii", string_limit),
        "utf16le_strings_first_50": strings(data, UTF16LE_STRING, "utf-16-le", 50),
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="files to inspect read-only")
    parser.add_argument("--string-limit", type=int, default=100)
    parser.add_argument("--prefix", type=int, default=256)
    args = parser.parse_args(list(argv) if argv is not None else None)
    results = []
    for p in args.paths:
        if not p.is_file():
            print(f"missing: {p}", file=sys.stderr)
            return 2
        results.append(inspect_file(p, args.string_limit, args.prefix))
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
