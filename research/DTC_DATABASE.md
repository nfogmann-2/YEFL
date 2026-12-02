# DTC Database — Yamaha VX (2005 vs 2010)

Source: `reference/manuals/processed/DTC_REFERENCE.md` (2005 printed 9-10 / PDF 694; 2010 printed 9-6…9-11 / PDF 331–336).  
Full per-code checking steps and wire colors are in `DTC_REFERENCE.md`. This file is the structured database view.

## Confidence key

`DOCUMENTED`, `VISUALLY_IDENTIFIED`, `INFERRED`, `UNKNOWN`.

## Common codes (both years)

| Code | Sensor/actuator | Symptom | 2005 | 2010 | Confidence |
| --- | --- | --- | --- | --- | --- |
| 01 | (none) | Normal | yes | yes | DOCUMENTED |
| 13 | Pulser (pickup) coil | engine will not start | yes | yes | DOCUMENTED |
| 15 | Engine temperature sensor (ECT) | unstable trolling | yes | yes | DOCUMENTED |
| 19 | Battery voltage | unstable trolling | yes | yes | DOCUMENTED |
| 23 | Intake air temperature (IAT) sensor | unstable trolling | yes | yes | DOCUMENTED |
| 24 | Cam position sensor | speed limited | yes | yes | DOCUMENTED |
| 29 | Intake air pressure (MAP) sensor | stalls / unstable trolling | yes | yes | DOCUMENTED |
| 47 | Slant detection switch | normal operation | yes | yes | DOCUMENTED |
| 55 | Steering sensor | normal operation | yes | yes | DOCUMENTED |
| 112–123 | Electronic throttle (ETV) | speed limited | yes (range) | 112–119, 121–123 | DOCUMENTED |
| 124–128 | Throttle position sensor (TPS) | speed limited | yes | yes | DOCUMENTED |
| 129 | ETV | speed limited | yes | yes | DOCUMENTED |
| 131–135 | Accelerator position sensor (APS) | speed limited | yes | yes | DOCUMENTED |
| 136–139 | ETV | speed limited | yes | yes | DOCUMENTED |
| 141–145 | ETV | speed limited | yes | yes | DOCUMENTED |

## Codes present in only one year

| Code | Year | Symptom | Status |
| --- | --- | --- | --- |
| 48 | 2005 only | "Incorrect data transmission" | DOCUMENTED difference; whether removed or omitted in 2010 is `UNKNOWN` |
| 252 | 2010 only | Overheat warning (speed limited) | DOCUMENTED |
| 253 | 2010 only | Low oil pressure warning (speed limited) | DOCUMENTED |

## Fail-safe behavior (documented)

- Engine speed limited under ETV/TPS/APS faults (codes 112–145).
- Engine speed limited on overheat / low oil (252/253).
- ECM keeps power ~30 s after stop; codes persist until cleared.
- Disconnecting a coupler during testing sets a DTC.
- Meter shows only one code at a time.
- Detailed limp-home tables, DTC freeze-frame contents, and code-setting thresholds (voltage/duration windows) are **not published** (`UNKNOWN`).

## Firmware correlation

No DTC number has been correlated to a firmware function or address. DTC numbers are not firmware function numbers. All correlations remain `UNKNOWN`. See `research/ECU_SIGNAL_CORRELATION.md` and `research/FIRMWARE_FUNCTION_CANDIDATES.md`.
