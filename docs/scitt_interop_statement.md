# SCITT / verifiable-agent interop statement (v1.9.1 artifacts)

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
