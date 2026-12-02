# Actuator & Electrical Component Specifications — VX110 (2005) vs VX1100 (2010)

Units and conditions preserved verbatim. Sources: printed page (PDF page).

**Confidence key:** `DOCUMENTED`, `VISUALLY_IDENTIFIED`, `INFERRED`, `UNKNOWN`.

---

## 1. Fuel injector

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Coil resistance @20 °C | 11.5–12.5 Ω | 11.5–12.5 Ω | 2005: 2-9 (PDF 58); 2010: 2-9 (PDF 46), 7-27 (PDF 272) |
| Input voltage | 12 V (battery) | 12 V (battery), R/Y feed | both |
| Control wires (ECM side) | Pu/R, Pu/B, Pu/Y, Pu/G (diagram, cyl #1–#4) | same | both `VISUALLY_IDENTIFIED`; 2010 also `DOCUMENTED` in 9-15 continuity list |
| Diagnostic | YDIS stationary test (listen for operation sound) | same | both |

## 2. Fuel pump / fuel pump module

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Pump type | Electrical | Electrical | both 2-6/2-3 |
| Fuel pressure | **320–327 kPa (3.2–3.3 kgf/cm², 46–47 psi)** | **319–340 kPa (3.19–3.40, 45.4–48.4 psi)** | 2005: 2-6 (PDF 52); 2010: 2-3 (PDF 40) |
| Input voltage | 12 V (battery) | 12 V, L ↔ B | both |
| Priming behavior | not stated | voltage applied only **3 s** after unlock push | 2010: 7-28 (PDF 273) |
| Fuel type | Regular unleaded, PON 86 / RON 90 min, tank 60 L | same | both 2-1/2-2 |

⚠ **Changed:** fuel pressure window widened/lowered in 2010.

## 3. Ignition coil

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Primary resistance @20 °C | 1.19–1.61 Ω | 1.19–1.61 Ω (terminal a–b, reference) | 2005: 2-7 (PDF 54), 7-18; 2010: 7-10 (PDF 255) |
| Secondary resistance @20 °C | 8.5–11.5 kΩ | 8.5–11.5 kΩ (terminal c–b, reference) | both |
| Input feed | R/Y = battery voltage at coil | R/Y – ground = 12 V | both |
| ECM drive leads | B/R, B/W, B/Y, B/G per cylinder | same | both `DOCUMENTED` |
| Spark plug | CR9EB (NGK), gap 0.7–0.8 mm | same | both 2-1 |
| Ignition system type | TCI | TCI | both |
| Firing order | not stated in 2005 spec table | **1–2–4–3** | 2010: 2-1 (PDF 38) |
| Max ignition advance | **BTDC 5°–BTDC 35°** (range) | **BTDC 32°** (maximum advance) | 2005: 2-1 (PDF 38); 2010: 2-1 |

⚠ **Changed:** ignition-timing wording/values differ (range vs max), firing order only published in 2010.

## 4. Starter motor

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Type | Constant mesh | Constant mesh | both |
| Output | 0.8 kW | 0.8 kW | both |
| Cranking time limit | 30 s (relay rating 30 s) | 30 s | both 2-8/2-9 |
| Commutator diameter | 28.0 mm (limit 27.0) | 27.0–28.0 mm | both |
| Commutator undercut | 0.7 mm (limit 0.2) | 0.2–0.7 mm (reference) | both |
| Brush length | 12.5 mm (wear limit 6.5) | 6.5–12.5 mm | both |
| Armature continuity | segments continuous; segment–lamination/shaft open | same | 2005: 7-42; 2010: 7-34 (PDF 279) |
| Brush holder continuity | holder–base open | brush a–b, c–d, c/d–terminal continuous; all other combos open | 2005: 7-42; 2010: 7-35 |

## 5. Relays

### 5.1 Main and fuel pump relay (8-terminal)

| Check | 2005 | 2010 | Source |
|---|---|---|---|
| Main circuit | battery + at terminal 2 or 3, − at 1 → continuity between **5–6 or 5–7**; open when 1/2/3 disconnected | same (battery 2or3–1, switch 5–6/7) | 2005: 7-22 (PDF 502); 2010: 7-29/7-30 (PDF 274-275) |
| Fuel pump circuit | battery + at 6, − at 4 → continuity **7–8**; open when 4/6 removed | same (battery 6–4, switch 7–8); NOTICE: do not reverse leads | both |
| Input voltage | — | R ↔ ground = 12 V (terminal 3 or 5) | 2010: 7-29 |

### 5.2 Electronic control throttle valve (ETV) relay (6-terminal)

| Check | 2005 | 2010 | Source |
|---|---|---|---|
| Coil/switch | battery + at 2 or 3, − at 1 → continuity **4–5 or 4–6** | battery + at 1 or 2, − at 3 → continuity **4–5 or 4–6** | 2005: 7-23 (PDF 504); 2010: 7-23 (PDF 268) |

⚠ Terminal numbering for the same test differs between years (2005: coil 1-2/3, switch 4-5/6; 2010: coil 1-2→3, switch 4-5/6) — confirm per manual.

### 5.3 Starter relay

| Check | 2005 | 2010 | Source |
|---|---|---|---|
| Operation | brown lead +battery, black −battery → continuity across terminals; open when lead removed | battery + at a, − at b → continuity **1–2**; open when disconnected | 2005: 7-38 (PDF 534); 2010: 7-30/7-31 (PDF 275-276) |
| Input voltage | — | R ↔ ground = 12 V at terminal 1 | 2010: 7-31 |
| Leads | brown, black, red | red, brown, black (fuse box lead list) | both |

## 6. Rectifier / regulator

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Output voltage | 13.0 V @3500 r/min unloaded (R–B) | 13.0 V @2000 & 3500 r/min loaded (R–B) | both |
| Test harness | YB-06848 / 90890-06848 (6-pin) | YB-06790 / 90890-06790 (6-pin) | 2005: 7-17; 2010: 7-12 |
| Continuity/diode test | not published | published OL/0.41–0.49/0.77–0.85 matrix (5 terminals) | 2010: 7-13/7-14 |
| Connector | U connector, 6-pin (diagram) | 6-pin coupler | both `VISUALLY_IDENTIFIED` |

## 7. Fuses (both years, `DOCUMENTED`)

| Fuse | Rating | Circuit |
|---|---|---|
| Battery/main | 12 V / **30 A** | main relay feed |
| Main and fuel pump relay (main side) | 12 V / **20 A** | main side |
| Main and fuel pump relay (fuel pump side) | 12 V / **10 A** | pump side |
| ETV relay | 12 V / **10 A** | electronic throttle |
| Remote control unit/receiver (Deluxe/Cruiser only) | 12 V / **3 A** | remote control |

Source: 2005: 2-9 (PDF 58), 7-37; 2010: 2-9 (PDF 46), 7-4/7-28.

## 8. Buzzer

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Test | +12 V: battery+ → R terminal1, battery− → B terminal2 | 12 V at terminal1/2; input 11.0–12.0 V (L/R ↔ B/L) | 2005: 7-50 (PDF 558); 2010: 7-42 (PDF 288) |

## 9. Multifunction meter

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Input | battery voltage | R/Y ↔ B = 12 V | both |
| Self-test | all segments on at power-up (2010: for 2 s) | same | 2010: 7-39 (PDF 284) |
| Diagnostic display | press select button ~8 s → error code | same | both (2005: 7-57; 2010: 7-41) |
| Displays | speed, tach, hour, voltage, warnings (Sport vs Deluxe layouts differ) | speed, tach, hour, voltage, warnings | 2005: 7-52/7-53 |
| Codes shown | only 1 code at a time (2010 note) | only 1 code at a time | 2010: 9-5 (PDF 330) |

## 10. Remote control system

| Parameter | 2005 (Deluxe only) | 2010 (Cruiser & Deluxe) | Source |
|---|---|---|---|
| Transmitter battery | not specified (replace procedure at 7-63) | **CR2016, 3.0 V** | 2010: 2-10 (PDF 47), 7-37 |
| Receiver output | L/Y ↔ ground, **11–13 V** when unlock pushed | L/Y ↔ ground, **11.0–12.0 V** | 2005: 7-59 (PDF 576); 2010: 7-38 (PDF 283) |
| Receiver input | — | R ↔ B = 12 V | 2010: 7-38 |
| Beeps | 3 beeps = L-MODE (>4 s unlock) | 1 beep lock, 2 beeps unlock, 3 beeps L-MODE | both |
| Registration | via entry box, transmitter registration at 7-62 | up to **5 transmitters**; same ID cannot register twice; entry box at 2-pin communication coupler | 2005: 7-62; 2010: 7-38/7-39 |
| ECM power-up | — | unlock button powers ECM (30 s) | 2010: 7-7 |

## 11. Throttle body / electronic throttle valve (ETV)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Throttle body type | IM-230/1, Mikuni, ID mark 6D300 | Mikuni, ID mark 6D3** | 2005: 2-5 (PDF 50); 2010: 2-3 (PDF 40) |
| Throttle cable installation length | — | 18.4 ± 1.0 mm | 2010: 2-3 |
| Throttle lever free play | 4–7 mm | 4.0–7.0 mm | both |
| Trolling speed | **1550–1750 r/min** | **1600–1700 r/min** | 2005: 2-5; 2010: 2-1 (PDF 38) |
| Actuator motor spec | not published (`UNKNOWN`) | not published (`UNKNOWN`) | — |

⚠ **Changed:** trolling-speed window.

## 12. Electrical analysis method (both years, `DOCUMENTED`)

- Low-resistance correction: subtract tester internal resistance when measuring ≤10 Ω (2005: 7-10; 2010: 7-7).
- Peak voltage adapter required for ignition-system checks (YU-39991 / B: 90890-03172).
- Test harnesses: 2-pin YB-06867 (ignition coil), 3-pin YB-06877 (pickup/cam), 3-pin YB-06870 (stator), 6-pin YB-06848/06790 (rectifier).
- 2010 adds: YDIS-based checks everywhere; input-voltage checks require coupler disconnected (sets a DTC — delete record afterwards; wait >30 s after shutdown).
