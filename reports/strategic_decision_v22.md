# Strategic decision: HUDERIA/CoE and grants (v2.2, 2026-12-30)

Based on evidence through v2.1.1, sister-claude and sister-codex strategy reviews
(`reports/sister_*_strategy_v22.md`), and verified public sources.

## Decision 1 — CoE/HUDERIA: DO NOT SEND NOW

Both sisters agree the technical evidence is strong for record integrity, but weak for HUDERIA's
socio-technical requirements. I agree with the cautious position:

- no stakeholder engagement or affected-person input yet;
- no external human clean-room reproduction statement yet;
- public SCITT TS is open-policy (inclusion, not issuer identity);
- no HSM/hardware attestation;
- stress_v3 is 89/100 with 5 oracle wording false negatives (honest, but needs framing);
- HUDERIA is a risk/impact assessment methodology, not a certificate; an unsolicited "pilot note"
  now risks looking like an implied assessment claim.

**Gate before any CoE/HUDERIA outreach:** (1) at least one external human reproduction statement,
(2) 3–5 recorded conversations with BHS speakers/domain experts (including disagreement),
(3) appeal/remedy procedure formalized, (4) SCITT issue #15 feedback (or explicit no-response note),
(5) note relabelled as "technical case study / request for methodological feedback", with limits
prominent. Until then, the note stays in `reports/coe_huderia_pilot_note.md` (NOT SENT).

## Decision 2 — Grants/interop: prioritize realistically, no blind submissions

| Opportunity | Status/verified | Decision |
|---|---|---|
| NLnet (deadline 3 Jan 2027 12:00 CET, verified nlnet.nl) | Real deadline, but **NLnet requires proposals/projects made by humans, not AI** (generative-AI policy). Also needs applicant legal/IBAN/tax data and budget. | **Do not auto-submit.** Prepare factual dossier only; human owner must write/own and submit if they choose. Next call after Jan is possible (back-to-back calls). |
| LF SCITT cross-verification (claimed 4–15 Jan 2027) | Public web search did not confirm the window; treat as **unverified** until official link/registration is checked. | Best low-effort credibility path: use IETF issue #15 + prepare interop kit/test vectors; verify channel first. |
| Horizon Bridging (16 Feb 2027) | Official Bridging call exists; needs eligible consortium/prior results. | Defer; not solo-applicable. |
| Horizon CL4 (18 Mar 2027) | Consortium/legal entity required. | Defer until partner/consortium exists. |

**Top improvements before any grant (all doable without HSM/closed-policy):**
1. one external human reproduction statement;
2. consistent versions/numbers/DOI across docs;
3. pre-registered oracle v0.3 for *future* splits only (v0.2 frozen);
4. human-reviewed/BHS-speaker-reviewed new tasks (not only sister-generated);
5. threat model + key rotation/revocation/equivocation monitoring documented.

No external email, DM, or grant form was submitted in v2.2. Only IETF issue #15 (SCITT interop) is public.
