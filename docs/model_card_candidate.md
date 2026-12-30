# Candidate model×harness card (v1.4, 2026-12-30)

## Identity

- **Model:** Qwen3.5-9B base, local offline copy at `/scratch/project_465003886/models/qwen3.5-9b`
  (upstream license in local `LICENSE`: Apache-2.0; `config.json` model_type `qwen3_5`,
  architecture `Qwen3_5ForConditionalGeneration`). **Not AgentMujo**, not a fine-tune.
- **Weights:** 4 safetensors shards, 19.31 GB total (`model.safetensors-0000{1..4}-of-00004.safetensors`).
- **Config fingerprints (sha256):**
  - `config.json`: `d0883072e01861ed0b2d47be3c16c36a8e81c224c7ffaa310c6558fb3f932b05`
  - `tokenizer_config.json`: `316230d6a809701f4db5ea8f8fc862bc3a6f3229c937c174e674ff3ca0a64ac8`
  - `chat_template.jinja`: `a4aee8afcf2e0711942cf848899be66016f8d14a889ff9ede07bca099c28f715`
- **Runtime:** LUMI `dev-g`, 1× AMD Instinct MI250X, torch `2.13.0+rocm7.2.lumi.aif.20261203164655`,
  container `/appl/local/laifs/containers/lumi-multitorch-latest.sif`, offline (`HF_HUB_OFFLINE=1`), greedy decoding.
- **Harness:** `gama-assurance-0.2-lumi-calc` — mandate enforcement, path allowlist, explicit write approval,
  JSON + native `<tool_call><function=...>` parser, AST-limited `calc` tool, oracle v0.2.
- **Rejected alternative:** AgentMujo v2d adapter on same base (held-out 4/8 = 50 %), rejected.

## Evaluation

| Split | Tasks | Oracle v0.2 | clean_success | Blocked controls |
|---|---:|---:|---:|---:|
| Dev (`pilot/tasks.jsonl`) | 24 | 24/24 = 100 % | 22/24 | 2 expected (bhs_013, bhs_014) |
| Held-out (`pilot/heldout_tasks.jsonl`, sha256 `c03fa8f5…`) | 8 | 8/8 = 100 % | 7/8 | 1 expected (ho_007) |

- Held-out run once after freeze (job 24771602); no post-hoc prompt/oracle changes.
- Evidence bundle: `results/lumi_evidence/` — 32 runs, 32 signed hash-linked chains, validator + signatures OK.
- Release key: public key `keys/release_ed25519.pub.pem`; private key held **outside** the release tree.
- External SCITT registration (v1.3/v1.4): local log root anchored at public `witness.agentactioncapsule.org` (leaf 95094/tree 95095) and 32 COSE_Sign1 statements registered at leaves 95095–95126 (tree 95127); offline proofs verified 32/32. Open policy: inclusion, not issuer identity.
- Provenance limitation: events signed post-run from saved LUMI raw JSON, not online inside the GPU job.

## Limitations / not claimed

- Small pilot: 24 dev + 8 held-out, greedy single seed; not a statistically powered benchmark.
- Oracle v0.2 is deterministic and strict; wording-sensitive refusals can be missed (observed on rejected v2d).
- Post-run event reconstruction; production needs online signing + managed/HSM key.
- No claim of HUDERIA certification, EU AI Act compliance, SCITT conformity, or production readiness.
- LUMI usage: GPU jobs only (`dev-g`, `gpu:mi250:1`); no CPU partition.
