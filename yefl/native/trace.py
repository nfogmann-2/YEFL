"""Structured execution traces."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TraceEvent:
    seq: int
    pc_before: int
    pc_after: int
    raw: int
    length: int
    mnemonic: str
    state_before: dict
    state_after: dict
    mem_accesses: list[dict] = field(default_factory=list)
    stop: bool = False
    stop_reason: str | None = None


class Trace:
    def __init__(self, max_events: int = 100000):
        self.events: list[TraceEvent] = []
        self.max_events = max_events
        self.truncated = False

    def append(self, ev: TraceEvent) -> bool:
        if len(self.events) >= self.max_events:
            self.truncated = True
            return False
        self.events.append(ev)
        return True

    def to_list(self) -> list[dict]:
        out = []
        for e in self.events:
            out.append({
                "seq": e.seq,
                "pc_before": f"0x{e.pc_before:08X}",
                "pc_after": f"0x{e.pc_after:08X}",
                "raw": f"0x{e.raw:08X}",
                "length": e.length,
                "mnemonic": e.mnemonic,
                "state_before": e.state_before,
                "state_after": e.state_after,
                "mem_accesses": e.mem_accesses,
                "stop": e.stop,
                "stop_reason": e.stop_reason,
            })
        return out