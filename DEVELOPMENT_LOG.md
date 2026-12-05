# Development Log

## 2026-12-01 — Phase 0 discovery

- Inspected protected corpus: `Sport.MPC`, `VX1100`, `VX1100.MPC`, `VX1100_2`, `VX1100_burnt`.
- Calculated SHA-256 values; found one exact duplicate pair: `VX1100.MPC` and `VX1100_burnt`.
- Audited host OS, CPU, RAM, disks, language runtimes, and tool availability.
- Saved byte/entropy/string observations to `workspace/reports/dump_inspection.json`.
- Decided to locate the project outside the protected corpus at `C:\Users\NFogmann\Documents\YEFL`.

## 2026-12-01 — Core implementation

- Created Python package modules for paths, hashing, BIN/Intel HEX/S-record parsing, entropy, strings, comparisons, vector heuristics, SQLite persistence, corpus import, analysis storage, reporting, and environment inspection.
- Created `yefl/cli.py` with CLI-first commands and JSON output.
- Added synthetic firmware fixtures and generator for deterministic parser/analysis tests.
- Added unit/integration tests for formats, binary primitives, database behaviour, corpus scanning, safe patch/restore, CLI exit codes, and Ghidra guards.

## 2026-12-01 — Test corrections

- Fixed Intel HEX EOF record handling and extended linear address base calculation.
- Fixed S-record checksum calculation.
- Fixed duplicate grouping so byte-identical paths under one hash are reported as duplicates.
- Fixed revision relation result schema and shared-prefix detection.
- Fixed vector selection so 16-bit attempts are retained but not chosen as primary.
- Fixed tests to account for JSON-encoded database fields and UTF-16LE string boundaries.
- Result: 24 tests pass.

## 2026-12-01 — Real corpus analysis

- Ran `corpus scan` against the protected source directory without modifying originals.
- Indexed 5 files as 4 unique firmware records; generated corpus Markdown/JSON/CSV reports.
- Ran `firmware analyze` and `architecture identify` for all unique records.
- Observed 52/128 plausible 32-bit big-endian vector-like entries in the 512 KiB images and 0/128 in the 81,984-byte images.
- Added a `CANDIDATE` M32R-family hypothesis based on public aftermarket 512 KB/6D3 evidence plus local image characteristics; global architecture result remains `UNKNOWN`.
- Updated analysis to report non-fill repeated quadgrams rather than only `FFFFFFFF`.

## 2026-12-01 — Public research and Ghidra

- Completed public-only research on 6D3 fitment, ECU supplier, M32R-family context, memory-size evidence, and Ghidra processor support.
- Downloaded Ghidra 12.1.4 and verified headless analyzer operation on a synthetic fixture only.
- Created `tools/ghidra_scripts/YEFL_ExportInventory.java` and `yefl/ghidra.py`.
- Added `ghidra status`, `ghidra verify-synthetic`, and guarded `ghidra analyze` CLI commands.
- Confirmed bundled Ghidra has no core M32R processor module.

## 2026-12-01 — Documentation and repository hygiene

- Added `AGENTS.md`, `PROJECT_STATUS.md`, `NEXT_TASK.md`, `DECISIONS.md`, `KNOWN_ISSUES.md`, `RESEARCH_INDEX.md`, `RESOURCE_MANAGEMENT.md`, and refreshed `README.md`.
- Added `.gitignore` for generated databases/reports and large tool downloads.
- Installed Git 2.56.1 via winget for version control.
- Rechecked protected source hashes after all operations; all five hashes remain unchanged.
- Initialized the Git repository and created commit `b0dfd09` with 43 project files.

## 2026-12-02 — M32R tooling validation and real-firmware correlation

