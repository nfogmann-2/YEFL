"""Compare two M32R firmware images outside their shared boot/vector prefix.

Both 512 KiB images (6D3 ``VX1100.MPC`` and 6BU ``Sport.MPC``) are byte-identical
through offset ``0x22D``. That shared prefix is the M32R vector table and reset
stub, so it cannot by itself show that the *differing* 6BU code is M32R.

This tool compares the parts that actually differ, using only the stored Ghidra
inventories and the raw bytes:

* function entries shared by both images and entries unique to each,
* how many bytes of each shared function body are identical,
* whether the differing bodies are complete functions (``PUSH`` prologue and
  ``RET`` epilogue) in both images,
* instruction-mix similarity in the differing region,
* whether ``BL`` targets land on function entries.

The last two are structural coherence checks: a byte stream that is not valid
M32R code does not produce a call graph whose targets all land on discovered
function entries.

Usage::

    python tools/m32r_body_compare.py [--db PATH] [--dumps PATH] [--prefix 0x22e]

The tool writes ``workspace/reports/m32r_body_compare.json`` and prints a
summary. It never writes to the corpus.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = PROJECT_ROOT / "data" / "yefl.db"
DEFAULT_DUMPS = Path(r"C:\Users\NFogmann\Documents\DUMPS")

IMAGES = {
    "6D3": ("FW-F1ABD4C9AC6B", "VX1100.MPC"),
    "6BU": ("FW-5675CD818B25", "Sport.MPC"),
}


def is_push(word: int) -> bool:
    """``PUSH Rs`` is ``ST Rs,@-SP``: ``0010 ssss 0111 1111``."""
    return (word & 0xF0FF) == 0x207F


def is_pop(word: int) -> bool:
    """``POP Rd`` is ``LD Rd,@SP+``: ``0010 dddd 1110 1111``."""
    return (word & 0xF0FF) == 0x20EF


def is_ret(word: int) -> bool:
    return word == 0x1FCE


def halfword(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset:offset + 2], "big")


def identical_fraction(left: bytes, right: bytes, offset: int, size: int) -> float:
    a = left[offset:offset + size]
    b = right[offset:offset + size]
    if not a or len(a) != len(b):
        return 0.0
    return sum(x == y for x, y in zip(a, b)) / len(a)


def instruction_mix(rows: list[dict], low: int, high: int) -> Counter:
    return Counter(
        row["mnemonic"]
        for row in rows
        if low <= int(row["address"], 16) < high
    )


def cosine(left: Counter, right: Counter) -> float:
    keys = set(left) | set(right)
    dot = sum(left[k] * right[k] for k in keys)
    norm_left = sum(v * v for v in left.values()) ** 0.5
    norm_right = sum(v * v for v in right.values()) ** 0.5
    if not norm_left or not norm_right:
        return 0.0
    return dot / (norm_left * norm_right)


def load_inventory(con: sqlite3.Connection, firmware_id: str) -> dict:
    row = con.execute(
        "select payload from analysis_result "
        "where firmware_id=? and kind='ghidra_inventory' order by id desc",
        (firmware_id,),
    ).fetchone()
    if row is None:
        raise SystemExit(f"no ghidra_inventory stored for {firmware_id}")
    return json.loads(row["payload"])


def function_map(payload: dict) -> dict[int, dict]:
    return {int(entry["entry"], 16): entry for entry in payload.get("functions") or []}


def body_identity_buckets(
    left: bytes, right: bytes, common: set[int], funcs: dict[str, dict[int, dict]]
) -> dict[str, int]:
    buckets = Counter()
    for entry in common:
        size = min(funcs["6D3"][entry]["body_size"], funcs["6BU"][entry]["body_size"])
        if not size:
            continue
        fraction = identical_fraction(left, right, entry, size)
        if fraction == 1.0:
            buckets["identical"] += 1
        elif fraction >= 0.9:
            buckets["0.90-0.99"] += 1
        elif fraction >= 0.5:
            buckets["0.50-0.89"] += 1
        else:
            buckets["<0.50"] += 1
    return dict(buckets)


def completeness(data: bytes, entries: set[int], funcs: dict[int, dict]) -> dict[str, int]:
    """How many entries look like complete functions in this image."""
    starts_push = 0
    contains_ret = 0
    complete = 0
    for entry in entries:
        size = funcs[entry]["body_size"]
        push = is_push(halfword(data, entry))
        ret = any(is_ret(halfword(data, entry + i)) for i in range(0, max(size - 1, 0), 2))
        starts_push += push
        contains_ret += ret
        complete += push and ret
    return {
        "entries": len(entries),
        "starts_push": starts_push,
        "contains_ret": contains_ret,
        "push_and_ret": complete,
    }


def bl_landing(rows: list[dict], entries: set[int]) -> dict[str, int]:
    targets = [
        int(row["text"].split()[-1], 16)
        for row in rows
        if row["mnemonic"] == "BL"
    ]
    return {
        "bl": len(targets),
        "distinct_targets": len(set(targets)),
        "on_function_entry": sum(1 for target in targets if target in entries),
    }


def compare(db_path: Path, dumps_path: Path, prefix: int) -> dict:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    payloads: dict[str, dict] = {}
    images: dict[str, bytes] = {}
    for label, (firmware_id, filename) in IMAGES.items():
        payloads[label] = load_inventory(con, firmware_id)
        images[label] = (dumps_path / filename).read_bytes()
    con.close()

    funcs = {label: function_map(payloads[label]) for label in IMAGES}
    entries = {label: set(funcs[label]) for label in IMAGES}
    common = entries["6D3"] & entries["6BU"]

    differing_common = set()
    for entry in common:
        size = min(funcs["6D3"][entry]["body_size"], funcs["6BU"][entry]["body_size"])
        if size and identical_fraction(images["6D3"], images["6BU"], entry, size) < 1.0:
            differing_common.add(entry)

    result = {
        "prefix": hex(prefix),
        "functions": {label: len(entries[label]) for label in IMAGES},
        "common_entries": len(common),
        "unique_entries": {
            label: len(entries[label] - common) for label in IMAGES
        },
        "common_entries_equal_body_size": sum(
            1 for entry in common
            if funcs["6D3"][entry]["body_size"] == funcs["6BU"][entry]["body_size"]
        ),
        "body_identity_buckets": body_identity_buckets(
            images["6D3"], images["6BU"], common, funcs
        ),
        "differing_common_bodies": len(differing_common),
        "differing_common_completeness": {
            label: completeness(images[label], differing_common, funcs[label])
            for label in IMAGES
        },
        "all_completeness": {
            label: completeness(
                images[label],
                {entry for entry in entries[label] if entry >= prefix},
                funcs[label],
            )
            for label in IMAGES
        },
        "instruction_mix": {},
        "bl_landing": {},
    }

    for label in IMAGES:
        rows = payloads[label].get("instructions_sample") or []
        mix = instruction_mix(rows, prefix, 1 << 20)
        result["instruction_mix"][label] = {
            "rows": sum(mix.values()),
            "top": mix.most_common(8),
        }
        result["bl_landing"][label] = bl_landing(rows, entries[label])

    result["instruction_mix_cosine"] = cosine(
        instruction_mix(payloads["6D3"].get("instructions_sample") or [], prefix, 1 << 20),
        instruction_mix(payloads["6BU"].get("instructions_sample") or [], prefix, 1 << 20),
    )
    return result


def print_summary(result: dict) -> None:
    print("M32R body comparison outside the shared prefix", result["prefix"])
    print()
    print(f"function entries: 6D3 {result['functions']['6D3']}, 6BU {result['functions']['6BU']}")
    print(f"shared entries: {result['common_entries']}")
    print(
        "unique entries: "
        + ", ".join(f"{k} {v}" for k, v in result["unique_entries"].items())
    )
    print(
        f"shared entries with equal body size: "
        f"{result['common_entries_equal_body_size']} / {result['common_entries']}"
    )
    print(f"shared-body byte identity: {result['body_identity_buckets']}")
    print(f"shared bodies with any byte difference: {result['differing_common_bodies']}")
    for label, stats in result["differing_common_completeness"].items():
        print(
            f"  differing bodies in {label}: {stats['entries']} total, "
            f"{stats['starts_push']} start PUSH, {stats['contains_ret']} contain RET, "
            f"{stats['push_and_ret']} complete"
        )
    print()
    for label, stats in result["all_completeness"].items():
        print(
            f"{label} entries >= prefix: {stats['entries']}, "
            f"{stats['starts_push']} PUSH prologue, {stats['contains_ret']} RET, "
            f"{stats['push_and_ret']} complete"
        )
    print()
    for label, stats in result["bl_landing"].items():
        rate = stats["on_function_entry"] / stats["bl"] * 100 if stats["bl"] else 0.0
        print(
            f"{label} BL: {stats['bl']} calls, {stats['distinct_targets']} distinct, "
            f"{stats['on_function_entry']} land on a function entry ({rate:.2f}%)"
        )
    print()
    print(f"instruction-mix cosine similarity: {result['instruction_mix_cosine']:.4f}")
    for label, mix in result["instruction_mix"].items():
        print(f"  {label}: {mix['rows']} rows, top {mix['top'][:6]}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--dumps", type=Path, default=DEFAULT_DUMPS)
    parser.add_argument("--prefix", type=lambda v: int(v, 0), default=0x22E)
    args = parser.parse_args()

    result = compare(args.db, args.dumps, args.prefix)
    print_summary(result)

    out = PROJECT_ROOT / "workspace" / "reports" / "m32r_body_compare.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nreport: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
