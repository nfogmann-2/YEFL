from __future__ import annotations

import unittest

from yefl import simulation as sim
from yefl import simulation_models as sm


class SteeringSensorInputVoltageModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="steering_sensor_input_voltage",
            signals={
                "steering_sensor_input_v": sim.Signal(name="steering_sensor_input_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("steering_sensor_input_voltage", inp)

    def test_2010_in_spec(self):
        out = self._run(5.0, 2010)
        self.assertEqual(out.signals["steering_sensor_input_in_spec"].value, 1.0)

    def test_2010_out_of_spec(self):
        out = self._run(1.0, 2010)
        self.assertEqual(out.signals["steering_sensor_input_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2005_unknown(self):
        out = self._run(5.0, 2005)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)


class SlantDetectionSwitchModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="slant_detection_switch",
            signals={
                "slant_switch_voltage_v": sim.Signal(name="slant_switch_voltage_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("slant_detection_switch", inp)

    def test_2005_in_spec(self):
        out = self._run(4.5, 2005)
        self.assertEqual(out.signals["slant_switch_in_spec"].value, 1.0)

    def test_2005_out_of_spec(self):
        out = self._run(1.0, 2005)
        self.assertEqual(out.signals["slant_switch_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)

    def test_2010_unknown(self):
        out = self._run(4.5, 2010)
        self.assertEqual(out.confidence, "UNKNOWN")
        self.assertTrue(out.warnings)


class StatorResistanceModelTests(unittest.TestCase):
    def _run(self, r):
        inp = sim.SimulationInput(
            model_id="stator_resistance",
            signals={"stator_resistance_ohm": sim.Signal(name="stator_resistance_ohm", value=r, unit="ohm")},
        )
        return sm.run_model("stator_resistance", inp)

    def test_in_spec(self):
        out = self._run(0.25)
        self.assertEqual(out.signals["stator_resistance_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0)
        self.assertEqual(out.signals["stator_resistance_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


if __name__ == "__main__":
    unittest.main()
