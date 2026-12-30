Hi all,

I've been working on a small verifiable-agent assurance pilot and would value a sanity check on how we wired up the COSE/SCITT side. I'm not claiming conformance or a finished product — mostly hoping to catch mistakes before presenting it as an interop example.

What we did:

- Ran a frozen Qwen3.5-9B agent/harness on 24 dev and 8 held-out tasks (plus a 100-task stress split), with signed mandates, hash-linked evidence events, and a deterministic oracle.
- Signed 32 evidence-chain statements and built a local RFC 9162-style Merkle log.
- Registered the local log root and the 32 COSE_Sign1 statements on the public `witness.agentactioncapsule.org` service: root anchor at leaf 95094 (tree 95095), statements at leaves 95095–95126 (tree 95127, `sig_structure` entry scheme).
- Also built a small Agent Action Capsule over the same bundle and registered a statement over the raw capsule ID (`application/agent-action-capsule-id`): leaf 95165, tree 95166.
- Checked the 32 transparent statements with `agent-action-capsule==0.30.0` + `scitt-cose==0.8.3`: 32/32 signature and receipt verifications passed. For the Agent Action Capsule statement, that verifier returns `attestation_tier: anchored` and `ok: true`.

Everything is public, Apache-2.0:
https://github.com/renatoschust-dot/gama-verifiable-agent-assurance (tag v2.1)
DOI (concept): https://doi.org/10.5281/zenodo.25792299
Artifacts and commands: https://github.com/renatoschust-dot/gama-verifiable-agent-assurance/blob/v2.1/docs/scitt_interop_statement.md
AAC anchor notes: https://github.com/renatoschust-dot/gama-verifiable-agent-assurance/blob/v2.1/reports/aac_anchored_v19.md

CPU-only check (no GPU, no private key):
```
git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git
cd gama-verifiable-agent-assurance
bash scripts/reproduce.sh
```

Three questions:

1. Does our use of unprotected header 394 for receipts, the `sig_structure` entry hashing, and the RFC 9162 inclusion/STH checks look right to you? Are there profile details we're missing?
2. I've been careful to describe the public TS as open-policy: receipts show inclusion and log authenticity, but not issuer identity. Is that distinction stated the way you'd expect in an interop write-up?
3. What minimum extra artifact or test vector would make this useful as an example (for example for this repo), rather than just a SCITT-compatible pilot?

Limits worth stating up front: no SCITT conformance certificate, no HSM/hardware attestation, no closed-policy or issuer-authenticated registration, and the online signing key for the LUMI GPU run was ephemeral with a release-key attestation afterwards.

Thanks,
Renato
