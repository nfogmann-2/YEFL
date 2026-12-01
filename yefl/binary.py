"""Low-level binary analysis primitives.

All offsets returned by this module are RAW FILE OFFSETS unless a parameter is
explicitly named ``cpu_address``. Never treat one as the other implicitly.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Iterable

ASCII_PATTERN = re.compile(rb"[ -~]{5,}")
UTF16LE_PATTERN = re.compile(rb"(?:[ -~]\x00){4,}")


def entropy(data: bytes) -> float:
    """Shannon entropy in bits per byte."""
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def byte_histogram(data: bytes, top: int = 16) -> list[dict[str, Any]]:
    counts = Counter(data)
    total = len(data) or 1
    return [
        {"byte": f"0x{value:02X}", "count": count, "percent": round(count * 100.0 / total, 3)}
        for value, count in counts.most_common(top)
    ]


def entropy_windows(
    data: bytes,
    *,
    window: int = 4096,
    step: int | None = None,
    max_windows: int = 2048,
) -> list[dict[str, Any]]:
    step = step or window
    if window <= 0 or step <= 0:
        raise ValueError("window and step must be positive")
    results: list[dict[str, Any]] = []
    for offset in range(0, len(data), step):
        chunk = data[offset:offset + window]
        if not chunk:
            break
        value = entropy(chunk)
        if value < 0.5:
            note = "very low entropy; likely uniform fill or padding (classification still UNKNOWN)"
        elif value < 2.5:
            note = "low entropy; possible table/padding/text structure"
        elif value < 5.5:
            note = "mixed entropy; structure present but purpose unknown"
        elif value < 7.2:
            note = "high entropy; compressed/encrypted data possible"
        else:
            note = "very high entropy; compressed/encrypted/random data possible"
        results.append({
            "file_offset": offset,
            "length": len(chunk),
            "entropy": round(value, 6),
            "classification": "UNKNOWN",
            "explanation": note,
        })
        if len(results) >= max_windows:
            break
    return results


def hexdump(data: bytes, *, base_offset: int = 0, width: int = 16, limit_lines: int | None = None) -> list[str]:
    lines: list[str] = []
    for index in range(0, len(data), width):
        chunk = data[index:index + width]
        hex_part = " ".join(f"{byte:02X}" for byte in chunk)
        ascii_part = "".join(chr(byte) if 32 <= byte < 127 else "." for byte in chunk)
        lines.append(f"{base_offset + index:08X}  {hex_part:<47}  |{ascii_part}|")
        if limit_lines is not None and len(lines) >= limit_lines:
            break
    return lines


def find_ascii_strings(
    data: bytes,
    *,
    min_length: int = 5,
    limit: int = 1000,
    base_offset: int = 0,
) -> list[dict[str, Any]]:
    pattern = re.compile(rb"[ -~]{%d,}" % min_length)
    return [
        {"file_offset": base_offset + match.start(), "text": match.group(0).decode("ascii"), "encoding": "ascii"}
        for match in pattern.finditer(data)
    ][:limit]


def find_utf16le_strings(
    data: bytes,
    *,
    min_chars: int = 4,
    limit: int = 1000,
    base_offset: int = 0,
) -> list[dict[str, Any]]:
    pattern = re.compile(rb"(?:[ -~]\x00){%d,}" % min_chars)
    output: list[dict[str, Any]] = []
    for match in pattern.finditer(data):
        raw = match.group(0)
        try:
            text = raw.decode("utf-16-le")
        except UnicodeDecodeError:
            continue
        output.append({
            "file_offset": base_offset + match.start(),
            "text": text,
            "encoding": "utf-16-le",
        })
        if len(output) >= limit:
            break
    return output


def find_byte_pattern(data: bytes, pattern: bytes, *, limit: int = 10000, base_offset: int = 0) -> list[int]:
    if not pattern:
        raise ValueError("pattern must not be empty")
    offsets: list[int] = []
    start = 0
    while len(offsets) < limit:
        found = data.find(pattern, start)
        if found < 0:
            break
        offsets.append(base_offset + found)
        start = found + 1
    return offsets


def compare_bytes(a: bytes, b: bytes, *, max_regions: int = 512) -> dict[str, Any]:
    """Byte-wise comparison. Offsets are raw indexes into the supplied buffers."""
    common = min(len(a), len(b))
    longest = max(len(a), len(b)) or 1
    equal_common = 0
    regions: list[dict[str, int]] = []
    region_start: int | None = None
    first_difference: int | None = None

    for index in range(common):
        if a[index] == b[index]:
            equal_common += 1
            if region_start is not None:
                regions.append({"start": region_start, "end": index})
                region_start = None
                if len(regions) >= max_regions:
                    break
        else:
            if first_difference is None:
                first_difference = index
            if region_start is None:
                region_start = index
    if region_start is not None and len(regions) < max_regions:
        regions.append({"start": region_start, "end": common})

    differing = common - equal_common
    return {
        "length_a": len(a),
        "length_b": len(b),
        "same_length": len(a) == len(b),
        "identical": len(a) == len(b) and differing == 0,
        "equal_bytes_in_common_range": equal_common,
        "differing_bytes_in_common_range": differing,
        "similarity_over_common_range": round(equal_common / common, 6) if common else 0.0,
        "similarity_over_longest": round(equal_common / longest, 6),
        "first_difference": first_difference,
        "changed_regions": regions,
        "regions_truncated": len(regions) >= max_regions,
    }


def repeated_quadgrams(data: bytes, *, top: int = 12, min_count: int = 4) -> list[dict[str, Any]]:
    if len(data) < 4:
        return []
    counts = Counter(data[index:index + 4] for index in range(len(data) - 3))
    return [
        {"hex": pattern.hex().upper(), "count": count}
        for pattern, count in counts.most_common()
        if count >= min_count
    ][:top]


def longest_run(data: bytes, *, value: int | None = None) -> dict[str, Any]:
    if not data:
        return {"value": None, "length": 0, "start": 0}
    if value is None:
        best_value = data[0]
        best_length = 1
        best_start = 0
        current_value = data[0]
        current_length = 1
        current_start = 0
        for index in range(1, len(data)):
            if data[index] == current_value:
                current_length += 1
            else:
                if current_length > best_length:
                    best_value, best_length, best_start = current_value, current_length, current_start
                current_value = data[index]
                current_length = 1
                current_start = index
        if current_length > best_length:
            best_value, best_length, best_start = current_value, current_length, current_start
        return {"value": f"0x{best_value:02X}", "length": best_length, "start": best_start}
    start: int | None = None
    best_start = 0
    best_length = 0
    current_length = 0
    for index, byte in enumerate(data):
        if byte == value:
            if start is None:
                start = index
            current_length += 1
            if current_length > best_length:
                best_start = start
                best_length = current_length
        else:
            start = None
            current_length = 0
    return {"value": f"0x{value:02X}", "length": best_length, "start": best_start}


def detect_vector_table(
    data: bytes,
    *,
    file_offset: int = 0,
    endian: str = "big",
    width: int = 4,
    max_entries: int = 256,
    plausible_ranges: Iterable[tuple[int, int]] | None = None,
) -> dict[str, Any]:
    """Inspect a candidate vector table without asserting a CPU architecture.

    The returned ``file_offset`` values are raw offsets. Candidate addresses are
    decoded values only; they are not mapped to the file until a memory map is
    established.
    """
    if endian not in {"big", "little"}:
        raise ValueError("endian must be 'big' or 'little'")
    if width not in {2, 4}:
        raise ValueError("width must be 2 or 4")
    ranges = list(plausible_ranges or [])
    entries: list[dict[str, Any]] = []
    plausible_count = 0
    limit = min(len(data) // width, max_entries)
    for index in range(limit):
        offset = index * width
        value = int.from_bytes(data[offset:offset + width], endian)
        plausible = value not in (0, (1 << (width * 8)) - 1)
        if ranges:
            plausible = plausible and any(low <= value <= high for low, high in ranges)
        if plausible:
            plausible_count += 1
        entries.append({
            "index": index,
            "file_offset": file_offset + offset,
            "decoded_value": f"0x{value:0{width * 2}X}",
            "plausible": plausible,
        })
    return {
        "file_offset": file_offset,
        "endian": endian,
        "width_bytes": width,
        "entries_examined": len(entries),
        "plausible_entries": plausible_count,
        "classification": "UNKNOWN",
        "explanation": "A vector-like table is only a hypothesis until CPU architecture and reset behaviour are verified.",
        "entries": entries,
    }


def pointer_candidates(
    data: bytes,
    *,
    endian: str = "big",
    width: int = 4,
    alignment: int = 4,
    limit: int = 200,
    known_base_addresses: Iterable[int] = (0x00000000, 0xFF000000),
) -> dict[str, Any]:
    """Find aligned words that could be pointers into the image under candidate bases."""
    bases = list(known_base_addresses)
    hits: list[dict[str, Any]] = []
    for offset in range(0, len(data) - width + 1, alignment):
        value = int.from_bytes(data[offset:offset + width], endian)
        for base in bases:
            target = value - base
            if 0 <= target < len(data):
                hits.append({
                    "file_offset": offset,
                    "decoded_value": f"0x{value:08X}",
                    "candidate_base": f"0x{base:08X}",
                    "candidate_target_file_offset": target,
                })
                break
        if len(hits) >= limit:
            break
    return {
        "endian": endian,
        "width_bytes": width,
        "alignment": alignment,
        "candidate_bases": [f"0x{base:08X}" for base in bases],
        "hits": hits,
        "truncated": len(hits) >= limit,
        "classification": "UNKNOWN",
        "explanation": "Pointer candidates depend on unproven base-address assumptions.",
    }
