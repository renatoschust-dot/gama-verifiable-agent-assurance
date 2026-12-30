#!/usr/bin/env python3
"""Canonical JSON + Ed25519 signing helpers (stdlib + cryptography)."""
from __future__ import annotations
import json
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def load_private(path):
    with open(path, "rb") as fh:
        return serialization.load_pem_private_key(fh.read(), password=None)

def load_public(path):
    with open(path, "rb") as fh:
        return serialization.load_pem_public_key(fh.read())

def sign_obj(obj: dict, private_key, sig_field: str = "signature", alg: str = "ed25519") -> dict:
    """Return copy of obj with signature object attached; signature covers obj without 'signature'."""
    body = {k: v for k, v in obj.items() if k != sig_field}
    sig = private_key.sign(canonical(body))
    out = dict(obj)
    out[sig_field] = {"alg": alg, "value": sig.hex()}
    return out

def verify_obj(obj: dict, public_key, sig_field: str = "signature", alg: str = "ed25519") -> bool:
    sig = obj.get(sig_field) or {}
    if sig.get("alg") != alg:
        return False
    try:
        raw = bytes.fromhex(sig.get("value", ""))
        body = {k: v for k, v in obj.items() if k != sig_field}
        public_key.verify(raw, canonical(body))
        return True
    except Exception:
        return False
