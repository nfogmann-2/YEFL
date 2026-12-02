# Document Coverage Report

Extraction run for YEFL secondary vision model — both VX service manuals fully processed.

## 1. Input documents

| | 2005 manual | 2010 manual |
|---|---|---|
| File | `reference/manuals/vx110_sport_deluxe_2005.pdf` | `reference/manuals/vx110_sport_deluxe_cruiser_2010.pdf` |
| SHA-256 | recorded in `technical_facts.json → sources[0].sha256` | recorded in `technical_facts.json → sources[1].sha256` |
| Part number | F1K-28197-ZH-C1 | F2N-28197-1M-11 (LIT-18616-03-22) |
| Edition | 1st Edition, January 2005 (Yamaha Motor Co., Ltd., Japan) | Jan. 2010 (Yamaha Motor Corporation, U.S.A.) |
| PDF pages | **704** | **348** |
| Text-layer chars extracted | **1,062,634** | **349,236** |
| Languages | EN + FR/DE/ES (EN page paired with a trilingual F/D/ES page for most content) | EN only |
| Originals modified? | **No** (read-only access throughout) | **No** |

## 2. Page-by-page coverage

| Metric | 2005 | 2010 |
|---|---|---|
| Pages with extractable text | 702 / 704 (99.7%) | 346 / 348 (99.4%) |
| Zero-text pages | **696, 701** | **4, 345** |
| Zero-text page disposition | Blank reverse sides of the wiring-diagram fold-out (verified:0 drawings,0 images) — no content loss | 4 = blank page after Contents; 345 = blank reverse of legend A-1 — no content loss |
| Pages with heavy vector illustration (>200 drawing objects) | 139 | 222 |
| Pages with raster images | 124 | 1 (rest are vector illustrations) |
| Every page represented in FULL_TEXT | ✅ yes (explicit marker for zero-text pages) | ✅ yes |

**Result:100% of pages accounted for; no page skipped, no page silently omitted.**

## 3. Chapter map (PDF page ranges)

### 2005 (704 pages)
| Ch. | Title | PDF pages |
|---|---|---|
| — | Front matter (notice, how-to-use, index, tools intro) | 1–13 |
| 1 | General information | 14–35 |
| 2 | Specifications | 36–93 |
| 3 | Periodic inspection and adjustment | 94–153 |
| 4 | Fuel system | 154–193 |
| 5 | Power unit | 194–399 |
| 6 | Jet pump unit | 400–451 |
| 7 | Electrical system | 452–585 |
| 8 | Hull and hood | 586–665 |
| 9 | Trouble analysis | 666–695 |
| — | Wiring-diagram fold-out (legend697–700, sheets703–704), back cover 702 | 696–704 |

### 2010 (348 pages)
| Ch. | Title | PDF pages |
|---|---|---|
| — | Front matter (preface, contents) | 1–4 |
| 1 | General information | 5–35 |
| 2 | Specification | 36–62 |
| 3 | Maintenance | 63–80 |
| 4 | Fuel system | 81–103 |
| 5 | Power unit | 104–220 |
| 6 | Jet pump unit | 221–243 |
| 7 | Electrical system | 244–289 |
| 8 | Hull and hood | 290–324 |
| 9 | Troubleshooting | 325–342 |
| A | Appendix (wiring diagram A-1 legend 344, sheets347–348), back cover 346 | 343–348 |

## 4. Electrical/diagram coverage (critical task)

| Item | Status |
|---|---|
| Main wiring diagram 2005 Sport (PDF 703) | Extracted: component legend, color codes, ECM L/L/M pin→color tables (coordinate extraction), **visually verified** via overlay crop (MARK-ASSIGN-L1: all label→pin lines landed on correct pins) |
| Main wiring diagram 2005 Deluxe (PDF 704) | Extracted: legend + pin→color tables + Sport-vs-Deluxe deltas |
| Main wiring diagram 2010 Sport (PDF 347) | Extracted: components, color codes, ECM terminals 1–86 pin→color |
| Main wiring diagram 2010 Cruiser/Deluxe (PDF 348) | Extracted: same + remote-control additions + sheet deltas |
| Subsystem diagrams 2005 (ignition, fuel, starting, charging, OTS, indication, remote) | Component lists + color legends transcribed (PDF 482/484, 520/522, 528/530, 544, 548/550, 554/556, 574) |
| Connector pin numbers | ECM strips fully numbered; component connectors numbered where printed on sheet; **vector-outlined connector-chart letters** identified by position/context (`INFERRED`) |
| Wire colors | ECM-side: all labeled terminals; component-side: documented pairs from Ch.7 + diagram colors |
| Cross-validation | 2005↔2010 pin colors matched at documented offsets (10/10 on M, 8–10/10 on each L); TB connector colors on2010 sheet match Ch.7 TPS table exactly (6/6) |
| Unreadable/ambiguous | Listed in `*_WIRING_DIAGRAMS.md` §Ambiguities and `ECU_PINOUTS.md` §6 — no guessed pin numbers or colors |

