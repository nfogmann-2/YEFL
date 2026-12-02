from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.m32r_callgraph import build_graph


class CallGraphTests(unittest.TestCase):
    def _payload(self):
        return {
            "functions": [
                {"entry": "00000100", "body_size": 8, "incoming_refs": 1, "name": "FUN_00000100", "confidence": "UNKNOWN"},
                {"entry": "00000200", "body_size": 4, "incoming_refs": 2, "name": "FUN_00000200", "confidence": "UNKNOWN"},
            ],
            "instructions_sample": [
                {"address": "00000100", "length": 2, "mnemonic": "PUSH", "text": "PUSH R14"},
                {"address": "00000102", "length": 4, "mnemonic": "BL", "text": "BL 0x00000200"},
                {"address": "00000106", "length": 2, "mnemonic": "RET", "text": "RET"},
                {"address": "00000200", "length": 2, "mnemonic": "RET", "text": "RET"},
            ],
        }

    def test_build_graph_basic(self):
        g = build_graph(self._payload())
        self.assertEqual(g["summary"]["functions"], 2)
        self.assertEqual(g["summary"]["edges"], 1)
        self.assertEqual(g["summary"]["unresolved_targets"], 0)
        self.assertIn("0x000100", g["nodes"])
        self.assertEqual(g["nodes"]["0x000100"]["fan_out"], 1)
        self.assertEqual(g["nodes"]["0x000200"]["fan_in_callers"], 1)

    def test_unresolved_target(self):
        payload = self._payload()
        payload["instructions_sample"][1]["text"] = "BL 0x000999"
        g = build_graph(payload)
        self.assertEqual(g["summary"]["unresolved_targets"], 1)
        self.assertIn("0x000999", g["unresolved_targets"])

    def test_memory_refs(self):
        payload = self._payload()
        payload["instructions_sample"].append(
            {"address": "00000104", "length": 4, "mnemonic": "LD24", "text": "LD24 R0,#0x804000"}
        )
        g = build_graph(payload)
        self.assertGreater(g["summary"]["total_memory_refs"], 0)


if __name__ == "__main__":
    unittest.main()
