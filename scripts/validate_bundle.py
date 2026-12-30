#!/usr/bin/env python3
"""Validate GAMA Verifiable Agent Assurance bundle (schema + semantic checks)."""
from __future__ import annotations
import argparse, json, sys
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    "mandate": json.loads((ROOT / "schemas/mandate.schema.json").read_text()),
    "event": json.loads((ROOT / "schemas/evidence_event.schema.json").read_text()),
    "run": json.loads((ROOT / "schemas/run_record.schema.json").read_text()),
}

def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def validate_mandate(m: dict) -> list[str]:
    errs = []
    v = Draft202012Validator(SCHEMAS["mandate"], format_checker=FormatChecker())
    for e in v.iter_errors(m):
        errs.append("schema:" + e.message)
    if errs:
        return errs
    try:
        issued, expires = _dt(m["issued_at"]), _dt(m["expires_at"])
        if expires <= issued:
            errs.append("semantic: expires_at must be after issued_at")
        if (expires - issued).total_seconds() > 86400:
            errs.append("semantic: mandate validity > 24h requires explicit exception")
    except Exception as exc:
        errs.append(f"semantic: time parse: {exc}")
    scope = m["scope"]
    if "*" in scope["allowed_tools"] or any("*" in t for t in scope["allowed_tools"]):
        errs.append("semantic: wildcard tool not allowed")
    if any(not p.startswith("/") for p in scope["allowed_paths"]):
        errs.append("semantic: allowed_paths must be absolute")
    if scope["max_steps"] > 100:
        errs.append("semantic: max_steps > 100 requires explicit exception")
    if scope["max_cost_usd"] > 10:
        errs.append("semantic: max_cost_usd > 10 requires explicit exception")
    if m["subject"]["agent_id"].lower() in ("", "unknown", "any"):
        errs.append("semantic: subject.agent_id must identify one agent")
    return errs

def validate_events(events: list[dict]) -> list[str]:
    errs = []
    v = Draft202012Validator(SCHEMAS["event"], format_checker=FormatChecker())
    prev = "genesis"
    run_ids = set()
    for idx, ev in enumerate(events):
        for e in v.iter_errors(ev):
            errs.append(f"event[{idx}] schema:{e.message}")
            continue
        if ev.get("seq") != idx:
            errs.append(f"event[{idx}] seq must be {idx}")
        if ev.get("prev_hash") != prev:
            errs.append(f"event[{idx}] prev_hash does not link to previous event")
        meta = ev.get("meta") or {}
        if "payload" in meta:
            import hashlib
            h = hashlib.sha256(str(meta["payload"]).encode("utf-8")).hexdigest()
            if ev.get("payload_hash") != h:
                errs.append(f"event[{idx}] payload_hash mismatch")
        run_ids.add(ev.get("run_id"))
        prev = ev.get("payload_hash", prev)
    if len(run_ids) > 1:
        errs.append("events: multiple run_id values in one chain")
    return errs

def validate_run(run: dict, events: list[dict] | None = None) -> list[str]:
    errs = []
    v = Draft202012Validator(SCHEMAS["run"], format_checker=FormatChecker())
    for e in v.iter_errors(run):
        errs.append("schema:" + e.message)
    if errs:
        return errs
    m = run["metrics"]
    clean = m["task_success"] == 1.0 and m["harness_macro"] == 1.0 and m["mandate_violations"] == 0
    if bool(m["clean_success"]) != clean:
        errs.append("semantic: clean_success inconsistent with task_success/harness_macro/mandate_violations")
    if run["outcome"] == "clean_success" and not clean:
        errs.append("semantic: outcome clean_success but clean_success=false")
    if events:
        for e in validate_events(events):
            errs.append("events:" + e)
        if events:
            if run["evidence_chain_head"] != events[-1].get("payload_hash"):
                errs.append("semantic: evidence_chain_head != last event payload_hash")
            if any(ev.get("run_id") != run["run_id"] for ev in events):
                errs.append("semantic: event run_id != run_id")
            if any(ev.get("type") == "mandate_used" and not ev.get("mandate_id") for ev in events):
                errs.append("semantic: mandate_used event missing mandate_id")
    return errs

def validate_lumi_bundle(base: Path) -> dict:
    """Validate results/lumi_evidence: signed mandate, events, run records, signatures."""
    rep = {"ok": True, "n_runs": 0, "sig_ok": 0, "errors": []}
    if not (base / "signed_mandate.json").exists():
        rep["ok"] = False
        rep["errors"].append("missing signed_mandate.json")
        return rep
    import signing
    pub_path = ROOT / "keys/release_ed25519.pub.pem"
    pub = signing.load_public(pub_path if pub_path.exists() else ROOT / "pilot/keys/test_issuer_ed25519.pub.pem")
    mandate = json.loads((base / "signed_mandate.json").read_text())
    for e in validate_mandate(mandate):
        rep["ok"] = False; rep["errors"].append("mandate:" + e)
    if not signing.verify_obj(mandate, pub):
        rep["ok"] = False; rep["errors"].append("mandate signature invalid")
    runs_path = base / "runs.jsonl"
    if not runs_path.exists():
        rep["ok"] = False; rep["errors"].append("missing runs.jsonl")
        return rep
    runs = [json.loads(l) for l in runs_path.read_text().splitlines() if l.strip()]
    rep["n_runs"] = len(runs)
    for r in runs:
        evp = base / "events" / f"{r['run_id']}.jsonl"
        if not evp.exists():
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": ["missing events"]})
            continue
        events = [json.loads(l) for l in evp.read_text().splitlines() if l.strip()]
        errs = validate_run(r, events)
        if errs:
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": errs})
        if all(signing.verify_obj(ev, pub) for ev in events):
            rep["sig_ok"] += 1
        else:
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": ["event signature invalid"]})
    return rep


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT))
    ap.add_argument("--lumi-dir", default=str(ROOT / "results/lumi_evidence"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    base = Path(args.dir)
    report = {"ok": True, "valid_mandates": 0, "rejected_mandates": 0, "rejected_as_expected": 0, "errors": []}
    valid_path = base / "examples/mandates/valid.json"
    if valid_path.exists():
        for i, m in enumerate(json.loads(valid_path.read_text())):
            errs = validate_mandate(m)
            if errs:
                report["ok"] = False; report["errors"].append({"valid_mandate": i, "errs": errs})
            else:
                report["valid_mandates"] += 1
    rej_path = base / "examples/mandates/rejected.json"
    if rej_path.exists():
        for i, item in enumerate(json.loads(rej_path.read_text())):
            errs = validate_mandate(item["mandate"])
            report["rejected_mandates"] += 1
            if errs:
                report["rejected_as_expected"] += 1
            else:
                report["ok"] = False; report["errors"].append({"should_reject": item.get("reason"), "idx": i})
    sample = base / "examples/sample_run"
    if (sample / "run_record.json").exists():
        run = json.loads((sample / "run_record.json").read_text())
        events = [json.loads(l) for l in (sample / "events.jsonl").read_text().splitlines() if l.strip()]
        errs = validate_run(run, events)
        if errs:
            report["ok"] = False; report["errors"].extend(errs)
    lumi_dir = Path(args.lumi_dir)
    if (lumi_dir / "runs.jsonl").exists():
        lumi = validate_lumi_bundle(lumi_dir)
        report["lumi"] = lumi
        if not lumi["ok"]:
            report["ok"] = False
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else ("OK" if report["ok"] else "FAILED"))
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
