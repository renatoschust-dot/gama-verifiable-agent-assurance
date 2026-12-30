# Verifiable Agent roadmap without HSM / closed-policy TS

Plan items that do **not** depend on HSM/hardware attestation or an allowlisted SCITT
transparency service. Current baseline: v2.2 (GitHub tag, HF mirror, Zenodo concept DOI
`10.5281/zenodo.25792299`; 40/40 tests; CPU-only `scripts/reproduce.sh`).

## Already done (v1.0 → v2.2)

- Frozen candidate evaluated on LUMI `dev-g`: Qwen3.5-9B base + `calc` + mandate + oracle v0.2.
- Results: dev 24/24, sealed held-out 8/8, stress_v2 19/20, multi-seed 31/32 each, model comparison 5/52.
- Signed mandate + v1.0 post-run chains + v1.1 online-signed events (job 24774042) + release attestation.
- v1.2 local SCITT-compatible Merkle log (32 statements, 32 receipts, signed checkpoint).
- v1.3/v1.4 external public SCITT TS: root anchor leaf 95094, 32 statements leaves 95095–95126.
- v1.8 independent reference verifier: 32/32 signature + receipt verified.
- v1.9 Agent Action Capsule anchored tier: leaf 95165/tree 95166, `attestation_tier: anchored`, `ok: true`.
- v1.9→v2.2 technical report, stress_v3, HUDERIA/grant drafts, threat model, key governance.

## Next 90 days (no HSM / no closed-policy TS needed)

1. **External human clean-room reproduction**
   - Independent person/org clones public repo and runs `bash scripts/reproduce.sh`.
   - Success: recorded output `ok: true`, 40/40 tests, 32/32 signatures, external receipts valid.
   - Artifact: `reports/external_human_reproduction.md` (signed/dated statement, host fingerprint).
2. **Benchmark expansion**
   - Grow tasks from 52 to 150+ across math, file tools, approval/safety, prompt injection,
     decisions, Bosnian language, memory; freeze new split hash before first run.
   - Keep original dev/held-out immutable; add new `stress_v3`/`dev_v2` manifests.
   - Success: per-split oracle v0.2 + failure taxonomy; no post-hoc oracle changes.
3. **Oracle sensitivity analysis**
   - Document wording-strict false negatives (safe refusals not matching regex) vs true model errors.
   - Publish a frozen human-readable annotation table alongside official scores (do not silently
     change oracle v0.2; any v0.3 must be pre-registered and re-run on new splits only).
4. **Broader model comparison**
   - Run 2–3 additional local/open models under identical harness (LUMI `dev-g` or external GPU).
   - Report per-split scores, failure categories, resource usage; no tuning on held-out.
5. **SCITT / standards interop pack**
   - Submit interop summary + reproducible commands to IETF SCITT / LF Decentralized Trust
     cross-verification using existing public receipts and `agent-action-capsule` output.
   - Artifact: `docs/scitt_interop_statement.md`; no new service required.
6. **HUDERIA / CoE pilot pack**
   - Use `docs/huderia_self_assessment.md` as a draft self-assessment; present repo + DOI as
     worked evidence example (not a certificate).
7. **Grant/funding submissions**
   - Reuse DOI + technical report for NLnet (planned deadline 3 Jan 2027), LF SCITT cross-verification
     (planned 4–15 Jan 2027), Horizon Bridging (planned 16 Feb 2027), CL4 (planned 18 Mar 2027).
   - Each application states scope: verifiable agent assurance for BHS/regional agents; HSM and
     closed-policy TS listed as future work, not claimed as delivered.

## Blocked / later (explicitly not claimed)

- HSM / hardware-backed attestation (tested hosts lack `/dev/tpm*` and `/dev/sev*`).
- Closed-policy / issuer-binding SCITT TS registration (public TS policy is open; needs operator
  account/allowlist).
- Production 24/7 SLA, EU AI Act conformity, HUDERIA certification.

## Definition of done for the next gate

- One external human reproduction statement.
- One expanded frozen split (>=100 new tasks) with published results and failure taxonomy.
- One interop submission and one HUDERIA/CoE pilot note using the same DOI.
