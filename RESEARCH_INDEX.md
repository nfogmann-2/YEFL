# Research Index

Public research only. No firmware bytes, firmware strings, or full dumps were uploaded to any external service. Public source access date: 2026-12-01; local experiment records: 2026-12-02.

## Evidence summary

| Claim | Confidence | Basis |
| --- | --- | --- |
| 6D3-8591A variants fit Yamaha VX/VX1100 WaveRunner models, mainly 2005–2009 | IDENTIFIED | Yamaha parts catalogues and OEM parts listings |
| Relevant engine is commonly listed as 998 cm³, four-cylinder petrol | POSSIBLE | Aftermarket tool application list, not a manufacturer specification sheet |
| ECU is described as Mitsubishi/Melco in aftermarket tooling | CANDIDATE | Alientech and Dimsport application lists |
| M32R / MH7xxx / MH8xxx family is plausible for Mitsubishi ECUs | CANDIDATE | Aftermarket CPU-group listings and Renesas M32R documentation; not tied to a specific 6D3 PCB |
| Exact 6D3 MCU part number is unknown | UNKNOWN | No public teardown, board marking, or manufacturer document found |
| Some `6D3-8591A-10/-12/-B0` definitions are marketed as Mitsubishi 512 KB Yamaha | CANDIDATE | Aftermarket XDF seller listings |
| `0x3FFFA` is a calibration-number address for Mitsubishi 512 KB Yamaha definitions | POSSIBLE | Aftermarket identification page; not a boot vector |
| `VX1100.MPC` embeds `6D38591AB0` at `0x3FF64` | VERIFIED | Local byte observation |
| `Sport.MPC` embeds `6BU8591A00` at `0x3FF64` | VERIFIED | Local byte observation |
| `6D38591AB0` maps to Yamaha `6D3-8591A-B0` | IDENTIFIED | Ten-character Yamaha part format plus public VX1100 parts listings |
| `6BU8591A00` maps to Yamaha `6BU-8591A-00` | IDENTIFIED | Ten-character Yamaha part format plus public VX1100 parts listings |
| `0x3FFFA` holds ASCII `HAD124` / `HAD187` | VERIFIED | Local byte observation; field semantics `CANDIDATE` |
| The corpus spans two VX1100 part numbers (6D3 and 6BU) | IDENTIFIED | Embedded strings plus public catalogue fitment |
| Core Ghidra 12.1.4 includes V850, SuperH, SuperH4, M16C but no M32R | VERIFIED | Bundled Ghidra processor directory check |
| Community M32R SLEIGH support exists | POSSIBLE | Public GitHub repository; isolated and locally validated on synthetic bytes |
| `VX1100.MPC` contains M32R-family big-endian instruction encodings | IDENTIFIED | Local correlation: 94/128 documented `BRA` words, reset `BRA 0x200`, coherent reset sequence, 14 `PUSH R14` targets, 6 `PUSH`/`RET` bodies |
| `Sport.MPC` (6BU) has the same M32R-compatible vector/reset structure | IDENTIFIED | Independent inventory: 663 functions, own source SHA, same 94/128 `BRA` layout and reset sequence |
| The two 512 KiB images are byte-identical through `0x22D` | VERIFIED | First differing byte at `0x22E` |
| Differing 6BU code bodies are M32R | IDENTIFIED | Complete `PUSH`/`RET` bodies, 816/816 `BL` targets on function entries, instruction-mix cosine 0.9998 with 6D3; see `research/M32R_BODY_COMPARISON.md` |
| The SLEIGH decoder matches documented encodings for 39,347 checked instructions | VERIFIED | Independent decoder from Renesas/binutils encodings; 0 disagreements across all 54 sampled mnemonics in both images |
| 81,984-byte image pair analysed | VERIFIED (measurements) / UNKNOWN (interpretation) | Shared 10-byte prefix, 59-byte run, 489-byte suffix; 80,927 differing bytes; no standard magic, no zlib, no periodicity; see `research/EIGHTY_ONE_KB_IMAGES.md` |
| Hardware interface map | `research/HARDWARE_INTERFACE_MAP.json` | 58 documented pins, 12 signals, connector mapping, unresolved list | Source-backed; no firmware correlations claimed |
| 2005 and 2010 Yamaha VX service manuals processed (1,052 pages) | IDENTIFIED | Secondary vision model: 100% page-marker verification, SHA-256 recorded, ECU pinouts, sensor/actuator specs, DTCs, wiring diagrams; see `reference/manuals/processed/PRIMARY_MODEL_HANDOFF.md` |
| `0x200` reset target / startup sequence | CANDIDATE | Coherent M32R disassembly; not hardware-traced or manufacturer-confirmed |
| Observed high addresses `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, `0x808000` | CANDIDATE | Literal operands in reset/init code; SFR/RAM assignment is generic M32R context, not a verified 6D3 map |
| YDS 1.33 ships 40 `.dbf` files (12 Comm + 28 Sys) | VERIFIED | Recursive file inventory; `C:\Program Files\YDS\InstImage\DB` and `C:\Users\Public\Documents\YDIS\DB` are byte-identical |
| All 40 YDS DB files share an 80-byte header | VERIFIED | Byte inspection; filename field matched the on-disk name in 40/40 files |
| YDS DB fixed-record container | VERIFIED | `record_count`/`record_size`/`field_count`/`descriptor_size=6`, 6-byte descriptors, then records; exact size equation holds for 37/40 files |
| YDS `Sys` records are 64 bytes with 37 shared fields | VERIFIED | All 28 `Sys` files; schema is byte-identical across the corpus |
| YDS `Sys` field cross-references | IDENTIFIED | `f4`→`SEItem` 2,106/2,106, `f8`→`SEForm` 1,346/1,346, `f9`→`SEUnit` 1,504/1,504, `f24..f31`→`SEBit` 898/922 |
| YDS `Sys` `f7` polymorphic target | IDENTIFIED | numeric→`SEConv` 99.11%, status→`SEBit` 100%, action→`SEAct` 100%; 12 misses are the skipped `SEConv` id 32 |
| YDS `SEConv` evaluation meaning | IDENTIFIED (data level) | formulas match paired item/unit rows: speed `X`, battery `X/10`, TPS `X*5/1024`, water temp `X-40` |
| YDS `Sys` `f5` "linear ECU frame offset" | REJECTED | value varies per model and is often `0xFF`; a source/selector byte remains `CANDIDATE` |
| YDS text encoding is ASCII with bit 7 set | CANDIDATE | `0xA0` = space, `0xAA` = `*`; id `0` is a placeholder row and id `0xFFFF` a terminator; decodes `Engine speed`, `r/min`, `MPa`, `%5.1f`, messages |
| YDS `SEByte`/`SEMap`/`SEPat` grammars | UNKNOWN | Non-conforming to the fixed-record container; `SEMap` contains little-endian float32 tables |
| Earlier "82-byte + 8-byte + N×12" YDS DB model | REJECTED (as file container) | Does not fit shipped file sizes; see `research/yds/YDS_DB_CONTAINER_FORMAT.md` §7 |

## Source register

| Source | URL | Used for | Confidence / caveat |
| --- | --- | --- | --- |
| Yamaha VX1100 parts catalogue (2005) | http://yamaparts.com.br/dbimg/pdf/180_954.pdf | `6D3-8591A-A0`, `6D3-8591A-00`, model fitment | High for fitment; manufacturer-derived PDF hosted by third party |
| Yamaha VX1100-F parts catalogue | https://manualmachine.com/yamaha/vx1100f/9258126-parts-catalogue-07 | `-00`, `-10`, model years | Medium-high; third-party hosted |
| Yamaha VX1100B-F/VX1100A-F parts catalogue | https://manualmachine.com/yamaha/vx1100bf/9258119-parts-catalogue-07 | `-A0`, `-B0`, model years | Medium-high; fitment only |
| Yamaha VX1100A-G/VX1100B-G parts catalogue | https://manualmachine.com/yamaha/vx1100bg/9258131-parts-catalogue-08 | `-B0`, `-C0`, model years | Medium-high; fitment only |
| Yamaha Online Parts `-00-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-00-00-engine-control-unit-assembly | Fitment for `-00` | Medium-high; seller page |
| Yamaha Online Parts `-C1-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-c1-00-engine-control-unit-assembly | Fitment for `-C1` | Medium-high; seller page |
| Alientech KSuite 3.19 application list | https://carfile.org/kessktag/kessktag.pdf | `ECM Mitsubishi`, `998`, `Direct Jtag(Mitsubishi) 574`, 6D3 variants | Medium; `574` is vendor-specific, not an MCU part |
| Dimsport New Trasdata application list | https://www.turboperformance.shop/media/pdf/a8/0f/6f/NewTrasdata-ECUapplicationlist-relA-15.pdf | MH7xxx/MH8xxx, `MH7203`, `MH8102F` context | Medium; not tied to 6D3 specifically |
| MMS-Flasher documentation | https://ms-group.pl/wp-content/uploads/2023/07/MMS-Flasher.pdf | Mitsubishi M32R CPU context | Medium; family context only |
| OldSkullTuning Mitsubishi 512 KB Yamaha Jet Ski | https://oldskulltuning.shop/collections/mitsubishi-512kb-yamaha-jet-ski | `-10`, `-12`, `-B0` XDF listings | Medium; aftermarket seller |
| OldSkullTuning calibration identification | https://oldskulltuning.shop/pages/calibration-numbers-identification | `0x3FFFA` calibration-number claim | Medium/possible; not a vector |
| PartsPak `6BU-8591A-00-00` | https://www.partspak.com/yamaha/products/6bu-8591a-00-00-engine-control-unit | Confirms 6BU is a Yamaha VX1100 ECU assembly (2010–2011 fitment) | Medium-high; OEM-parts seller |
| Yamaha Online Parts `6BU-8591A-A0-00` | https://yamahaonlineparts.com/products/yamaha-6bu-8591a-a0-00-engine-control-unit-assembly | 6BU ECU family exists | Medium-high; seller page |
| PartsVu `6D3-8591A-00-00` | https://partsvu.com/products/yamaha-engine-control-unit-assy-6d3-8591a-00-00 | 6D3 is a VX1100 / VX Sport ECU assembly | Medium-high; seller page |
| Yamaha Online Parts `6D3-8591A-00-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-00-00-engine-control-unit-assembly | 6D3 ECU family exists | Medium-high; seller page |
| Local identifier note | `research/FIRMWARE_IDENTIFIERS.md` | Exact offsets, byte context, and part-number cross-check | Local observation plus public catalogue match |
| Renesas M32R Family Software Manual | https://www.renesas.com/en/document/mas/m32r-family-software-manual | M32R register architecture and instruction encodings | High for M32R, not for 6D3 identity |
| Mitsubishi M32R Family User's Manual (1996) | https://bitsavers.trailing-edge.com/components/mitsubishi/M32/M32R_Family_Users_Manual_199601.pdf | Instruction formats, parallel/alignment `NOP` (`0xF000`) | High for M32R, not for 6D3 identity |
| Ghidra processors | https://github.com/NationalSecurityAgency/ghidra/tree/master/Ghidra/Processors | Core processor module check | High; verified locally against 12.1.4 and rechecked on 2026-12-02: no core M32R directory |
| ripnet/ghidra-m32r | https://github.com/ripnet/ghidra-m32r | Community M32R SLEIGH module | Medium; third-party, isolated, validated on synthetic bytes and cross-checked on 35,022 real instructions |
| binutils/CGEN M32R instruction table | https://sourceware.org/cgen/gen-doc/m32r-insn.html | Independent bit-level encodings for the cross-check | High for the documented M32R subset; generated from GNU opcode definitions |
| Local decoder cross-check | `research/M32R_DECODER_CROSSCHECK.md` | Method, encodings, 30,726-instruction result, resolved discrepancies | Local tool-derived evidence; subset coverage only |
| Firmware call graph | `research/FIRMWARE_CALL_GRAPH.md` | Call graph from BL edges: 626/620 edges, 0 unresolved, utility functions 0x2D4/0x2F0 | `FIRMWARE_CORRELATED` for direct edges |
| DTC database | `research/DTC_DATABASE.md` | Structured DTC inventory (common + year-specific codes) | `DOCUMENTED` |
| Candidate function cross-variant | `research/CANDIDATE_FUNCTION_CROSS_VARIANT.md` | 0x036C, 0xD9A0, 0x24BC compared across 6D3/6BU; constants identical; no sensor correlation | `UNKNOWN` |
| Firmware sensor processing | `research/FIRMWARE_SENSOR_PROCESSING.md` | Candidate sensor-processing functions; no pin mapping | `UNKNOWN` |
| Yamaha VX110 Sport/Deluxe Service Manual (2005) | `reference/manuals/vx110_sport_deluxe_2005.pdf` (local only) | 704 pages; ECU pinout, sensor/actuator specs, DTCs, wiring diagrams | SHA-256 `be34e7b6...0b96`; not committed (protected input) |
| Yamaha VX Sport/Cruiser/Deluxe Service Manual (2010) | `reference/manuals/vx110_sport_deluxe_cruiser_2010.pdf` (local only) | 348 pages; ECU pinout, sensor/actuator specs, DTCs, wiring diagrams | SHA-256 `64ad0c10...08a5`; not committed (protected input) |
| Local Sport.MPC correlation note | `research/M32R_SPORT_CORRELATION.md` | 6BU image experiment, prefix caveat, comparison table | Local tool-derived evidence; differing-code confidence now `IDENTIFIED` via the body comparison |
| Model-based simulation design | `research/MODEL_BASED_SIMULATION_DESIGN.md` | Interface definition, boundary statement, planned models | Planning only; no firmware execution |
| Local 6BU/6D3 body comparison | `research/M32R_BODY_COMPARISON.md` | Shared/unique entries, body identity, completeness, call-graph coherence | Local tool-derived evidence; instruction boundaries remain `CANDIDATE` |
| Local SLEIGH provenance | `research/M32R_SLEIGH_PROVENANCE.md` | Module hashes, language ID, caveats | Local record of the isolated module |

