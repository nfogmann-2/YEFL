# Auxiliary Memory Analysis (Phase 7)

**Date:** 2026-12-02

## Evidence

- VX1100 (81,984 bytes): sha256 f1ce8fa1b0c44bb6efb59e8a405c15706a500a9988921a2d1f0d463fa785e131
- VX1100_2 (81,984 bytes): sha256 64b75bcf7c1c3361b96b0b4b918b98a949707639094c60e47202bb757b5d6c50

Both high entropy (~7.9975). NOT identical overall. Largest identical region: 489 bytes at 0x13E57-0x1403F (trailing). Plus 59 bytes at 0xC-0x46 and 10 bytes at 0x0-0x9. ~1057 identical bytes total.

## 64-byte boundary

Size = 0x14000 + 0x40. First 64 bytes and last 64 bytes differ in entropy/content. Last 64 bytes are part of the shared 489-byte trailing region. No confirmed header/trailer.

## Compression signatures

None found (no zlib/gzip/xz/zip/bzip2/png magic).

## Firmware correlation

Run `yefl auxiliary correlate` to check for shared byte sequences with 512KiB images.

## Conclusion

Evidence is insufficient to classify as encrypted/compressed/executable. The shared trailing region may be a common checksum, key, or padding, but cannot be confirmed without additional evidence. Classification: UNKNOWN for device role; CANDIDATE for "shared high-entropy trailing block".