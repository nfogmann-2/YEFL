# Phase 10 Handoff

**Date:** 2026-12-02

## Scope

Phase 10 focuses on deep firmware reverse engineering of VX1100.MPC (6D3) and Sport.MPC (6BU).

K-TAG 81,984-byte backups are explicitly excluded from further research.

## Progress

- Fixed core.py _callgraph caching bug (shadowed method).
- Added function_analysis module and CLI `functions classify`.
- Classification results (6D3): 657 functions — 149 hardware_access_heavy, 26 widely_called, 3 startup_related, 1 startup, 478 unknown.
- K-TAG exclusion note added to KNOWN_ISSUES.md.

## Remaining work

- Reconstruct main control flow, sensor processing, control output, diagnostic logic.
- Cross-variant comparison of corresponding functions.
- Native execution coverage for reachable paths.
- Simulation integration based on reconstructed behavior.

## Evidence discipline

All findings remain CANDIDATE/UNKNOWN until independently verified. No hardware semantics invented.