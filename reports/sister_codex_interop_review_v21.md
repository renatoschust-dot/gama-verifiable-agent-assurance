# Assurance Review Report — v2.0

## 1. External SCITT interop submission draft

**Subject:** GAMA verifiable-agent assurance bundle: SCITT receipt and independent-verifier cross-check

We implemented and published a reproducible evidence bundle for a frozen Qwen3.5-9B agent/harness configuration:

- Signed mandate, hash-linked evidence events, and a local Merkle transparency log using RFC 9162-style leaf/node hashing.
- 32 release-signed statements and local inclusion receipts.
- External COSE/SCITT receipt verification using RFC 9942/9943-shaped artifacts and RFC 9162 inclusion proofs.
- Public TS root anchor at `witness.agentactioncapsule.org`: leaf **95094**, tree size **95095**.
- 32 externally registered statements: leaves **95095–95126**, tree size **95127**, using the `sig_structure` entry-hash scheme.
- Agent Action Capsule anchored-tier statement over the raw capsule ID: leaf **95165**, tree size **95166**.
- Independent `agent-action-capsule==0.30.0` / `scitt-cose==0.8.3` verification: **32/32 signatures and 32/32 receipts verified**. The separate AAC capsule anchor reports `attestation_tier: anchored`, `ok: true`.

Reproduction requires no GPU, private key, or network:

```bash
git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git
cd gama-verifiable-agent-assurance
bash scripts/reproduce.sh
```

Targeted checks:

```bash
python3 scripts/validate_bundle.py --json
python3 scripts/verify_clean.py
python3 -m unittest discover -s tests -v
```

The bundle is evidence of working implementations and cross-verifiable artifacts, not a SCITT conformance certificate. The public TS uses an open registration policy: receipts establish inclusion and log authenticity, but do not by themselves establish issuer identity. The online job key is ephemeral and release-attested after the job; no HSM or hardware attestation is claimed.

**Questions for IETF SCITT / LF cross-verification:**

1. Are the external COSE statements, receipt attachment, `sig_structure` entry hashing, and RFC 9162 inclusion/STH checks interoperable with your reference implementations, or should any profile/field handling change?
2. Is the distinction between an open-policy inclusion receipt and issuer-authenticated/closed-policy registration represented correctly for SCITT interoperability claims?
3. What minimum additional artifact or test vector would you require before describing the bundle as a useful SCITT interop example rather than only a SCITT-compatible pilot?

## 2. Feedback on `docs/huderia_self_assessment.md`

The document is appropriately labelled a draft and explicitly avoids certification, EU AI Act, and GDPR claims. Its strongest elements are mandate scope, human approval, traceability, deterministic evaluation, privacy constraints, auditability, and the explicit statement that no affected-person engagement has occurred.

### Missing HUDERIA-style areas and risks

- **System context and affected stakeholders:** deployment setting, operator/user roles, bystanders, downstream recipients, and affected groups are not defined.
- **Human rights impacts:** dignity, autonomy, non-discrimination/equality, freedom of expression/information, privacy, and security are not assessed separately.
- **Democracy and rule of law:** due process, transparency of decision criteria, reviewability, power asymmetry, democratic accountability, and potential chilling effects are missing.
- **Accessibility and inclusion:** language coverage, disability access, literacy, and the risk of disadvantaging BCS-language users need assessment.
- **Data lifecycle:** collection, retention, deletion, secondary use, logging exposure, and cross-border/third-party processing are not specified.
- **Threat model and misuse:** prompt injection, malicious operators, compromised signing keys, log equivocation, replay, insider misuse, and denial of service need explicit treatment.
- **Lifecycle governance:** change control, model/harness updates, oracle changes, revalidation triggers, decommissioning, and version sunset are absent.
- **Remedies and incident response:** complaint channels, human appeal, correction/deletion, incident notification, escalation ownership, and remediation time targets are not defined.
- **Environmental/resource impacts:** LUMI GPU use, reproducibility cost, and proportionality of compute are not discussed.
- **Evidence quality risks:** stress_v3 is useful but reports **89/100**, including wording-sensitive oracle misses, model errors, decision ambiguity, and a path-normalization mismatch; these should be presented as risk evidence, not merely benchmark context.

### Concrete improvements

