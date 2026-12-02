# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Finish Phase 1 evidence work: compare the 6BU/6D3 code outside their shared boot prefix and broaden the independent decoder coverage. Keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

## Corpus identity (verified)

| File | Embedded identifier | Public match | Consequence |
| --- | --- | --- | --- |
| `VX1100.MPC` / `VX1100_burnt` | `6D38591AB0` @ `0x3FF64` | `6D3-8591A-B0` | Earlier VX1100 ECU |
| `Sport.MPC` | `6BU8591A00` @ `0x3FF64` | `6BU-8591A-00` | Later VX1100 ECU; separate part number |

## Task status

| Task | Status |
| --- | --- |
| Guarded M32R correlation, `Sport.MPC` | COMPLETED / VERIFIED (own inventory, 663 functions) |
| Firmware identifier extraction and cross-check | COMPLETED / VERIFIED |
| Decoder independent cross-check | COMPLETED / VERIFIED for 30,726 checked rows (0 disagreements) |
| 6BU vs 6D3 code-body comparison | NOT_STARTED (next) |
| `maps` hypothesis store | NOT_STARTED |
| 81,984-byte image interpretation | BLOCKED / UNKNOWN |

## Immediate actions

1. **Compare 6BU and 6D3 code outside the shared prefix (next)**
   - Ignore the byte-identical `0x0..0x22D` boot/vector prefix.
   - Compare function counts, prologues, call targets, and instruction mix in the differing bodies.
   - This is what can raise the 6BU differing-code result from `CANDIDATE` to `IDENTIFIED`.

2. **Broaden the decoder cross-check**
   - Add `ADDI`, `CMP`, `CMPI`, `BEQ`, `BNE`, `SETH`, and the remaining branch forms to `tools/m32r_decoder_crosscheck.py`.
   - Keep instruction-boundary detection as a separate heuristic; do not fold it into the decoder claim.
   - Record any disagreement in `KNOWN_ISSUES.md`; do not promote confidence silently.

3. **Map hypotheses, not facts**
   - Add a `maps` command group that stores versioned memory-map hypotheses with evidence and confidence.
   - Keep `0x3FFFA` as an ASCII identifier field with `CANDIDATE` semantics; never reinterpret it as a reset vector.
   - Label `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, and `0x808000` as observed operands until a device document or PCB confirms their roles.

4. **Investigate the 81,984-byte images**
   - The pair differs in 80,927 of 81,984 bytes but shares the final 489 bytes (from `0x13E57`).
   - Test container, compression, encryption, and shared-trailer hypotheses without treating entropy alone as proof.
   - Keep them separate from the 512 KiB memory-map work.

5. **Plan model-based simulation**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation and document the boundary.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The 6BU/6D3 comparison has a recorded result, the decoder cross-check covers the remaining frequent instructions, and memory-map claims are stored as labelled hypotheses. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
