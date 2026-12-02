from __future__ import annotations

import json
import unittest
from pathlib import Path

from tools.m32r_memory_access import build_accesses


class MemoryAccessTests(unittest.TestCase):
    def _payload(self):
        return {
            "functions": [
                {"entry": "00000100", "body_size": 8, "incoming_refs": 1, "name": "F", "confidence": "UNKNOWN"},
            ],
            "instructions_sample": [
                {"address": "00000100", "length": 2, "mnemonic": "PUSH", "text": "PUSH R14"},
                {"address": "00000102", "length": 4, "mnemonic": "LDUH", "text": "LDUH R1,@0x800004"},
                {"address": "00000106", "length": 2, "mnemonic": "STB", "text": "STB R0,@R1"},
                {"address": "00000108", "length": 2, "mnemonic": "RET", "text": "RET"},
            ],
        }

    def test_build_accesses_basic(self):
        r = build_accesses(self._payload())
        self.assertEqual(r["summary"]["functions_with_accesses"], 1)
        self.assertGreater(r["summary"]["total_accesses"], 0)
        self.assertGreater(r["summary"]["high_addresses"], 0)

    def test_empty_payload(self):
        r = build_accesses({"functions": [], "instructions_sample": []})
        self.assertEqual(r["summary"]["total_accesses"], 0)
        self.assertEqual(r["summary"]["regions"], 0)

    def test_regions_list(self):
        r = build_accesses(self._payload())
        self.assertIsInstance(r["regions"], list)
        self.assertTrue(all("region" in x for x in r["regions"]))


if __name__ == "__main__":
    unittest.main()
