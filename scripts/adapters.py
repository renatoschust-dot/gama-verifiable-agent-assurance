#!/usr/bin/env python3
"""Thin adapters to existing GAMA modules, isolated from production paths."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROD_GAMAOS = "/root/gamaos"
if PROD_GAMAOS not in sys.path:
    sys.path.insert(0, PROD_GAMAOS)

TRACE_PATH = ROOT / "results" / "trace.jsonl"

def trace_event(prompt: str, route: str, record: dict, secs: float, err: str | None = None) -> dict:
    """Use gama_trace.log() but redirect P to the assurance bundle log (never production)."""
    import gama_trace as GT
    GT.P = str(TRACE_PATH)
    GT.log(prompt, route, record, secs, err)
    # return compact parsed record for assertions
    lines = TRACE_PATH.read_text(encoding="utf-8").splitlines() if TRACE_PATH.exists() else []
    return json.loads(lines[-1]) if lines else {}

def exact_number_check(answer: str, sources: list[str], min_ratio: float = 0.8) -> dict:
    """Use gama_verify_gate._nums() for exact number gate; local semantic check only.
    Not a replacement for the live harness verifier; marked local_exact_adapter.
    """
    from gama_verify_gate import _nums
    ans, src = _nums(answer), _nums(" ".join(sources or []))
    missing = sorted(n for n in ans if n not in src)
    ok = not missing
    return {"ok": ok, "ratio": 1.0 if ok else 0.0, "min_ratio": min_ratio,
            "missing_numbers": missing, "mode": "local_exact_adapter",
            "evidence_id": ""}

def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
