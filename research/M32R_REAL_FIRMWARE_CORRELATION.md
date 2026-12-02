# M32R Real-Firmware Correlation — `VX1100.MPC`

Status: **instruction-set correlation `IDENTIFIED`; exact MCU `UNKNOWN`; memory map `CANDIDATE`; native emulation blocked.**

This note records a deliberate, explicitly labelled experiment. It does not claim an exact Yamaha 6D3 MCU, a complete memory map, or a verified reset behaviour. The source image remains read-only in `C:\Users\NFogmann\Documents\DUMPS`.

## 1. Evidence boundary

- The processor choice (`m32r:2:default`) was user-supplied and is not an independent manufacturer identification.
- The decoder is the isolated third-party `ripnet/ghidra-m32r` SLEIGH module recorded in `M32R_SLEIGH_PROVENANCE.md`.
- The result is a correlation between local byte structure and decoded instructions, not a hardware trace.
- Ghidra function boundaries and instruction samples are tool-derived heuristics.
- No firmware bytes, strings, or hashes were sent to an external service.

## 2. Tooling validation on synthetic bytes

Before the real image was analysed, the module was exercised on
`synthetic_firmware/synthetic_m32r_big_endian.bin`, a 12-byte sequence whose
encodings are documented in the Renesas M32R Family Software Manual:

| Address | Bytes | Expected text |
| --- | --- | --- |
| `00000000` | `70 00` | `NOP` |
| `00000002` | `00 A1` | `ADD R0,R1` |
| `00000004` | `40 10` | `ADDI R0,#0x10` |
| `00000006` | `E0 00 01 00` | `LD24 R0,#0x100` |
| `0000000a` | `1F C0` | `JMP R0` |

`python -m yefl --json ghidra verify-m32r` returned
`all_expected_matched: true`. This proves only that the module decodes those
documented bytes; it is not evidence about any ECU.

## 3. Real-firmware experiment setup

| Property | Value |
| --- | --- |
| Firmware record | `FW-F1ABD4C9AC6B` |
| Source | `C:\Users\NFogmann\Documents\DUMPS\VX1100.MPC` |
| SHA-256 | `f1abd4c9ac6bbe2904f40cc0875aa76f662cab4cd8fd21944c85234cbe6d0929` |
| Size | 524,288 bytes |
| Loader base | `0x0` |
| Processor / language | `m32r:2:default` |
| Explicit targets | 21 plausible vector entries inside the image |
| Ghidra | 12.1.4, headless, `-analysisTimeoutPerFile 120` |
| Output | `workspace/reports/ghidra_FW-F1ABD4C9AC6B_1796173507.json` |

The run was guarded by `--acknowledge-unverified`. The stored inventory keeps
`confidence: UNKNOWN`; the separate architecture correlation is what raises
confidence.

## 4. Observations

### 4.1 Vector-like prefix

The first 512 bytes contain 128 aligned 32-bit words. Under the documented
M32R `BRA` encoding (`opcode 0xFF`, signed 24-bit displacement, target =
`(address & ~3) + (displacement << 2)`):

- 94/128 words decode as `BRA`;
- 94/94 decoded `BRA` targets fall inside the image;
- 31 further words look like in-image pointer candidates;
- 78 distinct `BRA` targets;
- entry 0 is `BRA 0x000200`.

This is a mixed table: mostly `BRA` slots followed by a pointer-like run. It is
not proof of a vector table by itself, but it is the structural input to the
correlation.

### 4.2 Reset target `0x200`

Ghidra decoded the following sequence at `0x200`:

```text
0200  LDI R0,#0x0
0202  MVTC R0,PSW
0204  LDI R0,#0x0
0206  NOP
0208  LD24 R1,#0x800004
020c  STB R0,@R1
020e  NOP
0210  LD24 R2,#0x807f54
0214  MVTC R2,SPI
0216  NOP
0218  LD24 R3,#0x807ff4
021c  LD24 R0,#0x807ff8
0220  ST R3,@R0
0222  NOP
0224  LD24 FP,#0x808000
0228  LDI R0,#0x0
022a  MVTC R0,PSW
022c  BL 0x0000d3a4
0230  BRA 0x00000200 | NOP
0234  MVFC R0,BPC
0236  NOP
0238  LD24 R1,#0x804000
023c  ST R0,@R1
023e  BRA 0x00000234
```

This is a coherent startup shape: clear PSW, write a peripheral byte at
`0x800004`, set the stack pointer (`SPI`) to `0x807f54`, seed `0x807ff8`,
set `FP` to `0x808000`, call `0xd3a4`, then loop. The literal addresses are
observed operands; their assignment to SFR/RAM is from the module's generic
M32R map, not a verified 6D3 map.

### 4.3 Function inventory