## 5. Text/OCR quality

- Both PDFs carry a clean digital text layer (not scanned OCR) — no OCR error classes present.
- Known text-extraction artifacts handled:
  - 2005 trilingual pages: tagged by language; English content isolated for analysis (EN pages ~339).
  - Symbol-font terminal glyphs in 2010 Ch.7 continuity tables (¶, l, a, b, …) decode to wrong characters — decoded by color matching where possible, otherwise flagged `UNKNOWN`.
  - 2005 Deluxe fold-out legend has mojibake in the F/D/ES section (accented characters) — English legend used; non-English legend text preserved verbatim in FULL_TEXT.
  - 2005 spec table typo "0.35–10.50 kΩ" (APS2 resistance) recorded as-is with correction note.
- Table extraction: PyMuPDF `find_tables` validated on specification pages of both manuals; FULL_TEXT preserves tables in reading order (row-major text).

## 6. Verification actions performed

1. Full text extraction of all1052 pages → `*_FULL_TEXT.md` (page markers include chapter + printed page).
2. Coordinate-level pin/color association on all four diagram sheets; tie-break logic unit-tested against a rendered overlay (labels→pins verified visually).
3. Cross-year ECM color corroboration (offsets +26/+52).
4. Ch.7 continuity tables cross-checked against diagram colors (TPS6/6, APS6/6).
5. DTC tables transcribed from both self-diagnosis pages and compared code-by-code.
6. Specification values transcribed twice (spec chapter + inspection procedures) and reconciled — discrepancies (e.g., ignition timing form, compression pressure) recorded in `MODEL_DIFFERENCES.md` rather than averaged.
7. Zero-text pages inspected for hidden content (0 drawings/images → truly blank).

## 7. Output file checklist

| File | Exists | Size class |
|---|---|---|
| `2005_FULL_TEXT.md` | ✅ | ~1.13 MB (all704 pages) |
| `2010_FULL_TEXT.md` | ✅ | ~381 KB (all348 pages) |
| `2005_WIRING_DIAGRAMS.md` | ✅ | full legend + pin tables + subsystem diagrams |
| `2010_WIRING_DIAGRAMS.md` | ✅ | full legend + pin tables + documented circuits |
| `ECU_PINOUTS.md` | ✅ | unified 86-terminal cross-year table |
| `SENSOR_SPECIFICATIONS.md` | ✅ |16 sections, both years |
| `ACTUATOR_SPECIFICATIONS.md` | ✅ |12 sections, both years |
| `DTC_REFERENCE.md` | ✅ | code tables + checking steps + symptom tables |
| `ELECTRICAL_SYSTEMS.md` | ✅ | system overview + Mermaid power/ignition diagrams |
| `MODEL_DIFFERENCES.md` | ✅ | tagged CONFIRMED / MISSING-INFO / PRESENTATION |
| `FIGURE_AND_TABLE_INDEX.md` | ✅ | curated key tables + per-page section map |
| `DOCUMENT_COVERAGE_REPORT.md` | ✅ | this file |
| `technical_facts.json` | ✅ | machine-readable facts with source refs + SHA-256 |
| `PRIMARY_MODEL_HANDOFF.md` | ✅ | entry point for the primary model |

## 8. Residual gaps (explicit)

1. **2005 Trouble Analysis Chart matrix cells** (which trouble mode × which check element) are graphical dots — not extracted; re-render PDF 678–681 if required (`UNKNOWN`).
2. **Connector-chart letters** on the2005 fold-out are vector outlines — mapping is position-based (`INFERRED`), visually corroborated for the main strips.
3. **Joint coupler 1–3 routing** (2010) not traced point-to-point (`UNKNOWN`).
4. **2005 steering sensor lead colors** not published (`UNKNOWN`).
5. **ECU internal behavior** (code thresholds, calibration, freeze-frame definitions) is not in service manuals (`UNKNOWN` by design).
6. Non-English (FR/DE/ES) content of the2005 manual is preserved verbatim in FULL_TEXT but not independently translated in the derived reports (English used as analysis language).
