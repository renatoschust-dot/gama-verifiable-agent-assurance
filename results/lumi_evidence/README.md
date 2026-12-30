# LUMI GPU signed evidence bundle (v1.0 candidate)

Built by `scripts/build_lumi_evidence.py` from saved LUMI dev-g raw outputs
(job 24771016: 24 dev tasks; job 24771602: sealed 8 held-out tasks). Candidate:
`qwen3.5-9b-base` + `calc` + mandate enforcement + oracle v0.2.

Files:
- `signed_mandate.json` — `mand_lumi_final_20261230`, Ed25519 test key, allowed tools
  `fs_read, fs_write, brain_search, calc`, paths `/tmp/gama-pilot`, forbidden `shell_exec,http_post,super_admin_god_mode`.
- `runs.jsonl` — 32 run records.
- `events/run_lumi_*.jsonl` — one signed hash-linked chain per run.
- `summary.json` — per-batch counts, raw/task/mandate hashes, limitations.
- `validation.json` — per-run validator + signature results.

Check:
```bash
cd /root/work/verifiable-agent-assurance
python3 scripts/validate_bundle.py --json
python3 -m unittest discover -s tests -v
```

Provenance caveat: events are signed **post-run** from the raw JSON/log outputs;
event meta stores the raw JSON sha256 and SLURM job id. Production should sign
events online during execution with an HSM/managed key.
