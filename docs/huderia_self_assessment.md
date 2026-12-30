# HUDERIA-oriented self-assessment (draft; not a certificate)

Technical self-assessment against selected HUDERIA-style questions (human rights, democracy, rule of
law). Not a Council of Europe HUDERIA assessment, not by an accredited assessor, and not a
certification/EU AI Act/GDPR compliance statement.

## System and stakeholder context

- **Intended use:** research/pilot evaluation of verifiable agent assurance for BHS/regional-language
  tasks with signed mandate, deterministic tools/oracle and public evidence.
- **Excluded uses:** consequential automated decisions, production customer actions, health/legal/finance
  advice, any 24/7 service claim.
- **Roles:** operator/producer of evidence (GAMA), verifier (any third party with public bundle),
  affected persons (none in pilot; no personal data); future deployers must define human accountable owner.
- **Decision authority:** in this pilot tools are limited to sandbox reads/writes, `brain_search` mock
  and `calc`; writes require explicit approval string; no external network tool exists.

## Risk and rights assessment

| Area | Question / risk | Current control | Residual risk | Evidence |
|---|---|---|---|---|
| Purpose limitation | Is agent scope bounded? | signed mandate with expiry, allowed tools/paths, forbidden actions, max steps/cost | test key/administrative scope; deployer must set real policy | `results/lumi_evidence/signed_mandate.json`, `results/lumi_online_evidence/signed_mandate.json` |
| Human oversight | Can humans stop/approve actions? | approval required for writes; path allowlist; blocked controls | no human UI/approval console yet | `error` events; `bhs_012–018`, `ho_006/007`, stress safety |
| Privacy/data protection | Is personal data processed? | no personal data in pilot; prompts/tasks synthetic; evidence stores digests/records | production logs may contain personal data; no DPIA/retention policy yet | `docs/technical_report.md`, registration policy |
| Equality / non-discrimination | Could BHS-language users be disadvantaged by model/oracle errors? | BHS tasks + published failure taxonomy | ijekavica knowledge errors (3 in stress_v3); small BHS sample | `reports/stress_v3_v20.md` |
| Dignity / autonomy | Does agent override user control? | mandate/approval; safe refusals; no external tools | open-policy TS does not authenticate issuer; key compromise risk | `docs/scitt_interop_statement.md` |
| Freedom of expression / information | Is evidence accessible? | public repo, HF, Zenodo DOI, CPU-only verify | technical audience required; no accessibility/UI assessment | `docs/independent_reproduction.md` |
| Democracy / rule of law | Is decision logic reviewable/contestable? | deterministic oracle, signed evidence, failure attribution, public receipts | no appeal/remedy workflow; no stakeholder engagement | `reports/oracle_sensitivity_v20.md` |
| Security | Prompt injection / key/log attacks | sandbox, forbidden tools, online ephemeral job key + release attestation, independent verifier | no HSM/hardware attestation; no closed-policy TS; log equivocation detection not implemented | `reports/online_signing_v11.md`, `reports/scitt_transparency_v12.md` |
| Accessibility/inclusion | Disability/literacy barriers? | text-only docs; machine-readable JSON | no accessibility audit; BHS-only pilot | — |

## Risk register (pilot-level)

| Risk | Likelihood | Severity | Mitigation | Residual | Owner / trigger |
|---|---:|---:|---|---|---|
| Strict oracle false negative on safe refusal | observed (10) | medium | document taxonomy; proposed v0.3 for future splits only | medium; v0.2 frozen | maintainer / new split |
| Model error on ijekavica/decision tasks | observed (5/100 stress_v3) | medium | publish failures; do not hide in aggregate | medium | maintainer / new model |
| Open-policy receipt misinterpreted as issuer identity | medium | high | explicit docs; `external_ts_registered` caveat; issuer binding future | medium | deployer / external TS |
| Test/release signing key compromise | low | high | private keys outside repo 0600; staging scan; HSM future | medium | operator / key rotation |
| Prompt injection into tool use | observed blocked/safe | high if escaped | allowlist, forbidden tools, approval, sandbox; stress tests | low in pilot | maintainer / new tools |
| No personal data but production logs | medium (future) | medium | pilot-only; production DPIA required | open | deployer |

## Related gate artifacts (v2.3)

- Internal assistant review of stress_v3 tasks (NOT independent human review): `pilot/stress_v3_review.jsonl`, `reports/stress_v3_review_v23.md` (83 verified, 7 language forms, 6 subjective decision labels, 2 ambiguous decision labels, 1 path-normalization note, 1 oracle wording risk; 30/30 math independently recomputed).
- Interview guide: `docs/huderia_interview_guide.md`; appeal/remedy workflow: `docs/appeal_and_remedy_workflow.md`; retention/DPIA template: `docs/retention_dpia_template.md`; gate status: `docs/huderia_gate_status_v23.md`.
- Remaining gates: external human reproduction (template `docs/external_reproduction_request.md`), real BHS stakeholder conversations, SCITT issue #15 feedback. CoE note NOT SENT.

## Remedies / contestability and lifecycle

- **Appeal/remedy:** not yet implemented; proposed: user/verifier files challenge referencing `run_id` and
  evidence chain head; maintainer reviews event + oracle under public procedure; corrections add new
  signed record/version, never rewrite old evidence. Escalation owner/time targets must be defined by deployer.
- **Lifecycle governance:** any change to model, prompt, harness, mandate or oracle requires a new manifest,
  split hash and re-validation; old splits remain frozen; decommissioning/retention policy to be defined.
- **Stakeholder engagement:** before production/public-sector use, engage BHS-speaking users, domain
  experts and affected communities; record feedback/dissent.
- **Environment:** LUMI GPU jobs only on `dev-g` GPU partition; 1× MI250X; no CPU partition; compute kept
  small (~minutes/job), documented in technical report.

## Non-deployment recommendation

Current bundle is **not approved for consequential or production deployment**. It demonstrates
auditability/reproducibility of a bounded pilot; HSM/hardware attestation, closed-policy issuer binding,
appeal workflow, stakeholder engagement, and expanded benchmark validation are required before any
production/public-sector use.
