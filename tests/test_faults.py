from __future__ import annotations

import unittest

from yefl import faults as f


class FaultTests(unittest.TestCase):
    def test_open_circuit_voltage(self):
        r = f.apply_fault(f.Fault(f.FaultType.OPEN_CIRCUIT, "s"), 0.7, "V")
        self.assertEqual(r.faulty_value, 0.0)

    def test_open_circuit_resistance(self):
        r = f.apply_fault(f.Fault(f.FaultType.OPEN_CIRCUIT, "s"), 100.0, "ohm")
        self.assertTrue(r.faulty_value == float("inf"))

    def test_short_to_ground(self):
        r = f.apply_fault(f.Fault(f.FaultType.SHORT_TO_GROUND, "s"), 5.0, "V")
        self.assertEqual(r.faulty_value, 0.0)

    def test_short_to_supply(self):
        r = f.apply_fault(f.Fault(f.FaultType.SHORT_TO_SUPPLY, "s", {"supply": 12.0}), 5.0, "V")
        self.assertEqual(r.faulty_value, 12.0)

    def test_stuck(self):
        r = f.apply_fault(f.Fault(f.FaultType.STUCK, "s", {"value": 3.3}), 0.7, "V")
        self.assertEqual(r.faulty_value, 3.3)

    def test_drift(self):
        r = f.apply_fault(f.Fault(f.FaultType.DRIFT, "s", {"rate": 0.5}), 1.0, "V")
        self.assertEqual(r.faulty_value, 1.5)

    def test_apply_faults(self):
        readings = {"a": (1.0, "V"), "b": (2.0, "V")}
        faults = [f.Fault(f.FaultType.SHORT_TO_GROUND, "a")]
        res = f.apply_faults(faults, readings)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].faulty_value, 0.0)

    def test_apply_faults_missing_target(self):
        with self.assertRaises(KeyError):
            f.apply_faults([f.Fault(f.FaultType.SHORT_TO_GROUND, "x")], {"a": (1.0, "V")})

    def test_deterministic(self):
        r1 = f.apply_fault(f.Fault(f.FaultType.DRIFT, "s", {"rate": 0.1}), 1.0, "V")
        r2 = f.apply_fault(f.Fault(f.FaultType.DRIFT, "s", {"rate": 0.1}), 1.0, "V")
        self.assertEqual(r1.faulty_value, r2.faulty_value)

    def test_to_dict(self):
        r = f.apply_fault(f.Fault(f.FaultType.STUCK, "s", {"value": 1.0}), 0.5, "V")
        d = r.to_dict()
        self.assertIn("faulty_value", d)
        self.assertIn("description", d)


if __name__ == "__main__":
    unittest.main()
