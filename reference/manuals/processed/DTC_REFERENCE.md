# DTC / Diagnostic Code Reference — VX110 (2005) vs VX1100 (2010)

Sources: 2005 "SELF-DIAGNOSIS" printed 9-10 (PDF 694); 2010 "Diagnostic code table" printed 9-6 (PDF 331) and "Diagnostic code and checking step" printed 9-7…9-11 (PDF 332–336). Symptom-based troubleshooting without codes: 2005 printed 9-6…9-9 (PDF 678–681); 2010 printed 9-12…9-17 (PDF 337–342).

**Confidence key:** `DOCUMENTED`, `VISUALLY_IDENTIFIED`, `INFERRED`, `UNKNOWN`.

## 1. How codes are read

| Item | 2005 | 2010 | Source |
|---|---|---|---|
| Self-diagnosis | engine running, press select button **8 s** → error code on multifunction meter | same | both |
| Codes visible | YDIS recommended when numerous codes present | meter shows only **1 code** at a time; YDIS recommended | 2005: 9-10; 2010: 9-5 |
| YDIS | Yamaha Diagnostic System (Diagnosis, Diagnosis record, Engine monitor, Stationary test, Active test, Data logger) | YDIS Ver **1.30 or 1.32** (Windows 2000/XP/Vista) | 2005: 9-1…9-2; 2010: 9-1…9-3 |
| ETV-specific note | — | "self-diagnosis may be insufficient for ETV system (throttle body, TPS, APS) — use YDIS" | 2010: 9-5 `DOCUMENTED` |
| Data logger | ≥2 items × 78 s | ≤2 items × 78 s | both |
| ECM record data graph | not present | 4 s (2 s before/after malfunction), incl. Target/Reference TPS voltage, ISC target, ETV limit, OTS mode | 2010: 9-3 `DOCUMENTED` |

## 2. Code tables

### 2.1 Common codes (both years, `DOCUMENTED`)

| Code | Symptom / item | 2005 | 2010 |
|---|---|---|---|
| 01 | Normal | ✓ | ✓ |
| 13 | Pulser (pickup) coil malfunction — engine will not start | ✓ | ✓ |
| 15 | Engine temperature sensor malfunction — unstable trolling | ✓ | ✓ |
| 19 | Battery voltage malfunction | ✓ ("Incorrect battery voltage") | ✓ |
| 23 | Intake air temperature sensor malfunction | ✓ | ✓ |
| 24 | Cam position sensor malfunction — engine speed limited | ✓ | ✓ |
| 29 | Intake air pressure sensor malfunction — engine stalls / unstable trolling | ✓ | ✓ |
| 47 | Slant detection switch malfunction | ✓ | ✓ |
| 55 | Steering sensor malfunction | ✓ ("Steering switch malfunction") | ✓ |
| 112–123 | Electronic control throttle system malfunction (2005 range) | ✓ | 2010 lists **112–119, 121, 122, 123** individually |
| 124–128 | Throttle position sensor malfunction | ✓ | ✓ |
| 129 | Electronic control throttle system malfunction | ✓ | ✓ |
| 131–135 | Accelerator position sensor malfunction | ✓ | ✓ |
| 136–139 | Electronic control throttle system malfunction | ✓ | ✓ |
| 141–145 | Electronic control throttle system malfunction | ✓ | ✓ |

### 2.2 Differences (confirmed)

| Code | 2005 | 2010 | Status |
|---|---|---|---|
| **48** | **"Incorrect data transmission"** | **not listed** | `DOCUMENTED` difference |
| **252** | not listed | **Overheat warning** (engine speed limited) | `DOCUMENTED` difference |
| **253** | not listed | **Low oil pressure warning** (engine speed limited) | `DOCUMENTED` difference |
| ETV/TPS/APS ranges | printed as ranges (112–123, 124–128, 131–135, 136–139, 141–145) | printed as explicit code groups (112–119/121–123 ETV; 124–128 TPS; 131–135 APS; 136–139, 141–145 ETV) | presentation + granularity difference |

> Interpretation: the underlying ECU code space appears shared (all2005 codes exist in 2010); 2010 adds warning codes 252/253 and drops 48. Whether code 48 was removed or merely omitted from the table is `UNKNOWN`.

## 3. 2010 checking steps by code (`DOCUMENTED`, printed 9-7…9-11)

