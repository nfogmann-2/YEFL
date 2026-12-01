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
