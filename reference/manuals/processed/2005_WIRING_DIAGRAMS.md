# VX110 Sport / VX110 Deluxe (2005) — Wiring Diagrams — Structured Extraction

- **Source:** `reference/manuals/vx110_sport_deluxe_2005.pdf`
- **Primary diagram sheets:** PDF page **703** (VX110 Sport) and PDF page **704** (VX110 Deluxe) — wide fold-out sheets (1077 × 842 pt), inserted after the back cover (PDF 702).
- **Legend sheets:** PDF **697** (English, VX110 Sport), **698** (F/D/ES, Sport), **699** (English, VX110 Deluxe), **700** (F/D/ES, Deluxe). PDF **696** and **701** are blank (reverse sides of the fold-out).
- **Subsystem wiring diagrams inside Chapter 7:** ignition (PDF 482/484), fuel control (520/522), starting (528/530), charging (544), off-throttle steering (548/550), indication (554/556), remote control (574). Each appears twice: first page = diagram with component list, second page = same diagram with color-code legend.
- **Extraction method:** coordinate-based association of wire-color labels to connector pin numbers from the PDF vector text layer (per-character bounding boxes), plus visual verification of rendered crops.
- **Verification status:** VX110 Sport ECM connector strips visually verified (overlay test `MARK-ASSIGN-L1`: every label→pin line landed on the correct pin). Cross-checked against the 2010 manual (see `ECU_PINOUTS.md`): 10/10 sample pins agree at the documented offset.

Confidence labels used below: `DOCUMENTED` (stated in manual text), `VISUALLY_IDENTIFIED` (read from diagram), `INFERRED` (derived), `UNKNOWN`.

---

## 1. Component legend (main fold-out diagrams)

### 1.1 VX110 Sport (PDF 697 legend, diagram PDF 703)

Circled numbers on the diagram map to this legend (note: legend keys are `1–9, 0, A–Y`; the diagram prints them as circled numerals 1–35, where `0`→10, `A`→11 … `Y`→35):

| Diagram callout | Legend key | Component |
|---|---|---|
| ① | 1 | Battery |
| ② | 2 | Starter motor |
| ③ | 3 | Fuse (30 A) |
| ④ | 4 | Fuse (20 A) |
| ⑤ | 5 | Fuse (3 A) |
| ⑥ | 6 | Fuse (10 A) |
| ⑦ | 7 | Fuse (10 A) |
| ⑧ | 8 | Starter relay |
| ⑨ | 9 | Main and fuel pump relay |
| ⑩ | 0 | Electronic control throttle valve (ETV) relay |
| ⑪ | A | Slant detection switch |
| ⑫ ×4 | B | Ignition coil (4) |
| ⑬ ×4 | C | Spark plug (4) |
| ⑭ | D | Cam position sensor |
| ⑮ | E | Sensor assembly (intake air pressure + intake air temperature) |
| ⑯ | F | Engine temperature sensor |
| ⑰ | G | Thermoswitch (engine) |
| ⑱ | H | Thermoswitch (exhaust) |
| ⑲ | I | Oil pressure switch |
| ⑳ ×4 | J | Fuel injector (4) |
| ㉑ | K | **ECM** |
| ㉒ | L | Rectifier/regulator |
| ㉓ | M | Throttle body assembly |
| ㉔ | N | Accelerator position sensor (APS) |
| ㉕ | O | Pickup coil |
| ㉖ | P | Lighting coil |
| ㉗ | Q | Buzzer |
| ㉘ | R | Electric fuel pump |
| ㉙ | S | Steering sensor |
| ㉚ | T | Fuel sender |
| ㉛ | U | Speed sensor |
| ㉜ | V | Multifunction meter |
| ㉝ | W | Start switch |
| ㉞ | X | Engine stop switch |
| ㉟ | Y | Engine shut-off switch |
| — | → | To tachometer |

### 1.2 VX110 Deluxe (PDF 699 legend, diagram PDF 704)

