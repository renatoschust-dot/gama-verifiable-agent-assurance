#!/usr/bin/env python3
"""Minimal CBOR decoder/encoder for SCITT COSE receipts (no external dependency)."""
from __future__ import annotations


class CBORTag:
    def __init__(self, tag: int, value):
        self.tag = tag
        self.value = value


def _head(major: int, n: int) -> bytes:
    if n < 24:
        return bytes([(major << 5) | n])
    if n < 256:
        return bytes([(major << 5) | 24, n])
    if n < 65536:
        return bytes([(major << 5) | 25]) + n.to_bytes(2, "big")
    if n < 2**32:
        return bytes([(major << 5) | 26]) + n.to_bytes(4, "big")
    return bytes([(major << 5) | 27]) + n.to_bytes(8, "big")


def dumps(obj) -> bytes:
    if isinstance(obj, list):
        return _head(4, len(obj)) + b"".join(dumps(x) for x in obj)
    if isinstance(obj, bytes):
        return _head(2, len(obj)) + obj
    if isinstance(obj, str):
        b = obj.encode("utf-8")
        return _head(3, len(b)) + b
    if isinstance(obj, int):
        if obj >= 0:
            return _head(0, obj)
        return _head(1, -1 - obj)
    if obj is None:
        return b"\xf6"
    if obj is True:
        return b"\xf5"
    if obj is False:
        return b"\xf4"
    raise ValueError("unsupported CBOR type: " + type(obj).__name__)


def _decode(data: bytes, pos: int):
    if pos >= len(data):
        raise ValueError("truncated CBOR")
    ib = data[pos]; pos += 1
    major, ai = ib >> 5, ib & 31
    if ai < 24:
        val = ai
    elif ai == 24:
        val = data[pos]; pos += 1
    elif ai == 25:
        val = int.from_bytes(data[pos:pos + 2], "big"); pos += 2
    elif ai == 26:
        val = int.from_bytes(data[pos:pos + 4], "big"); pos += 4
    elif ai == 27:
        val = int.from_bytes(data[pos:pos + 8], "big"); pos += 8
    else:
        raise ValueError("indefinite/reserved CBOR not supported")
    if major == 0:
        return val, pos
    if major == 1:
        return -1 - val, pos
    if major == 2:
        return data[pos:pos + val], pos + val
    if major == 3:
        return data[pos:pos + val].decode("utf-8"), pos + val
    if major == 4:
        arr = []
        for _ in range(val):
            v, pos = _decode(data, pos); arr.append(v)
        return arr, pos
    if major == 5:
        out = {}
        for _ in range(val):
            k, pos = _decode(data, pos); v, pos = _decode(data, pos); out[k] = v
        return out, pos
    if major == 6:
        v, pos = _decode(data, pos)
        return CBORTag(val, v), pos
    if major == 7:
        if ai == 20: return False, pos
        if ai == 21: return True, pos
        if ai == 22: return None, pos
        return float(val), pos
    raise ValueError("unsupported CBOR major " + str(major))


def loads(data: bytes):
    v, pos = _decode(data, 0)
    if pos != len(data):
        raise ValueError("trailing CBOR bytes")
    return v
