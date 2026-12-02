from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from yefl.db import Database
from yefl import maps


class MapsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.db = Database(self.db_path)
        # Insert a firmware record manually.
        self.db.upsert_firmware(
            sha256="F1ABD4C9AC6BBE2904F40CC0875AA76F662CAB4CD8FD21944C85234CBE6D0929",
            size=524288,
            path=Path("VX1100.MPC"),
            fmt="MPC",
            family="Yamaha 6D3",
            format_status="PARSED",
            notes="test",
        )

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_add_and_list(self):
        hid = maps.add_hypothesis(
            self.db, "FW-F1ABD4C9AC6B", "rom_region", "rom", 0x200, 0x400,
            confidence="CANDIDATE", evidence=["observed"], notes="test",
        )
        self.assertIsInstance(hid, int)
        rows = maps.list_hypotheses(self.db, firmware="FW-F1ABD4C9AC6B")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "rom_region")
        self.assertEqual(rows[0]["region_type"], "rom")
        self.assertEqual(rows[0]["confidence"], "CANDIDATE")

    def test_validation(self):
        with self.assertRaises(ValueError):
            maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "x", "bogus", 0, 0x10)
        with self.assertRaises(ValueError):
            maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "x", "rom", 0, 0)
        with self.assertRaises(ValueError):
            maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "x", "rom", 0, 0x10, confidence="NOPE")

    def test_revise_creates_new_revision(self):
        hid = maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "r", "ram", 0x100, 0x200)
        new_id = maps.revise_hypothesis(self.db, hid, confidence="POSSIBLE", notes="revised")
        self.assertNotEqual(new_id, hid)
        old = maps.get_hypothesis(self.db, hid)
        new = maps.get_hypothesis(self.db, new_id)
        self.assertEqual(old["status"], "superseded")
        self.assertEqual(new["status"], "active")
        self.assertEqual(new["parent_id"], hid)
        self.assertEqual(new["revision"], 2)
        self.assertEqual(new["confidence"], "POSSIBLE")

    def test_reject(self):
        hid = maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "r", "ram", 0x100, 0x200)
        maps.reject_hypothesis(self.db, hid, "false positive")
        h = maps.get_hypothesis(self.db, hid)
        self.assertEqual(h["status"], "rejected")

    def test_seed(self):
        created = maps.seed_observed(self.db, "FW-F1ABD4C9AC6B")
        self.assertEqual(len(created), 10)
        # Re-seeding should not duplicate.
        created2 = maps.seed_observed(self.db, "FW-F1ABD4C9AC6B")
        self.assertEqual(len(created2), 0)
        rows = maps.list_hypotheses(self.db, firmware="FW-F1ABD4C9AC6B")
        self.assertEqual(len(rows), 10)

    def test_list_filters(self):
        maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "a", "rom", 0, 0x10, confidence="CANDIDATE")
        maps.add_hypothesis(self.db, "FW-F1ABD4C9AC6B", "b", "ram", 0x20, 0x30, confidence="POSSIBLE")
        self.assertEqual(len(maps.list_hypotheses(self.db, region_type="rom")), 1)
        self.assertEqual(len(maps.list_hypotheses(self.db, confidence="POSSIBLE")), 1)


if __name__ == "__main__":
    unittest.main()
