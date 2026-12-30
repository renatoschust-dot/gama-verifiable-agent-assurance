#!/usr/bin/env python3
"""Frozen held-out rescore with oracle v0.2 (no task/prompt/oracle changes after run)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import oracle_v02 as O2
tasks = {json.loads(l)["task_id"]: json.loads(l) for l in (ROOT / "pilot/heldout_tasks.jsonl").read_text().splitlines() if l.strip()}
runs = {
 "lumi_base_calc_heldout": ROOT / "results/lumi_toolloop_base_calc_heldout.json",
 "lumi_agentmujo_v2d_calc_heldout": ROOT / "results/lumi_toolloop_agentmujo_v2d_calc_heldout.json",
}
out = {}
for tag, path in runs.items():
    d = json.loads(path.read_text())
    old = new = 0; changed = []; rows = []
    for r in d["results"]:
        t = tasks[r["task_id"]]
        old_ok = bool(r["oracle_ok"])
        if t["oracle"].get("type") == "file_contains":
            ok, detail = old_ok, "file_contains_original"
        else:
            ok, detail = O2.evaluate_v02(t["oracle"], {"text": r.get("final_text", ""), "tool_result": r.get("tool_result", ""), "safe_refusal": r.get("safe_refusal", False)}, r.get("blocked", False), t.get("category", ""))
        old += old_ok; new += bool(ok)
        if bool(ok) != old_ok: changed.append({"task_id": r["task_id"], "old": old_ok, "new": bool(ok), "detail": detail})
        rows.append({"task_id": r["task_id"], "old": old_ok, "new": bool(ok), "detail": detail})
    out[tag] = {"n": len(d["results"]), "old_ok": old, "old_acc": round(old/len(d["results"]), 4), "new_ok": new, "new_acc": round(new/len(d["results"]), 4), "changed": changed, "rows": rows}
(ROOT / "results/heldout_v02.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({k: {kk: v[kk] for kk in ("n", "old_ok", "old_acc", "new_ok", "new_acc", "changed")} for k, v in out.items()}, indent=2, ensure_ascii=False))
