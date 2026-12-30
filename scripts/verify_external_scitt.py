#!/usr/bin/env python3
"""Offline verification of the external public SCITT TS anchor (capsule-anchor)."""
from __future__ import annotations
import base64, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/external_scitt"
sys.path.insert(0, str(ROOT / "scripts"))


def ct_verify(leaf_hex: str, idx: int, tree_size: int, proof: list[str], root_hex: str) -> bool:
    def H(x): return hashlib.sha256(x).digest()
    def node(a, b): return H(b"\x01" + a + b)
    fn, sn, r = idx, tree_size - 1, bytes.fromhex(leaf_hex)
    for phex in proof:
        p = bytes.fromhex(phex)
        if sn == 0:
            return False
        if (fn & 1) or (fn == sn):
            r = node(p, r)
            while fn != 0 and (fn & 1) == 0:
                fn >>= 1; sn >>= 1
        else:
            r = node(r, p)
        fn >>= 1; sn >>= 1
    return sn == 0 and r.hex() == root_hex


def main() -> int:
    errors = []
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:
        print(json.dumps({"ok": False, "errors": ["missing dependency: " + str(exc)]})); return 1
    try:
        import cbor2
        cbor_loads, cbor_dumps = cbor2.loads, cbor2.dumps
    except Exception:
        import cbor_min
        cbor_loads, cbor_dumps = cbor_min.loads, cbor_min.dumps
    reg = json.loads((BASE / "registration.json").read_text())
    inc = json.loads((BASE / "inclusion.json").read_text())
    sth = json.loads((BASE / "sth.json").read_text())
    logpub = json.loads((BASE / "log_pubkey.json").read_text())
    digest = reg["capsule_id"]
    if digest != inc.get("capsule_id"):
        errors.append("capsule_id mismatch registration/inclusion")
    # legacy rule: entry = sha256(32 raw digest bytes)
    entry = hashlib.sha256(bytes.fromhex(digest)).hexdigest()
    if entry != reg.get("entry_hash"):
        errors.append("entry_hash mismatch")
    leaf = hashlib.sha256(b"\x00" + bytes.fromhex(entry)).hexdigest()
    if leaf != inc.get("leaf_hash"):
        errors.append("leaf_hash mismatch")
    inc_ok = ct_verify(inc["leaf_hash"], inc["leaf_index"], inc["tree_size"], inc["audit_path"], inc["root_hash"])
    if not inc_ok:
        errors.append("RFC9162 inclusion proof invalid")
    # STH signature
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(logpub["pubkey_hex"]))
    sth_input = json.dumps({"root_hash": sth["root_hash"], "timestamp": sth["signed_timestamp"], "tree_size": sth["tree_size"]},
                           sort_keys=True, separators=(",", ":")).encode()
    sth_ok = True
    try:
        pub.verify(bytes.fromhex(sth["signature"]["signature"]), sth_input)
    except Exception:
        sth_ok = False; errors.append("STH signature invalid")
    if not (sth["root_hash"] == inc["root_hash"] and sth["tree_size"] == inc["tree_size"]):
        errors.append("STH root/tree_size mismatch with inclusion")
    if reg.get("leaf_index") != inc.get("leaf_index") or reg.get("tree_size") != inc.get("tree_size"):
        errors.append("registration/inclusion leaf/tree mismatch")
    # COSE receipt
    receipt_b64 = reg.get("receipt_b64") or inc.get("receipt_b64")
    receipt_cose_ok = False
    try:
        raw = base64.b64decode(receipt_b64)
        tag = cbor_loads(raw)
        arr = tag.value if hasattr(tag, "value") else tag
        protected, unprot, payload, sig = arr
        prot = cbor_loads(protected)
        if prot.get(1) != -19 or prot.get(395) != 1:
            errors.append("COSE protected alg/vds unexpected")
        kid = prot.get(4)
        kid_s = kid.decode("ascii", "replace") if isinstance(kid, (bytes, bytearray)) else str(kid)
        if kid_s != logpub["key_id"]:
            errors.append("COSE kid mismatch log key")
        root_bytes = bytes.fromhex(inc["root_hash"])
        sig_structure = cbor_dumps(["Signature1", protected, b"", root_bytes])
        pub.verify(sig, sig_structure)
        receipt_cose_ok = True
    except Exception as exc:
        errors.append("COSE receipt verification failed: " + str(exc)[:120])
    out = {
        "ok": not errors,
        "ts_url": reg.get("ts_url"),
        "capsule_id": digest,
        "entry_hash": entry,
        "leaf_hash": leaf,
        "leaf_index": inc.get("leaf_index"),
        "tree_size": inc.get("tree_size"),
        "root_hash": inc.get("root_hash"),
        "inclusion_proof_ok": bool(inc_ok),
        "sth_signature_ok": bool(sth_ok),
        "cose_receipt_ok": bool(receipt_cose_ok),
        "log_key_id": logpub.get("key_id"),
        "sth_timestamp": sth.get("signed_timestamp"),
        "errors": errors,
    }
    (BASE / "verification.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
