"""Function classification helpers for firmware reverse engineering (Phase 10)."""
from __future__ import annotations
from typing import Any


def classify_function(entry: str, size: int, incoming: int, mem_refs: list[str]) -> str:
    e = int(entry, 16) if isinstance(entry, str) else int(entry)
    if e == 0x200:
        return "startup"
    if e in (0x2D4, 0x2F0, 0x36C):
        return "startup_related"
    mmio = [r for r in mem_refs if "0x80" in r.lower() or "80" in r]
    if len(mmio) >= 5:
        return "hardware_access_heavy"
    if incoming >= 10:
        return "widely_called"
    if size >= 2000:
        return "large_function"
    return "unknown"


def build_inventory(project, firmware_id: str) -> list[dict[str, Any]]:
    fns = project.list_functions(firmware_id)
    out = []
    for f in fns:
        addr = f["entry"]
        refs = project.get_memory_refs(firmware_id, addr)
        out.append({
            "entry": addr,
            "body_size": f["body_size"],
            "incoming_refs": f["incoming_refs"],
            "memory_refs": refs,
            "classification": classify_function(addr, f["body_size"], f["incoming_refs"], refs),
        })
    return out