#!/usr/bin/env python3
"""Minimal Merkle transparency log primitives (RFC 9162-style hashes) for GAMA SCITT layer."""
from __future__ import annotations
import hashlib, json

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def leaf_hash(data: bytes) -> bytes:
    return hashlib.sha256(b"\x00" + data).digest()

def node_hash(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()

def build_levels(leaves: list[bytes]) -> list[list[bytes]]:
    if not leaves:
        raise ValueError("empty merkle tree")
    levels = [list(leaves)]
    while len(levels[-1]) > 1:
        cur = levels[-1]
        nxt = []
        for i in range(0, len(cur), 2):
            if i + 1 < len(cur):
                nxt.append(node_hash(cur[i], cur[i + 1]))
            else:
                nxt.append(cur[i])
        levels.append(nxt)
    return levels

def merkle_root(leaves: list[bytes]) -> bytes:
    return build_levels(leaves)[-1][0]

def inclusion_proof(levels: list[list[bytes]], index: int) -> list[dict]:
    proof = []
    i = index
    for level in levels[:-1]:
        if i % 2 == 0:
            sib = level[i + 1] if i + 1 < len(level) else level[i]
            proof.append({"side": "right", "hash": sib.hex()})
        else:
            proof.append({"side": "left", "hash": level[i - 1].hex()})
        i //= 2
    return proof

def root_from_proof(leaf_hex: str, index: int, proof: list[dict]) -> str:
    h = bytes.fromhex(leaf_hex)
    i = index
    for step in proof:
        sib = bytes.fromhex(step["hash"])
        if step["side"] == "left":
            h = node_hash(sib, h)
        elif step["side"] == "right":
            h = node_hash(h, sib)
        else:
            raise ValueError("bad proof side")
        i //= 2
    return h.hex()
