# Day 1 inventory — GAMA existing pieces (2026-12-29)

## Existing assets found

| Asset | Path | Use in pilot |
|---|---|---|
| Verify gate (claim/number check + evidence record) | `/root/gamaos/gama_verify_gate.py` | verification event / oracle policy |
| Trace append-only log | `/root/gamaos/gama_trace.py` | run telemetry seed |
| Harness experience bank (SQLite runs/patterns) | `/root/gamaos/gama_harness_bank.py` | failure attribution history |
| Mandate package | `/root/mandate/` (`gama_mandate` 1.2.0) | signed mandate issuer/validator |
| SCITT conformance repo + 7 vectors | `/root/repos/gama-crypto-conformance/scitt/` | receipt chain/SCITT statement reference |
| CUA training loop | `/root/gamaos/gama_cua_train_v4.py` | later phase (only after gate) |

## Gaps to fill before Day 7 gate

- Freeze dataset (20–30 BHS tasks) + `dataset_sha256` in `configs/baseline_run.yaml`.
- Wire mandate enforcement into harness: reject action without valid mandate/approval.
- Emit `evidence_event` chain + `run_record` from real pilot runs.
- Oracle audit: state-integrity invariants + known-answer controls + replay/mutation test.
- HUDERIA mapping reviewed against actual pilot (replace draft placeholders).
- Third-party clean-machine reproduction script.

## Status

- Schemas, 10+10 mandates, sample run chain, validator and 4 tests: **done** (`validate_bundle.py` passes).
- No live harness/model call yet; no GPU spend; no production service changed.
