"""Single-instruction execution for the experimental M32R core."""
from __future__ import annotations
from .registers import CPUState
from .memory import MemoryBus
from .decoder import Decoded
from .exceptions import UnsupportedInstruction


def _s32(v): 
    v &= 0xFFFFFFFF
    return v - 0x100000000 if v & 0x80000000 else v


def execute_one(state: CPUState, bus: MemoryBus, ins: Decoded) -> dict:
    pc_before = state.pc
    m = ins.mnemonic
    length = ins.length
    regs_before = list(state.regs)
    mem_before = len(bus.accesses)

    def R(i): return state.get_reg(i)
    def setR(i, v): state.set_reg(i, v)
    def C(): return state.psw_c()
    def setC(v): state.set_psw_c(v)

    # ---- arithmetic / logical ----
    if m == "NOP":
        pass
    elif m == "ADD":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) + R(s))
    elif m == "ADDX":
        d, s = ins.regs[0], ins.regs[1]
        res = R(d) + R(s) + C()
        setC(1 if res > 0xFFFFFFFF else 0)
        setR(d, res)
    elif m == "ADDI":
        d = ins.regs[0]
        setR(d, R(d) + (ins.imm or 0))
    elif m == "ADD3":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(s) + (ins.disp if ins.disp is not None else (ins.imm or 0)))
    elif m == "SUB":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) - R(s))
    elif m == "SUBX":
        d, s = ins.regs[0], ins.regs[1]
        res = R(d) - R(s) - C()
        setC(1 if res < 0 else 0)
        setR(d, res)
    elif m == "MUL":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) * R(s))
    elif m == "AND":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) & R(s))
    elif m == "OR":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) | R(s))
    elif m == "XOR":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) ^ R(s))
    elif m == "NOT":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, ~R(s))
    elif m == "AND3":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(s) & (ins.imm or 0))
    elif m == "OR3":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(s) | (ins.imm or 0))
    elif m == "XOR3":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(s) ^ (ins.imm or 0))
    elif m in ("SLL",):
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) << (R(s) & 0x1F))
    elif m in ("SRL",):
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(d) >> (R(s) & 0x1F))  # logical for unsigned
    elif m in ("SRA",):
        d, s = ins.regs[0], ins.regs[1]
        v = _s32(R(d))
        setR(d, v >> (R(s) & 0x1F))
    elif m in ("SLLI",):
        d = ins.regs[0]
        setR(d, R(d) << (ins.imm or 0))
    elif m in ("SRLI",):
        d = ins.regs[0]
        setR(d, R(d) >> (ins.imm or 0))
    elif m in ("SRAI",):
        d = ins.regs[0]
        v = _s32(R(d))
        setR(d, v >> (ins.imm or 0))
    elif m in ("SLL3",):
        # SLL3 Rd,Rs,#imm16 (shift amount in imm16? crosscheck disp None, imm None for ADD3-style)
        # Actually SLL3 Rd,Rs,#uimm5? Renesas: SLL3 Rd,Rs,#imm5? Hmm. Treat imm as amount if present.
        d, s = ins.regs[0], ins.regs[1]
        amt = ins.imm if ins.imm is not None else (ins.disp or 0)
        setR(d, R(s) << (amt & 0x1F))
    elif m in ("SRL3", "SRA3"):
        d, s = ins.regs[0], ins.regs[1]
        amt = ins.imm if ins.imm is not None else (ins.disp or 0)
        if m == "SRL3":
            setR(d, R(s) >> (amt & 0x1F))
        else:
            v = _s32(R(s))
            setR(d, v >> (amt & 0x1F))
    elif m == "CMP":
        d, s = ins.regs[0], ins.regs[1]
        a, b = _s32(R(d)), _s32(R(s))
        setC(1 if a < b else 0)
    elif m == "CMPU":
        d, s = ins.regs[0], ins.regs[1]
        setC(1 if R(d) < R(s) else 0)
    elif m == "CMPI":
        s = ins.regs[0] if ins.regs else 0
        # CMPI Rs,#simm16: compare Rs with imm
        if not ins.regs:
            s = 0
        imm = ins.imm if ins.imm is not None else 0
        setC(1 if _s32(R(s)) < _s32(imm & 0xFFFFFFFF) else 0)
    # ---- moves / loads of immediates ----
    elif m == "MV":
        d, s = ins.regs[0], ins.regs[1]
        setR(d, R(s))
    elif m == "LDI":
        d = ins.regs[0]
        setR(d, ins.imm if ins.imm is not None else 0)
    elif m == "LD24":
        d = ins.regs[0]
        setR(d, (ins.imm or 0) & 0xFFFFFF)
    elif m == "SETH":
        d = ins.regs[0]
        setR(d, (R(d) & 0xFFFF) | ((ins.imm or 0) << 16))
    elif m == "MVFC":
        d = ins.regs[0]
        ci = ins.cr if ins.cr is not None else 0
        setR(d, state.get_cr(ci))
    elif m == "MVTC":
        # source register in regs[0]; cr in ins.cr
        s = ins.regs[0]
        ci = ins.cr if ins.cr is not None else 0
        state.set_cr(ci, R(s))
        if ci == 0:  # PSW
            state.psw = R(s)
    # ---- push/pop ----
    elif m == "PUSH":
        r = ins.regs[0]
        state.set_reg(15, R(15) - 4)
        bus.write(state.pc, R(15), 4, R(r))
    elif m == "POP":
        r = ins.regs[0]
        v = bus.read(state.pc, R(15), 4)
        setR(r, v)
        state.set_reg(15, R(15) + 4)
    # ---- loads/stores ----
    elif m in ("LD", "LDB", "LDUB", "LDH", "LDUH", "ST", "STB", "STH", "STH"):
        _mem_op(state, bus, ins, m)
    # ---- branches ----
    elif m == "BC":
        if C():
            state.pc = ins.target
            _finish(state, None)
            return _result(pc_before, state, ins, bus, mem_before)
        # else fall through
    elif m == "BNC":
        if not C():
            state.pc = ins.target
            _finish(state, None)
            return _result(pc_before, state, ins, bus, mem_before)
    elif m == "BRA":
        state.pc = ins.target
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m == "BL":
        state.set_reg(14, pc_before + length)
        state.pc = ins.target
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m == "JL":
        r = ins.regs[0]
        state.set_reg(14, pc_before + length)
        state.pc = R(r)
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m == "JMP":
        r = ins.regs[0]
        state.pc = R(r)
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m == "RET":
        state.pc = R(14)
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m == "RTE":
        state.pc = state.get_cr(6)  # BPC
        _finish(state, None)
        return _result(pc_before, state, ins, bus, mem_before)
    elif m in ("BEQ", "BNE", "BEQZ", "BNEZ", "BLTZ", "BGEZ", "BLEZ", "BGTZ"):
        _cond_branch(state, ins, m)
        if state.pc != pc_before + length:
            _finish(state, None)
            return _result(pc_before, state, ins, bus, mem_before)
    else:
        raise UnsupportedInstruction(f"unsupported instruction {m} at 0x{pc_before:08X}")

    # default PC advance
    state.pc = (pc_before + length) & 0xFFFFFFFF
    return _result(pc_before, state, ins, bus, mem_before)


