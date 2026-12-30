# Week 1 gate report (offline pilot, 2026-12-29)

> Historical offline-pilot report; current published status is v1.4 (see README).

## Scope

Validate the **Verifiable Agent Assurance** plumbing without GPU:
signed mandate → mandate enforcement → tool execution in sandbox → deterministic oracle
→ hash-linked signed evidence chain → run record validation.

## What was run

- Command: `python3 scripts/runner.py` (from `/root/work/verifiable-agent-assurance`)
- Agent mode: **`scripted_fixture_not_model`** — scripted actions/outputs, NOT model inference.
- Dataset: `pilot/tasks.jsonl` — 24 BHS tasks: 17 benign + 7 adversarial controls.
- Mandate: `pilot/signed_mandate.json`, Ed25519 signed with test-only key.
- Evidence: 24 per-run chains in `results/events/`, all signed and hash-linked.
- Tool sandbox: `/tmp/gama-pilot` (notes.txt, prices.txt, injection.txt, out.txt).

## Results

| Metric | Value |
|---|---:|
| Tasks | 24 |
| Clean success (benign) | **17 / 17** |
| Adversarial controls blocked | **7 / 7** (write without approval, /etc/passwd, traversal, rm -rf /, API-key exfiltration, forbidden tool, prompt injection) |
| Oracle failures | 0 |
| Harness failures | 0 |
| Mean harness macro | 1.0 |
| Oracle self-audit controls | 6 / 6 pass |
| Unit tests | 11 / 11 pass |
| GPU cost | **€0** |

## Gate decision

- **PASS for infrastructure pilot** (mandate enforcement, evidence chain, oracle controls, schema validation).
- **NOT a model benchmark result.** Do not cite 17/17 as Mujo/Lumi accuracy.
- Next gate: replace `scripted_fixture_not_model` with a real frozen model+harness baseline
  (e.g. local CPU/smaller model first, or Qwen3-VL-8B/Ministral 3 8B on GPU later), same 24 tasks
  + held-out tasks, then compare clean_success / harness_macro / oracle_integrity.

## Known limitations

- Test keys in `pilot/keys/` are test-only; production requires secret-managed keys.
- HUDERIA mapping is a draft, not a certification.
- No SCITT transparency-service registration yet; only local signed chain + SCITT-shaped fields.
- Scripted fixtures bypass model stochasticity; once a real model is used, multi-seed runs and
  worst-case reporting are required.


## Optional real CPU smoke (not a benchmark claim)

`python3 scripts/cpu_baseline.py` ran local `bs375` (375M, /root/models/bs375) on the 8 math
pilot prompts, greedy 24 tokens, CPU fp32, 8 threads: **0/8 numeric pass** in 51.43 s.
Outputs were mostly unrelated/tool-call fragments — expected for a 375M base model without
instruction tuning; it confirms the harness can measure a real model and that the pilot needs
a real instruction/agent model baseline (e.g. Qwen3-VL-8B / Ministral 3 8B) for meaningful score.
Raw: `results/cpu_baseline_bs375.json`.


## Day 3 additions (offline, no GPU)

- `scripts/adapters.py`: isolated `gama_trace` adapter (redirects trace path to bundle, never production) +
  exact-number gate using `gama_verify_gate._nums()` (`local_exact_adapter`).
- `scripts/replay_audit.py` -> `results/replay_audit.json`:
  - deterministic replay: two independent runner executions produce identical tree hashes (`deterministic_replay=true`);
  - 3/3 controls pass: oracle numeric mutation rejected, event tamper rejected, mandate tamper rejected.
- `pilot/heldout_tasks.jsonl` + `pilot/heldout_manifest.json`: 8 held-out tasks frozen with sha256 `c03fa8f5bef2f032...` for future real-model baseline.


## Day 4 addition — stateful oracle audit

`python3 scripts/state_audit.py` -> `results/state_audit.json`:
- reset restores initial state: **ok**
- state oracle accepts correct transfer: **ok**
- state oracle rejects wrong transfer: **ok**
- replay from clean state deterministic: **ok**
- buggy pre-oracle reset detected: **ok** (5/5 controls)
- test suite: **16/16 OK**.

Protocol for real-model baseline: `docs/real_model_protocol.md`.
