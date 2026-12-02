# PRIMARY MODEL HANDOFF — YEFL VX Service Manual Knowledge Package

> **Read this first.** This file is the entry point to a complete text-based knowledge extraction of the two Yamaha VX service manuals. You should **not** need to open the original PDFs. Everything below was extracted, verified, and source-tagged by the secondary vision model.

---

## 1. What was processed

| # | File | Coverage |
|---|---|---|
| 1 | `reference/manuals/vx110_sport_deluxe_2005.pdf` | **704/704 pages** — VX110 Sport + VX110 Deluxe, F1K, 1st Ed. Jan 2005, EN/FR/DE/ES |
| 2 | `reference/manuals/vx110_sport_deluxe_cruiser_2010.pdf` | **348/348 pages** — VX Sport/VX Cruiser/VX Deluxe, F2N, Jan 2010, EN |

Originals were never modified. SHA-256 hashes of both PDFs are stored in `technical_facts.json → sources`.

## 2. Where everything is (all files in `reference/manuals/processed/`)

| File | What it holds | Use it for |
|---|---|---|
| `2005_FULL_TEXT.md` | Verbatim text of every 2005 page with markers `<!-- PDF page N \| printed P \| chapter C \| lang L -->` | Any raw quote, procedure, torque, part number; grep by printed page (e.g., `7-24`) or PDF page |
| `2010_FULL_TEXT.md` | Same for 2010 (English) | Same |
| `2005_WIRING_DIAGRAMS.md` | 2005 fold-out legend (components 1–35), color codes, **ECM L/L/M pin→color tables**, component-side connectors, all7 Ch.7 subsystem diagrams, Mermaid power/ignition/sensor diagrams, ambiguity list | Any 2005 wiring question |
| `2010_WIRING_DIAGRAMS.md` | 2010 legend + **ECM terminals1–86 pin→color**, joint couplers, documented circuit tables (TPS/APS/ignition/supplies), Mermaid diagrams | Any 2010 wiring question |
| `ECU_PINOUTS.md` | **Unified ECM pinout**:2005↔2010 connector mapping, per-terminal both-year colors, diagnostic access (YDIS, ECM power-up), ambiguity list | ECU-facing work — start here for pin questions |
| `SENSOR_SPECIFICATIONS.md` | TPS, APS, ECT, MAP/IAT, cam, pickup, stator, speed, steering, slant, thermoswitches, oil pressure, fuel sender, battery — both years, with changed values flagged | Sensor limits/ranges |
| `ACTUATOR_SPECIFICATIONS.md` | Injectors, fuel pump, coils, starter, all relays, rectifier, fuses, buzzer, meter, remote control, throttle body — both years | Actuator/component limits |
| `DTC_REFERENCE.md` | Code tables both years (incl. 2005-only code48, 2010-only252/253), full 2010 per-code checking steps with wire colors, symptom-based no-code troubleshooting, fail-safe notes | Diagnostics |
| `ELECTRICAL_SYSTEMS.md` | System-by-system map (ignition, fuel, starting, charging, OTS, indication, remote, YDIS), page locations both years, power-distribution Mermaid | Understanding architecture |
| `MODEL_DIFFERENCES.md` | Every confirmed difference tagged `CONFIRMED-DIFFERENCE` / `MISSING-INFO` / `PRESENTATION-DIFFERENCE` | Year comparisons — read before assuming sameness |
| `FIGURE_AND_TABLE_INDEX.md` | Curated key tables/diagrams with PDF+printed pages, plus per-page section map both manuals | Locating a table/figure without the PDF |
| `DOCUMENT_COVERAGE_REPORT.md` | Page-by-page coverage, verification actions, residual gaps | QA / provenance |
| `technical_facts.json` | **Machine-readable facts** (67 spec facts + 18 DTC rows + ECM pinouts + color codes + sources with SHA-256), each with `source.{file, pdf_page, printed_page, chapter, figure_or_table}` and `confidence` | Programmatic access |

