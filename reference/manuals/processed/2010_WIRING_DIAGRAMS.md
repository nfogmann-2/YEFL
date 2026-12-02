# VX Sport / VX Cruiser / VX Deluxe (2010) — Wiring Diagrams — Structured Extraction

- **Source:** `reference/manuals/vx110_sport_deluxe_cruiser_2010.pdf`
- **How-to sheet:** PDF **344** (printed A-1): composition, legend symbols, color codes.
- **Main diagram sheets:** PDF **347** (VX Sport, printed A-2) and PDF **348** (VX Cruiser + VX Deluxe, printed A-3) — wide fold-out sheets (1587 × 842 pt, page rotation 90°), inserted after the back cover (PDF 346).
- **Legend symbols (A-1), `DOCUMENTED`:** ① Double-color wire · ② No wire connector · → To entry box · ↷ Antenna · ⊗ Nonuse (unused terminal).
- PDF **345** is blank (reverse of A-1).
- **Extraction method:** coordinate-based association of wire-color labels to printed terminal numbers from the PDF vector text layer, plus visual verification of rendered crops (crops marked `MARK-XCONN*` verified the TB connector and ground-joint region).
- **Verification:** 2010 ECM terminal colors cross-checked against the 2005 sheets (10/10 sample pins agree at the documented 1↔L1, 27↔L2, 53↔M offset) and against Ch.7 continuity tables (TPS, APS circuits — exact matches).

Confidence labels: `DOCUMENTED`, `VISUALLY_IDENTIFIED`, `INFERRED`, `UNKNOWN`.

---

## 1. Color codes (2010, printed A-1, `DOCUMENTED`)

| Code | Color | Code | Color |
|---|---|---|---|
| B | Black | L/B | Blue/Black |
| Br | Brown | L/R | Blue/Red |
| G | Green | L/Y | Blue/Yellow |
| Gy | Gray | O | Orange |
| L | Blue | O/R | **Orange/Red (new vs 2005)** |
| O | Orange | O/W | **Orange/White (new vs 2005)** |
| P | Pink | P/B | **Pink/Black (new vs 2005)** |
| R | Red | P/G | Pink/Green |
| W | White | P/R | **Pink/Red (new vs 2005)** |
| Y | Yellow | P/W | Pink/White |
| B/G | Black/Green | Pu/B | Purple/Black |
| B/L | **Black/Blue (new vs 2005)** | Pu/G | Purple/Green |
| B/O | Black/Orange | Pu/R | Purple/Red |
| B/R | Black/Red | Pu/Y | Purple/Yellow |
| B/W | Black/White | R/Y | Red/Yellow |
| B/Y | Black/Yellow | W/B | White/Black |
| G/L | **Green/Blue (new vs 2005)** | W/L | White/Blue |
| G/O | Green/Orange | Y/G | Yellow/Green |
| | | Y/W | Yellow/White |
| | | R/W, W/R, G/B, G/R, G/Y, L/Y | present in 2005 but not listed on 2010 A-1 |

---

## 2. Components on the main diagrams

### 2.1 Both sheets (labels read from diagram, `VISUALLY_IDENTIFIED`)

Battery · Starter motor · Fuse box (30 A, 20 A, 10 A, 10 A, 3 A) · Starter relay · Main and fuel pump relay · ETV relay · Slant detection switch · Ignition coil #1–#4 · Cam position sensor · Sensor assy. (intake air pressure + temperature) · Engine temperature sensor · Thermoswitch (engine) · Thermoswitch (exhaust) · Oil pressure switch · Fuel injector #1–#4 · **Joint coupler 1, 2, 3, 4** · Rectifier regulator · Throttle body assy. · APS · Pickup coil · Stator coil · Buzzer · Fuel pump module (+ fuel sender) · Steering sensor · Speed sensor · **Earth plate** · Left handlebar switch (start/stop/lanyard) · Multifunction meter · **ECM**.

### 2.2 VX Cruiser / VX Deluxe additions (PDF 348)

**Remote control receiver** + antenna + entry-box feed (VX Sport sheet omits these; the Sport sheet instead shows the lanyard/start-switch method of powering the ECM).

---

## 3. ECM pin → wire color (2010, numbered 1–86)

