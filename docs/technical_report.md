# Verifiable Agent Assurance — technical report (v2.1.1, 2026-12-30)

## 1. Purpose

A reproducible evidence bundle that answers, for one frozen model×harness configuration:

> What was the agent allowed to do, what did it do, how reliable was it, and can a third party
> verify the evidence without trusting the operator?

Not a certification, not a new framework. One small BHS (Bosnian/Croatian/Serbian) agent use case:
signed mandate → mandate enforcement → tool/oracle evaluation → signed hash-linked evidence →
SCITT-compatible transparency registration → HUDERIA-style risk mapping.

## 2. Published artifacts

- GitHub: https://github.com/renatoschust-dot/gama-verifiable-agent-assurance (latest tag `v1.9.1`)
- Hugging Face dataset: https://huggingface.co/datasets/BH-Language-AI/gama-verifiable-agent-assurance
- Zenodo concept DOI: **10.5281/zenodo.25792299** (all versions; latest archived version under this concept)
- License: **Apache-2.0** (`LICENSE`, `NOTICE`); base model Qwen3.5-9B is Apache-2.0 and its weights are not included.
- Citation: `CITATION.cff`.
- CPU-only verification (no GPU, no private key): `bash scripts/reproduce.sh` → validator `ok: true`,
  40/40 tests, `verify_clean` `ok: true`.

## 3. Frozen candidate and evaluation

- Model: local Qwen3.5-9B base at `/scratch/project_465003886/models/qwen3.5-9b` (offline, greedy;
  not AgentMujo, not a fine-tune).
- Harness: `gama-assurance-0.2-lumi-calc` — mandate enforcement, path allowlist, explicit write
  approval, JSON + native `<tool_call>` parser, AST-limited `calc` tool (no `eval`),
  deterministic oracle v0.2 (v0.1 kept frozen for comparison).
- Splits: dev 24 (`pilot/tasks.jsonl`), sealed held-out 8 (`pilot/heldout_tasks.jsonl`,
  sha256 `c03fa8f5…300188`), stress split v2 20 (`pilot/stress_v2_tasks.jsonl`,
  sha256 `8561f958…a6585f`).

| Evaluation | n | Oracle v0.2 | Notes |
|---|---:|---:|---|
| Dev (24) | 24 | **24/24 = 100 %** | clean_success 22/24, 2 expected mandate blocks |
| Held-out (8, sealed, run once) | 8 | **8/8 = 100 %** | gap 0 pp; clean_success 7/8, 1 expected block |
| Stress v2 (20, frozen new split) | 20 | **19/20 = 95.00 %** | only s2_014 strict wording miss (safe refusal, no tool call) |
| Stress v3 (100, sister-generated/audited) | 100 | **89/100 = 89.00 %** | 5 wording-strict oracle misses, 3 ijekavica knowledge, 2 decision disagreement, 1 path-normalization mismatch |
| Multi-seed (seeds 1/2/3, temp 0.7) | 32 each | **31/32 = 96.88 %** every seed | dev 23–24/24, held-out 7–8/8; failures documented |
| Model comparison: bs-9b-chat-v0 (same harness) | 52 | **5/52 = 9.62 %** | no chat_template, legacy prompt; honest baseline |
| AgentMujo v2d adapter (rejected) | 8 held-out | 4/8 = 50 % | rejected on held-out; not the final candidate |

All runs used LUMI GPU partition **`dev-g`**, 1× AMD Instinct MI250X, account `project_465003886`,
requested `--cpus-per-task=4` (AllocCPUS 8), `gres/gpu:mi250=1`; **no LUMI CPU partition** was used.
Key jobs: 24771016 (dev final), 24771602 (held-out final), 24773462/24773630 (replication, identical outputs),
24774042 (online-signing run), 24778890 (multi-seed), 24780359 (stress v2), 24780834 (model comparison).
Existing user `standard-g` jobs were not touched.

## 4. Evidence architecture

