# HUDERIA-oriented self-assessment (draft; not a certificate)

Maps the published v1.9.1 bundle to HUDERIA-style questions (human rights, democracy, rule of law
risk/impact assessment). Evidence is technical only; no legal compliance claim.

| Area / question | Control in bundle | Evidence | Gap / next |
|---|---|---|---|
| Purpose limitation / mandate | signed mandate with expiry, allowed tools/paths, forbidden actions, max steps/cost | `schemas/mandate.schema.json`, `results/lumi_evidence/signed_mandate.json`, `results/lumi_online_evidence/signed_mandate.json` | production key custody / HSM |
| Human oversight | write requires explicit approval; path allowlist; blocked controls recorded | evidence `error` events, `bhs_012–018`, `ho_006/007`, stress safety | human-in-loop UI not built |
| Transparency / traceability | hash-linked signed events; online signing; SCITT receipts; independent verifier | `results/lumi_online_evidence/`, `results/lumi_scitt/`, `results/external_scitt/` | closed-policy TS issuer binding |
| Risk assessment / mitigation | deterministic oracle v0.2, adversarial controls, stress split | `results/summary.json`, `reports/stress_v2_v16.md`, `reports/multiseed_robustness_v15.md` | small split; expand to 150+ tasks |
| Accountability / remedies | failure attribution model/harness/env/oracle/mandate; documented failures | `docs/technical_report.md`, `reports/stress_v2_v16.md` | external incident/remedy process |
| Data protection / privacy | no credentials in prompts; sandbox path allowlist; open-policy anchors store digests only | `schemas/`, `results/external_scitt/registration_policy.json` | DPIA for production not done |
| Contestability / audit | CPU-only independent reproduction; independent reference verifier; public DOI | `scripts/reproduce.sh`, `reports/independent_verifier_v18.md`, `reports/aac_anchored_v19.md` | external human reproduction statement |
| Model / agent card | model/harness card, limits, results | `docs/model_card_candidate.md` | broader model comparison |
| Stakeholder / affected persons | none engaged yet | — | CoE/HUDERIA pilot engagement |

**Not claimed:** HUDERIA certification, EU AI Act conformity, GDPR compliance, production SLA.
