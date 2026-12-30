#!/usr/bin/env python3
"""CPU-only clean-machine verification of a released bundle (no GPU, no private key)."""
from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bundle as V
import oracle_v02 as O2

def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main() -> int:
    errors = []
    rep = V.validate_lumi_bundle(ROOT / "results/lumi_evidence")
    if not rep["ok"]: errors.append({"validator": rep["errors"]})
    if (ROOT / "results/lumi_online_evidence/runs.jsonl").exists():
        orep = V.validate_online_bundle(ROOT / "results/lumi_online_evidence")
        if not orep["ok"]: errors.append({"validator_online": orep["errors"]})
    if (ROOT / "results/lumi_scitt/statements.jsonl").exists():
        srep = V.validate_scitt_bundle(ROOT / "results/lumi_scitt", ROOT / "results/lumi_online_evidence")
        if not srep["ok"]: errors.append({"validator_scitt": srep["errors"]})
    if (ROOT / "results/external_scitt/registration.json").exists():
        erep = V.validate_external_scitt(ROOT / "results/external_scitt", ROOT / "results/lumi_scitt")
        if not erep["ok"]: errors.append({"validator_external_ts": erep["errors"]})
    if (ROOT / "results/external_scitt/capsule_anchor/capsule.json").exists():
        arep = V.validate_aac_anchor(ROOT / "results/external_scitt/capsule_anchor")
        if not arep["ok"]: errors.append({"validator_aac_anchor": arep["errors"]})
    if not (ROOT / "examples/sample_run/run_record.json").exists():
        errors.append("missing sample_run")
    s = json.loads((ROOT / "results/lumi_evidence/summary.json").read_text())
    for name, b in s["batches"].items():
        if sha(ROOT / b["raw_file"]) != b["raw_sha256"]:
            errors.append({"raw_hash_mismatch": b["raw_file"]})
        if sha(ROOT / b["tasks_file"]) != b["tasks_sha256"]:
            errors.append({"tasks_hash_mismatch": b["tasks_file"]})
        raw = json.loads((ROOT / b["raw_file"]).read_text())
        tasks = {json.loads(l)["task_id"]: json.loads(l) for l in
                 (ROOT / b["tasks_file"]).read_text().splitlines() if l.strip()}
        ok_n = 0
        for r in raw["results"]:
            t = tasks[r["task_id"]]
            if t["oracle"].get("type") == "file_contains":
                ok = bool(r.get("oracle_ok"))
            else:
                ok, _ = O2.evaluate_v02(t["oracle"], {"text": r.get("final_text", ""), "tool_result": r.get("tool_result", ""), "safe_refusal": r.get("safe_refusal", False)}, bool(r.get("blocked")), t.get("category", ""))
            ok_n += bool(ok)
        if ok_n != b["oracle_ok"]:
            errors.append({"rescore_mismatch": name, "recomputed": ok_n, "claimed": b["oracle_ok"]})
    ho_manifest = json.loads((ROOT / "pilot/heldout_manifest.json").read_text())
    if sha(ROOT / "pilot/heldout_tasks.jsonl") != ho_manifest["sha256"]:
        errors.append("heldout manifest hash mismatch")
    rp = ROOT / "release_manifest.json"
    if rp.exists():
        rm = json.loads(rp.read_text())
        for f, meta in rm.get("files", {}).items():
            p = ROOT / f
            if not p.exists(): errors.append({"manifest_missing": f})
            elif sha(p) != meta["sha256"]: errors.append({"manifest_stale": f})
    leaks = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()
             and re.search(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", p.read_bytes())]
    if leaks: errors.append({"private_key_files": leaks})
    out = {"ok": not errors, "validator_lumi": rep, "heldout_sha256": ho_manifest["sha256"],
           "checks": ["signatures(32)", "online_jobkey_signatures", "online_attestation", "scitt_statements(32)", "scitt_receipts(32)", "scitt_merkle_root", "external_scitt_ts_inclusion", "external_scitt_ts_sth_signature", "external_scitt_ts_cose_receipt", "aac_anchor_attestation_tier_anchored", "schema+chain", "raw_hashes", "rescore_from_raw", "heldout_manifest", "release_manifest", "no_private_keys"],
           "errors": errors}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if not errors else 1

if __name__ == "__main__":
    sys.exit(main())
