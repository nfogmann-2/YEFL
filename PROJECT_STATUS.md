# Project Status

**As of:** 2026-12-05
**Workspace:** `C:\Users\NFogmann\Documents\YEFL`
**Protected corpus:** `C:\Users\NFogmann\Documents\DUMPS` (read-only)
**HEAD:** `89b9fa1` (+ Phase 27 working-tree changes)
**Tests:** 226, OK

## Overall phase

YEFL is in Phase 27. The M32R-family instruction set is `IDENTIFIED` for both
512 KiB images (6D3 `VX1100.MPC`, 6BU `Sport.MPC`), but the exact MCU, memory
map, peripheral semantics, and reset behaviour remain unverified, so native
emulation is blocked. The active track is reverse engineering of the Yamaha
Diagnostic System (YDS) 1.33 Windows application: its installed components,
device chain, startup behaviour, and shipped database corpus.

## YDS reverse engineering (Phases 14–27)

- Installed-software inventory, PE details, and runtime component inventory.
- Frida 17.30.1 startup tracing established that YDS reads all shipped DB files
  in full and copies them to `C:\Users\Public\Documents\YDIS\DB`.
- Ghidra headless analysis produced a 10,750-function YDS database; raw
  decompilation and indexes stay local/untracked.
- Registry `DataPath`/`DBPath` chain, device `\\.\YDISDevice0`
  (VID `06D3`/PID `2802` via `ISO_adap.sys`), and serial COM1/COM2 fallback
  identified.
- `SESPEC.DLL` is a single-export formatting helper.
- **Database corpus recovered:** 40 `*.dbf` files (12 Comm + 28 Sys), duplicated
  under `C:\Program Files\YDS\InstImage\DB` and `C:\Users\Public\Documents\YDIS\DB`.
- **Common 80-byte header `VERIFIED` in 40/40 files.**
- **Fixed-record container `VERIFIED` in 37/40 files:**
  `record_count`, `record_size`, `field_count`, `descriptor_size=6`, then
  6-byte `(id, offset, length)` descriptors, then fixed-size records, then an
  optional 2-byte `0xFFFF` terminator.
- Text encoding is ASCII with bit 7 set (`0xA0` space, `0xAA` = `*`);
  `CANDIDATE` but matches human-readable item/unit/message strings.
- The earlier "82-byte primary + 8-byte secondary + N×12 entries" model is
  `REJECTED` as a file-container description.
- Parser: `tools/yds_db.py`; tests: `tests/test_yds_db.py`;
  report: `research/yds/YDS_DB_CONTAINER_FORMAT.md`.
- **`Sys` record semantics `IDENTIFIED`:** all 2,334 records share 37 fields;
  `f4`→`SEItem` 2,106/2,106, `f8`→`SEForm` 1,346/1,346, `f9`→`SEUnit`
  1,504/1,504, `f24..f31`→`SEBit` 898/922, and the polymorphic `f7` resolves
  to `SEConv` (numeric), `SEBit` (status) or `SEAct` (action) at 99.11%/100%/100%.
  Report: `research/yds/YDS_DB_RECORD_SEMANTICS.md`; decoder CLI:
  `python tools/yds_db.py --decode-sys`.
- **`SEConv` formulas confirmed** against paired item/unit rows (engine speed
  `X`, battery `X/10`, TPS `X*5/1024`, water temp `X-40`, road speed
  `X/100*3.6`/`X/100*2.237`).
- `f5`, `f36`/`f37`, flag bytes, `SEAct` link meaning and the three
  non-conforming files remain `CANDIDATE`/`UNKNOWN`.

## Completed

