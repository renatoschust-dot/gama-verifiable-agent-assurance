#!/usr/bin/env python3
"""Write release_manifest.json with sha256 for candidate artifacts."""
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "README.md", "CITATION.cff", "LICENSE", "NOTICE", "reports/release_gate_v1.0.md", "reports/heldout_lumi.md", "reports/lumi_baseline.md",
    "reports/kaggle_baseline.md", "reports/week1_gate.md", "reports/independent_reproduction.md", "reports/replication_lumi.md", "reports/online_signing_v11.md", "reports/scitt_transparency_v12.md", "reports/external_scitt_anchor_v13.md", "reports/multiseed_robustness_v15.md", "reports/stress_v2_v16.md", "reports/model_comparison_v17.md", "reports/independent_verifier_v18.md", "reports/aac_anchored_v19.md", "reports/stress_v3_v20.md", "reports/oracle_sensitivity_v20.md",
    "reports/scitt_interop_submission_draft.md", "reports/scitt_interop_submission_sent_v21.md", "reports/strategic_decision_v22.md", "reports/stress_v3_review_v23.md", "reports/independent_scitt_review_v25.md", "reports/nlnet_application_brief_human.md", "reports/lf_scitt_verification_brief.md", "reports/sister_claude_strategy_v22.md", "reports/sister_codex_strategy_v22.md", "reports/coe_huderia_pilot_note.md", "reports/grant_pack_v21.md", "reports/sister_codex_interop_review_v21.md",
    "docs/huderia-mapping.md", "docs/evidence-contract.md", "docs/real_model_protocol.md",
    "docs/model_card_candidate.md", "docs/publication_checklist.md", "docs/release_keys.md", "docs/technical_report.md",
    "docs/verifiable_agent_roadmap.md", "docs/scitt_interop_statement.md", "docs/huderia_self_assessment.md", "docs/oracle_v03_proposal.md", "docs/threat_model_and_key_governance.md", "docs/external_reproduction_request.md",
    "docs/huderia_gate_status_v23.md", "docs/huderia_interview_guide.md", "docs/appeal_and_remedy_workflow.md", "docs/retention_dpia_template.md",
    "docs/independent_reproduction.md", "scripts/reproduce.sh", "scripts/verify_clean.py",
    "keys/release_ed25519.pub.pem", "pilot/keys/test_issuer_ed25519.pub.pem", "scripts/make_release_staging.py", "tests/test_lumi_bundle.py", "tests/test_oracle_v02.py",
    "pilot/tasks.jsonl", "pilot/heldout_tasks.jsonl", "pilot/heldout_manifest.json", "pilot/signed_mandate.json",
    "pilot/stress_v2_tasks.jsonl", "pilot/stress_v2_manifest.json",
    "pilot/stress_v3_tasks.jsonl", "pilot/stress_v3_manifest.json", "pilot/stress_v3_review.jsonl",
    "scripts/validate_bundle.py", "scripts/oracle_v02.py", "scripts/build_lumi_evidence.py",
    "scripts/rescore_v02.py", "scripts/rescore_heldout_v02.py", "scripts/make_release_manifest.py",
    "scripts/lumi_toolloop_calc.py", "scripts/lumi_toolloop_heldout.py",
    "scripts/lumi_replication.sbatch", "scripts/lumi_replication_heldout.sbatch",
    "scripts/lumi_online_assurance.py", "scripts/lumi_online.sbatch", "scripts/attest_online_bundle.py",
    "scripts/lumi_multiseed_eval.py", "results/lumi_multiseed_seed1.json", "results/lumi_multiseed_seed2.json",
    "results/lumi_multiseed_seed3.json", "results/lumi_multiseed.log",
    "results/lumi_toolloop_stress_v2.json", "results/lumi_toolloop_stress_v2_rescored.json",
    "results/lumi_stress_v2.log", "scripts/lumi_stress_v2.sbatch",
    "results/lumi_toolloop_stress_v3.json", "results/lumi_toolloop_stress_v3_rescored.json",
    "results/lumi_stress_v3.log", "scripts/lumi_stress_v3.sbatch",
    "results/lumi_toolloop_bs9b_compare.json", "results/lumi_bs9b_compare.log",
    "scripts/lumi_bs9b_compare.py", "scripts/lumi_bs9b_compare.sbatch",
    "scripts/transparency_log.py", "scripts/register_scitt_bundle.py", "keys/transparency_ed25519.pub.pem",
    "scripts/verify_external_scitt.py", "scripts/verify_external_statements.py", "scripts/register_scitt_statements.py", "scripts/cbor_min.py", "tests/test_scitt_bundle.py", "tests/test_external_ts.py", "tests/test_aac_anchor.py",
    "scripts/audit_release.py", "results/heldout_v02.json", "results/rescore_v02.json",
    "results/lumi_calc.log", "results/lumi_heldout.log",
    "results/lumi_toolloop_base_calc_repl.json", "results/lumi_toolloop_base_calc_heldout_repl.json",
    "results/lumi_replication.log",
    "results/lumi_toolloop_base_calc.json", "results/lumi_toolloop_base_calc_heldout.json",
    "results/lumi_evidence/signed_mandate.json", "results/lumi_evidence/runs.jsonl",
    "results/lumi_evidence/summary.json", "results/lumi_evidence/validation.json",
]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
FILES = list(dict.fromkeys(FILES))
missing = [f for f in FILES if not (ROOT / f).exists()]
if missing:
    raise SystemExit("release_manifest missing files: " + ", ".join(missing))
for sub in ("results/lumi_online_evidence", "results/lumi_scitt", "results/external_scitt", "examples/scitt_interop_negative"):
    for p in sorted((ROOT / sub).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            rel = p.relative_to(ROOT).as_posix()
            if rel not in FILES:
                FILES.append(rel)
manifest = {
    "release": "gama-verifiable-agent-assurance-v2.5",
    "status": "published_v2.5",
    "date": "2026-12-30",
    "candidate_model": "local:/scratch/project_465003886/models/qwen3.5-9b#base",
    "oracle": "oracle-v0.2",
    "harness": "gama-assurance-0.2-lumi-calc",
    "files": {f: {"sha256": sha(ROOT / f), "bytes": (ROOT / f).stat().st_size} for f in FILES},
    "artifact_hashes": {
        "heldout_tasks_sha256": sha(ROOT / "pilot/heldout_tasks.jsonl"),
        "dev_tasks_sha256": sha(ROOT / "pilot/tasks.jsonl"),
        "lumi_base_calc_raw_sha256": sha(ROOT / "results/lumi_toolloop_base_calc.json"),
        "lumi_base_calc_heldout_raw_sha256": sha(ROOT / "results/lumi_toolloop_base_calc_heldout.json"),
    },
}
(ROOT / "release_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
print("wrote release_manifest.json", len(manifest["files"]), "files")
