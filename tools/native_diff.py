"""Compare 6D3 and 6BU native execution traces."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from yefl.native.loader import load_firmware
from yefl.native.session import NativeSession


def run(path, limit, policy):
    img = load_firmware(path)
    s = NativeSession(img, unknown_policy=policy, max_instructions=limit)
    s.run()
    return img, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--policy", default="stop")
    args = ap.parse_args()
    d6 = r"C:\Users\NFogmann\Documents\DUMPS\VX1100.MPC"
    d6b = r"C:\Users\NFogmann\Documents\DUMPS\Sport.MPC"
    i1, s1 = run(d6, args.limit, args.policy)
    i2, s2 = run(d6b, args.limit, args.policy)
    t1 = s1.trace.to_list()
    t2 = s2.trace.to_list()
    n = min(len(t1), len(t2))
    print("6D3 events:", len(t1), "6BU events:", len(t2))
    print("Shared prefix length:", n)
    for i in range(n):
        a, b = t1[i], t2[i]
        same = (a['mnemonic'] == b['mnemonic'] and a['pc_before'] == b['pc_before']
                and a['pc_after'] == b['pc_after'])
        if not same:
            print(f"  diverge at seq {i+1}: 6D3 {a['mnemonic']}@{a['pc_before']}->{a['pc_after']} | 6BU {b['mnemonic']}@{b['pc_before']}->{b['pc_after']}")
            break
    else:
        print("  No divergence in shared prefix.")
    print("6D3 stop:", s1.stop_reason)
    print("6BU stop:", s2.stop_reason)


if __name__ == "__main__":
    main()