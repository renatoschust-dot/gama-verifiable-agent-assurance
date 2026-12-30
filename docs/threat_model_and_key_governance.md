# Threat model and key governance (v2.2, draft)

## What the verifier proves
- Mandate was signed by release key and scopes tools/paths/approval.
- Each evidence event is signed and hash-linked; run record head matches last event.
- v1.1 online events were signed during the LUMI GPU job with an ephemeral job key; release-key
  attestation binds job key + hashes + counts afterwards.
- Local SCITT log statements/receipts verify with log public key; Merkle root is anchored at public TS
  (leaf 95094) and 32 statement receipts verify externally.
- Agent Action Capsule anchored statement verifies signature + receipt (`attestation_tier: anchored`).

## What it does NOT prove
- That the ephemeral LUMI job key was generated in a hardware enclave/HSM (no `/dev/tpm*`/`/dev/sev*`).
- Issuer identity under public open-policy TS registration (inclusion only).
- Absence of log equivocation/split-view beyond the published checkpoints/STH; no continuous monitoring.
- That the model/general BHS behavior is production-safe or statistically benchmarked (small splits).
- HUDERIA/legal compliance or stakeholder validation.

## Key governance (current and planned)
- Release private key: `/root/.config/gama-assurance/release_ed25519.pem` (0600, outside repo/tree).
- Transparency log key: `/root/.config/gama-assurance/transparency_ed25519.pem` (0600, outside repo).
- Public keys in `keys/release_ed25519.pub.pem`, `keys/transparency_ed25519.pub.pem`; release manifest
  validates all listed files exist; staging scan rejects private-key material.
- **Rotation plan (to implement before production):** publish new public key + signed rotation statement;
  retain old public keys for verification of old evidence; never reuse script/job keys; revocation list
  in repo; re-attest new releases; document operator identity.
- **Compromise response (plan):** revoke key, publish incident note with old/new affected release IDs,
  re-sign only new evidence (never rewrite old chains), verify existing receipts remain checkable.
- **Log monitoring (plan):** periodically fetch external TS STH, check consistency proofs, compare
  local root anchor; alert on mismatch. No 24/7 monitoring claimed today.
