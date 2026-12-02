# Native Execution Known Issues (Phase 4)

1. Exact MCU part number unknown; memory map unverified; reset values experimental.
2. 0x800004 and other candidate addresses are not confirmed peripheral registers.
3. No peripheral models; any MMIO access stops execution (by default).
4. Decoder covers ~54 mnemonics (same scope as independent cross-check); rare instructions may be unsupported and will stop execution with a clear report.
5. No delay-slot handling needed (M32R has plain branches) — but VLIW 16-bit parallel (AA bit) not modelled.
6. 56-bit accumulator (ACCH/ACCL) only partially modelled.
7. Interrupts/EIT not modelled.
8. Workbench integration deferred (backend-first); no GUI view yet.
9. Optional differential oracle (GNU sim/m32r) not built — requires C toolchain not present on this Windows host.