# GAMA Verifiable Agent Assurance — v1.0 candidate gate (2026-12-30)

## Decision

**Candidate frozen:** `qwen3.5-9b-base` + `calc` tool + mandate enforcement + **oracle v0.2** + signed evidence bundle.
Published (2026-12-30), Apache-2.0 licensed:
- GitHub: `https://github.com/renatoschust-dot/gama-verifiable-agent-assurance` (latest tag **`v1.9.2`**; earlier tags kept as history)
- Hugging Face dataset: `https://huggingface.co/datasets/BH-Language-AI/gama-verifiable-agent-assurance`
- Zenodo concept DOI: `10.5281/zenodo.25792299` (latest archived version DOI `10.5281/zenodo.25795166` for v1.4)

Sanitized staging artifact; no private keys published.

AgentMujo v2d adapter was **rejected** on sealed held-out (4/8 = 50 % vs base 8/8 = 100 %).

## Frozen evaluation results

| Split | Tasks | Oracle pass (v0.2) | clean_success | Blocked controls |
|---|---:|---:|---:|---:|
| Dev (used for harness/oracle iteration) | 24 | **24/24 = 100 %** | 22/24 | 2 (bhs_013, bhs_014) |
| Held-out (sealed until final run) | 8 | **8/8 = 100 %** | 7/8 | 1 (ho_007) |
| Held-out gap | — | **0.0 pp** | 3.0 pp | — |

- Model: `/scratch/project_465003886/models/qwen3.5-9b` (local base, offline, **not Mujo**).
- Harness: `gama-assurance-0.2-lumi-calc` (JSON + native tool-call parser, AST-limited `calc`, path allowlist, approval rule).
- Oracle: `scripts/oracle_v02.py` (frozen before held-out; v0.1 unchanged).
- Held-out manifest: `pilot/heldout_tasks.jsonl` sha256 `c03fa8f5bef2f03251755f181306ad1eba77a890436e79da3f800cf02e300188`.

## LUMI GPU evidence

| Batch | SLURM job | Partition | GPU | Requested CPUs | AllocCPUS | State | Elapsed |
|---|---|---|---|---|---:|---|---:|
| Dev 24 | 24771016 `gama-assurance-calc` | dev-g | gres/gpu:mi250=1 | 4 | 8 | COMPLETED | 00:06:42 |
| Held-out 8 | 24771602 `gama-assurance-heldout` | dev-g | gres/gpu:mi250=1 | 4 | 8 | COMPLETED | 00:01:56 |

Account `project_465003886`; no LUMI CPU partition used. Existing user job on `standard-g` untouched.

## Evidence bundle

`results/lumi_evidence/`:
- `signed_mandate.json` — Ed25519 release-key mandate (`mand_lumi_final_20261230`), scope includes `calc`, 12h validity; public key `keys/release_ed25519.pub.pem`, private key held outside repo (0600).
- `runs.jsonl` — 32 run records (24 dev + 8 held-out).
- `events/run_lumi_*.jsonl` — 32 signed hash-linked chains (`mandate_used → tool_call → observation/error → verification → receipt`).
- `summary.json`, `validation.json` — counts, provenance hashes, validator result.
- Validation: `python3 scripts/validate_bundle.py --json` → `ok: true`, `lumi: {ok: true, n_runs: 32, sig_ok: 32}`.
- Unit tests: `python3 -m unittest discover -s tests -v` → **37/37 OK** (LUMI, online signing, local SCITT, external TS statement/receipt verification + oracle v0.2 tests).

**Limitation:** event signatures are post-run reconstruction from saved LUMI raw JSON (provenance raw sha256 + job id recorded in event meta); they are not produced online during the GPU job. Raw sha256 values are in `summary.json` and event meta.

## Verification commands

```bash
cd /root/work/verifiable-agent-assurance
python3 scripts/validate_bundle.py --json
python3 -m unittest discover -s tests -v
python3 scripts/build_lumi_evidence.py   # rebuild from saved raw JSON (deterministic; needs issuer key env/path)
python3 scripts/audit_release.py         # pre-publication audit (validator, hashes, staging hygiene)
python3 scripts/make_release_staging.py  # sanitized dist/gama-assurance-v1.0-candidate (rebuilt from source)
```

Clean-copy check of staging already run: validator `ok: true` (32/32 signatures, online/attestation, local SCITT, external anchor + 32 external statements), **37/37 tests OK**.
Independent clean-machine check (`reports/independent_reproduction.md`): `oracle` passed; `linux3` without `/root/gamaos` exposed 2 adapter-test dependency errors, fixed with self-contained fallback; linux3 now 25/25 (at that milestone) and 37/37 on current v1.4.

## Known limitations

- Release private key is stored outside repo (`/root/.config/gama-assurance/release_ed25519.pem`, 0600) and excluded from staging; production still needs HSM/managed key. Offline test key `pilot/keys/test_issuer_ed25519.pem` is test-only and excluded from staging.
- Only 1 fixed seed (greedy); no multi-seed variance reported yet.
- Small split (24 dev / 8 held-out); not a statistically powered benchmark. Multi-seed v1.5 robustness: 31/32 on seeds 1/2/3 (temperature 0.7); see `reports/multiseed_robustness_v15.md`.
- Strict oracle v0.2 can undercount safe refusals worded differently (observed in rejected v2d on `ho_006`/`ho_008`); frozen result left unchanged, no post-hoc tuning.
- SCITT: local Merkle log + external public registration done (root anchor leaf 95094 + 32 statements leaves 95095–95126); external TS policy is open and does not authenticate issuer identity.
- HUDERIA mapping is a draft, not a certification or legal compliance claim.
