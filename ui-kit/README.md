# ui-kit

Asset del kit UI per tool interni, usati dalla skill `ui-internal`
(`skills/ui-internal/SKILL.md`). Questa cartella non è una skill: è la
dotazione che la skill descrive.

```
bases.json catalogo delle basi: licenza, provenienza, peso, adatta a (verificato)
bases/     pico, franken, tabler, primer, patternfly (+fonts), carbon — tutti vendorizzati
decide.py  sceglie la base progetto per progetto, con i motivi
demo.py    genera tutte le pagine brandizzate + index.html + audit.html
templates/ dashboard.html (tabella), list-detail.html (elenco + dettaglio)
fonts/     Inter + JetBrains Mono variable, woff2 + LICENSE-OFL.txt
icons/     tabler-sprite.svg (19 icone, <symbol id="i-...">)
tokens/    base.json + semantic.json (DTCG) + build.py + tokens.css generato
templates/ dashboard.html (pagina di riferimento, già conforme a DESIGN.md)
base.css   densità, hairline, mono, componenti minimi
install.sh installa il kit in <progetto>/ui/
brand/     brandizzazione: fetch.py, build.py, una cartella per brand
```

## Dipendenze per macchina

Il kit viaggia con `~/.agents` (git), ma due cose sono locali alla macchina:

| Cosa | Linux | macOS |
|---|---|---|
| `resvg` (solo per i PNG: favicon, apple-touch, logo@3x) | binario statico in `~/.local/bin` | `resvg-macos-aarch64.zip` dallo stesso release, in `~/.local/bin` |
| `python3` ≥ 3.9 | di sistema | Homebrew (`/opt/homebrew/bin/python3`, 3.15) |

`build.py` cerca `resvg` nel `PATH` e poi in `~/.local/bin`; se manca lo scrive
nel report e salta solo la rasterizzazione. Tutto il resto (CSS, token, audit,
brand) è puro python3 + curl, identico sulle due macchine.

## Uso

```bash
python3 decide.py --stack css --page dashboard   # quale base, e perché
./install.sh pico    /percorso/progetto      # nuova installazione
./install.sh tabler  /percorso/progetto --force   # aggiornamento
./install.sh pico    /percorso/progetto --layout list-detail
./install.sh pico    /percorso/progetto --brand brand/posteitaliane/brand.json
```

Il brand genera `ui/brand/` (brand.css, logo, marchio, icone, contrast.md) e
aggiunge il `<link>` nella pagina demo. Dettagli in `brand/README.md`.

Lo script copia in `<progetto>/ui/` e `<progetto>/DESIGN.md`, e stampa il
snippet `<link>` da incollare nell'`<head>`.

## Rigenerare i token

```bash
cd tokens && python3 build.py
```

Solo libreria standard. `build.py` risolve i riferimenti `{color.neutral.200}`,
applica i ruoli light/dark e scrive `tokens.css` più `tokens.tailwind.css`
(blocco `@theme` per Tailwind v4). I file generati non si modificano a mano.

## Provenienza

| Asset | Versione | Licenza | Sorgente |
|---|---|---|---|
| Pico CSS | 2.1.1 | MIT | `npm @picocss/pico` |
| Tabler core | 1.7.5 | MIT | `npm @tabler/core` |
| Franken UI | 2.1.2 | MIT | `npm franken-ui` (`dist/css/core.min.css`) |
| Tabler Icons | 3.36.1 | MIT | `npm @tabler/icons`, `icons/outline/*.svg` |
| Inter | Fontsource 5.3.0 | OFL-1.1 | `npm @fontsource-variable/inter` |
| JetBrains Mono | Fontsource 5.3.0 | OFL-1.1 | `npm @fontsource-variable/jetbrains-mono` |

Tutti i CSS vendorizzati sono autosufficienti (nessun `url()` esterno: solo
`data:` URI), quindi funzionano offline. Le icone sono uno sprite SVG: nessun
font-icona, nessuna richiesta di rete.

## Aggiornare

```bash
curl -sSLo bases/pico.min.css   https://cdn.jsdelivr.net/npm/@picocss/pico@<v>/css/pico.min.css
curl -sSLo bases/tabler.min.css https://cdn.jsdelivr.net/npm/@tabler/core@<v>/dist/css/tabler.min.css
curl -sSLo bases/franken-core.min.css https://cdn.jsdelivr.net/npm/franken-ui@<v>/dist/css/core.min.css
# poi aggiorna la tabella qui sopra e la skill, e reinstalla con --force
```
