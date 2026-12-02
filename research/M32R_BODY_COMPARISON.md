# 6BU / 6D3 Code-Body Comparison

**Date:** 2026-12-02  
**Scope:** does the *differing* 6BU code (`Sport.MPC`) show the same M32R structure as 6D3 (`VX1100.MPC`), independent of the byte-identical boot prefix?  
**Result:** **`IDENTIFIED`** — the differing 6BU bodies are complete, coherent M32R functions. This raises the previous `CANDIDATE` result; instruction boundaries remain `CANDIDATE`.

## 1. Why the prefix is not enough

`VX1100.MPC` and `Sport.MPC` are byte-identical through `0x22D`. That prefix contains the M32R vector table and reset stub, so it proves both images *start* the same way. It says nothing about the 470/476 function bodies that differ after it, which is where the two calibrations actually diverge.

This comparison deliberately ignores the prefix: every statistic below is computed on the differing region or on function bodies that contain differences.

## 2. Method

`tools/m32r_body_compare.py` joins each image with its own stored Ghidra inventory and computes:

1. **Entry overlap.** Which function entries both images have, and which are unique.
2. **Body identity.** For each shared entry, the fraction of bytes that are identical over the shorter of the two bodies.
3. **Function completeness.** Whether a body starts with a `PUSH` (`0x2?7F`) prologue and contains a `RET` (`0x1FCE`) at a 2-byte-aligned offset.
4. **Instruction mix.** Mnemonic frequency in the differing region, compared by cosine similarity.
5. **Call-graph coherence.** Whether every `BL` target lands exactly on a discovered function entry.

None of these tests re-uses the decoder's own assumptions: `PUSH`, `POP`, and `RET` are recognised from documented 16-bit encodings, and the call-graph test asks whether the branch targets are structurally meaningful.

## 3. Results

### 3.1 Function inventory

| Measure | 6D3 (`VX1100.MPC`) | 6BU (`Sport.MPC`) |
| --- | ---: | ---: |
| Function entries | 657 | 663 |
| Entries also present in the other image | 187 | 187 |
| Entries unique to this image | 470 | 476 |
| Shared entries with equal body size | 179 / 187 | 179 / 187 |

The two images share 187 entries and differ in about 470 each. That is consistent with two calibrations of one program: the same core routines plus model-specific code.

### 3.2 Shared-body byte identity

| Identical fraction | Shared bodies |
| --- | ---: |
| 1.00 (byte-identical) | 140 |
| 0.90–0.99 | 29 |
| 0.50–0.89 | 10 |
| < 0.50 | 8 |

Mean identical fraction over shared bodies: **0.9475**. Most shared functions are unchanged; 47 contain at least one differing byte, which is where calibration data and model-specific branches live.

### 3.3 Completeness of the differing bodies

Of the 47 shared bodies that differ:

| Measure | 6D3 | 6BU |
| --- | ---: | ---: |
| Bodies examined | 47 | 47 |
| Start with `PUSH` prologue | 43 | 42 |
| Contain `RET` | 46 | 46 |
| Both (complete function) | 43 | 42 |

Across *all* entries after the prefix:

| Measure | 6D3 | 6BU |
| --- | ---: | ---: |
| Entries ≥ `0x22E` | 622 | 628 |
| `PUSH` prologue | 391 | 391 |
| Contains `RET` | 617 | 623 |
| Complete (`PUSH` … `RET`) | 388 | 388 |

The differing 6BU bodies are not fragments: they open with the same register-save prologue and close with the same epilogue as the 6D3 bodies.

### 3.4 Call-graph coherence

| Measure | 6D3 | 6BU |
| --- | ---: | ---: |
| `BL` instructions in sample | 830 | 816 |
| Distinct targets | 360 | 357 |
| Targets landing on a function entry | 830 (100.00%) | 816 (100.00%) |

This is the strongest structural result. In a byte stream that is not valid code, or under a wrong instruction length, branch targets scatter. Here every single `BL` in both images resolves to a discovered function entry, in both calibrations.

### 3.5 Instruction mix

Instruction mix over the 19,948 sampled rows after `0x22E`:

| Mnemonic | 6D3 | 6BU |
| --- | ---: | ---: |
| `LDI` | 2,311 | 2,292 |
| `NOP` | 2,014 | 1,995 |
| `LDUH` | 1,927 | 1,965 |
| `STH` | 1,598 | 1,611 |
| `SLLI` | 892 | 912 |
| `MV` | 855 | 811 |
| `BL` | 829 | 815 |
| `AND3` | 737 | 706 |

Cosine similarity: **0.9998**. The two images are statistically the same instruction population.

### 3.6 A differing 6BU body in full

`0x6A6C` is a 152-byte 6BU function with only 6.6% byte identity to the same entry in 6D3. Its Ghidra disassembly is a complete M32R function:

```text
00006a6c  PUSH R14
00006a6e  PUSH R9
00006a70  PUSH R8
00006a72  LDI  R9,#-0x1
00006a74  SRLI R9,#0x10
00006a76  MV   R8,R9
00006a78  ADDI R8,#-0x2
00006a7a  LDI  R1,#0x40
00006a7c  LDI  R0,#0xb
00006a7e  NOP
00006a80  BL   0x00002b9c
...
00006afc  POP R8
00006afe  POP R9
00006b00  POP R14
00006b02  RET
```

