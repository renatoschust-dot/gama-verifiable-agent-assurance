# Limited independent SCITT check — Konrad (b7n0de), issue #15 (v2.5, 2026-12-31)

Public reviewer **b7n0de (Konrad)** performed an independent offline check on
`ietf-wg-scitt/examples#15` and confirmed results after v2.4.

## Links (permission given in comment to link as limited independent check)
- First review (v2.1): https://github.com/ietf-wg-scitt/examples/issues/15#issuecomment-8232056908
- Follow-up confirming v2.4 vectors: https://github.com/ietf-wg-scitt/examples/issues/15#issuecomment-8237145951

## What was independently checked
- All **33 statement signatures** verify with release public key.
- All **33 receipts** (unprotected header 394) verify over the root computed from each inclusion proof.
- Entry hash equals SHA-256 of RFC 9052 `Sig_structure` without issuer signature; linked policy rule answers the question.
- Negative vectors confirmed offline from tag v2.4:
  - `sig_bitflip`: one-bit issuer-signature change → statement signature fails, receipt still verifies;
  - `wrong_receipt`: next statement's receipt → receipt fails;
  - results match `examples/scitt_interop_negative/expected.json`.

## Explicit scope limits (reviewer stated)
- **STH was not checked** by this reviewer.
- Reviewer **did not reproduce the full bundle or run `scripts/reproduce.sh`**.
- This is a limited independent signature/receipt check, not a SCITT conformance certificate or full audit.
- Our own clean-machine checks (`oracle`, `linux3`) and `agent-action-capsule` cross-check remain separate evidence.
