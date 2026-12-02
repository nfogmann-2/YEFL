"""Documented-parameter simulation models for YEFL.

Each model compares a measured value against the documented specification from
the Yamaha VX service manuals. No firmware is executed; no memory map is used.

Confidence of results is inherited from the documented limits (all
``DOCUMENTED`` from the service manuals).
"""
from __future__ import annotations

from .simulation import (
    BOUNDARY_STATEMENT,
    CalibrationTable,
    Signal,
    SimulationInput,
    SimulationOutput,
    SimulationModel,
)

# Documented limits (source: reference/manuals/processed/SENSOR_SPECIFICATIONS.md,
# ACTUATOR_SPECIFICATIONS.md, technical_facts.json). Values are per model year.

TPS_CLOSED_WINDOW = {
    "2005": (0.45, 0.95),   # SN-001
    "2010": (0.60, 0.90),   # SN-002
}
TPS_CLOSED_ANGLE = {
    "2005": (-1.1, 9.4),    # SN-005 (degrees)
    "2010": (2.0, 8.0),     # SN-006
}
TPS_OPEN_ANGLE_MIN = {"2005": 80.0, "2010": 70.0}  # SN-007
TPS2_OPEN = (4.60, 4.70)  # SN-003
TPS_DIFF = (1.9, 2.1)     # SN-004

FUEL_PRESSURE_KPA = {
    "2005": (320, 327),     # AC-003
    "2010": (319, 340),     # AC-004
}

PICKUP_PEAK_VOLTAGE = {
    "2005": (6.9, 8.0, 19.4, 25.1),   # IG-011 (min/max cranking and running)
    "2010": (5.0, 6.0, 17.0, 23.0),   # IG-012
}
PICKUP_RESISTANCE_OHM = (459, 561)    # IG-010 (both years)


class TPSOperatingWindowModel(SimulationModel):
    model_id = "tps_operating_window"
    description = "Check a measured TPS closed voltage against the documented window per model year."
    required_signals = ("tps_closed_voltage", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("tps_closed_voltage").value
        year = str(int(inp.get_signal("year").value))
        lo, hi = TPS_CLOSED_WINDOW[year]
        ok = lo <= v <= hi
        warnings = [] if ok else [f"TPS closed voltage {v} V outside documented window {lo}-{hi} V for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"tps_closed_in_spec": Signal(name="tps_closed_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md SN-001/SN-002", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


class FuelPressureRangeModel(SimulationModel):
    model_id = "fuel_pressure_range"
    description = "Check a measured fuel pressure against the documented range per model year."
    required_signals = ("fuel_pressure_kpa", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        p = inp.get_signal("fuel_pressure_kpa").value
        year = str(int(inp.get_signal("year").value))
        lo, hi = FUEL_PRESSURE_KPA[year]
        ok = lo <= p <= hi
        warnings = [] if ok else [f"Fuel pressure {p} kPa outside documented range {lo}-{hi} kPa for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"fuel_pressure_in_spec": Signal(name="fuel_pressure_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md AC-003/AC-004", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


class PickupPeakVoltageModel(SimulationModel):
    model_id = "pickup_peak_voltage"
    description = "Check a measured pickup peak voltage against the documented limits per model year."
    required_signals = ("pickup_peak_voltage", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("pickup_peak_voltage").value
        year = str(int(inp.get_signal("year").value))
        limits = PICKUP_PEAK_VOLTAGE[year]  # (min crank, max crank, min run, max run)
        # Use the overall min/max across cranking and running.
        overall_lo = min(limits[0], limits[2])
        overall_hi = max(limits[1], limits[3])
        ok = overall_lo <= v <= overall_hi
        warnings = [] if ok else [f"Pickup peak voltage {v} V outside documented range {overall_lo}-{overall_hi} V for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"pickup_peak_in_spec": Signal(name="pickup_peak_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md IG-011/IG-012", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


MODEL_REGISTRY: dict[str, SimulationModel] = {
    "tps_operating_window": TPSOperatingWindowModel(),
    "fuel_pressure_range": FuelPressureRangeModel(),
    "pickup_peak_voltage": PickupPeakVoltageModel(),
}


def get_model(model_id: str) -> SimulationModel:
    if model_id not in MODEL_REGISTRY:
        raise KeyError(f"unknown simulation model: {model_id}")
    return MODEL_REGISTRY[model_id]


def run_model(model_id: str, inp: SimulationInput) -> SimulationOutput:
    model = get_model(model_id)
    errors = model.validate(inp)
    if errors:
        raise ValueError("; ".join(errors))
    return model.run(inp)
