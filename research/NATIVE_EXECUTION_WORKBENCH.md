# Native Execution Workbench (Phase 6)

**Date:** 2026-12-02

## Features

- Create session from firmware path.
- Step, Run N, Run background (QThread worker with cancel).
- Reset session.
- Breakpoint add/remove (address-based, no firmware patching).
- Register/state display.
- Paginated trace table with PC and mnemonic filters.
- Status reporting of stop reason.

## Limitations

- No breakpoint enable/disable toggle UI yet.
- No background progress bar.
- Trace filtering is client-side over a fetched page.
- No memory-access inspector tab yet.