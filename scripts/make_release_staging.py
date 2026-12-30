#!/usr/bin/env python3
"""Create sanitized release staging tree (no private keys, no pycache)."""
import hashlib, json, re, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "dist/gama-assurance-v1.0-candidate"
DIRS = ["docs", "schemas", "examples", "configs", "reports", "scripts", "tests", "keys", "results"]
FILES = ["README.md", "CITATION.cff", "LICENSE", "NOTICE", "release_manifest.json", "pilot/tasks.jsonl", "pilot/heldout_tasks.jsonl",
         "pilot/heldout_manifest.json", "pilot/signed_mandate.json", "pilot/text_subset.jsonl",
         "pilot/sandbox_setup.py", "pilot/keys/test_issuer_ed25519.pub.pem", "pilot/keys/README.md"]

def copy_file(src: Path, dst: Path):
    if "__pycache__" in src.parts or src.suffix == ".pyc":
        return
    if src.name.endswith(".pem") and "pub" not in src.name:
        return  # never stage private keys
    if src.name == "test_issuer_ed25519.pem":
        return
    if src.name == "README.md" and "keys" in src.parts:
        # keep key README
        pass
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)

if STAGE.exists():
    shutil.rmtree(STAGE)
STAGE.mkdir(parents=True, exist_ok=True)
for f in FILES:
    src = ROOT / f
    if src.exists():
        copy_file(src, STAGE / f)
for d in DIRS:
    src_dir = ROOT / d
    if not src_dir.exists():
        continue
    for src in src_dir.rglob("*"):
        if src.is_file():
            rel = src.relative_to(ROOT)
            # keep only public test key in pilot/keys; skip private keys everywhere
            if src.name == "test_issuer_ed25519.pem":
                continue
            if src.suffix == ".pem" and "pub" not in src.name:
                continue
            copy_file(src, STAGE / rel)
# keys README from pilot keys maybe not staged; add explicit keys doc already in docs
# Safety scan: no private key material in staging
leaks = []
for p in STAGE.rglob("*"):
    if p.is_file():
        try:
            text = p.read_bytes()
            if re.search(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", text):
                leaks.append(str(p.relative_to(STAGE)))
        except Exception:
            pass
if leaks:
    raise SystemExit("private key material found in staging: " + ", ".join(leaks))
# Verify required public files
required = ["README.md", "release_manifest.json", "results/lumi_evidence/summary.json",
            "results/lumi_evidence/signed_mandate.json", "keys/release_ed25519.pub.pem",
            "docs/model_card_candidate.md", "docs/publication_checklist.md", "reports/release_gate_v1.0.md"]
missing = [f for f in required if not (STAGE / f).exists()]
if missing:
    raise SystemExit("staging missing: " + ", ".join(missing))
print(json.dumps({"staging": str(STAGE), "files": sum(1 for p in STAGE.rglob('*') if p.is_file()), "private_key_leaks": leaks}, indent=2))
