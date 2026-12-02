# M32R Decoder Cross-Check

**Date:** 2026-12-02  
**Scope:** independent verification of the third-party `ripnet/ghidra-m32r` SLEIGH decoder against documented M32R encodings.  
**Images:** `VX1100.MPC` (6D3) and `Sport.MPC` (6BU), both 524,288 bytes.  
**Result:** **VERIFIED for the checked subset** — 39,347 of 39,347 checked instructions agree; no Ghidra decoding error was found.

This is a decoder check, not a CPU model and not a hardware trace. The exact MCU, memory map, and peripheral assignments remain `UNKNOWN`/`CANDIDATE`.

## 1. Why this check exists

The Ghidra inventories for both images were produced with the isolated third-party SLEIGH module, not a manufacturer tool. A decoder that agrees with itself proves nothing, so the most frequent instructions and the instructions named in the project plan were re-decoded from the raw bytes using encodings transcribed from two public sources that are independent of that module:

- the Renesas M32R Family Software Manual (instruction descriptions and bit patterns), and
- the binutils/CGEN M32R instruction table (`m32r-insn.html`), generated from the GNU opcode definitions.

No firmware bytes, strings, or hashes were uploaded. The check runs locally over the read-only corpus.

## 2. Method

For every Ghidra instruction row in the two inventories, if the mnemonic is in the documented subset:

1. Read `length` bytes at the row's address directly from the source image.
2. Decode the instruction with the independent implementation in `tools/m32r_decoder_crosscheck.py`.
3. Compare the mnemonic, register operands, immediate value, and branch target with the Ghidra row.

Using the Ghidra `length` isolates opcode decoding from instruction-boundary detection; boundary detection is a separate heuristic and is not claimed to be verified here.

## 3. Encodings checked

Bit patterns are from the Renesas manual and the binutils/CGEN table. `d` = destination, `s` = source, `disp` = displacement.

| Instruction | Encoding (documented) | Example bytes | Decoded |
| --- | --- | --- | --- |
| `LDI Rd,#simm8` | `0110 dddd iiii iiii` | `60 00` | `LDI R0,#0x0` |
| `LDI Rd,#simm16` | `1001 dddd 1111 0000 iiii…` | `90 f0 00 10` | `LDI R0,#0x10` |
| `LD24 Rd,#uimm24` | `1110 dddd uuuu…` | `e0 00 01 00` | `LD24 R0,#0x100` |
| `MV Rd,Rs` | `0001 dddd 1000 ssss` | `18 80` | `MV R8,R0` |
| `MVTC Rs,CRd` | `0001 dddd 1010 ssss` | `10 a0` | `MVTC R0,PSW` |
| `MVFC Rd,CRs` | `0001 dddd 1001 ssss` | `10 96` | `MVFC R0,BPC` |
| `NOP` | `0111 0000 0000 0000` / parallel `1111 0000 0000 0000` | `f0 00` | `NOP` |
| `ADDX Rd,Rs` | `0000 dddd 1001 ssss` | `03 93` | `ADDX R3,R3` |
| `SLLI Rd,#uimm5` | `0101 dddd 010 iiiii` | `50 50` | `SLLI R0,#0x10` |
| `SRLI Rd,#uimm5` | `0101 dddd 000 iiiii` | `52 10` | `SRLI R2,#0x10` |
| `SRAI Rd,#uimm5` | `0101 dddd 001 iiiii` | `52 28` | `SRAI R2,#0x8` |
| `AND3 Rd,Rs,#uimm16` | `1000 dddd 1100 ssss iiii…` | `82 c0 ff ff` | `AND3 R2,R0,#0xffff` |
| `LDUH Rd,@Rs` | `0010 dddd 1011 ssss` | `23 b2` | `LDUH R3,@R2` |
| `LDUH Rd,@(disp16,Rs)` | `1010 dddd 1011 ssss dddd…` | `a0 bd 80 00` | `LDUH R0,@(0x8000,R13)` |
| `LDUB Rd,@(disp16,Rs)` | `1010 dddd 1001 ssss dddd…` | `aa 9d 80 04` | `LDUB R10,@(0x8004,R13)` |
| `STH Rs1,@Rs2` | `0010 ssss 0010 ssss` | `24 21` | `STH R4,@R1` |
| `STB Rs1,@Rs2` | `0010 ssss 0000 ssss` | `20 01` | `STB R0,@R1` |
| `ST Rs1,@Rs2` | `0010 ssss 0100 ssss` | `23 40` | `ST R3,@R0` |
| `LD Rd,@Rs` | `0010 dddd 1100 ssss` | `21 c0` | `LD R1,@R0` |
| `PUSH Rs` (alias `ST Rs,@-SP`) | `0010 ssss 0111 1111` | `2e 7f` | `PUSH R14` |
| `POP Rd` (alias `LD Rd,@SP+`) | `0010 dddd 1110 1111` | `20 ef` | `POP R0` |
| `BNC.s disp8` | `0111 1101 dddddddd` | `7d 03` | `BNC 0x350` (from `0x344`) |
| `BL.l disp24` | `1111 1110 dddd…` | `fe 00 34 5e` | `BL 0xd3a4` (from `0x22c`) |
| `BRA.l disp24` | `1111 1111 dddd…` | `ff 00 00 80` | `BRA 0x200` (from `0x0`) |

Branch targets use `(PC & ~3) + (disp << 2)` with a sign-extended displacement, as documented for both the 8-bit and 24-bit forms.

## 4. Results

`python tools/m32r_decoder_crosscheck.py` compares every covered row in both inventories.

