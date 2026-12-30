# LF SCITT cross-verification brief (NOT SUBMITTED; deadline UNVERIFIED)

- Public IETF SCITT interop issue already submitted: https://github.com/ietf-wg-scitt/examples/issues/15
- Claimed 4–15 Jan 2027 LF window was **not confirmed** by public web search on 2026-12-30; verify the
  official call/registration link before relying on it.
- Best immediate action: respond to issue #15 feedback; prepare reusable interop kit (minimal fixtures,
  expected hashes/signatures, negative tests, independent verifier output).
- Existing assets: 32 external statements (leaves 95095–95126), root leaf 95094, AAC anchored leaf 95165,
  `agent-action-capsule==0.30.0` + `scitt-cose==0.8.3` cross-check 32/32, local `validate_bundle.py` + 40/40 tests.
- Do not claim SCITT conformance or issuer identity from open-policy receipts; no HSM/closed-policy.
