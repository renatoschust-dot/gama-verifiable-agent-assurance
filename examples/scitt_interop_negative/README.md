# Negative SCITT interop vectors

Independent verification of the two negative cases suggested in ietf-wg-scitt/examples#15.

Vectors are based on the first two registered statements from `results/external_scitt/statements.jsonl`:
statement 1 = `run_online_dev_bhs_001` (leaf 95095), statement 2 = `run_online_dev_bhs_002` (leaf 95096).

| Vector | What changed | Expected (scitt-cose 0.8.3) |
|---|---|---|
| `sig_bitflip` | one bit flipped in the issuer's COSE_Sign1 signature; original receipt kept | statement signature **fails**; receipt **still verifies** for the same entry (receipt does not bind issuer signature) |
| `wrong_receipt` | statement 1 with statement 2's receipt attached | statement signature **verifies**; receipt **fails** for this entry |

Files:
- `*.statement.cose` — bare COSE_Sign1 statement used for entry-hash/statement check
- `*.receipt.cose` — COSE Receipt under test
- `*.transparent.cose` — statement with receipt attached in unprotected header 394
- `*.verification.json` — output of `agent-action-capsule verify --transparent ... --json`
- `expected.json` — separate statement/receipt check results from `scitt-cose==0.8.3`
- `release_ed25519.pub.pem`, `log_pubkey.pem`

Note: `agent-action-capsule verify --transparent` stops at `signature-invalid` for `sig_bitflip`, so
its JSON shows `receipt_present: false`; the separate `scitt-cose` check in `expected.json` confirms the
receipt itself still verifies (`receipt_valid_for_statement_entry: true`). Entry hash rule:
SHA-256 of RFC 9052 `Sig_structure ["Signature1", protected, b"", payload]` (signature excluded).
