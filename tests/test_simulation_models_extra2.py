from __future__ import annotations

import unittest

from yefl import simulation as sim
from yefl import simulation_models as sm


class APSVoltageModelTests(unittest.TestCase):
    def _run(self, a1, a2, open_flag, year):
        inp = sim.SimulationInput(
            model_id="aps_voltage",
            signals={
                "aps1_voltage_v": sim.Signal(name="aps1_voltage_v", value=a1, unit="V"),
                "aps2_voltage_v": sim.Signal(name="aps2_voltage_v", value=a2, unit="V"),
                "throttle_open": sim.Signal(name="throttle_open", value=1.0 if open_flag else 0.0, unit="bool"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("aps_voltage", inp)

    def test_closed_in_spec(self):
        out = self._run(0.7, 0.7, False, 2010)
        self.assertEqual(out.signals["aps_voltage_in_spec"].value, 1.0)

    def test_open_in_spec(self):
        out = self._run(4.0, 4.0, True, 2010)
        self.assertEqual(out.signals["aps_voltage_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(10.0, 0.1, False, 2010)
        self.assertEqual(out.signals["aps_voltage_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class CamPositionSensorModelTests(unittest.TestCase):
    def _run(self, a, b, c):
        inp = sim.SimulationInput(
            model_id="cam_position_sensor",
            signals={
                "cam_a_v": sim.Signal(name="cam_a_v", value=a, unit="V"),
                "cam_b_v": sim.Signal(name="cam_b_v", value=b, unit="V"),
                "cam_c_v": sim.Signal(name="cam_c_v", value=c, unit="V"),
            },
        )
        return sm.run_model("cam_position_sensor", inp)

    def test_in_spec(self):
        out = self._run(5.0, 0.5, 5.0)
        self.assertEqual(out.signals["cam_sensor_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(1.0, 2.0, 1.0)
        self.assertEqual(out.signals["cam_sensor_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class StatorPeakVoltageModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="stator_peak_voltage",
            signals={
                "stator_peak_voltage_v": sim.Signal(name="stator_peak_voltage_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("stator_peak_voltage", inp)

    def test_2005_in_spec(self):
        out = self._run(24.5, 2005)
        self.assertEqual(out.signals["stator_peak_in_spec"].value, 1.0)

    def test_2010_in_spec(self):
        out = self._run(26.0, 2010)
        self.assertEqual(out.signals["stator_peak_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(100.0, 2005)
        self.assertEqual(out.signals["stator_peak_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class SpeedSensorPulseModelTests(unittest.TestCase):
    def _run(self, v):
        inp = sim.SimulationInput(
            model_id="speed_sensor_pulse",
            signals={"speed_sensor_pulse_v": sim.Signal(name="speed_sensor_pulse_v", value=v, unit="V")},
        )
        return sm.run_model("speed_sensor_pulse", inp)

    def test_low_in_spec(self):
        out = self._run(0.2)
        self.assertEqual(out.signals["speed_sensor_pulse_in_spec"].value, 1.0)

    def test_high_in_spec(self):
        out = self._run(12.0)
        self.assertEqual(out.signals["speed_sensor_pulse_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0)
        self.assertEqual(out.signals["speed_sensor_pulse_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class IgnitionCoilResistanceModelTests(unittest.TestCase):
    def _run(self, prim, sec):
        inp = sim.SimulationInput(
            model_id="ignition_coil_resistance",
            signals={
                "primary_ohm": sim.Signal(name="primary_ohm", value=prim, unit="ohm"),
                "secondary_kohm": sim.Signal(name="secondary_kohm", value=sec, unit="kohm"),
            },
        )
        return sm.run_model("ignition_coil_resistance", inp)

    def test_in_spec(self):
        out = self._run(1.4, 10.0)
        self.assertEqual(out.signals["ignition_coil_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0, 100.0)
        self.assertEqual(out.signals["ignition_coil_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class InjectorCoilResistanceModelTests(unittest.TestCase):
    def _run(self, r):
        inp = sim.SimulationInput(
            model_id="injector_coil_resistance",
            signals={"injector_coil_ohm": sim.Signal(name="injector_coil_ohm", value=r, unit="ohm")},
        )
        return sm.run_model("injector_coil_resistance", inp)

    def test_in_spec(self):
        out = self._run(12.0)
        self.assertEqual(out.signals["injector_coil_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0)
        self.assertEqual(out.signals["injector_coil_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class ThermoswitchModelTests(unittest.TestCase):
    def _run(self, kind, t, state):
        inp = sim.SimulationInput(
            model_id="thermoswitch_continuity",
            signals={
                "thermoswitch_type": sim.Signal(name="thermoswitch_type", value=kind, unit=""),
                "temperature_c": sim.Signal(name="temperature_c", value=t, unit="C"),
                "state": sim.Signal(name="state", value=state, unit=""),
            },
        )
        return sm.run_model("thermoswitch_continuity", inp)

    def test_engine_on_in_spec(self):
        out = self._run(0, 87.0, 1)
        self.assertEqual(out.signals["thermoswitch_in_spec"].value, 1.0)

    def test_engine_off_in_spec(self):
        out = self._run(0, 75.0, 0)
        self.assertEqual(out.signals["thermoswitch_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(0, 50.0, 1)
        self.assertEqual(out.signals["thermoswitch_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class OilPressureSwitchModelTests(unittest.TestCase):
    def _run(self, p, year):
        inp = sim.SimulationInput(
            model_id="oil_pressure_switch",
            signals={
                "oil_pressure_kpa": sim.Signal(name="oil_pressure_kpa", value=p, unit="kPa"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("oil_pressure_switch", inp)

    def test_2005_in_spec(self):
        out = self._run(140, 2005)
        self.assertEqual(out.signals["oil_pressure_in_spec"].value, 1.0)

    def test_2010_in_spec(self):
        out = self._run(140, 2010)
        self.assertEqual(out.signals["oil_pressure_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(50, 2005)
        self.assertEqual(out.signals["oil_pressure_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class FuelSenderModelTests(unittest.TestCase):
    def _run(self, r, level):
        inp = sim.SimulationInput(
            model_id="fuel_sender_resistance",
            signals={
                "fuel_sender_ohm": sim.Signal(name="fuel_sender_ohm", value=r, unit="ohm"),
                "tank_level": sim.Signal(name="tank_level", value=level, unit=""),
            },
        )
        return sm.run_model("fuel_sender_resistance", inp)

    def test_lower_in_spec(self):
        out = self._run(135.0, 0)
        self.assertEqual(out.signals["fuel_sender_in_spec"].value, 1.0)

    def test_upper_in_spec(self):
        out = self._run(6.0, 1)
        self.assertEqual(out.signals["fuel_sender_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(50.0, 0)
        self.assertEqual(out.signals["fuel_sender_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


if __name__ == "__main__":
    unittest.main()
