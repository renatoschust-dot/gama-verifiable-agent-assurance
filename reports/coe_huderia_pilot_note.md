# Technical case study / draft self-assessment — request for methodological feedback (NOT SENT)

**Status:** draft only; not sent. Please treat as a technical case study and request for feedback,
not as a HUDERIA assessment, CoE submission, certification, or legal/compliance conclusion.

## Context and limits (must stay prominent)

- Pilot scope: bounded Qwen3.5-9B agent/harness run on synthetic BHS tasks; no production deployment,
  no consequential decisions, no personal data processed, no affected persons contacted, no stakeholder
  engagement performed, no appeal/remedy workflow operated yet.
- Evidence proves auditability/reproducibility of a bounded run, not human-rights compliance.
- Public SCITT TS registration is open-policy: inclusion/log authenticity, not authenticated issuer identity.
- No HSM/hardware attestation. Online LUMI job key was ephemeral + post-job release attestation.
- Known gaps: stress_v3 89/100 (5 oracle wording false negatives, 3 BHS/ijekavica model errors,
  2 decision disagreements, 1 path-normalisation nuance); small splits; no external human reproduction yet.

## What this case study contains

- Signed mandate → constrained tools → deterministic oracle → hash-linked evidence → local SCITT log →
  external public SCITT receipts → independent verifier → Agent Action Capsule anchored tier.
- Results: dev 24/24, sealed held-out 8/8, stress_v2 19/20, stress_v3 89/100; multi-seed 31/32 each;
  model comparison 5/52 vs 51/52.
- Public artifacts: GitHub `renatoschust-dot/gama-verifiable-agent-assurance` (Apache-2.0),
  Zenodo concept DOI `10.5281/zenodo.25792299`, CPU-only `bash scripts/reproduce.sh` (40/40 tests).
- Draft HUDERIA-oriented self-assessment and risk register: `docs/huderia_self_assessment.md`;
  technical report: `docs/technical_report.md`.

## Mapping to HUDERIA-style stages (draft)

| HUDERIA stage | What we have | What is missing |
|---|---|---|
| Context analysis | system/use/exclusions documented; synthetic tasks | deployment context and accountable operator undefined |
| Stakeholder engagement | none | BHS speakers, domain experts, affected groups not consulted |
| Risk/impact assessment | technical risk register + failure taxonomy | human-rights/democracy/rule-of-law impact analysis by participants missing |
| Mitigation | mandate, approval, sandbox, allowlist, evidence, verifier, honest limits | remedies, retention/DPIA, accessibility, incident process |
| Iterative review | versioned releases, pre-registered splits | external review/reproduction and update governance not yet exercised |

## Questions for methodological feedback

1. Would this bounded technical evidence bundle be useful as a technical case study/input to a future
   HUDERIA exercise, and what would need to change methodologically before stakeholder engagement?
2. What is the right way to present oracle false negatives and model errors without overstating or
   hiding residual risk?
3. What minimum remedy/appeal and data-retention artefacts should exist before any public-sector pilot?

Links: GitHub https://github.com/renatoschust-dot/gama-verifiable-agent-assurance ·
DOI https://doi.org/10.5281/zenodo.25792299
