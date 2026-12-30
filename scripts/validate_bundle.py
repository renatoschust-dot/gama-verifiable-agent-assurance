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


def validate_online_bundle(base: Path) -> dict:
    """Validate v1.1 online-signed LUMI bundle: release mandate + job-key event signatures + attestation."""
    rep = {"ok": True, "n_runs": 0, "n_events": 0, "sig_ok": 0, "attestation_ok": False, "errors": []}
    import hashlib, signing
    rel_pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
    for name in ["signed_mandate.json", "job_pubkey.pem", "runs.jsonl", "summary.json"]:
        if not (base / name).exists():
            rep["ok"] = False; rep["errors"].append("missing " + name); return rep
    mandate = json.loads((base / "signed_mandate.json").read_text())
    for e in validate_mandate(mandate):
        rep["ok"] = False; rep["errors"].append("mandate:" + e)
    if not signing.verify_obj(mandate, rel_pub):
        rep["ok"] = False; rep["errors"].append("mandate release signature invalid")
    job_pub_bytes = (base / "job_pubkey.pem").read_bytes()
    job_pub = signing.load_public(base / "job_pubkey.pem")
    job_fp = hashlib.sha256(job_pub_bytes).hexdigest()
    summary = json.loads((base / "summary.json").read_text())
    if summary.get("job_key_fp") != job_fp:
        rep["ok"] = False; rep["errors"].append("job_key_fp mismatch with job_pubkey.pem")
    if summary.get("mandate_id") != mandate.get("mandate_id"):
        rep["ok"] = False; rep["errors"].append("summary mandate_id mismatch")
    runs = [json.loads(l) for l in (base / "runs.jsonl").read_text().splitlines() if l.strip()]
    rep["n_runs"] = len(runs)
    for r in runs:
        evp = base / "events" / f"{r['run_id']}.jsonl"
        if not evp.exists():
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": ["missing events"]}); continue
        events = [json.loads(l) for l in evp.read_text().splitlines() if l.strip()]
        rep["n_events"] += len(events)
        errs = validate_run(r, events)
        if errs:
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": errs})
        bad_meta = [e for e in events if (e.get("meta") or {}).get("job_id") != summary.get("job_id")
                    or (e.get("meta") or {}).get("job_key_fp") != job_fp or e.get("mandate_id") != mandate.get("mandate_id")]
        if bad_meta:
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": ["event meta job/key/mandate mismatch"]})
        if all(signing.verify_obj(e, job_pub) for e in events):
            rep["sig_ok"] += 1
        else:
            rep["ok"] = False; rep["errors"].append({"run_id": r["run_id"], "errs": ["job-key event signature invalid"]})
    att_p = base / "attestation.json"
    if att_p.exists():
        att = json.loads(att_p.read_text())
        if not signing.verify_obj(att, rel_pub):
            rep["ok"] = False; rep["errors"].append("attestation release signature invalid")
        def tree_hash(d: Path):
            h = hashlib.sha256()
            for p in sorted(x for x in d.rglob("*") if x.is_file()):
                h.update(p.relative_to(base).as_posix().encode()); h.update(b"\0"); h.update(p.read_bytes()); h.update(b"\0")
            return h.hexdigest()
        checks = {
            "job_id": summary.get("job_id"),
            "job_key_sha256": job_fp,
            "mandate_sha256": hashlib.sha256(signing.canonical(mandate)).hexdigest(),
            "runs_sha256": hashlib.sha256((base / "runs.jsonl").read_bytes()).hexdigest(),
            "raw_results_sha256": hashlib.sha256((base / "raw_results.json").read_bytes()).hexdigest(),
            "summary_sha256": hashlib.sha256((base / "summary.json").read_bytes()).hexdigest(),
            "events_tree_sha256": tree_hash(base / "events"),
        }
        for k, v in checks.items():
            if att.get(k) != v:
                rep["ok"] = False; rep["errors"].append({"attestation_mismatch": k})
        if att.get("n_runs") != len(runs) or att.get("n_events") != rep["n_events"]:
            rep["ok"] = False; rep["errors"].append("attestation counts mismatch")
        rep["attestation_ok"] = rep["ok"]
    else:
        rep["ok"] = False; rep["errors"].append("missing attestation.json")
    return rep


