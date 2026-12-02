# ECU (ECM) Pinouts — VX110 (2005) vs VX1100 (2010)

Consolidated ECM connector reference for the YEFL primary model. Full per-diagram evidence lives in `2005_WIRING_DIAGRAMS.md` and `2010_WIRING_DIAGRAMS.md`; this file is the unified lookup.

- ECM part context: both manuals call it **ECM (Electronic Control Module)**; 2005 Ch.7 removal at printed 7-7 (PDF 472-474), 2010 Ch.7 removal at printed 7-6 (PDF 251). Mounting torque: ECM nut 4 N·m (2010 printed 2-14, `DOCUMENTED`).
- The 2010 manual's Ch.7 uses the designations **ECM couplers a, b, c** (three couplers).
- **Total terminals: 86 on both years** (2005: L(26) + L(26) + M(34); 2010: numbered 1–86 across three strips).

## 1. Connector correspondence (confirmed by color matching)

| 2005 connector | Terminals | 2010 numbering | Evidence |
|---|---|---|---|
| ECM L (first strip) | 1–26 | **1–26** | colors match at pins 7,8,14–17,20,21,25,26 (10/10 verified) |
| ECM L (second strip) | 1–26 | **27–52** (2010 = 2005 + 26) | colors match at 8 pins (e.g., 2005 L2-8 B/R = 2010-34 B/R) |
| ECM M | 1–34 | **53–86** (2010 = 2005 + 52) | colors match at 10/10 sample pins (86↔M34 B/W, 85↔M33 B/R, …) |

`INFERRED` (high confidence): the physical ECM connectors are unchanged between 2005 and 2010; only the printed numbering scheme changed (continuous1–86 in 2010 vs per-connector restart in 2005).

## 2. Unified pin table — terminals 1–26 (2005 L#1 / 2010 T1–26)

| Pin | 2005 color | 2010 color | Same? | Notes |
|---|---|---|---|---|
| 1 | – | B/O | 2010 only | 2010: ground-bus block (B/O) |
| 2 | – | B/O | 2010 only | |
| 3 | G/O | – (no color printed) | ? | 2005: G/O wire present; 2010 diagram doesn't label — `UNKNOWN` whether changed |
| 4 | – | B/O | 2010 only | |
| 5 | L/B | B/O | **DIFFERENT** | slant-detection related lead in 2005 (L/B); 2010 shows B/O at5 — flag: possible re-purposing OR diagram-labeling difference |
| 6 | W | B/O | **DIFFERENT** | same flag as pin5 |
| 7 | R/Y | R/Y | ✓ | |
| 8 | W/B | W/B | ✓ | |
| 9–13 | – | – | ✓ | unused |
| 14 | Y | Y | ✓ | |
| 15 | B/Y (Sport) / R/Y (Deluxe) | B/Y | Deluxe differs | |
| 16 | P/G | P/G | ✓ | |
| 17 | W/L | W/L | ✓ | |
| 18,19 | – | – | ✓ | |
| 20 | Y/G | Y/G | ✓ | |
| 21 | Y | Y | ✓ | |
| 22 | – | – | ✓ | |
| 23 | B/Y (Sport) / R/Y (Deluxe) | – | flag | 2010 prints no color at23 |
| 24 | – | – | ✓ | |
| 25 | O | O/R | **color change** | O (2005) → O/R (2010) |
| 26 | O | O | ✓ | |

> ⚠ Pins 5/6 discrepancy: on the 2005 sheet, L/B and W are documented at5/6 (L/B is the slant-switch lead color documented in Ch.7). On the 2010 sheet these positions carry B/O. Treat as `VISUALLY_IDENTIFIED` per year — do NOT assume interchangeability without tracing.

## 3. Unified pin table — terminals 27–52 (2005 L#2 / 2010 T27–52)

