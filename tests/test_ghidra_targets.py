from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from yefl import ghidra
from yefl.db import Database


def _make_db(root: Path, size: int = 0x1000) -> tuple[Database, str, Path]:
    db = Database(root / "test.db")
    firmware_path = root / "fixture.bin"
    firmware_path.write_bytes(b"\x00" * size)
    firmware_id = db.upsert_firmware(
        sha256="b" * 64,
        size=size,
        path=firmware_path,
        fmt="BIN",
        family="Yamaha 6D3",
    )
    return db, firmware_id, firmware_path


class GhidraTargetTests(unittest.TestCase):
    def test_vector_table_targets_filters_dedupes_and_limits(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db, firmware_id, _ = _make_db(root)
            try:
                db.add_analysis(firmware_id, "vector_table", {
                    "best": {
                        "entries": [
                            {"decoded_value": "0x100", "plausible": True},
                            {"decoded_value": "0x200", "plausible": True},
                            {"decoded_value": "0x100", "plausible": True},
                            {"decoded_value": "0x1000", "plausible": True},
                            {"decoded_value": "0x300", "plausible": False},
                            {"decoded_value": "0xFF000010", "plausible": True},
                        ]
                    }
                })
                self.assertEqual(ghidra.vector_table_targets(db, firmware_id), ["0x100", "0x200"])
                self.assertEqual(ghidra.vector_table_targets(db, firmware_id, limit=1), ["0x100"])
            finally:
                db.close()

    def test_vector_table_targets_returns_empty_without_analysis(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db, firmware_id, _ = _make_db(root)
            try:
                self.assertEqual(ghidra.vector_table_targets(db, firmware_id), [])
            finally:
                db.close()

    def test_analyze_firmware_forwards_explicit_and_vector_targets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db, firmware_id, _ = _make_db(root)
            reports = root / "reports"
            reports.mkdir()
            calls: list[dict] = []

            def fake_run_headless(source, *, processor, output_json, base_address="0x0",
                                  analysis_timeout=120, project_name=None, targets=None):
                calls.append({
                    "source": str(source),
                    "processor": processor,
                    "base_address": base_address,
                    "targets": targets,
                })
                output_json.write_text(json.dumps({
                    "schema": "yefl.ghidra.inventory.v1",
                    "processor": "M32R",
                    "language_id": "m32r:2:default",
                }), encoding="utf-8")
                return {"ok": True, "output_json": str(output_json)}

            try:
                db.add_analysis(firmware_id, "vector_table", {
                    "best": {"entries": [{"decoded_value": "0x100", "plausible": True}]}
                })
                with mock.patch.object(ghidra, "REPORTS_DIR", reports), \
                        mock.patch.object(ghidra, "run_headless", side_effect=fake_run_headless):
                    ghidra.analyze_firmware(
                        firmware_id,
                        db,
                        processor="m32r:2:default",
                        base_address="0x0",
                        acknowledge_unverified=True,
                        targets=["0x200"],
                        use_vector_targets=True,
                    )

                self.assertEqual(calls[0]["targets"], ["0x200", "0x100"])
                payload = db.latest_analysis(firmware_id, "ghidra_inventory")
                self.assertIsNotNone(payload)
                assert payload is not None
                self.assertEqual(payload["yefl_metadata"]["requested_targets"], ["0x200", "0x100"])
                self.assertEqual(payload["yefl_metadata"]["target_source"], "explicit+vector_table")
            finally:
                db.close()

    def test_analyze_firmware_without_vector_targets_marks_explicit_source(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db, firmware_id, _ = _make_db(root)
            reports = root / "reports"
            reports.mkdir()
            calls: list[dict] = []

            def fake_run_headless(source, *, processor, output_json, base_address="0x0",
                                  analysis_timeout=120, project_name=None, targets=None):
                calls.append({"targets": targets})
                output_json.write_text(json.dumps({"schema": "yefl.ghidra.inventory.v1"}), encoding="utf-8")
                return {"ok": True, "output_json": str(output_json)}

            try:
                with mock.patch.object(ghidra, "REPORTS_DIR", reports), \
                        mock.patch.object(ghidra, "run_headless", side_effect=fake_run_headless):
                    ghidra.analyze_firmware(
                        firmware_id,
                        db,
                        processor="m32r:2:default",
                        base_address="0x0",
                        acknowledge_unverified=True,
                        targets=["0x200"],
                    )

                self.assertEqual(calls[0]["targets"], ["0x200"])
                payload = db.latest_analysis(firmware_id, "ghidra_inventory")
                self.assertIsNotNone(payload)
                assert payload is not None
                self.assertEqual(payload["yefl_metadata"]["target_source"], "explicit")
            finally:
                db.close()

    def test_verify_m32r_synthetic_matches_documented_instructions(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            synthetic = root / "synthetic_firmware"
            synthetic.mkdir()
            (synthetic / "synthetic_m32r_big_endian.bin").write_bytes(b"\x70\x00")
            reports = root / "reports"
            reports.mkdir()

            def fake_run_headless(source, *, processor, output_json, base_address="0x0",
                                  analysis_timeout=120, project_name=None, targets=None):
                output_json.write_text(json.dumps({
                    "schema": "yefl.ghidra.inventory.v1",
                    "processor": "M32R",
                    "language_id": ghidra.M32R_LANGUAGE_ID,
                    "instructions_sample": ghidra.M32R_EXPECTED_INSTRUCTIONS,
                }), encoding="utf-8")
                return {"ok": True, "output_json": str(output_json)}

            with mock.patch.object(ghidra, "SYNTHETIC_DIR", synthetic), \
                    mock.patch.object(ghidra, "REPORTS_DIR", reports), \
                    mock.patch.object(ghidra, "run_headless", side_effect=fake_run_headless):
                result = ghidra.verify_m32r_synthetic()

            self.assertTrue(result["all_expected_matched"])
            self.assertEqual(result["language_id"], ghidra.M32R_LANGUAGE_ID)
            self.assertEqual(len(result["decoded_instructions"]), len(ghidra.M32R_EXPECTED_INSTRUCTIONS))

    def test_verify_m32r_synthetic_reports_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            synthetic = root / "synthetic_firmware"
            synthetic.mkdir()
            (synthetic / "synthetic_m32r_big_endian.bin").write_bytes(b"\x70\x00")
            reports = root / "reports"
            reports.mkdir()
            wrong = [dict(item) for item in ghidra.M32R_EXPECTED_INSTRUCTIONS]
            wrong[0]["text"] = "NOT A NOP"

            def fake_run_headless(source, *, processor, output_json, base_address="0x0",
                                  analysis_timeout=120, project_name=None, targets=None):
                output_json.write_text(json.dumps({
                    "schema": "yefl.ghidra.inventory.v1",
                    "processor": "M32R",
                    "language_id": ghidra.M32R_LANGUAGE_ID,
                    "instructions_sample": wrong,
                }), encoding="utf-8")
                return {"ok": True, "output_json": str(output_json)}

            with mock.patch.object(ghidra, "SYNTHETIC_DIR", synthetic), \
                    mock.patch.object(ghidra, "REPORTS_DIR", reports), \
                    mock.patch.object(ghidra, "run_headless", side_effect=fake_run_headless):
                result = ghidra.verify_m32r_synthetic()

            self.assertFalse(result["all_expected_matched"])


if __name__ == "__main__":
    unittest.main()
