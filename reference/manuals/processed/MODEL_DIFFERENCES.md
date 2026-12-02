# Model Differences — 2005 VX110 Manuals vs 2010 VX1100 Manuals

Comparison of `vx110_sport_deluxe_2005.pdf` (F1K-28197-ZH-C1, 1st Edition, January 2005, ©2005 Yamaha Motor Co., Ltd., printed in Japan) and `vx110_sport_deluxe_cruiser_2010.pdf` (F2N-28197-1M-11, LIT-18616-03-22, Yamaha Motor Corporation U.S.A., Jan. 2010, printed in U.S.A.).

**Each difference below is tagged:**
- `CONFIRMED-DIFFERENCE` — both manuals state/read different values.
- `MISSING-INFO` — value absent in one manual; cannot tell if hardware changed.
- `PRESENTATION-DIFFERENCE` — same fact, different formatting/organization.

---

## 1. Documented model variants

| | 2005 | 2010 |
|---|---|---|
| Variants | **VX110 Sport, VX110 Deluxe** | **VX Sport (VX1100, F2N), VX Cruiser (VX1100A, F2N), VX Deluxe (VX1100B, F2N)** |
| Hull code | F1K | F2N |
| Engine/jet code | 6D3 | 6BU/6BU |
| Language | quadri-lingual EN/FR/DE/ES (EN page + F/D/ES page pairs) | English only (U.S. edition) |
| Cruiser | **does not exist** | new variant (3-person, length 3270 mm, dry weight 340 kg) |

`CONFIRMED-DIFFERENCE` (2005: cover, 2-1 / PDF 38; 2010: cover, 2-1 / PDF 38).

## 2. Physical / performance

| Item | 2005 (Sport/Deluxe) | 2010 (Sport/Cruiser/Deluxe) | Tag |
|---|---|---|---|
| Length | 3,220 mm (both) | 3,220 / **3,270** / 3,220 mm | CONFIRMED |
| Height | 1,150 mm | 1,160 mm | CONFIRMED |
| Dry weight | 325 kg (both) | 334 / 340 / 337 kg | CONFIRMED |
| Max output | 81.0 kW (110 PS) @8,000 | full-throttle range 8000 r/min (kW not restated in same form) | PRESENTATION + partial |
| Max fuel consumption | 28.0 L/h | 28.1 L/h | CONFIRMED (minor) |
| Cruising range | 2.1 h | 2.14 h | CONFIRMED (minor) |
| Trolling speed | **1,550–1,750 r/min** | **1,600–1,700 r/min** | CONFIRMED |
| Battery specific gravity | 1.28 | 1.265 @20 °C | CONFIRMED |
| Engine oil SAE grades | 10W-30, 20W-40, 20W-50 | 10W-30, **10W-40**, 20W-40, 20W-50 | CONFIRMED |

## 3. Engine / ignition / fuel

| Item | 2005 | 2010 | Tag |
|---|---|---|---|
| Ignition timing | BTDC 5°–BTDC 35° | max advance **BTDC 32°** | CONFIRMED (different spec form — verify comparability) |
| Firing order | not stated | 1–2–4–3 | MISSING-INFO (2005) |
| Compression pressure | **1,150 kPa (11.5, 164 psi)** @20 °C, WOT, plugs out | **minimum 810 kPa (8.1, 115 psi)** @20 °C, plugs out | CONFIRMED (different test condition/value — treat carefully) |
| Fuel pressure | **320–327 kPa** | **319–340 kPa** | CONFIRMED |
| Throttle body | IM-230/1, ID 6D300 | Mikuni, ID 6D3** | PRESENTATION (2010 omits model no.) |
| Throttle cable install length | not stated | 18.4 ± 1.0 mm | MISSING-INFO (2005) |

## 4. Electrical / ECU

