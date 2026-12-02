from __future__ import annotations

import importlib.util
import unittest
from collections import Counter
from pathlib import Path

_TOOL = Path(__file__).resolve().parent.parent / "tools" / "m32r_body_compare.py"
_spec = importlib.util.spec_from_file_location("m32r_body_compare", _TOOL)
assert _spec and _spec.loader
body_compare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body_compare)


class StackOpcodeTests(unittest.TestCase):
    """PUSH/POP/RET are recognised from their documented encodings."""

    def test_push(self):
        self.assertTrue(body_compare.is_push(0x2E7F))  # PUSH R14
        self.assertTrue(body_compare.is_push(0x207F))  # PUSH R0
        self.assertFalse(body_compare.is_push(0x20EF))  # POP R0
        self.assertFalse(body_compare.is_push(0x242F))  # STH R4,@SP

    def test_pop(self):
        self.assertTrue(body_compare.is_pop(0x20EF))  # POP R0
        self.assertTrue(body_compare.is_pop(0x2EEF))  # POP R14
        self.assertFalse(body_compare.is_pop(0x2E7F))

    def test_ret(self):
        self.assertTrue(body_compare.is_ret(0x1FCE))
        self.assertFalse(body_compare.is_ret(0x1FCF))


class ComparisonHelperTests(unittest.TestCase):
    def test_identical_fraction(self):
        self.assertEqual(body_compare.identical_fraction(b"\x01\x02", b"\x01\x02", 0, 2), 1.0)
        self.assertEqual(body_compare.identical_fraction(b"\x01\x02", b"\x01\x03", 0, 2), 0.5)
        self.assertEqual(body_compare.identical_fraction(b"\x01", b"\x01\x02", 0, 2), 0.0)

    def test_instruction_mix_respects_range(self):
        rows = [
            {"address": "00000010", "mnemonic": "NOP"},
            {"address": "00000240", "mnemonic": "PUSH"},
            {"address": "00000242", "mnemonic": "PUSH"},
            {"address": "00000400", "mnemonic": "RET"},
        ]
        self.assertEqual(
            body_compare.instruction_mix(rows, 0x22E, 1 << 20),
            Counter({"PUSH": 2, "RET": 1}),
        )

    def test_cosine(self):
        self.assertAlmostEqual(body_compare.cosine(Counter({"A": 2}), Counter({"A": 2})), 1.0)
        self.assertEqual(body_compare.cosine(Counter({"A": 1}), Counter({"B": 1})), 0.0)
        self.assertEqual(body_compare.cosine(Counter(), Counter()), 0.0)


if __name__ == "__main__":
    unittest.main()