| Firmware peripheral access | `research/FIRMWARE_PERIPHERAL_ACCESS.md` | Reset/init high-address operands; ~104 functions with 0x80xxxx refs | CANDIDATE; no pin-to-address mapping |
| Firmware function candidates | `research/FIRMWARE_FUNCTION_CANDIDATES.md` | Top high-address-access functions inspected; utility functions 0x2D4/0x2F0 | CANDIDATE access patterns; UNKNOWN identity |
| Firmware memory map | `research/FIRMWARE_MEMORY_MAP.md` | Observed memory regions, 4 KB clusters, top addresses | CANDIDATE/UNKNOWN |
| Firmware peripheral register candidates | `research/FIRMWARE_PERIPHERAL_REGISTER_CANDIDATES.md` | Candidate addresses, read/write behavior | CANDIDATE/UNKNOWN |
| Firmware I/O access chains | `research/FIRMWARE_IO_ACCESS_CHAINS.md` | Reconstructed access chains I1-I4 | CANDIDATE/UNKNOWN |
| Firmware initialization sequence | `research/FIRMWARE_INITIALIZATION_SEQUENCE.md` | Reset entry, startup sequence 0x200-0x230 | VERIFIED reset / CANDIDATE init |
| Firmware hardware correlation | `research/FIRMWARE_HARDWARE_CORRELATION.md` | Candidate firmware addresses vs documented pins; no correlations | UNKNOWN |
| Firmware peripheral variant comparison | `research/FIRMWARE_PERIPHERAL_VARIANT_COMPARISON.md` | 6D3 vs 6BU memory regions, access patterns, init | CANDIDATE/UNKNOWN |
| Firmware data flow | `research/FIRMWARE_DATA_FLOW.md` | Memory access index, top addresses, limitations | CANDIDATE access patterns |
| Firmware signal chains | `research/FIRMWARE_SIGNAL_CHAINS.md` | Candidate chains S1-S4 with evidence and unknowns | CANDIDATE/UNKNOWN |
| Firmware subsystem analysis | `research/FIRMWARE_SUBSYSTEM_ANALYSIS.md` | Sensor/control/actuator/diagnostic/init sections | CANDIDATE/UNKNOWN |
| Firmware variant comparison | `research/FIRMWARE_VARIANT_COMPARISON.md` | 6D3 vs 6BU call graph and data flow comparison | CANDIDATE/UNKNOWN |
| YDS database container | `research/yds/YDS_DB_CONTAINER_FORMAT.md` | 80-byte header, fixed-record container, text encoding, corrections | Container `VERIFIED`; text `CANDIDATE`; semantics in the semantics report |
| YDS DB record semantics | `research/yds/YDS_DB_RECORD_SEMANTICS.md` | Field map, referential integrity, `f7` row taxonomy, `SEBit`/`SEAct` grammar | Cross-references `IDENTIFIED`; residual fields `CANDIDATE`/`UNKNOWN` |
| YDS DB parser | `tools/yds_db.py` + `tests/test_yds_db.py` | Read-only structural parser and regression tests | Deterministic; stdlib only |
| YDS phase handoffs | `research/yds/PHASE_14_HANDOFF.md` … `PHASE_24_HANDOFF.md` | Installed components, tracing, device chain, loader routines | Mixed `IDENTIFIED`/`CANDIDATE`; raw artifacts local-only |
| Session state reconciliation | `research/SESSION_STATE_RECONCILIATION.md` | Actual HEAD/tests, stale-document classification, corpus observation, DB corrections | Deterministic audit of documents vs evidence |

## Interpretation rules

- A source that describes a *family* cannot identify an exact chip inside a 6D3 ECU.
- Vendor plugin numbers are not portable across tools; Alientech `574` and Dimsport `574` are different systems.
- A calibration-number address is not a reset vector or boot vector.
- Aftermarket listings are useful clues, not manufacturer confirmation.

Detailed notes are in `research/PUBLIC_EVIDENCE.md`.
