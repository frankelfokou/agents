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
- **Mac: un solo Python, il 3.14** — `python3`/`pip3` → 3.14.10 con symlink manuali in `/opt/homebrew/bin`; keg 3.15 presente ma unlinked (niente wheel cp315 per crawl4ai); pip legge `~/Library/Application Support/pip/pip.conf`, non `~/.config`. Dettagli in L2. <!-- mem:7bcd7658373d3f52 -->
- **Memoria L1+L2 sincronizzata da sola** — `~/.agents/tools/mem-sync` + timer ogni 2 min su entrambe le macchine; dettagli e trappole in L2 (`8e4485765473103d`).
- **Stile di risposta** — mai blocchi di testo: **massimo 3 frasi per capoverso, anche su riga singola**, ogni elemento enumerato su una riga, riga vuota fra sezioni, titoli e sottotitoli; tabelle e diagrammi al posto della prosa e **ogni confronto in tabella, mai in prosa**; numeri con unità e n. Dettagli in L2. <!-- mem:00a659cca87db500 -->
- **Grafica scelta dal contesto** — tabella colorata per i confronti, state/sequence per i processi, quadrant per i trade-off, sankey/pie per le quantità, xychart/sparkline per il tempo, mindmap/block per le gerarchie, timeline per le cronologie. Palette 🟢🟡🔴🔵, in mermaid solo via `classDef stroke`. <!-- mem:30c3f02be2ed3769 -->
- **Dopo un cambio: solo resoconto** — operazioni, file, verifica, intoppi; niente quattro blocchi quando il lavoro e' chiuso. As-is/to-be/processo/conseguenze solo dopo il resoconto e solo per cio' che resta da fare. Dettagli in L2. <!-- mem:813ef6a83f653fdd -->
- **mem-sync non è più un client git: uno specchio per macchina** — solo `git-sync-rs` committa `~/.agents`; `mem-sync` scrive `memory/global.<host>.ndjson` (un file per macchina, nessun conflitto) e legge `origin/main` in sola lettura. Lock in `$TMPDIR`, mai nel repo; `mem-sync audit` verifica la coerenza DB↔specchi↔L1 ed esce 1 se è rotta. <!-- mem:8e4485765473103d -->
- **Nelle risposte: prima il diagramma, poi il mezzo** — scegli lo strumento che rende meglio il concetto (`mermaid`, `diagram-design`, `diagrams`, `drawio`) e solo dopo adattane la consegna: mermaid inline in chat, immagine nel pannello laterale del browser quando il concetto chiede l'editoriale, `![](x.svg)` nei documenti. In chat tema scuro di `visuals/theme.json` e `classDef` **solo `stroke`**: un `color:` rende l'etichetta illeggibile sul fondo scuro. ≤10 nodi, una figura per concetto, `mmdcheck` prima di consegnare. <!-- mem:eb839c84d3387454 -->
- **diagram-design: payload npx, dichiarazione chezmoi** — i file in `~/.agents/skills/diagram-design` li scrive solo npx (lock `~/.agents/.skill-lock.json`, committato e sincronizzato via git); chezmoi porta solo l'installer `run_onchange_after_install-diagram-design.sh.tmpl`, mai i 6,5 MB di file, perché `~/.agents` non è chezmoi-managed e un apply riscriverebbe gli aggiornamenti. Il brand sta in `~/.agents/diagram-design/profiles/<slug>.md` e `~/.diagram-design` è un symlink relativo a `.agents/diagram-design`, creato da chezmoi: la skill lo trova al percorso che pretende e il file viaggia con git. <!-- mem:9210875ed9687187 -->
- **Problemi ricorrenti: dalla terza sessione pianificazione avversaria obbligatoria** — Problemi ricorrenti: dalla terza sessione scatta la pianificazione avversaria. Primo comando `~/.agents/tools/adversarial-plan note <topic>`; se `triggered:true` il plugin inietta il protocollo (fatti → PLAN-B → PLAN-A del planner + critica → correzioni incrociate → comparativa → `CONSENSUS: YES`) e non si implementa prima del consenso; chiusura con `consensus <topic> --plan <PLAN-FINAL.md>`. <!-- mem:7e685df30eeff459 -->
- **Tipo di presentazione** — Deck .pptx nuovo con QA → presentation-skill; modifica/estrazione .pptx esistente → pptx; presentazione web/HTML o pptx→web → frontend-slides; poster/arte statica → canvas-design. Confine fuori dai payload (npx-clean): le descrizioni collidono, decide questa riga. <!-- mem:14c2481578f189cd -->
- **Risposta come artifact** — Analisi/confronti/processi/dati → pagina interattiva (artifact nativo `artifact_create`, fallback tab browser in-app); chat = solo sommario. Produttori: archify (proactive), ui-kit/dashboards, frontend-slides, canvas-design, web-artifacts-builder, diagram-design. Brand: `ui-kit/DESIGN.md`; archify senza update-check di rete. <!-- mem:8c46f4941ad8c1b8 -->
- **Mappa del codice** — App tua → floorplan (mappa + health check + recent work); codebase da studiare fino alle funzioni → understand-anything (grafo .ua, onboarding, diff, domini); da comunicare → archify. Pipeline: capire con floorplan/understand → archify renderizza l'artefatto. Ask bar floorplan senza CLI claude/codex: le domande passano dall'agente in chat. <!-- mem:70dabbca8f6c9aeb -->







