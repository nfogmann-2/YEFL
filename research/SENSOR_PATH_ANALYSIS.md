# Sensor Path Analysis (Phase 12)

**Date:** 2026-12-02

## Status

No complete sensor-processing chain has been reconstructed. Candidate paths identified via memory-access patterns and service-manual correlation, but no ADC channel, conversion coefficient, or sensor unit is confirmed.

## Approach

- 149 functions classified as hardware_access_heavy (>=5 refs to 0x80xxxx).
- Top candidates: 0x24BC (flag init), 0x36C (calibration table), 0xD9A0 (largest function, 0x8091xx/0x8095xx).
- Service manuals document TPS, engine speed, temperature, pressure, voltage inputs but do not publish MCU register mappings.

## Missing links

- No function has been mapped to a specific sensor.
- No ADC acquisition routine identified.
- No conversion coefficient confirmed.

## Confidence

All sensor-related findings: UNKNOWN. Wiring evidence (manuals) is separate from firmware evidence.