"""Native execution session orchestration."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from .registers import CPUState
from .memory import MemoryBus, MemoryRegion
from .decoder import decode
from .executor import execute_one
from .trace import Trace, TraceEvent
from .loader import FirmwareImage, load_firmware
from .exceptions import NativeError, UnsupportedInstruction, UnknownMemoryAccess


def default_memory_map(variant: str) -> list[MemoryRegion]:
    # Experimental, documented assumptions. ROM at 0x0 size 512KiB.
    return [
        MemoryRegion("firmware_rom", 0x00000000, 0x00080000, "ROM", "CANDIDATE",
                     readable=True, writable=False),
        MemoryRegion("high_mmio_candidate", 0x00800000, 0x00020000, "MMIO", "CANDIDATE",
                     readable=True, writable=True),
    ]


class NativeSession:
    def __init__(self, image: FirmwareImage, unknown_policy: str = "stop",
                 reset_pc: int = 0x00000000, reset_sp: int = 0x00000100,
                 max_instructions: int = 10000, max_trace: int = 100000):
        self.image = image
        self.unknown_policy = unknown_policy
        self.unknown_policy_name = unknown_policy
        self.reset_pc = reset_pc
        self.reset_sp = reset_sp
        self.max_instructions = max_instructions
        self.bus = MemoryBus(regions=default_memory_map(image.variant),
                             unknown_policy=unknown_policy)
        self.bus.attach_rom(image.data, 0)
        self.state = CPUState()
        self.state.pc = reset_pc & 0xFFFFFFFF
        self.state.psw = 0
        self.state.set_cr(2, reset_sp)  # SPI
        self.state.set_cr(3, reset_sp)  # SPU
        self.state.set_reg(15, reset_sp)  # SP (alias)
        self.trace = Trace(max_events=max_trace)
        self.instructions_executed = 0
        self.stop_reason: str | None = None
        self.error: str | None = None
        self.breakpoints: set[int] = set()
        self._id = None

    def add_breakpoint(self, addr: int) -> None:
        self.breakpoints.add(addr & 0xFFFFFFFF)

    def remove_breakpoint(self, addr: int) -> None:
        self.breakpoints.discard(addr & 0xFFFFFFFF)

    def step(self) -> dict:
        if self.state.halted:
            return {"halted": True, "reason": self.state.stop_reason}
        if self.state.pc in self.breakpoints:
            self.state.halted = True
            self.state.stop_reason = f"breakpoint at 0x{self.state.pc:08X}"
            self.stop_reason = self.state.stop_reason
            return {"halted": True, "reason": self.stop_reason}
        pc = self.state.pc
        # read instruction bytes (4 max)
        try:
            raw4 = int.from_bytes(self.image.data[pc:pc+4], "big") if pc + 4 <= len(self.image.data) else 0
        except Exception:
            raw4 = 0
        ins = decode(self.image.data, pc)
        if ins is None:
            self.state.halted = True
            self.state.stop_reason = f"undecodable instruction at 0x{pc:08X}"
            self.stop_reason = self.state.stop_reason
            return {"halted": True, "reason": self.stop_reason}
        # snapshot before
        sb = self.state.snapshot()
        mem_before = len(self.bus.accesses)
        # execute
        try:
            res = execute_one(self.state, self.bus, ins)
        except (UnsupportedInstruction, UnknownMemoryAccess) as e:
            self.state.halted = True
            self.state.stop_reason = str(e)
            self.stop_reason = self.state.stop_reason
            self.error = str(e)
            # record a stop trace event
            self.trace.append(TraceEvent(
                seq=self.instructions_executed + 1,
                pc_before=pc, pc_after=self.state.pc,
                raw=ins.raw, length=ins.length, mnemonic=ins.mnemonic,
                state_before=sb, state_after=self.state.snapshot(),
                mem_accesses=self.bus.accesses[mem_before:],
                stop=True, stop_reason=self.stop_reason))
            return {"halted": True, "reason": self.stop_reason}
        except Exception as e:
            self.state.halted = True
            self.state.stop_reason = f"exception: {e}"
            self.stop_reason = self.state.stop_reason
            self.error = str(e)
            return {"halted": True, "reason": self.stop_reason}

        self.instructions_executed += 1
        # append trace
        self.trace.append(TraceEvent(
            seq=self.instructions_executed,
            pc_before=pc, pc_after=self.state.pc,
            raw=ins.raw, length=ins.length, mnemonic=ins.mnemonic,
            state_before=sb, state_after=self.state.snapshot(),
            mem_accesses=self.bus.accesses[mem_before:],
            stop=False, stop_reason=None))
        # check max
        if self.instructions_executed >= self.max_instructions:
            self.state.halted = True
            self.state.stop_reason = "instruction limit reached"
            self.stop_reason = self.state.stop_reason
        return {"halted": self.state.halted, "reason": self.stop_reason,
                "pc": self.state.pc, "mnemonic": ins.mnemonic}

    def run(self) -> dict:
        while not self.state.halted and self.instructions_executed < self.max_instructions:
            r = self.step()
            if r.get("halted"):
                break
        return self.report()

    def run_for(self, n: int) -> dict:
        target = self.instructions_executed + n
        while (not self.state.halted and self.instructions_executed < self.max_instructions
               and self.instructions_executed < target):
            r = self.step()
            if r.get("halted"):
                break
        return self.report()

    def run_until(self, addr: int) -> dict:
        while not self.state.halted and self.instructions_executed < self.max_instructions:
            if self.state.pc == (addr & 0xFFFFFFFF):
                break
            r = self.step()
            if r.get("halted"):
                break
        return self.report()

    def reset(self) -> None:
        self.state = CPUState()
        self.state.pc = self.reset_pc & 0xFFFFFFFF
        self.state.psw = 0
        self.state.set_cr(2, self.reset_sp)
        self.state.set_cr(3, self.reset_sp)
        self.state.set_reg(15, self.reset_sp)
        self.bus = MemoryBus(regions=default_memory_map(self.image.variant),
                             unknown_policy=self.unknown_policy)
        self.bus.attach_rom(self.image.data, 0)
        self.trace = Trace(max_events=self.trace.max_events)
        self.instructions_executed = 0
        self.stop_reason = None
        self.error = None
        self.state.halted = False
        self.state.stop_reason = None

    def report(self) -> dict:
        return {
            "variant": self.image.variant,
            "firmware_sha256": self.image.sha256,
            "firmware_size": self.image.size,
            "reset_pc": self.reset_pc,
            "reset_sp": self.reset_sp,
            "unknown_policy": self.unknown_policy,
            "instructions_executed": self.instructions_executed,
            "stop_reason": self.stop_reason,
            "error": self.error,
            "final_pc": self.state.pc,
            "final_sp": self.state.get_reg(15),
            "memory_accesses": len(self.bus.accesses),
            "trace_events": len(self.trace.events),
            "trace_truncated": self.trace.truncated,
        }

    def export_trace(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.trace.to_list(), indent=2), encoding="utf-8")

    def to_dict(self) -> dict:
        return {
            "report": self.report(),
            "memory_bus": self.bus.to_dict(),
            "cpu_state": self.state.snapshot(),
        }