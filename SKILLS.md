# Skills

Competenze riutilizzabili dagli agenti. Una sottocartella per skill, ciascuna con un file `SKILL.md`.

## Skill scritte qui

| Skill | Cosa porta | Asset esterni |
|---|---|---|
| `ui-internal` | Interfacce per tool interni: scelta dello scheletro CSS, regole di densità, anti-pattern, checklist | `../ui-kit/` (mirato dalla skill con path relativi): CSS vendorizzati, token DTCG, font, sprite icone, template, `install.sh` |
| `ui-brand` | Brandizzazione: ricerca e verifica degli asset ufficiali, estrazione palette, generazione di brand.css, logo, marchio e icone | `../ui-kit/brand/` : `fetch.py`, `build.py`, una cartella per brand con `brand.json` |
| `ui-review` | Revisione misurata di una pagina: contrasto reale chiaro/scuro, densità, pattern vietati, sfondo del canvas | nessuno: usa il browser in-app e `rg` |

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
- Una skill deve restare autonoma: non dipendere da altre skill non dichiarate.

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
| `markitdown` | [microsoft/markitdown](https://github.com/microsoft/markitdown) — skill scritta qui sopra la documentazione ufficiale, non copiata da terzi | MIT (MarkItDown) | 2026-11-25 |
| `drawio` | [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) — `plugins/claude-code/skills/drawio/` | Apache 2.0 | 2026-11-25 |
| `mermaid` | [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit) — `skills/mermaid-diagrams/` | MIT | 2026-11-25 |
| `diagrams` | [mingrammer/diagrams](https://github.com/mingrammer/diagrams) — skill scritta qui sopra la documentazione ufficiale | MIT (diagrams) | 2026-11-25 |
| `humanize-skills` | [gencharitaci/humanize-skills](https://github.com/gencharitaci/humanize-skills) — `skills/humanize-skills/`, commit `a9f9748`; include `references/patterns-catalog.md`, ereditato dalla vecchia skill `humanizer` (MIT) | CC BY 4.0, © Adem Kurtipek (`LICENSE.md` incluso nella skill) | 2026-11-25 |

### Adattamenti per opencode

Le skill importate assumono l'ambiente dell'agente di origine: sandbox Anthropic, pacchetti "preinstallati", packaging per Claude/Cursor/OpenAI. Gli adattamenti stanno in blocchi marcati `<!-- adattamento-opencode: ... -->`, così dopo un aggiornamento upstream si trovano con `grep -rn adattamento-opencode skills/` e si riapplicano.

| Skill | Adattamento |
|---|---|
| `docx`, `pdf`, `pptx`, `xlsx` | Blocco `## Ambiente locale (opencode, macOS)` in testa al `SKILL.md`, che ha la precedenza sul resto: Python 3.14 di Homebrew con le librerie in user-site, comando `pip` corretto (il `pip install` nudo risponde `externally-managed-environment`), moduli npm globali via `NODE_PATH`, binari reali (`soffice`, `pandoc`, `qpdf`, `pdftoppm`, `tesseract`), subagent di opencode al posto di quello citato dall'upstream. |
| `docx` | `scripts/comment.py` firma i commenti come `opencode` (iniziali `OC`) invece di `Claude`. |
| `humanizer` → `humanize-skills` | Consolidata il 2026-11-25: i 26 pattern con gli esempi prima/dopo sono diventati `humanize-skills/references/patterns-catalog.md` (provenienza e licenza MIT dichiarate in testa al file), la skill separata è stata rimossa. Il catalogo è diagnostico: non scavalca il gate "no-edit" né l'ordine di caricamento, e non viene letto all'apertura. |
| `drawio` | Descrizione senza l'eccezione "chat con resa inline" e senza i riferimenti a Claude Code/Codex/Copilot; paragrafo "Inline viewer first" sostituito con "No inline viewer" (la TUI di opencode non mostra diagrammi); esempi di formato senza i comandi slash `/drawio:drawio`; blocco ambiente con la CLI `drawio` del cask, Chrome per la conversione e rimando alla skill `mermaid`. |
| `mermaid` | `name` allineato alla cartella (`mermaid`); blocco ambiente con `mmdc` 12.2 (render, validazione, temi, modalità Markdown) e la nota che la resa inline non esiste; sezione "Exporting and Rendering" riscritta sui comandi locali. |
| `diagrams` | Scritta ex novo per opencode: API verificata sulla versione installata (0.25.1), `show=False` obbligatorio, `scripts/nodes.py` per esplorare i nodi dei provider. |
| `humanize-skills` | Nessun adattamento: è prompt-only, non richiama tool né percorsi di altri agenti. Aggiunto `LICENSE.md` per l'attribuzione richiesta dalla CC BY 4.0. |
| tutte | `validate-skill.py` nella radice del repo verifica il formato opencode: `SKILL.md` presente, frontmatter con `name` e `description`, `name` uguale al nome della cartella (l'ID di opencode viene dal path), nessun residuo di packaging per altri agenti, link relativi esistenti, nessun path di un'altra macchina. Uso: `python3 validate-skill.py [cartella ...]`. |

## Dipendenze

Se una skill richiede strumenti, librerie o pacchetti non presenti nell'ambiente:

1. **Non installare nulla in autonomia.**
2. Verificare prima se esiste un'alternativa senza dipendenze (es. libreria standard).
3. Se la dipendenza è necessaria, **chiedere il permesso all'utente** prima di installarla, indicando: nome del pacchetto, comando di installazione e motivo.
4. Se l'utente nega il permesso, usare l'alternativa disponibile oppure segnalare che l'operazione non è eseguibile.

Ogni skill che ha dipendenze deve dichiararle in una sezione **Dipendenze** del proprio `SKILL.md`, con il comando di installazione per i sistemi supportati.

### Ambiente Python di questa macchina

Il `python3` di sistema (3.9, EOL) non basta: le skill documento richiedono ≥3.10. Il PATH in `~/.zshrc` mette davanti `/opt/homebrew/opt/python@3.14/libexec/bin` (Python 3.14 di Homebrew), e i pacchetti sono installati in user-site con `--user --break-system-packages`, **senza venv**:

```bash
python3 -m pip install --user --break-system-packages \
  openpyxl pandas python-docx python-pptx Pillow lxml defusedxml \
  'markitdown[all]' pypdf pdfplumber reportlab pypdfium2 pytesseract pdf2image diagrams
```

Binari di sistema installati con Homebrew: `pandoc`, `poppler` (`pdftoppm`, `pdftotext`, `pdfimages`), `qpdf`, `tesseract` (OCR), `libreoffice` (`soffice`), `graphviz` (`dot`), `drawio` (cask draw.io Desktop, CLI per convertire ed esportare). Pacchetti npm globali: `docx`, `pptxgenjs`, `pdf-lib`, `@mermaid-js/mermaid-cli` (`mmdc`).
