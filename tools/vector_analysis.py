"""Vector table and interrupt-handler candidate analysis (Phase 12)."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from yefl.m32r import analyze_vector_table
from yefl.core import Project

DB = Path(__file__).resolve().parent.parent / "data" / "yefl.db"
CG = Path(__file__).resolve().parent.parent / "workspace" / "reports" / "m32r_callgraph.json"
DUMPS = Path("C:/Users/NFogmann/Documents/DUMPS")


def main():
    proj = Project(DB)
    g = json.loads(CG.read_text(encoding="utf-8"))
    for label, fname, fid in (("6D3", "VX1100.MPC", "FW-F1ABD4C9AC6B"),
                              ("6BU", "Sport.MPC", "FW-5675CD818B25")):
        print("=" * 70)
        print(label)
        data = (DUMPS / fname).read_bytes()
        vt = analyze_vector_table(data)
        entries = vt.get("entries", [])
        # bra targets
        bra_targets = []
        for e in entries:
            if e.get("kind") == "BRA":
                bra_targets.append((e["index"], e["target"], e.get("in_image")))
        print(f"  BRA entries: {len(bra_targets)}, in-image: {sum(1 for _,_,i in bra_targets if i)}")
        # unique targets
        uniq = sorted(set(t for _, t, _ in bra_targets))
        print(f"  unique BRA targets: {len(uniq)}")
        # discovered function entries
        fns = {int(f["entry"], 16) for f in proj.list_functions(fid)}
        fn_targets = [t for t in uniq if t in fns]
        print(f"  targets that are function entries: {len(fn_targets)}")
        # check RTE presence in target functions (interrupt return)
        rte_funcs = 0
        for t in fn_targets:
            rows = proj.get_disassembly(fid, f"0x{t:06x}")
            if any(r["mnemonic"] == "RTE" for r in rows):
                rte_funcs += 1
        print(f"  function targets containing RTE: {rte_funcs}")
        # check vector targets reachable via callgraph
        nodes = g.get(label, {}).get("nodes", {})
        in_cg = [t for t in uniq if f"0x{t:06x}" in nodes]
        print(f"  vector targets present in callgraph nodes: {len(in_cg)}")
    proj.close()


if __name__ == "__main__":
    main()