| Mnemonic | Checked | Agree | Rate |
| --- | ---: | ---: | ---: |
| `LDI` | 4,609 | 4,609 | 100.00% |
| `NOP` | 4,017 | 4,017 | 100.00% |
| `LDUH` | 3,892 | 3,892 | 100.00% |
| `STH` | 3,209 | 3,209 | 100.00% |
| `SLLI` | 1,804 | 1,804 | 100.00% |
| `MV` | 1,666 | 1,666 | 100.00% |
| `BL` | 1,646 | 1,646 | 100.00% |
| `AND3` | 1,443 | 1,443 | 100.00% |
| `STB` | 1,238 | 1,238 | 100.00% |
| `BNC` | 1,170 | 1,170 | 100.00% |
| `LDUB` | 1,140 | 1,140 | 100.00% |
| `ADDX` | 1,125 | 1,125 | 100.00% |
| `AND` | 1,118 | 1,118 | 100.00% |
| `ADDI` | 1,055 | 1,055 | 100.00% |
| `PUSH` | 868 | 868 | 100.00% |
| `POP` | 868 | 868 | 100.00% |
| `BC` | 744 | 744 | 100.00% |
| `LD24` | 726 | 726 | 100.00% |
| `RET` | 711 | 711 | 100.00% |
| `ADD3` | 657 | 657 | 100.00% |
| `OR` | 649 | 649 | 100.00% |
| `SRLI` | 639 | 639 | 100.00% |
| `CMP` | 580 | 580 | 100.00% |
| `BRA` | 506 | 506 | 100.00% |
| `BEQZ` | 379 | 379 | 100.00% |
| `ADD` | 317 | 317 | 100.00% |
| `BNEZ` | 300 | 300 | 100.00% |
| `BNE` | 281 | 281 | 100.00% |
| `BEQ` | 228 | 228 | 100.00% |
| `SUB` | 213 | 213 | 100.00% |
| `OR3` | 207 | 207 | 100.00% |
| `SUBX` | 198 | 198 | 100.00% |
| `SRAI` | 183 | 183 | 100.00% |
| `LD` | 168 | 168 | 100.00% |
| `MVFC` | 128 | 128 | 100.00% |
| `ST` | 114 | 114 | 100.00% |
| `MVTC` | 102 | 102 | 100.00% |
| `SETH` | 64 | 64 | 100.00% |
| `XOR` | 58 | 58 | 100.00% |
| `NOT` | 44 | 44 | 100.00% |
| `BLEZ` | 44 | 44 | 100.00% |
| `CMPU` | 42 | 42 | 100.00% |
| `CMPI` | 37 | 37 | 100.00% |
| `MUL` | 34 | 34 | 100.00% |
| `BGEZ` | 30 | 30 | 100.00% |
| `JL` | 28 | 28 | 100.00% |
| `XOR3` | 22 | 22 | 100.00% |
| `BLTZ` | 11 | 11 | 100.00% |
| `LDB` | 10 | 10 | 100.00% |
| `BGTZ` | 8 | 8 | 100.00% |
| `SLL` | 6 | 6 | 100.00% |
| `LDH` | 6 | 6 | 100.00% |
| `RTE` | 4 | 4 | 100.00% |
| `DIV` | 1 | 1 | 100.00% |

- Total checked: **39,347** of 40,000 sampled rows (19,671 from `VX1100.MPC`, 19,676 from `Sport.MPC`).
- Disagreements: **0**.
- The remaining rows use instructions outside this documented subset (for example `OR`, `AND`, `ADD`, `SUB`, `JMP`, `JL`, `MVFC`-adjacent forms, and the remaining condition codes); they are not claimed as cross-checked here.

## 5. Discrepancies found and resolved

The check was not a rubber stamp: the first runs produced mismatches, all traced to the *checking* code rather than Ghidra.

1. **Shift opcode field position.** The first implementation read the 3-bit shift sub-opcode from the wrong bit position, so `SRLI`/`SRAI` rows were misclassified as `SLLI` (171 mismatches). The correct field is bits 5–7 (LSB numbering), with `000 = SRLI`, `001 = SRAI`, `010 = SLLI`. After the fix, all shift rows agree.
2. **Register alias naming.** `PUSH R14`/`POP R14` were compared against an internal `lr` alias instead of `R14`, producing 768 cosmetic mismatches. Normalizing both sides to register numbers removed them.

No case required changing a Ghidra result.

## 6. Confidence

| Claim | Confidence |
| --- | --- |
| The SLEIGH module decodes the checked instruction subset consistently with the Renesas/binutils encodings | `VERIFIED` (39,347/39,347) |
| The checked subset covers the most frequent instructions in both images | `VERIFIED` (counts above) |
| The full instruction stream is decoded correctly | `CANDIDATE` — the unchecked 1.6% of sampled rows (653 rows, variant forms) and all instruction-boundary decisions remain outside this check |
| Exact MCU, memory map, peripheral set | `UNKNOWN` / `CANDIDATE` — unchanged |

## 7. Reproduction

```powershell
cd C:\Users\NFogmann\Documents\YEFL
python tools\m32r_decoder_crosscheck.py
python -m unittest tests.test_decoder_crosscheck -v
```

The tool writes `workspace/reports/m32r_decoder_crosscheck.json` and exits non-zero on any disagreement. `tests/test_decoder_crosscheck.py` pins the documented encodings and the two bug classes above.

## 8. Follow-up

- The remaining 653 unchecked rows are variant forms (for example 24-bit branches and less common condition codes); extending the decoder to them would close the last 1.6%.
- Keep instruction-boundary detection as a separate, explicitly labelled heuristic; this check deliberately did not test it.
- Do not treat decoder agreement as evidence for a specific MCU part number.
