---
name: llm-wiki
description: Use when accumulating knowledge across sources or sessions, when asked to ingest a document into the wiki, query the compiled knowledge base, or lint it for contradictions, stale claims and orphan pages.
---

<!-- provenienza: ispirata a karpathy/llm-wiki.md (gist 442a6bf555914893e9891c11519de94f, 2026-04-04), adattata 2026-12-22 -->

# LLM Wiki

Mantiene una wiki persistente in `~/.agents/wiki/`: pagine markdown interlinkate che stanno fra le fonti grezze e le risposte. La conoscenza viene compilata una voltainc .e tenuta aggiornata a ogni nuova fonte, invece di essere riscoperta da zero a ogni domanda.

## Tre livelli

| Livello | Path | Proprietario | Regola |
|---|---|---|---|
| Fonti grezze | `~/Documents`, note, repo, URL, gist | umano | immutabili: si leggono, non si modificano |
| Wiki | `~/.agents/wiki/` | agente | crea e aggiorna pagine, indice, log, cross-reference |
| Schema | `~/.agents/wiki/AGENTS.md` | umano + agente | convenzioni, workflow, precedenza fra le fonti di conoscenza |

## Precedenza fra le quattro fonti di conoscenza

| Fonte | Contiene | Quando vince |
|---|---|---|
| `~/.agents/memory/MEMORY.md` (L1) + `global.db` (L2) | fatti stabili, convenzioni, decisioni, trappole | sempre per Convenzioni, Decisioni e Regole di comportamento |
| `~/.agents/wiki/` | sintesi composta con citazioni alle fonti raw | per spiegazioni, confronti, mappe di un dominio e contraddizioni segnalate |
| Grafo `understand` / `.ua` | struttura del codice, dipendenze, rotates | per domande «chi tocca cosa» su un repository |
| `~/.agents/skill-observations/` | metodologia e attrito delle skill | per miglioramenti delle skill, non per fatti di dominio |

La wiki **non duplica** le convenzioni L1: le cita e rimanda. Se una pagina wiki e un fatto L2 contrastano, la pagina segnala il conflitto con path e data invece di sovrascrivere il fatto.

## Operazioni

### Ingest

1. Leggi la fonte grezza e individua entità, concetti, affermazioni e dati con unità e finestra temporale.
2. Aggiorna le pagine esistenti toccate dalla fonte (spesso 5–10 pagine) e crea solo le pagine mancanti che hanno contenuto proprio.
3. Segnala esplicitamente le contraddizioni con la conoscenza già presente, citando path e data di entrambe le parti; non risolverle in silenzio.
4. Aggiorna `index.md` (una riga per pagina: link, sommario di una riga, categoria) e appendi una voce a `log.md` con prefisso `## [YYYY-MM-DD] ingest | <titolo>`.
5. Se la fonte contiene una convenzione o decisione stabile di comportamento, proponi la promozione in memoria L2/L1 invece di tenerla solo in wiki.

### Query

1. Leggi prima `~/.agents/wiki/index.md`, poi le pagine rilevanti: l'indice evita embedding e RAG fino a ~100 fonti.
2. Rispondi con citazioni alle pagine wiki e, per i dati, alle fonti raw.
3. Se la risposta produce un confronto, un'analisi o una connessione riutilizzabile, **archiviala come nuova pagina wiki** e aggiorna `index.md` e `log.md` (`## [YYYY-MM-DD] query | <titolo>`). Le esplorazioni compongono la base come gli ingest.

### Lint

Su richiesta o periodicamente, controlla e riporta: contraffazioni fra pagine, affermazioni superate da fonti più recenti, pagine orfane senza link in ingresso, concetti citati senza pagina, cross-reference mancanti, lacune colmabili con una ricerca. Ogni rilievo porta path, riga e proposta concreta; non riscrivere l'intera wiki in un colpo solo.

## Formato del log

`log.md` è append-only e parseabile con `grep "^## \[" log.md | tail -5`. Prefissi ammessi: `ingest`, `query`, `lint`.

## Dipendenze

Nessuna: solo file markdown in `~/.agents/wiki/`, già sincronizzati via `git-sync-rs` con `~/.agents`. `qmd` (ricerca ibrida BM25/vettoriale locale, CLI e MCP) diventa utile solo oltre ~100 fonti; non installarlo in autonomia.