## Trappole note

- **Pausa Syncthing prima di toccare i file condivisi** — su ENTRAMBE le macchine (`syncthing`, sul Mac `/opt/homebrew/bin/syncthing`), altrimenti vince la versione dell'altra e la tua finisce in `.sync-conflict-*`. <!-- mem:636298ead938bab1 -->
- **Mermaid: mai `fill` chiaro senza `color`** — testo del tema chiaro su fondo chiaro = 1.3:1, illeggibile. Enfasi con `stroke:#e03131,stroke-width:2px`; se serve il fill, sempre anche `color:#1e1e1e`. Verifica con `mmdc` da cache npx. <!-- mem:16334d13aa6b15e5 -->
- **Mac: bash 3.2 e PATH** — niente `EPOCHREALTIME`, `stat -c` è BSD (usare `wc -c`); `~/Library/Python/3.14/bin` e `/opt/homebrew/bin` non sono nel PATH via ssh. <!-- mem:4f040961aa7f639e -->
- **Syncthing fermo al 95% o con errori: dir con file ignorati** — se una dir è stata cancellata da un device ma sull'altro contiene file ignorati (`*.sync-conflict-*`), Syncthing non la rimuove. Serve il prefisso `(?d)` in `.stignore`. Nota: `.stignore` è **per device**, non si sincronizza. <!-- mem:6d5c5362f872641e -->
- **MEMORY.md è condivisa: merge=union la rende a prova di promozione simultanea** — due macchine che promuovono insieme non si bloccano: `memory/MEMORY.md merge=union` in `~/.agents/.gitattributes`, tiene entrambe le righe. La L1 resta **un file unico condiviso**; la divisione per host riguarda solo lo specchio L2. <!-- mem:9d398ebb9e221ace -->
- **opencode: credential.value multi-linea in opencode.db = 500 su models/provider** — la tabella si tiene su una riga con i trigger `credential_compact_ins/upd` (`json(NEW.value)` nella stessa scrittura); rete di sicurezza `tools/opencode-cred-guard` ogni minuto, che ripara e ricrea i trigger. Fix manuale: `update credential set value=json(value) where instr(value,char(10))>0;` + `opencode service restart`. Dettagli in L2 (`f5626a1b384b0849`). <!-- mem:461b573987a5a6a4 -->
- **context7: stato MCP per-directory congelato dopo un blackout DNS, si sblocca solo col restart** — context7 lo inietta il plugin, non `mcp.servers`; lo stato è **per directory** e un `ENOTFOUND` di un blackout DNS resta congelato (nessuna API di reconnect, `touch` inutile): si sblocca solo con `opencode service restart`. Diagnosi: `opencode api GET /api/mcp -H "x-opencode-directory: <path>"`, più affidabile di `opencode mcp list`. <!-- mem:ab2b1344f21e8bf6 -->
- **OpenCode non scopre SKILL.md annidati: le sotto-skill non esistono** — una cartella con `SKILL.md` è *una* skill e dentro non si cerca altro (verificato: probe in `references/` non annunciato). "Sotto-skill" impossibili: il progressive disclosure si fa con file di reference letti con `read` (sample di max 10 path, mai caricati da soli) o con dispatch `skill(id=...)`. <!-- mem:f0f00d669dc74648 -->


## Riferimenti

- **Client OpenCode: cosa sa mostrare** — mermaid (tutti i tipi), emoji native, HTML inline sanitizzato (`kbd`, `mark`, `details`), KaTeX (`$...$`, `\(...\)`, `$$...$$`). Non supportati: footnote, icone FontAwesome in mermaid. <!-- mem:52e3408dd1ea8b81 -->
- **Skill `visuals`** — regole visive per tutti gli agenti + `theme.json` + `mmdcheck` (lint `fill`/`\n`/etichette lunghe, render mmdc, contrasto del PNG). Uso: `~/.agents/skills/visuals/mmdcheck file.mmd`. <!-- mem:c4e7f724d8d178e4 -->
- **Skill `dashboards`** — 4 livelli: T0 HTML statico (283 ms), T1 DuckDB→JSON, T2 marimo, T3 Streamlit. Verifica: `bash tools/verify.sh all`. Dettagli e trappole nella skill. <!-- mem:3369c4a5964e2556 -->
- **Sync fra le macchine** — `~/.agents` via git (`git-sync-rs`), chezmoi via Syncthing (`chezmoi-sync`) applicato dai watcher, memoria con `mem-sync`. API Syncthing: https 8384, `X-API-Key` da `syncthing cli config gui apikey get`. <!-- mem:6304d860319a5012 -->
- **opencode-model-autoswitch: scheduler di sistema, nessuna automazione OpenCode** — opencode-model-autoswitch: nessuna automazione OpenCode (rimossa, `--remove-automation`); scheduler solo systemd 08:15+20:00 con Persistent/OnBootSec e LaunchAgent StartCalendarInterval 08:15/20:15 + RunAtLoad; lo script avvia da sé `opencode service start` e scalda il catalogo con `opencode models`; CLI risolto via `pnpm root -g`; notifica a fine run. Dettagli in L2. <!-- mem:f1656b11e5f7e758 -->
