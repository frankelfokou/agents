# brand — brandizzare il kit su richiesta

Una cartella per brand, tutto derivato da un solo `brand.json`. Niente colori
inventati a mano: si scarica l'asset ufficiale, si estraggono i colori dai
riempimenti, si genera il CSS e si **misura** il contrasto.

```
brand/
├── fetch.py              scarica gli asset elencati in sources[] (sha256 + licenza)
├── palette.py            genera la palette completa (OKLCH) da un colore seme
├── build.py              brand.json → brand.css + logo + marchio + icone + PNG + misure
└── <slug>/
    ├── brand.json        la definizione
    ├── assets/           scaricati (logo.svg, …) + SOURCES.md generato
    └── out/              generati: brand.css, assets/, contrast.md
```

## Uso

```bash
cd ~/.agents/ui-kit/brand/posteitaliane
python3 ../fetch.py brand.json      # scarica (idempotente, --force per rifare)
python3 ../build.py brand.json      # genera in out/, stampa i contrasti
python3 ../build.py brand.json --strict   # esce 1 se una coppia critica è sotto soglia

# installazione in un progetto, brand incluso
bash ~/.agents/ui-kit/install.sh tabler ./progetto --brand ~/.agents/ui-kit/brand/posteitaliane/brand.json
```

L'installer copia il generato in `<progetto>/ui/brand/`, aggiunge
`<link rel="stylesheet" href="brand/brand.css">` subito dopo `tokens.css` e mette
il logo nell'header della pagina demo.

## Schema di brand.json

| Campo | Obbligatorio | Cosa fa |
|---|---|---|
| `name`, `slug` | sì | nome leggibile e cartella |
| `sources[]` | sì | da dove vengono gli asset: `{kind, url, save_as, license}`. Solo `http(s)`, solo `image/*`, `font/*`, `text/css` |
| `logo.file` | no | SVG scaricato da usare come logo (viene ripulito: via metadati Inkscape/RDF) |
| `logo.mono_file` | no | sorgente per la versione monocromatica; serve un file senza fondo pieno |
| `palette` | no | documentazione dei colori trovati, non viene applicata |
| `palette` | no | `{auto: true}` prende il seme dal logo; oppure `{seed: "#0047bb", secondary: "#eedc00"}` |
| `colors.light` / `colors.dark` | no | override puntuali sopra la palette generata (stessi ruoli) |
| `radius.{1,2,3}` | no | raggi |
| `font.sans[]` | no | famiglia (solo font che hai il diritto di servire) |
| `mark` | no | `{letters, bg, fg, radius}`: marchio quadrato generato quando il brand non ha un simbolo |
| `icons[]` | no | `{name, paths[]}`: icone aggiuntive come `<symbol id="i-brand-<name>">` |

## Paletta generata (palette.py)

Da un solo colore seme si ricava **tutta** la palette, in OkLCh:

- i neutri (sfondo, superfici, bordi, testo) prendono una traccia della tinta
  del brand: croma massimo 0.030, quindi un blu dà grigi bluastri, non un tema
  colorato;
- `--color-accent` è il seme in chiaro; in scuro la luminosità sale finché il
  contrasto con `accentFg` non arriva a 4.5:1;
- `borderStrong` viene portato a 3:1 sul fondo (WCAG 1.4.11, bordi dei controlli);
- gli stati hanno tinta fissa, ma se il seme è troppo vicino a uno di essi quello
  stato si sposta (un brand blu non rende "info" indistinguibile dal primario:
  `info` va sul ciano);
- **tutte** le coppie vengono misurate: nessuna soglia viene abbassata, si muove
  la luminosità.

```bash
python3 palette.py "#0047bb" --secondary "#eedc00"        # tabella dei contrasti
python3 palette.py "#0047bb" --json                       # la palette grezza
```

Il secondario del brand (qui il giallo Poste) non diventa testo: diventa il
filetto sotto l'header (`--brand-rule: 2px solid …`) e il colore della
selezione. Un giallo usato come testo fallirebbe il contrasto, come è giusto.

## Risoluzione degli asset

Un logo si giudica dalla sorgente, non da come appare a 16px:

| Controllo | Comportamento |
|---|---|
| Raster incorporato in un SVG (`<image>` o `data:image/`) | segnalato in `quality.md`: la definizione è quella del bitmap |
| Logo raster (`.png`, `.jpg`) | segnalato: serve l'SVG o una PNG a 4x dell'uso previsto |
| `viewBox` mancante | segnalato: l'asset scala male |
| Unità piccolissime (`viewBox` < 32) | segnalato: è un disegno pensato per un font-icona |
| Testo come `<text>` | segnalato: senza il font il logo cambia forma, meglio i tracciati |

Con `--raster` (e `resvg` in PATH) genera i PNG che servono ai contesti che non
leggono il vettore: `favicon-32.png`, `apple-touch-icon-180.png`,
`icon-512.png`, `logo@3x.png` (minimo 1200px). Se `resvg` non c'è, lo scrive e
salta solo quel passo: il resto del kit funziona lo stesso.

```bash
python3 build.py posteitaliane/brand.json --raster --strict
```

### Cosa **non** si brandizza

I ruoli di stato (`ok`, `warn`, `fail`, `info`) restano semantici: un errore
resta rosso anche in un brand giallo. `build.py` ignora quei ruoli e lo dice.
Un brand può cambiare accento, superfici, raggi e font — non il significato dei
colori.

## Regole

- **Un asset alla volta, con la sua licenza.** Ogni voce di `sources[]` ha un
  campo `license`: senza, il file non va usato in produzione.
- **Marchio ≠ licenza aperta.** Il logo di un'azienda è un marchio registrato:
  il kit lo scarica per un uso dimostrativo e traccia provenienza e data in
  `assets/SOURCES.md`. Per usarlo davvero serve l'autorizzazione del titolare.
- **Estrai i colori, non stimarli.** I valori vengono dai riempimenti dell'SVG
  ufficiale (`fill="#0047bb"`) o dal CSS del sito, non da un'ispirazione.
- **Misura il contrasto.** `contrast.md` è generato: se una coppia non passa,
  si cambia la tinta, non la soglia.
- **Preferisci i font che puoi servire.** Se il brand usa un font commerciale,
  `font.sans` resta vuoto e si usa Inter: sostituirlo richiede una licenza.

## Marchio generato (quando il simbolo non esiste)

`mark` produce un quadrato con la sigla (`PI`) in `mark.svg` e `favicon.svg`.
È il caso tipico di un brand interno o di un progetto che ha solo un wordmark:
meglio un marchio geometrico coerente che un'emoji o un'icona generica presa
a caso. Se in futuro arriva un simbolo ufficiale, si aggiunge come `logo.file`
e si toglie `mark`.

## Poste Italiane (esempio)

`posteitaliane/brand.json` è l'esempio completo: due sorgenti da Wikimedia
Commons (wordmark su fondo giallo e variante trasparente per il mono), accento
`#0047bb` (blu Poste) con `#ffffff` come `accentFg` in tema chiaro e `#6f9dff`
con testo scuro in tema scuro, marchio generato `PI`, un'icona brand di
esempio (`lettera`).