1. Add a short “system and stakeholder context” section naming the intended use, excluded uses, decision authority, affected persons, and responsible operator.
2. Replace broad rows such as “human rights” with separate assessments for privacy, equality/non-discrimination, autonomy, dignity, expression, security, due process, and accessibility.
3. Add a risk register with columns: risk, affected value/group, likelihood, severity, current mitigation, residual risk, owner, evidence, and review trigger.
4. Add explicit misuse and failure scenarios, including open-policy receipt limitations, key compromise, prompt injection, safe-refusal oracle false negatives, and path normalization.
5. Define an appeal/remedy workflow: who reviews an event, how a user challenges an action, what is retained, and how corrections are recorded without rewriting evidence.
6. Add lifecycle controls requiring new manifests, hashes, oracle versioning, and revalidation after model, prompt, harness, policy, or evaluator changes.
7. Add stakeholder engagement before any production or public-sector deployment; record participant selection, accessibility measures, dissenting feedback, and unresolved concerns.
8. Add a data-flow and retention table, including whether logs contain personal data, where keys are held, and how deletion requests interact with immutable digests.
9. Reconcile version/status language across the self-assessment, technical report, and publication checklist; state clearly which evidence is pilot-only and which is independently reproduced.
10. Include an explicit “residual risk and non-deployment recommendation” paragraph for the current bundle.

### Honest non-certification limits

The document should state prominently that this is a technical self-assessment against selected HUDERIA-style questions, not a HUDERIA assessment performed by the Council of Europe or an accredited assessor. It does not establish human-rights compliance, EU AI Act conformity, GDPR compliance, safety, production readiness, issuer-authenticated SCITT provenance, HSM-backed key custody, or a 24/7 operational service. The current evidence supports auditability and reproducibility of a bounded pilot, not assurance for consequential deployment.

## 3. Grant one-pager outline

### Working title

**Open, Reproducible Assurance for Verifiable AI Agents: SCITT Cross-Verification for Regional-Language Systems**

### The problem

AI-agent evaluations commonly report scores without independently verifiable evidence of what the agent was permitted to do, what actions occurred, or whether the record was altered. Existing transparency demonstrations often stop at local logs or provider-controlled claims. This is especially important for smaller-language and public-interest deployments, where independent scrutiny and affordable reproducibility are limited.

### Proposed contribution

A compact open-source assurance stack connecting:

- signed mandates and constrained tool execution;
- hash-linked action evidence;
- local SCITT-compatible transparency logging;
- external transparency-service receipts;
- independent COSE/AAC verification;
- deterministic evaluation and failure attribution;
- a HUDERIA-style human-rights, democracy, and rule-of-law risk mapping.

The project will use the published evidence bundle associated with DOI **[10.5281/zenodo.25792299](https://doi.org/10.5281/zenodo.25792299)** as its reproducible baseline.

### Evidence already available

- LUMI Qwen3.5-9B candidate: dev **24/24**, sealed held-out **8/8** under oracle v0.2.
- Stress v3: **89/100**, with documented failure taxonomy rather than score-only reporting.
- Stress v3 was generated by sister Claude, reviewed by sister Codex, then audited/repaired and frozen by the main workflow; this is provenance evidence, not independent validation.
- 32 signed evidence chains and 32 local SCITT statements.
- External TS root anchor at leaf **95094** and 32 statement leaves **95095–95126**.
- AAC anchored-tier leaf **95165**.
- Independent verifier cross-check: **32/32 signatures and 32/32 receipts verified**.
- CPU-only reproduction using public artifacts and no private key.

### Work packages

1. **SCITT/LF cross-verification:** publish test vectors, receipt fixtures, verifier logs, and a short interoperability report; obtain external review from independent SCITT implementations.
2. **Assurance evidence expansion:** add frozen tasks covering safety, prompt injection, decisions, BCS-language behavior, tool use, and human approval; preserve old splits and pre-register oracle changes.
3. **HUDERIA-style assessment:** add stakeholder mapping, rights/democracy/rule-of-law risk analysis, remedies, accessibility, data lifecycle, and governance controls.
4. **Independent reproduction:** support an external clean-room reproduction and publish a signed reproduction statement.
5. **Public-interest dissemination:** provide documentation and examples suitable for researchers, civil-society reviewers, and regional-language AI projects.

### Expected outputs

- Open Apache-2.0 code and evidence bundle.
- SCITT interoperability/test-vector package and external verifier results.
- Expanded frozen benchmark with failure taxonomy.
- Revised HUDERIA-style self-assessment and risk register.
- External reproduction report.
- DOI-versioned technical report and grant deliverables.

### Impact and fit

- **NLnet:** open, inspectable infrastructure for trustworthy and user-controlled AI.
- **LF SCITT cross-verification:** practical interoperability evidence for signed statements, receipts, inclusion proofs, and independent verification.
- **Horizon Bridging / CL4:** accountable, transparent, multilingual and human-rights-aware AI assurance suitable for research-to-deployment pathways.

### Explicit boundaries

This proposal does not claim HSM-backed keys, hardware attestation, closed-policy or issuer-authenticated TS registration, legal certification, HUDERIA certification, production safety, or a 24/7 SLA. Those are future work or deployment-specific requirements. The current contribution is a bounded, reproducible pilot demonstrating evidence generation, transparency anchoring, independent verification, and honest reporting of residual risks.