- 657 functions reported by Ghidra.
- Function entries span `0x00000000`–`0x0003f7f4`.
- Body sizes: minimum 2, median 76, mean 179.3, maximum 3,186 bytes.
- 564 functions are at least 16 bytes; 368 are at least 64 bytes.
- The 20,000-instruction export sample (capped) contains 192 `PUSH R14`,
  192 `POP R14`, and 353 `RET` instructions.
- The instruction sample contains no instructions in the long `0xFF` run that
  starts at `0x4f9a6`, consistent with that region being unused fill rather
  than decoded code.

### 4.4 Vector-target handlers

All 21 explicitly requested vector targets produced instructions. Examples:

| Target | First instructions | Shape |
| --- | --- | --- |
| `0x11f4` | `PUSH R14`, `NOP`, `LDUB R0,@0x0080423e`, `SLLI R0,#0x1b`, `ADDX R0,R0`, `BNC ...` | bit-test handler |
| `0x1378` | `LDUB R0,@0x00804237`, `SLLI R0,#0x1b`, `ADDX R0,R0`, `BNC ...` | bit-test handler |
| `0x13fc` | `PUSH R14`, `NOP`, `BL 0x0000a8dc`, `POP R14`, `RET` | call/return function |
| `0x170c` | `PUSH R14`, `NOP`, `BL 0x00003a38`, `POP R14`, `RET` | call/return function |
| `0x1784` | `LDUH R0,@fp(0x0080500c)`, `SLLI R0,#0x10`, `ADDX R0,R0`, `BNC ...` | RAM flag handler |

The repeated `LDUB`/`SLLI`/`ADDX`/`BNC` pattern is consistent with reading a
byte flag in RAM, shifting a selected bit into the condition flag, and
branching. The `PUSH R14`/`BL`/`POP R14`/`RET` pattern is a conventional
M32R call frame.

## 5. Control experiment

To test whether the decoder is permissive, a deterministic 512 KiB random
image was generated with `random.Random(0x6D3).randbytes(524288)` and analysed
with the same module, loader base, and timeout:

| Metric | Real `VX1100.MPC` | Random control |
| --- | ---: | ---: |
| Ghidra functions | 657 | 16 |
| Export instructions | 20,000 (capped) | 26 |
| Maximum function entry | `0x3f7f4` | `0x90` |
| `BRA` entries in first 512 B | 94 | 1 |
| Pointer candidates in first 512 B | 31 | 0 |
| Vector classification | `CANDIDATE` | `UNKNOWN` |
| Reset target | `0x200` | none |
| `PUSH R14` in sample | 192 | 0 |
| `RET` in sample | 353 | 0 |

The random control's 16 "functions" are 2–8-byte fragments in the first
`0x90` bytes, named after the module's default exception-vector symbols
(`RI`, `SBI`, `AE`, `TRAP*`, `FPE`). They are not a program.

Control output: `workspace/reports/ghidra_control_random_512k.json`
(generated, Git-ignored).

## 6. Confidence assessment

| Claim | Confidence | Basis |
| --- | --- | --- |
| `VX1100.MPC` contains M32R-family big-endian instruction encodings | `IDENTIFIED` | documented `BRA` structure, coherent reset sequence, 14 `PUSH R14` targets, 6 complete `PUSH`/`RET` bodies, random control |
| Exact 6D3 MCU part number | `UNKNOWN` | no PCB, label, or manufacturer datasheet |
| Full memory map | `CANDIDATE` | observed literals only; SFR/RAM assignment is generic M32R context |
| Reset behaviour / startup semantics | `CANDIDATE` | coherent disassembly, not hardware-traced |
| Native emulation readiness | blocked | memory map, peripherals, and reset behaviour are not verified |

## 7. Limitations

- The SLEIGH module is third-party and was validated on five documented
  instructions; other instructions remain unverified against the manual.
- The module's `NOP` definition accepts both `0x7000` and `0xF000`. The manual
  explains that the standard assembler sets the MSB of a parallel/alignment
  `NOP` to 1, so `0xF000` is expected in this context; it is still a module
  behaviour that should be cross-checked against a second decoder.
- A random-byte control is not a cross-architecture control. Disassembling the
  same image under another 32-bit big-endian family remains useful future work.
- The 20,000-instruction export is capped and does not cover the whole image.
- No physical ECU, PCB, or manufacturer documentation is available.

## 8. Reproduction

```powershell
python -m yefl --json ghidra verify-m32r
python -m yefl --json ghidra analyze FW-F1ABD4C9AC6B `
  --processor m32r:2:default `
  --use-vector-targets `
  --acknowledge-unverified
python -m yefl --json architecture identify FW-F1ABD4C9AC6B
```

The real-firmware inventory is stored in SQLite as
`ghidra_inventory` with `confidence: UNKNOWN`. The architecture result is
computed separately by `yefl/m32r.py` and `yefl/analysis.py`.