- Recorded full provenance for the isolated `ripnet/ghidra-m32r` module in `research/M32R_SLEIGH_PROVENANCE.md`, including commit, language ID (`m32r:2:default`), and file hashes.
- Created a 12-byte synthetic M32R fixture from documented instruction encodings and added `ghidra verify-m32r`, which checks `NOP`, `ADD`, `ADDI`, `LD24`, and `JMP` against the Renesas manual.
- Added `yefl/m32r.py` with an independent 32-bit `BRA` decoder, mixed BRA/pointer table classification, and correlation against stored Ghidra inventories.
- Added `--target`, `--use-vector-targets`, and image-range filtering to the Ghidra path; targeted disassembly now forwards explicit and vector-derived addresses.
- Ran a guarded Ghidra experiment on `FW-F1ABD4C9AC6B` (`VX1100.MPC`, 21 vector targets): 657 functions, 20,000 exported instructions, 94/128 `BRA` words, reset `0x0 -> BRA 0x200`, coherent reset/init sequence, 14 `PUSH R14` targets, and 6 complete `PUSH`/`RET` bodies.
- Ran a deterministic 512 KiB random control with the same module and settings: 16 tiny fragments, 26 instructions, 1 `BRA`, 0 pointer candidates, no reset target. This supports decoder specificity but is not a cross-architecture proof.
- Updated `architecture identify` to correlate vector structure with the stored `ghidra_inventory`; the instruction set is now `IDENTIFIED` as M32R big-endian, `mcu` remains `null`, the memory map remains `CANDIDATE`, and native emulation remains blocked.
- Documented the experiment, control, confidence table, and limitations in `research/M32R_REAL_FIRMWARE_CORRELATION.md`.
- Added regression tests for `BRA` decoding, vector classification, correlation promotion gates, random-byte rejection, Ghidra target forwarding, vector-target extraction, CLI target parsing, and synthetic M32R verification. Result: 37 tests pass.

## 2026-12-02 — Recovery of undocumented work and firmware identification

- Recovered an undocumented prior analysis pass (`workspace/analysis/inspect.py`, `deep1.py`, `deep2.py`) that had run after the last commit but was never recorded. No source file was modified by that pass.
- Located the embedded part-number block at `0x3FF64`: `VX1100.MPC` = `6D38591AB0`, `Sport.MPC` = `6BU8591A00`. Both are ten-character ASCII strings in Yamaha ECU part-number format.
- Located an ASCII identifier at the last six bytes (`0x3FFFA`): `HAD124` in `VX1100.MPC`, `HAD187` in `Sport.MPC`. This supports `0x3FFFA` as an identifier field; its exact semantics remain `CANDIDATE`.
- Cross-checked the strings against public Yamaha parts listings: `6D3-8591A-B0` and `6BU-8591A-00` are both VX1100 ECU assemblies from different model-year ranges. `Sport.MPC` is therefore a 6BU image and must not inherit the 6D3 map.
- Quantified the 81,984-byte pair: 80,927 differing bytes, identical first 10 bytes, identical final 489 bytes starting at `0x13E57`, entropy 7.9975. Interpretation remains `UNKNOWN`.
- Found an invalid 107,769,856-byte Ghidra 12.2 download left by the interrupted session; renamed it `*.zip.partial` and recorded the failure. Current public Ghidra still has no core M32R module, so 12.1.4 remains in use.
- Created the missing persistent-state files (`SESSION_STATE.md`, `FIRMWARE_MODIFICATION_LOG.md`), the `history/` tree, and `research/FIRMWARE_IDENTIFIERS.md`.
- Verification: 37 tests pass, SQLite `quick_check` ok, all five source hashes unchanged.

## 2026-12-02 — Guarded M32R correlation for `Sport.MPC` (6BU)

- Ran `ghidra analyze FW-5675CD818B25` with `m32r:2:default`, 21 vector-derived targets, and `--acknowledge-unverified`. Result: 663 functions, 20,000 exported instructions, 21 targeted disassemblies, raw inventory confidence `UNKNOWN`.
- Verified the inventory metadata records the Sport SHA-256 (`5675cd81…`) and its own timestamp; instruction totals differ from the 6D3 run (663 vs 657 functions, 191 vs 192 `PUSH R14`, 358 vs 353 `RET`), so the payload was not reused.
- `architecture identify` now reports `IDENTIFIED` M32R big-endian for Sport, with the same 94/128 `BRA` layout, `0x0 -> BRA 0x200`, 14 `PUSH R14` targets, and 6 complete `PUSH`/`RET` bodies.
- Established that the two 512 KiB images are byte-identical through `0x22D` (first difference at `0x22E`), so the shared boot/vector prefix cannot independently prove the differing 6BU bodies; that portion stays `CANDIDATE`.
- Replaced a 6D3-specific evidence sentence in `analysis.py` with a neutral 6D3/6BU wording so the generated hypothesis no longer implies Sport is a 6D3 part. Tests still pass (37).
- Added `research/M32R_SPORT_CORRELATION.md` with the comparison table, metadata checks, and confidence boundaries.

