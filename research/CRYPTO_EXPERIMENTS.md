# Cryptographic Experiments (Phase 9 Extension)

**Date:** 2026-12-02

## Experiments performed

1. Single-byte XOR on 489-byte trailing block (0x13E57-0x1403F): best printable ratio ~0.41. Not meaningful.
2. Firmware constant search (TEA delta, AES S-box prefix, MD5/SHA-1 init): no hits in either firmware.
3. TEA/XTEA not tested (no keys found).
4. AES/DES/Blowfish not available (no crypto library installed; not implemented from scratch).

## Conclusion

No evidence supports a specific cipher. The 489-byte block remains CANDIDATE/UNKNOWN. Additional acquisitions and firmware reverse-engineering (searching for key material and crypto routines) are needed. No decryption claimed.