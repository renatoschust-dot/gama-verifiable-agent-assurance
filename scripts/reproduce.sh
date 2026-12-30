#!/usr/bin/env bash
# CPU-only independent verification: no GPU, no private key, ~1 second.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/validate_bundle.py --json
python3 -m unittest discover -s tests
python3 scripts/verify_clean.py
