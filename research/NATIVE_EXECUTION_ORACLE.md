# GNU sim/m32r Differential Oracle Investigation

**Date:** 2026-12-02

## Candidate

GNU binutils `sim/m32r` — CGEN-based instruction-set simulator supporting
m32r, m32rx, and m32r2. Open source (GPL-3). Semantics are generated from
the same CGEN CPU description used by gas/objdump, making it an independent
implementation suitable for differential testing.

## Build feasibility on this host

- No C compiler (gcc/clang/cl) installed.
- No make/gmake installed.
- No POSIX shell environment (MSYS2/Cygwin) installed.
- No docker available.
- CGEN is a Scheme-based tool; pre-generated decoder/semantic files are
  present in release tarballs but regenerating requires CGEN.

Conclusion: building sim/m32r on this Windows host is not practical without
installing a full MinGW/MSYS2 toolchain (~hundreds of MB) and a POSIX build
environment. This conflicts with the resource-management preference for no
duplicate toolchains and no mandatory external dependencies.

## Decision

Deferred. The YEFL interpreter is validated instead by:
- Independent expected results derived from the Renesas M32R Family Software
  Manual (DOCUMENTED).
- Cross-check against the existing independent decoder (39,347 rows, 0
  disagreements).
- Cross-check against Ghidra inventory disassembly.
- Hand-constructed state-transition tests.

If a future session installs MSYS2/MinGW, sim/m32r can be built in an
isolated directory and used as an optional differential oracle. It must never
be treated as automatically correct; disagreements must be investigated against
the manual, not assumed to be YEFL bugs.

## Licensing note

sim/m32r is GPL. It would be used only as an external test oracle (executed,
not linked), so it does not affect YEFL's licensing. No GPL code is copied
into the repository.