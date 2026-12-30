# NLnet application — factual brief for the human applicant (NOT SUBMITTED)

**Important:** NLnet's published general requirements state that proposals and projects should be
made by humans, not AI (NLnet generative-AI policy). This file is only a factual dossier/outline;
the human applicant must write and own the proposal, check fund eligibility (Restack/CodeSyn etc.),
and submit via https://nlnet.nl/propose if they choose. Deadline: **3 Jan 2027 12:00 CET** (verified).

## Project title (working)
Open, reproducible assurance for verifiable AI agents: SCITT interop + BHS regional-language evaluation

## One-paragraph summary (facts only)
We maintain an Apache-2.0 verifiable-agent assurance bundle (GitHub tag v2.2+, Zenodo concept DOI
10.5281/zenodo.25792299): signed mandates, constrained tool execution, hash-linked online-signed
evidence, local SCITT-compatible Merkle log, external public SCITT TS receipts (root leaf 95094,
32 statements leaves 95095–95126), Agent Action Capsule anchored tier (leaf 95165), independent
reference verifier cross-check (32/32), and CPU-only reproduction (`bash scripts/reproduce.sh`, 40/40 tests).
Evaluation: Qwen3.5-9B base + calc: dev 24/24, held-out 8/8, stress_v2 19/20, stress_v3 89/100;
multi-seed 31/32; model comparison bs-9b-chat-v0 5/52 vs 51/52. Limits: small splits, no HSM,
open-policy TS, no closed-policy issuer binding, no external human reproduction yet.

## Work packages / milestones (for human adaptation)
1. Independent clean-room reproduction & signed statement (1 external partner).
2. Benchmark expansion: 150+ frozen tasks, human/BHS-speaker reviewed, pre-registered oracle v0.3 for new splits only.
3. SCITT/AAC interop kit: test vectors, canonical fixtures, negative tests, second independent verifier.
4. BHS stakeholder/accessibility work: 3–5 structured interviews, published notes incl. disagreement.
5. Key/log governance: rotation, revocation, equivocation monitoring, signed release manifests (no HSM claim).
6. Dissemination + DOI-versioned reports.

## Budget placeholders (human must fill)
- Personnel hours × rate for WPs 1–6; independent reviewer fee; BHS reviewer/interview compensation;
  modest infrastructure (LUMI GPU access already project-based; no 24/7 API claimed).
- Applicant legal entity, country, IBAN/tax details — required from human before submission.

## Do NOT claim
HUDERIA/CoE/SCITT certification, issuer-authenticated TS, HSM attestation, legal compliance,
statistically powered benchmark, production SLA, independent validation (until obtained).
