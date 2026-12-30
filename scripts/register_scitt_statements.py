#!/usr/bin/env python3
"""Register the 32 GAMA signed statements as COSE_Sign1 on the public SCITT TS (open policy)."""
from __future__ import annotations
import base64, hashlib, json, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing
import cbor2

TS = "https://witness.agentactioncapsule.org"
OUT = ROOT / "results/external_scitt"
REL_PRIV = Path("/root/.config/gama-assurance/release_ed25519.pem")
REL_PUB = ROOT / "keys/release_ed25519.pub.pem"


def build_cose(st: dict, priv) -> tuple[str, bytes]:
    payload_preimage = signing.canonical(st)
    payload = hashlib.sha256(payload_preimage).digest()
    protected = cbor2.dumps({1: -19, 4: b"gama-release-ed25519",
                             15: {1: "gama:verifiable-agent-assurance", 2: st["run_id"]},
                             258: -16, 259: "application/json"})
    sig_structure = cbor2.dumps(["Signature1", protected, b"", payload])
    sig = priv.sign(sig_structure)
    cose = cbor2.dumps(cbor2.CBORTag(18, [protected, {}, payload, sig]))
    return base64.b64encode(cose).decode(), payload


def post_statement(b64: str) -> dict:
    req = urllib.request.Request(TS + "/transparency/register-statement",
                                 data=json.dumps({"signed_statement_b64": b64}).encode(),
                                 method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    priv = signing.load_private(REL_PRIV); pub = signing.load_public(REL_PUB)
    statements = [json.loads(l) for l in (ROOT / "results/lumi_scitt/statements.jsonl").read_text().splitlines() if l.strip()]
    rows = []
    for i, st in enumerate(statements):
        b64, payload = build_cose(st, priv)
        resp = post_statement(b64)
        row = {
            "run_id": st["run_id"], "task_id": st["task_id"],
            "statement_sha256": hashlib.sha256(signing.canonical(st)).hexdigest(),
            "payload_sha256": payload.hex(),
            "cose_signed_statement_b64": b64,
            "response": resp,
            "registered_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        rows.append(row)
        print(i + 1, st["run_id"], "leaf", resp.get("leaf_index"), "tree", resp.get("tree_size"),
              "scheme", resp.get("entry_hash_scheme"), flush=True)
        time.sleep(0.05)
    (OUT / "statements.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    summary = {
        "ts_url": TS, "endpoint": "POST /transparency/register-statement",
        "n_statements": len(rows),
        "leaf_indices": sorted({r["response"].get("leaf_index") for r in rows}),
        "min_leaf_index": min(r["response"].get("leaf_index") for r in rows),
        "max_leaf_index": max(r["response"].get("leaf_index") for r in rows),
        "max_tree_size": max(r["response"].get("tree_size") for r in rows),
        "entry_hash_schemes": sorted({r["response"].get("entry_hash_scheme") for r in rows}),
        "subjects": sorted({r["response"].get("subject") for r in rows}),
        "note": "public open registration policy: any COSE_Sign1 accepted; receipt attests inclusion, not issuer identity",
    }
    (OUT / "statements_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("SUMMARY", json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
