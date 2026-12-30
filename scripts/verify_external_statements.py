#!/usr/bin/env python3
"""Offline verification of the 32 external SCITT-registered COSE_Sign1 statements + receipts."""
from __future__ import annotations
import base64, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing
import verify_external_scitt as EXT

try:
    import cbor2
    cbor_loads, cbor_dumps = cbor2.loads, cbor2.dumps
except Exception:
    import cbor_min
    cbor_loads, cbor_dumps = cbor_min.loads, cbor_min.dumps


def _unwrap(v):
    if isinstance(v, tuple) and len(v) == 1:
        return v[0]
    if isinstance(v, list) and len(v) == 1 and isinstance(v[0], (bytes, bytearray)):
        return v[0]
    return v


def verify_statements(base: Path, scitt_base: Path, logpub: dict) -> dict:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    rel_pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
    log_pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(logpub["pubkey_hex"]))
    source = {}
    sp = scitt_base / "statements.jsonl"
    if sp.exists():
        for l in sp.read_text().splitlines():
            if l.strip():
                st = json.loads(l)
                source[st["run_id"]] = st
    rows = [json.loads(l) for l in (base / "statements.jsonl").read_text().splitlines() if l.strip()]
    errors = []
    passed = 0
    leaves = []
    for i, row in enumerate(rows):
        rerrs = []
        rid = row.get("run_id")
        st = source.get(rid)
        if st is None:
            rerrs.append("statement source missing")
        else:
            if hashlib.sha256(signing.canonical(st)).hexdigest() != row.get("statement_sha256"):
                rerrs.append("statement_sha256 mismatch")
        # verify COSE_Sign1 statement
        cose = cbor_loads(base64.b64decode(row["cose_signed_statement_b64"]))
        arr = cose.value if hasattr(cose, "value") else cose
        if getattr(cose, "tag", None) != 18 or len(arr) != 4:
            rerrs.append("bad COSE_Sign1 tag/len")
        protected, unprot_s, payload, sig = arr
        prot = cbor_loads(protected)
        kid = prot.get(4); kid_s = kid.decode("ascii", "replace") if isinstance(kid, (bytes, bytearray)) else str(kid)
        if prot.get(1) != -19 or kid_s != "gama-release-ed25519":
            rerrs.append("statement protected header mismatch")
        if isinstance(prot.get(15), dict) and prot[15].get(2) != rid:
            rerrs.append("statement CWT sub mismatch")
        if prot.get(258) != -16:
            rerrs.append("statement payload_hash_alg mismatch")
        try:
            rel_pub.verify(sig, cbor_dumps(["Signature1", protected, b"", payload]))
        except Exception:
            rerrs.append("statement signature invalid")
        resp = row.get("response") or {}
        if row.get("payload_sha256") and payload.hex() != row.get("payload_sha256"):
            rerrs.append("payload_sha256 mismatch")
        # entry_hash scheme sig_structure
        ss = cbor_dumps(["Signature1", protected, b"", payload])
        entry = hashlib.sha256(ss).hexdigest()
        if resp.get("entry_hash") != entry or resp.get("entry_hash_scheme") != "sig_structure":
            rerrs.append("entry_hash/scheme mismatch")
        # verify receipt COSE + inclusion proof
        try:
            tag = cbor_loads(base64.b64decode(resp["receipt_b64"]))
            rarr = tag.value if hasattr(tag, "value") else tag
            rprot_b, runprot, rpayload, rsig = rarr
            rprot = cbor_loads(rprot_b)
            rkid = rprot.get(4); rkid_s = rkid.decode("ascii", "replace") if isinstance(rkid, (bytes, bytearray)) else str(rkid)
            if rprot.get(1) != -19 or rprot.get(395) != 1 or rkid_s != logpub["key_id"]:
                rerrs.append("receipt protected header mismatch")
            # proof in unprotected header 396 -> map -1 -> bytes( CBOR [tree_size, leaf_index, audit_path] )
            u = runprot[396]
            vals = u.values() if hasattr(u, "values") else u
            proof_bytes = _unwrap(list(vals)[0])
            proof_obj = cbor_loads(proof_bytes)
            if not isinstance(proof_obj, list) or len(proof_obj) != 3:
                raise ValueError("unexpected receipt proof shape")
            tree_size, leaf_index, audit_path = proof_obj
            if tree_size != resp.get("tree_size") or leaf_index != resp.get("leaf_index"):
                rerrs.append("receipt proof leaf/tree mismatch")
            # audit path elements are bytes -> hex
            path_hex = [x.hex() if isinstance(x, (bytes, bytearray)) else str(x) for x in audit_path]
            leaf_hash = hashlib.sha256(b"\x00" + bytes.fromhex(entry)).hexdigest()
            # compute root via CT verify against a placeholder? derive root from path using standard algorithm
            def H(x): return hashlib.sha256(x).digest()
            def node(a, b): return H(b"\x01" + a + b)
            fn, sn, r = leaf_index, tree_size - 1, bytes.fromhex(leaf_hash)
            for phex in path_hex:
                p = bytes.fromhex(phex)
                if sn == 0: raise ValueError("invalid proof (sn=0)")
                if (fn & 1) or (fn == sn):
                    r = node(p, r)
                    while fn != 0 and (fn & 1) == 0:
                        fn >>= 1; sn >>= 1
                else:
                    r = node(r, p)
                fn >>= 1; sn >>= 1
            if sn != 0:
                raise ValueError("proof did not reduce")
            root_hex = r.hex()
            log_pub.verify(rsig, cbor_dumps(["Signature1", rprot_b, b"", r]))
            leaves.append((leaf_index, tree_size, root_hex))
        except Exception as exc:
            rerrs.append("receipt/proof error: " + str(exc)[:120])
        if rerrs:
            errors.append({"run_id": rid, "errs": rerrs})
        else:
            passed += 1
    return {"ok": not errors, "n_statements": len(rows), "passed": passed,
            "min_leaf_index": min((x[0] for x in leaves), default=None),
            "max_leaf_index": max((x[0] for x in leaves), default=None),
            "max_tree_size": max((x[1] for x in leaves), default=None),
            "errors": errors}


def main() -> int:
    base = ROOT / "results/external_scitt"
    logpub = json.loads((base / "log_pubkey.json").read_text())
    res = verify_statements(base, ROOT / "results/lumi_scitt", logpub)
    (base / "statements_verification.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
