"""Firmware container parsers.

Supported now: raw BIN, Intel HEX, Motorola S-record. Parsers are strict about
checksums and keep file offsets separate from CPU addresses.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HEX_LINE = re.compile(r"^:([0-9A-Fa-f]+)$")


class FormatError(ValueError):
    """Raised when a firmware container is malformed."""


@dataclass(frozen=True)
class Segment:
    address: int
    data: bytes
    source_record: int


@dataclass
class ParsedImage:
    fmt: str
    segments: list[Segment] = field(default_factory=list)
    entrypoint: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def data_length(self) -> int:
        return sum(len(segment.data) for segment in self.segments)

    @property
    def address_span(self) -> tuple[int, int] | None:
        if not self.segments:
            return None
        lows = [segment.address for segment in self.segments]
        highs = [segment.address + len(segment.data) for segment in self.segments]
        return min(lows), max(highs)


def _decode_text(data: bytes | str) -> str:
    if isinstance(data, bytes):
        return data.decode("ascii", errors="strict")
    return data


def _merge_segments(segments: list[Segment]) -> list[Segment]:
    if not segments:
        return []
    ordered = sorted(segments, key=lambda item: (item.address, item.source_record))
    merged: list[Segment] = [ordered[0]]
    for segment in ordered[1:]:
        previous = merged[-1]
        end = previous.address + len(previous.data)
        if segment.address <= end:
            overlap = end - segment.address
            append = segment.data[overlap:]
            merged[-1] = Segment(previous.address, previous.data + append, previous.source_record)
        else:
            merged.append(segment)
    return merged


def detect_format(data: bytes, filename: str = "") -> str:
    stripped = data.lstrip(b"\r\n \t")
    if stripped.startswith(b":"):
        first_lines = stripped.splitlines()[:4]
        if all(HEX_LINE.match(line.decode("ascii", errors="ignore")) for line in first_lines if line):
            return "INTEL_HEX"
    if len(stripped) >= 2 and stripped[:1] in (b"S", b"s") and stripped[1:2].isdigit():
        return "SRECORD"
    if data.startswith(b"\x7fELF"):
        return "ELF"
    if data.startswith(b"MZ"):
        return "PE"
    if data.startswith(b"PK\x03\x04"):
        return "ZIP"
    suffix = Path(filename).suffix.lower()
    if suffix in {".bin", ".rom", ".fw", ".img", ".mpc", ".eep", ".dat"}:
        return "BIN"
    if suffix == ".hex":
        return "HEX_LIKE_UNKNOWN"
    if not suffix:
        return "BIN_LIKE_UNKNOWN"
    return "UNKNOWN"


def parse_intel_hex(data: bytes | str) -> ParsedImage:
    text = _decode_text(data)
    segments: list[Segment] = []
    entrypoint: int | None = None
    record_counts: dict[int, int] = {}
    upper_address = 0
    record_number = 0

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        match = HEX_LINE.match(line)
        if not match:
            raise FormatError(f"Intel HEX line {line_number} is not a valid record")
        try:
            record = bytes.fromhex(match.group(1))
        except ValueError as exc:
            raise FormatError(f"Intel HEX line {line_number} has invalid hex: {exc}") from exc
        if len(record) < 5:
            raise FormatError(f"Intel HEX line {line_number} is too short")
        count = record[0]
        if len(record) != count + 5:
            raise FormatError(f"Intel HEX line {line_number} byte count mismatch")
        if (sum(record) & 0xFF) != 0:
            raise FormatError(f"Intel HEX line {line_number} checksum mismatch")
        address = (record[1] << 8) | record[2]
        record_type = record[3]
        payload = record[4:4 + count]
        record_counts[record_type] = record_counts.get(record_type, 0) + 1
        record_number += 1

        if record_type == 0x00:
            segments.append(Segment(upper_address | address, payload, record_number))
        elif record_type == 0x02:
            if count != 2:
                raise FormatError(f"Intel HEX line {line_number}: type 02 requires 2 bytes")
            upper_address = ((payload[0] << 8) | payload[1]) << 4
        elif record_type == 0x04:
            if count != 2:
                raise FormatError(f"Intel HEX line {line_number}: type 04 requires 2 bytes")
            upper_address = ((payload[0] << 8) | payload[1]) << 16
        elif record_type == 0x03:
            if count != 4:
                raise FormatError(f"Intel HEX line {line_number}: type 03 requires 4 bytes")
            base = ((payload[0] << 8) | payload[1]) << 4
            entrypoint = base | ((payload[2] << 8) | payload[3])
        elif record_type == 0x05:
            if count != 4:
                raise FormatError(f"Intel HEX line {line_number}: type 05 requires 4 bytes")
            entrypoint = int.from_bytes(payload, "big")
        elif record_type == 0x01:
            if count != 0:
                raise FormatError(f"Intel HEX line {line_number}: EOF record must be empty")
        else:
            raise FormatError(f"Intel HEX line {line_number}: unsupported record type {record_type:#x}")

    return ParsedImage(
        fmt="INTEL_HEX",
        segments=_merge_segments(segments),
        entrypoint=entrypoint,
        metadata={"record_counts": {str(k): v for k, v in record_counts.items()},
                  "upper_address": upper_address,
                  "records": record_number},
    )


SREC_ADDRESS_BYTES = {0: 2, 1: 2, 2: 3, 3: 4, 5: 2, 6: 3, 7: 4, 8: 3, 9: 2}
SREC_DATA_TYPES = {1, 2, 3}
SREC_TERMINATION_TYPES = {7, 8, 9}


def parse_srec(data: bytes | str) -> ParsedImage:
    text = _decode_text(data)
    segments: list[Segment] = []
    entrypoint: int | None = None
    record_counts: dict[int, int] = {}
    header = ""
    record_number = 0

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if len(line) < 4 or line[0] not in "Ss":
            raise FormatError(f"S-record line {line_number} does not start with S")
        record_type = int(line[1])
        body_hex = line[2:]
        try:
            record = bytes.fromhex(body_hex)
        except ValueError as exc:
            raise FormatError(f"S-record line {line_number} has invalid hex: {exc}") from exc
        if not record:
            raise FormatError(f"S-record line {line_number} is empty")
        count = record[0]
        if count != len(record) - 1:
            raise FormatError(f"S-record line {line_number} byte count mismatch")
        checksum = (~sum(record[:-1])) & 0xFF
        if checksum != record[-1]:
            raise FormatError(f"S-record line {line_number} checksum mismatch")
        if record_type not in SREC_ADDRESS_BYTES:
            raise FormatError(f"S-record line {line_number} has unsupported type S{record_type}")
        address_len = SREC_ADDRESS_BYTES[record_type]
        if len(record) < 1 + address_len + 1:
            raise FormatError(f"S-record line {line_number} is too short for address")
        address = int.from_bytes(record[1:1 + address_len], "big")
        payload = record[1 + address_len:-1]
        record_counts[record_type] = record_counts.get(record_type, 0) + 1
        record_number += 1

        if record_type in SREC_DATA_TYPES:
            segments.append(Segment(address, payload, record_number))
        elif record_type == 0:
            header = payload.decode("ascii", errors="replace")
        elif record_type in SREC_TERMINATION_TYPES:
            entrypoint = address

    return ParsedImage(
        fmt="SRECORD",
        segments=_merge_segments(segments),
        entrypoint=entrypoint,
        metadata={"record_counts": {str(k): v for k, v in record_counts.items()},
                  "header": header,
                  "records": record_number},
    )


def parse_firmware_file(path: str | Path, fmt: str | None = None) -> ParsedImage:
    path = Path(path)
    data = path.read_bytes()
    fmt = fmt or detect_format(data, path.name)
    if fmt == "INTEL_HEX":
        return parse_intel_hex(data)
    if fmt == "SRECORD":
        return parse_srec(data)
    if fmt in {"BIN", "BIN_LIKE_UNKNOWN", "UNKNOWN", "HEX_LIKE_UNKNOWN"}:
        return ParsedImage(fmt="BIN", segments=[Segment(0, data, 1)],
                           metadata={"source_format_guess": fmt})
    raise FormatError(f"Unsupported firmware format: {fmt}")


def flatten_image(image: ParsedImage, *, fill: int = 0xFF, max_span: int = 64 * 1024 * 1024) -> tuple[int, bytes]:
    """Flatten parsed segments. The returned base address is a CPU address, not a file offset."""
    span = image.address_span
    if span is None:
        return 0, b""
    low, high = span
    if high - low > max_span:
        raise FormatError(f"address span {high - low} exceeds limit {max_span}")
    output = bytearray([fill]) * (high - low)
    for segment in image.segments:
        start = segment.address - low
        output[start:start + len(segment.data)] = segment.data
    return low, bytes(output)
