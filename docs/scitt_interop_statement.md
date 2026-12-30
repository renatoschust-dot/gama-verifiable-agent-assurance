# SCITT / verifiable-agent interop statement (v2.2 artifacts)

This page describes what is checkable in the public bundle; it is **not** a SCITT conformance
certificate and not an external audit report.

## Implemented and verifiable offline

- Mandate schema + semantic validation, Ed25519 hash-linked evidence events (`schemas/`,
  `results/lumi_evidence/`, `results/lumi_online_evidence/`).
- Online signing during LUMI GPU job 24774042: 32 runs, 142 events signed with per-job key
  (`job_key_fp 33ae0dc8…4cf756e`), release-key attestation over job key + hashes.
- Local SCITT-compatible Merkle log: RFC 9162-style leaf/node hashing, 32 release-signed statements,
  signed checkpoint, 32 signed inclusion receipts (`results/lumi_scitt/`).
- External public TS (`witness.agentactioncapsule.org`, RFC 9943/9942-shaped COSE receipts):
  - root anchor: leaf 95094, tree 95095;
  - 32 statements: leaves 95095–95126, tree 95127 (`sig_structure` scheme);
  - offline RFC 9162 inclusion, STH Ed25519 signature, COSE Receipt verification.
- Agent Action Capsule profile anchored tier (draft-mih-scitt-agent-action-capsule-05):
  - valid capsule `bc13cabe…bcfd`; statement over raw capsule_id, content type
    `application/agent-action-capsule-id`;
  - external registration leaf 95165/tree 95166; independent `agent-action-capsule==0.30.0`
    returns `attestation_tier: anchored`, `ok: true`, signature+receipt verified.
- Independent reference verifier cross-check on 32 transparent statements: 32/32
  `signature_verified`, 32/32 `receipt_verified`.

## Reproduce

```bash
git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git
cd gama-verifiable-agent-assurance
bash scripts/reproduce.sh
```

CPU-only, no GPU, no private key, no network for verification. Outputs validator `ok: true` with
sections `lumi`, `lumi_online`, `scitt`, `external_ts`, `aac_anchor`; **40/40 tests**.

## Open questions / limits

- Public test TS uses an open registration policy: receipts attest inclusion, not issuer identity.
- No SCITT conformance certificate; no external audit yet.
- HSM/hardware attestation not included.
- Independent human reproduction statement still to be collected.


## Entry-hash rule (`sig_structure`) and negative vectors (v2.4)

The public TS registration policy (`results/external_scitt/registration_policy.json`,
`receipts.entry.sig_structure`) defines the entry hash as:

```
entry = SHA-256( CBOR(["Signature1", protected_header_bytes, b"", payload]) )
```

using RFC 9052 §4.4 `Sig_structure` built from the Signed Statement's protected header and embedded
payload. The issuer signature is **not** included, and unprotected headers (including attached receipts
in header 394) are not part of `Sig_structure`. That is why hashing the raw statement bytes or a form
with an empty unprotected header does not produce the registered `entry_hash` for our `sig_structure`
statements.

Negative vectors added (from issue #15 review):

- `examples/scitt_interop_negative/sig_bitflip.*` — one bit changed in the issuer signature:
  statement signature fails, receipt still verifies for the same entry (receipt does not bind issuer signature).
- `examples/scitt_interop_negative/wrong_receipt.*` — statement 1 with statement 2's receipt:
  statement signature verifies, receipt fails.
- `examples/scitt_interop_negative/expected.json` — separate checks from `scitt-cose==0.8.3`
  (`statement_signature_valid`, `receipt_valid_for_statement_entry`).


## Limited independent check (issue #15, v2.5)

Konrad (`b7n0de`) independently checked v2.1/v2.4 offline:
33/33 statement signatures and 33/33 receipts verified; both negative vectors
(`sig_bitflip`, `wrong_receipt`) reproduced from tag v2.4 and matched `expected.json`;
entry hash matched `sig_structure` rule. Permission given to link as a limited independent check:
- https://github.com/ietf-wg-scitt/examples/issues/15#issuecomment-8232056908
- https://github.com/ietf-wg-scitt/examples/issues/15#issuecomment-8237145951

Scope: STH was not checked and the full bundle/`reproduce.sh` was not reproduced by the reviewer.
Not a conformance certificate or full audit; see `reports/independent_scitt_review_v25.md`.
