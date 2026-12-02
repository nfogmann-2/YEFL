from __future__ import annotations

import unittest

from yefl import simulation as sim
from yefl import simulation_models as sm


class BuzzerInputVoltageModelTests(unittest.TestCase):
    def _run(self, v):
        inp = sim.SimulationInput(
            model_id="buzzer_input_voltage",
            signals={"buzzer_input_v": sim.Signal(name="buzzer_input_v", value=v, unit="V")},
        )
        return sm.run_model("buzzer_input_voltage", inp)

    def test_in_spec(self):
        out = self._run(11.5)
        self.assertEqual(out.signals["buzzer_input_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0)
        self.assertEqual(out.signals["buzzer_input_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class RemoteControlReceiverModelTests(unittest.TestCase):
    def _run(self, v, year):
        inp = sim.SimulationInput(
            model_id="remote_control_receiver_voltage",
            signals={
                "receiver_output_v": sim.Signal(name="receiver_output_v", value=v, unit="V"),
                "year": sim.Signal(name="year", value=year, unit="year"),
            },
        )
        return sm.run_model("remote_control_receiver_voltage", inp)

    def test_2005_in_spec(self):
        out = self._run(12.0, 2005)
        self.assertEqual(out.signals["remote_receiver_in_spec"].value, 1.0)

    def test_2010_in_spec(self):
        out = self._run(11.5, 2010)
        self.assertEqual(out.signals["remote_receiver_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(5.0, 2010)
        self.assertEqual(out.signals["remote_receiver_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


class StarterCrankingLimitModelTests(unittest.TestCase):
    def _run(self, d):
        inp = sim.SimulationInput(
            model_id="starter_cranking_limit",
            signals={"cranking_duration_s": sim.Signal(name="cranking_duration_s", value=d, unit="s")},
        )
        return sm.run_model("starter_cranking_limit", inp)

    def test_in_spec(self):
        out = self._run(10.0)
        self.assertEqual(out.signals["starter_cranking_in_spec"].value, 1.0)

    def test_out_of_spec(self):
        out = self._run(60.0)
        self.assertEqual(out.signals["starter_cranking_in_spec"].value, 0.0)
        self.assertTrue(out.warnings)


if __name__ == "__main__":
    unittest.main()