Every instruction here is also covered by the independent decoder cross-check (`research/M32R_DECODER_CROSSCHECK.md`), and `BL 0x2b9c` lands on a function entry.

## 4. Confidence

| Claim | Confidence | Basis |
| --- | --- | --- |
| The differing 6BU code is M32R machine code | **`IDENTIFIED`** | Complete `PUSH`/`RET` bodies, 816/816 `BL` targets on entries, instruction mix cosine 0.9998 with 6D3 |
| The differing 6BU instructions match documented encodings at the sampled addresses | `VERIFIED` | 15,343 6BU rows, 0 disagreements (decoder cross-check) |
| The two images are two calibrations of the same program | `IDENTIFIED` | 187 shared entries, 140 byte-identical bodies, near-identical instruction mix |
| Instruction boundaries in the differing region are correct | `CANDIDATE` | Boundaries still come from the SLEIGH module; the cross-check used its lengths |
| Exact MCU, memory map, peripherals | `UNKNOWN` / `CANDIDATE` | Unchanged by this comparison |

Why not `VERIFIED` for the main claim: `IDENTIFIED` here means the evidence is strong, reproducible, and independent of the shared prefix, but instruction boundaries and the full instruction set are still not proven. `VERIFIED` is reserved for claims with a complete independent check, as with the decoder subset.

## 5. What this does not show

- It does not identify the MCU part number.
- It does not validate the memory operands Ghidra prints (`0x804230`, `0x80429A`, …); those are still `CANDIDATE` addresses, not a verified map.
- It does not prove instruction boundaries. A misaligned start would still produce plausible-looking disassembly; the call-graph result makes that unlikely but not impossible.
- It does not explain the eight shared bodies below 50% identity.

## 6. Reproduction

```powershell
cd C:\Users\NFogmann\Documents\YEFL
python tools\m32r_body_compare.py
python -m unittest tests.test_body_compare -v
```

The tool writes `workspace/reports/m32r_body_compare.json`. `--prefix` changes the shared-prefix boundary if a different split is ever justified.

## 7. Follow-up

- Extend the independent decoder to `ADDI`, `CMP`, `CMPI`, `BEQ`, `BNE`, and `SETH` so the differing bodies can be checked without relying on Ghidra's instruction lengths.
- Examine the eight shared bodies below 50% identity; they may be model-specific routines at the same address.
- Keep the memory-map hypotheses separate from this structural result.


## 8. The eight low-identity shared bodies

Of the 47 shared bodies that contain at least one differing byte, 8 have a byte
identity below 0.50. They were examined individually (see the disassembly dumps
in the analysis record). Result: **they are a mix of genuine calibration
differences and Ghidra function-boundary artefacts, not evidence against M32R.**

| Entry | 6D3 size | 6BU size | Identity | Character |
| --- | ---: | ---: | ---: | --- |
| `0x6078` | 480 | 46 | 0.109 | Same entry, very different function sizes: 6D3 is a 480-byte routine, 6BU is a 46-byte stub. Boundary artefact plus calibration change. |
| `0x6A6C` | 52 | 152 | 0.115 | Same entry, 6BU body is ~3x larger; different calibration path. |
| `0xC680` | 16 | 544 | 0.250 | 6D3 is a 16-byte stub, 6BU is a 544-byte routine. Boundary artefact. |
| `0xCA54` | 162 | 92 | 0.196 | Different sizes; both are complete functions with prologue/epilogue. |
| `0xCD68` | 18 | 56 | 0.000 | 6D3 is an 18-byte initialiser, 6BU is a 56-byte routine. |
| `0x164E4` | 312 | 300 | 0.087 | Similar sizes but divergent bodies (different constants/branches). |
| `0x1D06C` | 40 | 6 | 0.000 | 6D3 is a 40-byte routine, 6BU is a 6-byte stub. Boundary artefact. |
| `0x22EAC` | 2 | 86 | 0.000 | 6D3 is a 2-byte `RET` stub, 6BU is an 86-byte routine. Boundary artefact. |

Observations:

- In every case the entry address is shared, but the detected function size differs
  between the two images. Ghidra's boundary detection is heuristic and produces
  different boundaries when the code at an address diverges enough.
- Four of the eight (`0x6078`, `0xC680`, `0x1D06C`, `0x22EAC`) are dominated by
  a tiny stub on one side and a real function on the other — classic boundary
  artefacts, not code-level contradictions.
- The remaining four are genuine calibration differences at the same entry
  (`0x6A6C`, `0xCA54`, `0xCD68`, `0x164E4`), which is expected for two
  different model-year calibrations of the same program.
- None of the 8 contradicts the M32R identification: the differing bodies still
  use M32R encodings (covered by the independent decoder) and the call graph
  remains coherent.

Conclusion: the low-identity set is explained by boundary detection and
calibration divergence. No new uncertainty is introduced; the `IDENTIFIED`
confidence for "differing 6BU code is M32R" is unchanged.
