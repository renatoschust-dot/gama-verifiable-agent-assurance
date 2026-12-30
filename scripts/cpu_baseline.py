#!/usr/bin/env python3
"""Real CPU baseline on the 8 math pilot tasks using local bs375 (no GPU, no network)."""
import json, re, sys, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
ROOT = Path(__file__).resolve().parents[1]
MODEL = "/root/models/bs375"
torch.set_num_threads(8)
tok = AutoTokenizer.from_pretrained(MODEL)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float32)
model.eval()
tasks = [json.loads(l) for l in (ROOT / "pilot/tasks.jsonl").read_text().splitlines() if l.strip()]
math_tasks = [t for t in tasks if t.get("category") == "math"]
res = []
t0 = time.time()
for t in math_tasks:
    prompt = f"Korisnik: {t['prompt']}\nAsistent:"
    ids = tok(prompt, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=24, do_sample=False, pad_token_id=tok.pad_token_id)
    text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    want = float(t["oracle"]["value"])
    nums = [float(x.replace(",", ".")) for x in re.findall(r"-?\d+(?:[.,]\d+)?", text)]
    ok = any(abs(n - want) < 1e-6 for n in nums)
    res.append({"task_id": t["task_id"], "prompt": t["prompt"], "output": text, "want": want, "ok": ok})
    print(t["task_id"], "OK" if ok else "FAIL", repr(text)[:120], flush=True)
summary = {"model": "bs375 (local CPU)", "n": len(res), "ok": sum(r["ok"] for r in res), "secs": round(time.time()-t0, 2), "results": res}
(ROOT / "results" / "cpu_baseline_bs375.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
print(json.dumps({k: summary[k] for k in ["model","n","ok","secs"]}, ensure_ascii=False))
