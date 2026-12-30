# Technical case study / draft self-assessment — request for methodological feedback (NOT SENT)

**Status:** draft only; not sent. Treat as technical case study and request for feedback, not a HUDERIA
assessment, CoE submission, certification, or legal/compliance conclusion.

## Context and limits
- Bounded Qwen3.5-9B agent/harness pilot on synthetic BHS tasks; no production deployment, no personal
  data, no affected persons contacted, no stakeholder engagement yet.
- Public SCITT TS open-policy: inclusion/log authenticity, not authenticated issuer identity.
- No HSM/hardware attestation; online LUMI key ephemeral + release attestation.
- Results: dev 24/24, held-out 8/8, stress_v2 19/20, stress_v3 89/100; multi-seed 31/32; model comparison 5/52 vs 51/52.
- Internal assistant review of all 100 stress_v3 tasks (not independent human review): `reports/stress_v3_review_v23.md`.

## What the case study contains
Signed mandate → constrained tools → deterministic oracle → hash-linked evidence → local SCITT log →
external public SCITT receipts → independent verifier → Agent Action Capsule anchored tier.
Public artifacts: GitHub `renatoschust-dot/gama-verifiable-agent-assurance` (Apache-2.0), Zenodo concept
DOI `10.5281/zenodo.25792299`, CPU-only `bash scripts/reproduce.sh` (40/40 tests).

## HUDERIA-style mapping (draft)
| Stage | Present | Missing / next |
|---|---|---|
| Context analysis | system/use/exclusions; synthetic tasks | deployment context/accountable operator |
| Stakeholder engagement | none | BHS speakers/domain experts/affected groups (guide ready) |
| Risk/impact | technical risk register + failure taxonomy + internal task review | participant-driven rights/democracy/rule-of-law assessment |
| Mitigation | mandate, approval, sandbox, evidence, verifier, appeal/remedy draft, retention/DPIA template | executed remedies, DPIA, accessibility |
| Iterative review | versioned DOI/tag, pre-registered splits | external human reproduction + review |

## Questions for methodological feedback
1. Would this bounded bundle be useful as a technical case study for a future HUDERIA exercise, and what
   must change before stakeholder engagement?
2. How to present oracle false negatives and model errors without over/understating residual risk?
3. What minimum remedy/appeal and retention artefacts should exist before public-sector pilot?

Gate status: `docs/huderia_gate_status_v23.md` (external human reproduction + stakeholder talks still open).
Links: GitHub https://github.com/renatoschust-dot/gama-verifiable-agent-assurance · DOI https://doi.org/10.5281/zenodo.25792299
