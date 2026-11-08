---
name: Stile dei file Markdown
description: Regole di formattazione per ogni file .md — niente a capo scritti a mano, un paragrafo per riga, rientro solo dove è struttura. Usare quando si scrive, si rivede o si riformatta documentazione.
applyTo: '**/*.md'
---

# Stile dei file Markdown

Gli a capo li mette l'editor, non chi scrive. La larghezza di una riga non è un'informazione: è il risultato di come la si guarda.

## Regole

- Un **paragrafo** sta su una riga sola, anche se supera le cento colonne.
- Una **voce di elenco** sta su una riga sola: non si indenta la continuazione con due spazi.
- **Tabelle**: una riga per riga, separate da `|`; niente spazi aggiunti per allineare il sorgente.
- **Frontmatter YAML e blocchi di codice**: restano come sono, rientro compreso. Lì il rientro è sintassi, non impaginazione.
- Una sola riga vuota fra i blocchi, nessuna riga vuota in testa o in coda al file.
- Niente **due spazi finali** per forzare un a capo: se serve una riga nuova, è un paragrafo nuovo.
- Vale anche per `AGENTS.md`, `README.md`, i file in `docs/`, `SKILL.md` e i file in `instructions/`.

## Perché

Un a capo scritto a mano non è contenuto, è una scelta di visualizzazione. Con il tempo fa tre danni: cambiare una parola riscrive tre righe nel diff, le parole si spezzano in punti diversi a ogni revisione, e i rientri sembrano struttura dove non c'è. Chi legge ha già il wrapping dell'editor.

## Come verificare

Lo script condiviso controlla e, se serve, sistema:

```bash
python3 ~/.agents/hooks/normalizza-markdown.py --check docs/*.md
python3 ~/.agents/hooks/normalizza-markdown.py docs/*.md
```

`--check` esce con 1 se trova file da normalizzare, così si può usare prima di un commit. Senza opzioni sistema i file sul posto; `--dry` mostra il diff senza scrivere. Lo script è idempotente e non tocca codice, tabelle e frontmatter.

Quando si scrive un documento nuovo la regola non va applicata a posteriori: si scrive già un paragrafo per riga.
