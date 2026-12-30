#!/usr/bin/env python3
"""Attest v1.1 online-signed LUMI job: release Ed25519 signature over job key + output hashes."""
import hashlib, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing
BASE = ROOT / "results/lumi_online_evidence"
PRIV = Path(os.environ.get("GAMA_RELEASE_PRIV", "/root/.config/gama-assurance/release_ed25519.pem"))
PUB = ROOT / "keys/release_ed25519.pub.pem"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tree_hash(d):
    h = hashlib.sha256()
    for p in sorted(x for x in d.rglob("*") if x.is_file()):
        h.update(p.relative_to(BASE).as_posix().encode()); h.update(b"\0"); h.update(p.read_bytes()); h.update(b"\0")
    return h.hexdigest()

summary = json.loads((BASE / "summary.json").read_text())
mandate = json.loads((BASE / "signed_mandate.json").read_text())
runs = [json.loads(l) for l in (BASE / "runs.jsonl").read_text().splitlines() if l.strip()]
n_events = sum(len((BASE / "events" / f"{r['run_id']}.jsonl").read_text().splitlines()) for r in runs)
att = {
    "attestation_type": "gama_lumi_online_job_key_attestation",
    "version": "1.0",
    "issued_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "issuer": {"id": "gamatrade:lumi-operator", "key_id": "gama-release-ed25519"},
    "job_id": summary["job_id"],
    "job_key_sha256": sha(BASE / "job_pubkey.pem"),
    "mandate_id": mandate["mandate_id"],
    "mandate_sha256": hashlib.sha256(signing.canonical(mandate)).hexdigest(),
    "runs_sha256": sha(BASE / "runs.jsonl"),
    "raw_results_sha256": sha(BASE / "raw_results.json"),
    "summary_sha256": sha(BASE / "summary.json"),
    "events_tree_sha256": tree_hash(BASE / "events"),
    "n_runs": len(runs),
    "n_events": n_events,
    "splits": {k: {"n": v["n"], "oracle_v02_ok": v["oracle_v02_ok"], "oracle_v01_ok": v["oracle_v01_ok"],
                   "tasks_sha256": v["tasks_sha256"]} for k, v in summary["splits"].items()},
    "lumi": {"partition": "dev-g", "account": "project_465003886", "gres": "gpu:mi250:1",
             "alloc_cpus": 8, "requested_cpus_per_task": 4, "state": "COMPLETED", "elapsed": "00:02:08"},
    "signature": {"alg": "ed25519", "value": "0" * 128},
}
priv = signing.load_private(PRIV); pub = signing.load_public(PUB)
att = signing.sign_obj(att, priv)
assert signing.verify_obj(att, pub)
(BASE / "attestation.json").write_text(json.dumps(att, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({"ok": True, "job_id": att["job_id"], "job_key_sha256": att["job_key_sha256"], "n_runs": len(runs), "n_events": n_events}, indent=2))