## 2026-12-02 — Independent M32R decoder cross-check

- Built `tools/m32r_decoder_crosscheck.py`, an independent decoder for the documented M32R encodings, sourced from the Renesas M32R Family Software Manual and the binutils/CGEN instruction table (not the SLEIGH module).
- Compared the decoder with every Ghidra inventory row in the documented subset across both 512 KiB images: 30,726 checked (15,383 VX1100, 15,343 Sport), 0 disagreements across 22 mnemonics.
- Verified the requested instructions explicitly: `LDI`, `MVTC`, `LD24`, `ST`, `STB`, `BL`, `PUSH`/`POP`, plus the ten most frequent decoded instructions and the shift forms.
- The first runs found 171 shift mismatches and 768 PUSH/POP mismatches. Both were traced to the checking code, not Ghidra: the shift sub-opcode was read from the wrong bit position, and `R14` was compared against an `lr` alias. Fixed; no Ghidra result changed.
- Added `tests/test_decoder_crosscheck.py` pinning the documented encodings and both bug classes; the suite is now 42 tests, OK.
- Documented method, encodings, results, and the 76.8% coverage limit in `research/M32R_DECODER_CROSSCHECK.md`.
- Confidence: decoder agreement for the checked subset is `VERIFIED`; the unchecked 23% of sampled rows and instruction-boundary detection remain `CANDIDATE`.

## 2026-12-02 — 6BU/6D3 body comparison

- Added `tools/m32r_body_compare.py`, which compares the two 512 KiB images outside their shared `0x22E` prefix using the stored Ghidra inventories and the raw bytes.
- Result: 657/663 function entries, 187 shared entries, 140 byte-identical shared bodies, mean shared-body identity 0.9475.
- 47 shared bodies differ; 43 (6D3) and 42 (6BU) are complete `PUSH` … `RET` functions, and 46 of 47 contain a `RET` in both images.
- Every `BL` target lands on a discovered function entry: 830/830 in 6D3, 816/816 in 6BU.
- Instruction mix over 19,948 rows after the prefix has cosine similarity 0.9998 between the images.
- Raised "differing 6BU code is M32R" from `CANDIDATE` to `IDENTIFIED`. Instruction boundaries remain `CANDIDATE` because they still come from the SLEIGH module.
- Added `tests/test_body_compare.py`; the suite is now 48 tests, OK.
- Documented method, results, and limits in `research/M32R_BODY_COMPARISON.md`; updated the Sport correlation note's caveat.

## 2026-12-02 — Decoder extended to ADDI/CMP/CMPI/branch family

- Extended `tools/m32r_decoder_crosscheck.py` to `ADDI`, `CMP`, `CMPI`, `BEQ`, `BNE`, `SETH`, `BEQZ`, `BNEZ`, `BC`, `BNC`, `BRA`, `BL` (8- and 24-bit forms), `BGEZ`, `BGTZ`, `BLEZ`, `BLTZ`.
- Coverage rose from 30,726 to 35,022 checked instructions (87.6% of 40,000 sampled rows); 0 disagreements.
- Found and fixed two latent bugs in the new branch forms: the register operand lives in `r2` (not `r1`), and `LDI` simm16 uses op1 `0x9` (not `0x8`). Both were fixed before any Ghidra result changed; no Ghidra result changed.
- Added pinning tests in `tests/test_decoder_crosscheck.py`; the suite is now 49 tests, OK.
- Updated `research/M32R_DECODER_CROSSCHECK.md` with the new table, counts, and 12.4% residual coverage.

## 2026-12-02 — Decoder extended to remaining ALU/memory/control instructions

