"""Build a call graph and memory-access index from stored Ghidra inventories."""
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


def load_inventory(con: sqlite3.Connection, firmware_id: str) -> dict:
    row = con.execute(
        "select payload from analysis_result where firmware_id=? and kind='ghidra_inventory' order by id desc",
        (firmware_id,),
    ).fetchone()
    if row is None:
        raise SystemExit(f"no ghidra_inventory for {firmware_id}")
    return json.loads(row["payload"])


def build_graph(payload: dict) -> dict:
    funcs = {int(f["entry"], 16): f for f in (payload.get("functions") or [])}
    instrs = payload.get("instructions_sample") or []

    func_instrs: dict[int, list[dict]] = defaultdict(list)
    for i in instrs:
        a = int(i["address"], 16)
        owner = None
        for e in funcs:
            if e <= a < e + funcs[e]["body_size"]:
                owner = e
                break
        if owner is not None:
            func_instrs[owner].append(i)

    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    unresolved_targets: set[int] = set()
    memory_refs: dict[int, list[str]] = defaultdict(list)
    mem_counter: Counter = Counter()
    callers_of: dict[int, set[int]] = defaultdict(set)

    for entry, f in funcs.items():
        size = f["body_size"]
        body_instrs = func_instrs.get(entry, [])
        callees: set[int] = set()
        has_ret = False
        for i in body_instrs:
            if i["mnemonic"] == "RET":
                has_ret = True
            if i["mnemonic"] == "BL":
                m = re.search(r"0x([0-9a-fA-F]+)", i["text"])
                if m:
                    target = int(m.group(1), 16)
                    callees.add(target)
                    if target not in funcs:
                        unresolved_targets.add(target)
            for m in ADDR_RE.finditer(i["text"]):
                addr = int(m.group(1), 16)
                if 0x800000 <= addr < 0x900000:
                    memory_refs[entry].append(f"{i['address']} {i['mnemonic']} {i['text']}")
                    mem_counter[addr] += 1
        callees_sorted = sorted(callees)
        for c in callees_sorted:
            edges.append({"caller": entry, "callee": c})
            callers_of[c].add(entry)
        nodes[f"0x{entry:06x}"] = {
            "entry": f"0x{entry:06x}",
            "name": f["name"],
            "body_size": size,
            "incoming_refs": f.get("incoming_refs", 0),
            "fan_out": len(callees_sorted),
            "callees": [f"0x{c:06x}" for c in callees_sorted],
            "memory_ref_count": len(memory_refs[entry]),
            "has_ret": has_ret,
            "leaf": len(callees_sorted) == 0,
            "sampled_instr_count": len(body_instrs),
            "fan_in_callers": 0,
            "callers": [],
        }

    for entry in funcs:
        key = f"0x{entry:06x}"
        nodes[key]["fan_in_callers"] = len(callers_of.get(entry, ()))
        nodes[key]["callers"] = [f"0x{c:06x}" for c in sorted(callers_of.get(entry, ()))]

    callee_counter = Counter()
    for e in edges:
        callee_counter[e["callee"]] += 1
    top_callees = [{"callee": f"0x{c:06x}", "callers": n} for c, n in callee_counter.most_common(15)]
    top_mem = [{"address": f"0x{a:06x}", "refs": n} for a, n in mem_counter.most_common(20)]

    return {
        "summary": {
            "functions": len(nodes),
            "edges": len(edges),
            "distinct_callees": len(callee_counter),
            "unresolved_targets": len(unresolved_targets),
            "functions_with_memory_refs": len(memory_refs),
            "total_memory_refs": sum(len(v) for v in memory_refs.values()),
            "sampled_instruction_coverage": "first 20000 rows only",
        },
        "nodes": nodes,
        "edges": [{"caller": f"0x{e['caller']:06x}", "callee": f"0x{e['callee']:06x}"} for e in edges],
        "unresolved_targets": sorted(f"0x{t:06x}" for t in unresolved_targets),
        "top_callees": top_callees,
        "top_memory_addresses": top_mem,
        "memory_refs": {f"0x{e:06x}": v for e, v in memory_refs.items()},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--out", type=Path, default=PROJECT_ROOT / "workspace" / "reports" / "m32r_callgraph.json")
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    result = {}
    for label, (fid, filename) in IMAGES.items():
        payload = load_inventory(con, fid)
        result[label] = build_graph(payload)
    con.close()

    d3 = result["6D3"]; bu = result["6BU"]
    d3k = set(d3["nodes"].keys()); buk = set(bu["nodes"].keys())
    result["comparison"] = {
        "shared_entries": len(d3k & buk),
        "unique_6D3": len(d3k - buk),
        "unique_6BU": len(buk - d3k),
        "6D3_edges": d3["summary"]["edges"],
        "6BU_edges": bu["summary"]["edges"],
        "6D3_unresolved": d3["summary"]["unresolved_targets"],
        "6BU_unresolved": bu["summary"]["unresolved_targets"],
        "shared_callees": len(set(d3["top_callees"][i]["callee"] for i in range(len(d3["top_callees"]))) & set(bu["top_callees"][i]["callee"] for i in range(len(bu["top_callees"])))),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("wrote", args.out)
    for label in ("6D3", "6BU"):
        s = result[label]["summary"]
        print(f"{label}: funcs={s['functions']} edges={s['edges']} unresolved={s['unresolved_targets']} memrefs={s['total_memory_refs']} funcs_with_memrefs={s['functions_with_memory_refs']}")
    c = result["comparison"]
    print(f"shared entries={c['shared_entries']} unique6D3={c['unique_6D3']} unique6BU={c['unique_6BU']}")
    print("top callees 6D3:", [x['callee'] for x in result['6D3']['top_callees'][:8]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
