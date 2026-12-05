# Decisions

| Date | Decision | Rationale |
| --- | --- | --- |
| 2026-12-01 | Place YEFL at `C:\Users\NFogmann\Documents\YEFL`, outside the protected corpus | Keeps source dumps immutable and avoids accidental writes. |
| 2026-12-01 | Use Python 3.15 for the initial implementation | Installed and sufficient for CLI, parsing, SQLite, and reporting; no .NET SDK available. |
| 2026-12-01 | Catalogue firmware by reference, not by copying | Preserves evidence and prevents duplicate source files. |
| 2026-12-01 | Use SHA-256 as the canonical identity and preserve parent SHA in derivatives | Required for reproducibility and audit trail. |
| 2026-12-01 | Keep architecture result `UNKNOWN` and label M32R as `CANDIDATE` | Public evidence is indirect and no exact MCU or memory map is confirmed. |
| 2026-12-01 | Separate model-based simulation from native emulation | Avoids implying that a behavioural model is firmware execution. |
| 2026-12-01 | Do not start native emulation | Processor, endianness, memory map, and reset behaviour are unverified. |
| 2026-12-01 | Treat `0x3FFFA` as an aftermarket calibration-number candidate only | Public source does not establish it as a boot/reset vector. |
| 2026-12-01 | Bundle Ghidra 12.1.4 under ignored `tools/` | Enables reproducible headless experiments without committing a 500+ MB distribution. |
| 2026-12-01 | Require `--acknowledge-unverified` for Ghidra analysis of real firmware | Prevents accidental claims from user-selected processor modules. |
| 2026-12-01 | Verify Ghidra pipeline on synthetic fixtures only | Proves tooling works without making an architecture claim. |
| 2026-12-01 | Ignore generated databases and reports in Git | Generated artifacts are reproducible and can contain analysis noise. |
| 2026-12-01 | Install Git via winget | Needed for version control; installed successfully at `C:\Program Files\Git\cmd\git.exe`. |
| 2026-12-02 | Isolate the community M32R SLEIGH module under `tools/experiments/` and junction it only for experiments | Keeps third-party tooling out of version control and avoids implying it is verified 6D3 support. |
| 2026-12-02 | Require synthetic documented-byte verification before real-firmware decoding | Separates tooling validation from architecture evidence. |
| 2026-12-02 | Label the M32R instruction set `IDENTIFIED` for `VX1100.MPC` only when vector structure, reset coherence, and function prologues agree | Requires multiple independent local signals; avoids promoting a lone heuristic. |
| 2026-12-02 | Keep raw Ghidra inventories `UNKNOWN` even after correlation | The processor choice is user-supplied; architecture confidence is a separate, evidence-scored result. |
| 2026-12-02 | Keep exact MCU and memory map unverified despite the M32R finding | Instruction encodings do not identify a device, its peripherals, or its full address map. |
| 2026-12-02 | Treat the random 512 KiB control as specificity evidence, not cross-architecture proof | A negative control on random bytes does not establish how another architecture would decode the image. |
| 2026-12-02 | Authorise Phase 4 experimental native execution lab | Supersedes the earlier "do not start native emulation" gate for an explicitly experimental, evidence-labelled environment. Memory map, reset and peripherals remain unverified; unknown accesses stop execution. |
| 2026-12-02 | Select Strategy D (hybrid): pure-Python M32R interpreter in yefl/native | No compatible reusable emulator exists (QEMU/Unicorn lack M32R); avoids external toolchain dependency on Windows. |
| 2026-12-03 | Pivot the active track from M32R firmware deep-RE to YDS 1.33 Windows-application RE | YDS is installed, observable, and yields reproducible evidence without hardware; firmware deep-RE is blocked on missing memory-map/MCU evidence. Firmware findings are retained, not discarded. |
| 2026-12-05 | Keep raw YDS decompilation, Frida traces, SQLite indexes, and reconstructed DB bytes local and Git-ignored | They are large and/or derivative proprietary content; only deterministic tooling and synthesis documents are published. |
| 2026-12-05 | Treat any file of exactly 81,984 bytes as an excluded firmware backup | User decision; do not analyze entropy, compression, encryption, format, or reconstruction. Overrides older queue entries. |
| 2026-12-05 | Adopt the 80-byte-header + 6-byte-descriptor fixed-record container as the YDS `.dbf` model | Verified against 37/40 shipped files with an exact size equation; the old 82+8+N×12 model is rejected as a file-container description. |
| 2026-12-05 | Treat the `Sys` field cross-references (`f4`/`f7`/`f8`/`f9`/`f24..f31`) as `IDENTIFIED` at the data level, not as ECU semantics | Referential integrity holds over all 2,334 records, but the loader and hardware meaning are still unconfirmed. |
| 2026-12-05 | Define `f7` as a row-kind-dependent index (`SEConv`/`SEAct`/`SEBit`), not a single table id | The presence of a display format and the `>= 0x1000` value range separate the three targets with near-total coverage. |
