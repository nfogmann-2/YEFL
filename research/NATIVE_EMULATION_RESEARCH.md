# Native Emulation Research (Phase 4)

**Date:** 2026-12-02
**Status:** Strategy selected — D (hybrid): minimal M32R interpreter in pure Python inside YEFL, with independent validation against documented semantics, existing decoder, and Ghidra inventory. No external emulator dependency.

## 1. Evaluated candidates

| Candidate | M32R support | Verdict |
|---|---|---|
| QEMU (current 11.x) | No M32R target in target list (19 targets: alpha,arm,avr,hexagon,hppa,i386,loongarch,m68k,microblaze,mips,or1k,ppc,riscv,rx,s390x,sh4,sparc,tricore,xtensa). No m32r target exists in mainline. | Rejected (unavailable). |
| Unicorn Engine | uc_arch enum has no M32R (ARM,ARM64,MIPS,X86,PPC,SPARC,M68K,RISCV,S390X,TRICORE only). | Rejected (unavailable). |
| Renesas M3T-PD32RSIM simulator | Proprietary, Windows-only, Japanese, login-gated download (2006). Instruction-set simulator but not redistributable. | Rejected (licensing/availability). |
| Renesas SDI emulators (M32100T*-EZ-E) | Hardware probes, not software emulators; require physical ECU. | Rejected (hardware, out of scope). |
| GNU binutils `sim/m32r` (CGEN-based) | Full M32R/M32RX/M32R2 instruction-set simulator, open source (GPL). Semantics derived from CGEN tables. | Best independent oracle, but requires a C toolchain + CGEN build on Windows (none installed). Deferred as optional future differential oracle. |
| Ghidra M32R SLEIGH module (ripnet/ghidra-m32r, plus Ghidra's bundled M32R) | Decode + p-code semantics. Ghidra 12.1.4 + M32R module provisioned locally. | Used as decode oracle; p-code execution possible but semantics quality is third-party and unverified. |
| Miasm / angr / capstone | No M32R execution support (capstone installed but no M32R arch). | Rejected. |
| Existing YEFL independent decoder | 54 mnemonics, 39,347 cross-checked rows, 0 disagreements. | Reused for decode validation. |

## 2. Key architectural facts (from public sources)

- M32R: 32-bit RISC, 16 general-purpose registers (R0-R15), 8 control registers, 56-bit accumulator, 83 instructions, 16-bit + 32-bit instruction formats, big-endian, no branch delay slots (plain branches), word-aligned branch targets.
- Control registers (Ghidra SLEIGH order): PSW(0), CBR(1), SPI(2), SPU(3), CR4(4), CR5(5), BPC(6), FPSR(7). R15 aliases SPI (SM=0) or SPU (SM=1).
- PSW bit 0 = C (condition), bit 6 = IE, bit 7 = SM.
- Reset values (Renesas M32100 release notes, EXPERIMENTAL for this ECU): R0-R14=0, R15=SPI=SPU=0x100, BPC=0, PC=0, PSW=0, ACCH/ACCL undefined.

## 3. Recommended strategy

Strategy D (hybrid): implement a minimal M32R interpreter in pure Python under `yefl/native/`, with no external dependency. Semantics are transcribed from the Renesas M32R Family Software Manual and cross-checked against the existing YEFL decoder and Ghidra inventory. The GNU binutils `sim/m32r` is documented as the preferred future differential oracle.

## 4. Rejected alternatives

- Reusing QEMU/Unicorn: no M32R target exists; adding one is a full TCG backend port, out of scope.
- Installing a C toolchain to build sim/m32r: resource-heavy on Windows; deferred. Could be added later as an optional oracle.
- Pretending candidate peripheral addresses are confirmed registers: prohibited by evidence discipline.

## 5. Licensing

Pure-Python implementation written from the public Renesas manual and independently derived encodings. No GPL code copied. Binutils CGEN tables used only as a documented encoding reference (facts), consistent with existing tools/m32r_decoder_crosscheck.py.