from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from yefl.cli import build_parser
from yefl.paths import PROJECT_ROOT


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = self.root / "cli.db"
        self.corpus = self.root / "dumps"
        self.corpus.mkdir()
        (self.corpus / "fixture.bin").write_bytes(b"\x00\x01\x02\x03" * 64)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_cli(self, *arguments: str) -> dict:
        completed = subprocess.run(
            [sys.executable, "-m", "yefl", "--db", str(self.db), "--json", *arguments],
            cwd=str(PROJECT_ROOT), capture_output=True, text=True, errors="replace", check=False, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
        return json.loads(completed.stdout)

    def test_environment_inspect(self) -> None:
        result = self.run_cli("environment", "inspect")
        self.assertIn("python", result)
        self.assertIn("disks", result)

    def test_scan_import_and_safe_patch(self) -> None:
        scan = self.run_cli("corpus", "scan", "--root", str(self.corpus))
        self.assertEqual(scan["files_indexed"], 1)
        firmware_id = scan["firmware"][0]["firmware_id"]
        dry = self.run_cli("firmware", "patch", firmware_id, "--offset", "0", "--bytes", "DEAD", "--dry-run")
        self.assertTrue(dry["dry_run"])
        output = self.root / "modified.bin"
        patched = self.run_cli("firmware", "patch", firmware_id, "--offset", "0", "--bytes", "DEAD",
                               "--output", str(output))
        self.assertEqual(output.read_bytes()[:2], b"\xDE\xAD")
        self.assertEqual(patched["parent_sha256"], scan["firmware"][0]["sha256"])
        restored = self.run_cli("firmware", "restore", patched["derivative_id"],
                                "--output", str(self.root / "restored.bin"))
        self.assertEqual((self.root / "restored.bin").read_bytes(), output.read_bytes())
        self.assertEqual(restored["parent_sha256"], patched["parent_sha256"])

    def test_architecture_identify_reports_unknown_overall(self) -> None:
        self.run_cli("corpus", "scan", "--root", str(self.corpus))
        row = self.run_cli("corpus", "list")[0]
        result = self.run_cli("architecture", "identify", row["id"])
        self.assertEqual(result["overall_confidence"], "UNKNOWN")
        self.assertIsNone(result["mcu"])

    def test_ghidra_analyze_parser_accepts_targets(self) -> None:
        args = build_parser().parse_args([
            "ghidra", "analyze", "FW-TEST",
            "--processor", "m32r:2:default",
            "--target", "0x200",
            "--target", "0x240",
            "--use-vector-targets",
        ])
        self.assertEqual(args.targets, ["0x200", "0x240"])
        self.assertTrue(args.use_vector_targets)


if __name__ == "__main__":
    unittest.main()
