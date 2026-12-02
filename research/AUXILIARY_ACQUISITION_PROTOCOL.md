# K-TAG Repeat Acquisition Protocol (Phase 9)

**Date:** 2026-12-02

## Purpose

Determine whether regions of the 81,984-byte dumps are stable across reads,
power cycles, and ECU instances. This is required to distinguish stable
ECU-resident data from extraction artifacts or dynamic state.

## Recommended acquisition sets

Set A — Same ECU, repeated reads (unchanged power):
- Read the same ECU twice without power cycling. Preserve both files. Record SHA-256.

Set B — Same ECU, power cycle:
- Read, disconnect power, wait >= 60s, restore power, read again. Preserve both.

Set C — Second physical ECU, same variant:
- Read a different ECU of the same variant using the same K-TAG profile.

Set D — 6BU repeat:
- Repeat sets A/B on the 6BU ECU if available.

## For every acquisition, record

- ECU label/identity, variant, date/time, K-TAG profile, K-Suite version,
  protocol if visible, power-cycled (yes/no), SHA-256, filename.

## Analysis

Use `yefl auxiliary compare-series <files...>` and `yefl auxiliary region-history`.

## Important

No acquisition metadata exists locally. Provenance is UNKNOWN until provided.