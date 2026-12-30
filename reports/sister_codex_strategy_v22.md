## Bottom line

Yes—send a CoE/HUDERIA note now, but only as an exploratory technical briefing and request for methodological feedback. Do not call it a HUDERIA pilot, assessment, certification, or CoE submission.

The work is credible as a bounded, reproducible assurance experiment. It is not yet credible as evidence of deployment readiness, broad model reliability, issuer authenticity, or human-rights impact assessment.

## 1. CoE/HUDERIA note

Send it to the relevant Council of Europe AI/HUDERIA Secretariat, HUDERIA Academy/platform contacts, or an explicitly identified CoE technical contact—not as a generic public announcement. The ask should be:

> “Would this bounded, open-source evidence bundle be useful as a technical case study or input to a future HUDERIA exercise, and what would need to change for it to be methodologically useful?”

HUDERIA is explicitly socio-technical: it includes context analysis, stakeholder engagement, impact assessment, mitigation, and iterative review—not merely a technical risk table. The CoE’s prior pilot involved Secretariat collaboration, workshops, real-world context, and participant interviews. [Council of Europe HUDERIA overview](https://www.coe.int/en/web/artificial-intelligence/huderia-risk-and-impact-assessment-of-ai-systems), [HUDERIA pilot description](https://rm.coe.int/cddh-ia-2024-07/1680b25787#page=82)

Before sending, make these changes to the note:

- Put “technical case study / draft self-assessment” in the title.
- State prominently: no stakeholders, no affected persons, no deployment, no certificate, no legal or compliance conclusion.
- Map the material explicitly to HUDERIA’s context, stakeholder engagement, risk/impact, mitigation, and iterative-review stages.
- Frame the 89/100 stress result honestly: five oracle wording misses, three BHS/ijekavica errors, two decision disagreements, and one path-normalisation mismatch.
- Ask for feedback on methodology, not endorsement of the system.

The missing HSM is not a reason to delay an exploratory note. The open-policy transparency service and lack of issuer binding are more important presentational risks: a receipt proves inclusion and log authenticity, not that the claimed operator is an authenticated issuer. The absence of stakeholder engagement is the largest HUDERIA gap.

## 2. Funding and verification priorities

My ranking is:

### First: NLnet funding application

Submit if you can produce a genuinely human-authored, concise application by 3 January 2027 at noon CET. NLnet’s stated fit is strong: open-source technical development, open standards, public benefit, and grants typically in the €5,000–€50,000 range. [NLnet application page](https://nlnet.nl/propose/)

The proposal should fund concrete work:

- independent clean-room reproduction;
- 150+ task benchmark expansion;
- SCITT/AAC test vectors and verifier packaging;
- BHS stakeholder and accessibility work;
- key-management, revocation, and transparency-monitoring improvements.

Do not pitch “certified trustworthy agents.” Pitch an open, reproducible assurance and interoperability toolkit.

### First verification action: LF SCITT cross-verification

Run this in parallel with the NLnet application, because it is probably the highest-value credibility step per unit effort. The existing interop message is suitable as a starting point, but it needs an independent reviewer or implementation to verify the COSE, receipt, Merkle inclusion, entry-hash, and AAC details.

The deliverable should be a neutral interop report:

- exact test vectors;
- expected hashes and signatures;
- independent verifier output;
- open-policy limitations;
- any profile deviations or unresolved questions.

I could not confirm an authoritative public source for the claimed LF SCITT 4–15 January window, so verify that channel and deadline directly before relying on it.

### Later: Horizon Cluster 4, 18 March 2027

This is potentially valuable but not a realistic first move as a solo pilot. It requires a properly scoped topic match, eligible organisations, a European consortium, implementation scale, impact planning, and usually substantial administrative preparation. The current package is evidence for a work package, not yet a complete Horizon proposal.

### Lowest priority: Horizon Bridging

The 16 February date is real for one Bridging action, but the fit is weak unless you have an eligible consortium and qualifying prior Horizon-funded results. Bridging is not simply a grant for maturing an independent open-source pilot. Official material describes requirements around bridging results from prior collaborative Horizon projects or organising third-party support, depending on the topic. [Horizon Bridging 2027 call](https://hadea.ec.europa.eu/calls-proposals/horizon-europe-digital-bridging-actions-2027_en?prefLang=ga)

## What must not be claimed

Do not claim:

- HUDERIA or CoE validation, endorsement, or certification;
- SCITT conformance certification;
- authenticated issuer identity from the public transparency receipts;
- hardware-backed or compromise-resistant signing;
- independent assurance merely because the verifier is independent;
- production, public-sector, or consequential-decision readiness;
- general BHS-language reliability from these sample sizes;
- statistically meaningful benchmark performance;
- GDPR, EU AI Act, or legal compliance;
- stakeholder validation or rights-impact validation.

## 3. Highest-value improvements

The strongest package without HSM or closed-policy infrastructure would be:

1. **Independent reproduction.**  
   Get an external person or organisation to run the clean-room verification and publish a signed, dated statement. This is the single most important credibility improvement.

2. **Expand and discipline the evaluation.**  
   Add at least 100 new frozen tasks, preserve the current splits, pre-register the oracle, and separate:
   - model errors;
   - oracle false negatives;
   - ambiguous human judgments;
   - safety-preserving refusals;
   - actual control failures.

   Report category-level results, not just 89/100.

3. **Do real stakeholder engagement.**  
   Include BHS speakers, regional-language experts, public-interest or domain experts, and—where relevant—people representing affected users. Record disagreement, not just consensus. Add an appeal/remedy process, retention policy, accessibility review, and a production DPIA plan.

4. **Turn the SCITT work into a reusable interop kit.**  
   Publish minimal fixtures, canonical serialisations, expected hashes, receipt verification commands, negative tests, and a second independent implementation result. Explain precisely what open-policy registration does and does not establish.

5. **Improve key and log governance without pretending it is an HSM.**  
   Add offline root-key separation, rotation and revocation procedures, signed release manifests, operator identity documentation, key-compromise response, and equivocation monitoring. These materially improve operational assurance while remaining honest that the tested host lacks hardware attestation.

6. **Make the narrative narrower.**  
   The strongest claim is:

   > “This is an open, reproducible method for producing and independently checking evidence about a bounded agent run.”

That claim is defensible today. “This agent is trustworthy,” “HUDERIA-assessed,” or “SCITT-certified” is not.

My recommendation: submit NLnet, pursue LF SCITT verification immediately, send the CoE note as a carefully labelled request for feedback, and defer serious Horizon effort until you have an external reproduction, stakeholder evidence, and a partner consortium.
