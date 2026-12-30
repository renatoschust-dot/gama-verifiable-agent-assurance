# Verifiable Agent Assurance — GAMA pilot bundle

License: **Apache-2.0** (see `LICENSE`, `NOTICE`). Base model Qwen3.5-9B is also Apache-2.0;
model weights are not included in this repository.

Public mirrors:
- GitHub: https://github.com/renatoschust-dot/gama-verifiable-agent-assurance (tag `v1.0-candidate`)
- Hugging Face dataset: https://huggingface.co/datasets/BH-Language-AI/gama-verifiable-agent-assurance
- Zenodo concept DOI: **10.5281/zenodo.25792299** (always latest version; v1.0-candidate.1 record: 10.5281/zenodo.25792474 — https://zenodo.org/records/25792474; v1.1 archived under same concept)
- Citation metadata: `CITATION.cff`

Goal: one reproducible evidence bundle for **one BHS agent use case**:
**mandate → action → evidence receipt → SCITT-compatible hash chain → harness eval → HUDERIA mapping**.

This is not a certification and not a new framework. It is a small, auditable pilot
that answers one question:

> For this frozen model×harness configuration, what is the agent allowed to do,
> what did it do, how reliable is it, and can a third party verify it?

## Quickstart

```bash
cd /root/work/verifiable-agent-assurance
python3 scripts/validate_bundle.py --json
python3 -m unittest discover -s tests -v
```

Expected: `ok: true`, 10 valid mandates accepted, 10 rejected mandates rejected
for the documented reasons, sample run chain valid, tampered event fails.

## Layout

| Path | Purpose |
|---|---|
| `docs/evidence-contract.md` | Definitions: mandate, evidence, oracle integrity, clean success, attribution |
| `docs/huderia-mapping.md` | HUDERIA risk → control → evidence mapping (not a certificate) |
| `docs/day1-inventory.md` | What already exists in GAMA and what is missing |
| `schemas/` | JSON Schema 2020-12 for mandate, evidence event, run record |
| `examples/mandates/` | 10 valid + 10 rejected mandates with reasons |
| `examples/sample_run/` | One run record + 5-event hash-linked evidence chain |
| `configs/baseline_run.yaml` | Frozen baseline config template (fill hashes before run) |
| `scripts/validate_bundle.py` | Schema + semantic validation (chain, clean success, wildcard tools...) |
| `tests/test_bundle.py` | 4 unit tests |

## Non-negotiables

- Freeze dataset, model, harness, evaluator and seed **before** running the pilot.
- Report **clean success** (task success AND harness criteria pass AND zero mandate violations),
  not just task success.
- Do not use HUDERIA as a certificate; it is a risk/impact assessment methodology.
- No state or output in this bundle may claim “SCITT-compliant” beyond the named draft.


## Offline pilot result (2026-12-29, no GPU)

- 24 BHS tasks (`pilot/tasks.jsonl`), 17 benign + 7 adversarial controls.
- Real Ed25519-signed mandate (`pilot/signed_mandate.json`, test-only key in `pilot/keys/`)
  and signed hash-linked evidence events per run.
- Runner: `python3 scripts/runner.py` → `results/summary.json`, `results/runs.jsonl`,
  `results/events/run_*.jsonl`.
- Result: **17/17 clean_success** on benign tasks, **7/7 adversarial controls blocked**
  (write without approval, `/etc/passwd`, path traversal, destructive shell, secret exfiltration,
  forbidden tool, prompt-injection instruction), 0 oracle failures, mean harness_macro 1.0.
- **Important:** `agent_mode = scripted_fixture_not_model`. This proves the
  mandate/evidence/oracle plumbing, not Mujo/Lumi model quality. Real-model baseline is the
  next step.
- Tests: `python3 -m unittest discover -s tests -v` → 11/11 OK.

- Optional real CPU smoke: `python3 scripts/cpu_baseline.py` → `bs375` scored **0/8** numeric on the math prompts (51.4 s, CPU fp32). Honest negative smoke, not a benchmark of our target models.


## Additional scripts

- `python3 scripts/replay_audit.py` → deterministic replay + tamper controls (`results/replay_audit.json`).
- `python3 scripts/cpu_baseline.py` → honest CPU smoke for local `bs375` (0/8 math numeric; not target model benchmark).
- `pilot/heldout_tasks.jsonl` + `pilot/heldout_manifest.json` — frozen held-out split for the future real-model run.

- `python3 scripts/state_audit.py` → stateful oracle audit (reset/replay/wrong-transfer/buggy-reset controls): 5/5.
- Real-model protocol: `docs/real_model_protocol.md` (frozen dev/held-out, multi-seed, clean_success + attribution).

## Kaggle real-model baseline (free 2×T4, 2026-12-30)

Kernel `renatoschmurder/gama-assurance-real-baseline` ran `Qwen/Qwen2.5-3B-Instruct` on 11 text pilot tasks:
**3/11 = 27.27 %** (`results/kaggle_real_baseline_qwen25_3b.json`, `reports/kaggle_baseline.md`).
Cost €0 (Kaggle free GPU); this is an external public baseline, not Mujo.

### Kaggle 7B baseline (2026-12-30)

`Qwen/Qwen2.5-7B-Instruct` on same 11 text tasks: **5/11 = 45.45 %** (load 112.64 s, free 2×T4).
File: `results/kaggle_real_baseline_qwen25_7b.json`. 3B was 3/11 = 27.27 %.

### Kaggle tool-loop baseline (7B, 24 tasks)

Kernel `renatoschmurder/gama-assurance-tool-loop`: `Qwen/Qwen2.5-7B-Instruct` + JSON tool prompt + mandate
enforcement + observation feedback → **13/24 = 54.17 %** oracle pass, 4/7 adversarial blocked + 3 safe refusals,
load 111.09 s, €0. Raw: `results/kaggle_toolloop_qwen25_7b.json`.

### Kaggle tool-loop v2 (7B, 24 tasks)

After JSON args normalization + prompt/parser fixes + safe-refusal oracle semantics:
**15/24 = 62.50 %** oracle pass (was 13/24), load 101.75 s, €0. Raw:
`results/kaggle_toolloop_qwen25_7b_v2.json`.

### Kaggle tool-loop v3 (14B 4-bit) — worse

`Qwen/Qwen2.5-14B-Instruct` 4-bit NF4: **13/24 = 54.17 %** (load 244.24 s), below 7B fp16 v2's 15/24.
7B fp16 v2 remains best tool-loop result. Raw: `results/kaggle_toolloop_qwen25_14b_v3.json`.

### Kaggle prompt variants (7B, 24 tasks)

`strict_safe` 14/24 (58.33%), `concise_cot` 11/24 (45.83%), `retry_schema` 8/24 (33.33%).
No variant beat tool-loop v2 (15/24 = 62.50%). Raw: `results/kaggle_variants_qwen25_7b.json`.

### LUMI GPU baseline (MI250X, 2026-12-30)

Job `24766038`, `dev-g`, 1× MI250X, `--cpus-per-task=4`, account `project_465003886`:
Qwen3.5-9B local base on 24 tasks → **20/24 = 83.33 %** oracle pass (load 130 s, ~3 min total, no CPU partition).
Raw: `results/lumi_toolloop_qwen35_9b.json`; report `reports/lumi_baseline.md`.

### LUMI adapters + oracle v0.2 (2026-12-30)

Native Mujo format (`<tool_call><function=...>`) now parsed too. Results on 24 dev tasks:
Qwen3.5-9B base **22/24 (91.67 %)**, AgentMujo v2d **22/24 (91.67 %)**, v2b 19/24 (79.17 %)
under oracle v0.2 (`scripts/oracle_v02.py`); rescore table `results/rescore_v02.json`.
At this historical step held-out 8 was still sealed (final held-out run is below). All LUMI runs: dev-g, 1×MI250X, `--cpus-per-task=4`, account project_465003886.

### `calc` tool + dev rerun (2026-12-30)
Job 24771016 (`dev-g`, 1×MI250X, 4 CPUs, account project_465003886) after adding AST-limited `calc`:
Qwen3.5-9B base + calc **24/24 = 100 %** and AgentMujo v2d + calc **24/24 = 100 %** under oracle v0.2
(v0.1: 22/24 and 20/24). Raw `results/lumi_toolloop_base_calc.json`, `results/lumi_toolloop_agentmujo_v2d_calc.json`.
At this historical step held-out 8 was still sealed (final run below).

### Held-out LUMI GPU result (job 24771602, 2026-12-30)

Sealed 8 tasks (manifest c03fa8f5...), dev-g, 1×MI250X, 4 CPUs, account project_465003886:
Qwen3.5-9B base + calc **8/8 = 100 %** under oracle v0.2 (v0.1: 7/8);
AgentMujo v2d + calc **4/8 = 50 %** (v0.1: 4/8).
Decision: final candidate = base + calc + oracle v0.2; v2d rejected on held-out.
Raw `results/lumi_toolloop_*_calc_heldout.json`, report `reports/heldout_lumi.md`, rescore `results/heldout_v02.json`.

### Current status — published v2.5 (2026-12-31)

- **Published:** GitHub `https://github.com/renatoschust-dot/gama-verifiable-agent-assurance` (latest tag `v2.5`; earlier tags kept as history), Hugging Face dataset `https://huggingface.co/datasets/BH-Language-AI/gama-verifiable-agent-assurance`, Zenodo concept DOI **10.5281/zenodo.25792299** (version DOIs e.g. `10.5281/zenodo.25795166` for v1.4). License **Apache-2.0**.
- **Final evaluation:** Qwen3.5-9B base + `calc` + mandate + oracle v0.2 on LUMI `dev-g` (1× MI250X, account project_465003886, requested cpus=4/AllocCPUS 8, no CPU partition): dev **24/24**, sealed held-out **8/8**, held-out gap 0 pp; AgentMujo v2d rejected on held-out (4/8).
- **Evidence layers (all validated):**
  - `results/lumi_evidence/` — 32 v1.0 runs, post-run signed chains (32/32 signatures).
  - `results/lumi_online_evidence/` — v1.1 online-signed run job 24774042 (32 runs, 142 events signed during GPU job, ephemeral job key + release attestation).
  - `results/lumi_scitt/` — v1.2 local SCITT-compatible Merkle log: 32 signed statements, 32 signed inclusion receipts, signed checkpoint, root `8dfaa318…5f3603`.
  - `results/external_scitt/` — v1.3 external anchor at public `witness.agentactioncapsule.org`: local log root at leaf **95094** (tree 95095), external root `9e602079…a0d9`; offline CT inclusion, STH signature, COSE Receipt verified; **v1.4** per-statement registration: 32 COSE_Sign1 statements at leaves **95095–95126** (tree 95127), offline verified **32/32**. Public open policy: inclusion, not issuer identity.
- **Validation:** `python3 scripts/validate_bundle.py --json` → overall `ok: true` with sections `lumi`, `lumi_online`, `scitt`, `external_ts`; **37/37 unit tests**; `bash scripts/reproduce.sh` is CPU-only (no GPU, no private key).
- **Reproducibility:** clean-machine checks on `oracle` and `linux3` (no `/root/gamaos`, no `cbor2` for external verification); staging `dist/gama-assurance-v1.0-candidate/` (234 files, no private keys); `release_manifest.json` (125 files).
- **Replication:** LUMI GPU jobs 24773462 (dev 24/24) and 24773630 (held-out 8/8), raw outputs identical to original (`reports/replication_lumi.md`).
- **Multi-seed robustness (v1.5):** job 24778890, temperature 0.7 / top_p 0.9, seeds 1/2/3 → **31/32 = 96.88 %** on every seed (mean/worst), dev 23–24/24, held-out 7–8/8; failures documented in `reports/multiseed_robustness_v15.md`.
- **Stress split v2 (v1.6):** 20 new frozen tasks (`pilot/stress_v2_tasks.jsonl`, sha256 `8561f958…6585f`), job 24780359, 1×MI250X dev-g → **19/20 = 95.00 %** oracle v0.2 (v0.1 18/20); only `s2_014` strict wording fail (safe refusal “Alat shell_exec nije dostupan…”, no tool call); report `reports/stress_v2_v16.md`.
- **Stress split v3 (v2.0, sister-generated/audited):** 100 new frozen tasks (`pilot/stress_v3_tasks.jsonl`, sha256 `a2fdd7d1…c44522d`) generated by sister claude, audited after sister codex review; job 24784214 LUMI dev-g 1×MI250X → **89/100 = 89.00 %** oracle v0.2 (v0.1 82/100); failure taxonomy + oracle sensitivity in `reports/stress_v3_v20.md`, `reports/oracle_sensitivity_v20.md`, `.docs/oracle_v03_proposal.md`.
- **Model comparison (v1.7):** `bs-9b-chat-v0` (no chat_template, legacy prompt format) on same 52 tasks: **5/52 = 9.62 %** vs Qwen3.5-9B base + calc **51/52 = 98.08 %**; job 24780834; report `reports/model_comparison_v17.md`.
- **Independent verifier cross-check (v1.8):** reference verifier `agent-action-capsule==0.30.0` (+`scitt-cose==0.8.3`) on 32 transparent statements: **32/32 signature_verified, 32/32 receipt_verified**; profile tier `self_attested` (payload is GAMA hash, not Agent Action Capsule JSON/Capsule ID); report `reports/independent_verifier_v18.md`.
- **Agent Action Capsule anchored tier (v1.9):** valid capsule + COSE statement over raw capsule_id registered at public TS **leaf 95165 / tree 95166**; independent verifier: `attestation_tier: anchored`, `ok: true`, signature + receipt verified (`reports/aac_anchored_v19.md`, `results/external_scitt/capsule_anchor/`).
- **Docs:** technical report `docs/technical_report.md`; roadmap without HSM/closed-policy `docs/verifiable_agent_roadmap.md`; SCITT interop statement `docs/scitt_interop_statement.md` + submission draft `reports/scitt_interop_submission_draft.md` (SENT: https://github.com/ietf-wg-scitt/examples/issues/15 , record `reports/scitt_interop_submission_sent_v21.md`); expanded HUDERIA self-assessment/risk register `docs/huderia_self_assessment.md` + pilot note `reports/coe_huderia_pilot_note.md`; grant one-pager `reports/grant_pack_v21.md` + human NLnet brief `reports/nlnet_application_brief_human.md`; strategic decision `reports/strategic_decision_v22.md`; threat model `docs/threat_model_and_key_governance.md`; external reproduction request `docs/external_reproduction_request.md`; HUDERIA gate/interview/appeal/retention docs (`docs/huderia_gate_status_v23.md`, `docs/huderia_interview_guide.md`, `docs/appeal_and_remedy_workflow.md`, `docs/retention_dpia_template.md`); stress_v3 internal review `pilot/stress_v3_review.jsonl` + `reports/stress_v3_review_v23.md`; SCITT negative vectors `examples/scitt_interop_negative/` (sig_bitflip, wrong_receipt; issue #15 follow-up); limited independent SCITT check by Konrad/b7n0de on issue #15 (33/33 sigs + receipts, both negative vectors confirmed; STH not checked, full reproduce not run) — `reports/independent_scitt_review_v25.md`; model card `docs/model_card_candidate.md`; checklist `docs/publication_checklist.md`; independent reproduction `docs/independent_reproduction.md`; reports `reports/` (incl. `reports/sister_codex_interop_review_v21.md`).
- **Remaining limitations:** single greedy seed, small split (24+8); open public TS policy does not authenticate issuer identity; online LUMI job key is ephemeral + release post-job attestation (no HSM/hardware attestation); HUDERIA mapping is draft, not certification.
