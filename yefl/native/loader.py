"""Read-only firmware loader with hash verification."""
from __future__ import annotations
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class FirmwareImage:
    path: Path
    size: int
    sha256: str
    variant: str
    data: bytes


def load_firmware(path: str | Path, expected_size: int = 524288,
                  expected_sha256: str | None = None) -> FirmwareImage:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(str(p))
    data = p.read_bytes()
    if expected_size is not None and len(data) != expected_size:
        raise ValueError(f"size {len(data)} != expected {expected_size}")
    h = hashlib.sha256(data).hexdigest()
    if expected_sha256 is not None and h.lower() != expected_sha256.lower():
        raise ValueError(f"sha256 mismatch: {h} != {expected_sha256}")
    # variant detection by embedded id
    variant = "UNKNOWN"
    needle6d3 = b"6D38591AB0"
    needle6bu = b"6BU8591A00"
    if needle6d3 in data:
        variant = "6D3"
    elif needle6bu in data:
        variant = "6BU"
    return FirmwareImage(path=p, size=len(data), sha256=h, variant=variant, data=data)