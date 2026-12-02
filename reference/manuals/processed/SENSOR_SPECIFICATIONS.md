# Sensor Specifications — VX110 (2005) vs VX1100 (2010)

All values transcribed with units and test conditions preserved. Sources use printed page numbers (PDF page in parentheses).

**Confidence key:** `DOCUMENTED` = explicitly stated; `VISUALLY_IDENTIFIED` = read from diagram; `INFERRED`; `UNKNOWN`.

---

## 1. Throttle position sensor (TPS)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| TPS 1 output, throttle fully closed | **0.45–0.95 V** (reference data) | **0.6–0.9 V** | 2005: 2-8 (PDF 56), 7-24 (PDF 506); 2010: 2-8 (PDF 45), 7-18 (PDF 263) |
| TPS 2 output, throttle fully open | **4.60–4.70 V** | **4.6–4.7 V** | both |
| TPS output difference (TPS2 − TPS1) | **1.9–2.1 V** | **1.9–2.1 V** | 2005: 7-25 (PDF 508); 2010: 7-19 (PDF 264) |
| Throttle valve opening angle, fully closed | **−1.1–9.4°** (reference) | **2.0–8.0°** | 2005: 7-24; 2010: 7-18 |
| Throttle valve opening angle, fully open | **above 80°** (reference) | **more than 70°** | 2005: 7-25; 2010: 7-19 |
| TPS input (supply) voltage | not specified by color | **4.75–5.25 V**, O ↔ B/O | 2010: 2-8 (PDF 45), 7-19 |
| Max TPS2 output at half-open | 4.65 ± 0.05 V (note) | not stated | 2005: 7-25 |
| Serviceability | replace throttle body assembly | TPS1/TPS2 part of electronic throttle valve, not separable | 2005: 7-24; 2010: 7-18 |

⚠ **Changed values (confirmed):** closed-angle range, open-angle threshold, and TPS1 closed voltage window differ between manuals.

## 2. Accelerator position sensor (APS)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| APS 1 output, lever fully closed | 0.50–0.90 V | 0.50–0.90 V | 2005: 2-8 (PDF 56), 7-26; 2010: 2-8 (PDF 45), 7-20 (PDF 265) |
| APS 2 output, lever fully closed | 0.35–1.05 V | 0.35–1.05 V | both |
| APS 1 output, lever fully open | 3.75–4.35 V | 3.75–4.35 V | both |
| APS 2 output, lever fully open | 3.50–4.50 V | **3.60–4.50 V** | 2005: 2-8; 2010: 2-8 |
| APS1−APS2 difference (fully open) | below 0.75 V | 0.75 V or less | both |
| Throttle valve angle, lever closed | 2.7–4.8° | not stated | 2005: 7-26 (PDF 510) |
| Throttle valve angle, lever open | above 61° | not stated | 2005: 7-27 |
| APS resistance, terminals 1–3, closed / open | 0.50–0.90 kΩ / 3.75–4.35 kΩ @20 °C | same | 2005: 7-28 (PDF 514); 2010: 7-21 (PDF 266) |
| APS resistance, terminals 6–7, closed / open | 0.35–1.05 kΩ / 3.60–4.50 kΩ @20 °C | same | both |
| APS resistance (2005 spec table typo) | 2005 2-9 lists APS2 closed "0.35–**10.50** kΩ" (typo; ch.7 says 1.05) | 0.35–1.05 kΩ | 2005: 2-9 (PDF 58) vs 7-28 |
| Input voltage | not specified by color | APS1: 4.75–5.25 V (O/R ↔ B/R); APS2: 4.75–5.25 V (O/W ↔ B/W) | 2010: 7-21 |

⚠ **Changed:** APS2 open voltage lower bound (3.50 → 3.60 V). 2005 table has a kΩ typo (10.50 vs 1.05).

## 3. Engine temperature sensor (ECT)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Resistance @ 20 °C (68 °F) | 54.2–69.0 kΩ | 54.2–69.0 kΩ | 2005: 2-8 (PDF 56), 7-19; 2010: 2-7 (PDF 44), 7-17 (PDF 262) |
| Resistance @ 100 °C (212 °F) | 3.12–3.48 kΩ | 3.12–3.48 kΩ | both |
| Resistance check leads | B/Y ↔ B/Y | B/Y ↔ B/Y | both `DOCUMENTED` |
| Input voltage | — | 4.75–5.25 V (B/Y ↔ B/O) | 2010: 7-17 |
| Test method | suspend in water, heat slowly, measure at temperature | same | both |