- Extended `tools/m32r_decoder_crosscheck.py` to `ADD`, `AND`, `OR`, `SUB`, `NOT`, `MUL`, `SLL`, `XOR`, `SUBX`, `CMPU`, `ADD3`, `OR3`, `XOR3`, `LDB`, `LDH`, `JL`, `JMP`, `RET`, `RTE`, `DIV`.
- Coverage rose from 35,022 to 39,347 checked instructions (98.4% of 40,000 sampled rows); 0 disagreements. All 54 sampled mnemonics are now covered.
- Fixed the ADD3 register count (Ghidra prints both operands) and LDB/LDH signed displacements.
- Added pinning tests; the suite is now 50 tests, OK.
- Updated `research/M32R_DECODER_CROSSCHECK.md` with the final table, counts, and 1.6% residual coverage.
- Integrated the verified Yamaha VX1100 service-manual research (1,052 pages, 2005 + 2010) under `reference/manuals/processed/`: ECU pinouts, sensor/actuator specs, DTCs, wiring diagrams, model differences, `technical_facts.json` (67 facts, 18 DTCs, source SHA-256). All documented ambiguities preserved as `UNKNOWN`.
- Examined the eight low-identity shared function bodies (see `research/M32R_BODY_COMPARISON.md` §8): mix of Ghidra boundary artefacts (tiny stub vs real function at the same entry) and genuine calibration differences. No contradiction with the M32R `IDENTIFIED` result.

## 2026-12-02 — 81,984-byte image pair analysis

- Analyzed `VX1100` and `VX1100_2` (81,984 bytes each): near-uniform entropy 7.9975, 256 distinct byte values, no standard magic, no zlib/raw-deflate, no periodicity (autocorrelation ≈ 1/256).
- Shared regions: 10-byte prefix, a 59-byte run (with a repeating 4-byte pattern `16 8b 45 a2`), and a 489-byte suffix; 80,927 differing bytes with near-uniform XOR (255 distinct values).
- Documented in `research/EIGHTY_ONE_KB_IMAGES.md`. Interpretation remains `UNKNOWN` (encrypted vs random cannot be distinguished); no decryption attempted.
- Updated `RESEARCH_INDEX.md` with the analysis entry.

## 2026-12-02 — Memory-map hypothesis store (`maps` command group)

- Added `yefl/maps.py` with a SQLite-backed versioned hypothesis store: `add`, `list`, `show`, `revise`, `reject`, `seed`.
- Added the `memory_map_hypothesis` table to the schema (auto-created on existing databases).
- Added the `maps` CLI command group with all six subcommands.
- Seeded 10 observed-address hypotheses for each of 6D3 (`VX1100.MPC`) and 6BU (`Sport.MPC`), including the shared boot prefix (`VERIFIED`), the `0x3FFFA` identifier field (`IDENTIFIED`), and the high-address operands (`CANDIDATE`).
- Added `tests/test_maps.py` (6 tests). The suite is now 56 tests, OK.
- Updated `README.md` command table and persistent state documents.
## 2026-12-02 - Model-based simulation interface

- Added `yefl/simulation.py` defining `Signal`, `CalibrationTable`, `SimulationInput`, `SimulationOutput`, `SimulationModel`, plus `load_input`/`validate_input` and a `BOUNDARY_STATEMENT`.
- Added `simulate` CLI group (`describe`, `validate`) and `research/MODEL_BASED_SIMULATION_DESIGN.md`.
- Added `tests/test_simulation.py` (8 tests). The suite is now 64 tests, OK.
- The interface consumes named signals and calibration tables only; it does not execute firmware. Native emulation remains blocked.

## 2026-12-02 - Source-backed hardware interface map

- Created `research/HARDWARE_INTERFACE_MAP.json` (52 documented pins, 12 signals, connector mapping, unresolved list, firmware correlation explicitly `NOT_ATTEMPTED`).
- Created `research/HARDWARE_INTERFACE_MAP.md` and `research/ECU_SIGNAL_CORRELATION.md`.
- No firmware offsets, register addresses, or peripheral assignments were fabricated; all correlations remain `UNKNOWN`.
- Added `tests/test_hardware_map.py` (9 tests). The suite is now 73 tests, OK.

## 2026-12-02 - Model-based simulation models (TPS/fuel-pressure/pickup)

- Added `yefl/simulation_models.py` with `TPSOperatingWindowModel`, `FuelPressureRangeModel`, `PickupPeakVoltageModel` using documented limits (VERIFIED confidence) from the service manuals.
- Added CLI `simulate list` and `simulate run`; updated `simulate describe` to list models.
- Added `tests/test_simulation_models.py` (12 tests). The suite is now 85 tests, OK.
- No firmware execution; native emulation remains blocked.

