"""Deterministic fault injection for model-based simulation.

This module implements the *electrical-consequence* layer of fault injection
(Layer 2 in the design). It transforms a nominal signal value into a faulty
electrical reading according to a documented fault type. It does not model ECU
diagnostic interpretation (Layer 4) and does not execute firmware.

Fault types are limited to electrically meaningful, deterministic effects.
Stochastic behaviour is not used.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class FaultType(str, Enum):
    OPEN_CIRCUIT = "open_circuit"
    SHORT_TO_GROUND = "short_to_ground"
    SHORT_TO_SUPPLY = "short_to_supply"
    OUT_OF_RANGE_HIGH = "out_of_range_high"
    OUT_OF_RANGE_LOW = "out_of_range_low"
    STUCK = "stuck"
    DRIFT = "drift"


@dataclass
class Fault:
    fault_type: FaultType
    target: str
    parameters: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if isinstance(self.fault_type, str):
            self.fault_type = FaultType(self.fault_type)


@dataclass
class FaultResult:
    target: str
    fault_type: str
    original_value: float
    faulty_value: float
    unit: str
    description: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "fault_type": self.fault_type,
            "original_value": self.original_value,
            "faulty_value": self.faulty_value,
            "unit": self.unit,
            "description": self.description,
        }


# Electrical consequences per fault type, by unit family.
def _apply(fault: Fault, value: float, unit: str) -> tuple[float, str]:
    ft = fault.fault_type
    if ft == FaultType.OPEN_CIRCUIT:
        # Open circuit => infinite resistance / no current; for a voltage divider
        # reading this typically pulls the signal to supply or to 0 depending on
        # topology. We report infinity for resistance and 0 for voltage/current.
        if "ohm" in unit.lower() or "resistance" in unit.lower():
            return float("inf"), "open circuit: infinite resistance"
        return 0.0, "open circuit: signal pulled to 0 (electrical consequence depends on topology)"
    if ft == FaultType.SHORT_TO_GROUND:
        if "v" in unit.lower() and "ohm" not in unit.lower():
            return 0.0, "short to ground: 0 V"
        if "ohm" in unit.lower():
            return 0.0, "short to ground: 0 ohm"
        return 0.0, "short to ground"
    if ft == FaultType.SHORT_TO_SUPPLY:
        supply = float(fault.parameters.get("supply", 12.0))
        if "v" in unit.lower() and "ohm" not in unit.lower():
            return supply, f"short to supply: {supply} V"
        return supply, "short to supply"
    if ft == FaultType.OUT_OF_RANGE_HIGH:
        factor = float(fault.parameters.get("factor", 2.0))
        return value * factor, f"out of range high: x{factor}"
    if ft == FaultType.OUT_OF_RANGE_LOW:
        factor = float(fault.parameters.get("factor", 0.5))
        return value * factor, f"out of range low: x{factor}"
    if ft == FaultType.STUCK:
        stuck = float(fault.parameters.get("value", value))
        return stuck, f"stuck at {stuck}"
    if ft == FaultType.DRIFT:
        rate = float(fault.parameters.get("rate", 0.1))
        return value + rate, f"drift +{rate}"
    raise ValueError(f"unknown fault type: {ft}")


def apply_fault(fault: Fault, value: float, unit: str = "") -> FaultResult:
    faulty, desc = _apply(fault, value, unit)
    return FaultResult(
        target=fault.target,
        fault_type=fault.fault_type.value,
        original_value=value,
        faulty_value=faulty,
        unit=unit,
        description=desc,
    )


def apply_faults(faults: list[Fault], readings: dict[str, tuple[float, str]]) -> list[FaultResult]:
    """Apply a list of faults to a dict of {name: (value, unit)} readings."""
    results = []
    for f in faults:
        if f.target not in readings:
            raise KeyError(f"fault target not in readings: {f.target}")
        val, unit = readings[f.target]
        results.append(apply_fault(f, val, unit))
    return results
