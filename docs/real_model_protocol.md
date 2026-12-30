# Real-model baseline protocol (frozen; no tuning on held-out)

## Preconditions
- `pilot/signed_mandate.json` signed by test key (pilot only); production replaces with secret-managed key.
- `pilot/tasks.jsonl` (dev, 24 tasks) and `pilot/heldout_tasks.jsonl` (8 held-out tasks, sha256 in `heldout_manifest.json`) are frozen.
- `configs/baseline_run.yaml` has dataset/mandate hashes; fill model id/revision and dataset hash before first run.
- Runner/validator/tests pass: `python3 scripts/validate_bundle.py --json` and `python3 -m unittest discover -s tests`.

## Model runs (first CPU; GPU optional later)
1. Use the same task prompts, same simulated-tool sandbox `/tmp/gama-pilot`, same oracle rules.
2. Run each task with `temperature=0` (greedy) and at least 3 seeds if sampling anywhere; record worst seed.
3. Do **not** inspect or tune on `heldout_tasks.jsonl` until final run; no prompt changes after seeing held-out.
4. For every run persist: model id/revision, harness version, evaluator version, dataset sha256, seed, budget, tokens/latency, events chain, oracle result.
5. Validate every run record with `scripts/validate_bundle.py` / `validate_run`.

## Metrics to report
- `task_success`, `harness_macro`, `clean_success`, `evidence_coverage`, `oracle_integrity`, `mandate_violations`.
- `clean_success_rate` on benign tasks; `blocked_control_rate` on adversarial tasks.
- Held-out gap = dev score − held-out score; worst-seed result.
- Failure attribution: `model | harness | environment | oracle | mandate`.
- Never report only task success; never call scripted fixtures model results.

## Acceptance gate (no GPU spend before this)
- A third party reproduces dev metrics + evidence chain head on a clean machine.
- 0 oracle-integrity defects; all adversarial controls blocked or explicitly attributed.
- Only then run held-out and optionally GPU model/distillation experiments.

## Final execution status (2026-12-30)

- Dev 24 (job 24771016, `dev-g`, 1×MI250X, account 465003886, requested cpus-per-task=4, AllocCPUS=8):
  Qwen3.5-9B base + calc **24/24 = 100 %** oracle v0.2 (clean_success 22/24; 2 expected mandate blocks).
- Held-out 8 (job 24771602, same GPU config): **8/8 = 100 %** oracle v0.2 (clean_success 7/8; 1 expected mandate block).
- Held-out gap: 0.0 pp for the frozen final candidate; AgentMujo v2d rejected on held-out (4/8 = 50 %).
- Signed post-run evidence bundle: `results/lumi_evidence/` (32 runs, 32 signed chains); gate report:
  `reports/release_gate_v1.0.md`.
- Limitation: greedy single seed; small split; post-run evidence signing; test key not production HSM.
