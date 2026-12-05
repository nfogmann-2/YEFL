# YDS Installation Inventory (Phase 14)

**Date:** 2026-12-02

## Installation path

`C:\Program Files\YDS`

## Structure

- `YDS.exe` (4,774,400 bytes) — main application.
- `InstImage/` — installer image containing DB/, Driver/, Setup files.
- `Driver/` — ISO_adap.inf/.sys (USB/ISO adapter driver).
- `Readme.txt`, `YdisTemp.XLT`.

## Database files (InstImage/DB)

- `Comm/` — 13 .dbf files (SEAct, SEAnybit, SEBit, SEByte, SEConv, SEForm, SEItem, SEMap, SEMess, SEPat, SESwitch, SEUnit, SESpec.dll).
- `Sys/` — 28 .dbf files (SE0000-SE0018, SE1000-SE1007, SE1010).
- `YDIS.Msg`, `YDSINFO.CFG`.

## File format

The .dbf files are NOT standard dBASE. Header begins with ASCII metadata
(e.g. "SEItem.dbf  F007T..."). Format is proprietary YDS internal database.
No dbf library available. No readable parameter strings found via ASCII/UTF-16
extraction from YDS.exe or DB files.

## Analysis status

- Installation inventoried (60 files).
- DB format: proprietary, not yet decoded.
- No ECU identifiers, parameter definitions, or DTCs extracted yet.
- Full extraction requires reverse-engineering YDS.exe or the DB format.

## Evidence protection

No YDS binaries committed. All analysis read-only.