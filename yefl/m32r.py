"""Independent M32R-family structural checks.

This module decodes only encodings that are documented in the Renesas M32R
Family Software Manual and that can be checked without a disassembler. It is
evidence tooling, not a CPU emulator.

The 32-bit ``BRA`` encoding used here is::

    opcode[31:24] = 0xFF
    disp24        = signed bits [23:0]
    target        = (instruction_address & ~3) + (disp24 << 2)

Reference: Renesas M32R Family Software Manual (public); the same formula is
implemented by the isolated SLEIGH module recorded in
``research/M32R_SLEIGH_PROVENANCE.md``.
"""
from __future__ import annotations

import struct
from typing import Any

M32R_VECTOR_TABLE_BYTES = 512
BRA_TOP_BYTE = 0xFF


def decode_bra(word: int, address: int) -> int | None:
    """Decode a 32-bit M32R ``BRA`` instruction, or return None."""
    if not 0 <= word <= 0xFFFFFFFF:
        raise ValueError("word must be a 32-bit unsigned value")
    if (word >> 24) != BRA_TOP_BYTE:
        return None
    displacement = word & 0xFFFFFF
    if displacement & 0x800000:
        displacement -= 0x1000000
    return (address & ~0x3) + (displacement << 2)


def analyze_vector_table(data: bytes, table_bytes: int = M32R_VECTOR_TABLE_BYTES) -> dict[str, Any]:
    """Describe the first ``table_bytes`` as a mixed BRA/pointer table.

    The result is an observation about byte structure. It does not by itself
    prove that the image is M32R code.
    """
    if table_bytes < 4 or table_bytes % 4:
        raise ValueError("table_bytes must be a positive multiple of 4")
    if len(data) < table_bytes:
        raise ValueError(f"image is shorter than {table_bytes} bytes")
    words = struct.unpack(f">{table_bytes // 4}I", data[:table_bytes])
    entries: list[dict[str, Any]] = []
    bra_entries: list[dict[str, Any]] = []
    bra_targets: list[int] = []
    pointer_entries: list[dict[str, Any]] = []
    for index, word in enumerate(words):
        address = index * 4
        target = decode_bra(word, address)
        if target is not None:
            entry = {
                "index": index,
                "file_offset": address,
                "word": f"0x{word:08X}",
                "kind": "BRA",
                "target": target,
                "target_hex": f"0x{target:06X}",
                "in_image": 0 <= target < len(data),
            }
            bra_entries.append(entry)
            bra_targets.append(target)
        elif 0 < word < len(data):
            entry = {
                "index": index,
                "file_offset": address,
                "word": f"0x{word:08X}",
                "kind": "POINTER_CANDIDATE",
                "target": word,
                "target_hex": f"0x{word:06X}",
                "in_image": True,
            }
            pointer_entries.append(entry)
        else:
            entry = {
                "index": index,
                "file_offset": address,
                "word": f"0x{word:08X}",
                "kind": "OTHER",
                "target": None,
                "target_hex": None,
                "in_image": False,
            }
        entries.append(entry)

    distinct_bra_targets = sorted(set(bra_targets))
    in_image_bra = [entry for entry in bra_entries if entry["in_image"]]
    reset_entry = entries[0] if entries else None
    reset_target = reset_entry["target"] if reset_entry and reset_entry["kind"] == "BRA" else None

    evidence = [
        f"{len(bra_entries)}/{len(words)} 32-bit words decode as documented M32R BRA instructions",
        f"{len(in_image_bra)}/{len(bra_entries)} BRA targets fall inside the image",
        f"{len(pointer_entries)} additional words look like in-image pointer candidates",
        f"{len(distinct_bra_targets)} distinct BRA targets",
    ]
    if reset_target is not None:
        evidence.append(f"entry 0 is a BRA to 0x{reset_target:06X}")

    confidence = "UNKNOWN"
    if len(bra_entries) >= 32 and len(in_image_bra) >= 24 and reset_target is not None:
        confidence = "POSSIBLE"
    if (
        confidence == "POSSIBLE"
        and len(pointer_entries) >= 8
        and len(distinct_bra_targets) >= 8
    ):
        confidence = "CANDIDATE"

    return {
        "classification": confidence,
        "table_bytes": table_bytes,
        "entries_examined": len(words),
        "bra_entries": len(bra_entries),
        "bra_targets_in_image": len(in_image_bra),
        "distinct_bra_targets": len(distinct_bra_targets),
        "pointer_candidates": len(pointer_entries),
        "reset_target": reset_target,
        "reset_target_hex": None if reset_target is None else f"0x{reset_target:06X}",
        "target_histogram": sorted(
            ({"target": target, "target_hex": f"0x{target:06X}", "count": bra_targets.count(target)}
             for target in set(bra_targets)),
            key=lambda item: (-item["count"], item["target"]),
        )[:16],
        "entries": entries,
        "evidence": evidence,
        "explanation": (
            "A mixed table of documented BRA encodings and in-image pointers is a strong "
            "M32R-family structural signature, but it is not proof without code-level correlation."
        ),
    }


