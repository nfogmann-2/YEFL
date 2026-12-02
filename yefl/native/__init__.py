"""Native Execution Lab (experimental).

This package provides an experimental M32R-family CPU execution environment.
It is research tooling: memory map, reset behaviour and peripheral semantics
are not verified. See research/NATIVE_EXECUTION_STATUS.md.
"""

from .exceptions import NativeError, UnsupportedInstruction, UnknownMemoryAccess
from .registers import CPUState
from .memory import MemoryBus, MemoryRegion
from .decoder import decode
from .executor import execute_one
from .trace import Trace, TraceEvent
from .loader import FirmwareImage, load_firmware
from .session import NativeSession

__all__ = [
    "NativeError", "UnsupportedInstruction", "UnknownMemoryAccess",
    "CPUState", "MemoryBus", "MemoryRegion", "decode", "execute_one",
    "Trace", "TraceEvent", "FirmwareImage", "load_firmware", "NativeSession",
]