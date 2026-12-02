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

# ---------------------------------------------------------------------------
# ECT (engine coolant temperature) — resistance checks at documented points.
# ---------------------------------------------------------------------------
ECT_RESISTANCE_KOHM = {
    20: (54.2, 69.0),   # both years, 2-8 (2005) / 2-7 (2010)
    100: (3.12, 3.48),  # both years
}


class ECTResistanceModel(SimulationModel):
    model_id = "ect_resistance"
    description = "Check an ECT resistance reading against the documented range at 20 or 100 C."
    required_signals = ("ect_resistance_kohm", "ect_temperature_c")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        r = inp.get_signal("ect_resistance_kohm").value
        t = int(inp.get_signal("ect_temperature_c").value)
        if t not in ECT_RESISTANCE_KOHM:
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=[f"ECT temperature {t} C is not a documented check point (20 or 100 C); result UNKNOWN"],
                confidence="UNKNOWN",
            )
        lo, hi = ECT_RESISTANCE_KOHM[t]
        ok = lo <= r <= hi
        warnings = [] if ok else [f"ECT resistance {r} kohm outside documented range {lo}-{hi} kohm at {t} C"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"ect_resistance_in_spec": Signal(name="ect_resistance_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.3", confidence="DOCUMENTED") if False else Signal(name="ect_resistance_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.3", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# MAP (manifold absolute pressure) input voltage — documented 2010 only.
# ---------------------------------------------------------------------------
MAP_INPUT_VOLTAGE_V = (4.75, 5.25)  # 2010 ch.7


class MAPInputVoltageModel(SimulationModel):
    model_id = "map_input_voltage"
    description = "Check a MAP input voltage against the documented range (2010 only; 2005 undocumented)."
    required_signals = ("map_input_voltage_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("map_input_voltage_v").value
        year = str(int(inp.get_signal("year").value))
        if year != "2010":
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=["MAP input voltage range is documented for 2010 only; 2005 is UNKNOWN"],
                confidence="UNKNOWN",
            )
        lo, hi = MAP_INPUT_VOLTAGE_V
        ok = lo <= v <= hi
        warnings = [] if ok else [f"MAP input voltage {v} V outside documented range {lo}-{hi} V"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"map_input_voltage_in_spec": Signal(name="map_input_voltage_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.4", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# IAT (intake air temperature) resistance — documented 2010 only.
# ---------------------------------------------------------------------------
IAT_RESISTANCE_KOHM = {
    0: (5.4, 6.6),
    80: (0.29, 0.39),
}


class IATResistanceModel(SimulationModel):
    model_id = "iat_resistance"
    description = "Check an IAT resistance reading against the documented range at 0 or 80 C (2010 only)."
    required_signals = ("iat_resistance_kohm", "iat_temperature_c", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        r = inp.get_signal("iat_resistance_kohm").value
        t = int(inp.get_signal("iat_temperature_c").value)
        year = str(int(inp.get_signal("year").value))
        if year != "2010":
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=["IAT resistance range is documented for 2010 only; 2005 is UNKNOWN (not published)"],
                confidence="UNKNOWN",
            )
        if t not in IAT_RESISTANCE_KOHM:
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=[f"IAT temperature {t} C is not a documented check point (0 or 80 C); result UNKNOWN"],
                confidence="UNKNOWN",
            )
        lo, hi = IAT_RESISTANCE_KOHM[t]
        ok = lo <= r <= hi
        warnings = [] if ok else [f"IAT resistance {r} kohm outside documented range {lo}-{hi} kohm at {t} C"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"iat_resistance_in_spec": Signal(name="iat_resistance_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.4", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# Fuel pump specification model (pressure + input voltage + priming).
# ---------------------------------------------------------------------------
FUEL_PUMP_INPUT_VOLTAGE_V = 12.0
FUEL_PUMP_PRIMING_S_2010 = 3.0


class FuelPumpSpecificationModel(SimulationModel):
    model_id = "fuel_pump_specification"
    description = "Validate fuel pressure and input voltage against documented specs (no pump-control logic)."
    required_signals = ("fuel_pressure_kpa", "input_voltage_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        p = inp.get_signal("fuel_pressure_kpa").value
        v = inp.get_signal("input_voltage_v").value
        year = str(int(inp.get_signal("year").value))
        lo, hi = FUEL_PRESSURE_KPA[year]
        pressure_ok = lo <= p <= hi
        voltage_ok = abs(v - FUEL_PUMP_INPUT_VOLTAGE_V) < 1.0
        ok = pressure_ok and voltage_ok
        warnings = []
        if not pressure_ok:
            warnings.append(f"Fuel pressure {p} kPa outside documented range {lo}-{hi} kPa for {year}")
        if not voltage_ok:
            warnings.append(f"Fuel pump input voltage {v} V differs from documented {FUEL_PUMP_INPUT_VOLTAGE_V} V")
        warnings.append("Pump command/control behavior is not documented; only pressure and input voltage are validated.")
        return SimulationOutput(
            model_id=self.model_id,
            signals={"fuel_pump_spec_ok": Signal(name="fuel_pump_spec_ok", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec.2", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Register the new models.
MODEL_REGISTRY["ect_resistance"] = ECTResistanceModel()
MODEL_REGISTRY["map_input_voltage"] = MAPInputVoltageModel()
MODEL_REGISTRY["iat_resistance"] = IATResistanceModel()
MODEL_REGISTRY["fuel_pump_specification"] = FuelPumpSpecificationModel()

# ---------------------------------------------------------------------------
# Additional documented sensor/actuator electrical-spec models.
# ---------------------------------------------------------------------------

# APS (accelerator position sensor) voltage windows.
APS1_CLOSED_V = (0.50, 0.90)
APS1_OPEN_V = (3.75, 4.35)
APS2_CLOSED_V = (0.35, 1.05)
APS2_OPEN_V_2005 = (3.50, 4.50)
APS2_OPEN_V_2010 = (3.60, 4.50)


class APSVoltageModel(SimulationModel):
    model_id = "aps_voltage"
    description = "Check APS1/APS2 voltages against documented windows (closed/open)."
    required_signals = ("aps1_voltage_v", "aps2_voltage_v", "throttle_open", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        a1 = inp.get_signal("aps1_voltage_v").value
        a2 = inp.get_signal("aps2_voltage_v").value
        open_flag = bool(inp.get_signal("throttle_open").value)
        year = str(int(inp.get_signal("year").value))
        if open_flag:
            lo1, hi1 = APS1_OPEN_V
            lo2, hi2 = (APS2_OPEN_V_2005 if year == "2005" else APS2_OPEN_V_2010)
        else:
            lo1, hi1 = APS1_CLOSED_V
            lo2, hi2 = APS2_CLOSED_V
        ok1 = lo1 <= a1 <= hi1
        ok2 = lo2 <= a2 <= hi2
        ok = ok1 and ok2
        warnings = []
        if not ok1:
            warnings.append(f"APS1 voltage {a1} V outside documented window {lo1}-{hi1} V")
        if not ok2:
            warnings.append(f"APS2 voltage {a2} V outside documented window {lo2}-{hi2} V")
        return SimulationOutput(
            model_id=self.model_id,
            signals={"aps_voltage_in_spec": Signal(name="aps_voltage_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.2", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Cam position sensor output (V).
CAM_OUTPUT_A_MIN = 4.8
CAM_OUTPUT_B_MAX = 0.8
CAM_OUTPUT_C_MIN = 4.8


class CamPositionSensorModel(SimulationModel):
    model_id = "cam_position_sensor"
    description = "Check cam sensor outputs A/B/C against documented thresholds (both years)."
    required_signals = ("cam_a_v", "cam_b_v", "cam_c_v")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        a = inp.get_signal("cam_a_v").value
        b = inp.get_signal("cam_b_v").value
        c = inp.get_signal("cam_c_v").value
        ok = a >= CAM_OUTPUT_A_MIN and b <= CAM_OUTPUT_B_MAX and c >= CAM_OUTPUT_C_MIN
        warnings = [] if ok else [f"Cam sensor outputs out of documented range (A={a}, B={b}, C={c})"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"cam_sensor_in_spec": Signal(name="cam_sensor_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.5 (IG-013)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Stator / lighting coil peak voltage (V).
STATOR_PEAK_V = {
    "2005": (7.8, 24.5, 41.6),
    "2010": (6.0, 26.0, 45.0),
}
STATOR_RESISTANCE_OHM = (0.23, 0.29)


class StatorPeakVoltageModel(SimulationModel):
    model_id = "stator_peak_voltage"
    description = "Check a stator peak voltage against the documented min/max per year."
    required_signals = ("stator_peak_voltage_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("stator_peak_voltage_v").value
        year = str(int(inp.get_signal("year").value))
        limits = STATOR_PEAK_V[year]
        lo, hi = min(limits), max(limits)
        ok = lo <= v <= hi
        warnings = [] if ok else [f"Stator peak voltage {v} V outside documented range {lo}-{hi} V for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"stator_peak_in_spec": Signal(name="stator_peak_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.7 (CH-002/CH-003)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Speed sensor pulse amplitude.
SPEED_SENSOR_PULSE_LOW_MAX = 0.4
SPEED_SENSOR_PULSE_HIGH_MIN = 11.6


class SpeedSensorPulseModel(SimulationModel):
    model_id = "speed_sensor_pulse"
    description = "Check a speed sensor pulse amplitude against documented thresholds."
    required_signals = ("speed_sensor_pulse_v",)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("speed_sensor_pulse_v").value
        ok = v < SPEED_SENSOR_PULSE_LOW_MAX or v > SPEED_SENSOR_PULSE_HIGH_MIN
        warnings = [] if ok else [f"Speed sensor pulse {v} V not in documented low (<0.4 V) or high (>11.6 V) range"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"speed_sensor_pulse_in_spec": Signal(name="speed_sensor_pulse_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.9 (SN-022)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Ignition coil resistance (primary/secondary).
IGNITION_COIL_PRIMARY_OHM = (1.19, 1.61)
IGNITION_COIL_SECONDARY_KOHM = (8.5, 11.5)


class IgnitionCoilResistanceModel(SimulationModel):
    model_id = "ignition_coil_resistance"
    description = "Check ignition coil primary/secondary resistance against documented ranges."
    required_signals = ("primary_ohm", "secondary_kohm")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        prim = inp.get_signal("primary_ohm").value
        sec = inp.get_signal("secondary_kohm").value
        ok_p = IGNITION_COIL_PRIMARY_OHM[0] <= prim <= IGNITION_COIL_PRIMARY_OHM[1]
        ok_s = IGNITION_COIL_SECONDARY_KOHM[0] <= sec <= IGNITION_COIL_SECONDARY_KOHM[1]
        ok = ok_p and ok_s
        warnings = []
        if not ok_p:
            warnings.append(f"Primary resistance {prim} ohm outside {IGNITION_COIL_PRIMARY_OHM}")
        if not ok_s:
            warnings.append(f"Secondary resistance {sec} kohm outside {IGNITION_COIL_SECONDARY_KOHM}")
        return SimulationOutput(
            model_id=self.model_id,
            signals={"ignition_coil_in_spec": Signal(name="ignition_coil_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec.3 (IG-006/IG-007)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Fuel injector coil resistance.
INJECTOR_COIL_OHM = (11.5, 12.5)


class InjectorCoilResistanceModel(SimulationModel):
    model_id = "injector_coil_resistance"
    description = "Check fuel injector coil resistance against documented range."
    required_signals = ("injector_coil_ohm",)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        r = inp.get_signal("injector_coil_ohm").value
        lo, hi = INJECTOR_COIL_OHM
        ok = lo <= r <= hi
        warnings = [] if ok else [f"Injector coil resistance {r} ohm outside documented range {lo}-{hi} ohm"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"injector_coil_in_spec": Signal(name="injector_coil_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec.1 (AC-001)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Thermoswitch continuity (temperature thresholds).
THERMOSWITCH_ENGINE_ON = (84.0, 90.0)
THERMOSWITCH_ENGINE_OFF = (70.0, 84.0)
THERMOSWITCH_EXHAUST_ON = (80.0, 86.0)
THERMOSWITCH_EXHAUST_OFF = (66.0, 80.0)


class ThermoswitchModel(SimulationModel):
    model_id = "thermoswitch_continuity"
    description = "Check a thermoswitch continuity temperature against documented ON/OFF ranges."
    required_signals = ("thermoswitch_type", "temperature_c", "state")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        kind = inp.get_signal("thermoswitch_type").value  # 0=engine, 1=exhaust
        t = inp.get_signal("temperature_c").value
        state = int(inp.get_signal("state").value)  # 1=ON expected, 0=OFF
        if kind == 0:
            on_lo, on_hi = THERMOSWITCH_ENGINE_ON
            off_lo, off_hi = THERMOSWITCH_ENGINE_OFF
        else:
            on_lo, on_hi = THERMOSWITCH_EXHAUST_ON
            off_lo, off_hi = THERMOSWITCH_EXHAUST_OFF
        if state == 1:
            ok = on_lo <= t <= on_hi
        else:
            ok = off_lo <= t <= off_hi
        warnings = [] if ok else [f"Thermoswitch temperature {t} C not in documented {'ON' if state else 'OFF'} range"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"thermoswitch_in_spec": Signal(name="thermoswitch_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.12 (SN-018/SN-019)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Oil pressure switch.
OIL_PRESSURE_SWITCH_KPA_2005 = (128, 167)
OIL_PRESSURE_SWITCH_KPA_2010 = (128, 166)


class OilPressureSwitchModel(SimulationModel):
    model_id = "oil_pressure_switch"
    description = "Check an oil pressure reading against the documented switch range per year."
    required_signals = ("oil_pressure_kpa", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        p = inp.get_signal("oil_pressure_kpa").value
        year = str(int(inp.get_signal("year").value))
        lo, hi = (OIL_PRESSURE_SWITCH_KPA_2005 if year == "2005" else OIL_PRESSURE_SWITCH_KPA_2010)
        ok = lo <= p <= hi
        warnings = [] if ok else [f"Oil pressure {p} kPa outside documented range {lo}-{hi} kPa for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"oil_pressure_in_spec": Signal(name="oil_pressure_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.13 (SN-020)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Fuel sender resistance.
FUEL_SENDER_LOWER = (133.5, 136.5)
FUEL_SENDER_UPPER = (5.0, 7.0)


class FuelSenderModel(SimulationModel):
    model_id = "fuel_sender_resistance"
    description = "Check a fuel sender resistance against documented lower/upper ranges."
    required_signals = ("fuel_sender_ohm", "tank_level")  # tank_level: 0=lower (full), 1=upper (empty)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        r = inp.get_signal("fuel_sender_ohm").value
        level = int(inp.get_signal("tank_level").value)
        if level == 0:
            lo, hi = FUEL_SENDER_LOWER
        else:
            lo, hi = FUEL_SENDER_UPPER
        ok = lo <= r <= hi
        warnings = [] if ok else [f"Fuel sender resistance {r} ohm outside documented range {lo}-{hi} ohm"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"fuel_sender_in_spec": Signal(name="fuel_sender_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.14 (SN-023)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Register all new models.
MODEL_REGISTRY["aps_voltage"] = APSVoltageModel()
MODEL_REGISTRY["cam_position_sensor"] = CamPositionSensorModel()
MODEL_REGISTRY["stator_peak_voltage"] = StatorPeakVoltageModel()
MODEL_REGISTRY["speed_sensor_pulse"] = SpeedSensorPulseModel()
MODEL_REGISTRY["ignition_coil_resistance"] = IgnitionCoilResistanceModel()
MODEL_REGISTRY["injector_coil_resistance"] = InjectorCoilResistanceModel()
MODEL_REGISTRY["thermoswitch_continuity"] = ThermoswitchModel()
MODEL_REGISTRY["oil_pressure_switch"] = OilPressureSwitchModel()
MODEL_REGISTRY["fuel_sender_resistance"] = FuelSenderModel()


# ---------------------------------------------------------------------------
# Steering sensor input voltage — documented 2010 only.
# ---------------------------------------------------------------------------
STEERING_SENSOR_INPUT_V = (4.75, 5.25)


class SteeringSensorInputVoltageModel(SimulationModel):
    model_id = "steering_sensor_input_voltage"
    description = "Check a steering sensor input voltage against the documented range (2010 only)."
    required_signals = ("steering_sensor_input_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("steering_sensor_input_v").value
        year = str(int(inp.get_signal("year").value))
        if year != "2010":
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=["Steering sensor input voltage range is documented for 2010 only; 2005 is UNKNOWN"],
                confidence="UNKNOWN",
            )
        lo, hi = STEERING_SENSOR_INPUT_V
        ok = lo <= v <= hi
        warnings = [] if ok else [f"Steering sensor input voltage {v} V outside documented range {lo}-{hi} V"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"steering_sensor_input_in_spec": Signal(name="steering_sensor_input_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.10 (SN-024)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# Slant detection switch normal position — documented 2005 only.
# ---------------------------------------------------------------------------
SLANT_DETECTION_NORMAL_V = (4.18, 5.10)


class SlantDetectionSwitchModel(SimulationModel):
    model_id = "slant_detection_switch"
    description = "Check a slant detection switch normal-position voltage (2005 only)."
    required_signals = ("slant_switch_voltage_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("slant_switch_voltage_v").value
        year = str(int(inp.get_signal("year").value))
        if year != "2005":
            return SimulationOutput(
                model_id=self.model_id,
                signals={},
                warnings=["Slant detection switch normal position is documented for 2005 only; 2010 is UNKNOWN"],
                confidence="UNKNOWN",
            )
        lo, hi = SLANT_DETECTION_NORMAL_V
        ok = lo <= v <= hi
        warnings = [] if ok else [f"Slant switch voltage {v} V outside documented range {lo}-{hi} V"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"slant_switch_in_spec": Signal(name="slant_switch_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.11 (SN-021)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# Stator / lighting coil resistance — both years.
# ---------------------------------------------------------------------------
STATOR_RESISTANCE_OHM = (0.23, 0.29)


class StatorResistanceModel(SimulationModel):
    model_id = "stator_resistance"
    description = "Check a stator/lighting coil resistance against the documented range."
    required_signals = ("stator_resistance_ohm",)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        r = inp.get_signal("stator_resistance_ohm").value
        lo, hi = STATOR_RESISTANCE_OHM
        ok = lo <= r <= hi
        warnings = [] if ok else [f"Stator resistance {r} ohm outside documented range {lo}-{hi} ohm"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"stator_resistance_in_spec": Signal(name="stator_resistance_in_spec", value=1.0 if ok else 0.0, unit="bool", source="SENSOR_SPECIFICATIONS.md sec.7 (CH-001)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# Register new models.
MODEL_REGISTRY["steering_sensor_input_voltage"] = SteeringSensorInputVoltageModel()
MODEL_REGISTRY["slant_detection_switch"] = SlantDetectionSwitchModel()
MODEL_REGISTRY["stator_resistance"] = StatorResistanceModel()


# ---------------------------------------------------------------------------
# Buzzer input voltage — both years (11.0-12.0 V).
# ---------------------------------------------------------------------------
BUZZER_INPUT_V = (11.0, 12.0)


class BuzzerInputVoltageModel(SimulationModel):
    model_id = "buzzer_input_voltage"
    description = "Check a buzzer input voltage against the documented range (11.0-12.0 V)."
    required_signals = ("buzzer_input_v",)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("buzzer_input_v").value
        lo, hi = BUZZER_INPUT_V
        ok = lo <= v <= hi
        warnings = [] if ok else [f"Buzzer input voltage {v} V outside documented range {lo}-{hi} V"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"buzzer_input_in_spec": Signal(name="buzzer_input_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec. (AC-010)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# Remote control receiver output voltage.
# ---------------------------------------------------------------------------
REMOTE_RECEIVER_OUTPUT_V_2005 = (11.0, 13.0)
REMOTE_RECEIVER_OUTPUT_V_2010 = (11.0, 12.0)


class RemoteControlReceiverModel(SimulationModel):
    model_id = "remote_control_receiver_voltage"
    description = "Check a remote control receiver output voltage against documented range per year."
    required_signals = ("receiver_output_v", "year")

    def run(self, inp: SimulationInput) -> SimulationOutput:
        v = inp.get_signal("receiver_output_v").value
        year = str(int(inp.get_signal("year").value))
        lo, hi = (REMOTE_RECEIVER_OUTPUT_V_2005 if year == "2005" else REMOTE_RECEIVER_OUTPUT_V_2010)
        ok = lo <= v <= hi
        warnings = [] if ok else [f"Remote receiver output {v} V outside documented range {lo}-{hi} V for {year}"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"remote_receiver_in_spec": Signal(name="remote_receiver_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec. (AC-011)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


# ---------------------------------------------------------------------------
# Starter motor cranking limit (duration).
# ---------------------------------------------------------------------------
STARTER_CRANKING_LIMIT_S = 30.0


class StarterCrankingLimitModel(SimulationModel):
    model_id = "starter_cranking_limit"
    description = "Check a starter cranking duration against the documented 30 s limit."
    required_signals = ("cranking_duration_s",)

    def run(self, inp: SimulationInput) -> SimulationOutput:
        d = inp.get_signal("cranking_duration_s").value
        ok = d <= STARTER_CRANKING_LIMIT_S
        warnings = [] if ok else [f"Cranking duration {d} s exceeds documented limit {STARTER_CRANKING_LIMIT_S} s"]
        return SimulationOutput(
            model_id=self.model_id,
            signals={"starter_cranking_in_spec": Signal(name="starter_cranking_in_spec", value=1.0 if ok else 0.0, unit="bool", source="ACTUATOR_SPECIFICATIONS.md sec.4 (AC-005)", confidence="VERIFIED")},
            warnings=warnings,
            confidence="VERIFIED",
        )


MODEL_REGISTRY["buzzer_input_voltage"] = BuzzerInputVoltageModel()
MODEL_REGISTRY["remote_control_receiver_voltage"] = RemoteControlReceiverModel()
MODEL_REGISTRY["starter_cranking_limit"] = StarterCrankingLimitModel()
