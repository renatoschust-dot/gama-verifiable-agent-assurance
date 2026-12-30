# Release keys

- **Release public key (in repo):** `keys/release_ed25519.pub.pem`
  (sha256 stored in `results/lumi_evidence/summary.json` as `public_key_sha256`).
- **Release private key:** held **outside** this tree at
  `/root/.config/gama-assurance/release_ed25519.pem` (mode 0600); never commit/publish it.
- `build_lumi_evidence.py` reads the private key from `GAMA_RELEASE_PRIV`
  (default `/root/.config/gama-assurance/release_ed25519.pem`) and verifies signatures with the public key.
- Offline pilot fixture key `pilot/keys/test_issuer_ed25519.*` is test-only and is **excluded** from
  release staging (public key may remain for old fixture validation; private key never staged).
- Third parties only need the public key to validate the signed bundle; they cannot re-sign events
  without the private key. `validate_bundle.py` only uses the public key.