## 3. How to search

1. **By printed page number** (fastest): both FULL_TEXT files contain printed-page markers, e.g. find `2-7` → 2005 electrical spec table, `7-19` → TPS check, `9-6` → 2010 DTC table. Chapter numbers: `N-x` where N=chapter (2=specs, 7=electrical, 9=diagnostics; 2010 appendix=`A-x`).
2. **By keyword**: FULL_TEXT is verbatim — search `Thermoswitch`, `peak voltage`, `B/W`, `112`, `coupler`.
3. **Structured**: `technical_facts.json` → `facts[]` filter by `category` (`model|ignition|charging|sensor|actuator|power`), `year`, `confidence`.
4. **Pin questions**: `ECU_PINOUTS.md` §2–4 give both years side by side. Never mix per-connector (2005) and continuous (2010) numbering without the offset table (§1).

## 4. Most important ECU pages (PDF page numbers)

| Topic | 2005 PDF | 2010 PDF |
|---|---|---|
| **Main wiring diagram (the master sheet)** | **703** (Sport), **704** (Deluxe); legends 697/699 | **347** (Sport), **348** (Cruiser/Deluxe); legend 344 |
| Electrical spec tables (peaks, resistances, fuses) | 54–59 (printed 2-7…2-9) | 43–47 (printed 2-6…2-10) |
| ECM removal/location | 472–474 (7-7) | 251 (7-6) |
| ECM output peak voltage test | 488 (7-15) | 255 (7-10) |
| TPS check + voltages | 506–508 (7-24…7-25) | 263–265 (7-18…7-19) |
| APS check + circuit continuity (ECM pins!) | 510–514 (7-26…7-28) | 265–267 (7-20…7-22) |
| ECM input/continuity (power + grounds) | — (not published 2005) | 271 (7-26) |
| Relay terminal tests | 502–504, 534 (7-22/7-23/7-38) | 274–276, 268 (7-29…7-31, 7-23) |
| Self-diagnosis code table | **694** (9-10) | **331** (9-6) |
| DTC checking steps (wire colors!) | — | **332–336** (9-7…9-11) |
| YDIS diagnostics intro | 668–676 (9-1…9-5) | 326–330 (9-1…9-5) |

## 5. Particularly important diagrams

1. **2005 fold-out (PDF 703/704)** — the only complete harness view for 2005. ECM = circled㉑ (Sport) / ⑬ (Deluxe). Connector letters (A…U) are vector-outlined; the reports give position-based identification.
2. **2010 fold-out (PDF 347/348)** — terminals printed directly on the ECM strips (1–86). Cruiser/Deluxe sheet adds remote-control receiver/antenna.
3. **2010 Ch.7 continuity tables (PDF 265, 267)** — the only place either manual states **ECM terminal numbers for TPS and APS circuits**.
4. **2005 ignition diagram (PDF 482/484)** — component callouts A–R with color legend; corroborates coil/injector wiring.
5. Diagnostic-display/meter pages (2005 PDF 572, 2010 PDF 286) — how codes appear on the multifunction meter.

## 6. Differences between 2005 and 2010 (headline list — full detail in `MODEL_DIFFERENCES.md`)

