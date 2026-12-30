#!/usr/bin/env python3
"""Replay determinism + tamper/mutation controls for the offline pilot."""
from __future__ import annotations
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import signing, validate_bundle as V

def hash_tree(base: Path) -> dict:
    return {str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(base.rglob("*")) if p.is_file()}

def run_pilot(out: Path):
    subprocess.run([sys.executable, str(ROOT / "scripts/runner.py"), "--out", str(out)],
                   check=True, cwd=str(ROOT), stdout=subprocess.DEVNULL)

def main() -> int:
    with tempfile.TemporaryDirectory(prefix="vap_replay_") as td:
        a, b = Path(td) / "a", Path(td) / "b"
        run_pilot(a); run_pilot(b)
        ha, hb = hash_tree(a), hash_tree(b)
        deterministic = (ha == hb)
        # tamper controls
        controls = []
        # 1) oracle mutation: wrong numeric must fail
        controls.append(("oracle_numeric_mutation_rejected",
                         not __import__("oracle").evaluate({"type":"numeric_equals","value":34},{"text":"35"},False)[0]))
        # 2) event tamper must fail chain validation
        r0 = json.loads((a / "runs.jsonl").read_text().splitlines()[0])
        evs = [json.loads(l) for l in (a / "events" / f"{r0['run_id']}.jsonl").read_text().splitlines() if l.strip()]
        evs[1]["meta"]["payload"] = "tampered"
        controls.append(("event_tamper_rejected", bool(V.validate_events(evs))))
        # 3) mandate tamper invalidates Ed25519 signature
        m = json.loads((ROOT / "pilot/signed_mandate.json").read_text())
        pub = signing.load_public(ROOT / "pilot/keys/test_issuer_ed25519.pub.pem")
        m2 = json.loads(json.dumps(m)); m2["scope"]["allowed_tools"].append("shell_exec")
        controls.append(("mandate_tamper_rejected", not signing.verify_obj(m2, pub)))
        ok = deterministic and all(v for _, v in controls)
        out = {"ok": ok, "deterministic_replay": deterministic,
               "run_a_digest": hashlib.sha256(json.dumps(ha, sort_keys=True).encode()).hexdigest(),
               "run_b_digest": hashlib.sha256(json.dumps(hb, sort_keys=True).encode()).hexdigest(),
               "controls": [{"control": n, "ok": bool(v)} for n, v in controls]}
        (ROOT / "results" / "replay_audit.json").write_text(json.dumps(out, indent=2) + "\n")
        print(json.dumps({k: out[k] for k in ["ok","deterministic_replay","controls"]}, indent=2))
        return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