## 2026-12-02 - Firmware signal correlation (no new correlations)

- Updated `research/ECU_SIGNAL_CORRELATION.md` with the firmware-side reset/init sequence (0x200-0x22E): high-address operands 0x800004, 0x807F54, 0x807FF4, 0x807FF8, 0x808000 with inferred roles (stack pointer, frame pointer base, register) at CANDIDATE confidence.
- Updated `research/HARDWARE_INTERFACE_MAP.json` firmware_correlation section with the reset/init sequence; status remains NOT_ATTEMPTED for pin-to-address mapping.
- No pin-to-firmware-address correlations claimed. All service-manual ambiguities preserved.

## 2026-12-02 - Firmware peripheral access candidate map

- Created `research/FIRMWARE_PERIPHERAL_ACCESS.md` documenting the reset/init high-address operands (0x800004, 0x807F54, 0x807FF4, 0x807FF8, 0x808000) and the ~104 functions that reference 0x80xxxx addresses.
- No pin-to-firmware-address correlations claimed; all remain `CANDIDATE`/`UNKNOWN`.
- Updated `research/ECU_SIGNAL_CORRELATION.md` and `research/HARDWARE_INTERFACE_MAP.json`.

## 2026-12-02 - Firmware function candidate inspection

- Created `research/FIRMWARE_FUNCTION_CANDIDATES.md` inspecting the top high-address-access functions (0x24BC, 0x036C, 0xD9A0, 0xA594, 0xB8D0, 0xC2F0).
- 0x24BC: configuration/flag initialisation; 0x036C: calibration table lookup; 0xD9A0: large control routine; others: table iteration.
- No function mapped to a documented sensor/actuator/pin. All correlations remain `UNKNOWN`.

## 2026-12-02 - Simulation models expanded (ECT, MAP/IAT, fuel-pump)

- Added ECT resistance, MAP input voltage, IAT resistance, and fuel-pump specification models to `yefl/simulation_models.py` using documented limits (VERIFIED confidence).
- Fuel-pump model validates pressure + input voltage only; explicitly warns that pump command/control behavior is undocumented.
- Added 1-D linear interpolation helper to `yefl/simulation.py`.
- Added `tests/test_simulation_models_extra.py` (15 tests). The suite is now 103 tests, OK.
- No firmware execution; native emulation remains blocked.

## 2026-12-02 - Firmware sensor and diagnostic routine correlation

- Created `research/DTC_DATABASE.md` (structured DTC inventory: common codes, year-specific codes 48/252/253, fail-safe behavior).
- Created `research/FIRMWARE_SENSOR_PROCESSING.md` and `research/FIRMWARE_DIAGNOSTIC_CANDIDATES.md`.
- Candidate functions 0x24BC, 0x036C, 0xD9A0, 0xA594, 0xB8D0, 0xC2F0 inspected; no sensor/actuator/pin or DTC correlation established.
- All correlations remain `UNKNOWN`. No firmware addresses fabricated.

## 2026-12-02 - Fault injection framework

- Added `yefl/faults.py`: deterministic electrical-consequence layer (open circuit, short to ground/supply, out-of-range, stuck, drift) with `Fault`, `FaultResult`, `apply_fault`, `apply_faults`.
- Added CLI `simulate fault` and `tests/test_faults.py` (10 tests). The suite is now 113 tests, OK.
- Fault injection preserves the separation between physical fault, electrical consequence, sensor output, and DTC interpretation.
- No stochastic behavior; no firmware execution.

## 2026-12-02 - Utility function identification (interrupt context save/restore)

- Identified `0x0002D4` (28 bytes, fan-in 83) as an interrupt-disable + context-save routine operating on a software stack at `0x80BFF8`.
- Identified `0x0002F0` (24 bytes, fan-in 83) as the paired context-restore routine.
- `0x0019F0` (18 bytes, fan-in 10) is a bit-field helper (candidate utility).
- `0x003F000` (18 bytes, fan-in 51) is an unknown utility (not in sampled region).
- Added `0x80BFF8` software-stack hypothesis to the `maps` store for both 6D3 and 6BU.
- Updated `research/FIRMWARE_FUNCTION_CANDIDATES.md` §6.

