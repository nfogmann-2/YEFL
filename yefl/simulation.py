"""Model-based simulation interface for YEFL.

This module defines a *planning* interface for model-based simulation of ECU
behaviour. It is deliberately separate from native emulation:

- It consumes **named signals** (e.g. ``tps_voltage``, ``engine_rpm``) and
  **calibration tables** (e.g. a fuel map), never raw firmware bytes.
- It does **not** execute instructions, access memory, or model an MCU.
- It is a pure function of its inputs: ``f(signals, calibration) -> signals``.

Native emulation remains blocked until the exact MCU, memory map, and reset
behaviour are verified. This module must never be used to bypass that block.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

CONFIDENCE_LEVELS = ("UNKNOWN", "POSSIBLE", "CANDIDATE", "IDENTIFIED", "VERIFIED")


@dataclass
class Signal:
    """A named, typed, unit-bearing value exchanged by a simulation model."""
    name: str
    value: float
    unit: str = ""
    source: str = ""  # provenance: manual page, firmware offset, etc.
    confidence: str = "UNKNOWN"

    def __post_init__(self) -> None:
        if self.confidence not in CONFIDENCE_LEVELS:
            raise ValueError(f"unknown confidence {self.confidence!r}")


@dataclass
class CalibrationTable:
    """A named lookup table consumed by a simulation model."""
    name: str
    axes: list[str] = field(default_factory=list)
    values: list[Any] = field(default_factory=list)
    units: str = ""
    source: str = ""
    confidence: str = "UNKNOWN"

    def __post_init__(self) -> None:
        if self.confidence not in CONFIDENCE_LEVELS:
            raise ValueError(f"unknown confidence {self.confidence!r}")


@dataclass
class SimulationInput:
    """Validated input to a simulation model."""
    model_id: str
    signals: dict[str, Signal] = field(default_factory=dict)
    calibration: dict[str, CalibrationTable] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def get_signal(self, name: str) -> Signal:
        if name not in self.signals:
            raise KeyError(f"missing input signal: {name}")
        return self.signals[name]

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "signals": {k: asdict(v) for k, v in self.signals.items()},
            "calibration": {k: asdict(v) for k, v in self.calibration.items()},
            "metadata": self.metadata,
        }


@dataclass
class SimulationOutput:
    """Result of a simulation model run."""
    model_id: str
    signals: dict[str, Signal] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    confidence: str = "UNKNOWN"

    def __post_init__(self) -> None:
        if self.confidence not in CONFIDENCE_LEVELS:
            raise ValueError(f"unknown confidence {self.confidence!r}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "signals": {k: asdict(v) for k, v in self.signals.items()},
            "warnings": self.warnings,
            "confidence": self.confidence,
        }


class SimulationModel:
    """Abstract base for a model-based simulation.

    Subclasses implement ``run``. They must not read firmware bytes, memory
    maps, or instruction streams. All inputs arrive via ``SimulationInput``.
    """

    model_id: str = ""
    description: str = ""
    required_signals: tuple[str, ...] = ()
    required_calibration: tuple[str, ...] = ()

    def validate(self, inp: SimulationInput) -> list[str]:
        errors: list[str] = []
        if inp.model_id != self.model_id:
            errors.append(f"model_id mismatch: {inp.model_id!r} != {self.model_id!r}")
        for name in self.required_signals:
            if name not in inp.signals:
                errors.append(f"missing required signal: {name}")
        for name in self.required_calibration:
            if name not in inp.calibration:
                errors.append(f"missing required calibration table: {name}")
        return errors

    def run(self, inp: SimulationInput) -> SimulationOutput:
        raise NotImplementedError("subclass must implement run()")



def interpolate_1d(xs: list[float], ys: list[float], x: float) -> float:
    """Linear 1-D interpolation. Clamps to the endpoints outside the range.

    Returns ``float('nan')`` if the inputs are empty or mismatched in length.
    """
    if not xs or not ys or len(xs) != len(ys):
        return float("nan")
    if x <= xs[0]:
        return float(ys[0])
    if x >= xs[-1]:
        return float(ys[-1])
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            dx = xs[i + 1] - xs[i]
            if dx == 0:
                return float(ys[i])
            t = (x - xs[i]) / dx
            return float(ys[i] + t * (ys[i + 1] - ys[i]))
    return float(ys[-1])


def load_input(path: Path) -> SimulationInput:
    """Load and validate a SimulationInput from a JSON file."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    signals = {k: Signal(**v) for k, v in raw.get("signals", {}).items()}
    calibration = {k: CalibrationTable(**v) for k, v in raw.get("calibration", {}).items()}
    return SimulationInput(
        model_id=raw["model_id"],
        signals=signals,
        calibration=calibration,
        metadata=raw.get("metadata", {}),
    )


def validate_input(model: SimulationModel, inp: SimulationInput) -> dict[str, Any]:
    errors = model.validate(inp)
    return {"ok": not errors, "errors": errors, "model_id": model.model_id}


# ---------------------------------------------------------------------------
# Boundary statement (kept in code so it is greppable and testable).
# ---------------------------------------------------------------------------
BOUNDARY_STATEMENT = (
    "Model-based simulation consumes named signals and calibration tables. "
    "It does not execute firmware, access memory maps, or model an MCU. "
    "Native emulation remains blocked until the exact MCU, memory map, and "
    "reset behaviour are verified."
)