The diagram prints **only wired terminal numbers** on three connector strips along one row (left → right = low → high numbers). Physical grouping `INFERRED` from numbering continuity + 2005 correspondence: **terminals 1–26 = connector L#1, 27–52 = connector L#2, 53–86 = connector M** (34 terminals).

`-` = terminal not labeled with a wire on the diagram (unused / nonuse).

### 3.1 Terminals 1–26 (left strip)

| Pin | Color | Pin | Color |
|---|---|---|---|
| 1 | B/O | 15 | B/Y |
| 2 | B/O | 16 | P/G |
| 3 | – (no color printed) | 17 | W/L |
| 4 | B/O | 18 | – |
| 5 | B/O | 19 | – |
| 6 | B/O | 20 | Y/G |
| 7 | R/Y | 21 | Y |
| 8 | W/B | 22 | – |
| 9 | – | 23 | – |
| 10 | – | 24 | – |
| 11 | – | 25 | O/R |
| 12 | – | 26 | O |
| 13 | – | 27* | R/Y *(cruiser/deluxe sheet only)* |
| 14 | Y | 28* | W *(cruiser/deluxe sheet only)* |

> Terminals 1,2,4,5,6,7,8 appear with B/O wires on a **separate common-bus block** immediately left of the ECM row (verified visually: `MARK-XCONN`, `MARK-XCONN2/3`): all B/O (sensor-ground) wires are tied on a bus that routes through **Joint coupler 4** (pins 1,4,5,8 labeled; other positions ⊗ nonuse). `VISUALLY_IDENTIFIED`.

### 3.2 Terminals 27–52 (middle strip)

| Pin | Color | Pin | Color |
|---|---|---|---|
| 27 | R/Y | 40 | B/O |
| 28 | W *(cruiser only)* | 41 | B/O |
| 29–33 | – | 42 | P |
| 34 | B/R | 43 | P/B |
| 35 | B/W | 44 | O |
| 36 | P/R | 45 | R/Y |
| 37 | P/W | 46 | B |
| 38 | – | 47 | W/B |
| 39 | R/Y | 48 | – |
| | | 49 | O/R |
| | | 50 | O/W |
| | | 51 | – |
| | | 52 | – *(TPS supply per ch.7 table — no color printed)* |

### 3.3 Terminals 53–86 (right strip)

| Pin | Color | Pin | Color |
|---|---|---|---|
| 53–57 | – | 72 | B |
| 58 | Pu/R | 73–76 | – |
| 59 | Pu/B | 77 | B |
| 60 | B/G | 78 | G |
| 61 | B/Y | 79 | P/W |
| 62 | B | 80 | Y/W |
| 63 | – | 81 | L/R |
| 64 | – | 82 | G/L |
| 65,66 | – | 83 | Pu/G |
| 67 | B | 84 | Pu/Y |
| 68 | – | 85 | B/R |
| 69 | B | 86 | B/W |
| 70 | B | | |
| 71 | – | | |

> Wiring differences Sport vs Cruiser/Deluxe sheets: Cruiser/Deluxe additionally wire **27 = R/Y** and **28 = W** (remote-control/entry-box related) and **1 = B/O** is absent on the Sport sheet's left strip. Everything else is identical. `VISUALLY_IDENTIFIED`.

---

## 4. Documented circuit pin associations (Chapter 7 continuity tables, `DOCUMENTED`)

### 4.1 TPS circuit (printed 7-18/7-19)

Throttle body assy. coupler (a) ↔ ECM couplers (b, c):

| TB terminal | Wire color | ECM terminal | Basis |
|---|---|---|---|
| 1 | G | **78** | color match (diagram:78=G) |
| 2 | L | **52** | color match (no color printed at52; ch.7 figure lists41,42,43,44,52,78) |
| 3 | B/O | **41** | color match |
| 4 | P | **42** | color match |
| 5 | O | **44** | color match |
| 6 | P/B | **43** | color match |

`INFERRED` (pairing derived by matching the documented ch.7 color table to diagram-printed colors at the ECM terminals listed in the ch.7 figure; colors themselves are `DOCUMENTED`/`VISUALLY_IDENTIFIED`). The TB connector colors G, L, B/O, P, O, P/B were visually verified on the diagram (`MARK-XCONN3`).

