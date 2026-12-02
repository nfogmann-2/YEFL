"""Extract memory-access inventory and region clusters from Ghidra inventories.

Produces a machine-readable JSON report and a human-readable summary. Only the
sampled instruction stream (first 20,000 rows) is available, so coverage is
partial and is documented in the output.

Usage::

    python tools/m32r_memory_access.py [--db PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = PROJECT_ROOT / "data" / "yefl.db"

IMAGES = {
    "6D3": ("FW-F1ABD4C9AC6B", "VX1100.MPC"),
    "6BU": ("FW-5675CD818B25", "Sport.MPC"),
}

ADDR_RE = re.compile(r"0x([0-9a-fA-F]{4,8})")
# Read mnemonics: LD, LDB, LDH, LDUB, LDUH, LD24 (load immediate, not memory)
READ_MN = {"LD", "LDB", "LDH", "LDUB", "LDUH"}
WRITE_MN = {"ST", "STB", "STH"}
COMPUTE_MN = {"ADD3", "LD24", "LDI", "ADDI", "ADD", "SUB", "AND", "OR", "XOR"}


def width_of(mn: str) -> str:
    if mn.endswith("B") or "B" in mn[2:]:
        if "B" in mn:
            return "byte"
    if "H" in mn:
        return "halfword"
    if mn in ("LD", "ST"):
        return "word"
    return "unknown"


def load_inventory(con: sqlite3.Connection, firmware_id: str) -> dict:
    row = con.execute(
        "select payload from analysis_result where firmware_id=? and kind='ghidra_inventory' order by id desc",
        (firmware_id,),
    ).fetchone()
    if row is None:
        raise SystemExit(f"no ghidra_inventory for {firmware_id}")
    return json.loads(row["payload"])


def classify_region(addr: int) -> str:
    if 0x800000 <= addr < 0x900000:
        return "high (candidate peripheral/RAM)"
    if 0x00000000 <= addr < 0x00100000:
        return "low (code/table/RAM)"
    if 0xFF000000 <= addr < 0xFFFFFFFF:
        return "vector-ish"
    return "other"


def build_accesses(payload: dict) -> dict:
    funcs = {int(f["entry"], 16): f for f in (payload.get("functions") or [])}
    instrs = payload.get("instructions_sample") or []
    by_addr = {int(i["address"], 16): i for i in instrs}

    accesses = []
    for i in instrs:
        a = int(i["address"], 16)
        mn = i["mnemonic"]
        # determine access type
        if mn in READ_MN:
            atype = "read"
        elif mn in WRITE_MN:
            atype = "write"
        else:
            atype = "none"
        # find addresses in text
        addrs = [int(m.group(1), 16) for m in ADDR_RE.finditer(i["text"])]
        # owner function
        owner = None
        for e in funcs:
            if e <= a < e + funcs[e]["body_size"]:
                owner = e
                break
        if owner is None:
            cands = [e for e in funcs if e <= a]
            owner = max(cands) if cands else None
        for addr in addrs:
            accesses.append({
                "instr_address": f"0x{a:06x}",
                "function": f"0x{owner:06x}" if owner is not None else None,
                "mnemonic": mn,
                "access_type": atype,
                "width": width_of(mn),
                "address": f"0x{addr:06x}",
                "region_class": classify_region(addr),
                "text": i["text"],
            })

    # region clustering: group by high/low and 4KB block
    regions: dict[str, dict] = defaultdict(lambda: {"addresses": set(), "reads": 0, "writes": 0, "functions": set(), "instrs": 0})
    for acc in accesses:
        addr = int(acc["address"], 16)
        block = addr & ~0xFFF
        key = f"{acc['region_class']} block 0x{block:06x}"
        r = regions[key]
        r["addresses"].add(addr)
        if acc["access_type"] == "read":
            r["reads"] += 1
        elif acc["access_type"] == "write":
            r["writes"] += 1
        if acc["function"]:
            r["functions"].add(acc["function"])
        r["instrs"] += 1

    region_list = []
    for key, r in sorted(regions.items()):
        region_list.append({
            "region": key,
            "min_address": f"0x{min(r['addresses']):06x}",
            "max_address": f"0x{max(r['addresses']):06x}",
            "distinct_addresses": len(r["addresses"]),
            "reads": r["reads"],
            "writes": r["writes"],
            "accessing_functions": len(r["functions"]),
            "instr_count": r["instrs"],
        })

    # per-function summary
    func_summary: dict[str, dict] = defaultdict(lambda: {"reads": 0, "writes": 0, "distinct_addrs": set(), "high_refs": 0})
    for acc in accesses:
        if acc["function"] is None:
            continue
        fs = func_summary[acc["function"]]
        if acc["access_type"] == "read":
            fs["reads"] += 1
        elif acc["access_type"] == "write":
            fs["writes"] += 1
        fs["distinct_addrs"].add(acc["address"])
        if acc["region_class"].startswith("high"):
            fs["high_refs"] += 1

    func_list = []
    for fkey, fs in sorted(func_summary.items()):
        func_list.append({
            "function": fkey,
            "reads": fs["reads"],
            "writes": fs["writes"],
            "distinct_addresses": len(fs["distinct_addrs"]),
            "high_refs": fs["high_refs"],
        })

    # address frequency
    addr_counter = Counter()
    for acc in accesses:
        if acc["access_type"] in ("read", "write"):
            addr_counter[acc["address"]] += 1
    top_addrs = [{"address": a, "count": n} for a, n in addr_counter.most_common(25)]

    return {
        "summary": {
            "total_accesses": len(accesses),
            "reads": sum(1 for a in accesses if a["access_type"] == "read"),
            "writes": sum(1 for a in accesses if a["access_type"] == "write"),
            "distinct_addresses": len(addr_counter),
            "high_addresses": len([a for a in addr_counter if int(a, 16) >= 0x800000]),
            "functions_with_accesses": len(func_summary),
            "regions": len(region_list),
            "sampled_instructions": len(instrs),
        },
        "regions": region_list,
        "top_addresses": top_addrs,
        "functions": func_list,
        "accesses": accesses,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--out", type=Path, default=PROJECT_ROOT / "workspace" / "reports" / "m32r_memory_access.json")
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    result = {}
    for label, (fid, filename) in IMAGES.items():
        payload = load_inventory(con, fid)
        result[label] = build_accesses(payload)
    con.close()

    # comparison
    d3 = result["6D3"]; bu = result["6BU"]
    d3addrs = {a["address"] for a in d3["top_addresses"]}
    buaddrs = {a["address"] for a in bu["top_addresses"]}
    result["comparison"] = {
        "6D3_total_accesses": d3["summary"]["total_accesses"],
        "6BU_total_accesses": bu["summary"]["total_accesses"],
        "6D3_distinct_addresses": d3["summary"]["distinct_addresses"],
        "6BU_distinct_addresses": bu["summary"]["distinct_addresses"],
        "6D3_high_addresses": d3["summary"]["high_addresses"],
        "6BU_high_addresses": bu["summary"]["high_addresses"],
        "shared_top_addresses": len(d3addrs & buaddrs),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("wrote", args.out)
    for label in ("6D3", "6BU"):
        s = result[label]["summary"]
        print(f"{label}: accesses={s['total_accesses']} reads={s['reads']} writes={s['writes']} distinct={s['distinct_addresses']} high={s['high_addresses']} regions={s['regions']} funcs={s['functions_with_accesses']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
