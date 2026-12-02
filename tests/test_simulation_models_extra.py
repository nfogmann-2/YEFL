from __future__ import annotations

# Additional tests appended for new models.
import json
import tempfile
import unittest
from pathlib import Path

from yefl import simulation as sim
from yefl import simulation_models as sm


class ECTModelTests(unittest.TestCase):
    def _run(self, r, t):
        inp = sim.SimulationInput(
            model_id="ect_resistance",
            signals={
                "ect_resistance_kohm": sim.Signal(name="ect_resistance_kohm", value=r, unit="kohm"),
                "ect_temperature_c": sim.Signal(name="ect_temperature_c", value=t, unit="C"),
            },
        )
        return sm.run_model("ect_resistance", inp)

    def test_20c_in_spec(self):
        out = self._run(60.0, 20)
        self.assertEqual(out.signals["ect_resistance_in_spec"].value, 1.0)

    def test_20c_out_of_spec(self):
        out = self._run(10.0, 20)
        self.assertEqual(out.signals["ect_resistance_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_100c_in_spec(self):
        out = self._run(3.3, 100)
        self.assertEqual(out.signals["ect_resistance_in_spec"].value, 1.0)

    def test_unknown_temperature(self):
        out = self._run(60.0, 50)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)


class MAPModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="map_input_voltage",
            signals={
                "map_input_voltage_v": sim.Signal(name="map_input_voltage_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("map_input_voltage", inp)

    def test_2010_in_spec(self):
        out = self._run(5.0, 2010)
        self.assertEqual(out.signals["map_input_voltage_in_spec"].value, 1.0)

    def test_2010_out_of_spec(self):
        out = self._run(1.0, 2010)
        self.assertEqual(out.signals["map_input_voltage_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2005_unknown(self):
        out = self._run(5.0, 2005)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)


class IATModelTests(unittest.TestCase):
    def _run(self, r, t, year):
        inp = sim.SimulationInput(
            model_id="iat_resistance",
            signals={
                "iat_resistance_kohm": sim.Signal(name="iat_resistance_kohm", value=r, unit="kohm"),
                "iat_temperature_c": sim.Signal(name="iat_temperature_c", value=t, unit="C"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("iat_resistance", inp)

    def test_2010_0c_in_spec(self):
        out = self._run(6.0, 0, 2010)
        self.assertEqual(out.signals["iat_resistance_in_spec"].value, 1.0)

    def test_2010_80c_in_spec(self):
        out = self._run(0.35, 80, 2010)
        self.assertEqual(out.signals["iat_resistance_in_spec"].value, 1.0)

    def test_2010_unknown_temp(self):
        out = self._run(6.0, 40, 2010)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)

    def test_2005_unknown(self):
        out = self._run(6.0, 0, 2005)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)


class FuelPumpSpecModelTests(unittest.TestCase):
    def _run(self, kpa, v, year):
        inp = sim.SimulationInput(
            model_id="fuel_pump_specification",
            signals={
                "fuel_pressure_kpa": sim.Signal(name="fuel_pressure_kpa", value=kpa, unit="kPa"),
                "input_voltage_v": sim.Signal(name="input_voltage_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("fuel_pump_specification", inp)

    def test_2005_in_spec(self):
        out = self._run(323, 12.0, 2005)
        self.assertEqual(out.signals["fuel_pump_spec_ok"].value, 1.0)

    def test_2010_in_spec(self):
        out = self._run(330, 12.0, 2010)
        self.assertEqual(out.signals["fuel_pump_spec_ok"].value, 1.0)

    def test_out_of_spec_pressure(self):
        out = self._run(400, 12.0, 2005)
        self.assertEqual(out.signals["fuel_pump_spec_ok"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_control_behavior_not_claimed(self):
        out = self._run(323, 12.0, 2005)
        # The model must warn that pump control behavior is not documented.
        self.assertTrue(any("command/control" in w or "control behavior" in w for w in out.warnings))


if __name__ == "__main__":
    unittest.main()
