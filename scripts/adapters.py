#!/usr/bin/env python3
"""Self-contained adapters (GAMA modules when available, deterministic local fallback otherwise).

Isolated from production paths: trace always redirects to the bundle's results/trace.jsonl.
Local fallbacks keep the released bundle reproducible on a clean machine without /root/gamaos.
"""
from __future__ import annotations
import datetime, hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROD_GAMAOS = "/root/gamaos"
try:
    if PROD_GAMAOS not in sys.path and Path(PROD_GAMAOS).is_dir():
        sys.path.insert(0, PROD_GAMAOS)
except OSError:
    pass

TRACE_PATH = ROOT / "results" / "trace.jsonl"


def _local_nums(text: str) -> set[str]:
    out = set()
    for m in re.finditer(r"\b\d[\d\.,]{1,}\b", text or ""):
        out.add(m.group(0).replace(".", "").replace(",", ""))
    return out


def _local_trace(prompt: str, route: str, record: dict, secs: float, err: str | None = None) -> None:
    r = record or {}
    rec = {
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "route": str(route or "?")[:40],
        "ok": bool(r.get("ok", True)) and not err,
        "secs": round(float(secs or 0), 2),
        "err": (str(err)[:220] if err else None),
        "ph": hashlib.md5((prompt or "").encode("utf-8", "replace")).hexdigest()[:8],
        "prompt": (prompt or "")[:220],
        "adapter_mode": "local_fallback",
    }
    TRACE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(TRACE_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def trace_event(prompt: str, route: str, record: dict, secs: float, err: str | None = None) -> dict:
    """Use gama_trace.log() if present; otherwise local append-only writer at TRACE_PATH."""
    try:
        import gama_trace as GT
        GT.P = str(TRACE_PATH)
        GT.log(prompt, route, record, secs, err)
    except Exception:
        _local_trace(prompt, route, record, secs, err)
    lines = TRACE_PATH.read_text(encoding="utf-8").splitlines() if TRACE_PATH.exists() else []
    return json.loads(lines[-1]) if lines else {}


def exact_number_check(answer: str, sources: list[str], min_ratio: float = 0.8) -> dict:
    """Exact number gate using gama_verify_gate._nums() if present; local regex fallback otherwise."""
    try:
        from gama_verify_gate import _nums
        mode = "local_exact_adapter"
    except Exception:
        _nums = _local_nums
        mode = "local_fallback"
    ans, src = _nums(answer), _nums(" ".join(sources or []))
    missing = sorted(n for n in ans if n not in src)
    ok = not missing
    return {"ok": ok, "ratio": 1.0 if ok else 0.0, "min_ratio": min_ratio,
            "missing_numbers": missing, "mode": mode, "evidence_id": ""}


def sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
