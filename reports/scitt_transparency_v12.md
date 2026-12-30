# v1.2 — SCITT-compatible transparency log layer (local, 2026-12-30)

**Important honesty note:** this is a **self-hosted local Merkle transparency log**
(`gama-ts-local-20261230`), not an external SCITT transparency-service registration.
`external_ts_registered = false` in v1.2; **update v1.3: root digest registered externally** — see `reports/external_scitt_anchor_v13.md`. It implements the SCITT-shaped parts we can run
offline today: signed statements, Merkle inclusion receipts, signed checkpoint, offline verifier.

## What was built

- `scripts/transparency_log.py` — RFC 9162-style Merkle primitives (`leaf_hash = sha256(0x00||data)`,
  `node_hash = sha256(0x01||left||right)`, inclusion proof build/verify).
- `scripts/register_scitt_bundle.py` — registers the 32 online-signed LUMI evidence chains:
  - **32 signed statements** (`results/lumi_scitt/statements.jsonl`), signed by the release key;
    each binds `run_id`, `task_id`, `evidence_chain_head`, `events_sha256`, `run_record_sha256`,
    `oracle_v02_ok`, `outcome`, model/harness/evaluator, mandate id, job `24774042`.
  - **Merkle tree** over the canonical signed statements; root
    `8dfaa3183b72d1550572b2fde7bd70fddc577c12e89540a9cd2eff48805f3603`, tree size 32.
  - **signed checkpoint** (`checkpoint.json`, log key `keys/transparency_ed25519.pub.pem`,
    private key held outside repo at `/root/.config/gama-assurance/transparency_ed25519.pem`).
  - **32 signed inclusion receipts** (`receipts.jsonl`) with leaf index, Merkle proof, checkpoint binding.
- `validate_bundle.py` now also validates `--scitt-dir` (`scitt: {ok: true, n_statements: 32,
  n_receipts: 32, tree_size: 32, root_hash: …, checkpoint_sig_ok: true, external_ts_registered: true}` (v1.2 originally false; v1.3+ external anchor registered).
- Tests: `tests/test_scitt_bundle.py` (valid bundle, checkpoint signature, tampered statement,
  tampered receipt); current total **37/37** tests including external TS verifier tests.
- `verify_clean.py` / `reproduce.sh` check statements + receipts + Merkle proofs + root.

## What is NOT claimed

- v1.2 was local only; v1.3/v1.4 add external public TS anchor and 32 per-statement registrations (still not a conformance certificate).
- Log is self-hosted; log key is software-held (not HSM); transparency service availability/SLA not claimed.
- External witness/registration remains a future step.
