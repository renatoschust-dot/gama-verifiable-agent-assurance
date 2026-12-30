# External clean-room reproduction request (template; NOT SENT)

Goal: obtain one independent human/organisation reproduction statement — the single strongest
credibility improvement without HSM/closed-policy infrastructure.

## Message to reviewer

Could you run a CPU-only clean-room check (no GPU, no private key, ~1 s) of our public bundle and
send back a short statement with host/commit/output?

```bash
git clone https://github.com/renatoschust-dot/gama-verifiable-agent-assurance.git
cd gama-verifiable-agent-assurance
git checkout v2.2
bash scripts/reproduce.sh
```

Expected: `validate_bundle.py` `ok: true` (sections lumi, lumi_online, scitt, external_ts, aac_anchor),
40/40 tests, `verify_clean.py` `ok: true`, no private keys in tree.

## Statement template

- Date / name or organisation / host OS + Python version / commit hash
- Command run and exit code
- Observed: validator ok, tests passed count, signatures verified count, external receipts verified,
  no private keys
- Any anomaly/difference (do not omit)
- Public statement signature/affiliation (optional)