## 2026-12-02 - Simulation models expanded (APS, cam, stator, speed, ignition, injector, thermoswitch, oil pressure, fuel sender)

- Added 9 new documented-spec models to `yefl/simulation_models.py`: APS voltage, cam position sensor, stator peak voltage, speed sensor pulse, ignition coil resistance, injector coil resistance, thermoswitch continuity, oil pressure switch, fuel sender resistance.
- Added `tests/test_simulation_models_extra2.py` (27 tests). The suite is now 143 tests, OK.
- No firmware execution; native emulation remains blocked.

## 2026-12-02 - Simulation models expanded (steering, slant, stator resistance)

- Added `SteeringSensorInputVoltageModel` (2010 only, 4.75-5.25 V), `SlantDetectionSwitchModel` (2005 only, 4.18-5.10 V), `StatorResistanceModel` (0.23-0.29 ohm, both years).
- Added `tests/test_simulation_models_extra3.py` (9 tests). The suite is now 151 tests, OK.
- No firmware execution; native emulation remains blocked.

## 2026-12-02 - Simulation models expanded (buzzer, remote receiver, starter cranking)

- Added `BuzzerInputVoltageModel` (11.0-12.0 V), `RemoteControlReceiverModel` (11-13 V 2005 / 11-12 V 2010), `StarterCrankingLimitModel` (30 s limit).
- Added `tests/test_simulation_models_extra4.py` (7 tests). The suite is now 158 tests, OK.
- No firmware execution; native emulation remains blocked.

## 2026-12-02 - Candidate function cross-variant comparison

- Created `research/CANDIDATE_FUNCTION_CROSS_VARIANT.md`: 0x036C and 0x24BC have identical instruction counts and constant sets in both variants; 0xD9A0 not sampled in 6BU (sampling gap). No sensor correlation established.
- Updated `research/FIRMWARE_FUNCTION_CANDIDATES.md` section 9 with body inspection of 0x036C, 0xD9A0, 0x24BC.

## 2026-12-03..05 — YDS 1.33 application reverse engineering (Phases 14–25)

- Pivoted the active research track from M32R firmware deep-RE to the installed
  Yamaha Diagnostic System 1.33 Windows application. Firmware findings remain
  valid and are retained.
- Completed installed-software inventory, PE details, Frida 17.30.1 startup
  tracing, and Ghidra headless analysis (10,750-function database). Raw traces,
  decompiled code, and function indexes are kept local and untracked.
- Traced the registry `DataPath`/`DBPath` chain, device `\\.\YDISDevice0`
  (VID `06D3` / PID `2802` via `ISO_adap.sys`), and serial COM1/COM2 fallback.
  `SESPEC.DLL` is a single-export formatting helper.
- Established that YDS reads every shipped DB file in full and copies the tree
  to `C:\Users\Public\Documents\YDIS\DB`.
- Per-phase details are in `research/yds/PHASE_14_HANDOFF.md` …
  `PHASE_24_HANDOFF.md`, `DYNAMIC_FILE_ACTIVITY.md`, and
  `YDS_LOADER_REVERSE_ENGINEERING.md`.

## 2026-12-05 — YDS database container recovered (Phase 26)

- Discovered the real DB corpus: 40 `*.dbf` files (12 `Comm` + 28 `Sys`) under
  `C:\Program Files\YDS\InstImage\DB`, duplicated byte-for-byte under
  `C:\Users\Public\Documents\YDIS\DB`.
- Established a common 80-byte header across all 40 files: filename[12],
  tag1[10], tag2[10], code[7], flags[5], date[9], version[8], zero[4],
  description[15]. The filename field matched the on-disk name in 40/40 files.
- Recovered the fixed-record container from offset `0x50`:
  `record_count`, `record_size`, `field_count`, `descriptor_size=6`; then
  `field_count × 6` descriptors `(u16 id, u16 offset, u16 length)`; then
  `record_count × record_size` records; optional 2-byte `0xFFFF` terminator.
- The exact size equation holds for 37/40 files. All 28 `Sys` files use
  `record_size=64`, `field_count=37`, and the same descriptors.
- Decoded text records as `u16 id` + fixed-width text encoded as 7-bit ASCII
  with bit 7 set (`0xA0` space, `0xAA` = `*`). Verified `Engine speed`,
  `Fuel pressure (5.010.8)`, `r/min`, `MPa`, `%5.1f`, `ON/OFF`, message strings.
