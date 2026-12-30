# Appeal and remedy workflow (draft, pilot-level)

Scope: any affected user/verifier can challenge an agent run or evidence record. No production SLAs claimed.

1. **Submission:** challenger sends `run_id`, task_id/release tag, evidence chain head, reason and desired remedy
   to operator contact (to be named by deployer). No secret/personal data required.
2. **Triage (proposed ≤5 working days):** operator acknowledges, checks evidence chain/signature and whether
   the disputed action was within mandate; security issues escalate immediately.
3. **Review:** independent reviewer (not author of run) checks event chain, oracle v0.2/v0.3 version, tool
   observations and failure attribution; challenge and response are recorded.
4. **Outcome:** uphold / correct / add clarification / escalate. Decision includes which category:
   model, harness, environment, oracle, mandate, or policy.
5. **Correction without rewriting history:** never edit old signed events. Publish a new signed correction
   record referencing old `run_id`/chain head; update release notes and validator if needed.
6. **Notification:** challenger and, where applicable, affected persons informed; summary added to repo
   (privacy-preserving; no personal data in immutable logs).
7. **Escalation:** unresolved/systemic issues go to operator accountable owner and external reviewer;
   time targets and contact details must be set by production deployer.

Pilot state: workflow drafted; no official operator contact/channel or SLA yet — gate for HUDERIA outreach.
