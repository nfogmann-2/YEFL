from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP_PATH = ROOT / "research" / "HARDWARE_INTERFACE_MAP.json"

VALID_REGION_TYPES = {"DOCUMENTED", "VISUALLY_IDENTIFIED", "FIRMWARE_CORRELATED", "INFERRED", "UNKNOWN"}
VALID_CONFIDENCE = {"DOCUMENTED", "VISUALLY_IDENTIFIED", "FIRMWARE_CORRELATED", "INFERRED", "UNKNOWN"}


class HardwareMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MAP_PATH.read_text(encoding="utf-8"))

    def test_schema_version(self):
        self.assertEqual(self.data["schema_version"], "1.0")

    def test_sources_have_sha256(self):
        for src in self.data["sources"]:
            self.assertIn("sha256", src)
            self.assertEqual(len(src["sha256"]), 64)

    def test_pins_have_required_fields(self):
        required = {"connector", "pin_2010", "function", "category", "confidence", "source", "firmware_correlation"}
        for pin in self.data["pins"]:
            self.assertTrue(required.issubset(pin.keys()), pin)
            self.assertIn(pin["confidence"], VALID_CONFIDENCE)

    def test_signals_have_required_fields(self):
        required = {"name", "category", "electrical", "source", "confidence"}
        for sig in self.data["signals"]:
            self.assertTrue(required.issubset(sig.keys()), sig)
            self.assertIn(sig["confidence"], VALID_CONFIDENCE)

    def test_separate_connectors(self):
        ids = [c["id"] for c in self.data["connectors"]]
        self.assertIn("2005_L1", ids)
        self.assertIn("2005_L2", ids)
        self.assertIn("2005_M", ids)

    def test_firmware_correlation_not_fabricated(self):
        fc = self.data["firmware_correlation"]
        self.assertEqual(fc["status"], "NOT_ATTEMPTED")
        # No pin should claim a firmware correlation.
        for pin in self.data["pins"]:
            self.assertEqual(pin["firmware_correlation"], "UNKNOWN")

    def test_unresolved_preserved(self):
        self.assertGreaterEqual(len(self.data["unresolved"]), 8)

    def test_json_round_trip(self):
        text = json.dumps(self.data)
        reloaded = json.loads(text)
        self.assertEqual(reloaded["schema_version"], self.data["schema_version"])
        self.assertEqual(len(reloaded["pins"]), len(self.data["pins"]))

    def test_6d3_and_6bu_not_merged(self):
        # The map must not collapse 6D3 and 6BU into one record; unresolved items
        # must mention both years where applicable.
        unresolved_text = " ".join(self.data["unresolved"])
        self.assertIn("2005", unresolved_text)
        self.assertIn("2010", unresolved_text)


if __name__ == "__main__":
    unittest.main()
