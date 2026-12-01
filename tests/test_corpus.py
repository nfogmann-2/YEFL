from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from yefl.corpus import detect_revision_candidates, find_duplicates, scan_corpus
from yefl.db import Database


class CorpusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "dumps"
        self.root.mkdir()
        self.db = Database(Path(self.temp.name) / "catalog.db")

    def tearDown(self) -> None:
        self.db.close()
        self.temp.cleanup()

    def test_scan_detects_exact_duplicates_without_modifying_inputs(self) -> None:
        original = b"\xAA\xBB\xCC\xDD" * 32
        (self.root / "one.bin").write_bytes(original)
        (self.root / "two.bin").write_bytes(original)
        (self.root / "three.bin").write_bytes(b"\x00\x01\x02\x03" * 32)
        before = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in self.root.iterdir()}
        result = scan_corpus(self.root, self.db)
        after = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in self.root.iterdir()}
        self.assertEqual(before, after)
        self.assertEqual(result["files_indexed"], 3)
        duplicates = find_duplicates(self.db)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]["count"], 2)

    def test_revision_candidate_relation(self) -> None:
        left = bytes(range(256)) * 4
        right = bytearray(left)
        right[100] = 0xFF
        (self.root / "left.bin").write_bytes(left)
        (self.root / "right.bin").write_bytes(right)
        scan_corpus(self.root, self.db)
        relations = detect_revision_candidates(self.db)
        self.assertTrue(any(item["relation"] == "CANDIDATE_REVISION" for item in relations))


if __name__ == "__main__":
    unittest.main()
