# Phase 15 Handoff

**Date:** 2026-12-02

## Summary

YDS DB files are proprietary binary (not dBASE). Header begins with ASCII metadata:
filename padded to 12 bytes, then a tag like "F007T90881F-9302-132", then "SE07031"
and a trailing byte. Last byte appears to be a file/record index (0x00-0x18 for Sys files).

## Observed header structure (candidate)

- Bytes 0-11: filename padded with spaces (e.g. "SEItem.dbf   ").
- Bytes 12-?: version/build tag (e.g. "F007T90878F-9302-116").
- Bytes after tag: "SE" + 4 hex digits + 1 byte index.

## What remains unknown

- Exact field offsets and lengths.
- Record structure and encoding.
- Whether data is compressed/encrypted.
- Loader function in YDS.exe.

## Recommendation

Full DB format recovery requires reverse-engineering YDS.exe's DB loader (static + runtime).
This is a large undertaking; should be prioritized only if YDS parameter/DTC data is
needed for firmware correlation. Historical Phase 7-9 results preserved.