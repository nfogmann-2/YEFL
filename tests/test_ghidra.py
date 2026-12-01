from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from yefl import ghidra
from yefl.db import Database
from yefl.paths import PROJECT_ROOT


class GhidraTests(unittest.TestCase):
    def test_status_detects_bundled_install_without_claiming_m32r(self) -> None:
        result = ghidra.status()
        self.assertIsInstance(result["installed"], bool)
        self.assertIsInstance(result["processors"], list)
        self.assertIsInstance(result["m32r_core_module"], bool)
        if result["installed"]:
            self.assertTrue(result["headless_available"])
            self.assertFalse(result["m32r_core_module"])
            self.assertIn("V850", result["processors"])

    def test_analyze_refuses_unverified_processor(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db_path = root / "test.db"
            db = Database(db_path)
            try:
                firmware_path = root / "fixture.bin"
                firmware_path.write_bytes(b"\x00\x01\x02\x03" * 64)
                record_id = "FW-TEST"
                db.upsert_firmware(
                    sha256="a" * 64,
                    size=firmware_path.stat().st_size,
                    path=firmware_path,
                    fmt="BIN",
                    family="Yamaha 6D3",
                )
                with self.assertRaisesRegex(ValueError, "Refusing to run Ghidra"):
                    ghidra.analyze_firmware(
                        record_id,
                        db,
                        processor="V850:LE:32:default",
                        base_address="0x0",
                        acknowledge_unverified=False,
                    )
            finally:
                db.close()

    def test_cli_status_and_guard_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db_path = root / "cli.db"
            corpus = root / "dumps"
            corpus.mkdir()
            (corpus / "fixture.bin").write_bytes(b"\x00\x01\x02\x03" * 64)

            def run(*arguments: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    [sys.executable, "-m", "yefl", "--db", str(db_path), "--json", *arguments],
                    cwd=str(PROJECT_ROOT), capture_output=True, text=True,
                    errors="replace", check=False, timeout=120,
                )

            scan = json.loads(run("corpus", "scan", "--root", str(corpus)).stdout)
            firmware_id = scan["firmware"][0]["firmware_id"]
            status = run("ghidra", "status")
            self.assertEqual(status.returncode, 0, status.stderr + status.stdout)
            status_payload = json.loads(status.stdout)
            self.assertIn("m32r_core_module", status_payload)

            guarded = run("ghidra", "analyze", firmware_id, "--processor", "V850:LE:32:default")
            self.assertEqual(guarded.returncode, 1)
            payload = json.loads(guarded.stdout)
            self.assertEqual(payload["error_type"], "ValueError")
            self.assertIn("Refusing", payload["error"])


if __name__ == "__main__":
    unittest.main()
