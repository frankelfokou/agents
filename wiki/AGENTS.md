# Schema della wiki

Questa directory è una wiki markdown mantenuta dall'agente (pattern `llm-wiki`, ispirato a karpathy/llm-wiki.md). `~/.agents/wiki/` è un repo git di testi sincronizzato fra le macchine con `git-sync-rs`: non richiede Obsidian né indici vettoriali alla scala attuale.

## Livelli e proprietà

| Livello | Path | Proprietario | Regola |
|---|---|---|---|
| Fonti grezze | `~/Documents`, note, repo, URL | umano | immutabili, sorgente di verità |
| Wiki | `~/.agents/wiki/` | agente | pagine, indice, log, cross-reference |
| Schema | `~/.agents/wiki/AGENTS.md` | umano + agente | questo file, aggiornato quando evolve il workflow |

## Precedenza fra le fonti di conoscenza

| Fonte | Contiene | Precedenza |
|---|---|---|
| `~/.agents/memory/MEMORY.md` (L1) + `global.db` (L2) | fatti stabili, convenzioni, decisioni, trappole | vince su convenzioni e regole di comportamento |
| `~/.agents/wiki/` | sintesi composta, confronti, mappe di dominio, contraddizioni segnalate | vince per domande di dominio che richiedono più fonti |
| Grafo `understand` / `.ua` | struttura e relazioni del codice | vince per «chi tocca cosa» in un repo |
| `~/.agents/skill-observations/` | metodologia e attrito delle skill | vince per il miglioramento delle skill |

La wiki cita le convenzioni L1 senza duplicarle. Un contrasto fra pagina wiki e fatto L2 è segnalato con path e data, mai risolto in silenzio.

## Struttura

| Path | Ruolo |
|---|---|
| `index.md` | catalogo per categoria (entità, concetti, fonti, confronti, sintesi): link, sommario di una riga, data |
| `log.md` | registro cronologico append-only di ingest, query e lint |
| `<slug>.md` | una pagina per entità, concetto, confronto o sintesi; titolo H1, frontmatter opzionale con `tags`, `sources`, `updated` |

## Workflow

- **Ingest:** leggi la fonte → aggiorna le pagine toccate e l'indice → segnala le contraddizioni con citazioni → appendi `## [YYYY-MM-DD] ingest | <titolo>` a `log.md` → proponi in memoria L2/L1 le convenzioni stabili.
- **Query:** leggi `index.md` prima di cercare → rispondi con citazioni → se il risultato è riutilizzabile, archivialo come nuova pagina e appendi `## [YYYY-MM-DD] query | <titolo>`.
- **Lint:** controlla contraddizioni, affermazioni superate, pagine orfane, concetti senza pagina, link mancanti e lacune; riporta path e riga, senza riscritture massive.

`log.md` resta parseabile con `grep "^## \[" log.md | tail -5`. Ogni numero riporta unità, base di confronto, finestra temporale, n e fonte.
