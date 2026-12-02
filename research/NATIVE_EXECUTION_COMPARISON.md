# Native Execution Comparison — 6D3 vs 6BU

**Date:** 2026-12-02

| Item | 6D3 | 6BU |
|---|---|---|
| Reset vector | BRA 0x200 (shared) | BRA 0x200 (shared) |
| Startup bytes 0x200-0x22D | byte-identical | byte-identical |
| First unknown access | 0x800004 write 0 at 0x20C | 0x800004 write 0 at 0x20C |
| Init function entry | 0xD3A4 | 0xD750 |
| 0x800004 references | 1 (startup only) | 1 (startup only) |

Conclusion: the first unknown hardware access is shared and occurs before any variant-specific code. No evidence distinguishes its device role. It remains CANDIDATE; execution stops safely in both variants. Deeper execution requires either documented peripheral behavior or hardware tracing.