---
name: ui-brand
description: |
  Brandizzare su richiesta un'interfaccia costruita con il kit ui-internal:
  cercare online gli asset ufficiali di un marchio (logo, colori, font),
  verificarne la licenza, estrarre la palette dai file scaricati e generare
  brand.css con logo, marchio quadrato e icone. Usa questa skill quando
  l'utente chiede di applicare un brand a un progetto, di "farlo somigliare a"
  un'azienda, o di creare logo e icone quando non esistono online.
---

# ui-brand — brandizzare il kit

Un brand si applica con tre file generati, non con un restyling a mano:
`brand.css` (override dei token), gli asset (logo, marchio, icone) e
`contrast.md` (misura). Le regole di densità restano quelle di
[ui-internal](../ui-internal/SKILL.md): un brand cambia i colori, non la
leggibilità.

## Percorso

| Cosa | Dove |
|---|---|
| Generatori | [../../ui-kit/brand/fetch.py](../../ui-kit/brand/fetch.py), [../../ui-kit/brand/build.py](../../ui-kit/brand/build.py) |
| Schema e regole | [../../ui-kit/brand/README.md](../../ui-kit/brand/README.md) |
| Esempio completo | [../../ui-kit/brand/posteitaliane/brand.json](../../ui-kit/brand/posteitaliane/brand.json) |
| Installazione con brand | [../../ui-kit/install.sh](../../ui-kit/install.sh) con `--brand` |

## Flusso

1. **Cerca le fonti ufficiali**, in quest'ordine: sito del brand (pagina
   "brand", "press kit", "media"), Wikimedia Commons (spesso ha l'SVG del
   logo), CSS del sito (per la palette digitale). Mai un'immagine trovata a
   caso su un motore di ricerca: serve un file con una provenienza citabile.
2. **Annota la licenza** per ogni file: un logo è un marchio registrato, non
   un asset libero. Se la licenza non è chiara, scrivilo e non usarlo in
   produzione.
3. **Scarica** mettendo gli URL in `sources[]` del `brand.json`, poi:
   ```bash
   python3 ~/.agents/ui-kit/brand/fetch.py <brand>/brand.json
   ```
   `fetch.py` rifiuta schemi non http(s), content-type non immagine/font e file
   oltre 2 MiB, e scrive `assets/SOURCES.md` con URL, data e sha256.
4. **Estrai i colori dai file**, non a occhio:
   ```bash
   grep -oiE '#[0-9a-f]{6}' <brand>/assets/logo.svg | sort | uniq -c | sort -rn
   ```
   I più frequenti sono i colori del marchio. Se serve la palette digitale,
   cerca gli esadecimali nel CSS del sito con `webfetch` e `rg -o`.
5. **Compila `colors`** nel `brand.json`: di norma bastano `accent`,
   `accentFg`, `accentHover`, `focus` per tema chiaro e scuro. I ruoli di stato
   restano semantici.
6. **Genera**:
   ```bash
   python3 ~/.agents/ui-kit/brand/build.py <brand>/brand.json --strict
   ```
   Esce 1 se `accentFg`/`accent` o `text`/`bg` sono sotto 4.5:1. In quel caso
   si corregge il colore, non la soglia.
7. **Installa** nel progetto:
   ```bash
   bash ~/.agents/ui-kit/install.sh <pico|tabler|franken> ./progetto --brand <brand>/brand.json
   ```
8. **Guarda il risultato** in un browser, tema chiaro e scuro. Se non puoi
   aprire un browser, dillo: il contrasto misurato non sostituisce l'occhio.

## Se il marchio non esiste online

Non inventare un logo aziendale e non usare un'emoji. Usa `mark`:
```json
"mark": { "letters": "AB", "bg": "#0047bb", "fg": "#ffffff", "radius": 6 }
```
Produce `mark.svg` e `favicon.svg`: quadrato, sigla, colore d'accento. Per icone
mancanti, aggiungi voci a `icons[]` con path SVG su griglia 24×24, stroke 2,
`currentColor` — così si adattano al tema senza duplicati.

## Regole

- Un brand **non** cambia densità, raggi oltre 6px, ombre o gradienti: se il
  materiale del brand li prevede, applicali solo al logo, non all'interfaccia.
- Non copiare il sito del brand: si prendono i colori e il logo, non il layout.
- Non inserire font commerciali senza licenza: resta su Inter e dichiaralo.
- Ogni brand nuovo è una cartella con il suo `brand.json`, non una modifica a
  `brand.css` scritta a mano.