- Environment audit: Windows 10 build 19045 x64, AMD Ryzen 5 5600, 12 logical CPUs, 63.93 GiB RAM, Python 3.15.0, Java 21.0.12.1, Node 24.22.0, npm 11.19.1, winget 1.29.380.
- Git 2.56.1 installed at `C:\Program Files\Git\cmd\git.exe`; a fresh shell may be needed for `PATH` discovery.
- No .NET SDK, `gcc`, or `cl` is installed. .NET runtimes 8/9/10 are present.
- Ghidra 12.1.4 downloaded to `tools/downloads/` and extracted to `tools/ghidra/ghidra_12.1.4_PUBLIC/`; both are Git-ignored.
- Headless Ghidra verified on a synthetic fixture with `YEFL_ExportInventory.java`; this proves the pipeline only, not ECU architecture.
- Core Python modules: paths, utilities, BIN/Intel HEX/S-record parsing, binary primitives, SQLite persistence, corpus management, analysis heuristics, environment audit, reporting, Ghidra integration, M32R structural correlation, CLI.
- CLI groups: `environment`, `corpus`, `firmware`, `architecture`, `ghidra`, `binary`, `report`, `project`.
- `maps` hypothesis store implemented (`yefl/maps.py`, `maps` CLI group) with versioned revisions, evidence, confidence, competing hypotheses, and seed data for observed addresses.
- Source-backed hardware interface map created (`research/HARDWARE_INTERFACE_MAP.json/.md`, `research/ECU_SIGNAL_CORRELATION.md`): 58 documented pins, 12 signals, connector mapping, 10 unresolved ambiguities preserved. No firmware correlations claimed. Added `tests/test_hardware_map.py` (9 tests).
- Model-based simulation interface defined (`yefl/simulation.py`, `simulate` CLI group, `research/MODEL_BASED_SIMULATION_DESIGN.md`): named signals + calibration tables, no firmware execution. Added `tests/test_simulation.py` (8 tests).
- YEFL Workbench MVP (`yefl/workbench/`, PySide6): Function Analysis vertical slice with firmware selection, function browsing, search, disassembly view, callers/callees/memory refs, properties. Core API (`yefl/core.py`) shared by CLI and GUI. Added `tests/test_core.py` (11 tests) and `tests/test_workbench.py` (3 tests). Architecture doc: `research/YEFL_WORKBENCH_ARCHITECTURE.md`.
- Model-based simulation models implemented (`yefl/simulation_models.py`): TPS operating window, fuel-pressure range, pickup peak voltage (documented limits, VERIFIED confidence). Added `tests/test_simulation_models.py` (12 tests). CLI: `simulate list`, `simulate run`.
- Simulation models expanded: ECT resistance, MAP input voltage, IAT resistance, fuel-pump specification (pressure + input voltage, with explicit note that pump control behavior is undocumented). Added `tests/test_simulation_models_extra.py` (15 tests) and 1-D interpolation helper. Total 103 tests.
- Simulation models expanded again: APS voltage, cam position sensor, stator peak voltage, speed sensor pulse, ignition coil resistance, injector coil resistance, thermoswitch continuity, oil pressure switch, fuel sender resistance. Added `tests/test_simulation_models_extra2.py` (27 tests). Total 143 tests.
- Fault injection framework (`yefl/faults.py`): deterministic electrical-consequence layer. Added `tests/test_faults.py` (10 tests).
- Simulation models expanded again: steering sensor input voltage, slant detection switch, stator resistance. Added `tests/test_simulation_models_extra3.py` (9 tests). Total 151 tests.
- Simulation models expanded again: buzzer input voltage, remote control receiver voltage, starter cranking limit. Added `tests/test_simulation_models_extra4.py` (7 tests). Total 158 tests.
- Fault injection framework (`yefl/faults.py`): deterministic electrical-consequence layer (open circuit, short to ground/supply, out-of-range, stuck, drift) with `apply_fault`/`apply_faults`. CLI: `simulate fault`. Added `tests/test_faults.py` (10 tests).
- 172 tests pass.
- Real corpus indexed: 5 files, 4 unique hashes, 1 exact duplicate group, 2 candidate prefix relationships.
- All 4 unique images analysed and architecture reports generated.
- Isolated community M32R SLEIGH module recorded and validated on documented synthetic instruction bytes (`ghidra verify-m32r`).
- Guarded real-firmware Ghidra experiment on `FW-F1ABD4C9AC6B`; raw inventory stored as `UNKNOWN`, with architecture correlation computed separately.
- Deterministic random 512 KiB control analysed with the same module and settings; it does not reproduce the M32R structure.
- `architecture identify FW-F1ABD4C9AC6B` now reports `overall_confidence: IDENTIFIED`, instruction set `M32R` big-endian, `mcu: null`, memory map `CANDIDATE`.
- Source hashes rechecked after all operations and unchanged.
- Git repository initialized; initial commit `b0dfd09` created.
- Recovered an undocumented prior analysis pass and created the previously missing `SESSION_STATE.md`, `FIRMWARE_MODIFICATION_LOG.md`, and `history/` tree.
- Located embedded part-number strings: `VX1100.MPC` = `6D38591AB0` at `0x3FF64` and `HAD124` at `0x3FFFA`; `Sport.MPC` = `6BU8591A00` at `0x3FF64` and `HAD187` at `0x3FFFA`.
- Cross-checked both strings against public Yamaha parts listings: both are VX1100 ECU assemblies (`6D3-8591A-B0` and `6BU-8591A-00`), from different model-year ranges.
- Quarantined a corrupt partial Ghidra 12.2 download; current public Ghidra still has no core M32R module.
- Ran the guarded correlation on `Sport.MPC` (6BU-8591A-00): own inventory (663 functions, source SHA recorded), same M32R vector/reset structure, result `IDENTIFIED` at family level. The differing 6BU code bodies remain `CANDIDATE` because the boot/vector prefix is byte-identical to the 6D3 image.
- Independently cross-checked the SLEIGH decoder against documented Renesas/binutils encodings: 30,726 instructions across 22 mnemonics, 0 disagreements. Two mismatches were traced to the checking code (shift sub-opcode field, register alias) and fixed; no Ghidra result changed. Added `tools/m32r_decoder_crosscheck.py` and `tests/test_decoder_crosscheck.py`.
- Compared the 6BU and 6D3 images outside their shared `0x22E` prefix: 187 shared function entries (140 byte-identical bodies, mean identity 0.9475), 47 differing shared bodies that are complete `PUSH`…`RET` functions in both images, 816/816 (6BU) and 830/830 (6D3) `BL` targets landing on function entries, and instruction-mix cosine 0.9998. Added `tools/m32r_body_compare.py` and `tests/test_body_compare.py`.
- Extended the independent decoder to `ADDI`, `CMP`, `CMPI`, `BEQ`, `BNE`, `SETH`, `BEQZ`, `BNEZ`, `BC`, `BNC`, `BRA`, and `BL` in both 8- and 24-bit forms: 35,022 checked instructions, 0 disagreements (up from 30,726). The two latent register bugs in the new branch forms (register in `r2`, not `r1`) were fixed before any Ghidra result changed.
- Implemented the `maps` hypothesis store (`yefl/maps.py`, `maps` CLI group with `add`/`list`/`show`/`revise`/`reject`/`seed`): versioned revisions, evidence, confidence, competing hypotheses, and seeded observed addresses for both 6D3 and 6BU. Added `tests/test_maps.py` (6 tests).
- Integrated the verified Yamaha VX1100 service-manual research (1,052 pages, 2005 + 2010) under `reference/manuals/processed/`: ECU pinouts, sensor/actuator specs, DTCs, wiring diagrams, model differences, `technical_facts.json` (67 facts, 18 DTCs, source SHA-256). All documented ambiguities preserved as `UNKNOWN`.