### 4.2 APS circuit (printed 7-20/7-22)

| APS terminal | Wire color | ECM terminal | Basis |
|---|---|---|---|
| 1 | B/R | **34** | color match |
| 2 | O/R | **49** | color match |
| 3 | P/R | **36** | color match |
| 6 | P/W | **37** | color match |
| 7 | B/W | **35** | color match |
| 8 | O/W | **50** | color match |

> ⚠ ch.7's figure lists ECM numbers "34,35,36,37,49,50" next to APS pins "1,2,3,6,7,8"; a purely positional reading would pair them sequentially (35↔APS2, 49↔APS7), which **conflicts** with the wire colors (35=B/W=APS7, 49=O/R=APS2). The color-based pairing above is used because colors are documented on both ends. Flagged as a `MODEL_DIFFERENCES`-style ambiguity — see `ECU_PINOUTS.md` §Ambiguities.

### 4.3 ECM power / ground (printed 7-26)

- ECM input voltage: **terminal 53 ↔ ground = 12 V (battery)** (ch.7 figure shows "53" at the ECM input; `DOCUMENTED`).
- ECM circuit continuity: terminals **62, 46** (and two further terminals rendered in a symbol font — `UNKNOWN` glyph decode; from ch.7 figure "62, 46, 67, 70" visible adjacent) ↔ ground. Terminals 62=B, 46=B per diagram (`VISUALLY_IDENTIFIED`) — both black, consistent with ground/return. `INFERRED` that62/46/67/70 are ECM grounds (all four are B at70=B, 67=B, 62=B, 46=B ✓).

### 4.4 Ignition circuit (printed 7-9/7-10, `DOCUMENTED`)

| Wire | Function |
|---|---|
| R/Y | Ignition coil primary battery feed (coil input =12 V battery) |
| B/R | ECM output, cylinder #1 |
| B/W | ECM output, cylinder #2 |
| B/Y | ECM output, cylinder #3 |
| B/G | ECM output, cylinder #4 |
| W/B ↔ B/O | Pickup coil signal pair |
| G/O ↔ B/O | Cam position sensor output |
| O ↔ B/O | Cam position sensor input supply |

### 4.5 Other documented lead colors (Chapter 7/DTC tables, `DOCUMENTED`)

