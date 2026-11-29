# Memoria

<!-- L1: fatti stabili, condivisi via repo. Le voci promosse da memory_promote
     portano un marcatore "mem:<uid>" e non vanno riscritte a mano.
     Globale: ~/.agents/memory/MEMORY.md — Progetto: .agents/memory/MEMORY.md -->

## Decisioni

## Convenzioni

- **Chiusura task: decidere senza consultare** — L'utente vuole che l'agente decida da solo quando un task e' chiuso: review finale del diff, commit e archive OpenSpec in autonomia, senza chiedere conferma. Chiedere solo per requisiti ambigui o azioni distruttive. <!-- mem:5f2e83b9b4d02853 -->
- **Progetto default per sistema e opencode** — cartella di lavoro per ogni operazione su sistema e opencode stesso (config, skill, agenti, memoria, debug) quando il task non appartiene a un altro repo. Paths: Linux `~/Documents/Defaul_Opencode_Project` (`/home/frankel/Documents/Defaul_Opencode_Project`), macOS `~/Documents/Default_Opencode_Project` (`/Users/frankel/Documents/Default_Opencode_Project`) — attenzione, la grafia diverge: sul Mac c'è la "t". Al 2026-11-29 entrambe esistono e sono vuote (no git, no `.agents/`). <!-- mem:25f10d1852f22280 -->
- **Stile di risposta: schematico, elenchi, mermaid, flusso lineare** — L'utente vuole risposte leggibili a colpo d'occhio: elenchi puntati al posto dei paragrafi, tabelle per i confronti, diagrammi mermaid per flussi/sequenze/gerarchie, grassetto sui termini chiave. Flusso del discorso lineare: contesto -> cosa -> verifica -> resta aperto, senza digressioni. Prosa solo per i "perche'" che un elenco non regge. Da applicar ... <!-- mem:f019b201adc5b0c6 -->
- **Scelta del tipo di diagramma: matrice contenuto -> tipo** — **Diagrammi: scegliere il tipo, non solo flowchart** — Mappare il contenuto sul tipo adatto: sequence (interazioni nel tempo), state (cicli di vita), ER (dati), class (modelli), C4/architecture-beta (architettura), gantt/timeline (piani), quadrant (trade-off), sankey (flussi di quantità), xy (metriche), mindmap (scomposizioni), gitGraph, journey, block, requirement. Flowchart solo come ripiego. Pe ... <!-- mem:cf700d4525dbeb4d -->
- **Risposte empiriche: ogni affermazione con misura, fonte e base di confronto** — **Risposte empiriche: dati prima delle opinioni** — Ogni affermazione porta valore + unità, base di confronto, finestra temporale, n e fonte (comando/path/file), più l'incertezza se c'è; sequenza affermazione → misura → fonte → caveat. Vietati aggettivi senza misura, percentuali senza base, medie senza dispersione. Se un numero sta in tabella non va in prosa: preferire tabelle con Δ assoluto e %,  ... <!-- mem:446d134c251f57f3 -->
- **Mac: python3 unico = 3.14.10 (symlink manuale, 3.15 unlinked)** — **Mac: un solo Python, il 3.14** — `python3`/`pip3` in `/opt/homebrew/bin` puntano a **3.14.10** con symlink manuali (`python3 -> python3.14`, `pip3 -> pip3.14`); il keg python@3.15 è unlinked (ansible continua a funzionare via path assoluto). I pacchetti utente stanno in `~/Library/Python/3.14/…`. `~/.config/pip/pip.conf` (chezmoi) imposta `user = true` e, solo su darwin, `break-system-packages = ... <!-- mem:8bcb3bda675bb4bd -->
- **Memoria L1+L2 sincronizzata in automatico: mem-sync + timer su entrambe le macchine** — **Memoria L1+L2 sincronizzata in automatico** — `~/.agents/tools/mem-sync` (python stdlib): esporta il DB L2 in `memory/global.ndjson`, importa quello di origin con fusione per `updated_at`, poi commit/pull/push. Timer ogni 2 min: `mem-sync.timer` su Linux, `com.user.mem-sync` su Mac. La L1 viaggia con git; il pull di mem-sync tiene allineate anche le skill. <!-- mem:7188fce7dd95f7a7 -->






## Trappole note

- **Pausa Syncthing: percorsi reali e cosa succede se non la fai** — Pausa Syncthing su ENTRAMBE le macchine prima di toccare file condivisi: Linux `syncthing`, macOS `/opt/homebrew/bin/syncthing` (non e' in PATH via ssh). Senza pausa la versione dell'altra macchina vince e la tua finisce in `.sync-conflict-*.tmpl`. <!-- mem:636298ead938bab1 -->
- **Mermaid: mai fill chiaro senza color esplicito (testo illeggibile su dark)** — **Mermaid: mai `fill` chiaro senza `color`** — `style X fill:#ffe0e0` da solo lascia il testo del tema (chiaro su dark) → contrasto 1.3:1, illeggibile. Evidenziare con `stroke:#e03131,stroke-width:2px` (legge su chiaro e scuro); se serve il fill, sempre `fill:...,color:#1e1e1e`. Testo più grande con `%%{init: {'themeVariables': {'fontSize':'20px'}}}%%`. Verifica con `mmdc` dalla cache npx (`.npm/_ ... <!-- mem:16334d13aa6b15e5 -->
- **Mac: python3 e' unico, il 3.14** — Vedi la convenzione «Mac: un solo Python, il 3.14»: `python3`/`pip3` → 3.14.10, keg 3.15 unlinked, `pip install` senza flag grazie a `~/.config/pip/pip.conf`. Restano valide le note su bash 3.2 (`EPOCHREALTIME` assente, `stat` BSD) e sui binari di `~/Library/Python/3.14/bin` e `/opt/homebrew/bin` fuori dal PATH di ssh. <!-- mem:4f040961aa7f639e -->



