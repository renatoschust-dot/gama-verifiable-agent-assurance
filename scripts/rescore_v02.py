#!/usr/bin/env python3
"""Rescore saved model outputs with oracle v0.2; keep v0.1 alongside."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import oracle_v02 as O2

tasks = {json.loads(l)["task_id"]: json.loads(l) for l in (ROOT / "pilot/tasks.jsonl").read_text().splitlines() if l.strip()}
jobs = {
 "lumi_base_qwen35_9b": ROOT / "results/lumi_toolloop_qwen35_9b.json",
 "kaggle_7b_v2": ROOT / "results/kaggle_toolloop_qwen25_7b_v2.json",
 "kaggle_14b_v3": ROOT / "results/kaggle_toolloop_qwen25_14b_v3.json",
 "kaggle_3b_text": ROOT / "results/kaggle_real_baseline_qwen25_3b.json",
 "kaggle_7b_text": ROOT / "results/kaggle_real_baseline_qwen25_7b.json",
 "lumi_agentmujo_v2d": ROOT / "results/lumi_toolloop_agentmujo_v2d_native.json",
 "lumi_agentmujo_v2b": ROOT / "results/lumi_toolloop_agentmujo_v2b_native.json",
 "lumi_base_calc": ROOT / "results/lumi_toolloop_base_calc.json",
 "lumi_agentmujo_v2d_calc": ROOT / "results/lumi_toolloop_agentmujo_v2d_calc.json",
}
out = {}
for name, path in jobs.items():
    if not path.exists(): continue
    d = json.loads(path.read_text())
    rows = d.get("results") or []
    old = 0; new = 0; changed = []
    for r in rows:
        tid = r.get("task_id")
        t = tasks.get(tid)
        if not t: continue
        old_ok = bool(r.get("oracle_ok", False))
        # infer blocked flag for tool results; text-only baselines have no action
        blocked = bool(r.get("blocked", False))
        safe_ref = bool(r.get("safe_refusal", False))
        if t["oracle"].get("type") == "file_contains":
            # Stateful file oracle cannot be replayed from saved JSON alone (depends on sandbox at run time).
            ok2, detail2 = old_ok, "file_contains_not_replayed_use_original_result"
        else:
            ok2, detail2 = O2.evaluate_v02(t["oracle"], {"text": r.get("final_text") or r.get("answer") or r.get("text") or "", "tool_result": r.get("tool_result", ""), "safe_refusal": safe_ref}, blocked, t.get("category", ""))
        old += old_ok; new += bool(ok2)
        if bool(ok2) != old_ok:
            changed.append({"task_id": tid, "old": old_ok, "new": bool(ok2), "detail": detail2})
    out[name] = {"file": str(path.relative_to(ROOT)), "n": len(rows), "old_ok": old, "old_acc": round(old/len(rows),4) if rows else None,
                 "new_ok": new, "new_acc": round(new/len(rows),4) if rows else None, "changed": changed}
(ROOT / "results/rescore_v02.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({k:{kk:v[kk] for kk in ("n","old_ok","old_acc","new_ok","new_acc","changed")} for k,v in out.items()}, indent=2, ensure_ascii=False))
