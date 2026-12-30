# LUMI GPU replication run (2026-12-30, post-publication)

Fresh re-run of the published final candidate on LUMI `dev-g` (1× MI250X, account `project_465003886`,
requested `--cpus-per-task=4`, AllocCPUS 8, `gres/gpu:mi250:1`, no CPU partition).

| Batch | Job | Elapsed | Result (oracle v0.2) | Comparison with original |
|---|---|---:|---:|---|
| Dev 24 | 24773462 `gama-assurance-repl` | 00:03:42 | 24/24 = 100 % | identical fields (`action`, `final_text`, `blocked`, `reason`, `oracle_ok`) for all 24 |
| Held-out 8 | 24773630 `gama-assurance-repl-ho` | ~00:01:40 | 8/8 = 100 % | identical fields for all 8 |

- Original oracle v0.1 summaries: dev 22/24, held-out 7/8 (same `bhs_019/022`, `ho_008` strict-phrase deltas);
  oracle v0.2 rescore of replication raw outputs = **24/24** and **8/8**.
- Job 24773462 second `srun` repeated dev because `lumi_toolloop_calc.py` ignores `TASKS` env; held-out was then
  run with `lumi_toolloop_heldout.py` in job 24773630. Both jobs `COMPLETED`.
- Raw replication files: `results/lumi_toolloop_base_calc_repl.json`,
  `results/lumi_toolloop_base_calc_heldout_repl.json`, log `results/lumi_replication.log`.
- Runner scripts included: `scripts/lumi_toolloop_calc.py` (sha256 `b90dd9a9…19704`),
  `scripts/lumi_toolloop_heldout.py` (sha256 `6fe27761…62d08`), sbatch files.
- Existing user `standard-g` jobs were not touched.
