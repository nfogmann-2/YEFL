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

    def test_branches_and_compare(self):
        self.check(bytes.fromhex("42fc"), 0x2E4, "ADDI", [2], imm=-4)
        self.check(bytes.fromhex("0243"), 0x342, "CMP", [2, 3])
        self.check(bytes.fromhex("80414000"), 0xDFC, "CMPI", [1], imm=0x4000)
        self.check(bytes.fromhex("b0010005"), 0xEA4, "BEQ", [0, 1], target=0xEB8)
        self.check(bytes.fromhex("b0140002"), 0x324, "BNE", [0, 4], target=0x32C)
        self.check(bytes.fromhex("b0800004"), 0x408, "BEQZ", [0], target=0x418)
        self.check(bytes.fromhex("b093012c"), 0x394, "BNEZ", [3], target=0x844)
        self.check(bytes.fromhex("d4c00004"), 0x350, "SETH", [4], imm=4)
        self.check(bytes.fromhex("7c08"), 0x3EC, "BC", [], target=0x40C)
        self.check(bytes.fromhex("7ffe"), 0x23E, "BRA", [], target=0x234)
        self.check(bytes.fromhex("7ed1"), 0x1AAC, "BL", [], target=0x19F0)

    def test_remaining_alu_and_memory(self):
        self.check(bytes.fromhex("02a1"), 0x38C, "ADD", [2, 1])
        self.check(bytes.fromhex("00c1"), 0x278, "AND", [0, 1])
        self.check(bytes.fromhex("01e0"), 0x32E, "OR", [1, 0])
        self.check(bytes.fromhex("0320"), 0x318, "SUB", [3, 0])
        self.check(bytes.fromhex("02b1"), 0x19F4, "NOT", [2, 1])
        self.check(bytes.fromhex("1760"), 0x3AE, "MUL", [7, 0])
        self.check(bytes.fromhex("114a"), 0xCFEA, "SLL", [1, 10])
        self.check(bytes.fromhex("0112"), 0x60F4, "SUBX", [1, 2])
        self.check(bytes.fromhex("0250"), 0x3F6, "CMPU", [2, 0])
        self.check(bytes.fromhex("00d1"), 0x1C1A, "XOR", [0, 1])
        self.check(bytes.fromhex("81e100e0"), 0x1190, "OR3", [1, 1], imm=0xE0)
        self.check(bytes.fromhex("80d01000"), 0x1FD8, "XOR3", [0, 0], imm=0x1000)
        self.check(bytes.fromhex("81add740"), 0x338, "ADD3", [1, 13])
        self.check(bytes.fromhex("a08dc151"), 0xC2A4, "LDB", [0, 13], disp=-0x3EAF)
        self.check(bytes.fromhex("a1adc1a2"), 0xCBDC, "LDH", [1, 13], disp=-0x3E5E)
        self.check(bytes.fromhex("1ec1"), 0x270, "JL", [1])
        self.check(bytes.fromhex("10d6"), 0x29C, "RTE", [])
        self.check(bytes.fromhex("1fce"), 0x2EE, "RET", [])

    def test_uncovered_encoding_is_not_guessed(self):
        self.assertIsNone(crosscheck.decode(b"\x00\x00", 0x1000, 2))


if __name__ == "__main__":
    unittest.main()