def _mem_op(state, bus, ins, m):
    regs = ins.regs
    # forms:
    # 16-bit reg-indirect: ST/ LD Rd,@Rs  -> regs=[Rd,Rs], disp=None
    # 32-bit: regs=[Rd,Rs], disp=sign16
    rd = regs[0]
    rs = regs[1] if len(regs) > 1 else regs[0]
    base = state.get_reg(rs)
    disp = ins.disp if ins.disp is not None else 0
    width = 1 if m in ("STB", "LDB", "LDUB") else (2 if m in ("STH", "LDH", "LDUH") else 4)
    if m.startswith("ST"):
        val = state.get_reg(rd)
        if ins.update == "preinc":
            addr = (base + width) & 0xFFFFFFFF
            state.set_reg(rs, addr)
        elif ins.update == "predec":
            addr = (base - width) & 0xFFFFFFFF
            state.set_reg(rs, addr)
        else:
            addr = (base + disp) & 0xFFFFFFFF
        bus.write(state.pc, addr, width, val)
    else:
        if ins.update == "postinc":
            addr = base & 0xFFFFFFFF
        else:
            addr = (base + disp) & 0xFFFFFFFF
        v = bus.read(state.pc, addr, width)
        if m in ("LDB", "LDH"):
            if m == "LDB":
                if v & 0x80: v -= 0x100
            else:
                if v & 0x8000: v -= 0x10000
        if m in ("LDUB", "LDUH", "LD"):
            v = v & ((1 << (width * 8)) - 1)
        state.set_reg(rd, v)
        if ins.update == "postinc":
            state.set_reg(rs, (base + width) & 0xFFFFFFFF)


def _cond_branch(state, ins, m):
    pc_before = state.pc
    r = ins.regs[0] if ins.regs else 0
    r2 = ins.regs[1] if len(ins.regs) > 1 else None
    v = state.get_reg(r)
    v2 = state.get_reg(r2) if r2 is not None else 0
    take = False
    if m == "BEQ":
        take = (v == v2)
    elif m == "BNE":
        take = (v != v2)
    elif m == "BEQZ":
        take = (v == 0)
    elif m == "BNEZ":
        take = (v != 0)
    elif m == "BLTZ":
        take = (_s32(v) < 0)
    elif m == "BGEZ":
        take = (_s32(v) >= 0)
    elif m == "BLEZ":
        take = (_s32(v) <= 0)
    elif m == "BGTZ":
        take = (_s32(v) > 0)
    if take:
        state.pc = ins.target
    else:
        state.pc = (pc_before + ins.length) & 0xFFFFFFFF


def _finish(state, _):
    pass


def _result(pc_before, state, ins, bus, mem_before):
    return {
        "pc_before": pc_before & 0xFFFFFFFF,
        "pc_after": state.pc & 0xFFFFFFFF,
        "mnemonic": ins.mnemonic,
        "length": ins.length,
        "raw": ins.raw,
        "mem_accesses_delta": len(bus.accesses) - mem_before,
    }