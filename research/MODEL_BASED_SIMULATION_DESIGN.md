# Model-Based Simulation Design

**Date:** 2026-12-02  
**Status:** Design / interface only. No simulation model is implemented yet.

## 1. Purpose

Model-based simulation in YEFL models *behaviour* (e.g. sensor response, actuator
timing, fuel-map lookup) using **named signals** and **calibration tables**
sourced from the service manuals and firmware analysis. It is a planning and
hypothesis-testing tool, not a CPU emulator.

## 2. Hard boundary

Model-based simulation is **strictly separate from native emulation**:

- It consumes named signals (e.g. `tps_voltage`, `engine_rpm`) and calibration
  tables (e.g. a fuel map). It never reads firmware bytes, memory maps, or
  instruction streams.
- It does not model an MCU, registers, memory, or peripherals.
- It is a pure function: `f(signals, calibration) -> signals`.
- Native emulation remains **blocked** until the exact MCU, memory map, and reset
  behaviour are verified. This interface must never be used to bypass that block.

This boundary is encoded in `yefl/simulation.py` (`BOUNDARY_STATEMENT`) and is
testable.

## 3. Interface (`yefl/simulation.py`)

- `Signal` — named, typed, unit-bearing value with provenance and confidence.
- `CalibrationTable` — named lookup table with axes, values, units, source, confidence.
- `SimulationInput` — `model_id`, `signals`, `calibration`, `metadata`.
- `SimulationOutput` — `model_id`, `signals`, `warnings`, `confidence`.
- `SimulationModel` — abstract base: `validate()` checks required signals/tables;
  `run()` implements the model.
- `load_input()` / `validate_input()` — JSON loading and validation helpers.

## 4. Confidence and provenance

Every signal and calibration table carries a confidence label
(`UNKNOWN`, `POSSIBLE`, `CANDIDATE`, `IDENTIFIED`, `VERIFIED`) and a `source`
string (manual page, firmware offset, etc.). Simulation results inherit the
lowest confidence of their inputs. No value is invented.

## 5. CLI

- `yefl simulate describe` — print the interface contract and boundary statement.
- `yefl simulate validate <model> <input.json>` — validate an input file against a model.

## 6. Planned first models (not yet implemented)

1. TPS voltage window check (2005 vs 2010 limits from `SENSOR_SPECIFICATIONS.md`).
2. Fuel-pressure range check (320–327 vs 319–340 kPa).
3. Pickup peak-voltage comparison (documented limits).

Each model will be implemented as a `SimulationModel` subclass with synthetic
fixtures and tests, and will reference `technical_facts.json` for numeric values.

## 7. What this is not

- Not an emulator.
- Not a firmware executor.
- Not a memory-map consumer.
- Not a replacement for the blocked native emulation path.
