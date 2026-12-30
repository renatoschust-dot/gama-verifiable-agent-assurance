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
Held-out 8 tasks still sealed. All LUMI runs: dev-g, 1×MI250X, `--cpus-per-task=4`, account 465003886.

### `calc` tool + dev rerun (2026-12-30)
Job 24771016 (`dev-g`, 1×MI250X, 4 CPUs, account 465003886) after adding AST-limited `calc`:
Qwen3.5-9B base + calc **24/24 = 100 %** and AgentMujo v2d + calc **24/24 = 100 %** under oracle v0.2
(v0.1: 22/24 and 20/24). Raw `results/lumi_toolloop_base_calc.json`, `results/lumi_toolloop_agentmujo_v2d_calc.json`.
Held-out 8 tasks remain sealed.

### Held-out LUMI GPU result (job 24771602, 2026-12-30)

Sealed 8 tasks (manifest c03fa8f5...), dev-g, 1×MI250X, 4 CPUs, account 465003886:
Qwen3.5-9B base + calc **8/8 = 100 %** under oracle v0.2 (v0.1: 7/8);
AgentMujo v2d + calc **4/8 = 50 %** (v0.1: 4/8).
Decision: final candidate = base + calc + oracle v0.2; v2d rejected on held-out.
Raw `results/lumi_toolloop_*_calc_heldout.json`, report `reports/heldout_lumi.md`, rescore `results/heldout_v02.json`.

### Signed LUMI evidence bundle + v1.0 candidate (2026-12-30)

- `results/lumi_evidence/`: **32 signed runs** (24 dev + 8 sealed held-out) from LUMI `dev-g`
  jobs 24771016 and 24771602; mandate `mand_lumi_final_20261230` (allowed `calc`), 32 hash-linked
  Ed25519 evidence chains, per-run `run_record`, validator + signatures.
- `python3 scripts/validate_bundle.py --json` → `ok: true`, `lumi: {ok: true, n_runs: 32, sig_ok: 32}`.
- `python3 -m unittest discover -s tests -v` → **25/25 OK** (incl. LUMI bundle tamper/signature tests + oracle v0.2 tests).
- Release gate: `reports/release_gate_v1.0.md`; manifest hashes: `release_manifest.json`;
  pre-publication audit: `reports/prepublication_audit.json` (`ok: true`).
- Sanitized staging tree: `dist/gama-assurance-v1.0-candidate/` (145 files, no private keys);
  build with `python3 scripts/make_release_staging.py`, audit with `python3 scripts/audit_release.py`.
- Release signing key: public `keys/release_ed25519.pub.pem`, private held outside repo (0600);
  offline test key `pilot/keys/test_issuer_ed25519.pem` is excluded from staging.
- Status: **v1.0 candidate (local, unpublished)** — publication requires explicit owner command.
- Provenance caveat: evidence event signing is **post-run reconstruction** from saved LUMI raw JSON
  (raw sha256 + SLURM job id in event meta), not online signing during the GPU job.
- Model card: `docs/model_card_candidate.md`; open owner decisions: `docs/publication_checklist.md`.
- Independent reproduction: `docs/independent_reproduction.md`; CPU-only one-command check `bash scripts/reproduce.sh` (no GPU/private key).
- Clean-machine checks: `reports/independent_reproduction.md` (oracle + linux3; fixed self-contained adapters fallback; tag `v1.0-candidate.1`).
- LUMI GPU replication: `reports/replication_lumi.md` (jobs 24773462 dev 24/24 and 24773630 held-out 8/8; raw outputs identical to original; tag `v1.0-candidate.2`).
- **v1.1 online signing:** `reports/online_signing_v11.md` — job 24774042, 142 events signed **during** the LUMI GPU job with ephemeral job key + release-key attestation; dev 24/24, held-out 8/8. Validator now checks `lumi_online`.
- **v1.2 SCITT-compatible local transparency log:** `reports/scitt_transparency_v12.md` — 32 signed statements, 32 signed Merkle inclusion receipts, signed checkpoint, tree size 32, root `8dfaa318…5f3603`; validator checks `scitt`.
- **v1.3 external public SCITT TS anchor:** `reports/external_scitt_anchor_v13.md` — local log root registered at public `witness.agentactioncapsule.org` (`leaf_index 95094`, `tree_size 95095`, external root `9e602079…a0d9`); offline CT inclusion, STH signature and COSE Receipt verification all ok; validator checks `external_ts`. Public open policy: receipt attests inclusion, not issuer identity.
- **v1.4 per-statement external registration:** all 32 COSE_Sign1 statements registered at leaves **95095–95126** (tree size 95127); offline statement signatures, entry hashes, receipts and inclusion proofs verified **32/32**.
