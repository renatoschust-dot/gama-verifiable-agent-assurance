#!/usr/bin/env python3
"""Register 32 online-signed evidence chains in a LOCAL Merkle transparency log.

This is a self-hosted SCITT-compatible transparency layer (signed statements, Merkle root,
signed checkpoint, per-statement signed inclusion receipts), NOT an external SCITT TS.
Private keys: release key + transparency log key, both outside the repository.
"""
from __future__ import annotations
import hashlib, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing, transparency_log as TL

ONLINE = ROOT / "results/lumi_online_evidence"
OUT = ROOT / "results/lumi_scitt"
REL_PRIV = Path(os.environ.get("GAMA_RELEASE_PRIV", "/root/.config/gama-assurance/release_ed25519.pem"))
TS_PRIV = Path(os.environ.get("GAMA_TRANSPARENCY_PRIV", "/root/.config/gama-assurance/transparency_ed25519.pem"))
REL_PUB = ROOT / "keys/release_ed25519.pub.pem"
TS_PUB = ROOT / "keys/transparency_ed25519.pub.pem"
ISSUED_AT = "2026-12-30T13:30:00Z"
LOG_ID = "gama-ts-local-20261230"
JOB_ID = "24774042"
MANDATE_ID = "mand_lumi_online_20261230"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rel_priv = signing.load_private(REL_PRIV); rel_pub = signing.load_public(REL_PUB)
    ts_priv = signing.load_private(TS_PRIV); ts_pub = signing.load_public(TS_PUB)
    runs = [json.loads(l) for l in (ONLINE / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    statements = []; leaves = []
    for run in runs:
        ev_path = ONLINE / "events" / f"{run['run_id']}.jsonl"
        st = {
            "statement_type": "gama_evidence_chain_registration",
            "version": "1.0",
            "run_id": run["run_id"],
            "task_id": run["task_id"],
            "evidence_chain_head": run["evidence_chain_head"],
            "events_sha256": sha_bytes(ev_path.read_bytes()),
            "run_record_sha256": sha_bytes(signing.canonical(run)),
            "oracle_v02_ok": bool(run["metrics"]["task_success"] == 1.0),
            "outcome": run["outcome"],
            "model": run["config"]["model"],
            "harness_version": run["config"]["harness_version"],
            "evaluator_version": run["config"]["evaluator_version"],
            "mandate_id": MANDATE_ID,
            "job_id": JOB_ID,
            "issued_at": ISSUED_AT,
            "signature": {"alg": "ed25519", "value": "0" * 128},
        }
        st = signing.sign_obj(st, rel_priv)
        if not signing.verify_obj(st, rel_pub):
            raise SystemExit("statement signature failed")
        statements.append(st)
        leaves.append(TL.leaf_hash(TL.canonical(st)))
    levels = TL.build_levels(leaves)
    root = levels[-1][0].hex()
    checkpoint = {
        "checkpoint_type": "gama_ts_checkpoint_v1",
        "log_id": LOG_ID,
        "tree_size": len(statements),
        "root_hash": root,
        "issued_at": ISSUED_AT,
        "note": "self-hosted local transparency log; not an external SCITT TS registration",
        "signature": {"alg": "ed25519", "value": "0" * 128},
    }
    checkpoint = signing.sign_obj(checkpoint, ts_priv)
    if not signing.verify_obj(checkpoint, ts_pub):
        raise SystemExit("checkpoint signature failed")
    ck_sha = sha_bytes(TL.canonical(checkpoint))
    receipts = []
    for i, st in enumerate(statements):
        lh = leaves[i].hex()
        rec = {
            "receipt_type": "gama_scitt_inclusion_receipt_v1",
            "log_id": LOG_ID,
            "tree_size": len(statements),
            "root_hash": root,
            "leaf_index": i,
            "leaf_hash": lh,
            "statement_sha256": sha_bytes(TL.canonical(st)),
            "inclusion_proof": TL.inclusion_proof(levels, i),
            "checkpoint_sha256": ck_sha,
            "issued_at": ISSUED_AT,
            "signature": {"alg": "ed25519", "value": "0" * 128},
        }
        rec = signing.sign_obj(rec, ts_priv)
        if not signing.verify_obj(rec, ts_pub):
            raise SystemExit("receipt signature failed")
        if TL.root_from_proof(lh, i, rec["inclusion_proof"]) != root:
            raise SystemExit("inclusion proof self-check failed")
        receipts.append(rec)
    (OUT / "statements.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in statements) + "\n", encoding="utf-8")
    (OUT / "receipts.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in receipts) + "\n", encoding="utf-8")
    (OUT / "checkpoint.json").write_text(json.dumps(checkpoint, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "log_pubkey.pem").write_bytes(TS_PUB.read_bytes())
    (OUT / "issuer_pubkey.pem").write_bytes(REL_PUB.read_bytes())
    summary = {
        "scitt_layer": "local_transparency_log_v1",
        "external_ts_registered": False,
        "log_id": LOG_ID,
        "tree_size": len(statements),
        "root_hash": root,
        "checkpoint_sha256": ck_sha,
        "log_pubkey_sha256": sha_bytes(TS_PUB.read_bytes()),
        "issuer_pubkey_sha256": sha_bytes(REL_PUB.read_bytes()),
        "n_statements": len(statements),
        "n_receipts": len(receipts),
        "note": "local Merkle inclusion receipts signed by local log key; root digest anchored externally at witness.agentactioncapsule.org (public open policy; attests inclusion, not issuer identity)",
    }
    ext_v = ROOT / "results/external_scitt/verification.json"
    if ext_v.exists():
        ev = json.loads(ext_v.read_text())
        if ev.get("ok") and ev.get("capsule_id") == root:
            summary["external_ts_registered"] = True
            summary["external_ts"] = {
                "ts_url": ev.get("ts_url"), "leaf_index": ev.get("leaf_index"),
                "tree_size": ev.get("tree_size"), "root_hash": ev.get("root_hash"),
                "entry_hash": ev.get("entry_hash"), "sth_timestamp": ev.get("sth_timestamp"),
                "log_key_id": ev.get("log_key_id"),
                "note": "public open registration policy; receipt attests inclusion of our local log root, not issuer identity",
            }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