| Code(s) | Item | Symptom | Key checking steps (page refs are 2010) |
|---|---|---|---|
| 13 | Pulser coil | engine will not start | pickup peak voltage (7-10); pickup resistance (7-11); continuity of **W/B and B/O** leads |
| 15 | Engine temp sensor | unstable trolling | YDIS engine temp (9-1); input voltage (7-16); **B/Y & B/O** continuity; resistance (7-17) |
| 19 | Battery voltage | unstable trolling | YDIS battery voltage; fuse (7-28); stator peak (7-11); rectifier peak (7-12); battery cables (8-26) |
| 23 | Intake temp sensor | unstable trolling | YDIS intake temp; sensor assy input voltage; **B/Y & B/O** continuity; resistance (7-17) |
| 24 | Cam position sensor | speed limited | input voltage (7-23); continuity of **O, G/O, B/O** leads; output voltage (7-24) |
| 29 | Intake press sensor | stalls / unstable trolling | YDIS intake pressure; input voltage; continuity of **O, P/G, B/O** leads |
| 47 | Slant detection switch | normal operation | YDIS check; input voltage (7-24); **L/B & B/O** continuity; switch continuity (7-24) |
| 55 | Steering sensor | normal operation | YDIS; input voltage (7-25); **O/R, W/L, B/O** continuity |
| 112–114 | ETV | speed limited | TPS output & valve opening via YDIS (7-18); ECM circuit continuity (7-26); ETV relay (7-23); charging system (7-11…7-13); fuse (7-28); battery (3-13); **R & B** power-supply continuity |
| 115–116 | ETV | speed limited | **P, O, P/B, B/O** throttle body leads; TPS output; throttle shaft wear (4-15) |
| 117–119 | ETV | speed limited | throttle body coupler terminals rust/corrosion (4-10); **G and L** leads; ECM circuit |
| 121 | ETV | speed limited | cross-check/replace ECM |
| 122 | ETV | speed limited | cross-check throttle body assy. |
| 123 | ETV | speed limited | ETV relay + ETV fuse; ECM circuit |
| 124,125,127,128 | TPS | speed limited | **P, O, P/B, B/O** leads; ECM circuit |
| 126 | TPS | speed limited | TPS output via YDIS; ECM circuit |
| 129 | ETV | speed limited | TPS output; ETV relay & fuse |
| 131–134 | APS | speed limited | APS output via YDIS (7-20); APS circuit continuity (7-22); APS1/2 resistance (7-21) |
| 135 | APS | speed limited | APS1/2 resistance; APS circuit continuity |
| 136–139 | ETV | speed limited | ECM circuit (7-22); ETV relay; charging system; fuse; battery; **R & B** power leads |
| 141 | ETV | speed limited | ECM circuit; ETV relay & fuse |
| 142 | ETV | speed limited | TPS output; throttle shaft wear |
| 143–144 | ETV | speed limited | ECM circuit; ETV relay; charging system; fuse; battery; **R & B** |
| 145 | ETV | speed limited | ETV relay & fuse; throttle shaft wear |
| 252 | Overheat warning | speed limited | cooling passages (2-18); ECT resistance (7-17); no short **B/Y–B/O**; thermoswitch engine continuity (7-15); no short **P–B** (engine); thermoswitch exhaust (7-16); no short **P–B** (exhaust) |
| 253 | Low oil pressure | speed limited | oil pressure switch continuity (7-14); no short **P/W** lead; oil passages (2-17) |

## 4. 2005 self-diagnosis notes (`DOCUMENTED`, printed 9-10)

- Code table only (no per-code checking-step table in the manual; troubleshooting is via the Trouble Analysis Chart + YDIS).
- Meter procedure identical (select button8 s).
- The 2005 Ch.9 introduces YDIS with Windows 95/98/Me/2000/XP hardware requirements (printed 9-3, PDF 672).

## 5. Symptom-based troubleshooting (no code detected) — both years

2010 (printed 9-12…9-17) restructures this into Symptom 1 / Symptom 2 / Cause tables:

- **Engine does not crank**: security lock (Cruiser/Deluxe), discharged battery, loose terminals, blown fuse, starter relay, start switch, starter circuit, starter motor, stuck piston/crankshaft/impeller; starter runs but no crank → idle gear/starter clutch/Woodruff key.
- **Cranks but won't start**: throttle lever not closed, cable adjustment, APS/TPS/throttle valve, battery, stator, charging circuit, ECM (fuse, main relay, ECM input/continuity, ECM replace), no spark all cylinders (lanyard clip, stop switch, pickup coil + **W/B–B/O** continuity, ignition coil circuit **R/Y, B/R, B/W, B/Y, B/G**, ECM peak), fuel not supplied (leak, fuse, pump filter, pump module **L–B** continuity, fuel pressure, main relay), low compression.
- **Unstable idle / poor acceleration / limited speed**: throttle cable, spark plug, ignition coil circuit, fuel injector (**R/Y, Pu/R, Pu/B, Pu/Y, Pu/G**), injector filter, ECM, compression, valve timing.
- **High idle**: throttle cable.
- **Limited engine speed (warnings)**: overheat → cooling passages; oil warning → oil level/leakage/passage, oil switch + **P/W** short check; APS/TPS.
- **Discharged battery**: battery, terminals, charging circuit, stator, rectifier.
- **Poor performance**: jet pump, water in hull.

2005 equivalent is the matrix **Trouble Analysis Chart** (printed 9-6…9-9, PDF 678–681): rows = check elements by system (fuel, power unit, jet pump, electrical, hull), columns = 15 trouble modes (engine will not start … poor battery charging). Text-only extraction loses the cell marks — the matrix dots are `VISUALLY_IDENTIFIED` only if re-rendered; treat cross-reference cells as `UNKNOWN` unless checked against the page image (PDF 678–681).

## 6. Fail-safe behavior (documented observations)

| Behavior | Evidence | Source |
|---|---|---|
| Engine speed limited under ETV/TPS/APS faults | symptom column for codes 112–145 | 2010: 9-9…9-11 `DOCUMENTED` |
| Engine speed limited on overheat / low oil (252/253) | symptom column | 2010: 9-11…9-12 |
| ECM keeps power ~30 s after stop; codes persist until cleared | "wait longer than 30 seconds" note | 2010: 7-7 `DOCUMENTED` |
| Disconnecting a coupler during testing sets a DTC | explicit warning | 2010: 7-7 `DOCUMENTED` |
| Meter shows only the most recent/one code | explicit note | 2010: 9-5 |
| Detailed limp-home tables, DTC freeze-frame contents, and code-setting thresholds (voltage/duration windows) | **not published** | `UNKNOWN` — ECU internals not documented |
