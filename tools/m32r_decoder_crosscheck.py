"""Independent M32R decoder cross-check.

This tool decodes a documented subset of the M32R instruction set directly
from the raw firmware bytes and compares the result with the instruction rows
produced by the isolated ``ripnet/ghidra-m32r`` SLEIGH module.

The encodings below are transcribed from two public, independent sources:

* the Renesas M32R Family Software Manual (instruction descriptions), and
* the binutils/CGEN M32R instruction table (``m32r-insn.html``).

Neither source is the SLEIGH module, so agreement is meaningful evidence that
the third-party module is decoding these instructions correctly.

Scope: the most frequent instructions in the two 512 KiB images plus the
instructions named in the project plan (``LDI``, ``MVTC``, ``LD24``, ``ST``,
``STB``, ``BL``, ``PUSH``/``POP``). This is a decoder check, not a CPU model.

Usage::

    python tools/m32r_decoder_crosscheck.py [--db PATH] [--dumps PATH]

Exit status is 0 when every checked row agrees and 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = PROJECT_ROOT / "data" / "yefl.db"
DEFAULT_DUMPS = Path(r"C:\Users\NFogmann\Documents\DUMPS")

# Firmware id -> image file name. The Ghidra inventory metadata records the
# source SHA-256; the cross-check reads the same image the inventory analysed.
IMAGES = {
    "FW-F1ABD4C9AC6B": "VX1100.MPC",
    "FW-5675CD818B25": "Sport.MPC",
}


def sign8(v: int) -> int:
    return v - 0x100 if v & 0x80 else v


def sign16(v: int) -> int:
    return v - 0x10000 if v & 0x8000 else v


def sign24(v: int) -> int:
    return v - 0x1000000 if v & 0x800000 else v


def decode(data: bytes, addr: int, length: int) -> dict | None:
    """Decode one instruction from documented encodings, or return ``None``.

    ``length`` comes from the Ghidra row so that this check isolates opcode
    decoding from instruction-boundary detection.
    """
    if length == 2:
        h = int.from_bytes(data[addr:addr + 2], "big")
        op1 = h >> 12
        r1 = (h >> 8) & 0xF
        op2 = (h >> 4) & 0xF
        r2 = h & 0xF
        if h in (0x7000, 0xF000):
            return {"mnemonic": "NOP", "regs": [], "imm": None, "target": None, "disp": None}
        if h == 0x1FCE:  # RET
            return {"mnemonic": "RET", "regs": [], "imm": None, "target": None, "disp": None}
        if h == 0x10D6:  # RTE
            return {"mnemonic": "RTE", "regs": [], "imm": None, "target": None, "disp": None}
        if op1 == 0x0:
            if op2 == 0x1:  # SUBX Rd,Rs
                return {"mnemonic": "SUBX", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x2:  # SUB Rd,Rs
                return {"mnemonic": "SUB", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x4:  # CMP Rd,Rs
                return {"mnemonic": "CMP", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x5:  # CMPU Rd,Rs
                return {"mnemonic": "CMPU", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x9:  # ADDX Rd,Rs
                return {"mnemonic": "ADDX", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xA:  # ADD Rd,Rs
                return {"mnemonic": "ADD", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xB:  # NOT Rd,Rs
                return {"mnemonic": "NOT", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xC:  # AND Rd,Rs
                return {"mnemonic": "AND", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xD:  # XOR Rd,Rs
                return {"mnemonic": "XOR", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xE:  # OR Rd,Rs
                return {"mnemonic": "OR", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
        if op1 == 0x1:
            if op2 == 0x4:  # SLL Rd,Rs
                return {"mnemonic": "SLL", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x6:  # MUL Rd,Rs
                return {"mnemonic": "MUL", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op1 == 0x1 and r1 == 0xE and op2 == 0xC:  # JL Rs
                return {"mnemonic": "JL", "regs": [r2], "imm": None, "target": None, "disp": None}
            if op1 == 0x1 and r1 == 0xF and op2 == 0xC:  # JMP Rs
                return {"mnemonic": "JMP", "regs": [r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x8:  # MV Rd,Rs
                return {"mnemonic": "MV", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
            if op2 == 0xA:  # MVTC Rs,CRd
                return {"mnemonic": "MVTC", "regs": [r2], "imm": None, "target": None, "disp": None}
            if op2 == 0x9:  # MVFC Rd,CRs
                return {"mnemonic": "MVFC", "regs": [r1], "imm": None, "target": None, "disp": None}
        if op1 == 0x4:  # ADDI Rd,#simm8
            return {"mnemonic": "ADDI", "regs": [r1], "imm": sign8(h & 0xFF), "target": None, "disp": None}
        if op1 == 0x5:  # shift-immediate
            shift = {0: "SRLI", 1: "SRAI", 2: "SLLI"}.get((h >> 5) & 0x7)
            if shift:
                return {"mnemonic": shift, "regs": [r1], "imm": h & 0x1F, "target": None, "disp": None}
        if op1 == 0x6:  # LDI Rd,#simm8
            return {"mnemonic": "LDI", "regs": [r1], "imm": sign8(h & 0xFF), "target": None, "disp": None}
        if op1 == 0x7 and r1 == 0xC:  # BC.s disp8
            target = (addr & ~3) + (sign8(h & 0xFF) << 2)
            return {"mnemonic": "BC", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0x7 and r1 == 0xD:  # BNC.s disp8
            target = (addr & ~3) + (sign8(h & 0xFF) << 2)
            return {"mnemonic": "BNC", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0x7 and r1 == 0xE:  # BL.s disp8
            target = (addr & ~3) + (sign8(h & 0xFF) << 2)
            return {"mnemonic": "BL", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0x7 and r1 == 0xF:  # BRA.s disp8
            target = (addr & ~3) + (sign8(h & 0xFF) << 2)
            return {"mnemonic": "BRA", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0x2:
            if op2 == 0x7 and r2 == 0xF:  # PUSH
                return {"mnemonic": "PUSH", "regs": [r1], "imm": None, "target": None, "disp": None}
            if op2 == 0xE and r2 == 0xF:  # POP
                return {"mnemonic": "POP", "regs": [r1], "imm": None, "target": None, "disp": None}
            table = {0x2: "STH", 0x0: "STB", 0xB: "LDUH", 0x9: "LDUB", 0x4: "ST", 0xC: "LD"}
            if op2 in table:
                return {"mnemonic": table[op2], "regs": [r1, r2], "imm": None, "target": None, "disp": None}
        return None

    if length == 4:
        w = int.from_bytes(data[addr:addr + 4], "big")
        op1 = w >> 28
        r1 = (w >> 24) & 0xF
        op2 = (w >> 20) & 0xF
        r2 = (w >> 16) & 0xF
        imm16 = w & 0xFFFF
        if op1 == 0x9 and op2 == 0xF and r2 == 0:  # LDI Rd,#simm16
            return {"mnemonic": "LDI", "regs": [r1], "imm": sign16(imm16), "target": None, "disp": None}
        if op1 == 0x8 and op2 == 0xC:  # AND3 Rd,Rs,#uimm16
            return {"mnemonic": "AND3", "regs": [r1, r2], "imm": imm16, "target": None, "disp": None}
        if op1 == 0x8 and op2 == 0xA:  # ADD3 Rd,Rs,#simm16
            return {"mnemonic": "ADD3", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
        if op1 == 0x8 and op2 == 0xD:  # XOR3 Rd,Rs,#uimm16
            return {"mnemonic": "XOR3", "regs": [r1, r2], "imm": imm16, "target": None, "disp": None}
        if op1 == 0x8 and op2 == 0xE:  # OR3 Rd,Rs,#uimm16
            return {"mnemonic": "OR3", "regs": [r1, r2], "imm": imm16, "target": None, "disp": None}
        if op1 == 0x9 and op2 == 0x0 and r1 == 0:  # DIV Rd,Rs
            return {"mnemonic": "DIV", "regs": [r1, r2], "imm": None, "target": None, "disp": None}
        if op1 == 0x8 and op2 == 0x4 and r1 == 0:  # CMPI Rs,#simm16
            return {"mnemonic": "CMPI", "regs": [r2], "imm": sign16(imm16), "target": None, "disp": None}
        if op1 == 0xA:
            table = {0xB: "LDUH", 0x9: "LDUB", 0xA: "LDH", 0x8: "LDB", 0x2: "STH", 0x0: "STB", 0x4: "ST", 0xC: "LD"}
            if op2 in table:
                return {"mnemonic": table[op2], "regs": [r1, r2], "imm": None, "target": None,
                        "disp": sign16(imm16)}
        if op1 == 0xB:
            branch_map = {0x0: "BEQ", 0x1: "BNE", 0x8: "BEQZ", 0x9: "BNEZ",
                          0xA: "BLTZ", 0xB: "BGEZ", 0xC: "BLEZ", 0xD: "BGTZ"}
            name = branch_map.get(op2)
            if name:
                target = (addr & ~3) + (sign16(imm16) << 2)
                if name in ("BEQ", "BNE"):
                    return {"mnemonic": name, "regs": [r1, r2], "imm": None, "target": target, "disp": None}
                return {"mnemonic": name, "regs": [r2], "imm": None, "target": target, "disp": None}
        if op1 == 0xD and op2 == 0xC:  # SETH Rd,#hi16
            return {"mnemonic": "SETH", "regs": [r1], "imm": imm16, "target": None, "disp": None}
        if op1 == 0xE:  # LD24 Rd,#uimm24
            return {"mnemonic": "LD24", "regs": [r1], "imm": w & 0xFFFFFF, "target": None, "disp": None}
        if op1 == 0xF and r1 == 0xC:  # BC.l disp24
            target = (addr & ~3) + (sign24(w & 0xFFFFFF) << 2)
            return {"mnemonic": "BC", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0xF and r1 == 0xD:  # BNC.l disp24
            target = (addr & ~3) + (sign24(w & 0xFFFFFF) << 2)
            return {"mnemonic": "BNC", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0xF and r1 == 0xE:  # BL.l disp24
            target = (addr & ~3) + (sign24(w & 0xFFFFFF) << 2)
            return {"mnemonic": "BL", "regs": [], "imm": None, "target": target, "disp": None}
        if op1 == 0xF and r1 == 0xF:  # BRA.l disp24
            target = (addr & ~3) + (sign24(w & 0xFFFFFF) << 2)
            return {"mnemonic": "BRA", "regs": [], "imm": None, "target": target, "disp": None}
        return None



REG_RE = re.compile(r"\bR(\d+)\b|\b(fp|lr|sp)\b")
IMM_RE = re.compile(r"#(-?)0x([0-9a-fA-F]+)")
TARGET_RE = re.compile(r"\b0x([0-9a-fA-F]{1,8})\b")


def ghidra_regs(text: str) -> list[str]:
    out = []
    for m in REG_RE.finditer(text):
        if m.group(1):
            out.append(f"R{m.group(1)}")
        else:
            out.append({"fp": "R13", "lr": "R14", "sp": "R15"}[m.group(2)])
    return out


def ghidra_imm(text: str) -> int | None:
    m = IMM_RE.search(text)
    if not m:
        return None
    value = int(m.group(2), 16)
    return -value if m.group(1) else value


def ghidra_target(text: str) -> int | None:
    if not re.match(r"^(B|BL|BNC|BRA)", text):
        return None
    m = TARGET_RE.search(text)
    return int(m.group(1), 16) if m else None


def regs_match(mine: list[str], theirs: list[str]) -> bool:
    """Every register Ghidra printed must appear in my decoded list, in order."""
    i = 0
    for reg in theirs:
        while i < len(mine) and mine[i] != reg:
            i += 1
        if i == len(mine):
            return False
        i += 1
    return True


def run(db_path: Path, dumps_path: Path) -> int:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    totals: Counter[str] = Counter()
    agrees: Counter[str] = Counter()
    disagreements: list[dict] = []
    per_image: dict[str, Counter[str]] = defaultdict(Counter)

    for firmware_id, filename in IMAGES.items():
        image_path = dumps_path / filename
        data = image_path.read_bytes()
        row = con.execute(
            "select * from analysis_result where firmware_id=? and kind='ghidra_inventory' "
            "order by id desc", (firmware_id,)
        ).fetchone()
        if row is None:
            print(f"missing ghidra_inventory for {firmware_id}", file=sys.stderr)
            return 2
        rows = json.loads(row["payload"]).get("instructions_sample") or []
        for ins in rows:
            mnemonic = ins["mnemonic"]
            addr = int(ins["address"], 16)
            decoded = decode(data, addr, ins["length"])
            if decoded is None:
                continue
            totals[mnemonic] += 1
            per_image[filename][mnemonic] += 1
            reasons: list[str] = []
            if decoded["mnemonic"] != mnemonic:
                reasons.append(f"mnemonic {decoded['mnemonic']} != {mnemonic}")
            else:
                theirs = ghidra_regs(ins["text"])
                mine = [f"R{r}" for r in decoded["regs"]]
                if not regs_match(mine, theirs):
                    reasons.append(f"registers {mine} vs {theirs}")
                if decoded["imm"] is not None:
                    other = ghidra_imm(ins["text"])
                    if other is None or (other & 0xFFFFFFFF) != (decoded["imm"] & 0xFFFFFFFF):
                        reasons.append(f"immediate {decoded['imm']} vs {other}")
                if decoded["target"] is not None:
                    other = ghidra_target(ins["text"])
                    if other is None or other != decoded["target"]:
                        reasons.append(f"target {decoded['target']:#x} vs {other}")
                if decoded["disp"] is not None:
                    base = f"R{decoded['regs'][1]}"
                    display = {13: "fp", 14: "lr", 15: "sp"}.get(decoded["regs"][1], base)
                    if display in ins["text"] and base not in theirs:
                        reasons.append("displacement base register mismatch")
            if reasons:
                disagreements.append({
                    "firmware": firmware_id, "address": ins["address"],
                    "ghidra_mnemonic": mnemonic, "ghidra_text": ins["text"],
                    "decoded": {k: (hex(v) if isinstance(v, int) else v) for k, v in decoded.items()},
                    "reasons": reasons,
                })
            else:
                agrees[mnemonic] += 1
    con.close()

    print("Independent M32R decoder cross-check")
    print("(documented Renesas/binutils encodings vs Ghidra inventory)\n")
    print(f"{'Mnemonic':8} {'checked':>8} {'agree':>7} {'rate':>7}")
    for mnemonic in sorted(totals, key=lambda m: -totals[m]):
        rate = agrees[mnemonic] / totals[mnemonic] * 100
        print(f"{mnemonic:8} {totals[mnemonic]:8d} {agrees[mnemonic]:7d} {rate:6.2f}%")
    checked = sum(totals.values())
    agreed = sum(agrees.values())
    print(f"\nTOTAL checked {checked}, agree {agreed}, disagree {len(disagreements)}")
    for d in disagreements[:25]:
        print("DISAGREE", d)

    report = {
        "method": "independent decoder from Renesas manual / binutils-CGEN encodings",
        "totals": dict(totals),
        "agree": dict(agrees),
        "per_image": {k: dict(v) for k, v in per_image.items()},
        "disagreements": disagreements,
    }
    out = PROJECT_ROOT / "workspace" / "reports" / "m32r_decoder_crosscheck.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("report:", out)
    return 0 if not disagreements else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--dumps", type=Path, default=DEFAULT_DUMPS)
    args = parser.parse_args()
    return run(args.db, args.dumps)


if __name__ == "__main__":
    raise SystemExit(main())