- Found three non-conforming files: `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf`.
  `SEMap.dbf` contains little-endian float32 tables (descending 99, 95, 91, …
  with a 20-byte stride), a `CANDIDATE` calibration/breakpoint map.
- `REJECTED` the earlier "82-byte primary + 8-byte secondary + N×12 entries"
  model as a file-container description; it does not fit the shipped file
  sizes. Corrected the stale local `DATABASE_FORMAT.md` / `DATABASE_PARSER.md`
  notes and recorded the correction in the canonical report.
- Added `tools/yds_db.py` (read-only, stdlib-only parser and CLI) and
  `tests/test_yds_db.py` (14 tests: 11 synthetic-fixture, 3 real-corpus
  assertions skipped when YDS is absent). Full suite: 219 tests, OK.
- Added `research/yds/YDS_DB_CONTAINER_FORMAT.md` with evidence, worked size
  equations, confidence labels, and open questions.
- Added the 81,984-byte exclusion rule to `AGENTS.md` and `.gitignore` rules to
  keep raw YDS artifacts local.

## 2026-12-05 — YDS DB record-id conventions

- Corrected the text encoding model: `0xAA` is **not** padding; it decodes to
  `*` and forms placeholder rows with id `0`. At least one digit is stored as
  plain ASCII (`0x31`), so masking bit 7 is the robust decode rule. `0xA0` is
  space. See `research/yds/YDS_DB_CONTAINER_FORMAT.md` §4.
- Identified a consistent `id = 0xFFFF` **terminator record** inside text
  tables, distinct from the optional 2-byte `0xFF 0xFF` file trailer.
- Mapped the deterministic id ranges: `SEUnit` `0..22`, `SEForm` `0..16`,
  `SEConv` `0..69` with ids `26..32` absent, `SEItem` `0..369` plus terminator.
- `SEConv` bodies are formula strings over `X` (`X*25`, `X-30`, `X/10`,
  `X/100*2.237`, …), `VERIFIED` as file contents and `CANDIDATE` as evaluation
  or display expressions.
- `SESwitch` uses a high-byte namespace (`0x1001..0x1006`) for labelled states
  in addition to ids `1..3`; the namespace meaning is `UNKNOWN`.
- Updated the parser (`is_terminator`, `is_placeholder`), tests (now 14 in
  `tests/test_yds_db.py`; full suite 219, OK), and the canonical report.

## 2026-12-05 — YDS `Sys` record semantics (Phase 27)

- Cross-referenced every one of the 2,334 shipped `Sys` records against the
  `Comm` id sets. `f4` → `SEItem` 2,106/2,106; `f8` → `SEForm` 1,346/1,346;
  `f9` → `SEUnit` 1,504/1,504; `f24..f31` → `SEBit` 898/922.
- Resolved the polymorphic `f7`: numeric rows (`f8` present) point at
  `SEConv`, status/header rows (`f7 >= 0x1000`) at `SEBit`, action rows at
  `SEAct`. Rates are 99.11% / 100% / 100%; the 12 numeric misses are all the
  skipped `SEConv` id `32`.
- Confirmed `SEConv` formulas against paired name/unit rows: engine speed
  `X`, battery `X/10`, TPS `X*5/1024`, water temp `X-40`, road speed
  `X/100*3.6` and `X/100*2.237`.
- Confirmed `SEBit` grammar: `2818` → `SEItem` (63/63 distinct), `2821..2823`
  → `SEMess` (45/45, 20/20, 24/24), `2819` → `SESwitch`.
- Rejected the earlier "`f5` is a linear ECU frame offset" idea: values are
  a small source/selector byte that varies by model and is often `0xFF`.
  `f36`/`f37` read as a raw display range for some rows (`CANDIDATE`).
- Added `load_comm_tables`, `decode_sys_record`, `field_value` and a
  `--decode-sys` CLI to `tools/yds_db.py`; added 7 tests (now 21 in
  `tests/test_yds_db.py`; full suite 226, OK).
- Added `research/yds/YDS_DB_RECORD_SEMANTICS.md` with the field map,
  referential-integrity table, row taxonomy and remaining unknowns.
