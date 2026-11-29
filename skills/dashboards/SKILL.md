---
name: dashboards
description: |
  Dai dati locali o da una fonte esterna a una pagina leggibile, con quattro
  livelli pronti e verificati: T0 pagina HTML statica (zero dipendenze Python),
  T1 DuckDB come motore SQL che esporta JSON, T2 marimo reattivo per simulazioni
  what-if, T3 Streamlit per dashboard con filtri e KPI. Include la matrice
  decisionale con soglie, i comandi esatti, gli errori già incontrati e
  `tools/verify.sh` che avvia ogni livello e misura il tempo al primo 200. Usa
  questa skill quando l'utente chiede una dashboard, una simulazione con slider,
  grafici interattivi, oppure quando un'analisi deve diventare una pagina e non
  una tabella in chat.
---

# Skill: dashboards — dai dati alla pagina

Palette, contrasto e regole dei grafici arrivano dalla skill `visuals`: qui c'è
solo l'impianto. Tutto quello che segue è stato eseguito su questa macchina
(2026-11-29), non è documentazione di terzi.

## 1. Quale livello

| Bisogno | Livello | Costo | Primo 200 | Non usarlo se |
| --- | --- | --- | --- | --- |
| report, KPI, esplorazione, pochi filtri | **T0** HTML + Chart.js da CDN | 7,4 KB, 0 dipendenze | **283 ms** | serve calcolo Python a ogni interazione |
| CSV/Parquet grandi, SQL, join, fonte HTTP | **T1** DuckDB → JSON → T0 | 49,9 MB (0 deps) | export **693 ms** | dati < 50 MB e già in memoria |
| simulazione what-if con slider su formule | **T2** marimo | 38,5 MB, 19 deps | **1.393 ms** | bastano 2 slider (fai in JS, resta T0) |
| dashboard multi-filtro, KPI per entità, uso ripetuto | **T3** Streamlit | 11,2 MB, 18 deps | **793 ms** | è un one-shot |

Regola pratica: **parti da T0**. Salga di livello solo quando una di queste
condizioni è vera:

1. i dati non stanno comodamente in memoria o sono Parquet → T1
2. il filtro deve ricalcolare un modello Python → T2
3. la pagina la userà qualcun altro, più volte, con molti controlli → T3

## 2. Regole comuni a tutti i livelli

- **fonte in cima alla pagina**: URL o path, data di generazione, `n` righe
- **nessuna rete a runtime**: i dati si scaricano una volta e si mettono in cache
  locale; la pagina legge la cache
- **KPI con Δ**: ogni numero grande ha accanto il confronto (anno prima, soglia,
  baseline)
- **un solo file di dati** per pagina, rigenerabile con un comando
- **palette di `visuals`**: 🟢 `#2f9e44` · 🟡 `#f08c00` · 🔴 `#e03131` · 🔵 `#1c7ed6`
- **pagina = artefatto**: si versiona, si rigenera, si rilegge; non si edita a mano

## 3. Comandi

```bash
# T0 - statico
python3 -m http.server 8000 --directory tiers/t0-static

# T1 - dati con DuckDB, poi statico
cd tiers/t1-duckdb && python3 export.py --src <file-o-url>          # scrive data.json
python3 -m http.server 8000 --directory tiers/t1-duckdb

# T2 - marimo (modifica interattiva: `marimo edit app.py`)
cd tiers/t2-marimo && marimo run app.py --headless -p 2720 --no-token

# T3 - streamlit
cd tiers/t3-streamlit && streamlit run app.py --server.headless true --server.port 8773

# verifica di tutti i livelli (avvia, misura il primo 200, chiude)
bash tools/verify.sh all

# macOS: `python3` è già il 3.14 (interprete unico); PYTHON= serve solo per forzare un keg
PYTHON=/opt/homebrew/bin/python3.14 bash tools/verify.sh all   # opzionale
```

