# YDS Parameter Catalog (Phase 18)

**Date:** 2026-12-02
**Source:** YDS 1.33 manual, pages 90-91 (Display item selection).

## Data Logger display items (extracted from manual)

- Engine speed
- Accelerator position sensor 1
- Accelerator position sensor 2
- Throttle position sensor 1
- Throttle position sensor 2
- Throttle request
- Intake pressure
- Battery voltage
- Target TPS voltage (*1)
- Ref. TPS voltage (*3)
- Ref. acc. pos. sensor voltage (*4)
- Target TPS voltage for ISC (*2)
- Engine stop mode
- Engine start mode
- Engine stop mode with SW
- Engine stop lanyard switch
- Main relay
- Electronic throttle relay
- Overheat warning
- Low oil pressure
- Engine hours

## Notes

- These are display labels, not necessarily raw ECU variables.
- YDS may calculate Target TPS voltage from multiple raw values.
- No scaling factors, PIDs, or byte offsets recovered (DB format proprietary).
- Confidence: DIRECT_YDS_DATA for labels; firmware correlation: UNKNOWN.

## 6D3/6BU identifiers

- YDS manual identifier: 6D38591AA0 (related to but distinct from firmware 6D38591AB0).
- Relationship: UNKNOWN (not interchangeable).