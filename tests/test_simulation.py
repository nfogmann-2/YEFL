from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from yefl import simulation as sim


class SignalTests(unittest.TestCase):
    def test_signal_validation(self):
        s = sim.Signal(name="tps", value=0.7, unit="V", confidence="CANDIDATE")
        self.assertEqual(s.name, "tps")
        with self.assertRaises(ValueError):
            sim.Signal(name="x", value=0.0, confidence="BOGUS")

    def test_calibration_table(self):
        t = sim.CalibrationTable(name="fuel_map", axes=["rpm", "load"], confidence="IDENTIFIED")
        self.assertEqual(t.axes, ["rpm", "load"])


class SimulationInputTests(unittest.TestCase):
    def test_round_trip(self):
        inp = sim.SimulationInput(
            model_id="tps_model",
            signals={"tps": sim.Signal(name="tps", value=0.7, unit="V")},
        )
        d = inp.to_dict()
        self.assertEqual(d["model_id"], "tps_model")
        self.assertIn("tps", d["signals"])

    def test_get_signal_missing(self):
        inp = sim.SimulationInput(model_id="m")
        with self.assertRaises(KeyError):
            inp.get_signal("nope")

    def test_load_input(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "in.json"
            p.write_text(json.dumps({
                "model_id": "m",
                "signals": {"tps": {"name": "tps", "value": 0.7, "unit": "V"}},
            }), encoding="utf-8")
            inp = sim.load_input(p)
            self.assertEqual(inp.model_id, "m")
            self.assertEqual(inp.signals["tps"].value, 0.7)


class ValidationTests(unittest.TestCase):
    def test_validate_missing_signal(self):
        model = sim.SimulationModel()
        model.model_id = "m"
        model.required_signals = ("tps",)
        inp = sim.SimulationInput(model_id="m")
        res = sim.validate_input(model, inp)
        self.assertFalse(res["ok"])
        self.assertTrue(any("tps" in e for e in res["errors"]))

    def test_validate_ok(self):
        model = sim.SimulationModel()
        model.model_id = "m"
        model.required_signals = ("tps",)
        inp = sim.SimulationInput(model_id="m", signals={"tps": sim.Signal(name="tps", value=0.7)})
        res = sim.validate_input(model, inp)
        self.assertTrue(res["ok"])

    def test_boundary_statement(self):
        self.assertIn("named signals", sim.BOUNDARY_STATEMENT)
        self.assertIn("Native emulation remains blocked", sim.BOUNDARY_STATEMENT)


class InterpolationTests(unittest.TestCase):
    def test_linear(self):
        self.assertAlmostEqual(sim.interpolate_1d([0, 10, 20], [0, 5, 10], 5), 2.5)
        self.assertAlmostEqual(sim.interpolate_1d([0, 10, 20], [0, 5, 10], 15), 7.5)

    def test_clamp(self):
        self.assertEqual(sim.interpolate_1d([0, 10], [0, 5], -5), 0)
        self.assertEqual(sim.interpolate_1d([0, 10], [0, 5], 20), 5)

    def test_empty(self):
        import math
        self.assertTrue(math.isnan(sim.interpolate_1d([], [], 5)))
        self.assertTrue(math.isnan(sim.interpolate_1d([0, 10], [0], 5)))
