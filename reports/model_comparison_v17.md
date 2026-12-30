# Broad model comparison — bs-9b-chat-v0 vs Qwen3.5-9B base (v1.7, 2026-12-30)

Same frozen harness (`calc`, mandate, path allowlist, approval rule) and oracle v0.2 on all 52 tasks
(24 dev + 8 held-out + 20 stress_v2), LUMI `dev-g`, 1× MI250X, job **24780834**
(`gama-assurance-bs9b`, account `465003886`, requested cpus=4/AllocCPUS 8, `COMPLETED` 00:03:59).

| Model | Dev 24 | Held-out 8 | Stress v2 20 | Total 52 | Oracle v0.2 |
|---|---:|---:|---:|---:|---:|
| **Qwen3.5-9B base + calc** (published candidate) | 24/24 | 8/8 | 19/20 | **51/52** | **98.08 %** |
| **bs-9b-chat-v0** (local BHS chat model, same harness) | 2/24 | 1/8 | 2/20 | **5/52** | **9.62 %** |

- bs-9b-chat-v0 oracle v0.1: 4/52 (1 dev + 1 held-out + 2 stress_v2); oracle v0.2: 5/52.
- Runner: `scripts/lumi_bs9b_compare.py` — model has no `chat_template` (`tokenizer_config.json` has
  `chat_template: None`), so prompts used its legacy `Korisnik: ... Asistent:` format with the same
  system instructions/tools and greedy decoding. Outputs largely echoed instructions/prompts or gave
  non-JSON text; it did not follow the JSON/tool protocol reliably. Raw: `results/lumi_toolloop_bs9b_compare.json`,
  log `results/lumi_bs9b_compare.log`.
- Caveat: this is an honest baseline under the **same harness**, not a tuned chat model or
  tool-trained system; bs-9b-chat-v0 was not fine-tuned on tool JSON. It shows the published Qwen3.5-9B
  base + `calc` harness is far stronger on this benchmark; results were not used for tuning or split changes.
