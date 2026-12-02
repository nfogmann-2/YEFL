"""Controlled memory bus for the Native Execution Lab (experimental)."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .exceptions import UnknownMemoryAccess, AlignmentError


@dataclass
class MemoryRegion:
    name: str
    base: int
    size: int
    kind: str  # ROM, RAM, MMIO, UNKNOWN
    confidence: str  # CONFIRMED, CANDIDATE, EXPERIMENTAL, UNKNOWN
    readable: bool = True
    writable: bool = False

    def contains(self, addr: int) -> bool:
        return self.base <= addr < self.base + self.size


@dataclass
class MemoryAccess:
    seq: int
    pc: int
    address: int
    width: int
    kind: str  # read/write
    value: int
    region: str
    confidence: str
    accepted: bool
    policy: str = ""


class MemoryBus:
    POLICY_ALIASES = {
        "STRICT_STOP": "stop",
        "LOG_AND_STOP": "stop",
        "EXPERIMENTAL_REGISTER": "return_configured",
        "stop": "stop",
        "return_zero": "return_zero",
        "return_configured": "return_configured",
    }

    def __init__(self, regions: list[MemoryRegion] | None = None,
                 unknown_policy: str = "stop",
                 experimental_values: dict[int, int] | None = None):
        self.regions = list(regions or [])
        self.unknown_policy = self.POLICY_ALIASES.get(unknown_policy, unknown_policy)
        self.unknown_policy_name = unknown_policy
        self.experimental_values = dict(experimental_values or {})
        self.accesses: list[MemoryAccess] = []
        self._seq = 0
        self._store: dict[int, int] = {}  # for RAM writes

    def add_region(self, r: MemoryRegion) -> None:
        self.regions.append(r)

    def region_for(self, addr: int) -> MemoryRegion | None:
        for r in self.regions:
            if r.contains(addr):
                return r
        return None

    def _log(self, pc, addr, width, kind, value, region_name, conf, accepted, policy=""):
        self._seq += 1
        self.accesses.append(MemoryAccess(
            seq=self._seq, pc=pc & 0xFFFFFFFF, address=addr & 0xFFFFFFFF,
            width=width, kind=kind, value=value & ((1 << (width * 8)) - 1),
            region=region_name, confidence=conf, accepted=accepted, policy=policy))

    def read(self, pc: int, addr: int, width: int) -> int:
        addr &= 0xFFFFFFFF
        r = self.region_for(addr)
        if r is None or not r.readable:
            # unknown/unmapped
            if self.unknown_policy == "stop":
                self._log(pc, addr, width, "read", 0, "UNMAPPED", "UNKNOWN", False, "stop")
                raise UnknownMemoryAccess(f"read of unmapped address 0x{addr:08X} at PC 0x{pc:08X}")
            if self.unknown_policy == "return_zero":
                self._log(pc, addr, width, "read", 0, "UNMAPPED", "UNKNOWN", True, "return_zero")
                return 0
            # return_configured
            v = self.experimental_values.get(addr, 0)
            self._log(pc, addr, width, "read", v, "UNMAPPED", "UNKNOWN", True, "return_configured")
            return v
        # aligned check
        if width > 1 and (addr % width) != 0:
            self._log(pc, addr, width, "read", 0, r.name, r.confidence, False, "misaligned")
            raise AlignmentError(f"misaligned read 0x{addr:08X} width {width}")
        # MMIO: check experimental values first
        if r.kind == "MMIO":
            if addr in self.experimental_values:
                v = self.experimental_values[addr]
                self._log(pc, addr, width, "read", v, r.name, r.confidence, True, "experimental")
                return v
            # unknown MMIO read
            if self.unknown_policy == "stop":
                self._log(pc, addr, width, "read", 0, r.name, r.confidence, False, "stop")
                raise UnknownMemoryAccess(f"read of MMIO address 0x{addr:08X} (no model) at PC 0x{pc:08X}")
            if self.unknown_policy == "return_zero":
                self._log(pc, addr, width, "read", 0, r.name, r.confidence, True, "return_zero")
                return 0
            v = self.experimental_values.get(addr, 0)
            self._log(pc, addr, width, "read", v, r.name, r.confidence, True, "return_configured")
            return v
        # ROM/RAM: big-endian
        if r.kind == "ROM":
            # read from backing store not kept here; use attached rom bytes
            v = self._read_backing(addr, width)
        else:
            v = self._read_ram(addr, width)
        self._log(pc, addr, width, "read", v, r.name, r.confidence, True, "")
        return v

    def write(self, pc: int, addr: int, width: int, value: int) -> None:
        addr &= 0xFFFFFFFF
        value &= (1 << (width * 8)) - 1
        r = self.region_for(addr)
        if r is None:
            if self.unknown_policy == "stop":
                self._log(pc, addr, width, "write", value, "UNMAPPED", "UNKNOWN", False, "stop")
                raise UnknownMemoryAccess(f"write to unmapped address 0x{addr:08X} at PC 0x{pc:08X}")
            self._log(pc, addr, width, "write", value, "UNMAPPED", "UNKNOWN", True, self.unknown_policy)
            return
        if r.kind == "MMIO":
            if self.unknown_policy == "stop":
                self._log(pc, addr, width, "write", value, r.name, r.confidence, False, "stop")
                raise UnknownMemoryAccess(f"write to MMIO address 0x{addr:08X} (no model) at PC 0x{pc:08X}")
            if self.unknown_policy == "return_zero":
                self._log(pc, addr, width, "write", value, r.name, r.confidence, True, "return_zero")
                return
            self._log(pc, addr, width, "write", value, r.name, r.confidence, True, "return_configured")
            return
        if not r.writable:
            if r.kind == "ROM":
                self._log(pc, addr, width, "write", value, r.name, r.confidence, False, "rom_write")
                raise UnknownMemoryAccess(f"write to ROM address 0x{addr:08X} at PC 0x{pc:08X}")
            # RAM read-only? treat as stop
            if self.unknown_policy == "stop":
                self._log(pc, addr, width, "write", value, r.name, r.confidence, False, "readonly")
                raise UnknownMemoryAccess(f"write to read-only region 0x{addr:08X} at PC 0x{pc:08X}")
            self._log(pc, addr, width, "write", value, r.name, r.confidence, True, self.unknown_policy)
            return
        if width > 1 and (addr % width) != 0:
            self._log(pc, addr, width, "write", value, r.name, r.confidence, False, "misaligned")
            raise AlignmentError(f"misaligned write 0x{addr:08X} width {width}")
        if r.kind in ("RAM",):
            self._write_ram(addr, width, value)
        self._log(pc, addr, width, "write", value, r.name, r.confidence, True, "")

    # backing store hooks
    _rom_bytes: bytes | None = None

    def attach_rom(self, data: bytes, base: int = 0) -> None:
        self._rom_bytes = data
        self._rom_base = base

    def _read_backing(self, addr, width):
        if self._rom_bytes is None:
            raise UnknownMemoryAccess("no ROM backing attached")
        off = addr - getattr(self, "_rom_base", 0)
        chunk = self._rom_bytes[off:off + width]
        if len(chunk) < width:
            raise UnknownMemoryAccess(f"ROM read past end at 0x{addr:08X}")
        return int.from_bytes(chunk, "big")

    def _read_ram(self, addr, width):
        # assemble from byte store
        v = 0
        for i in range(width):
            v = (v << 8) | self._store.get(addr + i, 0)
        return v

    def _write_ram(self, addr, width, value):
        for i in range(width):
            self._store[addr + i] = (value >> ((width - 1 - i) * 8)) & 0xFF

    def to_dict(self) -> dict:
        return {
            "regions": [{"name": r.name, "base": r.base, "size": r.size,
                         "kind": r.kind, "confidence": r.confidence,
                         "readable": r.readable, "writable": r.writable}
                        for r in self.regions],
            "unknown_policy": self.unknown_policy,
            "access_count": len(self.accesses),
        }