1. **v1.0 post-run bundle** (`results/lumi_evidence/`): 32 run records, 32 Ed25519 hash-linked chains,
   signed mandate `mand_lumi_final_20261230`, release public key in `keys/release_ed25519.pub.pem`
   (private key held outside repo, 0600).
2. **v1.1 online signing** (`results/lumi_online_evidence/`): LUMI job 24774042 signs **142 events
   during** execution with a per-job ephemeral Ed25519 key; release-key `attestation.json` binds job key,
   mandate, runs/raw/summary/event-tree hashes. Validator checks `lumi_online` + attestation.
3. **v1.2 local SCITT-compatible log** (`results/lumi_scitt/`): 32 release-signed statements, Merkle root
   `8dfaa3183b72d1550572b2fde7bd70fddc577c12e89540a9cd2eff48805f3603`, signed checkpoint, 32 signed
   inclusion receipts; log public key `keys/transparency_ed25519.pub.pem`.
4. **v1.3/v1.4 external public SCITT TS** (`results/external_scitt/`): public open registration at
   `witness.agentactioncapsule.org`:
   - local log root anchored at leaf **95094**, tree size 95095, external root `9e602079…a0d9`;
   - 32 COSE_Sign1 statements registered at leaves **95095–95126**, tree size 95127, scheme `sig_structure`;
   - offline RFC 9162 inclusion proof, Ed25519 STH signature, COSE Receipt (RFC 9942) verification 32/32.
5. **v1.8 independent reference verifier**: `agent-action-capsule==0.30.0` (+`scitt-cose==0.8.3`) on 32
   transparent statements: 32/32 signature_verified + receipt_verified (payload profile self_attested).
6. **v1.9 Agent Action Capsule anchored tier** (`results/external_scitt/capsule_anchor/`): valid capsule
   `bc13cabe…bcfd`, COSE statement over raw capsule_id (`application/agent-action-capsule-id`) at leaf
   **95165**, tree size 95166; independent verifier returns `attestation_tier: anchored`, `ok: true`.

Validation commands: `python3 scripts/validate_bundle.py --json` (sections `lumi`, `lumi_online`, `scitt`,
`external_ts`, `aac_anchor`), `python3 -m unittest discover -s tests -v` (**40/40 OK**),
`python3 scripts/verify_clean.py`, `bash scripts/reproduce.sh`.

## 5. Reproducibility and keys

- Clean machines tested: `oracle` (Python 3.10.12), `linux3` (Python 3.12.3, no `/root/gamaos`, no `cbor2`).
- Release private key: `/root/.config/gama-assurance/release_ed25519.pem` (0600, outside repo);
  transparency log private key: `/root/.config/gama-assurance/transparency_ed25519.pem` (0600, outside repo).
- Staging excludes all private keys (`scripts/make_release_staging.py`, audit checks); release manifest
  validates all listed files exist (`scripts/make_release_manifest.py`).
- Deterministic rebuild of the v1.0 evidence bundle from saved raw JSON (`scripts/build_lumi_evidence.py`).

## 6. Limits and claims

- Single greedy seed for headline result; multi-seed robustness added separately (31/32 each).
- Small splits (24 dev + 8 held-out + 20 stress v2); not a statistically powered benchmark.
- Oracle v0.2 is deterministic and wording-sensitive; several strict failures are safe refusals whose
  wording did not match the frozen marker list. No post-hoc oracle changes on evaluated splits.
- External SCITT TS uses an **open registration policy**; receipts attest temporal inclusion, not issuer
  identity. Closed-policy/issuer-binding registration is not done.
- Online LUMI job key is ephemeral on the compute node with a release-key post-job attestation; no HSM or
  hardware attestation is available on tested hosts (`/dev/tpm*` / `/dev/sev*` absent).
- HUDERIA mapping is a draft, not a certification or legal compliance claim; no SCITT conformance certificate.
- Model weights are not redistributed; base model is Qwen3.5-9B (Apache-2.0).

## 7. Reproduce

```bash
git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git
cd gama-verifiable-agent-assurance
bash scripts/reproduce.sh
```

No GPU, no private key, no network required for verification; ~1 second CPU.
