# Skills

Competenze riutilizzabili dagli agenti. Una sottocartella per skill, ciascuna con un file `SKILL.md`.
Stato al 2026-12-22: **55 skill** in `skills/`, più 4 di sistema fornite dall'app (`browser`,
`context7-mcp`, `opencode`, `report`).

## Skill scritte qui

| Skill | Cosa porta | Asset e riferimenti |
|---|---|---|
| `ui` | Interfacce per tool interni: scelta dello scheletro CSS, token e densità, brandizzazione, revisione misurata del contrasto | `../ui-kit/` (path relativi): CSS vendorizzati, token DTCG, font, sprite icone, template, `install.sh`; in `references/`: `DESIGN.md`, `anti-patterns.md`, `brand.md`, `review.md` |
| `infra-review` | Revisione read-only prima di applicare: Dockerfile e runtime, manifest Kubernetes, piani Terraform | `references/dockerfile.md`, `references/kubernetes.md`, `references/terraform.md` |
| `web-crawling` | Crawling di pagine web: `r.jina.ai` per i siti semplici, Crawl4AI locale (`crwl`) per quelli complessi, domanda all'utente prima di procedere | Crawl4AI in user-site, Chromium di Playwright |
| `rust-loop` | Verifica di una modifica Rust: fmt, clippy, test, combinazioni di feature, diff minimo | nessuno: usa il toolchain del progetto |
| `markitdown` | Conversione di documenti in Markdown: PDF, Office, HTML, EPUB, audio, URL | `markitdown` in user-site; scritta sopra la documentazione di [microsoft/markitdown](https://github.com/microsoft/markitdown), MIT |
| `diagrams` | Diagrammi di architettura in Python, resi con Graphviz e icone dei provider | `diagrams` in user-site, `dot`; scritta sopra la documentazione di [mingrammer/diagrams](https://github.com/mingrammer/diagrams), MIT |
| `obsidian` | Vault Obsidian dalla CLI ufficiale (`obsidian`) o dai tool MCP `obsidian_*`: lettura, ricerca, scrittura, proprietà, task, backlink, query `.base` | `references/cli.md` (help completo della CLI); server MCP in `~/.config/opencode/mcp/obsidian_server.py` |
| `datadog` | Monitor, metriche, tracce e log via MCP Datadog: lettura, creazione e aggiornamento dei monitor, mute e downtime, rinnovo automatico della credenziale OAuth | `../tools/ddctl` (CLI, solo stdlib) |
| `llm-wiki` | Wiki persistente composta dall'agente con operazioni ingest/query/lint, indice e log; mantiene sintesi con citazioni e regola di precedenza fra le fonti di conoscenza | `../wiki/{AGENTS.md,index.md,log.md}`; ispirata a karpathy/llm-wiki.md, citata nel `SKILL.md` |
| `tdd-seams` | Complemento a `test-driven-development` per dichiarare i seam pubblici sotto test senza modificare la skill lockata | nessuno; adattata da `mattpocock/skills` §Seams |

## Gestite da un lock esterno

| Skill | Fonte | Regola |
|---|---|---|
| `openspec`, `openspec-propose`, `openspec-apply-change`, `openspec-update-change`, `openspec-archive-change`, `openspec-sync-specs`, `openspec-explore` | Fission-AI/OpenSpec v2.2.0, in `.skill-lock.json` con hash per cartella | **Non si modificano e non si fondono**: un aggiornamento le sovrascrive e rompe il lock. Se una non serve si disabilita, non si unisce. |

## Routing: quale skill per quale richiesta

**Diagrammi** — tre strumenti, tre deliverable diversi:

| Serve | Skill |
|---|---|
| diagramma con le icone reali dei servizi (AWS, Azure, GCP, Kubernetes, on-prem), rigenerabile da uno script | `diagrams` |
| flusso, sequenza, ER, stato, C4, mindmap, timeline in un file `.mmd` | `mermaid` |
| file `.drawio` modificabile a mano nell'app desktop, con export PNG/SVG/PDF | `drawio` |

**Documenti** — leggere e produrre sono due lavori diversi:

| Serve | Skill |
|---|---|
| leggere il testo di un PDF, docx, xlsx, pptx, HTML, EPUB, audio, URL | `markitdown` |
| produrre o modificare un file Word, Excel, PowerPoint o PDF con la sua formattazione | `docx`, `xlsx`, `pptx`, `pdf` |

**Infrastruttura e UI** — una skill per area, con i dettagli nei riferimenti: `infra-review`
(Dockerfile, Kubernetes, Terraform) e `ui` (costruire, brandizzare, rivedere).

**UI e pagine pubbliche** — la regola sempre attiva è una riga L1 in `memory/MEMORY.md`
(«Orchestrazione UI»); qui la tabella di precedenza:

| Serve | Skill owner | Confine |
| --- | --- | --- |
| Nuova pagina pubblica o landing | `hallmark` | mai su tool interni/dashboard né su design esistente se non invocata per nome (`/hallmark redesign\|audit`) |
| Rifinitura (redline) di una schermata esistente | `unslop` | HTML, React, Next, Tailwind, interna o pubblica; non ricostruisce da zero |
| Nuovo progetto React/Next/Tailwind | `shadcn` | default con `components.json`; ponte con `ui-kit/DESIGN.md` e `tokens/tokens.tailwind.css`; mai con `astryx`, mai per tool interni/dashboard anche se hanno `components.json` |
| Tool interno, dashboard, tabella o form | `ui` / `dashboards` | contratto `ui-kit/DESIGN.md`; `hallmark` escluso |
| Grafici, diagrammi, leggibilità visiva | `visuals`, `diagram-design`, `mermaid`, `drawio` | palette e contrasto da `visuals` |
| Artifact HTML multi-componente | `web-artifacts-builder` | React 18 + Tailwind + shadcn/ui in un solo artifact |
| UI in streaming nella risposta | `generative-ui` | blocchi ```ui e `genui_page`, nessun gateway |

`astryx` (Meta, beta) **non è installato globalmente**: la sua skill descrive «qualsiasi UI» e
si attiverebbe su `ui`/`dashboards`/`hallmark`. Si adotta solo per-progetto in un'app React 19+
che lo scelga esplicitamente con `astryx init`, mai insieme a `shadcn`.

## Storia dei consolidamenti

| Data | Consolidamento | Motivo |
|---|---|---|
| 2026-11-25 | `humanizer` → `humanize-skills` | i 26 pattern con gli esempi prima/dopo sono diventati `humanize-skills/references/patterns-catalog.md`; la skill separata è stata rimossa. Il catalogo è diagnostico: non scavalca il gate "no-edit" né l'ordine di caricamento, e non si legge all'apertura |
| 2026-11-29 | `ui-internal` + `ui-brand` + `ui-review` → `ui` | violavano la regola di autonomia (si rimandavano a vicenda) e duplicavano i controlli `rg` sui pattern vietati. Ora: un corpo con i tre lavori, quattro riferimenti |
| 2026-11-29 | `container-hardening` + `k8s-manifest` + `terraform-plan` → `infra-review` | stessa forma di revisione read-only (rilievo = dove + gravità + patch), tre checklist distinte in riferimenti separati |

## Formato di SKILL.md

```markdown
---
name: nome-skill
description: Quando usare questa skill e cosa fa.
---

# Titolo

Istruzioni operative, passi, esempi e criteri di verifica.
```

## Regole

- La `description` deve spiegare **quando** la skill va caricata, non solo cosa fa.
- Le istruzioni devono essere verificabili e non ambigue.
- Una skill deve restare autonoma: non dipendere da altre skill non dichiarate. Se due skill si
  rimandano a vicenda per il flusso principale, sono una skill sola.
- Il corpo di `SKILL.md` resta corto: il dettaglio che serve solo in certi casi va in
  `references/` e si legge su richiesta.
- Una skill che ha dipendenze le dichiara in una sezione **Dipendenze**.

## Ricerca preventiva su GitHub

Prima di **creare** o **valutare** una skill, cercare su GitHub se ne esiste già una simile e affidabile.

1. Cercare repository e file `SKILL.md` pertinenti all'argomento.
2. Valutare l'affidabilità: manutenzione recente, numero di stelle, autore riconoscibile, istruzioni verificabili, assenza di dipendenze inutili.
3. Se esiste una skill affidabile, **usarla come punto di partenza** per la nuova skill, adattandola al contesto del progetto.
4. Se non esiste nulla di adatto, procedere da zero.
5. Citare nel `SKILL.md` la fonte di ispirazione, se la skill deriva da una esistente.

Non copiare ciecamente: verificare che le istruzioni siano corrette e adatte al contesto prima di adottarle.

## Skill di terze parti

Skill importate da repository esterni, non scritte in questa cartella. Vanno aggiornate riscaricandole dalla fonte; le uniche modifiche ammesse sono gli adattamenti marcati descritti qui sotto.

| Skill | Fonte | Licenza | Importata |
|---|---|---|---|
| `docx`, `pdf`, `pptx`, `xlsx` | [anthropics/skills](https://github.com/anthropics/skills) — cartella `skills/`, commit `e4bb5d9` | Apache 2.0 (`LICENSE.txt` in ogni skill) | 2026-11-25 |
| `drawio` | [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) — `plugins/claude-code/skills/drawio/` | Apache 2.0 | 2026-11-25 |
| `mermaid` | [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit) — `skills/mermaid-diagrams/` | MIT | 2026-11-25 |
| `humanize-skills` | [gencharitaci/humanize-skills](https://github.com/gencharitaci/humanize-skills) — `skills/humanize-skills/`, commit `a9f9748`; include `references/patterns-catalog.md`, ereditato dalla vecchia skill `humanizer` (MIT) | CC BY 4.0, © Adem Kurtipek (`LICENSE.md` incluso nella skill) | 2026-11-25 |
| `hallmark` | [Nutlope/hallmark](https://github.com/Nutlope/hallmark) — `skills/hallmark/`, commit `04977e15` | MIT (`LICENSE` incluso) | 2026-12-22 |
| `unslop` | [heydamir/unslop](https://github.com/heydamir/unslop) — `skills/unslop/`, commit `7b01aa91` | CC BY 4.0, © Damir Sokolovsky (`LICENSE.md` incluso) | 2026-12-22 |
| `shadcn` | [shadcn-ui/ui](https://github.com/shadcn-ui/ui) — `skills/shadcn/`, commit `b37b8de8` | MIT (`LICENSE.md` incluso) | 2026-12-22 |
| `create-verification-skill`, `maintain-verification-skill` | [cursor/plugins/tree/main/pstack](https://github.com/cursor/plugins/tree/main/pstack) — `skills/create-verification-skill/`, `skills/maintain-verification-skill/` | MIT | 2026-12-22 |

### Adattamenti per opencode

Le skill importate assumono l'ambiente dell'agente di origine: sandbox Anthropic, pacchetti "preinstallati", packaging per Claude/Cursor/OpenAI. Gli adattamenti stanno in blocchi marcati `<!-- adattamento-opencode: ... -->`, così dopo un aggiornamento upstream si trovano con `grep -rn adattamento-opencode skills/` e si riapplicano.

| Skill | Adattamento |
|---|---|
| `docx`, `pdf`, `pptx`, `xlsx` | Blocco `## Ambiente locale (opencode)` in testa al `SKILL.md`, che ha la precedenza sul resto: Python di Homebrew con le librerie in user-site, comando `pip` corretto (il `pip install` nudo risponde `externally-managed-environment`), moduli npm globali via `NODE_PATH`, binari reali (`soffice`, `pandoc`, `qpdf`, `pdftoppm`, `tesseract`), subagent di opencode al posto di quello citato dall'upstream. |
| `docx` | `scripts/comment.py` firma i commenti come `opencode` (iniziali `OC`) invece di `Claude`. |
| `drawio` | Descrizione senza l'eccezione "chat con resa inline" e senza i riferimenti a Claude Code/Codex/Copilot; paragrafo "Inline viewer first" sostituito con "No inline viewer" (la TUI di opencode non mostra diagrammi); esempi di formato senza i comandi slash `/drawio:drawio`; blocco ambiente con la CLI `drawio` del cask, Chrome per la conversione e rimando alla skill `mermaid`. |
| `mermaid` | `name` allineato alla cartella (`mermaid`); blocco ambiente con `mmdc` 12.2 (render, validazione, temi, modalità Markdown) e la nota che la resa inline non esiste; sezione "Exporting and Rendering" riscritta sui comandi locali. |
| `humanize-skills` | Nessun adattamento: è prompt-only, non richiama tool né percorsi di altri agenti. Aggiunto `LICENSE.md` per l'attribuzione richiesta dalla CC BY 4.0. |
| `hallmark` | Blocchi `<!-- adattamento-opencode: ... -->` e `<!-- provenienza: ... -->` in testa: description ristretta a pagine pubbliche/landing nuove e `/hallmark redesign\|audit` espliciti, `metadata.opencode/autoinvoke: "false"`, `requires: "binary:node>=18"`, sezione `## Dipendenze` (`puppeteer-core@26.3.0` installato in `~/.local/lib/node_modules` con `npm config set --user prefix "$HOME/.local"`; su Linux `CHROME_PATH` punta al Chromium di Playwright in cache). Core upstream conservato integrale: lo snellimento ipotizzato in T1 è stato scartato per non rompere i riferimenti incrociati fra flow, gates, temi e script. rimosso `agents/openai.yaml`. |
| `unslop` | Blocchi di adattamento e provenienza in testa: description come redline di schermate esistenti, `opencode/autoinvoke: "false"`, `requires: "binary:node>=18"`, `## Dipendenze` (`playwright`/Chromium solo per story video, non installati), `LICENSE.md` con attribuzione CC BY 4.0. rimosso `agents/openai.yaml`. |
| `shadcn` | Blocchi di adattamento e provenienza in testa: `allowed-tools` e `user-invocable: false` dichiarati non vincolanti in OpenCode, confine «mai tool interni/dashboard» anche con `components.json`, riga dinamica `!`npx shadcn@latest info --json`` sostituita da comando esplicito, ponte a `~/.agents/ui-kit/DESIGN.md` e `tokens/tokens.tailwind.css`, `## Dipendenze` (Node ≥20.18.1, CLI non installata in autonomia), divieto coesistenza con `astryx`. rimosso `agents/openai.yml`. |
| `create-verification-skill`, `maintain-verification-skill` | Blocchi `<!-- provenienza: ... -->` e `<!-- adattamento-opencode: ... -->` in testa: path di generazione upstream (Cursor) rimappato a `<progetto>/.agents/skills/verify-<app>/`, evidenza e test sotto `test/` (singolare) con richiamo a `ui-gate` e alla regola «un file, una responsabilità», `description` con trigger al posto di `disable-model-invocation`, `explore`/`builder-worker` al posto del `Task` di Cursor; `references/feature-map-example/` copiata integralmente per non rompere il link interno. |
| tutte | `validate-skill.py` nella radice del repo verifica il formato opencode: `SKILL.md` presente, frontmatter con `name` e `description`, `name` uguale al nome della cartella (l'ID di opencode viene dal path), nessun residuo di packaging per altri agenti, link relativi esistenti, nessun path di un'altra macchina. Uso: `python3 validate-skill.py [cartella ...]`. |

## Dipendenze

Se una skill richiede strumenti, librerie o pacchetti non presenti nell'ambiente:

1. **Non installare nulla in autonomia.**
2. Verificare prima se esiste un'alternativa senza dipendenze (es. libreria standard).
3. Se la dipendenza è necessaria, **chiedere il permesso all'utente** prima di installarla, indicando: nome del pacchetto, comando di installazione e motivo.
4. Se l'utente nega il permesso, usare l'alternativa disponibile oppure segnalare che l'operazione non è eseguibile.

Ogni skill che ha dipendenze deve dichiararle in una sezione **Dipendenze** del proprio `SKILL.md`, con il comando di installazione per i sistemi supportati.

### Python: user-site, niente venv

Le librerie si installano con `pip` in **user-site**: niente venv, niente `uv`/`uvx` (regola di
macchina, vale per tutti i pacchetti passati e futuri). Gli script finiscono nel bin dell'utente, che
è già nel `PATH`.

| Macchina | Interprete | Dove finiscono pacchetti e script |
|---|---|---|
| Linux | `python3` (3.15 di sistema) | `~/.local/lib/python3.15/site-packages`, script in `~/.local/bin` |
| macOS | `/opt/homebrew/bin/python3.14` | `~/Library/Python/3.14/lib/python/site-packages`, script in `~/Library/Python/3.14/bin` (nel `PATH` da `~/.zshrc`) |

Pacchetti comuni alle due macchine (Linux: `python3 -m pip install --user …`; macOS:
`/opt/homebrew/bin/python3.14 -m pip install --user --break-system-packages …`):

```bash
openpyxl pandas python-docx python-pptx Pillow defusedxml 'markitdown[all]' \
pypdf pdfplumber reportlab pypdfium2 pytesseract pdf2image diagrams crawl4ai
```

Due eccezioni, solo Linux con Python 3.15: installare prima `lxml==6.2.0` (la 6.2.1 non ha wheel
cp315 e chiederebbe `libxml2-devel`) e usare `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` per far
compilare `fastuuid`, che altrimenti si ferma su `pyo3` ("maximum supported version 3.14"). Su
macOS le wheel cp314 esistono per entrambi e non serve nulla. Dettagli in
`web-crawling/SKILL.md`.

### Binari di sistema

| Cosa | macOS | Linux |
|---|---|---|
| `pandoc`, poppler (`pdftoppm`, `pdftotext`, `pdfimages`), `qpdf`, `tesseract`, `libreoffice`, `graphviz` (`dot`), `drawio` | installati (Homebrew/cask) | **mancano** tranne `dot`; servono `sudo dnf install pandoc poppler-utils qpdf tesseract libreoffice` |
| `hadolint`, `podman`/`docker` | — | presenti (`hadolint`, `podman`, `docker`) |
| `kubectl`, `helm`, `kubeconform`, `terraform` | — | **mancano**: si installano dal repo del vendor, non da `dnf` |
| npm globali (`docx`, `pptxgenjs`, `pdf-lib`, `@mermaid-js/mermaid-cli`) | installati (`NODE_PATH=/opt/homebrew/lib/node_modules`); `puppeteer-core@26.3.0` e `playwright@1.66.1` in `/opt/homebrew/lib/node_modules`, `ffmpeg` 9.1_1, Chrome `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`, Chromium Playwright v1260 in `~/Library/Caches/ms-playwright` | non installati; `puppeteer-core@26.3.0` e `playwright-core@1.66.1` in `~/.local/lib/node_modules` (prefix utente, `/usr/local/lib/node_modules` EACCES; bin `playwright` occupato da Python → usare `NODE_PATH="$(npm root -g)"`), `ffmpeg` di sistema, `CHROME_PATH` a Chromium Playwright v1260 |

Conseguenza da tenere presente: su Linux le quattro skill documento funzionano per la parte Python
(`python-docx`, `openpyxl`, `pypdf`, `pdfplumber`, `reportlab`, `pypdfium2`, `pytesseract`), ma i
loro script che chiamano `soffice`, `pandoc`, `pdftoppm` o `qpdf` falliscono finché quei pacchetti
non vengono installati. `infra-review` e `web-crawling` funzionano su entrambe.

Verify 2026-12-22: `shadcn@4.24.1` e `@astryxdesign/cli@0.7.32` eseguiti con successo in progetti fittizi sotto `/tmp/opencode` (Node Linux v22.23.4, Mac v26.15.1); `shadcn init --base base --preset nova --template vite` ha generato `components.json` + componenti, `astryx init` ha scritto `AGENTS.md` e `GEMINI.md` **solo nella cartella del progetto** e `astryx doctor` ha dato 11 pass / 0 fail. CLI installate globalmente su Linux (`~/.local/bin`, prefix `~/.local`) e Mac (`/opt/homebrew/bin`) il 2026-12-22; la guida agente globale di `astryx` è stata rimossa su entrambe con `astryx init --user --remove-agents`.
