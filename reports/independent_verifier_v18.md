# Independent reference-verifier cross-check (v1.8, 2026-12-30)

We cross-checked our 32 externally registered COSE_Sign1 statements with the independent
reference verifier **`agent-action-capsule==0.30.0`** (with `scitt-cose==0.8.3`), a separate
implementation from our own `validate_bundle.py`/`cbor_min.py`.

- Transparent statements built by attaching each public TS COSE Receipt in unprotected header 394:
  `results/external_scitt/transparent/<run_id>.cose` (32 files).
- Verification command:
  `agent-action-capsule verify --transparent <file>.cose --issuer-key keys/release_ed25519.pub.pem --log-key results/external_scitt/log_pubkey.pem --json`
- Result summary (`results/external_scitt/independent_aac_verification.json`):
  - **32/32 `signature_verified: true`**
  - **32/32 `receipt_present: true`, `receipt_verified: true`**
  - `attestation_tier: self_attested`, `ok: false` for profile payload check because our
    statements carry a GAMA evidence-hash payload (32-byte digest), not an Agent Action
    Capsule JSON / raw Capsule ID. The independent verifier confirms COSE signature + RFC 9162
    receipt inclusion substrate; it does not certify the payload profile (honest limitation).
- Our own validator continues to verify statements/entries/receipts 32/32 and the GAMA-specific
  statement payload binding (`scripts/verify_external_statements.py`).

No changes to statements, oracle, results or splits; this is an independent tool cross-check only.
