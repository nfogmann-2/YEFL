"""Deep reverse-engineering helper: dump a function's analysis for both variants."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from yefl.core import Project

DB = Path(__file__).resolve().parent.parent / "data" / "yefl.db"
CG = Path(__file__).resolve().parent.parent / "workspace" / "reports" / "m32r_callgraph.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("addr")
    args = ap.parse_args()
    addr = args.addr.lower()
    proj = Project(DB)
    g = json.loads(CG.read_text(encoding="utf-8"))
    for label, fid in (("6D3", "FW-F1ABD4C9AC6B"), ("6BU", "FW-5675CD818B25")):
        print("=" * 80)
        print(label, addr)
        # disassembly from ghidra inventory
        rows = proj.get_disassembly(fid, addr)
        print(f"  disassembly rows: {len(rows)}")
        for r in rows[:40]:
            print(f"    {r['address']}  {r['length']}  {r['mnemonic']:6} {r['text']}")
        if len(rows) > 40:
            print(f"    ... ({len(rows)-40} more)")
        node = g.get(label, {}).get("nodes", {}).get(f"0x{int(addr,16):06x}", {})
        print("  callers:", node.get("callers", [])[:10])
        print("  callees:", node.get("callees", [])[:10])
        print("  memrefs:", g.get(label, {}).get("memory_refs", {}).get(f"0x{int(addr,16):06x}", [])[:10])
    proj.close()


if __name__ == "__main__":
    main()