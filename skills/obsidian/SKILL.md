---
name: obsidian
description: >-
  Vault Obsidian (`GDrive-Pro/Obsidian`) gestito dalla CLI ufficiale `obsidian`
  o dai tool MCP `obsidian_*`: leggere, cercare, creare e aggiornare note,
  proprietà e task, seguire backlink, interrogare i file `.base`, convertire in
  Markdown gli allegati.
---

# Obsidian

Il vault si governa da fuori in due modi, con lo stesso motore sotto: la **CLI ufficiale**
`obsidian` (Obsidian ≥ 1.15, socket Unix) e il **server MCP `obsidian`**, che è un wrapper
di quella CLI. Nessuno dei due legge il filesystem: entrambi chiedono all'app aperta, quindi
rispettano l'indice, i link, le query dei `.base` e il linter del vault.

## Prerequisiti (verifica prima di dire che non funziona)

1. Obsidian è **aperto** su questa macchina: `obsidian vault info=name` deve stampare il nome
   del vault, non `The CLI is unable to find Obsidian...`.
2. La CLI è nel `PATH` (`~/.local/bin/obsidian` su Linux, flatpak). Override: `OBSIDIAN_CLI`.
3. Più vault aperti: `OBSIDIAN_VAULT=<nome>` per fissare il target.

```bash
obsidian version            # >= 1.15
obsidian vault              # name, path, files, folders, size
obsidian vaults verbose     # tutti i vault noti
```

## Sintassi della CLI

```bash
obsidian <comando> chiave=valore chiave=valore     # flag = chiave sola
obsidian read path="Databases/Reviews/00-Daily Tracking/2026-06-01.md"
obsidian search query="Weekly Review" limit=5 format=json
obsidian append path=nota.md content="riga" heading="Sezione"   # \n e \t nei valori
```

- `path=` è il percorso **esatto** dalla radice del vault (`folder/nota.md`).
- `file=` risolve per **nome**, come un wikilink: comodo, ambiguo se due note si chiamano uguale.
- `file`/`path` omessi = file attivo nella UI. Non usarlo: il file attivo cambia.
- L'elenco completo dei comandi sta in `references/cli.md`.

## Trappole

| Sintomo | Causa | Cosa fare |
|---|---|---|
| exit code 0 con `Error: ...` su stdout | la CLI esce 0 anche sugli errori | controllare il prefisso `Error:` nell'output, non `$?` |
| `No tasks found.` / `No headings found.` | risultato vuoto, non errore | riportarlo come "nessun risultato" |
| `Active file is not a base file: ...` | comandi che ignorano `path=` (`base:views`) usano la UI | passare `path=` dove è supportato, altrimenti dedurre le view dal file |
| frontmatter riformattato dopo la scrittura | linter attivo su salvataggio e su modifica file | rileggere la nota dopo averla scritta |
| commit inatteso nel vault | `obsidian-git` committa e pusha ogni minuto | non sorprendersi di un `git log` che cambia da solo |
| `Moved to trash` | `delete` senza `permanent` va in `.trash/` (ignorata da git) | `permanent` solo se richiesto esplicitamente |
| `.obsidian/types.json` modificato | `property:set` registra il tipo della proprietà nuova | è atteso: il file è versionato |
| file > 10 MB | hook `pre-commit` del vault converte in Git LFS | non committare allegati grandi senza motivo |

## Scrivere note

Ordine di preferenza:

1. **Templater** per una nota nuova con struttura (Review, progetti):
   `cli(["templater:create-from-template", "template=Toolkit/Templates/Reviews/Daily Tracking.md", "file=Databases/Reviews/00-Daily Tracking/2026-06-02.md"])`.
2. `create_note` per una nota vuota o con contenuto.
3. `update_note` (`append`/`prepend`, con `heading=`) per aggiungere a una nota esistente.
   La CLI non sa riscrivere un file intero: per quello `create_note(..., overwrite=True)`.
4. Riscrittura ampia e ragionata: `edit`/`write` sul file, **poi** rilettura con `read_note`
   per vedere come il linter ha sistemato il frontmatter.

Dopo ogni scrittura: rileggere la nota e guardare `git -C . status --short` del vault.

## Regole del vault

Il contratto (nomi dei file Review, wikilink quotati nello YAML, filtro delle dashboard `.base`,
note di `Databases/Labels/` vuote, `strictLineBreaks`) sta in `AGENTS.md` del vault: vale anche
quando scrivi via CLI. Il comando `obsidian` non aggira quelle regole, le rompe più in fretta.

Non toccare `.obsidian/` a mano (config e plugin vendorizzati) e non lanciare
`Toolkit/generator_script.js`: riscrive i file col solo frontmatter.

## Mappatura richiesta → strumento

| Serve | Tool MCP | CLI |
|---|---|---|
| info vault | `vault_info` | `vault` |
| elenco file/cartelle | `list_files`, `folders` | `files`, `folders` |
| ricerca testo | `search` (`context=True` per le righe) | `search`, `search:context` |
| leggere una nota | `read_note` | `read` |
| titoli | `note_outline` | `outline` |
| link e backlink | `note_links` | `links`, `backlinks` |
| tag | `list_tags` | `tags` |
| proprietà | `list_properties`, `set_property` | `properties`, `property:set`, `property:remove` |
| task | `list_tasks`, `update_task` | `tasks`, `task` |
| dashboard `.base` | `list_bases`, `query_base` | `bases`, `base:query` |
| creare | `create_note` | `create` |
| aggiungere testo | `update_note` | `append`, `prepend` |
| spostare / cancellare | `move_note`, `delete_note` (`confirm=True`) | `move`, `delete` |
| tutto il resto | `cli` | qualunque comando |

## Dipendenze

- Obsidian ≥ 1.15 aperto, con la CLI abilitata; `obsidian` nel `PATH` o `OBSIDIAN_CLI`.
- Il server MCP usa il venv `~/.local/share/opencode-mcp/venv` (`chezmoi apply` lo crea).
- Per convertire PDF/allegati in Markdown: skill `markitdown`.
