# Memoria

<!-- L1: fatti stabili, condivisi via repo git (~/.agents) fra le macchine.
     Le voci promosse da memory_promote portano un marcatore "mem:<uid>".
     Tenere ogni voce su UNA riga breve: il dettaglio sta nella L2.
     Globale: ~/.agents/memory/MEMORY.md — Progetto: .agents/memory/MEMORY.md -->

## Decisioni

## Convenzioni

- **Chiusura task: decido io** — review finale del diff, commit e archive OpenSpec in autonomia; chiedo solo per requisiti ambigui o azioni distruttive. <!-- mem:5f2e83b9b4d02853 -->
- **Progetto default** — per lavoro su sistema e opencode: Linux `~/Documents/Defaul_Opencode_Project`, Mac `~/Documents/Default_Opencode_Project` (la grafia diverge: sul Mac c'è la "t"). <!-- mem:25f10d1852f22280 -->
- **Tipo di diagramma** — mappare il contenuto sul tipo adatto (sequence, state, ER, class, C4, architecture, gantt, timeline, quadrant, sankey, xychart, mindmap, journey, block); flowchart solo come ripiego. Matrice completa in L2. <!-- mem:cf700d4525dbeb4d -->
- **Risposte empiriche** — ogni affermazione porta valore + unità, base di confronto, finestra temporale, n e fonte; vietati aggettivi senza misura e medie senza dispersione. Se un numero sta in tabella non va in prosa. Dettagli: skill `visuals` §0. <!-- mem:446d134c251f57f3 -->
- **Mac: un solo Python, il 3.14** — `python3`/`pip3` → 3.14.10 (symlink manuali in `/opt/homebrew/bin`), keg 3.15 unlinked, `pip install` senza flag via `~/.config/pip/pip.conf`. Non rilanciare `brew link python@3.15`. <!-- mem:8bcb3bda675bb4bd -->
- **Memoria L1+L2 sincronizzata da sola** — `~/.agents/tools/mem-sync`: specchio `memory/global.ndjson` + fusione per `updated_at` + commit/pull/push. Timer ogni 2 min: `mem-sync.timer` (Linux), `com.user.mem-sync` (Mac). <!-- mem:7188fce7dd95f7a7 -->
- **Stile di risposta** — mai blocchi di testo: al massimo 2-3 frasi di fila, ogni elemento enumerato su una riga, riga vuota fra sezioni, titoli e sottotitoli; tabelle e diagrammi al posto della prosa, frasi complete. Dettagli in L2. <!-- mem:2f3564318d9cd88e -->
- **Grafica scelta dal contesto** — tabella colorata per i confronti, state/sequence per i processi, quadrant per i trade-off, sankey/pie per le quantità, xychart/sparkline per il tempo, mindmap/block per le gerarchie, timeline per le cronologie. Palette 🟢🟡🔴🔵, in mermaid solo via `classDef stroke`. <!-- mem:30c3f02be2ed3769 -->
- **Dopo un cambio: solo resoconto** — operazioni, file, verifica, intoppi; niente quattro blocchi quando il lavoro e' chiuso. As-is/to-be/processo/conseguenze solo dopo il resoconto e solo per cio' che resta da fare. Dettagli in L2. <!-- mem:813ef6a83f653fdd -->

## Trappole note

- **Pausa Syncthing prima di toccare i file condivisi** — su ENTRAMBE le macchine (`syncthing`, sul Mac `/opt/homebrew/bin/syncthing`), altrimenti vince la versione dell'altra e la tua finisce in `.sync-conflict-*`. <!-- mem:636298ead938bab1 -->
- **Mermaid: mai `fill` chiaro senza `color`** — testo del tema chiaro su fondo chiaro = 1.3:1, illeggibile. Enfasi con `stroke:#e03131,stroke-width:2px`; se serve il fill, sempre anche `color:#1e1e1e`. Verifica con `mmdc` da cache npx. <!-- mem:16334d13aa6b15e5 -->
- **Mac: bash 3.2 e PATH** — niente `EPOCHREALTIME`, `stat -c` è BSD (usare `wc -c`); `~/Library/Python/3.14/bin` e `/opt/homebrew/bin` non sono nel PATH via ssh. <!-- mem:4f040961aa7f639e -->
- **Syncthing fermo al 95% o con errori: dir con file ignorati** — se una dir è stata cancellata da un device ma sull'altro contiene file ignorati (`*.sync-conflict-*`), Syncthing non la rimuove. Serve il prefisso `(?d)` in `.stignore`. Nota: `.stignore` è **per device**, non si sincronizza. <!-- mem:6d5c5362f872641e -->

## Riferimenti

- **Client OpenCode: cosa sa mostrare** — mermaid (tutti i tipi), emoji native, HTML inline sanitizzato (`kbd`, `mark`, `details`), KaTeX (`$...$`, `\(...\)`, `$$...$$`). Non supportati: footnote, icone FontAwesome in mermaid. <!-- mem:52e3408dd1ea8b81 -->
- **Skill `visuals`** — regole visive per tutti gli agenti + `theme.json` + `mmdcheck` (lint `fill`/`\n`/etichette lunghe, render mmdc, contrasto del PNG). Uso: `~/.agents/skills/visuals/mmdcheck file.mmd`. <!-- mem:c4e7f724d8d178e4 -->
- **Skill `dashboards`** — 4 livelli: T0 HTML statico (283 ms), T1 DuckDB→JSON, T2 marimo, T3 Streamlit. Verifica: `bash tools/verify.sh all`. Dettagli e trappole nella skill. <!-- mem:3369c4a5964e2556 -->
- **Sync fra le macchine** — `~/.agents` via git (`git-sync-rs`), chezmoi via Syncthing (`chezmoi-sync`) applicato dai watcher, memoria con `mem-sync`. API Syncthing: https 8384, `X-API-Key` da `syncthing cli config gui apikey get`. <!-- mem:6304d860319a5012 -->
- **opencode-model-autoswitch: schedulazione a prova di giorno saltato** — opencode-model-autoswitch: garanzia giornaliera — Linux timer 08:15+20:00 con Persistent e OnBootSec=10min, macOS LaunchAgent StartCalendarInterval 08:15/20:15 + RunAtLoad; cache HTML se il sito non risponde, `opencode_bin` valida i candidati con `--version`; automazione OpenCode riparata a ogni run. Dettagli in L2. <!-- mem:e0b10c2e7fd92ac5 -->
- **opencode-model-autoswitch: scheduler di sistema, nessuna automazione OpenCode** — opencode-model-autoswitch: nessuna automazione OpenCode (rimossa, `--remove-automation`); scheduler solo systemd 08:15+20:00 con Persistent/OnBootSec e LaunchAgent StartCalendarInterval 08:15/20:15 + RunAtLoad; lo script avvia da sé `opencode service start` e scalda il catalogo con `opencode models`; CLI risolto via `pnpm root -g`; notifica a fine run. Dettagli in L2. <!-- mem:f1656b11e5f7e758 -->
