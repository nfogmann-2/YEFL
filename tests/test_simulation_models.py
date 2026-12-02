from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from yefl import simulation as sim
from yefl import simulation_models as sm


class ModelRegistryTests(unittest.TestCase):
    def test_three_models_registered(self):
        self.assertIn("tps_operating_window", sm.MODEL_REGISTRY)
        self.assertIn("fuel_pressure_range", sm.MODEL_REGISTRY)
        self.assertIn("pickup_peak_voltage", sm.MODEL_REGISTRY)

    def test_get_model_unknown(self):
        with self.assertRaises(KeyError):
            sm.get_model("nope")


class TPSModelTests(unittest.TestCase):
    def _run(self, voltage, year):
        inp = sim.SimulationInput(
            model_id="tps_operating_window",
            signals={
                "tps_closed_voltage": sim.Signal(name="tps_closed_voltage", value=voltage, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("tps_operating_window", inp)

    def test_2005_in_spec(self):
        out = self._run(0.7, 2005)
        self.assertEqual(out.signals["tps_closed_in_spec"].value, 1.0)
        self.assertEqual(out.warnings, [])

    def test_2005_out_of_spec(self):
        out = self._run(2.0, 2005)
        self.assertEqual(out.signals["tps_closed_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2010_in_spec(self):
        out = self._run(0.75, 2010)
        self.assertEqual(out.signals["tps_closed_in_spec"].value, 1.0)


class FuelPressureModelTests(unittest.TestCase):
    def _run(self, kpa, year):
        inp = sim.SimulationInput(
            model_id="fuel_pressure_range",
            signals={
                "fuel_pressure_kpa": sim.Signal(name="fuel_pressure_kpa", value=kpa, unit="kPa"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("fuel_pressure_range", inp)

    def test_2005_in_spec(self):
        out = self._run(323, 2005)
        self.assertEqual(out.signals["fuel_pressure_in_spec"].value, 1.0)

    def test_2005_out_of_spec(self):
        out = self._run(400, 2005)
        self.assertEqual(out.signals["fuel_pressure_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2010_in_spec(self):
        out = self._run(330, 2010)
        self.assertEqual(out.signals["fuel_pressure_in_spec"].value, 1.0)


class PickupModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="pickup_peak_voltage",
            signals={
                "pickup_peak_voltage": sim.Signal(name="pickup_peak_voltage", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("pickup_peak_voltage", inp)

    def test_2005_in_spec(self):
        out = self._run(7.5, 2005)
        self.assertEqual(out.signals["pickup_peak_in_spec"].value, 1.0)

    def test_2005_out_of_spec(self):
        out = self._run(100.0, 2005)
        self.assertEqual(out.signals["pickup_peak_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2010_in_spec(self):
        out = self._run(6.0, 2010)
        self.assertEqual(out.signals["pickup_peak_in_spec"].value, 1.0)


class ValidationTests(unittest.TestCase):
    def test_missing_signal(self):
        inp = sim.SimulationInput(model_id="tps_operating_window")
        with self.assertRaises(ValueError):
            sm.run_model("tps_operating_window", inp)


if __name__ == "__main__":
    unittest.main()