def validate_scitt_bundle(base: Path, online_base: Path | None = None) -> dict:
    """Validate local SCITT-compatible transparency log layer over online evidence bundle."""
    rep = {"ok": True, "n_statements": 0, "n_receipts": 0, "tree_size": 0,
           "root_hash": None, "checkpoint_sig_ok": False, "external_ts_registered": False, "errors": []}
    import hashlib, signing, transparency_log as TL
    if online_base is None:
        online_base = ROOT / "results/lumi_online_evidence"
    for name in ["statements.jsonl", "receipts.jsonl", "checkpoint.json", "summary.json", "log_pubkey.pem"]:
        if not (base / name).exists():
            rep["ok"] = False; rep["errors"].append("missing " + name); return rep
    rel_pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
    ts_pub = signing.load_public(ROOT / "keys/transparency_ed25519.pub.pem")
    if (base / "log_pubkey.pem").read_bytes() != (ROOT / "keys/transparency_ed25519.pub.pem").read_bytes():
        rep["ok"] = False; rep["errors"].append("log_pubkey.pem does not match trusted keys/transparency_ed25519.pub.pem")
    statements = [json.loads(l) for l in (base / "statements.jsonl").read_text().splitlines() if l.strip()]
    receipts = [json.loads(l) for l in (base / "receipts.jsonl").read_text().splitlines() if l.strip()]
    checkpoint = json.loads((base / "checkpoint.json").read_text())
    summary = json.loads((base / "summary.json").read_text())
    rep["n_statements"] = len(statements); rep["n_receipts"] = len(receipts)
    if checkpoint.get("tree_size") != len(statements) or len(receipts) != len(statements):
        rep["ok"] = False; rep["errors"].append("tree size / receipt count mismatch")
    if not signing.verify_obj(checkpoint, ts_pub):
        rep["ok"] = False; rep["errors"].append("checkpoint signature invalid")
    else:
        rep["checkpoint_sig_ok"] = True
    leaves = [TL.leaf_hash(TL.canonical(st)) for st in statements]
    try:
        root = TL.merkle_root(leaves).hex()
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("merkle build: " + str(exc)); return rep
    rep["root_hash"] = root
    rep["tree_size"] = len(statements)
    if checkpoint.get("root_hash") != root:
        rep["ok"] = False; rep["errors"].append("checkpoint root_hash mismatch")
    ck_sha = hashlib.sha256(TL.canonical(checkpoint)).hexdigest()
    online_runs = {}
    if (online_base / "runs.jsonl").exists():
        online_runs = {r["run_id"]: r for r in (json.loads(l) for l in (online_base / "runs.jsonl").read_text().splitlines() if l.strip())}
    if len(online_runs) != len(statements):
        rep["ok"] = False; rep["errors"].append("statement count != online runs count")
    for i, st in enumerate(statements):
        if not signing.verify_obj(st, rel_pub):
            rep["ok"] = False; rep["errors"].append({"statement": i, "errs": ["release signature invalid"]})
        rid = st.get("run_id")
        if rid not in online_runs:
            rep["ok"] = False; rep["errors"].append({"statement": i, "errs": ["run_id not in online bundle"]})
        else:
            run = online_runs[rid]
            if st.get("evidence_chain_head") != run.get("evidence_chain_head"):
                rep["ok"] = False; rep["errors"].append({"statement": i, "errs": ["evidence_chain_head mismatch"]})
            evp = online_base / "events" / f"{rid}.jsonl"
            if not evp.exists() or st.get("events_sha256") != hashlib.sha256(evp.read_bytes()).hexdigest():
                rep["ok"] = False; rep["errors"].append({"statement": i, "errs": ["events_sha256 mismatch"]})
        rec = receipts[i] if i < len(receipts) else None
        if not rec:
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["missing"]}); continue
        if not signing.verify_obj(rec, ts_pub):
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["log signature invalid"]})
        if rec.get("statement_sha256") != hashlib.sha256(TL.canonical(st)).hexdigest():
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["statement_sha256 mismatch"]})
        if rec.get("leaf_index") != i or rec.get("leaf_hash") != leaves[i].hex():
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["leaf index/hash mismatch"]})
        if rec.get("checkpoint_sha256") != ck_sha or rec.get("root_hash") != root:
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["checkpoint/root binding mismatch"]})
        try:
            if TL.root_from_proof(leaves[i].hex(), i, rec.get("inclusion_proof") or []) != root:
                rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["inclusion proof invalid"]})
        except Exception as exc:
            rep["ok"] = False; rep["errors"].append({"receipt": i, "errs": ["proof error: " + str(exc)]})
    if summary.get("root_hash") != root:
        rep["ok"] = False; rep["errors"].append("summary root_hash mismatch")
    rep["external_ts_registered"] = bool(summary.get("external_ts_registered", False))
    return rep


