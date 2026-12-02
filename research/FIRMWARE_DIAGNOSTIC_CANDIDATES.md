# Firmware Diagnostic Candidates

**Date:** 2026-12-02  
**Firmware:** 6D3 `VX1100.MPC` (FW-F1ABD4C9AC6B) and 6BU `Sport.MPC` (FW-5675CD818B25)  
**Confidence:** `UNKNOWN` for all DTC-to-firmware correlations.

## 1. Documented DTCs

See `research/DTC_DATABASE.md` (and `reference/manuals/processed/DTC_REFERENCE.md`) for the full code table. Common codes: 01, 13 (pickup), 15 (ECT), 19 (battery), 23 (IAT), 24 (cam), 29 (MAP), 47 (slant), 55 (steering), 112–145 (ETV/TPS/APS), 252 (overheat, 2010 only), 253 (low oil, 2010 only). 2005-only code 48.

## 2. Candidate diagnostic patterns in firmware

Searched the Ghidra inventories for:
- Threshold comparisons (`CMP`/`CMPI` followed by branches).
- Error counters or timers (increment-and-compare idioms).
- Diagnostic flag manipulation (bit set/clear on byte flags).
- Shared diagnostic routines (functions called from multiple sites).

### Observations

- `0xD9A0` (3186 bytes) contains counters (`0x809184` incremented, compared to 4) and threshold tests — consistent with a persistence/timer idiom, but no DTC number or sensor identity is visible.
- `0x036C` (1252 bytes) performs table lookups with threshold compares (`CMP R0,R3; BNC`) — consistent with limit checking, but no DTC mapping is evident.
- `0x24BC` (762 bytes) sets/clears bit flags on `0x804xxx` bytes — consistent with diagnostic flag manipulation, but which flags correspond to which DTCs is `UNKNOWN`.

## 3. What is NOT established

- No DTC number has been correlated to a firmware function or address.
- DTC numbers are not firmware function numbers.
- No diagnostic threshold (voltage/duration window) is published in the manuals; code-setting thresholds are `UNKNOWN`.
- Limp-home / fail-safe tables and freeze-frame contents are not published.

## 4. Fail-safe behavior (documented only)

From `DTC_REFERENCE.md` §6: engine speed limited under ETV/TPS/APS faults (112–145); speed limited on overheat/low oil (252/253); ECM keeps power ~30 s after stop; codes persist until cleared. These are documented observations, not firmware-verified behavior.

## 5. Conclusion

The firmware contains idioms consistent with diagnostic processing (counters, thresholds, flag manipulation), but **no DTC has been correlated to any function or address**. All correlations remain `UNKNOWN`.