def instruction_map(payload: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """Collect exported Ghidra instructions keyed by numeric address."""
    result: dict[int, dict[str, Any]] = {}
    for source in ("instructions_sample",):
        for item in payload.get(source, []) or []:
            try:
                address = int(str(item.get("address", "")), 16)
            except (TypeError, ValueError):
                continue
            result[address] = item
    for target in payload.get("targeted_disassembly", []) or []:
        for item in target.get("instructions", []) or []:
            try:
                address = int(str(item.get("address", "")), 16)
            except (TypeError, ValueError):
                continue
            result[address] = item
    return result


def _texts_at(instructions: dict[int, dict[str, Any]], address: int, count: int) -> list[str]:
    texts: list[str] = []
    current = address
    for _ in range(count):
        item = instructions.get(current)
        if item is None:
            break
        texts.append(str(item.get("text", "")))
        try:
            current += int(item.get("length", 0) or 0)
        except (TypeError, ValueError):
            break
        if current <= address:
            break
    return texts


def correlate_with_ghidra(data: bytes, payload: dict[str, Any] | None) -> dict[str, Any]:
    """Correlate independent vector structure with a stored Ghidra inventory.

    The Ghidra payload must have been produced with an explicit M32R language.
    Correlated results remain labelled with the evidence that produced them.
    """
    vector = analyze_vector_table(data)
    if payload is None:
        return {
            "classification": vector["classification"],
            "vector": {key: value for key, value in vector.items() if key != "entries"},
            "ghidra_correlation": False,
            "reason": "no stored Ghidra inventory",
            "evidence": list(vector["evidence"]),
            "confidence": "UNKNOWN",
        }
    language_id = str(payload.get("language_id", ""))
    processor = str(payload.get("processor", ""))
    ghidra_m32r = processor.upper() == "M32R" or language_id.lower().startswith("m32r:")
    instructions = instruction_map(payload)
    reset_target = vector.get("reset_target")

    reset_text = _texts_at(instructions, reset_target, 14) if reset_target is not None else []
    reset_mnemonics = [text.split(" ")[0] for text in reset_text]
    reset_coherent = (
        len(reset_text) >= 8
        and "LD24" in reset_mnemonics
        and "MVTC" in reset_mnemonics
        and any(mnemonic in {"BL", "BRA", "ST", "STB"} for mnemonic in reset_mnemonics)
    )

    prologue_targets: list[int] = []
    complete_functions: list[int] = []
    examined_targets: set[int] = set()
    for entry in vector.get("entries", []):
        target = entry.get("target")
        if entry.get("kind") not in {"BRA", "POINTER_CANDIDATE"}:
            continue
        if not isinstance(target, int) or not entry.get("in_image") or target in examined_targets:
            continue
        examined_targets.add(target)
        texts = _texts_at(instructions, target, 24)
        if not texts:
            continue
        if texts[0].startswith("PUSH R14"):
            prologue_targets.append(target)
        joined = "\n".join(texts)
        if "PUSH R14" in joined and ("RET" in joined or "POP R14" in joined):
            complete_functions.append(target)

    evidence = list(vector["evidence"])
    evidence.append(
        f"Ghidra inventory language {language_id or 'UNKNOWN'} / processor {processor or 'UNKNOWN'}"
    )
    evidence.append(
        f"reset target 0x{reset_target:06X} disassembles to {len(reset_text)} instructions"
        if reset_target is not None else "no reset target available"
    )
    if reset_text:
        evidence.append("reset sequence: " + "; ".join(reset_text[:8]))
    evidence.append(
        f"{len(prologue_targets)} vector targets start with PUSH R14; "
        f"{len(complete_functions)} show a PUSH/RET-style function body"
    )

    confidence = "UNKNOWN"
    if vector["classification"] == "CANDIDATE" and ghidra_m32r:
        confidence = "CANDIDATE"
    if (
        confidence == "CANDIDATE"
        and reset_coherent
        and len(complete_functions) >= 2
        and len(prologue_targets) >= 2
    ):
        confidence = "IDENTIFIED"

    return {
        "classification": confidence,
        "vector": {key: value for key, value in vector.items() if key != "entries"},
        "ghidra_correlation": True,
        "ghidra_language_id": language_id,
        "ghidra_processor": processor,
        "reset_target": reset_target,
        "reset_instructions": reset_text,
        "reset_coherent": reset_coherent,
        "prologue_targets": prologue_targets,
        "complete_function_targets": complete_functions,
        "evidence": evidence,
        "confidence": confidence,
        "guidance": (
            "IDENTIFIED requires a documented BRA/pointer table, a coherent reset sequence, "
            "and at least two vector targets with PUSH R14/PUSH-RET bodies under the explicit "
            "M32R decoder. It does not identify an exact MCU part, verify the full memory map, "
            "or authorize native emulation."
        ),
    }