Same as Sport **plus** Deluxe-only equipment (legend re-lettered):

| Legend key | Component |
|---|---|
| K | **Remote control unit** (Deluxe only) |
| L | **Antenna** (Deluxe only) |
| M | **ECM** (note: Deluxe legend shifts ECM to M) |
| N | Rectifier/regulator |
| O | Throttle body assembly |
| P | Accelerator position sensor |
| Q | Pickup coil |
| R | Lighting coil |
| S | Buzzer |
| T | Electric fuel pump |
| U | Steering sensor |
| V | Fuel sender |
| W | Speed sensor |
| X | Multifunction meter |
| Y | Start switch |
| Z | Engine stop switch |
| [ | Engine shut-off switch |
| → | To entry box; → To tachometer |

> `INFERRED`: On the Deluxe sheet the circled numbers 1–35 follow the Deluxe legend lettering (ECM = ⑬). Treat legend keys per-sheet; do not mix Sport and Deluxe lettering.

---

## 2. Color codes (2005 main diagrams)

From PDF 697 (Sport) / 699 (Deluxe), `DOCUMENTED`:

| Code | Color | Code | Color |
|---|---|---|---|
| B | Black | Pu/B | Purple/Black |
| Br | Brown | Pu/G | Purple/Green |
| G | Green | Pu/R | Purple/Red |
| Gy | Gray | Pu/Y | Purple/Yellow |
| L | Blue | R/W | Red/White |
| O | Orange | R/Y | Red/Yellow |
| P | Pink | W/B | White/Black |
| R | Red | W/L | White/Blue |
| W | White | W/R | White/Red |
| Y | Yellow | Y/G | Yellow/Green |
| B/G | Black/Green | Y/W | Yellow/White |
| B/O | Black/Orange | L/B | Blue/Black *(Deluxe legend; also used on Sport sheet)* |
| B/R | Black/Red | L/R | Blue/Red |
| B/W | Black/White | L/Y | Blue/Yellow *(Deluxe legend)* |
| B/Y | Black/Yellow | P/G | Pink/Green |
| G/B | Green/Black | P/W | Pink/White |
| G/O | Green/Orange | P/R | Pink/Red *(appears only in Ch.7 subsystem diagrams, not main sheet)* |
| G/R | Green/Red | — | — |
| G/Y | Green/Yellow | — | — |

**Colors NOT used in the 2005 main fold-out sheets** (present only in the 2010 manual): `B/L, G/L, O/R, O/W, P/B`. (`P/R` does not appear in the main sheet legend but is used in some 2005 Ch.7 subsystem diagram legends, e.g. ignition/fuel control.) This matters when comparing years — see `MODEL_DIFFERENCES.md`.

---

## 3. ECM connector pin → wire color (main fold-out sheets)

The ECM (callout ㉑ Sport / ⑬ Deluxe) connects through **three connectors** on the diagram:

| Connector (diagram letter) | Terminals | Notes |
|---|---|---|
| **L** (first) | 1–26 | left ECM strip |
| **L** (second) | 1–26 | middle ECM strip |
| **M** | 1–34 | right ECM strip |
| Total | **86 terminals** | matches the 2010 manual's 1–86 numbering |

Additional component-side connector strips on the sheet (lettered in the connector chart at the bottom of the sheet — letters are vector-outlined, identified by position/component context, `INFERRED` where noted):

| Strip (PDF coords, y≈585) | Pins | Context / connected component | Confidence |
|---|---|---|---|
| x216–224 | 1–3 | Lighting coil ㉖ (A connector) | VISUALLY_IDENTIFIED |
| x240–248 | 1,3,2 | Pickup coil ㉕ (B connector) | VISUALLY_IDENTIFIED |
| x270–303 | 1–8 | APS ㉔ (S connector, 8-pin) | VISUALLY_IDENTIFIED |
| x321–348 | 3,4,5,6 | Throttle body ㉓ (T connector, 6-pin) | VISUALLY_IDENTIFIED |
| x418–470 | 1–14 | N connector (14-pin) — feeds component ㉒ region | VISUALLY_IDENTIFIED |
| x505–525 | 1–6 | U connector (6-pin) → Rectifier/regulator ㉒ | VISUALLY_IDENTIFIED |
| x554–654 | 1–26 | **ECM L #1** | VISUALLY_IDENTIFIED (verified) |
| x672–772 | 1–26 | **ECM L #2** | VISUALLY_IDENTIFIED (verified) |
| x788–920 | 1–34 | **ECM M** | VISUALLY_IDENTIFIED (verified) |

### 3.1 VX110 Sport — ECM L #1 (26 pins)

`-` = no wire label at that terminal on the diagram (unused / not labeled).

| Pin | Color | Pin | Color | Pin | Color |
|---|---|---|---|---|---|
| 1 | – | 10 | – | 19 | – |
| 2 | – | 11 | – | 20 | Y/G |
| 3 | G/O | 12 | – | 21 | Y |
| 4 | – | 13 | – | 22 | – |
| 5 | L/B | 14 | Y | 23 | B/Y |
| 6 | W | 15 | B/Y | 24 | – |
| 7 | R/Y | 16 | P/G | 25 | O |
| 8 | W/B | 17 | W/L | 26 | O |
| 9 | – | 18 | – | | |

### 3.2 VX110 Sport — ECM L #2 (26 pins)

| Pin | Color | Pin | Color | Pin | Color |
|---|---|---|---|---|---|
| 1 | R/Y | 10 | P | 19 | R/Y |
| 2 | – | 11 | P/W | 20 | B |
| 3 | – | 12 | – | 21 | W/B |
| 4 | – | 13 | R/Y | 22 | – |
| 5 | – | 14 | B/O | 23 | O |
| 6 | – | 15 | B/O | 24 | O |
| 7 | – | 16 | P | 25 | – |
| 8 | B/R | 17 | P/W | 26 | L |
| 9 | B/W | 18 | O | | |

### 3.3 VX110 Sport — ECM M (34 pins)

| Pin | Color | Pin | Color | Pin | Color |
|---|---|---|---|---|---|
| 1–5 | – | 13 | – | 25 | B |
| 6 | Pu/R | 14 | – | 26 | G |
| 7 | Pu/B | 15 | B | 27 | P/W |
| 8 | B/G | 16 | – | 28 | Y/W |
| 9 | B/Y | 17 | B | 29 | L/R |
| 10 | B | 18 | B | 30 | G |
| 11 | – | 19 | – | 31 | Pu/G |
| 12 | P | 20 | W | 32 | Pu/Y |
| | | 21–24 | – | 33 | B/R |
| | | | | 34 | B/W |

### 3.4 VX110 Deluxe — differences from Sport (same sheets' structure)

Deluxe ECM tables are identical to Sport **except**:

| Location | VX110 Sport | VX110 Deluxe |
|---|---|---|
| ECM L #1 pin 15 | B/Y | **R/Y** |
| ECM L #1 pin 23 | B/Y | **R/Y** |
| ECM L #2 pin 2 | – | **W** |
| (component strip x183–198) | pin 8 = R, pins 1,7 = – | pins 5,6 = R, pin 1 = – |
| (component strip x244–260) | pin 4 = B | pin 4 = **L** |
| (component strip x651–662) | pin 1 = B/Y | pin 1 = **R/Y** |

> These Deluxe deltas are `VISUALLY_IDENTIFIED` from coordinate extraction of PDF 704; the Deluxe sheet additionally wires the remote-control unit/antenna (legend K/L) and the entry-box feed.

### 3.5 Component-side connector colors (verified subset)

From the same sheets (all `VISUALLY_IDENTIFIED`, cross-checked against Ch.7 test procedures where available):

| Component | Connector pins → colors (2005) | Corroboration |
|---|---|---|
| Ignition coil #1 | 1 = R/Y (battery feed), 2 = B/R (ECM) | Ch.7 "ECM output peak voltage" lists B/R, B/W, B/Y, B/G ↔ R/Y — `DOCUMENTED` |
| Ignition coil #2 | 1 = R/Y, 2 = B/W | `DOCUMENTED` (same table) |
| Ignition coil #3 | 1 = R/Y, 2 = B/Y | `DOCUMENTED` |
| Ignition coil #4 | 1 = R/Y, 2 = B/G | `DOCUMENTED` |
| Fuel injector #1 | 1 = R/Y, 2 = Pu/R | diagram |
| Fuel injector #2 | 1 = R/Y, 2 = Pu/B | diagram |
| Fuel injector #3 | 1 = R/Y, 2 = Pu/Y | diagram |
| Fuel injector #4 | 1 = R/Y, 2 = Pu/G | diagram |
| Cam position sensor (3-pin) | 1 = B/Y?, 2 = ?, 3 = ? — output measured **G/O ↔ B/O** | Ch.7 `DOCUMENTED`: G/O–B/O output; input supply per 2010 manual = O–B/O |
| Pickup coil | measured **W/B ↔ B/O**; resistance 459–561 Ω | Ch.7 `DOCUMENTED` |
| Lighting coil | measured **G ↔ G**; resistance 0.23–0.29 Ω | Ch.7 `DOCUMENTED` |
| Rectifier/regulator (U, 6-pin) | 1 = R (+), 3 = B, 4/5/6 = G (lighting coil in) | diagram + Ch.7 R–B output check `DOCUMENTED` |
| Slant detection switch | **L/B ↔ B/O**, 4.18–5.10 kΩ normal | Ch.7 `DOCUMENTED` |
| Engine temperature sensor | **B/Y ↔ B/Y** resistance check | Ch.7 `DOCUMENTED` |
| Thermoswitch (engine) | connector color **blue** | Ch.7 `DOCUMENTED` |
| Thermoswitch (exhaust) | connector color **black** | Ch.7 `DOCUMENTED` |
| Engine stop switch | black coupler, **W ↔ B** continuity | Ch.7 `DOCUMENTED` |
| Start switch | natural-color coupler, **R ↔ Br** continuity | Ch.7 `DOCUMENTED` |
| Buzzer | 1 = R (+12 V), 2 = B | Ch.7 `DOCUMENTED` |
| Fuel sender | float A = 133.5–136.5 Ω, B = 5–7 Ω | Ch.7 `DOCUMENTED` |
| Speed sensor | supply R/Y–B/Y (via meter), signal **B/Y ↔ Y**, 2 pulses/rev, <400 mV / >11.6 V | Ch.7 `DOCUMENTED` |
| Remote control unit output | **L/Y ↔ ground**, 11–13 V when unlock pressed | Ch.7 `DOCUMENTED` |

---

## 4. Subsystem wiring diagrams (Chapter 7)

Each subsystem diagram repeats a subset of the harness. Component lists below are transcribed from the diagram legend blocks (`VISUALLY_IDENTIFIED` via text layer).

### 4.1 Ignition system — PDF 482 (diagram), 484 (with color legend); printed 7-12/7-13

Components: 1 Battery · 2 Fuse (30 A) · 3 Fuse (20 A) · 4 Fuse (3 A) · 5 Fuse (10 A) · 6 Fuse (10 A) · 7 Starter relay · 8 Main and fuel pump relay · 9 ETV relay · 0 Slant detection switch · A Ignition coil · B Spark plug · C Cam position sensor · D Engine temperature sensor · E Thermoswitch (engine) · F Thermoswitch (exhaust) · G Oil pressure switch · H Remote control unit (Deluxe only) · I Antenna (Deluxe only) · J ECM · K Rectifier/regulator · L Throttle body assembly · M APS · N Pickup coil · O Lighting coil · P Start switch · Q Engine stop switch · R Engine shut-off switch.

Color legend on this diagram (subset actually used): B, Br, G, L, O, P, R, W, Y, B/G, B/O, B/R, B/W, B/Y, G/O, L/B, L/R, P/R, P/W, R/Y, W/B, Y/G, Y/W.

### 4.2 Fuel control system — PDF 520/522; printed 7-31/7-32

Components: 1 Battery · 2 Fuse (30 A) · 3 Fuse (20 A) · 4 Fuse (10 A) · 5 Fuse (10 A) · 6 Starter relay · 7 Main and fuel pump relay · 8 ETV relay · 9 Slant detection switch · 0 Sensor assembly (intake air pressure/temperature) · A Engine temperature sensor · B Thermoswitch (engine) · C Thermoswitch (exhaust) · D Oil pressure switch · E Fuel injector · F ECM · G Throttle body assembly · H APS · I Electric fuel pump · J Fuel sender · K Multifunction meter.

### 4.3 Starting system — PDF 528/530; printed 7-35/7-36

Components: 1 Battery · 2 Starter motor · 3 Fuse (30 A) · 4 Fuse (20 A) · 5 Fuse (3 A) · 6 Fuse (10 A) · 7 Fuse (10 A) · 8 Starter relay · 9 Main and fuel pump relay · 0 ETV relay · A Cam position sensor · B Remote control unit · C Antenna · D ECM · E Throttle body assembly · F APS · G Electric fuel pump · H Start switch · I Engine stop switch · J Engine shut-off switch.

Fuse allocation (`DOCUMENTED`, printed 7-37): 3 A = remote control unit (Deluxe only); 10 A = main and fuel pump relay + ETV relay; 20 A = main and fuel pump relay (main side); 30 A = main relay.

### 4.4 Charging system — PDF 544; printed 7-43

Components: 1 Battery · 2 Fuse (30 A) · 3 Fuse (20 A) · 4 Rectifier/regulator · 5 Lighting coil. Wires: lighting coil **G–G** to rectifier; rectifier output **R** (battery +) and **B** (ground).

### 4.5 Off-throttle steering (OTS) system — PDF 548/550; printed 7-45/7-46

Components: 1 Battery · 2 Starter motor · 3 Fuse (30 A) · 4 Fuse (20 A) · 5 Fuse (10 A) · 6 Fuse (10 A) · 7 Starter relay · 8 Main and fuel pump relay · 9 ETV relay · 0 Fuel injector · A ECM · B Throttle body assembly · C APS · D Pickup coil · E Steering sensor. Steering-sensor related colors visible: **W/L** and **O/W?** (2010 manual documents steering sensor leads as O/R, W/L, B/O — `UNKNOWN` for 2005 exact leads; mark UNKNOWN).

### 4.6 Indication system — PDF 554/556; printed 7-48/7-49

Components: 1 Battery · 2 Fuse (30 A) · 3 Fuse (20 A) · 4 Fuse (3 A) · 5 Fuse (10 A) · 6 Fuse (10 A) · 7 Starter relay · 8 Main and fuel pump relay · 9 ETV relay · 0 Ignition coil · A Spark plug · B Cam position sensor · C Engine temperature sensor · D Thermoswitch (engine) · E Thermoswitch (exhaust) · F Oil pressure switch · G Fuel injector · H Remote control unit (Deluxe) · I ECM · J Pickup coil · K Buzzer · L Fuel sender · M Speed sensor · N Multifunction meter.

Multifunction meter display wiring (printed 7-52 Sport / 7-53 Deluxe): Sport meter connects to 1 Buzzer, 2 Speed sensor, 3 ECM, 4 Fuel sender; Deluxe adds 1 Remote control unit (leads Gy, L/B, L/R, L/Y, B/L shown). Colors on meter harness: L/B, B, B/Y, R/W, P, B/G, Y, R, W, L/R, Gy, B/L, L/Y.

### 4.7 Remote control system (Deluxe only) — PDF 574; printed 7-58

Components: 1 Battery · 2 Fuse (30 A) · 3 Fuse (20 A) · 4 Fuse (3 A) · 5 Starter relay · 6 Fuel injector · 7 Remote control unit · 8 Antenna · 9 ECM · 0 Buzzer · A Multifunction meter · B Start switch · C Engine stop switch · D Engine shut-off switch · → To entry box. Remote-control colors: Gy, L/Y, B/L, L/R, Pu/*, R/Y, W/B, Br.

### 4.8 Mermaid — power distribution (both years, from fuse notes)

```mermaid
flowchart LR
    BAT[Battery +] --> F30[Fuse 30A]
    F30 --> SR[Starter relay]
    F30 --> MF[Main and fuel pump relay - main side]
    MF --> MF20[Fuse 20A / main side feed]
    MF20 --> ECM_PWR[ECM power input]
    MF --> FP[Fuel pump feed via relay]
    ETVR[ETV relay] --> F10B[Fuse 10A ETV]
    F10B --> ETV_LOAD[Electronic throttle valve circuit]
    RCR[Remote control unit - Deluxe] --> F3[Fuse 3A]
    SR2[Fuse 10A main+fuel pump relay coils] --> MF
    GND[Chassis ground / earth plate] -.-> BAT
```

### 4.9 Mermaid — ignition circuit (documented connections)

```mermaid
flowchart LR
    RY[Red/Yellow R/Y - switched battery] --> COIL1[Ignition coil #1]
    RY --> COIL2[Ignition coil #2]
    RY --> COIL3[Ignition coil #3]
    RY --> COIL4[Ignition coil #4]
    ECM[ECM] -->|Black/Red B/R| COIL1
    ECM -->|Black/White B/W| COIL2
    ECM -->|Black/Yellow B/Y| COIL3
    ECM -->|Black/Green B/G| COIL4
    COIL1 --> SP1[Spark plug #1]
    COIL2 --> SP2[Spark plug #2]
    COIL3 --> SP3[Spark plug #3]
    COIL4 --> SP4[Spark plug #4]
    PICKUP[Pickup coil] -->|White/Black W/B, Black/Orange B/O| ECM
    CAM[Cam position sensor] -->|Green/Orange G/O signal, Black/Orange B/O| ECM
```

### 4.10 Mermaid — key sensor supplies (2010 documented colors applied to shared architecture; 2005 colors where documented)

```mermaid
flowchart LR
    ECM[ECM] -->|5V ref via O (2005) / O-R or O-W (2010)| TPS[Throttle position sensor TPS1/TPS2]
    TPS -->|signal| ECM
    ECM -->|B/O sensor ground| TPS
    ECM -->|supply| APS[Accelerator position sensor APS1/APS2]
    APS -->|signal| ECM
    ETS[Engine temperature sensor] -->|B/Y - B/Y resistance to ground| ECM
    MAP[Sensor assy MAP/IAT] -->|O supply (2010), P/G pressure signal| ECM
    SLANT[Slant detection switch] -->|L/B - B/O| ECM
    STEER[Steering sensor] -->|O/R, W/L, B/O (2010 documented)| ECM
```

---

## 5. Ambiguities and limitations (2005 diagrams)

1. **Connector chart letters are vector-outlined** (not text) — strip→letter mapping for A/B/S/T/N/U relies on position + component context (`INFERRED`, visually corroborated for U→rectifier, L/L/M→ECM).
2. **Steering sensor exact lead colors on the 2005 sheet: UNKNOWN** (2010 manual documents O/R, W/L, B/O; 2005 sheet shows W/L and others but full tracing not confirmed).
3. **Cam position sensor 3-pin connector pin numbering: UNKNOWN** (only the measurement pair G/O–B/O is documented).
4. **Pins shown as `–`**: either unused terminals or wires without a label at the connector; the diagrams label every wire, so these are most likely unused (`INFERRED`).
5. The Deluxe sheet's circled-number→letter mapping differs from Sport (ECM = ⑬ vs ㉑) — always identify the sheet first.
6. Zero-text pages 696 and 701 are blank reverse sides — no information loss.