| Item | 2005 | 2010 | Tag |
|---|---|---|---|
| ECM connectors | L(26)+L(26)+M(34) = 86 terminals, per-connector numbering | same physical count, **continuous 1–86 numbering** | PRESENTATION + `INFERRED` same hardware (color-verified) |
| ECM output peak (crank/2000/3500) | 90 / 130 / 140 V | 94 / 120 / 148 V | CONFIRMED |
| Pickup coil peak (crank un/loaded, 2000, 3500) | 8.0 / 6.9 / 19.4 / 25.1 V | 6.0 / 5.0 / 17.0 / 23.0 V | CONFIRMED |
| Stator/lighting peak (crank, 2000, 3500) | 7.8 / 24.5 / 41.6 V | 6.0 / 26.0 / 45.0 V | CONFIRMED |
| Min charging current | 14 A @6000 | not stated | MISSING-INFO (2010) |
| Rectifier test | output only | output + **diode-mode continuity matrix** | MISSING-INFO (2005) |
| TPS 1 closed | 0.45–0.95 V | 0.6–0.9 V | CONFIRMED |
| Throttle angle closed | −1.1–9.4° | 2.0–8.0° | CONFIRMED |
| Throttle angle open | >80° | >70° | CONFIRMED |
| APS 2 open | 3.50–4.50 V | 3.60–4.50 V | CONFIRMED |
| Wire color palette | main-sheet legend lacks B/L, G/L, O/R, O/W, P/B (and P/R on the main sheet; P/R exists in some Ch.7 subsystem legends) | adds B/L, G/L, O/R, O/W, P/B, P/R to the main legend | CONFIRMED (legend lists) |
| ECM pin colors at L1-5/6 | L/B, W | B/O, B/O | CONFIRMED-DIFFERENCE (diagram reading) |
| ECM pin color at L1-25 | O | O/R | CONFIRMED |
| ECM L2-10 / 2005-L2-17 | P / P/W | P/R / P/B (T36/T43) | CONFIRMED |
| ECM L2-23/24 (2010 T49/50) | O, O | O/R, O/W | CONFIRMED |
| ECM M-30 (2010 T82) | G | G/L | CONFIRMED (flag: possible extraction nuance) |
| APS supply wires | plain O (both channels, per diagram) | O/R (APS1), O/W (APS2) | CONFIRMED |
| Slant switch normal state | 4.18–5.10 kΩ resistance | no continuity (open) | CONFIRMED (test framing/behavior) |
| Oil pressure switch continuity | 128–167 kPa | 128–166 kPa | CONFIRMED (minor) |
| Remote control | Deluxe only | Cruiser & Deluxe (not Sport) | CONFIRMED |
| Transmitter battery | procedure only (no part no. in text read) | CR2016 3.0 V | MISSING-INFO (2005) |
| ECM power for diagnostics | start+stop method documented (20107-8; 2005 refs YDIS) | unlock button (Cruiser/Deluxe) or start+stop (Sport) | CONFIRMED procedure difference |

## 5. Diagnostics (DTC)

| Item | 2005 | 2010 | Tag |
|---|---|---|---|
| Code 48 "Incorrect data transmission" | present | absent | CONFIRMED-DIFFERENCE |
| Codes 252 (overheat) / 253 (low oil) | absent | present | CONFIRMED-DIFFERENCE |
| ETV/TPS/APS codes | ranges (112–123, 124–128, 131–135, 136–139, 141–145) | explicit groups incl. 121/122/123 split | PRESENTATION + granularity |
| Per-code checking steps | none (chart + YDIS only) | full table with wire colors & page refs | MISSING-INFO (2005) |
| YDIS version | Win95/98/Me/2000/XP era | Ver 1.30/1.32, Win2000/XP/Vista | CONFIRMED |
| ECM record data graph | absent | present (4 s window, TPS target/reference, ISC, ETV limit) | CONFIRMED |
| Active test description | "operation tests with engine running" | per-cylinder drop test specified | PRESENTATION |

## 6. Manual organization

| 2005 | 2010 |
|---|---|
| Ch.3 "Periodic Inspection and Adjustment" | Ch.3 "Maintenance" |
| Ch.9 "Trouble Analysis" (YDIS intro + matrix chart + self-diagnosis) | Ch.9 "Troubleshooting" (YDIS + per-code steps + symptom tables) |
| Wiring diagram at back of book (2 sheets, multilingual legends) | Appendix A wiring diagram (2 sheets, English only) |
| OTS system has its own section | OTS folded into control system |
| ECM/rectifier in one exploded view | ECM + rectifier expanded view (7-6) |

## 7. Unchanged (confirmed identical)

Spark plug CR9EB & gap; displacement1052 cm³, bore×stroke76×58, compression ratio11.4:1; TCI type; ignition coil primary/secondary resistance (1.19–1.61 Ω / 8.5–11.5 kΩ); pickup resistance459–561 Ω; stator resistance0.23–0.29 Ω; ECT resistance curve; thermoswitch temperatures; fuel sender resistances; injector resistance11.5–12.5 Ω; starter0.8 kW/30 s; fuse ratings; battery12/19; APS output windows (except noted); TPS2 window; cam sensor thresholds; speed sensor pulse spec; YDIS coupler location.

## 8. Do-not-assume warnings

1. Do not assume ECM terminal numbers are interchangeable between years without the offset mapping in `ECU_PINOUTS.md`.
2. Do not assume the compression-pressure figures are comparable (different test statements).
3. 2005 missing values are `MISSING-INFO`, not evidence of hardware identity.
4. 2005 diagrams lack six color codes present in 2010 — a wire that is O in 2005 may be O/R or O/W in 2010 at the corresponding ECM terminal (verified at T25, T49, T50, T36, T43, T82).
5. Multifunction meter Sport vs Deluxe displays differ within each year.
