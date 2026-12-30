# v1.3 — external public SCITT Transparency Service anchor (2026-12-30)

The local SCITT log root (`8dfaa3183b72d1550572b2fde7bd70fddc577c12e89540a9cd2eff48805f3603`)
was registered on the public **Agent Action Capsule** transparency service:

- Service: `https://witness.agentactioncapsule.org` (`POST /register`, public open registration policy)
- Registered digest (`capsule_id`): `8dfaa3183b72d1550572b2fde7bd70fddc577c12e89540a9cd2eff48805f3603`
- Entry hash (legacy = sha256 of 32 raw digest bytes): `6d823dc5167b84eefb79632f5b18a0632cf2d8023c5f610614e53ccc42a913b2`
- Leaf index: **95094**, tree size at receipt: **95095**
- External log root: `9e6020791351dc0531f0ed18d1f5e291928541267211a0773e318393a2fda0d9`
- External log key id: `19a9ab3e02fad55c` (`/anchor/log-pubkey`), STH timestamp `2026-12-30T13:28:52.294660+00:00`
- Offline verification (`results/external_scitt/verification.json`, `scripts/verify_external_scitt.py`):
  - RFC 9162 CT inclusion proof: **ok**
  - STH Ed25519 signature over canonical `{root_hash, timestamp, tree_size}`: **ok**
  - COSE Receipt (RFC 9942, CBOR tag 18, alg -19, vds 395=1) signature verified offline with log key: **ok**
- Evidence artifacts: `results/external_scitt/{registration,inclusion,sth,log_pubkey,registration_policy,verification}.json`
- `validate_bundle.py` now checks `external_ts: {ok: true, inclusion_proof_ok: true, sth_signature_ok: true, cose_receipt_ok: true}`
  and ties `capsule_id` to the local SCITT `root_hash` (`lumi_scitt.summary.external_ts_registered: true`).

**Clean-machine fix (v1.3.1):** external TS verification uses `scripts/cbor_min.py` minimal CBOR decoder/encoder
when `cbor2` is not installed; clean clone on `linux3` (no `cbor2`) now passes validator, 37/37 tests and `reproduce.sh`.

**Honest scope:** the public instance runs an open registration policy; the receipt attests
temporal inclusion of our local log root digest, **not** issuer identity or conformance
certification. It is a real external SCITT TS registration, but not a guarantee of our statements'
issuer binding.


## v1.4 — per-statement external registration (32 COSE_Sign1 statements)

All 32 GAMA statements were registered individually on the public TS via
`POST /transparency/register-statement` (script `scripts/register_scitt_statements.py`):

- COSE_Sign1 Ed25519 statements built over `sha256(canonical(statement))` with payload-hash-alg `-16`;
  CWT `iss = gama:verifiable-agent-assurance`, `sub = <run_id>`; signed by release key.
- External leaves **95095–95126** (32 records), tree size **95127**, `entry_hash_scheme = sig_structure`.
- Offline verification (`results/external_scitt/statements_verification.json`,
  `scripts/verify_external_statements.py`): **32/32 passed**:
  - statement COSE signature verified with release public key;
  - payload digest / statement hash match local `lumi_scitt/statements.jsonl`;
  - `entry_hash == sha256(Sig_structure)`;
  - COSE Receipt header (alg -19, vds 395=1, log kid), RFC 9162 inclusion proof and receipt signature verified.
- `validate_external_scitt` now reports `statements_ok: true`, `n_statements_verified: 32`.
- Scope caveat: public TS open registration policy; receipts attest inclusion, not issuer identity.