## Riferimenti
- **Elementi visivi supportati dal client: emoji, HTML inline, mermaid, KaTeX** — Mermaid tutti i tipi (anche block-beta, architecture-beta, sankey, xychart); emoji native (anche nei label mermaid); HTML inline sanitizzato (`kbd`, `mark`, `sub`, `sup`, `details`/`summary`, `progress`); **formule KaTeX** con `$...$`, `\(...\)`, `$$...$$` (katex 0.18.11 nel markdown worker, `trust:false`). Non supportati: footnote markdown, icone FontAwesome in mermaid. Palette semantica fissa: 🟢 ok, 🟡 attenzione, 🔴 rotto, 🔵 info, in mermaid con `classDef ... stroke`. Compatti: barre `████░░`, sparkline `▁▂▃▅▇`, alberi `├──`. Un marcatore per riga. Dettagli L2: `52e3408dd1ea8b81`. <!-- mem:52e3408dd1ea8b81 -->
- **Skill `visuals` con mmdcheck e theme.json: dove sta e come si usa** — **Skill `visuals` + `mmdcheck`** — `~/.agents/skills/visuals/` contiene le regole visive condivise da tutti gli agenti (`SKILL.md`), il tema di riferimento (`theme.json`) e `mmdcheck`, che valida un diagramma prima della consegna (lint `fill` senza `color`, `\n` nei label, etichette lunghe + render mmdc + contrasto globale del PNG). Uso: `~/.agents/skills/visuals/mmdcheck file.mmd`, exit 1 se c'è  ... <!-- mem:c4e7f724d8d178e4 -->
- **Skill `dashboards`: 4 livelli, comandi, costi e trappole verificate** — **Skill `dashboards`: 4 livelli pronti** — `~/.agents/skills/dashboards/`: T0 HTML statico (7,4 KB, 0 deps, 283 ms), T1 DuckDB→JSON (export 693 ms), T2 marimo reattivo (1.393 ms), T3 Streamlit + cache API (793 ms). Avvio verificato con `bash tools/verify.sh all` (6,7 s, 4/4 verdi). Installati duckdb/plotly/altair/marimo/streamlit in user-site (+563 MB). Trappole: `export LC_ALL=C` per i tempi, `fe ... <!-- mem:3369c4a5964e2556 -->
- **Come si sincronizzano le due macchine: git per ~/.agents, Syncthing per chezmoi** — **Sync fra le macchine** — `~/.agents` è un repo git (`frankelfokou/agents`) tenuto allineato da `git-sync-rs.service` su Linux (commit auto + push); la memoria L2 (`memory/global.db`) è volutamente locale, viaggia solo la L1 `MEMORY.md`. `~/.local/share/chezmoi` viaggia con Syncthing (`chezmoi-sync`) e viene applicato da `chezmoi-watcher` (Linux) e `com.chezmoi.watcher` (Mac). Il timer `chezmoi-p ... <!-- mem:6304d860319a5012 -->
