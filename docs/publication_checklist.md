# Publication checklist — v2.1.1 (updated 2026-12-30)

## Done (technical)

- [x] Frozen dev (24) + sealed held-out (8) with manifest sha256 `c03fa8f5…`; held-out run once.
- [x] Oracle v0.2 frozen; v0.1 unchanged; rescore tables + unit tests (incl. oracle_v02 tests).
- [x] Final candidate selected: Qwen3.5-9B base + `calc` + oracle v0.2; AgentMujo v2d rejected on held-out.
- [x] Signed evidence bundle: 32 runs, 32 Ed25519 hash-linked chains, `validate_bundle.py` OK, signatures 32/32.
- [x] Release signing key generated; public key in `keys/`, private key stored outside repo (`/root/.config/gama-assurance/`, 0600).
- [x] Staging script excludes all private keys / `PRIVATE KEY` material (`scripts/make_release_staging.py`).
- [x] Deterministic rebuild check of LUMI evidence bundle.
- [x] Model card with model/config hashes, harness, results, limitations (`docs/model_card_candidate.md`).
- [x] Provenance: raw JSON sha256 + SLURM job ids + sacct resource evidence (dev-g, gpu:mi250:1, AllocCPUS 8, no CPU partition).
- [x] HUDERIA draft mapping + explicit non-certification claim (`docs/huderia-mapping.md`).
- [x] Release gate + manifest (`reports/release_gate_v1.0.md`, `release_manifest.json`).
- [x] Sanitized staging tree rebuilt (`dist/gama-assurance-v1.0-candidate/`, no private keys).
- [x] Clean-copy check of staging: `validate_bundle.py` ok (all sections) + **37/37** unit tests pass.
- [x] Pre-publication audit ok (`reports/prepublication_audit.json`): validator, raw hashes, heldout manifest, release manifest, release key, staging hygiene.
- [x] CPU-only independent verification script `scripts/reproduce.sh` + `scripts/verify_clean.py` (no GPU/private key) and docs `docs/independent_reproduction.md`.

## Open before public release (owner decisions/actions)

- [x] License chosen: **Apache-2.0** for our bundle code/docs (`LICENSE`, `NOTICE`; base model also Apache-2.0).
- [x] Public target published: GitHub `renatoschust-dot/gama-verifiable-agent-assurance` (latest tag `v2.1.1`; earlier tags retained),
  HF dataset `BH-Language-AI/gama-verifiable-agent-assurance`,
  Zenodo concept DOI `10.5281/zenodo.25792299` (latest archived version DOI `10.5281/zenodo.25795166` for v1.4).
- [x] Independent clean-machine checks: `oracle` (commit 354ac40) and `linux3` (no `/root/gamaos`) → initial failure found in adapters; fixed with self-contained fallback; linux3 now 37/37 OK (`reports/independent_reproduction.md`, current `v1.4`; earlier milestone 25/25 at `v1.0-candidate.1`). External human third party still optional.
- [x] v1.1 online event signing inside the LUMI GPU job (ephemeral job key) + release-key attestation (`reports/online_signing_v11.md`, job 24774042).
- [ ] Production/HSM key or hardware attestation (current online key is ephemeral on compute node + post-job release attestation).
- [x] Local SCITT-compatible transparency log layer: 32 signed statements, 32 signed Merkle inclusion receipts, signed checkpoint, validator + tests (`reports/scitt_transparency_v12.md`).
- [x] External public SCITT TS anchor: `witness.agentactioncapsule.org` leaf 95094 / tree_size 95095; offline inclusion+STH+COSE receipt verification ok (`reports/external_scitt_anchor_v13.md`, `results/external_scitt/`).
- [x] Per-statement external registration: 32 COSE_Sign1 statements at leaves 95095–95126 (tree size 95127), offline verified 32/32.
- [ ] External TS issuer-binding / closed-policy registration (public TS policy is open; receipt does not attest issuer identity).
- [x] LUMI GPU replication (post-publication): jobs 24773462/24773630, raw outputs identical to original; dev 24/24, held-out 8/8 under oracle v0.2 (`reports/replication_lumi.md`).
- [x] Multi-seed robustness (seeds 1/2/3, temperature 0.7): **31/32 = 96.88 %** on every seed; dev 23–24/24, held-out 7–8/8 (`reports/multiseed_robustness_v15.md`, job 24778890).
- [x] Stress split v2 (20 new frozen tasks): 19/20 = 95.00 % oracle v0.2 (v0.1 18/20), one strict oracle wording fail documented (`reports/stress_v2_v16.md`).
- [x] Stress split v3 (100 new frozen tasks, sister claude generated + sister codex review): 89/100 = 89.00 % oracle v0.2; oracle sensitivity analysis and v0.3 proposal documented (`reports/stress_v3_v20.md`, `reports/oracle_sensitivity_v20.md`, `docs/oracle_v03_proposal.md`).
- [x] Broader model comparison: `bs-9b-chat-v0` 5/52 = 9.62 % vs Qwen3.5-9B base+calc 51/52 = 98.08 % on the same harness (no tuning; caveat: no chat_template).

## Reproduce checks locally

```bash
cd /root/work/verifiable-agent-assurance
python3 scripts/validate_bundle.py --json
python3 -m unittest discover -s tests -v
python3 scripts/audit_release.py
python3 scripts/make_release_staging.py
```
