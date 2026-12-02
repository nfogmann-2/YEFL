"""Exceptions used by the Native Execution Lab."""


class NativeError(Exception):
    """Base class for native execution errors."""


class UnsupportedInstruction(NativeError):
    """Raised when the CPU encounters an instruction it cannot execute."""


class UnknownMemoryAccess(NativeError):
    """Raised when an access targets a region with unknown semantics."""


class AlignmentError(NativeError):
    """Raised on an unaligned access where alignment is required."""