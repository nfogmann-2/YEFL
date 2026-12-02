"""Core API for YEFL — shared by CLI and Workbench.

Provides structured access to firmware metadata, functions, disassembly, call
graph, memory references, and evidence. No GUI or CLI dependencies.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .db import Database


class Project:
    """Handle to a YEFL project (SQLite database + optional report cache)."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db = Database(self.db_path)
        self._callgraph_cache: dict[str, Any] | None = None
        self._callgraph_path: Path | None = None
        self._native_sessions: dict[str, Any] = {}
        self._native_counter = 0

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "Project":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ---- firmware ----
    def list_firmware(self) -> list[dict[str, Any]]:
        rows = self.db.list_firmware()
        return [dict(r) for r in rows]

    def get_firmware(self, firmware_id: str) -> dict[str, Any] | None:
        row = self.db.get_firmware(firmware_id)
        return dict(row) if row else None

    # ---- inventory helpers ----
    def _inventory(self, firmware_id: str) -> dict[str, Any] | None:
        return self.db.latest_analysis(firmware_id, "ghidra_inventory")

    def list_functions(self, firmware_id: str) -> list[dict[str, Any]]:
        inv = self._inventory(firmware_id)
        if not inv:
            return []
        out = []
        for f in inv.get("functions", []):
            out.append({
                "entry": f["entry"],
                "name": f["name"],
                "body_size": f["body_size"],
                "incoming_refs": f.get("incoming_refs", 0),
                "confidence": f.get("confidence", "UNKNOWN"),
            })
        return out

    def get_function(self, firmware_id: str, address: str | int) -> dict[str, Any] | None:
        if isinstance(address, int):
            target = address
        else:
            target = int(str(address).replace("0x", "").replace("0X", ""), 16)
        for f in self.list_functions(firmware_id):
            if int(f["entry"], 16) == target:
                return f
        return None

    def get_disassembly(self, firmware_id: str, entry: str | int, limit: int = 2000) -> list[dict[str, Any]]:
        inv = self._inventory(firmware_id)
        if not inv:
            return []
        entry_int = int(str(entry).replace("0x", "").replace("0X", ""), 16)
        f = self.get_function(firmware_id, entry_int)
        if not f:
            return []
        body_size = f["body_size"]
        end = entry_int + body_size
        rows = []
        for i in inv.get("instructions_sample", []):
            a = int(i["address"], 16)
            if entry_int <= a < end:
                rows.append({"address": i["address"], "length": i["length"],
                             "mnemonic": i["mnemonic"], "text": i["text"]})
        rows.sort(key=lambda x: int(x["address"], 16))
        return rows[:limit]

    # ---- call graph ----
    def _callgraph(self) -> dict[str, Any]:
        if self._callgraph_cache is not None:
            return self._callgraph_cache
        # try default report path
        candidates = [
            self.db_path.parent.parent / "workspace" / "reports" / "m32r_callgraph.json",
            Path("workspace/reports/m32r_callgraph.json"),
        ]
        for c in candidates:
            if c.is_file():
                self._callgraph_cache = json.loads(c.read_text(encoding="utf-8"))
                self._callgraph_path = c
                return self._callgraph_cache
        self._callgraph_cache = {}
        return self._callgraph_cache

    def get_callers(self, firmware_id: str, address: str | int) -> list[str]:
        key = _norm_addr(address)
        label = _label_for(firmware_id)
        g = self._callgraph().get(label, {})
        node = g.get("nodes", {}).get(key)
        if not node:
            return []
        return node.get("callers", [])

    def get_callees(self, firmware_id: str, address: str | int) -> list[str]:
        key = _norm_addr(address)
        label = _label_for(firmware_id)
        g = self._callgraph().get(label, {})
        node = g.get("nodes", {}).get(key)
        if not node:
            return []
        return node.get("callees", [])

    def get_memory_refs(self, firmware_id: str, address: str | int) -> list[str]:
        key = _norm_addr(address)
        label = _label_for(firmware_id)
        g = self._callgraph().get(label, {})
        return g.get("memory_refs", {}).get(key, [])

    def search_functions(self, firmware_id: str, query: str) -> list[dict[str, Any]]:
        q = query.strip().lower()
        out = []
        for f in self.list_functions(firmware_id):
            if q in f["entry"].lower() or q in f["name"].lower():
                out.append(f)
        return out

    # ---- maps ----
    def list_maps(self, firmware_id: str | None = None) -> list[dict[str, Any]]:
        from . import maps as maps_module
        return maps_module.list_hypotheses(self.db, firmware=firmware_id)

    # ---- simulation ----
    def list_simulation_models(self) -> list[dict[str, Any]]:
        from . import simulation_models as sm
        return [{"model_id": m.model_id, "description": m.description,
                 "required_signals": list(m.required_signals)} for m in sm.MODEL_REGISTRY.values()]

    # ---- native execution (experimental) ----
    def native_info(self) -> dict[str, Any]:
        from . import native
        return {
            "component": "Native Execution Lab",
            "status": "experimental",
            "cpu": "M32R (IDENTIFIED family; exact MCU UNKNOWN)",
            "modules": list(native.__all__),
        }

    def native_create_session(self, firmware_path: str | Path, *,
                              limit: int = 1000, policy: str = "stop",
                              reset_pc: int = 0, reset_sp: int = 0x100) -> str:
        from .native.loader import load_firmware
        from .native.session import NativeSession
        img = load_firmware(firmware_path)
        sess = NativeSession(img, unknown_policy=policy,
                            reset_pc=reset_pc, reset_sp=reset_sp,
                            max_instructions=limit)
        self._native_counter += 1
        sid = f"NSESS-{self._native_counter}"
        self._native_sessions[sid] = sess
        return sid

    def native_get_session(self, session_id: str):
        if session_id not in self._native_sessions:
            raise KeyError(session_id)
        return self._native_sessions[session_id]

    def native_step(self, session_id: str) -> dict[str, Any]:
        return self.native_get_session(session_id).step()

    def native_run_for(self, session_id: str, n: int) -> dict[str, Any]:
        return self.native_get_session(session_id).run_for(n)

    def native_run_until(self, session_id: str, addr: int) -> dict[str, Any]:
        return self.native_get_session(session_id).run_until(addr)

    def native_reset(self, session_id: str) -> None:
        self.native_get_session(session_id).reset()

    def native_state(self, session_id: str) -> dict[str, Any]:
        return self.native_get_session(session_id).state.snapshot()

    def native_report(self, session_id: str) -> dict[str, Any]:
        return self.native_get_session(session_id).report()

    def native_trace(self, session_id: str, offset: int = 0, limit: int = 200) -> list[dict]:
        evs = self.native_get_session(session_id).trace.to_list()
        return evs[offset:offset + limit]

    def native_memory_accesses(self, session_id: str, offset: int = 0, limit: int = 200) -> list[dict]:
        sess = self.native_get_session(session_id)
        accs = [a.__dict__ for a in sess.bus.accesses]
        return accs[offset:offset + limit]

    def native_add_breakpoint(self, session_id: str, addr: int) -> None:
        self.native_get_session(session_id).add_breakpoint(addr)

    def native_remove_breakpoint(self, session_id: str, addr: int) -> None:
        self.native_get_session(session_id).remove_breakpoint(addr)

    def native_run_startup(self, firmware_path: str | Path, *,
                           limit: int = 200, policy: str = "stop",
                           reset_pc: int = 0, reset_sp: int = 0x100) -> dict[str, Any]:
        from .native.loader import load_firmware
        from .native.session import NativeSession
        img = load_firmware(firmware_path)
        sess = NativeSession(img, unknown_policy=policy,
                            reset_pc=reset_pc, reset_sp=reset_sp,
                            max_instructions=limit)
        return sess.run()


def _norm_addr(address: str | int) -> str:
    if isinstance(address, int):
        return f"0x{address:06x}"
    s = address.strip().lower()
    if not s.startswith("0x"):
        s = "0x" + s
    return f"0x{int(s, 16):06x}"


def _label_for(firmware_id: str) -> str:
    fid = firmware_id.upper()
    if "F1ABD4C9AC6B" in fid:
        return "6D3"
    if "5675CD818B25" in fid:
        return "6BU"
    return "6D3"
