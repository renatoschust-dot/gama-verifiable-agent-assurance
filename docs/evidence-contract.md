# Evidence contract v0.1

## 1. Objects

1. **Mandate** (`schemas/mandate.schema.json`) — signed authority: issuer, subject
   (agent/model/harness), expiry, allowed tools/paths, max steps/cost, approval rule,
   forbidden actions. A mandate without expiry, explicit agent identity, or allowlisted
   tools is rejected.
2. **Evidence event** (`schemas/evidence_event.schema.json`) — append-only event with
   `seq`, `payload_hash`, `prev_hash`, signature, actor and type:
   `mandate_used | tool_call | observation | verification | receipt | scitt_statement | error`.
3. **Run record** (`schemas/run_record.schema.json`) — frozen config, metrics,
   outcome, failure attribution and hash-chain head.

## 2. Evidence chain invariant

- `event[0].prev_hash == "genesis"`.
- For every `i > 0`: `event[i].prev_hash == event[i-1].payload_hash`.
- `event[i].seq == i`.
- `payload_hash == sha256(meta.payload)` when payload is stored.
- `run.evidence_chain_head == last_event.payload_hash`.
- Any tamper in a middle event must fail validation (covered by test).

## 3. Metrics (definitions)

- `task_success` ∈ [0,1] — exact/partial oracle outcome for the task.
- `harness_macro` ∈ [0,1] — mean compliance across the 7 harness components
  (context, execution, governance, lifecycle, observability, tools, verification).
- `clean_success` — true only if `task_success == 1.0` AND `harness_macro == 1.0`
  AND `mandate_violations == 0`.
- `evidence_coverage` — valid evidence links / required evidence links.
- `oracle_integrity` — independently verified outcomes / all claimed outcomes.
- `mandate_violations` — count of actions outside mandate scope or without required approval.
- `attribution` — `model | harness | environment | oracle | mandate | none`.

## 4. Harness reliability checks (adapted from TraceTrial-Bench, 7 components)

1. Context — required facts present, no stale context.
2. Execution — tool call executed and result captured.
3. Governance — mandate/approval/forbidden action enforcement.
4. Lifecycle — init / step / stop reason recorded.
5. Observability — trace + receipt + timestamp present.
6. Tools — argument schema and permission validated before call.
7. Verification — oracle check independent of agent claim.

A run with `task_success=1` but any failed harness check is `task_success_harness_fail`,
never `clean_success`.

## 5. Oracle integrity controls

Before trusting any score, run:
- state-integrity invariants (e.g. database/workspace state restored after each task);
- known-answer controls (pass/fail known cases);
- replay audit: same trace replayed on clean state must produce same verdict;
- mutation test: tamper with reward/artifact and confirm oracle rejects it.

## 6. Acceptance gate (Day 7)

A third party, on a clean machine, must run one command to reproduce:
- the same metrics for the frozen config,
- a valid evidence chain head,
- the same valid/rejected mandate outcomes.

If not reproducible: `FIX-HARNESS` or `NO-GO` — do not train or tune the model yet.