## Current evidence

| Finding | Confidence |
| --- | --- |
| Source files and hashes are stable | VERIFIED |
| `VX1100.MPC` and `VX1100_burnt` are byte-identical | VERIFIED |
| 524,288-byte images are low-entropy with structured prefixes | VERIFIED |
| 81,984-byte files are firmware backups | Excluded (out of scope) |
| `VX1100.MPC` embeds the part identifier `6D3-8591A-B0` | IDENTIFIED | Literal ASCII `6D38591AB0` at file offset `0x3FF64`; matches a Yamaha VX1100 ECU assembly in public catalogues |
| `Sport.MPC` embeds the part identifier `6BU-8591A-00` | IDENTIFIED | Literal ASCII `6BU8591A00` at `0x3FF64`; matches a later Yamaha VX1100 ECU assembly |
| `0x3FFFA` is an ASCII identification field | IDENTIFIED | Literal `HAD124` / `HAD187`; exact calibration/version semantics remain `CANDIDATE` |
| `VX1100.MPC` contains M32R-family big-endian instruction encodings | IDENTIFIED |
| `Sport.MPC` (6BU) has the same M32R-compatible vector/reset structure | IDENTIFIED |
| The two 512 KiB images are byte-identical through `0x22D` | VERIFIED |
| Differing 6BU code bodies are M32R machine code | IDENTIFIED | Complete `PUSH`/`RET` bodies, 816/816 `BL` targets on function entries, instruction-mix cosine 0.9998 with 6D3; see `research/M32R_BODY_COMPARISON.md` |
| The SLEIGH decoder agrees with documented encodings for the checked subset | VERIFIED | 39,347/39,347 instructions across all 54 sampled mnemonics (98.4%); see `research/M32R_DECODER_CROSSCHECK.md` |
| The full instruction stream and instruction boundaries are correct | CANDIDATE | 1.6% of sampled rows and all boundary decisions remain outside the cross-check |
| Random 512 KiB control does not reproduce the M32R structure | VERIFIED |
| Reset target `0x0 -> BRA 0x200` and coherent startup sequence | CANDIDATE |
| Observed high addresses `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, `0x808000` | CANDIDATE |
| Exact MCU part number | UNKNOWN |
| Full memory map and peripheral assignment | CANDIDATE / UNKNOWN |
| Native emulation readiness | Blocked |
| YDS ships 40 `.dbf` files (12 Comm + 28 Sys) | VERIFIED | Two byte-identical install trees |
| Common 80-byte DB header | VERIFIED | 40/40 files; filename field matches disk name |
| Fixed-record DB container | VERIFIED | 37/40 files satisfy the exact size equation |
| DB text encoding (`ASCII \| 0x80`) | CANDIDATE | Decodes item/unit/message strings |
| DB field/record semantics and signal mapping | UNKNOWN | Requires loader/UI evidence |

## Active / not yet implemented

- Decode YDS per-file record semantics (`SEItem`, `SEUnit`, `SEForm`, `SEConv`,
  `SEAct`, `SEMess`, `SESwitch`, `SEBit`, `SESwitch`) and their cross-references.
- Determine whether the 37-field `Sys` schema is fixed across model years.
- Characterise the three non-conforming DB files (`SEByte`, `SEMap`, `SEPat`).
- Cross-check the on-disk container against YDS loader routines (`0x411CD0`,
  `0x4A7B90`).
- Continue the ranked YDS unresolved-question list (device IOCTLs, ECU protocol,
  UI scaling).
- M32R firmware: memory-map and calibration-table identification; keep
  `0x3FFFA` as a calibration-number candidate only. Native emulation remains
  blocked.

## Blocked

- Exact MCU cannot be identified from public material or firmware bytes alone.
- The module's generic M32R memory map is not a verified 6D3 map.
- No physical ECU/PCB evidence is available, so YDS device IOCTLs and the ECU
  wire protocol cannot be confirmed.
- 81,984-byte files are intentionally excluded; they are not a blocker.

## Verification commands

```powershell
python -m unittest discover -s tests -v
python -m yefl --json project status
python -m yefl --json ghidra status
python -m yefl --json ghidra verify-synthetic
python -m yefl --json ghidra verify-m32r
python -m yefl --json architecture identify FW-F1ABD4C9AC6B
python -m unittest tests.test_yds_db
python tools/yds_db.py "C:\Program Files\YDS\InstImage\DB"
```

See `FIRMWARE_CORPUS_REPORT.md`, `ENVIRONMENT_REPORT.md`, `NEXT_TASK.md`, and `KNOWN_ISSUES.md` for details.
