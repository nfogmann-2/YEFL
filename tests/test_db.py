from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from yefl.db import Database


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "test.db"
        self.db = Database(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self.temp.cleanup()

    def test_same_hash_is_one_record_with_multiple_original_paths(self) -> None:
        first = Path(self.temp.name) / "a.bin"
        second = Path(self.temp.name) / "b.bin"
        first.write_bytes(b"same")
        second.write_bytes(b"same")
        one = self.db.upsert_firmware(sha256="abc", size=4, path=first, fmt="BIN", family="Yamaha 6D3")
        two = self.db.upsert_firmware(sha256="abc", size=4, path=second, fmt="BIN", family="Yamaha 6D3")
        self.assertEqual(one, two)
        rows = self.db.list_firmware()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(json.loads(rows[0]["original_paths"])), 2)

    def test_latest_analysis_selected(self) -> None:
        self.db.upsert_firmware(sha256="def", size=8, path=Path(self.temp.name) / "x.bin",
                                fmt="BIN", family="Yamaha 6D3")
        self.db.add_analysis("FW-DEF", "basic", {"value": 1})
        self.db.add_analysis("FW-DEF", "basic", {"value": 2})
        self.assertEqual(self.db.latest_analysis("FW-DEF", "basic"), {"value": 2})

    def test_derivative_records_parent_hash_and_history(self) -> None:
        derivative_id = self.db.add_derivative(
            parent_firmware_id="FW-ABC",
            parent_sha256="abc123",
            derived_path=Path(self.temp.name) / "modified.bin",
            derived_sha256="def456",
            description="test patch",
            history=[{"action": "patch", "offset": 0}],
        )
        row = self.db.get_derivative(derivative_id)
        self.assertEqual(row["parent_sha256"], "abc123")
        self.assertEqual(row["derived_sha256"], "def456")
        self.assertEqual(len(json.loads(row["history"])), 1)


if __name__ == "__main__":
    unittest.main()
