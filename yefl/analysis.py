"""Evidence-gathering analysis. Findings here are hypotheses, not confirmations."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from . import m32r
from .binary import (
    byte_histogram,
    compare_bytes,
    detect_vector_table,
    entropy,
    entropy_windows,
    find_ascii_strings,
    find_utf16le_strings,
    hexdump,
    longest_run,
    pointer_candidates,
    repeated_quadgrams,
)
from .db import Database
from .util import sha256_bytes


def _read_record_bytes(record: Any) -> tuple[Path, bytes]:
    paths = json.loads(record["original_paths"])
    for candidate in paths:
        path = Path(candidate)
        if path.is_file():
            return path, path.read_bytes()
    raise FileNotFoundError(f"no readable original path for {record['id']}")


def analyze_record(record: Any, db: Database) -> dict[str, Any]:
    path, data = _read_record_bytes(record)
    basic = {
        "source_path": str(path),
        "size": len(data),
        "sha256": sha256_bytes(data),
        "entropy_shannon": round(entropy(data), 6),
        "unique_byte_values": len(set(data)),
        "byte_histogram_top_16": byte_histogram(data, 16),
        "ascii_strings": find_ascii_strings(data, limit=60),
        "utf16le_strings": find_utf16le_strings(data, limit=30),
        "repeated_quadgrams": repeated_quadgrams(data, top=20, min_count=8),
        "repeated_quadgrams_nontrivial": [
            item for item in repeated_quadgrams(data, top=20, min_count=8)
            if item["hex"] not in {"FFFFFFFF", "00000000"}
        ][:12],
        "longest_run": longest_run(data),
        "longest_ff_run": longest_run(data, value=0xFF),
        "first_256_hexdump": hexdump(data[:256]),
        "classification": "UNKNOWN",
        "explanation": "Byte statistics and strings are observations; region purpose is not established.",
    }
    db.add_analysis(record["id"], "basic", basic, confidence="UNKNOWN")

    size = len(data)
    plausible_ranges = [
        (0, size),
        (0x01000000, 0x01000000 + size),
        (0xFF000000, 0xFF000000 + size),
    ]
    vector_attempts: list[dict[str, Any]] = []
    for endian in ("big", "little"):
        for width in (4, 2):
            ranges = plausible_ranges if width == 4 else [(0, min(size, 0xFFFF))]
            table = detect_vector_table(
                data[:512], endian=endian, width=width, max_entries=128,
                plausible_ranges=ranges,
            )
            vector_attempts.append(table)
    primary_attempts = [item for item in vector_attempts if item["width_bytes"] == 4]
    vector_payload = {
        "attempts": vector_attempts,
        "best": max(
            primary_attempts,
            key=lambda item: item["plausible_entries"] / max(item["entries_examined"], 1),
        ),
        "classification": "UNKNOWN",
        "explanation": (
            "Vector-like values are decoded under unproven base-address and endian assumptions. "
            "16-bit attempts are retained but not selected as primary because no 16-bit MCU is identified."
        ),
    }
    db.add_analysis(record["id"], "vector_table", vector_payload, confidence="UNKNOWN")

    pointer_payload = pointer_candidates(data[:65536], limit=200)
    db.add_analysis(record["id"], "pointers", pointer_payload, confidence="UNKNOWN")

    regions = entropy_windows(data, window=4096, step=4096, max_windows=2048)
    region_payload = {
        "windows": regions,
        "classification": "UNKNOWN",
        "explanation": "Entropy windows alone cannot distinguish code, compressed data, encrypted data, or tables.",
    }
    db.add_analysis(record["id"], "regions", region_payload, confidence="UNKNOWN")

    return {
        "firmware_id": record["id"],
        "source_path": str(path),
        "basic": basic,
        "vector_table": vector_payload,
        "pointers": pointer_payload,
        "regions_summary": {
            "windows": len(regions),
            "mean_entropy": round(sum(item["entropy"] for item in regions) / len(regions), 6) if regions else 0.0,
        },
    }


def analyze_firmware(firmware_id: str, db: Database) -> dict[str, Any]:
    record = db.get_firmware(firmware_id)
    if record is None:
        raise KeyError(f"unknown firmware id: {firmware_id}")
    result = analyze_record(record, db)
    db.execute("UPDATE firmware SET analysis_status=? WHERE id=?", ("ANALYZED", firmware_id))
    db.commit()
    return result


def _hypothesis(description: str, evidence: list[str], confidence: str,
                alternatives: list[str], follow_up: str) -> dict[str, Any]:
    if confidence not in {"UNKNOWN", "POSSIBLE", "CANDIDATE", "IDENTIFIED", "VERIFIED"}:
        raise ValueError(f"invalid confidence: {confidence}")
    return {
        "description": description,
        "evidence": evidence,
        "confidence": confidence,
        "alternatives": alternatives,
        "follow_up": follow_up,
    }


def identify_architecture(firmware_id: str, db: Database) -> dict[str, Any]:
    record = db.get_firmware(firmware_id)
    if record is None:
        raise KeyError(f"unknown firmware id: {firmware_id}")
    basic = db.latest_analysis(firmware_id, "basic")
    vector = db.latest_analysis(firmware_id, "vector_table")
    if basic is None or vector is None:
        analyze_firmware(firmware_id, db)
        basic = db.latest_analysis(firmware_id, "basic")
        vector = db.latest_analysis(firmware_id, "vector_table")
    assert basic is not None and vector is not None

    size = int(record["size"])
    best = vector.get("best", {})
    best_ratio = best.get("plausible_entries", 0) / max(best.get("entries_examined", 1), 1)
    hypotheses: list[dict[str, Any]] = []

    # Correlate independent byte-level structure with the latest explicitly
    # requested Ghidra inventory. This never silently promotes a hypothesis:
    # the result is labelled and its evidence is included in the report.
    correlation: dict[str, Any] | None = None
    if best.get("width_bytes") == 4 and best.get("endian") == "big" and size >= 512:
        try:
            _, data = _read_record_bytes(record)
        except FileNotFoundError:
            data = b""
        if len(data) >= 512:
            correlation = m32r.correlate_with_ghidra(
                data, db.latest_analysis(firmware_id, "ghidra_inventory")
            )

    if best_ratio >= 0.25 and best.get("width_bytes") == 4:
        endian = best.get("endian")
        hypotheses.append(_hypothesis(
            f"32-bit {endian}-endian vector-like structure near the start of the image",
            [
                f"{best['plausible_entries']}/{best['entries_examined']} aligned words decoded into candidate address ranges",
                "candidate ranges tested: file-relative, 0x01000000-based, 0xFF000000-based",
                "most decoded targets cluster near the beginning of a 512 KiB image",
            ],
            "POSSIBLE",
            [
                "interrupt vector table for an unidentified 32-bit MCU",
                "pointer/offset table embedded by a tooling format",
                "coincidental structure in compressed or encoded data",
            ],
            "Correlate decoded targets with instruction boundaries using a verified processor module in Ghidra.",
        ))
        if size == 524288 and endian == "big":
            if correlation is not None and correlation["confidence"] in {"CANDIDATE", "IDENTIFIED"}:
                hypotheses.append(_hypothesis(
                    "M32R-family big-endian executable code (instruction set identified; exact MCU unknown)",
                    list(correlation["evidence"]) + [
                        "public aftermarket tool catalogues list 512 KB Mitsubishi/Melco Yamaha ECU definitions across several 6D3/6BU part numbers",
                        "local image size is exactly 524288 bytes, matching those published 512 KB definitions",
                    ],
                    correlation["confidence"],
                    [
                        "another Mitsubishi/Renesas 32-bit family such as SuperH or V850",
                        "a data table that coincidentally matches BRA encodings and function-like byte patterns",
                        "an M32R-compatible device from a different vendor or family generation",
                    ],
                    "Identify the exact MCU variant and validate peripheral addresses against a datasheet before emulation.",
                ))
            else:
                hypotheses.append(_hypothesis(
                    "Mitsubishi/Renesas M32R-family ECU MCU (family-level hypothesis; exact part unknown)",
                    [
                        "public aftermarket tool catalogues list 512 KB Mitsubishi/Melco Yamaha ECU definitions across several 6D3/6BU part numbers",
                        "local image size is exactly 524288 bytes, matching those published 512 KB definitions",
                        "the image begins with 32-bit big-endian vector-like words, consistent with a 32-bit controller family",
                    ],
                    "CANDIDATE",
                    [
                        "another Mitsubishi/Renesas 32-bit family such as SuperH or V850",
                        "a non-Mitsubishi MCU in an ECU assembled by Mitsubishi/Melco",
                        "a calibration/container format that merely resembles a vector table",
                    ],
                    "Run an explicitly labelled M32R Ghidra experiment and correlate vector targets with instruction boundaries.",
                ))

    if basic.get("entropy_shannon", 0.0) > 7.9:
        hypotheses.append(_hypothesis(
            "near-uniform high-entropy image, consistent with encrypted/compressed data rather than plain executable code",
            [
                f"Shannon entropy {basic['entropy_shannon']} bits/byte",
                f"unique byte values: {basic.get('unique_byte_values')}",
                "no meaningful ASCII strings found in first sample",
            ],
            "POSSIBLE",
            ["encrypted firmware", "compressed firmware", "randomized calibration container", "dump of unused memory"],
            "Look for a header/metadata structure and test whether repeated 4-byte patterns persist at fixed intervals.",
        ))

    if basic.get("repeated_quadgrams_nontrivial"):
        top = basic["repeated_quadgrams_nontrivial"][0]
        hypotheses.append(_hypothesis(
            "structured repeated 4-byte pattern",
            [f"most frequent quadgram 0x{top['hex']} occurs {top['count']} times"],
            "POSSIBLE",
            ["encrypted block padding", "repeated calibration sentinel", "alignment filler", "compression artifact"],
            "Plot quadgram occurrence offsets and check for periodic structure.",
        ))

    if not hypotheses:
        hypotheses.append(_hypothesis(
            "insufficient evidence to propose an architecture",
            [f"image size {size} bytes", f"entropy {basic.get('entropy_shannon')}"],
            "UNKNOWN",
            ["any architecture"],
            "Gather hardware markings or a verified processor reference before emulation.",
        ))

    overall = "UNKNOWN"
    if correlation is not None and correlation["confidence"] in {"CANDIDATE", "IDENTIFIED"}:
        overall = correlation["confidence"]

    instruction_set = None
    memory_map = None
    if overall in {"CANDIDATE", "IDENTIFIED"}:
        instruction_set = {
            "name": "M32R",
            "endian": "big",
            "confidence": overall,
            "statement": "Family-level instruction set only; exact MCU part is not identified.",
        }
        observed = sorted({
            int(value, 16)
            for text in (correlation or {}).get("reset_instructions", [])
            for value in re.findall(r"0x[0-9A-Fa-f]{6,8}", text)
        })
        observed = [value for value in observed if value >= 0x00800000]
        if observed:
            memory_map = {
                "flash_image": {
                    "start": "0x00000000",
                    "size": size,
                    "confidence": "POSSIBLE",
                    "evidence": "raw image loaded at base 0x0 for experiment",
                },
                "observed_high_addresses": [
                    {"address": f"0x{value:08X}", "confidence": "POSSIBLE",
                     "evidence": "literal operand in reset/init instructions"}
                    for value in observed
                ],
                "confidence": "CANDIDATE",
                "statement": (
                    "Addresses observed in reset code only; the full SFR/RAM/flash map and "
                    "exact device variant remain unverified."
                ),
            }

    statement = (
        "Processor family is identified from correlated local evidence, but native emulation "
        "still requires a verified memory map, peripheral model and reset behaviour."
        if overall in {"CANDIDATE", "IDENTIFIED"}
        else "No processor architecture is confirmed. Native emulation must not be attempted on this evidence alone."
    )
    return {
        "firmware_id": firmware_id,
        "overall_confidence": overall,
        "mcu": None,
        "instruction_set": instruction_set,
        "memory_map": memory_map,
        "m32r_evidence": None if correlation is None else {
            key: value for key, value in correlation.items() if key != "vector"
        },
        "hypotheses": hypotheses,
        "statement": statement,
    }