| Circuit | Leads | Value |
|---|---|---|
| Engine temperature sensor | B/Y ↔ B/O (input), B/Y ↔ B/Y (resistance) | 4.75–5.25 V; 54.2–69.0 kΩ @20 °C; 3.12–3.48 kΩ @100 °C |
| Sensor assy (intake pressure) | O ↔ B/O (input) | 4.75–5.25 V; P/G signal lead (DTC 29 continuity check) |
| Sensor assy (intake temp) | B/Y ↔ B/O (per DTC 23 continuity check) | 5.4–6.6 kΩ @0 °C; 0.29–0.39 kΩ @80 °C |
| Thermoswitch (engine) | P ↔ B | 11.0–12.0 V input; continuity 84–90 °C |
| Thermoswitch (exhaust) | P ↔ B | 11.0–12.0 V input; continuity 80–86 °C |
| Oil pressure switch | P/W ↔ ground | 11.0–12.0 V; continuity 128–166 kPa |
| Slant detection switch | L/B ↔ B/O | 4.75–5.25 V input; continuity when overturned |
| Steering sensor | O/R, W/L, B/O | 4.75–5.25 V input |
| Fuel injector | R/Y (feed) + Pu/R, Pu/B, Pu/Y, Pu/G (cyl #1–#4 control) | 12 V; 11.5–12.5 Ω |
| Fuel pump module | L ↔ B | 12 V |
| Fuel sender | R ↔ B | 133.5–136.5 Ω (lower) / 5.0–7.0 Ω (upper) |
| Multifunction meter | R/Y ↔ B | 12 V |
| Buzzer | L/R ↔ B/L | 11.0–12.0 V |
| Speed sensor | Y ↔ B/Y (signal), supply R/Y & B/Y at3-pin | <400 mV / >11.6 V pulse |
| Left handlebar start switch | R ↔ Br | continuity when pushed, clip installed |
| Left handlebar stop switch | W ↔ B | continuity logic in table (7-29) |
| Remote control receiver | R ↔ B input (12 V); L/Y ↔ ground output | 11.0–12.0 V output |
| Rectifier regulator | R (out) ↔ B (ground) | 13 V @2000/3500 r/min loaded |
| Stator coil | G ↔ G | 0.23–0.29 Ω; peak 6.0/26.0/45.0 V |
| Pickup coil | W/B ↔ B/O (DTC 13) — ch.7 resistance text reads "W–B" (possible typo/ambiguity, flagged `UNKNOWN` detail) | 459–561 Ω @20 °C |
| ETV relay | R/Y and R inputs (12 V); coil1or2–3, switch4–5/6 | — |
| Main & fuel pump relay | R input (12 V); main: 2or3–1, out5–6/7; pump: 6–4, out7–8 | — |
| Starter relay | R input (12 V); coil a–b, switch1–2 | — |

---

## 5. Joint couplers (diagram, `VISUALLY_IDENTIFIED`)

| Coupler | Pins shown | Notes |
|---|---|---|
| Joint coupler 1 | 1–14 (two rows) | 14-pin inline coupler in harness (top area of sheet) |
| Joint coupler 2 | 1–14 | second14-pin coupler |
| Joint coupler 3 | 1–8 (rows "4 8 1 / 1 5" style labels on face) |8-pin, top-right region |
| Joint coupler 4 | 1, 4, 5, 8 labeled; other positions ⊗ nonuse | sits on the B/O ground bus left of ECM |

Exact point-to-point routing of joint couplers 1–3 (which harness sections they join): `UNKNOWN` (requires full wire tracing).

---

## 6. Mermaid — ECM power and grounds (2010)

```mermaid
flowchart LR
    BATT[Battery] --> F30[Fuse 30A]
    F30 --> SR[Starter relay]
    MAIN[Main and fuel pump relay] --> F20[Fuse 20A main side]
    MAIN --> F10A[Fuse 10A relay coil]
    MAIN --> ECM53[ECM terminal 53 - battery input]
    MAIN --> FP[Fuel pump module L feed]
    ETV[ETV relay] --> F10B[Fuse 10A ETV]
    ETV --> TB[Throttle body / ETV circuit]
    ECM_G[ECM terminals 46, 62, 67, 70 - Black wires] --> BUS[Ground bus / Joint coupler 4 / Earth plate]
    BUS -.-> GND[Chassis ground]
```

## 7. Mermaid — throttle (ETV/TPS) circuit

```mermaid
flowchart LR
    ECM -->|G - terminal78| TB1[TPS1]
    ECM -->|L - terminal52| TB2[TPS2 supply/reference]
    ECM -->|B/O - terminal41| TB3[TPS ground]
    TB1 -->|signal| ECM
    TB2 -->|signal| ECM
    ECM -->|P terminal42, O terminal44, P/B terminal43| TB_SIG[TPS signal/return wires]
    ECM -->|B/R34, O/R49, P/R36, P/W37, B/W35, O/W50| APS[APS1/APS2]
    ETVR[ETV relay] -->|powers throttle valve actuator circuit| ECM
```

---

## 8. Ambiguities and limitations (2010 diagrams)

1. **Terminal numbers printed only for wired pins** — unwired terminals (e.g., 29–33, 48, 51, 53–57, 63–66, 68, 71, 73–76) do not appear; their existence between numbered pins is `INFERRED` from the1–86 sequence.
2. **APS sequential-vs-color pairing conflict** (§4.2) — both readings recorded; color-based pairing preferred.
3. **ch.7 "White (W) – Black (B)" pickup resistance text vs DTC "W/B and B/O"** — measurement-point ambiguity, flagged `UNKNOWN`.
4. **ch.7 glyph-font terminal identifiers** (TPS/APS/ECM continuity tables print some terminal numbers in a symbol font that extracts as ¶/l/a/b/…) — resolved where possible by color matching; residual glyphs marked `UNKNOWN`.
5. Joint coupler 1–3 point-to-point routing `UNKNOWN`.
6. Zero-text page 345 is blank — no information loss.