- **Models:** 2005 = VX110 Sport/Deluxe only (F1K). 2010 adds **VX Cruiser** (F2N) and renames line to VX1100 family.
- **ECM numbering:** same86-terminal hardware (color-verified), but 2010 numbers continuously1–86; 2005 restarts per connector (L/L/M).
- **Wire colors:** 2010 adds **B/L, G/L, O/R, O/W, P/B, P/R**; several ECM terminals changed color (O→O/R, O→O/W, P→P/R, P/W→P/B, G→G/L at T82; pins T5/T6 L/B,W→B/O in 2010).
- **Peak-voltage limits changed** for ECM output (90/130/140 → 94/120/148 V), pickup (8.0/6.9/19.4/25.1 → 6.0/5.0/17.0/23.0 V), stator (7.8/24.5/41.6 → 6.0/26.0/45.0 V).
- **TPS:** closed window 0.45–0.95 → 0.6–0.9 V; closed angle −1.1–9.4° → 2.0–8.0°; open angle >80° → >70°.
- **Fuel pressure:** 320–327 → 319–340 kPa. **Trolling:** 1550–1750 → 1600–1700 r/min.
- **Compression test:** 1150 kPa (2005) vs min 810 kPa (2010) — different test statements, do not compare directly.
- **DTCs:** 2005-only **code 48**; 2010-only **252 (overheat)** and **253 (low oil)**; 2010 adds full per-code checking steps.
- **Remote control:** 2005 Deluxe-only; 2010 Cruiser+Deluxe (CR2016,5-ID registration, powers ECM on unlock). 2010 Sport powers ECM via start+stop switches.
- **Diagnostics:** YDIS evolves (Win95/98-era → Ver1.30/1.32; 2010 adds ECM record data graph, ETV-specific warnings).
- **Manual organization:** 2005 quadri-lingual + Trouble Analysis matrix; 2010 English + per-code troubleshooting tables; wiring diagram moved to Appendix.

## 7. Unresolved ambiguities (do not resolve by guessing)

1. **APS ECM pairing conflict (2010):** ch.7 figure lists ECM numbers 34,35,36,37,49,50 sequentially next to APS pins 1,2,3,6,7,8, but wire colors give34=B/R(APS1), **35=B/W(APS7)**, 36=P/R(APS3), 37=P/W(APS6), **49=O/R(APS2)**, 50=O/W(APS8). Color-based pairing is used in our tables; flag if you need absolute certainty.
2. **2005 ECM L1 pins5/6 (L/B, W) vs 2010 (B/O, B/O)** — confirmed visual difference; root cause unknown (possible re-purposing or diagram convention).
3. **2005 ECM L1 pin3 = G/O, 2010 unlabeled** — `UNKNOWN`.
4. **Pickup resistance lead text:** 2010 ch.7 says "W–B", DTC13 says "W/B and B/O" — measurement-point ambiguity.
5. **Symbol-font glyphs** in 2010 ch.7 continuity tables — some terminal IDs could not be decoded (resolved where colors allowed).
6. **2005 Trouble Analysis Chart dots** (PDF 678–681) are graphical — matrix cells not extracted.
7. **Joint couplers1–3** (2010) point-to-point routing not traced.
8. **2005 steering-sensor lead colors** not published.
9. **Connector chart letters** on 2005 fold-out are vector outlines — letter↔strip mapping is position-based (`INFERRED`).
10. ECU internals (calibration, code thresholds, freeze-frame semantics) are **not in the service manuals** — `UNKNOWN` by design; do not fabricate.

## 8. Known extraction limitations

- FULL_TEXT preserves reading order, not visual table gridlines; complex multi-column tables (e.g., Trouble Analysis matrix, torque tables) read row-by-row — verify cell alignment against the printed page marker if precision matters.
- 2005 non-English pages are included verbatim (mojibake on accented characters in the fold-out legend is preserved as-is); English analysis used the EN pages.
- Wire colors on component-side connectors are documented only where Ch.7 text states them; otherwise only ECM-side colors were extracted.
- Confidence labels everywhere: `DOCUMENTED` > `VISUALLY_IDENTIFIED` > `INFERRED` > `UNKNOWN`. Respect them; no value in these files was invented.

## 9. Suggested first steps for YEFL continuation

1. Load `ECU_PINOUTS.md` + `2010_WIRING_DIAGRAMS.md` for the current pin/color ground truth.
2. Use `technical_facts.json` for numeric specs when writing tests or reference data.
3. Consult `MODEL_DIFFERENCES.md` before reusing any 2005 value for 2010 hardware (or vice versa).
4. For anything marked `UNKNOWN`, either re-render the cited PDF page yourself or accept it as out of service-manual scope — do not infer.
