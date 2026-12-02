# Native Execution Validation (Phase 4)

- 183 tests passing (172 baseline + 11 native).
- Native tests: CPU state, decode, memory big-endian, unknown memory stop, branches, call/return, firmware hash load, startup smoke (6D3 & 6BU), trace determinism.
- Decode cross-validated against tools/m32r_decoder_crosscheck.py (54 mnemonics, 39,347 rows).
- Startup determinism verified: identical traces across two runs for both variants.