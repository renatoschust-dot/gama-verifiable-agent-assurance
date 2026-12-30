# CoE / HUDERIA pilot note (draft; NOT SENT)

**Subject:** Worked evidence bundle for verifiable agent assurance and HUDERIA-oriented self-assessment

We offer a small, auditable pilot for HUDERIA-style discussion (human rights, democracy, rule of law),
not a certification:

- Frozen agent candidate: Qwen3.5-9B base + AST-limited `calc` + signed mandate + deterministic oracle v0.2.
- Results: dev 24/24, sealed held-out 8/8, stress_v2 19/20, stress_v3 89/100 (failure taxonomy published),
  multi-seed 31/32 each, model comparison 5/52 vs 51/52.
- Evidence: signed mandate → hash-linked events (online-signed in LUMI GPU job) → local SCITT-compatible
  Merkle log → external public SCITT TS anchor (root leaf 95094, 32 statements leaves 95095–95126) →
  Agent Action Capsule anchored tier (leaf 95165) → independent reference verifier (32/32 signature+receipt).
- CPU-only reproduction (no GPU/private key): `bash scripts/reproduce.sh`; 40/40 tests; public GDPR-friendly
  evidence (no personal data; digests/public receipts).
- Draft self-assessment with rights/stakeholder gaps, risk register, remedies, lifecycle controls:
  `docs/huderia_self_assessment.md`; technical report: `docs/technical_report.md`.
- DOI: concept 10.5281/zenodo.25792299; GitHub https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.

**Explicitly not claimed:** HUDERIA certification, EU AI Act conformity, production readiness,
HSM attestation, closed-policy issuer-authenticated TS. We seek methodological feedback and pilot
partners for stakeholder engagement/remedy design.
