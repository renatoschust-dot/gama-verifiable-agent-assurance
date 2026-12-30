# Agent Action Capsule profile — anchored tier (v1.9, 2026-12-30)

We closed the v1.8 `self_attested` payload-profile limitation by building a valid Agent Action
Capsule for the evidence bundle and registering a COSE_Sign1 statement over its **raw Capsule ID**
with content type `application/agent-action-capsule-id` at the public SCITT TS.

- Capsule: `results/external_scitt/capsule_anchor/capsule.json`
  - capsule_id: `bc13cabed36ed85a066352328950602fb66431cd2db469834120a097d292bcfd` (recomputed, Class-1 verify ok)
  - action_id: `gama-assurance-v11-lumi-job-24774042`; operator/developer `GAMA`; format 4/JCS;
    payload extension summarizes 32 runs, 142 online-signed events, oracle v0.2, dev 24/24, held-out 8/8,
    local SCITT root `8dfaa318…5f3603`.
- Statement: COSE_Sign1 Ed25519 over 32-byte raw capsule_id; protected content type
  `application/agent-action-capsule-id`, CWT iss/sub, kid `gama-release-ed25519`.
- Registered on `witness.agentactioncapsule.org` via `POST /transparency/register-statement`:
  **leaf_index 95165**, **tree_size 95166**, entry_hash
  `123003fd70e957ba13d33371848246b3a41fc9f6e043a33cb396f8a9991b0946`, scheme `sig_structure`.
- Transparent Statement (`transparent.cose`) with attached COSE Receipt.
- Independent verifier (`agent-action-capsule==0.30.0` + `scitt-cose==0.8.3`):
  `attestation_tier: "anchored"`, `ok: true`, `signature_verified: true`, `receipt_verified: true`,
  `authenticated_capsule_id == capsule_id`, `payload.ok: true`.
- Our validator (`validate_bundle.py --aac-anchor-dir` / `aac_anchor` section): capsule_id recompute,
  statement signature/payload/content-type, entry hash, receipt header/inclusion proof/signature,
  and stored independent verifier output all **ok: true**.
- `verify_clean.py`/`reproduce.sh` now also checks `aac_anchor_attestation_tier_anchored`.
- Scope caveat: public TS registration policy remains open (receipt attests inclusion, not issuer
  identity); the Capsule is a minimal bundle-level `fyi` capsule, not a full 32-capsule ledger.
