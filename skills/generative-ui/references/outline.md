# Blocchi ```` ```ui ```` (outline)

Formato nativo del Desktop di OpenCode; la TUI lo rende con il plugin del progetto.
Testo upstream completo: `rune-ui-upstream.md` (vendored da `/Applications/OpenCode.app/Contents/MacOS/OpenCode --ui-skill`, 5.595 byte, 2026-12-20, macOS).

## Regole

- Ogni riga non vuota inizia col nome di una parte del catalogo.
- Indentazione: 2 spazi per livello (mai tab).
- Budget: **120 righe**, **4 frame annidati**, **32 parole per riga**.
- Colore solo con parole di tono tra graffe: `{done}` `{risk}` `{proposal}` `{working}` `{accent}`
  (varianti: ship, merged, after, works, pass, fixed, live, landed, built, ok, yes, on; blocked, broken, bug, fail, error, warning, danger, revert, no; hold, draft, plan, next, pending, waiting, todo, review, decide; running, building; primary, pick, recommended).
- Nessuna dimensione in pixel, nessun colore esadecimale, nessuna parte inventata.

## Catalogo (19 parti)

| Sintassi | Figli | Disegna |
| --- | --- | --- |
| `row` | qualsiasi | figli affiancati; su schermo stretto si impilano |
| `col` | qualsiasi | figli in colonna |
| `box [Titolo]` | qualsiasi | riquadro con titolo |
| `screen [Titolo]` | qualsiasi | finestra desktop |
| `phone [Titolo]` | qualsiasi | cornice telefono |
| `arrow` | nessuno | freccia dal figlio prima al successivo |
| `title Parole` | nessuno | intestazione breve |
| `text Parole` | nessuno | frase |
| `item {tono} Etichetta · dettaglio` | nessuno | riga con segno di stato |
| `kv Etichetta: {tono} valore · dettaglio` | nessuno | fatto etichetta/valore |
| `say Chi {how}: parole` | solo `tools` | riga di chat |
| `tools a, b` | nessuno | strumenti usati dalla riga di chat |
| `from Nome` | nessuno | intestazione di un thread |
| `toggle {on\|off} Etichetta` | nessuno | interruttore |
| `button [primary] Etichetta` | nessuno | pulsante |
| `field [Segnaposto]` | nessuno | campo di testo |
| `chips a, b, c` | nessuno | etichette brevi |
| `rule` | nessuno | linea di separazione |

## Esempi validi

```ui
box Riepilogo
  kv Test: {done} 11 superati
  kv Lint: {done} 0 rilievi
  item {proposal} Deploy · in attesa
```

```ui
row
  box Prima
    text Un solo formato per risposta
  arrow
  box Dopo
    text UI resa in streaming
```

```ui
phone Chat
  say Ada {how}: pronto il riepilogo
    tools grep, read
  say Tu: perfetto
  rule
  button [primary] Apri artefatto
```

Tutti e tre passano `lintOutline` (test `outline.test.mjs`).
