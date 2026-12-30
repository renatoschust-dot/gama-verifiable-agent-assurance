# Independent clean-machine reproduction check (2026-12-30)

Two different hosts, public GitHub clone only, CPU-only, no GPU, no private key.

| Host | Commit | Result |
|---|---|---|
| `oracle` (GCP instance, Python 3.10.12) | `354ac40` | `reproduce.sh` OK: validator 32/32 sigs, verify_clean ok, 25/25 tests |
| `linux3` (Python 3.12.3, no `/root/gamaos`) | `354ac40` (initial) | validator ok, but 2 adapter tests failed: missing `gama_trace` / `gama_verify_gate` |
| `linux3` (after self-contained adapters fix, tag `v1.0-candidate.1`) | fixed main | validator 32/32 sigs, verify_clean ok, **25/25 tests OK** |

## Finding fixed

`scripts/adapters.py` depended on GAMA host modules (`/root/gamaos/gama_trace.py`, `gama_verify_gate.py`).
On a truly clean machine those modules do not exist, so 2 of 25 tests failed. Fix:
- local deterministic fallback for `_nums` and `trace_event` (`local_fallback` mode) when GAMA modules are absent;
- permission-safe check for `/root/gamaos` (non-root users on clean hosts cannot stat it);
- bundle remains self-contained; GAMA modules are used when present, otherwise fallback.
- regression: clean copy on linux3 without `/root/gamaos` now passes validator, signature check and 25/25 tests.
