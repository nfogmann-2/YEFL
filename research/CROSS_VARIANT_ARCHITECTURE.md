# Cross-Variant Architecture (Phase 12)

**Date:** 2026-12-02

## Summary

- Reachable function sets identical (228 functions, both variants).
- Loop counts and addresses identical (72 functions).
- Vector tables identical (94 BRA entries, 78 unique targets).
- Init function structurally identical with shifted calibration addresses (+0x10 in 6BU).
- 187 shared function entries; 140 byte-identical; 47 differing.

## Classification of differences

- 140 bodies: IDENTICAL.
- 47 bodies: instruction/data differences (calibration address shifts, minor changes).
- Init: structurally identical with shifted addresses.
- No unmatched functions identified in shared set.

## Interpretation

6BU appears to be a variant of 6D3 with calibration/data-layout shifts, not a
fundamentally different firmware. Behavioral differences, if any, are in the
47 differing bodies and shifted calibration tables — not yet reconstructed.