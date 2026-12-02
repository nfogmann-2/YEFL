"""Control-flow reconstruction helper for Phase 11."""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from yefl.core import Project

DB = Path(__file__).resolve().parent.parent / "data" / "yefl.db"
CG = Path(__file__).resolve().parent.parent / "workspace" / "reports" / "m32r_callgraph.json"
VT = Path(__file__).resolve().parent.parent / "workspace" / "reports" / "m32r_memory_access.json"


def load_cg():
    return json.loads(CG.read_text(encoding="utf-8"))


def reachable(label, start):
    g = load_cg()[label]
    nodes = g.get("nodes", {})
    seen = set()
    stack = [start]
    while stack:
        a = stack.pop()
        key = f"0x{int(a,16):06x}"
        if key in seen:
            continue
        seen.add(key)
        n = nodes.get(key, {})
        for c in n.get("callees", []):
            ck = f"0x{int(c,16):06x}"
            if ck not in seen:
                stack.append(ck)
    return seen


def loops_in_function(label, addr, proj, fid):
    rows = proj.get_disassembly(fid, addr)
    loop_backs = 0
    for r in rows:
        m = r["mnemonic"]
        if m in ("BRA", "BC", "BNC", "BEQ", "BNE", "BEQZ", "BNEZ", "BLTZ", "BGEZ", "BLEZ", "BGTZ", "BL"):
            # target in text
            t = r["text"]
            # extract target
            import re
            m2 = re.search(r"0x([0-9a-fA-F]+)", t)
            if m2:
                tgt = int(m2.group(1), 16)
                a = int(r["address"], 16)
                if tgt < a:
                    loop_backs += 1
    return loop_backs


def main():
    proj = Project(DB)
    g = load_cg()
    for label, fid in (("6D3", "FW-F1ABD4C9AC6B"), ("6BU", "FW-5675CD818B25")):
        print("=" * 70)
        print(label)
        # reachable from startup 0x200
        r = reachable(label, "0x000200")
        print(f"  reachable functions from 0x200: {len(r)}")
        # functions with backward branches
        loop_funcs = []
        for addr in r:
            lb = loops_in_function(label, addr, proj, fid)
            if lb > 0:
                loop_funcs.append((addr, lb))
        print(f"  reachable functions with backward branches: {len(loop_funcs)}")
        for a, lb in sorted(loop_funcs)[:25]:
            print(f"    {a}  loops={lb}")
        # vector table entries -> function targets (interrupt candidates)
        # read firmware first 512 bytes
        import struct
        fw_path = Path("C:/Users/NFogmann/Documents/DUMPS") / ("VX1100.MPC" if label == "6D3" else "Sport.MPC")
        data = fw_path.read_bytes()
        # analyze vector table via m32r module
        from yefl.m32r import analyze_vector_table
        vt = analyze_vector_table(data)
        print(f"  vector BRA targets (first 5): {vt['bra_targets_in_image']}")
        # bra targets that are in reachable set
        bra_targets = set()
        for e in vt.get("entries", []):
            if e.get("kind") == "BRA" and e.get("in_image"):
                bra_targets.add(f"0x{e['target']:06x}")
        in_reach = bra_targets & r
        print(f"  vector BRA targets in reachable set: {len(in_reach)}")
        for t in sorted(in_reach)[:20]:
            print(f"    {t}")
    proj.close()


if __name__ == "__main__":
    main()