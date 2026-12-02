# Native Execution — 6BU (Sport.MPC)

**Date:** 2026-12-02
**Confidence:** Reset/startup execution `EXPERIMENTAL`; 0x800004 access `CANDIDATE`.

Identical reset/startup sequence to 6D3 through 0x22D. Init function entry differs: 0x0000D750 (vs 0xD3A4 in 6D3). First unknown access is the same: 0x00800004 write of 0 at 0x20C. No service-manual evidence for the address. Role remains CANDIDATE.