# Independent reproduction — šta treba i šta ne treba

## Nivo 1 — verifikacija dokaza (CPU, bez grafike) ✅ ovo je „nezavisna reprodukcija“ za objavu

Treća strana **ne treba GPU, ne treba privatni ključ, ne treba model weights**.
Dovoljno je skinuti release bundle i pokrenuti:

```bash
bash scripts/reproduce.sh
```

Šta radi (sve CPU, ~1 s):
- provjeri 10 valid + 10 rejected mandata i 32 LUMI runa kroz `validate_bundle.py` (šeme, hash chain, `clean_success`, `evidence_chain_head`);
- provjeri Ed25519 potpise svih 32 lanca javnim ključem `keys/release_ed25519.pub.pem` (32/32);
- provjeri sha256 raw LUMI JSON izlaza i task fajlova;
- **ponovo izračuna oracle v0.2 skor iz sačuvanih raw izlaza** (24/24 dev, 8/8 held-out) i uporedi sa tvrdnjama;
- provjeri held-out manifest sha256 `c03fa8f5…`;
- provjeri `release_manifest.json` hashove;
- provjeri da u release tree nema privatnih ključeva;
- pokrene 25 unit testova.

Ako sve prođe: `ok: true`, `valid_mandates: 10`, `lumi: {ok: true, n_runs: 32, sig_ok: 32}`, `37/37 OK` (current v1.4; 25/25 at v1.0 candidate milestone).
Ovo je već testirano na čistoj kopiji staging tree-a (`/tmp/opencode/thirdparty_check`).

## Nivo 2 — ponovno pokretanje modela (GPU, opciono, teže)

Ako želiš da nezavisna strana **ponovo izvrši inferenciju** (ne samo verifikuje sačuvane dokaze):
- potreban je GPU sa dovoljno VRAM (model je 19.3 GB bf16; 1× MI250X je dovoljan; Kaggle T4×2 je tijesno/sporo);
- potreban je isti model `qwen3.5-9b` (Apache-2.0 weights) i isti harness/oracle v0.2, greedy;
- na LUMI: `dev-g`, `--account=project_465003886`, `--gpus-per-node=1`, `--cpus-per-task=4` (nikad CPU particija);
  dev 24 + held-out 8 traje ~8 min GPU ukupno (naši jobovi: 6:42 i 1:56).
- Rezultat replikacije se objavljuje kao **zaseban replication run**; held-out se ne koristi za tuning.

**Za objavu v1.0 kandidata Nivo 1 je dovoljan i obavezan; Nivo 2 je opciona eksterna validacija.**
Ne moraš uključivati sopstvenu grafiku za Nivo 1.


## Current check (v1.4, clean linux3 without `/root/gamaos` or `cbor2`)

`bash scripts/reproduce.sh` → validator `ok: true` (LUMI 32/32, online 32/32 + attestation, local SCITT 32/32,
external TS anchor leaf 95094 + 32 statements leaves 95095–95126), `verify_clean` `ok: true`, **37/37 tests OK**.
