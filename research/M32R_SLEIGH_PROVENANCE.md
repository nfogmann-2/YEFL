# M32R SLEIGH Module Provenance — Isolated Experiment

Status: tooling validated on documented synthetic bytes. Real-firmware correlation is recorded separately in `M32R_REAL_FIRMWARE_CORRELATION.md`. Neither note identifies an exact Yamaha 6D3 MCU part.

## Source

- Repository: `https://github.com/ripnet/ghidra-m32r`
- Local isolated clone: `tools/experiments/ghidra-m32r/`
- Commit: `c11f8901196c485604ad3f53b3530d7e40e5902b`
- Commit date: `2026-08-31T18:07:20-04:00`
- Commit subject: `Merge pull request #1 from verasativa/main`
- Access date: 2026-12-01

## Language definition

From `data/languages/m32r.ldefs`:

- Processor: `M32R`
- Endian: `big`
- Size: `32`
- Variant/compiler: `default`
- Language ID: `m32r:2:default`
- SLEIGH file: `m32r.sla`
- Processor spec: `m32r.pspec`
- Compiler spec: `m32r.cspec`

The guessed ID `M32R:BE:32:default` is not what this module declares.

## File inventory (SHA-256)

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `Module.manifest` | 0 | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` |
| `README.md` | 47 | `56938F31A5FCCA14A0E945C36D3CE5AAAA1668B966FF606EE44D7125A68C7A4C` |
| `data/build.xml` | 1664 | `DC2B659EB5C791A4417FF456B3442D664B096814A07C73F7AC9658BE9FFD7F33` |
| `data/sleighArgs.txt` | 0 | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` |
| `data/languages/m32r.cspec` | 1495 | `6F155B1F027D8789CC0B2D527FBD36262F90308C380C611132F654CE645A2BC3` |
| `data/languages/m32r.ldefs` | 473 | `E3661AD3EE03CB361B71CE18A8429FCC2E55B59B18AB5D94D73BFA61952DF7DD` |
| `data/languages/m32r.pspec` | 88662 | `71D88B15E9B1DB10D321601C50028C55DB681FA6EC5CAE7E64A8C39381F3E2E7` |
| `data/languages/m32r.sinc` | 14363 | `8CFEE95A2C1A65EB9C8186597538F6EE9ADE8040A8617D3ED4F2F7330C261938` |
| `data/languages/m32r.sla` | 247717 | `D0D24FD1A5F7325B79D673B01B9ADAFBC0996579BF9F7BE9FC48706155130CAE` |
| `data/languages/m32r.slaspec` | 42 | `858337A79382C25A9B7E850A188C3A1969437D4F60CAD29B340929379293C634` |

## Compatibility and caveats

- The module is third-party and is not part of core Ghidra 12.1.4.
- The bundled precompiled `m32r.sla` may need regeneration with the local Ghidra SLEIGH compiler.
- The `m32r.pspec` includes many named peripheral symbols. Those are general M32R-family assumptions in the module, not verified 6D3 peripherals.
- The module defines `NOP` for both `op12=0x70` and `op12=0xF0`. The Renesas manual states that a standard assembler sets the MSB of a parallel/alignment `NOP` to 1, so the `0xF000` form is expected in 32-bit parallel/alignment slots. This is a module behaviour that should still be cross-checked with a second decoder.
- Synthetic instruction verification only proves that this tool decodes a documented byte sequence. It does not show that ECU firmware contains M32R code.
- The real-firmware experiment and its random control are documented in `M32R_REAL_FIRMWARE_CORRELATION.md`.

## Independent encoding references

Renesas M32R Family Software Manual, accessed 2026-12-01:

- `NOP`: `0111 0000 0000 0000` → `70 00`
- `ADD Rdest,Rsrc`: `0000 dest 1010 src` → `00 A1` for `ADD R0,R1`
- `ADDI Rdest,#imm8`: `0100 dest imm8` → `40 10` for `ADDI R0,#0x10`
- `LD24 Rdest,#imm24`: `1110 dest imm24` → `E0 00 01 00` for `LD24 R0,#0x000100`
- `JMP Rsrc`: `0001 1111 1100 src` → `1F C0` for `JMP R0`

These bytes are written to `synthetic_firmware/synthetic_m32r_big_endian.bin`.
