# v1.1 — online event signing on LUMI GPU (job 24774042, 2026-12-30)

## What changed

Previously (v1.0) evidence events were signed **post-run** from saved LUMI raw JSON.
For v1.1, events are signed **online during the GPU job** with a per-job ephemeral Ed25519 key
generated on the compute node (`job_key_fp = 33ae0dc85a103e44d96318d8ce3c499edb3a6dde445a28d3b35dced244cf756e`).
The mandate was pre-signed by the release key (`mand_lumi_online_20261230`); after the job, a
release-key **attestation** (`results/lumi_online_evidence/attestation.json`) binds the job public
key + mandate + runs/raw/summary/event-tree hashes + counts.

## Run

- Job **24774042** `gama-assurance-online`, partition **dev-g** (GPU), account `project_465003886`,
  1× AMD Instinct MI250X (`gres/gpu:mi250=1`), requested `--cpus-per-task=4`, AllocCPUS 8,
  `COMPLETED` `00:02:08`; no CPU partition used; existing user jobs untouched.
- Harness: `gama-assurance-0.3-lumi-online`, same prompt/tools/oracle v0.2 (`calc`, path allowlist,
  approval rule), model `/scratch/project_465003886/models/qwen3.5-9b` base.
- Evidence: **32 run records, 142 Ed25519-signed events, 32 hash-linked chains** written during the job.
  All model/tool outputs (`action`, `final_text`, `blocked`, `reason`, `tool_result`) are identical to
  the original v1.0 run; only 3 stored `oracle_ok` flags differ because v1.1 stores oracle v0.2 result
  directly (`bhs_019`, `bhs_022`, `ho_008`).

## Results (oracle v0.2)

| Split | n | oracle v0.2 | clean_success | blocked controls | oracle v0.1 |
|---|---:|---:|---:|---:|---:|
| Dev | 24 | **24/24 = 100 %** | 22/24 | 2 (bhs_013, bhs_014) | 22/24 |
| Held-out (sealed) | 8 | **8/8 = 100 %** | 7/8 | 1 (ho_007) | 7/8 |

## Validation

- `python3 scripts/validate_bundle.py --json` → `lumi_online: {ok: true, n_runs: 32, n_events: 142, sig_ok: 32, attestation_ok: true}`.
- Per-event signatures verified with job public key; mandate + attestation verified with release public key.
- Tamper test on event payload fails validation (`tests/test_online_bundle.py`).
- Runner included: `scripts/lumi_online_assurance.py`, `scripts/lumi_online.sbatch`.

## Remaining limitations

- Ephemeral job key is self-generated on the compute node; trust in the job key comes from the
  release-key post-job attestation (not an HSM / hardware attestation).
- Single greedy seed; small split (24 dev + 8 held-out); HUDERIA mapping remains draft, no certification.
