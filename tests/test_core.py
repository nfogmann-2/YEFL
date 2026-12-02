from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from yefl.core import Project, _norm_addr


class NormAddrTests(unittest.TestCase):
    def test_int(self):
        self.assertEqual(_norm_addr(0x24BC), "0x0024bc")

    def test_str_hex(self):
        self.assertEqual(_norm_addr("0x24BC"), "0x0024bc")
        self.assertEqual(_norm_addr("24bc"), "0x0024bc")

    def test_zero_pad(self):
        self.assertEqual(_norm_addr(0x5), "0x000005")


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "t.db"
        # create a minimal project db by copying? Instead use Database init.
        from yefl.db import Database
        self.d = Database(self.db)
        # seed firmware
        self.d.upsert_firmware(
            sha256="F1ABD4C9AC6BBE2904F40CC0875AA76F662CAB4CD8FD21944C85234CBE6D0929",
            size=524288, path=Path("VX1100.MPC"), fmt="MPC", family="Yamaha 6D3",
        )
        # seed an inventory analysis result
        self.d.add_analysis(
            "FW-F1ABD4C9AC6B", "ghidra_inventory",
            {"functions": [{"entry": "00000100", "body_size": 4, "incoming_refs": 1, "name": "FUN_00000100", "confidence": "UNKNOWN"}],
             "instructions_sample": [{"address": "00000100", "length": 2, "mnemonic": "RET", "text": "RET"}]},
            confidence="UNKNOWN",
        )
        self.proj = Project(self.db)

    def tearDown(self):
        self.proj.close()
        import time
        time.sleep(0.1)
        try:
            self.tmp.cleanup()
        except Exception:
            pass

    def test_list_firmware(self):
        fw = self.proj.list_firmware()
        self.assertEqual(len(fw), 1)
        self.assertEqual(fw[0]["id"], "FW-F1ABD4C9AC6B")

    def test_get_firmware(self):
        fw = self.proj.get_firmware("FW-F1ABD4C9AC6B")
        self.assertIsNotNone(fw)
        self.assertIsNone(self.proj.get_firmware("nope"))

    def test_list_functions(self):
        fns = self.proj.list_functions("FW-F1ABD4C9AC6B")
        self.assertEqual(len(fns), 1)
        self.assertEqual(fns[0]["entry"], "00000100")

    def test_get_function(self):
        f = self.proj.get_function("FW-F1ABD4C9AC6B", "0x100")
        self.assertIsNotNone(f)
        self.assertIsNone(self.proj.get_function("FW-F1ABD4C9AC6B", "0x999"))

    def test_get_disassembly(self):
        rows = self.proj.get_disassembly("FW-F1ABD4C9AC6B", "0x100")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["mnemonic"], "RET")

    def test_search_functions(self):
        res = self.proj.search_functions("FW-F1ABD4C9AC6B", "000001")
        self.assertEqual(len(res), 1)

    def test_list_simulation_models(self):
        models = self.proj.list_simulation_models()
        self.assertGreater(len(models), 0)
        self.assertIn("model_id", models[0])

    def test_list_maps(self):
        maps = self.proj.list_maps("FW-F1ABD4C9AC6B")
        self.assertIsInstance(maps, list)


if __name__ == "__main__":
    unittest.main()
