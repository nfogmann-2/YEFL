# Phase 10 — Deep Reverse Engineering Findings

**Date:** 2026-12-02

## Function classification (6D3)

- Total: 657 functions.
- hardware_access_heavy: 149 (>=5 memory refs to 0x80xxxx).
- widely_called: 26 (>=10 incoming refs).
- startup_related: 3 (0x2D4, 0x2F0, 0x36C).
- startup: 1 (0x200).
- unknown: 478.

## Init function (0xD3A4 / 0xD750)

Structurally identical between 6D3 and 6BU with shifted calibration addresses
(0x809744->0x809754, etc.). Calls: 0x308, 0x1074/0x18B0, 0xB8D0/0xB9CC,
0xC2F0, 0x103F0, 0x18B0, 0xD524. Accesses calibration data at 0x80974x.

Appears to perform a calibration/counter update: reads a halfword, masks,
subtracts, conditionally stores, increments a counter (0x80974C), calls
subroutines. Exact semantic purpose is CANDIDATE; not confirmed.

## Cross-variant

- 187 shared function entries, 140 byte-identical bodies, 47 differing.
- Shared boot/vector prefix through 0x22D; first diff at 0x22E.
- Init addresses differ (0xD3A4 vs 0xD750) but bodies are structurally
  identical with shifted calibration addresses.

## Native execution

- Startup executes 6 instructions then stops at 0x800004 (STRICT_STOP).
- Init not reachable under strict policy. Reachable only via experimental
  policy (return_zero/return_configured), which is not verified execution.

## Remaining unknowns

- Exact MCU part number.
- Complete memory map.
- Semantic purpose of 0x800004 and other candidate MMIO addresses.
- Main control loop entry and periodic task structure.
- Sensor processing and control output logic (not yet traced).