from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

_TOOL = Path(__file__).resolve().parent.parent / "tools" / "m32r_decoder_crosscheck.py"
_spec = importlib.util.spec_from_file_location("m32r_decoder_crosscheck", _TOOL)
assert _spec and _spec.loader
crosscheck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crosscheck)


class DocumentedEncodingTests(unittest.TestCase):
    """Known bytes decoded from the Renesas/binutils M32R encodings."""

    def check(self, raw: bytes, address: int, mnemonic: str, regs: list[int], **fields):
        buf = bytearray(address + len(raw))
        buf[address:address + len(raw)] = raw
        decoded = crosscheck.decode(bytes(buf), address, len(raw))
        self.assertIsNotNone(decoded, raw.hex())
        self.assertEqual(decoded["mnemonic"], mnemonic)
        self.assertEqual(decoded["regs"], regs)
        for key, value in fields.items():
            self.assertEqual(decoded[key], value, key)

    def test_branch_and_reset(self):
        self.check(bytes.fromhex("ff000080"), 0x0, "BRA", [], target=0x200)
        self.check(bytes.fromhex("fe00345e"), 0x22C, "BL", [], target=0xD3A4)
        self.check(bytes.fromhex("7d03"), 0x344, "BNC", [], target=0x350)

    def test_immediate_and_move(self):
        self.check(bytes.fromhex("6000"), 0x200, "LDI", [0], imm=0)
        self.check(bytes.fromhex("90f00010"), 0x100, "LDI", [0], imm=0x10)
        self.check(bytes.fromhex("e0000100"), 0x100, "LD24", [0], imm=0x100)
        self.check(bytes.fromhex("1880"), 0x376, "MV", [8, 0])
        self.check(bytes.fromhex("10a0"), 0x202, "MVTC", [0])
        self.check(bytes.fromhex("1096"), 0x234, "MVFC", [0])

    def test_memory_and_stack(self):
        self.check(bytes.fromhex("2421"), 0x348, "STH", [4, 1])
        self.check(bytes.fromhex("2001"), 0x20C, "STB", [0, 1])
        self.check(bytes.fromhex("a0bd8000"), 0x260, "LDUH", [0, 13], disp=-0x8000)
        self.check(bytes.fromhex("aa9d8004"), 0x25C, "LDUB", [10, 13], disp=-0x7FFC)
        self.check(bytes.fromhex("2e7f"), 0x240, "PUSH", [14])
        self.check(bytes.fromhex("20ef"), 0x284, "POP", [0])

    def test_alu_and_shifts(self):
        self.check(bytes.fromhex("82c0ffff"), 0x33C, "AND3", [2, 0], imm=0xFFFF)
        self.check(bytes.fromhex("0393"), 0x3C4, "ADDX", [3, 3])
        self.check(bytes.fromhex("5050"), 0x312, "SLLI", [0], imm=0x10)
        self.check(bytes.fromhex("5210"), 0x488, "SRLI", [2], imm=0x10)
        self.check(bytes.fromhex("5228"), 0xEFE, "SRAI", [2], imm=0x8)
        self.check(bytes.fromhex("f000"), 0x206, "NOP", [])

    def test_uncovered_encoding_is_not_guessed(self):
        self.assertIsNone(crosscheck.decode(b"\x00\x00", 0x1000, 2))


if __name__ == "__main__":
    unittest.main()
