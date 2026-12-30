#!/usr/bin/env python3
"""Pre-publication audit: bundle validity, hashes, scores, staging hygiene."""
import hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bundle as V

def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def main() -> int:
    errors = []
    # 1. validator (examples + lumi bundle)
    rep = V.validate_lumi_bundle(ROOT / "results/lumi_evidence")
    if not rep["ok"]: errors.append({"validator_lumi": rep["errors"]})
    # 2. summary hashes + counts vs raw files
    s = json.loads((ROOT / "results/lumi_evidence/summary.json").read_text())
    for b in s["batches"].values():
        raw = ROOT / b["raw_file"]; tasks = ROOT / b["tasks_file"]
        if sha(raw) != b["raw_sha256"]: errors.append({"raw_hash": b["raw_file"]})
        if sha(tasks) != b["tasks_sha256"]: errors.append({"tasks_hash": b["tasks_file"]})
    if s["batches"]["dev24_base_calc"]["oracle_ok"] != 24: errors.append("dev oracle_ok != 24")
    if s["batches"]["heldout8_base_calc"]["oracle_ok"] != 8: errors.append("heldout oracle_ok != 8")
    if s["validation"]["ok"] is not True: errors.append("summary validation not ok")
    # 3. heldout manifest hash
    manifest = json.loads((ROOT / "pilot/heldout_manifest.json").read_text())
    ho_sha = sha(ROOT / "pilot/heldout_tasks.jsonl")
    manifest_sha = manifest.get("sha256") or manifest.get("heldout_tasks_sha256") or ""
    if manifest_sha and manifest_sha != ho_sha: errors.append({"heldout_manifest_hash": manifest_sha, "actual": ho_sha})
    # 4. release manifest freshness
    rp = ROOT / "release_manifest.json"
    if not rp.exists():
        errors.append("missing release_manifest.json")
    else:
        rm = json.loads(rp.read_text())
        for f, meta in rm.get("files", {}).items():
            p = ROOT / f
            if not p.exists(): errors.append({"manifest_missing": f})
            elif sha(p) != meta["sha256"]: errors.append({"manifest_stale": f})
    # 5. release key outside repo
    if (ROOT / "release_ed25519.pem").exists(): errors.append("private key inside repo root")
    if not (ROOT / "keys/release_ed25519.pub.pem").exists(): errors.append("missing release public key")
    # 6. staging hygiene
    stage = ROOT / "dist/gama-assurance-v1.0-candidate"
    if stage.exists():
        for p in stage.rglob("*"):
            if p.is_file() and re.search(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", p.read_bytes()):
                errors.append({"private_key_in_staging": str(p.relative_to(stage))})
        for req in ["README.md", "release_manifest.json", "results/lumi_evidence/summary.json",
                    "keys/release_ed25519.pub.pem", "docs/model_card_candidate.md"]:
            if not (stage / req).exists(): errors.append({"staging_missing": req})
    else:
        errors.append("staging dir missing (run scripts/make_release_staging.py)")
    out = {"ok": not errors, "validator_lumi": rep, "heldout_sha256": ho_sha,
           "errors": errors, "checked": ["validator", "raw_hashes", "heldout_manifest",
           "release_manifest", "release_key", "staging_hygiene"]}
    (ROOT / "reports/prepublication_audit.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if not errors else 1

if __name__ == "__main__":
    sys.exit(main())
