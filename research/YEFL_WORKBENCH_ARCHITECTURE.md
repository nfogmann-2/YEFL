# YEFL Workbench Architecture

**Date:** 2026-12-02  
**Status:** MVP — Function Analysis vertical slice.

## 1. Technology choice

**PySide6 (Qt 6)** was selected. Rationale:
- Windows-compatible, actively maintained.
- Python-native (pip installable).
- Strong support for large table/list widgets, splitters, tabs.
- Good performance for disassembly listings.
- Graph visualization available via Qt Graphics View (future).

Alternatives considered: PyQt6 (similar, but PySide6 has more permissive licensing and is the official Qt binding). tkinter (built-in but limited for large listings and graph viz).

## 2. Architecture

```
yefl/
  core.py          — Project API (shared by CLI and GUI)
  workbench/
    __init__.py
    __main__.py    — python -m yefl.workbench entry point
    main_window.py — MainWindow + FunctionAnalysisPanel
  cli.py           — `yefl workbench` command
```

- `core.Project` provides structured data access (firmware, functions, disassembly, callers/callees, memory refs, maps, simulation models).
- The GUI consumes `Project` directly; no terminal parsing.
- Analysis logic stays in `yefl/` and `tools/`; the GUI is presentation only.

## 3. Current capabilities (MVP)

- Launch YEFL Workbench (`python -m yefl.workbench` or `yefl workbench`).
- Select firmware variant (6D3 / 6BU) from a dropdown.
- Browse the function list (all functions from the Ghidra inventory).
- Search by address or name.
- Open a function → view disassembly (address, length, mnemonic, operands).
- View properties (entry, name, body_size, incoming_refs, confidence, callers, callees, memory ref count).
- View callers, callees, and memory references in a separate tab.
- Status bar shows project path.

## 4. Planned modules (not yet implemented)

- Firmware Explorer (raw byte inspection, cross-references).
- Memory Map (visual region browser).
- Call Graph (interactive graph visualization).
- Signal Chains (chain navigator).
- Evidence Browser (manual page / diagram links).
- Simulator (model runner with inputs/outputs).

## 5. Testing

- `tests/test_core.py` — 11 tests for the core API.
- `tests/test_workbench.py` — 3 smoke tests (import, construction, real DB).
- GUI tests use offscreen platform (`QT_QPA_PLATFORM=offscreen`).

## 6. Launch

```powershell
python -m yefl.workbench
# or
python -m yefl workbench
# optional db path
python -m yefl workbench path\to\yefl.db
```
PY