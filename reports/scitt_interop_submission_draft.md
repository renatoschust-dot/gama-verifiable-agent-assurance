# SCITT interop submission draft (NOT SENT)

Status: ready for owner approval; no external issue/email was sent.

**Subject:** GAMA verifiable-agent assurance bundle — SCITT receipt and independent-verifier cross-check

We published a reproducible evidence bundle for a frozen Qwen3.5-9B agent/harness configuration:

- signed mandate + hash-linked evidence events + local RFC 9162-style Merkle transparency log;
- 32 release-signed statements + 32 local inclusion receipts;
- external COSE/SCITT receipt verification (RFC 9942/9943-shaped, RFC 9162 inclusion proofs);
- public TS anchor at `witness.agentactioncapsule.org`: root leaf **95094** / tree **95095**;
- 32 externally registered statements: leaves **95095–95126**, tree **95127**, `sig_structure` scheme;
- Agent Action Capsule anchored tier: leaf **95165** / tree **95166**, `attestation_tier: anchored`, `ok: true`;
- independent `agent-action-capsule==0.30.0` + `scitt-cose==0.8.3`: 32/32 signatures and receipts verified;
- CPU-only reproduction without GPU, private key or network:
  `git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git && cd gama-verifiable-agent-assurance && bash scripts/reproduce.sh`.

Not claimed: SCITT conformance certificate; issuer-authenticated/closed-policy registration (public TS
policy is open); HSM/hardware attestation; EU AI Act/HUDERIA certification.

**Questions for IETF SCITT / LF cross-verification:**
1. Are our external COSE statements, receipt attachment (unprotected header 394), `sig_structure`
   entry hashing and RFC 9162 inclusion/STH checks interoperable with your reference implementations?
2. Is the distinction between open-policy inclusion receipts and issuer-authenticated/closed-policy
   registration represented correctly?
3. What minimum additional artifact/test vector would you require for the bundle to count as a useful
   SCITT interop example rather than a SCITT-compatible pilot?

Links:
- GitHub: https://github.com/renatoschust-dot/gama-verifiable-agent-assurance (tag v2.0+)
- Zenodo concept DOI: 10.5281/zenodo.25792299
- Detailed artifacts: `docs/scitt_interop_statement.md`, `results/external_scitt/`, `reports/aac_anchored_v19.md`.
