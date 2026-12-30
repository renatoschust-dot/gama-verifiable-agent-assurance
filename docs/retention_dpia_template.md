# Data-flow, retention and DPIA template (pilot-level; not a completed DPIA)

| Data | Purpose | Where stored | Retention (proposed) | Personal data? | Notes |
|---|---|---|---|---|---|
| Task prompts/oracles | evaluation | `pilot/*.jsonl` public repo | indefinite (public, synthetic) | no | synthetic BHS tasks |
| Evidence events/runs | audit | `results/` public repo | indefinite (public) | no in pilot | hashes/signatures/actions; production may include user content |
| Keys | signing/verification | private keys outside repo 0600; public keys in repo | rotate before production; old pubkeys retained | no | HSM not available; see threat model |
| External TS receipts | transparency | public TS + repo | per TS retention policy | no | open-policy inclusion only |
| Logs/telemetry | debugging | not collected beyond public evidence | not collected in pilot | no | production needs retention policy |

## DPIA checklist (for production deployer)
- [ ] Define controller/processor roles, lawful basis, affected persons
- [ ] Minimize logs; avoid storing raw user content in immutable evidence (store hashes/salts where needed)
- [ ] Define deletion/erasure handling vs append-only evidence (hash-only records, retention schedule)
- [ ] Access control for private keys and logs; incident/breach notification procedure
- [ ] Cross-border/third-party processors (cloud/TS) assessed; privacy notice/consent if needed
- [ ] Security review; appeal/remedy contact; review triggers (model/harness/oracle changes)

Pilot status: no personal data processed; this template must be completed by any deployer before real users.