| Pin (2010) | 2005 L#2 pin | 2005 color | 2010 color | Same? |
|---|---|---|---|---|
| 27 | 1 | R/Y | R/Y | ✓ (cruiser/deluxe only on2010 sheet) |
| 28 | 2 | – (Deluxe: W) | W (cruiser only) | Deluxe↔cruiser correspondence |
| 34 | 8 | B/R | B/R | ✓ ignition cylinder #1 |
| 35 | 9 | B/W | B/W | ✓ ignition cylinder #2 — **APS7 also B/W** |
| 36 | 10 | P | P/R | **color change** P → P/R |
| 37 | 11 | P/W | P/W | ✓ |
| 39 | 13 | R/Y | R/Y | ✓ |
| 40 | 14 | B/O | B/O | ✓ |
| 41 | 15 | B/O | B/O | ✓ TPS ground |
| 42 | 16 | P | P | ✓ TPS |
| 43 | 17 | P/W | P/B | **color change** P/W → P/B |
| 44 | 18 | O | O | ✓ TPS |
| 45 | 19 | R/Y | R/Y | ✓ |
| 46 | 20 | B | B | ✓ (ground candidate) |
| 47 | 21 | W/B | W/B | ✓ |
| 49 | 23 | O | O/R | **color change** O → O/R (APS2 supply) |
| 50 | 24 | O | O/W | **color change** O → O/W (APS8 supply) |
| 52 | 26 | L | – (no color printed) | 2005 L = TPS supply lead |

Unused both years: 29–33, 38, 48, 51 (2005 L#2 pins 2–7,12,22,25 → not labeled).

## 4. Unified pin table — terminals 53–86 (2005 M / 2010 T53–86)

| Pin (2010) | 2005 M pin | Color (both years unless noted) | Function (where documented) |
|---|---|---|---|
| 53 | 1 | – (2010 documents **ECM input = 12 V at terminal53**, ch.7 `DOCUMENTED`) | ECM battery power input |
| 58 | 6 | Pu/R | injector #1 control |
| 59 | 7 | Pu/B | injector #2 control |
| 60 | 8 | B/G | ignition cylinder #4 |
| 61 | 9 | B/Y | ignition cylinder #3 |
| 62 | 10 | B | ground candidate (ch.7 continuity figure) |
| 64 | 12 | P | |
| 67 | 15 | B | ground candidate |
| 69 | 17 | B | |
| 70 | 18 | B | ground candidate |
| 72 | 20 | W | |
| 77 | 25 | B | |
| 78 | 26 | G | TPS1 supply (ch.7 table) |
| 79 | 27 | P/W | |
| 80 | 28 | Y/W | |
| 81 | 29 | L/R | |
| 82 | 30 | G (2005) / G/L (2010) | **color change** G → G/L — flag: possible2005 extraction nuance (`VISUALLY_IDENTIFIED` both) |
| 83 | 31 | Pu/G | injector #4 control |
| 84 | 32 | Pu/Y | injector #3 control |
| 85 | 33 | B/R | ignition cylinder #1 |
| 86 | 34 | B/W | ignition cylinder #2 |

Unused both years: 53–57 (except 53 = power per ch.7), 63, 65, 66, 68, 71, 73–76.

## 5. Documented diagnostic access points

| Item | Detail | Source |
|---|---|---|
| YDIS communication | 3-pin communication coupler near meter; cable part YDIS(KIT) 60V-85300-04, CD-ROM Ver1.30 (60V-WS853-04) / Ver1.32 (60V-WS853-05) | 2010 printed 7-7, 9-1 `DOCUMENTED` |
| 2005 YDIS | communication cable + adapter; Windows 95/98/Me/2000/XP era | 2005 printed 9-1…9-5 `DOCUMENTED` |
| ECM power-up for bench checks | Cruiser/Deluxe: push transmitter unlock (powers ECM ~30 s; fuel pump 3 s); Sport: clip lanyard + press start & stop together | 2010 printed 7-7/7-8 `DOCUMENTED` |
| ECM stays powered | ~30 s after engine stop (wait >30 s before restart to clear codes) | 2010 printed 7-7 `DOCUMENTED` |
| Peak-voltage tools | YU-39991 peak volt adapter, 90890-03172 adapter B, YB-06867/06877/06870/06848 test harnesses | both manuals `DOCUMENTED` |

## 6. Ambiguities

1. **APS sequential pairing conflict** — see `2010_WIRING_DIAGRAMS.md` §4.2.
2. **Symbol-font terminal glyphs** in 2010 ch.7 continuity tables (TPS/APS/ECM) — partially decoded by color matching; residual `UNKNOWN`.
3. Terminal 3 (2005 G/O vs 2010 unlabeled) — `UNKNOWN` whether wiring changed.
4. Pins 5/6 L/B,W (2005) vs B/O (2010) — `VISUALLY_IDENTIFIED` difference; root cause `UNKNOWN`.
5. Neither manual publishes an official pin-function table; all function attributions above are `DOCUMENTED` only where a Ch.7/DTC text states the wire's role, otherwise `VISUALLY_IDENTIFIED` (color only).
