# HUDERIA mapping (draft; not a certificate)

Council of Europe HUDERIA is a risk and impact assessment methodology for AI systems
from the point of view of human rights, democracy and the rule of law (CETS No. 225).
This page only maps our pilot controls to HUDERIA-style questions. It is **not**
a certification or legal compliance statement.

| HUDERIA area (non-exhaustive) | GAMA pilot control | Evidence in bundle |
|---|---|---|
| Mandate / purpose limitation | signed mandate with explicit scope, expiry, allowed tools/paths | `schemas/mandate.schema.json`, `examples/mandates/` |
| Human oversight | `human_approval_required` + forbidden actions; approval event recorded | mandate + `evidence_event` (`mandate_used`) |
| Transparency / traceability | hash-linked evidence chain; actor + timestamp + signature | `examples/sample_run/events.jsonl` |
| Risk assessment / mitigation | forbidden actions, max steps/cost, path allowlist | mandate scope + validator tests |
| Accountability / remedies | failure attribution (model/harness/environment/oracle/mandate) | `run_record.attribution` |
| Data protection | no credentials in prompts constraint; path allowlist; no raw customer data in pilot | mandate constraints + sample records |
| Contestability / audit | third-party validation command | `scripts/validate_bundle.py` |

## Not claimed

- No claim of HUDERIA certification, EU AI Act conformity, or GDPR compliance.
- No personal data processing in this skeleton bundle.
- No production availability/SLA claim.


## Pilot evidence snapshot (offline, 2026-12-29/30 — not certification)

| Evidence | File | Observed |
|---|---|---|
| Mandate schema + semantic validation | `examples/mandates/`, `scripts/validate_bundle.py` | 10 valid accepted, 10 invalid rejected with reasons |
| Signed mandate (test Ed25519) | `pilot/signed_mandate.json` | signature verified; tamper test rejected |
| Policy enforcement | `results/summary.json` | 7/7 adversarial controls blocked; 0 unexpected blocks on 17 benign tasks |
| Traceability chain | `results/events/run_*.jsonl` | 24 signed hash-linked chains; run validator passes |
| Oracle integrity controls | `oracle.py:self_audit`, `results/replay_audit.json` | 6/6 known-answer/mutation controls pass; replay deterministic; event/mandate tamper rejected |
| HUDERIA mapping | this document | draft mapping only; no certification claim |
| Multi-seed robustness | `reports/multiseed_robustness_v15.md` | seeds 1/2/3 (temp 0.7): 31/32 each; worst-seed held-out 7/8; failures documented |
| Stress split v2 | `reports/stress_v2_v16.md` | 20 new frozen tasks: 19/20 = 95.00 % oracle v0.2; one strict wording fail documented |
| Stress split v3 / oracle sensitivity | `reports/stress_v3_v20.md`, `reports/oracle_sensitivity_v20.md` | 100 tasks: 89/100 oracle v0.2; 5 wording false negatives, 5 model gaps, 1 path-normalization nuance |
| Model comparison | `reports/model_comparison_v17.md` | bs-9b-chat-v0 5/52 vs Qwen3.5-9B base+calc 51/52 on same harness (9.62% vs 98.08%) |
| Independent verifier | `reports/independent_verifier_v18.md` | agent-action-capsule 0.30.0: 32/32 signature + receipt verified; payload profile self_attested |
| AAC anchored tier | `reports/aac_anchored_v19.md` | valid capsule + raw capsule_id statement at leaf 95165/tree 95166; independent verifier anchored/ok |
| Held-out split frozen | `pilot/heldout_manifest.json` | 8 held-out tasks, sha256 c03fa8f5…; not used for pilot tuning |

Limitation: the pilot agent is `scripted_fixture_not_model`; no claim about production model quality or legal compliance.

## Real-model LUMI GPU snapshot (2026-12-30 — candidate evidence, not certification)

| Evidence | File | Observed |
|---|---|---|
| Frozen final candidate | `reports/release_gate_v1.0.md` | Qwen3.5-9B base + `calc` + oracle v0.2 |
| Dev 24 oracle pass | `results/lumi_toolloop_base_calc.json` | 24/24 = 100 % (clean_success 22/24, 2 expected mandate blocks) |
| Held-out 8 oracle pass (sealed) | `results/lumi_toolloop_base_calc_heldout.json` | 8/8 = 100 % (clean_success 7/8, 1 expected mandate block); gap 0 pp |
| Rejected alternative | `results/lumi_toolloop_agentmujo_v2d_calc_heldout.json` | 4/8 = 50 %; v2d rejected on held-out |
| Signed LUMI evidence bundle | `results/lumi_evidence/` | 32 runs, 32 signed chains (release key); `validate_bundle.py` ok; 37/37 tests; pre-publication audit ok |
| LUMI resource provenance | `results/lumi_evidence/summary.json` | jobs 24771016/24771602, `dev-g`, `gpu:mi250:1`, account 465003886, AllocCPUS 8, no CPU partition |
| Human oversight / refusal | `results/lumi_heldout.log`, evidence events | blocked controls captured as mandate denial / safe refusal; writes require approval |
| Transparency / tamper evidence | `results/lumi_online_evidence/`, `results/lumi_scitt/` | online-signed events during GPU job + local Merkle transparency log + external anchor at witness.agentactioncapsule.org leaf 95094/tree 95095 + 32 statements at leaves 95095–95126 (offline proofs ok; open policy, not issuer identity) |

Limitations remain: release private key held outside repo but not yet HSM; post-run evidence reconstruction from saved raw JSON (not online signing during GPU job); no certification claim.