def validate_external_scitt(base: Path, scitt_base: Path | None = None) -> dict:
    """Offline verification of external public SCITT TS anchor (registration/inclusion/STH/COSE receipt)."""
    rep = {"ok": True, "ts_url": None, "capsule_id": None, "leaf_index": None, "tree_size": None,
           "root_hash": None, "inclusion_proof_ok": False, "sth_signature_ok": False,
           "cose_receipt_ok": False, "external_ts_registered": False,
           "statements_ok": False, "n_statements_verified": 0, "errors": []}
    import base64, hashlib
    import verify_external_scitt as EXT
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("missing dependency: " + str(exc)); return rep
    try:
        import cbor2
        cbor_loads, cbor_dumps = cbor2.loads, cbor2.dumps
    except Exception:
        import cbor_min
        cbor_loads, cbor_dumps = cbor_min.loads, cbor_min.dumps
    for name in ["registration.json", "inclusion.json", "sth.json", "log_pubkey.json"]:
        if not (base / name).exists():
            rep["ok"] = False; rep["errors"].append("missing " + name); return rep
    reg = json.loads((base / "registration.json").read_text())
    inc = json.loads((base / "inclusion.json").read_text())
    sth = json.loads((base / "sth.json").read_text())
    logpub = json.loads((base / "log_pubkey.json").read_text())
    digest = reg["capsule_id"]
    rep.update({"ts_url": reg.get("ts_url"), "capsule_id": digest, "leaf_index": inc.get("leaf_index"),
                "tree_size": inc.get("tree_size"), "root_hash": inc.get("root_hash"), "external_ts_registered": True})
    if scitt_base is not None and (scitt_base / "summary.json").exists():
        sc = json.loads((scitt_base / "summary.json").read_text())
        if sc.get("root_hash") != digest:
            rep["ok"] = False; rep["errors"].append("external capsule_id != local SCITT root_hash")
        if not sc.get("external_ts_registered"):
            rep["ok"] = False; rep["errors"].append("scitt summary external_ts_registered is false")
    entry = hashlib.sha256(bytes.fromhex(digest)).hexdigest()
    if entry != reg.get("entry_hash") or digest != inc.get("capsule_id"):
        rep["ok"] = False; rep["errors"].append("entry_hash/capsule_id mismatch")
    leaf = hashlib.sha256(b"\x00" + bytes.fromhex(entry)).hexdigest()
    if leaf != inc.get("leaf_hash"):
        rep["ok"] = False; rep["errors"].append("leaf_hash mismatch")
    inc_ok = EXT.ct_verify(inc["leaf_hash"], inc["leaf_index"], inc["tree_size"], inc["audit_path"], inc["root_hash"])
    rep["inclusion_proof_ok"] = bool(inc_ok)
    if not inc_ok:
        rep["ok"] = False; rep["errors"].append("RFC9162 inclusion proof invalid")
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(logpub["pubkey_hex"]))
    sth_input = json.dumps({"root_hash": sth["root_hash"], "timestamp": sth["signed_timestamp"],
                            "tree_size": sth["tree_size"]}, sort_keys=True, separators=(",", ":")).encode()
    try:
        pub.verify(bytes.fromhex(sth["signature"]["signature"]), sth_input)
        rep["sth_signature_ok"] = True
    except Exception:
        rep["ok"] = False; rep["errors"].append("STH signature invalid")
    if not (sth["root_hash"] == inc["root_hash"] and sth["tree_size"] == inc["tree_size"]):
        rep["ok"] = False; rep["errors"].append("STH root/tree mismatch")
    if reg.get("leaf_index") != inc.get("leaf_index") or reg.get("tree_size") != inc.get("tree_size"):
        rep["ok"] = False; rep["errors"].append("registration/inclusion leaf mismatch")
    try:
        raw = base64.b64decode(reg.get("receipt_b64") or inc.get("receipt_b64"))
        tag = cbor_loads(raw)
        arr = tag.value if hasattr(tag, "value") else tag
        protected, unprot, payload, sig = arr
        prot = cbor_loads(protected)
        kid = prot.get(4); kid_s = kid.decode("ascii", "replace") if isinstance(kid, (bytes, bytearray)) else str(kid)
        ok_hdr = prot.get(1) == -19 and prot.get(395) == 1 and kid_s == logpub["key_id"]
        ss = cbor_dumps(["Signature1", protected, b"", bytes.fromhex(inc["root_hash"])])
        pub.verify(sig, ss)
        rep["cose_receipt_ok"] = bool(ok_hdr)
        if not ok_hdr:
            rep["ok"] = False; rep["errors"].append("COSE protected header mismatch")
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("COSE receipt verification failed: " + str(exc)[:100])
    vp = base / "verification.json"
    if vp.exists():
        v = json.loads(vp.read_text())
        if not v.get("ok"):
            rep["ok"] = False; rep["errors"].append("verification.json not ok")
    if (base / "statements.jsonl").exists():
        import verify_external_statements as EXTST
        sbase = scitt_base if (scitt_base and (scitt_base / "statements.jsonl").exists()) else ROOT / "results/lumi_scitt"
        srep = EXTST.verify_statements(base, sbase, logpub)
        rep["statements_ok"] = bool(srep["ok"])
        rep["n_statements_verified"] = srep["passed"]
        rep["statements_leaf_min"] = srep["min_leaf_index"]
        rep["statements_leaf_max"] = srep["max_leaf_index"]
        rep["statements_max_tree_size"] = srep["max_tree_size"]
        if not srep["ok"]:
            rep["ok"] = False; rep["errors"].append({"statements_verification": srep["errors"]})
    return rep