## 4. Sensor assembly — intake air pressure (MAP) + intake air temperature (IAT)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| IAT check | YDIS displays intake temp; replace if differs from ambient by > ±5 °C (±9 °F) | same | 2005: 7-19 (PDF 498); 2010: 7-17 (PDF 262) |
| IAT resistance @ 0 °C (32 °F) | not in 2005 spec table | 5.4–6.6 kΩ | 2010: 2-7 (PDF 44) |
| IAT resistance @ 80 °C (176 °F) | not in 2005 spec table | 0.29–0.39 kΩ | 2010: 2-7 |
| MAP input voltage | — | 4.75–5.25 V (O ↔ B/O) | 2010: 7-17 |
| MAP operation test | — | intake pressure must rise with rpm (YDIS) | 2010: 7-17 |
| Pressure signal lead | — | P/G (from DTC 29 continuity check) | 2010: 9-8 (PDF 333) `DOCUMENTED` |

⚠ 2005 does not publish IAT resistance curves — **missing information**, not a confirmed difference.

## 5. Cam position sensor

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Output voltage (screwdriver passed A→B→C) | A >4.8 V, B <0.8 V, C >4.8 V | a,c >4.8 V; b <0.8 V | 2005: 2-9 (PDF 58), 7-29 (PDF 516); 2010: 2-8, 7-24 (PDF 269) |
| Measurement leads | G/O ↔ B/O | G/O ↔ B/O | both |
| Input supply | powered by YDIS during test | 4.75–5.25 V (O ↔ B/O) | both |
| Construction | two individual sensors in one assembly | same | 2005: 7-29 |
| DTC | 24 Cam position sensor malfunction | 24 (same) | both |

## 6. Pickup coil (crank signal)

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Resistance @ 20 °C | **459–561 Ω** (leads W/B ↔ B/O) | **459–561 Ω** (ch.7 text says "W–B"; DTC 13 says W/B ↔ B/O — ambiguity flagged) | 2005: 2-7 (PDF 54); 2010: 2-6 (PDF 43), 7-11 (PDF 256), 9-7 |
| Peak voltage, cranking, unloaded | **8.0 V** | **6.0 V** | 2005: 2-7; 2010: 2-6 |
| Peak voltage, cranking, loaded | **6.9 V** | **5.0 V** | both |
| Peak voltage @2000 r/min loaded | **19.4 V** | **17.0 V** | both |
| Peak voltage @3500 r/min loaded | **25.1 V** | **23.0 V** | both |

⚠ **Changed:** all four peak-voltage limits reduced in 2010. Same resistance.

## 7. Stator / lighting coil (charging)

| Parameter | 2005 ("lighting coil") | 2010 ("stator coil") | Source |
|---|---|---|---|
| Resistance @ 20 °C | 0.23–0.29 Ω (leads G ↔ G) | 0.23–0.29 Ω (G ↔ G) | 2005: 2-7; 2010: 2-7 (PDF 44), 7-12 |
| Peak, cranking unloaded | 7.8 V | 6.0 V | both |
| Peak @2000 r/min unloaded | 24.5 V | 26.0 V | both |
| Peak @3500 r/min unloaded | 41.6 V | 45.0 V | both |
| Minimum charging current | 14 A @ 6000 r/min | not stated (rectifier peak used instead) | 2005: 2-7 `DOCUMENTED`; 2010 missing |

⚠ Peak-voltage limits differ both directions (cranking lower, running higher in 2010).

## 8. ECM ignition output peak voltage

| Condition (loaded) | 2005 lower limit | 2010 value | Source |
|---|---|---|---|
| Cranking | **90 V** | **94.0 V** | 2005: 2-7 (PDF 54), 7-15 (PDF 488); 2010: 2-6 (PDF 43), 7-10 (PDF 255) |
| 2000 r/min | **130 V** | **120.0 V** | both |
| 3500 r/min | **140 V** | **148.0 V** | both |

Measurement leads: B/R, B/W, B/Y, B/G each ↔ R/Y (both years, `DOCUMENTED`).

