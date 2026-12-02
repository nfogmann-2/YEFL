"""Experimental transformation/crypto analysis for auxiliary dumps (Phase 9 ext)."""
from __future__ import annotations
import struct
from typing import Any


def xor_single_byte(data: bytes) -> list[dict]:
    results = []
    for k in range(256):
        out = bytes(b ^ k for b in data)
        printable = sum(1 for b in out if 32 <= b < 127 or b in (9, 10, 13))
        ratio = printable / len(out) if out else 0.0
        results.append({"key": k, "printable_ratio": round(ratio, 4)})
    results.sort(key=lambda r: r["printable_ratio"], reverse=True)
    return results[:10]


def rc4(data: bytes, key: bytes) -> bytes:
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) % 256
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = bytearray()
    for byte in data:
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        out.append(byte ^ S[(S[i] + S[j]) % 256])
    return bytes(out)


def tea_decrypt_block(block: bytes, key: bytes) -> bytes:
    # TEA: 64-bit block, 128-bit key
    if len(block) != 8 or len(key) != 16:
        return b""
    v0, v1 = struct.unpack(">II", block)
    k = struct.unpack(">IIII", key)
    delta = 0x9E3779B9
    s = (delta * 32) & 0xFFFFFFFF
    for _ in range(32):
        v1 = (v1 - (((v0 << 4) + k[2]) ^ (v0 + s) ^ ((v0 >> 5) + k[3]))) & 0xFFFFFFFF
        v0 = (v0 - (((v1 << 4) + k[0]) ^ (v1 + s) ^ ((v1 >> 5) + k[1]))) & 0xFFFFFFFF
        s = (s - delta) & 0xFFFFFFFF
    return struct.pack(">II", v0, v1)


def try_transformations(data: bytes) -> list[dict]:
    results = []
    # byte inversion
    inv = bytes(~b & 0xFF for b in data)
    results.append({"name": "invert", "entropy": None})
    # bit reverse per byte
    def rev(b):
        r = 0
        for i in range(8):
            r = (r << 1) | ((b >> i) & 1)
        return r
    results.append({"name": "bit_reverse", "first_byte": rev(data[0]) if data else 0})
    # 16-bit swap
    if len(data) % 2 == 0:
        swapped = b"".join(data[i+1:i+2] + data[i:i+1] for i in range(0, len(data), 2))
        results.append({"name": "swap16", "len": len(swapped)})
    # 32-bit swap
    if len(data) % 4 == 0:
        swapped = b"".join(data[i+3:i+4] + data[i+2:i+3] + data[i+1:i+2] + data[i:i+1] for i in range(0, len(data), 4))
        results.append({"name": "swap32", "len": len(swapped)})
    return results