def validate_aac_anchor(base: Path, logpub_path: Path | None = None) -> dict:
    """Validate Agent Action Capsule anchor: capsule_id, COSE statement, external receipt, independent verifier output."""
    rep = {"ok": True, "capsule_id": None, "leaf_index": None, "tree_size": None,
           "statement_signature_ok": False, "receipt_ok": False, "attestation_tier": None, "errors": []}
    import base64, hashlib, signing
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("dependency: " + str(exc)); return rep
    try:
        import cbor2
        cbor_loads, cbor_dumps = cbor2.loads, cbor2.dumps
    except Exception:
        import cbor_min
        cbor_loads, cbor_dumps = cbor_min.loads, cbor_min.dumps
    for name in ["capsule.json", "transparent.cose", "registration.json", "verification.json"]:
        if not (base / name).exists():
            rep["ok"] = False; rep["errors"].append("missing " + name); return rep
    if logpub_path is None:
        logpub_path = ROOT / "results/external_scitt/log_pubkey.json"
    capsule = json.loads((base / "capsule.json").read_text())
    body = {k: v for k, v in capsule.items() if k not in ("capsule_id", "signature", "key_id")}
    cid = hashlib.sha256(signing.canonical(body)).hexdigest()
    rep["capsule_id"] = cid
    if capsule.get("capsule_id") != cid:
        rep["ok"] = False; rep["errors"].append("capsule_id does not recompute")
    reg = json.loads((base / "registration.json").read_text())
    rep["leaf_index"] = reg.get("leaf_index"); rep["tree_size"] = reg.get("tree_size")
    rel_pub = signing.load_public(ROOT / "keys/release_ed25519.pub.pem")
    logpub = json.loads(logpub_path.read_text())
    log_pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(logpub["pubkey_hex"]))
    raw = (base / "transparent.cose").read_bytes()
    try:
        tag = cbor_loads(raw); arr = tag.value if hasattr(tag, "value") else tag
        protected, unprot, payload, sig = arr[:4]
        prot = cbor_loads(protected)
        if payload != bytes.fromhex(cid):
            rep["ok"] = False; rep["errors"].append("statement payload != raw capsule_id bytes")
        if prot.get(3) != "application/agent-action-capsule-id":
            rep["ok"] = False; rep["errors"].append("content_type != application/agent-action-capsule-id")
        rel_pub.verify(sig, cbor_dumps(["Signature1", protected, b"", payload]))
        rep["statement_signature_ok"] = True
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("statement verify failed: " + str(exc)[:100])
    try:
        protected, unprot, payload, sig = arr[:4]
        ss = cbor_dumps(["Signature1", protected, b"", payload])
        entry = hashlib.sha256(ss).hexdigest()
        if entry != reg.get("entry_hash") or reg.get("entry_hash_scheme") != "sig_structure":
            rep["ok"] = False; rep["errors"].append("entry_hash/scheme mismatch")
        rec_tag = cbor_loads(base64.b64decode(reg["receipt_b64"]))
        rarr = rec_tag.value if hasattr(rec_tag, "value") else rec_tag
        rprot_b, runprot, rpayload, rsig = rarr
        rprot = cbor_loads(rprot_b)
        rkid = rprot.get(4); rkid_s = rkid.decode("ascii", "replace") if isinstance(rkid, (bytes, bytearray)) else str(rkid)
        if rprot.get(1) != -19 or rprot.get(395) != 1 or rkid_s != logpub["key_id"]:
            rep["ok"] = False; rep["errors"].append("receipt protected header mismatch")
        u = runprot[396]
        vals = u.values() if hasattr(u, "values") else u
        v0 = list(vals)[0]
        if isinstance(v0, tuple) and len(v0) == 1: v0 = v0[0]
        proof_obj = cbor_loads(v0)
        tree_size, leaf_index, audit_path = proof_obj
        if tree_size != reg.get("tree_size") or leaf_index != reg.get("leaf_index"):
            rep["ok"] = False; rep["errors"].append("receipt proof leaf/tree mismatch")
        leaf_hash = hashlib.sha256(b"\x00" + bytes.fromhex(entry)).hexdigest()
        def H(x): return hashlib.sha256(x).digest()
        def node(a, b): return H(b"\x01" + a + b)
        fn, sn, r = leaf_index, tree_size - 1, bytes.fromhex(leaf_hash)
        for p in audit_path:
            pb = p if isinstance(p, (bytes, bytearray)) else bytes.fromhex(str(p))
            if sn == 0: raise ValueError("invalid proof")
            if (fn & 1) or (fn == sn):
                r = node(pb, r)
                while fn != 0 and (fn & 1) == 0:
                    fn >>= 1; sn >>= 1
            else:
                r = node(r, pb)
            fn >>= 1; sn >>= 1
        if sn != 0:
            raise ValueError("proof did not reduce")
        log_pub.verify(rsig, cbor_dumps(["Signature1", rprot_b, b"", r]))
        rep["receipt_ok"] = True
    except Exception as exc:
        rep["ok"] = False; rep["errors"].append("receipt/proof verify failed: " + str(exc)[:120])
    ver = json.loads((base / "verification.json").read_text())
    rep["attestation_tier"] = ver.get("attestation_tier")
    if not (ver.get("ok") is True and ver.get("attestation_tier") == "anchored"
            and ver.get("signature_verified") is True and ver.get("receipt_verified") is True
            and ver.get("authenticated_capsule_id") == cid):
        rep["ok"] = False; rep["errors"].append("independent verifier output not anchored/ok")
    return rep


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT))
    ap.add_argument("--lumi-dir", default=str(ROOT / "results/lumi_evidence"))
    ap.add_argument("--online-dir", default=str(ROOT / "results/lumi_online_evidence"))
    ap.add_argument("--scitt-dir", default=str(ROOT / "results/lumi_scitt"))
    ap.add_argument("--external-ts-dir", default=str(ROOT / "results/external_scitt"))
    ap.add_argument("--aac-anchor-dir", default=str(ROOT / "results/external_scitt/capsule_anchor"))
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
    online_dir = Path(args.online_dir)
    if (online_dir / "runs.jsonl").exists():
        online = validate_online_bundle(online_dir)
        report["lumi_online"] = online
        if not online["ok"]:
            report["ok"] = False
    scitt_dir = Path(args.scitt_dir)
    if (scitt_dir / "statements.jsonl").exists():
        scitt = validate_scitt_bundle(scitt_dir, online_dir if (online_dir / "runs.jsonl").exists() else None)
        report["scitt"] = scitt
        if not scitt["ok"]:
            report["ok"] = False
    ext_dir = Path(args.external_ts_dir)
    if (ext_dir / "registration.json").exists():
        ext = validate_external_scitt(ext_dir, scitt_dir if (scitt_dir / "statements.jsonl").exists() else None)
        report["external_ts"] = ext
        if not ext["ok"]:
            report["ok"] = False
    aac_dir = Path(args.aac_anchor_dir)
    if (aac_dir / "capsule.json").exists():
        aac = validate_aac_anchor(aac_dir)
        report["aac_anchor"] = aac
        if not aac["ok"]:
            report["ok"] = False
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else ("OK" if report["ok"] else "FAILED"))
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
