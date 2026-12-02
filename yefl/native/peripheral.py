"""Generic peripheral model interface (experimental)."""
from __future__ import annotations
from typing import Any


class Peripheral:
    def __init__(self, name: str, base: int, size: int, confidence: str = "EXPERIMENTAL"):
        self.name = name
        self.base = base
        self.size = size
        self.confidence = confidence
        self.accesses: list[dict] = []

    def contains(self, addr: int) -> bool:
        return self.base <= addr < self.base + self.size

    def read(self, addr: int, width: int, pc: int) -> int:
        self.accesses.append({"pc": pc, "addr": addr, "width": width, "kind": "read"})
        raise NotImplementedError

    def write(self, addr: int, width: int, value: int, pc: int) -> None:
        self.accesses.append({"pc": pc, "addr": addr, "width": width, "kind": "write", "value": value})
        raise NotImplementedError