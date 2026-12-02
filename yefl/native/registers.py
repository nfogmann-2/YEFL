"""M32R CPU state model (experimental).

The field layout follows the Renesas M32R Family Software Manual and the
Ghidra M32R SLEIGH module (research/M32R_SLEIGH_PROVENANCE.md). It is an
experimental model: control-register semantics are documented, not verified
for this specific ECU.
"""
from __future__ import annotations
from dataclasses import dataclass, field


CR_NAMES = ["PSW", "CBR", "SPI", "SPU", "CR4", "CR5", "BPC", "FPSR"]
REG_NAMES = ["R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7",
             "R8", "R9", "R10", "R11", "R12", "FP", "LR", "SP"]


@dataclass
class CPUState:
    regs: list[int] = field(default_factory=lambda: [0] * 16)
    pc: int = 0
    psw: int = 0
    cr: list[int] = field(default_factory=lambda: [0] * 8)
    acc: int = 0  # 56-bit accumulator (experimental)
    halted: bool = False
    stop_reason: str | None = None

    def reg_name(self, i: int) -> str:
        return REG_NAMES[i]

    def cr_name(self, i: int) -> str:
        return CR_NAMES[i]

    def _sm(self) -> int:
        return (self.psw >> 7) & 1

    def get_reg(self, i: int) -> int:
        if i == 15:
            # R15 aliases SPI (SM=0) or SPU (SM=1)
            idx = 3 if self._sm() else 2
            return self.cr[idx] & 0xFFFFFFFF
        return self.regs[i] & 0xFFFFFFFF

    def set_reg(self, i: int, v: int) -> None:
        v &= 0xFFFFFFFF
        if i == 15:
            idx = 3 if self._sm() else 2
            self.cr[idx] = v
        self.regs[i] = v

    def get_cr(self, i: int) -> int:
        return self.cr[i] & 0xFFFFFFFF

    def set_cr(self, i: int, v: int) -> None:
        self.cr[i] = v & 0xFFFFFFFF

    def psw_c(self) -> int:
        return self.psw & 1

    def set_psw_c(self, v: int) -> None:
        self.psw = (self.psw & ~1) | (v & 1)

    def snapshot(self) -> dict:
        return {
            "regs": [r & 0xFFFFFFFF for r in self.regs],
            "pc": self.pc & 0xFFFFFFFF,
            "psw": self.psw & 0xFFFFFFFF,
            "cr": [c & 0xFFFFFFFF for c in self.cr],
            "acc": self.acc,
            "halted": self.halted,
            "stop_reason": self.stop_reason,
        }