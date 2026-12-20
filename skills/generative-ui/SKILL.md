---
name: generative-ui
description: >-
  UI composta in streaming nelle risposte OpenCode: blocchi ```ui (outline) per
  elementi dentro la risposta, artefatti OpenUI Lang per pagine interattive.
  Usare quando l'utente chiede di mostrare dati, stato, tabelle, form o un
  pannello interattivo nella risposta o in un artefatto. Nessun gateway esterno.
---

# generative-ui

Due formati, una regola di instradamento.

| Richiesta | Cosa scrivi | Dove |
| --- | --- | --- |
| Elemento dentro la risposta (stato, confronto, mini-flusso, chat) | blocco ```` ```ui ```` | nella risposta |
| Pagina interattiva, dashboard, dataset, grafico, vista con stato | OpenUI Lang | artefatto: stub `artifact_create` → `artifact_update` con `spec.openui` |

## Blocchi ```ui (chat)

- 19 parti, indentazione 2 spazi, toni `{done} {risk} {proposal} {working} {accent}`.
- Budget: 120 righe, 4 frame annidati, 32 parole per riga.
- Catalogo ed esempi: `references/outline.md`; testo upstream: `references/rune-ui-upstream.md`.

## Artefatti (pagina interattiva)

- Sequenza e stub: `references/artifact-openui.md`.
- Sintassi OpenUI Lang: `references/openui-system-prompt.md` (84 componenti).
- Nessun gateway, nessuna API key: la pagina rende il sorgente già scritto.