## 9. Speed sensor

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Output voltage (pulse) | <400 mV / >11.6 V | <400 mV / >11.6 V | 2005: 7-54 (PDF 566); 2010: 2-10 (PDF 47), 7-40 |
| Spec table wording (2005) | "Output voltage (on pulse): 11.6 V" (2-8 table) | full <400 mV/>11.6 V wording | 2005: 2-8 (PDF 56) |
| Pulses per rev | 2 pulses/one full turn | same | both |
| Test | apply DC12 V at natural 3-pin connector (R/Y–B/Y), measure B/Y–Y | supply +1/−2 at coupler, measure terminal3–2 (Y ↔ B/Y) | both |

## 10. Steering sensor

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Functional test | pull handlebar with10 kgf spring gauge; YDIS Engine Monitor shows OFF→ON | same | 2005: 7-47 (PDF 552); 2010: 7-25 (PDF 270) |
| Input voltage | not specified | 4.75–5.25 V (O/R ↔ B/O) | 2010: 7-25 |
| Continuity leads | UNKNOWN | O/R, W/L, B/O | 2010: 9-8 (PDF 333) |

## 11. Slant detection switch

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Continuity (normal position) | 4.18–5.10 kΩ between L/B ↔ B/O (measured) | No continuity (normal), Continuity (overturned) between L/B ↔ B/O | 2005: 7-30 (PDF 518); 2010: 7-24 (PDF 269) |
| Input voltage | — | 4.75–5.25 V (L/B ↔ B/O) | 2010: 7-24 |
| Mounting | "UP" mark (fuse box) | "UP" mark | both |
| DTC | 47 | 47 | both |

⚠ 2005 documents a resistance window in normal position; 2010 documents continuity logic — different test framing (possible behavior difference; flagged).

## 12. Thermoswitches

| Parameter | Engine | Exhaust | Source |
|---|---|---|---|
| Continuity ON temperature (both years) | 84–90 °C (183–194 °F) | 80–86 °C (176–187 °F) | 2005: 2-8 (PDF 56), 7-20/7-21; 2010: 2-7 (PDF 44), 7-15/7-16 |
| OFF temperature (both years) | 70–84 °C (158–183 °F) | 66–80 °C (151–176 °F) | both |
| Input voltage (2010) | 11.0–12.0 V (P ↔ B) | 11.0–12.0 V (P ↔ B) | 2010: 7-15/7-16 |
| Connector color (2005) | blue | black | 2005: 7-20/7-21 |

## 13. Oil pressure switch

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Continuity pressure | 128 (1.28 kgf/cm², 18.2 psi) – 167 kPa (1.67, 23.8) | 128–166 kPa (1.28–1.66, 18.2–23.6) | 2005: 2-9 (PDF 58), 7-51 (PDF 560); 2010: 2-7, 7-14 (PDF 259) |
| Input voltage (2010) | — | 11.0–12.0 V (P/W ↔ ground) | 2010: 7-14 |
| Logic | continuity below threshold | below = continuity; above = no continuity | both |

## 14. Fuel sender

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Resistance, float lower position | 133.5–136.5 Ω | 133.5–136.5 Ω (R ↔ B) | 2005: 7-33 (PDF 524); 2010: 2-9 (PDF 46), 7-28 |
| Resistance, float upper position | 5–7 Ω | 5.0–7.0 Ω | both |

## 15. Battery / charging system references

| Parameter | 2005 | 2010 | Source |
|---|---|---|---|
| Battery | 12 V / 19 Ah, fluid, specific gravity **1.28** | 12 V / 19 Ah, specific gravity **1.265 @20 °C** | 2005: 2-1/2-7; 2010: 2-2 (PDF 39) |
| Rectifier/regulator output | 13.0 V @3500 r/min unloaded (R–B) | 13.0 V @2000 & 3500 r/min loaded (R–B) | both |
| 2010 rectifier continuity (diode mode) | — | reference values 0.41–0.49 V / 0.77–0.85 V / OL matrix (5 terminals) | 2010: 7-13/7-14 (PDF 258-259) |

## 16. Not specified in either manual (`UNKNOWN`)

- MAP absolute calibration curve (only functional test + IAT resistance given).
- Throttle valve actuator (ETV) motor resistance/current — not a serviceable line item.
- Steering sensor resistance values.
- Crank/cam signal waveform specifications beyond peak voltage windows.
- Injector flow rate (only coil resistance 11.5–12.5 Ω @20 °C documented).