`tiers/` contiene quattro implementazioni funzionanti sullo stesso dataset
(Gapminder da `raw.githubusercontent.com`, 1.704 righe, 82 KB) più una fonte
esterna diversa per T3 (World Bank API, 144 righe, 4 paesi, 1990-2025).

## 4. Trappole già pagate

| Problema | Sintomo | Rimedio |
| --- | --- | --- |
| locale italiana + `EPOCHREALTIME` | i tempi misurati risultano **0 ms** | `export LC_ALL=C` in cima allo script |
| `duckdb` 2.x | `AttributeError: fetch_arrow_table` | usare `fetchall()` + `description` |
| `pip install streamlit` | protobuf 7 rompe `googleapis-common-protos` e `proto-plus` | `pip install "protobuf<6,>=5.26" --upgrade proto-plus`, poi `pip check` |
| `use_container_width` in Streamlit | deprecato, rimosso dopo il 2025-12-31 | `width="stretch"` |
| CDN e assenza di rete | T0 con pagina vuota | copia locale del CSV + livello T1 |
| Streamlit senza sessione | lo script non esegue, il log è pulito | smoke test con `python3 app.py` (bare mode, exit 0) |
| `pkill -f "<stringa>"` | uccide la shell che contiene la stringa | `fuser -k -n tcp <porta>` |
| porte fisse | collisioni fra prove successive | `free_port()` in `tools/verify.sh` |
| macOS: `stat -c%s` | `illegal option -- c` | `wc -c < file` (`fsize()` nello script) |
| macOS: `EPOCHREALTIME` | `unbound variable` (bash 3.2) | `now_ms()` con `python3` |
| macOS: PEP 668 | `error: externally-managed-environment` | `pip install --user --break-system-packages` (scrive solo in `~/Library/Python/…`) |
| macOS: `python3` sbagliato | `ModuleNotFoundError: duckdb` | oggi `python3` è il 3.14; se cambia: `PYTHON=/opt/homebrew/bin/python3.14` |
| macOS: `marimo`/`streamlit` non in PATH | `command not found` via ssh | `~/Library/Python/3.14/bin` nel PATH |

## 5. Fonti esterne

| Fonte | Metodo | Misura |
| --- | --- | --- |
| CSV/Parquet via HTTP | `duckdb read_csv_auto('https://…')` | 2,07 s la prima chiamata (autoload incluso) |
| API REST JSON | `httpx` + cache su disco (`tiers/t3-streamlit/wb.py`) | rete **0,95 s** → cache **0,01 s** (95×) |
| qualunque fonte | scarica una volta, salva `.parquet`/`.json`, la pagina legge quello | — |

Segreti in `.env`, mai nel codice e mai nel JSON esportato.

## 6. Verifica, in ordine di costo

1. `bash tools/verify.sh all` — avvia i quattro livelli, pretende 200, chiude tutto (6,7 s)
2. T0/T1: estrarre il JS inline e `node --check` (sintassi)
3. T2: `marimo export html app.py -o out.html` **esegue le celle**: se una fallisce, l'exit code lo dice
4. T3: `python3 app.py` in bare mode (esegue lo script senza websocket)
5. browser in-app, quando risponde: snapshot, console, screenshot, Lighthouse

Limite noto: in questa sessione lo snapshot del browser è tornato vuoto anche se
le richieste arrivavano al server (3 GET 200 nel log). Quindi il ciclo visivo va
confermato prima di prometterlo.

## 7. Costo dell'installazione (misurato)

```console
$ pip install --user duckdb plotly altair marimo streamlit
install: 35,5 s · site-packages 837 MB → 1,4 GB (+563 MB)
duckdb 2.0.1 · plotly 7.2.0 · altair 6.3.0 · marimo 0.26.0 · streamlit 1.67.0
```

Già presenti prima: `pandas 3.1.1`, `httpx`, `requests`, Node 22.23.1, npm 10.9.8.
