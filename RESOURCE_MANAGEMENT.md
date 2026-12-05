# Resource Management

## Protected source corpus

`C:\Users\NFogmann\Documents\DUMPS` is immutable. YEFL opens files read-only for hashing and inspection and stores only reference paths in SQLite.

| File | Size | SHA-256 |
| --- | ---: | --- |
| `Sport.MPC` | 524,288 B | `5675CD818B258300E1759BF1FC6DB008BEA6B342C7D9E85330051062463A70DC` |
| `VX1100` | 81,984 B | `F1CE8FA1B0C44BB6EFB59E8A405C15706A500A9988921A2D1F0D463FA785E131` |
| `VX1100.MPC` | 524,288 B | `F1ABD4C9AC6BBE2904F40CC0875AA76F662CAB4CD8FD21944C85234CBE6D0929` |
| `VX1100_2` | 81,984 B | `64B75BCF7C1C3361B96B0B4B918B98A949707639094C60E47202BB757B5D6C50` |
| `VX1100_burnt` | 524,288 B | `F1ABD4C9AC6BBE2904F40CC0875AA76F662CAB4CD8FD21944C85234CBE6D0929` |

These hashes were rechecked after all analysis on 2026-12-05; no original was
modified. Any file of exactly 81,984 bytes is an excluded firmware backup; it is
hashed once for integrity and not analysed further.

## Project-owned data

- `data/yefl.db` — SQLite catalogue, analysis records, relations, derivatives, and event log. Git-ignored.
- `workspace/reports/` — generated JSON, CSV, and Markdown reports. Git-ignored.
- `workspace/modified/` — patched working copies and restored derivatives. Git-ignored.
- `workspace/ghidra_projects/` — temporary Ghidra project directories; headless commands use `-deleteProject`.
- `synthetic_firmware/` — deterministic test fixtures that are safe to commit.
- `tools/ghidra_scripts/` — project-authored Ghidra script that is safe to commit.
- `research/M32R_SLEIGH_PROVENANCE.md` — third-party module commit and file hashes.
- `research/M32R_REAL_FIRMWARE_CORRELATION.md` — real-firmware experiment and random-control record.
- `research/FIRMWARE_IDENTIFIERS.md` — embedded part-number/identifier offsets and public cross-check.
- `history/` — session, checkpoint, experiment, failure, and recovery records (small text files, safe to commit).
- `workspace/reports/ghidra_FW-F1ABD4C9AC6B_*.json` — generated real-firmware inventory, Git-ignored.
- `workspace/reports/ghidra_control_random_512k.json` — generated control inventory, Git-ignored.

## YDS research artifacts

- `research/yds/YDS_DB_CONTAINER_FORMAT.md` — committed synthesis of the
  verified `.dbf` container; safe to publish (no proprietary bytes).
- `tools/yds_db.py` and `tests/test_yds_db.py` — committed deterministic parser
  and tests; read-only and stdlib-only.
- `research/yds/full_reverse_engineering/` — **Git-ignored, local-only**:
  Frida traces, decompiled proprietary code, `FUNCTION_DATABASE.sqlite`, and
  reconstructed database bytes. Do not commit or upload.
- The installed DB corpus under `C:\Program Files\YDS\InstImage\DB` and
  `C:\Users\Public\Documents\YDIS\DB` is proprietary input; it is read only and
  never copied into the project.

## Isolated third-party tooling

- M32R SLEIGH module clone: `tools/experiments/ghidra-m32r/` (Git-ignored).
- Upstream: `https://github.com/ripnet/ghidra-m32r`, commit `c11f8901196c485604ad3f53b3530d7e40e5902b`.
- It is junctioned into the bundled Ghidra only for experiments; it is not part of the committed project.
- Exact file hashes and caveats are in `research/M32R_SLEIGH_PROVENANCE.md`.

## Large tool assets

- Ghidra archive: `tools/downloads/ghidra_12.1.4_PUBLIC_20260921.zip`, 569,649,598 bytes.
- Archive SHA-256: `DDAC49F903DA9D5BAC833E5CC79395098B9C33CFD3279BE5F31BD00387D2D4DB`.
- Extracted distribution: `tools/ghidra/ghidra_12.1.4_PUBLIC/`.
- Both locations are Git-ignored to keep the repository small.
- Invalid partial download: `tools/downloads/ghidra_12.2_PUBLIC_20261016.zip.partial` (107,769,856 bytes, SHA-256 `1C9CFD98822368263EC7F409D6EF7D5CBC6848C7651DFC494E3DC9CF8E2DB679`). It is not a valid ZIP and is not used. See `history/failures/2026-12-02-ghidra-12.2-partial-download.md`.

## Compute budget

- Host: 12 logical CPUs, 63.93 GiB RAM; no GPU requirement for current workloads.
- Parsing, hashing, byte histograms, and comparisons are bounded by input size (about 1.21 MB total corpus).
- Entropy windows are capped at 2,048 windows per image.
- Ghidra headless analysis uses `-analysisTimeoutPerFile 120` by default and creates temporary projects that are deleted after export.
- ASCII/UTF-16 string extraction and pointer searches use explicit limits.

## Privacy

- Public research uses URLs and public documentation only.
- Firmware bytes and derived strings are not uploaded.
- Reports stay inside the workspace and protected corpus paths are recorded as local references.
