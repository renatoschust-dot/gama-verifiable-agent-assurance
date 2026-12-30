# Grant / funding one-pager (draft; NOT SUBMITTED)

Working title: **Open, Reproducible Assurance for Verifiable AI Agents: SCITT Cross-Verification for
Regional-Language Systems**

## Problem
Agent evaluations often report scores without independently verifiable evidence of permissions,
actions and evidence integrity. Regional-language/public-interest deployments need affordable,
inspectable assurance.

## Proposed contribution
Open Apache-2.0 stack: signed mandates, constrained tool execution, hash-linked online-signed evidence,
local SCITT-compatible transparency log, external TS receipts, independent COSE/AAC verifier,
deterministic evaluation with failure attribution, HUDERIA-style risk mapping.

## Evidence already available (DOI 10.5281/zenodo.25792299)
- Dev 24/24, sealed held-out 8/8, stress_v2 19/20, stress_v3 89/100 (sister-generated/audited; failure taxonomy).
- Multi-seed 31/32 each; model comparison bs-9b-chat-v0 5/52 vs Qwen3.5-9B 51/52.
- 32 online-signed evidence chains; 32 local SCITT statements/receipts; external TS root leaf 95094 +
  32 statement leaves 95095–95126; AAC anchored tier leaf 95165; independent verifier 32/32.
- CPU-only reproduction (`bash scripts/reproduce.sh`) with no GPU/private key; 40/40 tests.

## Work packages
1. SCITT/LF cross-verification: test vectors, receipt fixtures, external review.
2. Benchmark expansion (150+ frozen tasks): safety, injection, decisions, BCS language, tools, approval.
3. HUDERIA-style assessment: stakeholder mapping, rights/rule-of-law risk register, remedies, data lifecycle.
4. External clean-room reproduction statement.
5. Public-interest dissemination for regional-language AI projects.

## Opportunities (planned deadlines from prior planning, verify before submission)
- NLnet — 3 Jan 2027
- LF SCITT cross-verification — 4–15 Jan 2027
- Horizon Bridging — 16 Feb 2027
- CL4 — 18 Mar 2027

## Explicit boundaries
No HSM/hardware attestation; no closed-policy/issuer-authenticated TS registration; no legal/HUDERIA
certification; no production SLA. No external grant has been submitted.
