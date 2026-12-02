from __future__ import annotations

import random
import struct
import tempfile
import unittest
from pathlib import Path

from yefl import m32r
from yefl.analysis import identify_architecture
from yefl.db import Database


def encode_bra(address: int, target: int) -> int:
    displacement = (target - (address & ~0x3)) >> 2
    return 0xFF000000 | (displacement & 0xFFFFFF)


def build_table() -> bytes:
    words: list[int] = []
    # Entry 0 is reset; remaining BRA slots use distinct handler targets.
    words.append(encode_bra(0, 0x200))
    for index in range(1, 40):
        address = index * 4
        words.append(encode_bra(address, 0x300 + index * 0x10))
    # Pointer-style vectors.
    for index in range(10):
        words.append(0x300 + index * 0x10)
    while len(words) < 128:
        words.append(0xFFFFFFFF)
    table = struct.pack(">128I", *words)
    return table + bytes(4096 - len(table))


def fake_ghidra_payload() -> dict:
    reset = [
        {"address": "00000200", "length": 2, "text": "LDI R0,#0x0"},
        {"address": "00000202", "length": 2, "text": "MVTC R0,PSW"},
        {"address": "00000204", "length": 2, "text": "LDI R0,#0x0"},
        {"address": "00000206", "length": 2, "text": "NOP"},
        {"address": "00000208", "length": 4, "text": "LD24 R1,#0x800004"},
        {"address": "0000020c", "length": 2, "text": "STB R0,@R1"},
        {"address": "0000020e", "length": 2, "text": "NOP"},
        {"address": "00000210", "length": 4, "text": "LD24 R2,#0x807f54"},
        {"address": "00000214", "length": 2, "text": "MVTC R2,SPI"},
        {"address": "00000216", "length": 2, "text": "NOP"},
        {"address": "00000218", "length": 4, "text": "LD24 R3,#0x807ff4"},
        {"address": "0000021c", "length": 4, "text": "LD24 R0,#0x807ff8"},
        {"address": "00000220", "length": 2, "text": "ST R3,@R0"},
        {"address": "00000222", "length": 2, "text": "NOP"},
        {"address": "00000224", "length": 4, "text": "LD24 FP,#0x808000"},
        {"address": "00000228", "length": 2, "text": "LDI R0,#0x0"},
        {"address": "0000022a", "length": 2, "text": "MVTC R0,PSW"},
        {"address": "0000022c", "length": 4, "text": "BL 0x0000d3a4"},
    ]
    instructions = list(reset)
    # Six vector targets with a simple PUSH/RET body.
    for index in range(6):
        address = 0x300 + index * 0x10
        instructions.extend([
            {"address": f"{address:08x}", "length": 2, "text": "PUSH R14"},
            {"address": f"{address + 2:08x}", "length": 2, "text": "NOP"},
            {"address": f"{address + 4:08x}", "length": 2, "text": "POP R14"},
            {"address": f"{address + 6:08x}", "length": 2, "text": "RET"},
        ])
    return {
        "schema": "yefl.ghidra.inventory.v1",
        "processor": "M32R",
        "language_id": "m32r:2:default",
        "instructions_sample": instructions,
    }


class M32RTests(unittest.TestCase):
    def test_decode_bra_matches_documented_examples(self) -> None:
        self.assertEqual(m32r.decode_bra(0xFF000080, 0x0), 0x200)
        self.assertEqual(m32r.decode_bra(0xFFFFFFFF, 0x4), 0x0)
        self.assertEqual(m32r.decode_bra(0xFF0000A4, 0x10), 0x2A0)
        self.assertIsNone(m32r.decode_bra(0x70000000, 0x0))

    def test_vector_table_structure_is_candidate(self) -> None:
        result = m32r.analyze_vector_table(build_table())
        self.assertEqual(result["classification"], "CANDIDATE")
        self.assertEqual(result["reset_target"], 0x200)
        self.assertGreaterEqual(result["bra_entries"], 40)
        self.assertGreaterEqual(result["pointer_candidates"], 10)

    def test_correlation_promotes_only_with_coherent_code(self) -> None:
        data = build_table()
        result = m32r.correlate_with_ghidra(data, fake_ghidra_payload())
        self.assertTrue(result["reset_coherent"])
        self.assertEqual(result["confidence"], "IDENTIFIED")
        self.assertGreaterEqual(len(result["prologue_targets"]), 4)
        self.assertGreaterEqual(len(result["complete_function_targets"]), 2)

    def test_correlation_never_promotes_without_ghidra(self) -> None:
        result = m32r.correlate_with_ghidra(build_table(), None)
        self.assertEqual(result["confidence"], "UNKNOWN")

    def test_random_bytes_do_not_form_a_vector_candidate(self) -> None:
        data = random.Random(0x6D3).randbytes(4096)
        vector = m32r.analyze_vector_table(data)
        self.assertEqual(vector["classification"], "UNKNOWN")
        correlated = m32r.correlate_with_ghidra(data, fake_ghidra_payload())
        self.assertEqual(correlated["confidence"], "UNKNOWN")

    def test_architecture_identify_uses_correlated_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            firmware_path = root / "fixture.bin"
            firmware_path.write_bytes(build_table())
            db = Database(root / "test.db")
            try:
                firmware_id = db.upsert_firmware(
                    sha256="c" * 64,
                    size=firmware_path.stat().st_size,
                    path=firmware_path,
                    fmt="BIN",
                    family="Yamaha 6D3",
                )
                db.add_analysis(
                    firmware_id,
                    "ghidra_inventory",
                    fake_ghidra_payload(),
                    confidence="UNKNOWN",
                )
                result = identify_architecture(firmware_id, db)
                self.assertEqual(result["overall_confidence"], "IDENTIFIED")
                self.assertIsNone(result["mcu"])
                self.assertEqual(result["instruction_set"]["name"], "M32R")
                self.assertIsNotNone(result["memory_map"])
                addresses = [item["address"] for item in result["memory_map"]["observed_high_addresses"]]
                self.assertIn("0x00800004", addresses)
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
