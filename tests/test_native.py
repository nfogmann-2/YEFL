"""Tests for the experimental Native Execution Lab."""
import hashlib
import tempfile
import unittest
from pathlib import Path

from yefl.native.decoder import decode
from yefl.native.executor import execute_one
from yefl.native.registers import CPUState
from yefl.native.memory import MemoryBus, MemoryRegion
from yefl.native.loader import load_firmware
from yefl.native.session import NativeSession


class TestNative(unittest.TestCase):
    def test_cpu_state_snapshot(self):
        s = CPUState()
        s.set_reg(0, 42)
        snap = s.snapshot()
        self.assertEqual(snap["regs"][0], 42)

    def test_decode_bra(self):
        data = bytes.fromhex("FF000000")
        ins = decode(data, 0)
        self.assertIsNotNone(ins)
        self.assertEqual(ins.mnemonic, "BRA")
        self.assertEqual(ins.length, 4)

    def test_decode_ldi(self):
        data = bytes.fromhex("6105")
        ins = decode(data, 0)
        self.assertEqual(ins.mnemonic, "LDI")
        self.assertEqual(ins.regs, [1])
        self.assertEqual(ins.imm, 5)

    def test_memory_big_endian(self):
        bus = MemoryBus(regions=[MemoryRegion("ram", 0, 0x1000, "RAM", "EXPERIMENTAL", writable=True)])
        bus.write(0, 0, 4, 0x12345678)
        self.assertEqual(bus.read(0, 0, 4), 0x12345678)
        self.assertEqual(bus._store[0], 0x12)
        self.assertEqual(bus.read(0, 0, 1), 0x12)

    def test_memory_unknown_stop(self):
        bus = MemoryBus(regions=[], unknown_policy="stop")
        with self.assertRaises(Exception) as ctx:
            bus.read(0, 0x1000, 4)
        self.assertTrue("unmapped" in str(ctx.exception).lower() or "unknown" in str(ctx.exception).lower())

    def test_branch_bc(self):
        st = CPUState()
        st.psw = 1
        data = bytes.fromhex("7C00")
        ins = decode(data, 0)
        self.assertEqual(ins.mnemonic, "BC")
        bus = MemoryBus(regions=[])
        execute_one(st, bus, ins)
        self.assertEqual(st.pc, ins.target)

    def test_call_return(self):
        st = CPUState()
        data = bytes.fromhex("7E00")
        ins = decode(data, 0)
        self.assertEqual(ins.mnemonic, "BL")
        bus = MemoryBus(regions=[])
        execute_one(st, bus, ins)
        self.assertEqual(st.get_reg(14), 2)
        data2 = bytes.fromhex("1FCE")
        ins2 = decode(data2, 0)
        self.assertEqual(ins2.mnemonic, "RET")
        st.set_reg(14, 0x100)
        st.pc = 0
        execute_one(st, bus, ins2)
        self.assertEqual(st.pc, 0x100)

    def test_firmware_load_hash(self):
        tmp = Path(tempfile.gettempdir()) / "synthetic.bin"
        payload = bytes([0] * 16)
        tmp.write_bytes(payload)
        img = load_firmware(tmp, expected_size=16)
        self.assertEqual(img.size, 16)
        self.assertEqual(img.sha256, hashlib.sha256(payload).hexdigest())
        self.assertEqual(img.variant, "UNKNOWN")

    def test_startup_smoke_6d3(self):
        dumps = Path(r"C:\Users\NFogmann\Documents\DUMPS")
        img = load_firmware(dumps / "VX1100.MPC")
        sess = NativeSession(img, unknown_policy="stop", max_instructions=10)
        rep = sess.run()
        self.assertEqual(rep["instructions_executed"], 6)
        self.assertIn("0x00800004", rep["stop_reason"])

    def test_startup_smoke_6bu(self):
        dumps = Path(r"C:\Users\NFogmann\Documents\DUMPS")
        img = load_firmware(dumps / "Sport.MPC")
        sess = NativeSession(img, unknown_policy="stop", max_instructions=10)
        rep = sess.run()
        self.assertEqual(rep["instructions_executed"], 6)
        self.assertIn("0x00800004", rep["stop_reason"])

    def test_trace_determinism(self):
        dumps = Path(r"C:\Users\NFogmann\Documents\DUMPS")
        img = load_firmware(dumps / "VX1100.MPC")
        s1 = NativeSession(img, unknown_policy="stop", max_instructions=10)
        s2 = NativeSession(img, unknown_policy="stop", max_instructions=10)
        r1 = s1.run()
        r2 = s2.run()
        self.assertEqual(r1, r2)
        self.assertEqual([e.pc_before for e in s1.trace.events],
                         [e.pc_before for e in s2.trace.events])


if __name__ == "__main__":
    unittest.main()