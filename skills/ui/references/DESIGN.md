# DESIGN.md — interfacce per tool interni

Contratto di design per pannelli operativi, dashboard, form di configurazione e
viste di log. Vale per ogni pagina dell'applicazione, anche quelle "provvisorie".

L'obiettivo non è essere belli: è sembrare scritti da un ingegnere che usa lo
strumento tutti i giorni. Denso, leggibile, prevedibile. Un tool interno non
vende niente a nessuno.

## Regole invarianti

1. **Nessun valore letterale.** Colori, spazi, raggi, font e durate vengono solo
   da `var(--*)` di `tokens.css`. Un `#hex` o un `12px` in un componente è un
   errore, non uno stile.
2. **Radius ≤ 6px.** `--radius-1` (3px) per gli input, `--radius-2` (4px) per
   pannelli e pulsanti, `--radius-3` (6px) per i dialog. Niente pillole, tranne
   i badge di stato.
3. **Nessuna ombra.** La separazione si fa con un bordo `1px solid
   var(--color-border)`. `box-shadow` è ammesso solo per l'anello di focus.
4. **Nessun gradiente.** Mai, in nessun elemento, nemmeno come "accent".
5. **Densità da strumento.** Corpo a 14px, celle di tabella 13px, header di
   colonna 11px maiuscolo. Padding verticale delle celle 6px. Riga di tabella
   alta ~34px: in una schermata devono stare 20 righe, non 6.
6. **Numeri in mono.** ID, commit, tag, timestamp, exit code, latenze, conteggi:
   `class="mono"` o `class="num"` (JetBrains Mono, `tabular-nums`), così le
   colonne si allineano e le cifre non ballano.
7. **Colore = stato.** Il colore acceso è riservato a `ok`, `warn`, `fail`,
   `info`. L'azione primaria è inchiostro (`--color-accent`), non blu.
8. **Un solo livello di enfasi.** Titolo di pagina, poi testo normale, poi
   `muted`. Niente grassetti sparsi, niente testo colorato per decorazione.
9. **HTML semantico.** `<table>` per i dati tabellari, `<form>` + `<label>` per
   i campi, `<dialog>` per le conferme, `<time>` per i timestamp. I div non
   sostituiscono gli elementi che il browser sa già comportare.
10. **Il dato è testo.** Log, output di comando, JSON: `<pre>` vero, non
    un'immagine né un componente finto terminale con puntini colorati.

## Tipografia

| Ruolo | Token | Note |
|---|---|---|
| Corpo | `--text-base` (14px) / `--line-normal` | Inter variable, `font-variant-numeric: tabular-nums` sul body |
| Tabella e controlli | `--text-sm` (13px) | il testo operativo più comune |
| Micro-testo | `--text-xs` (12px) | log, hint, ID secondari |
| Titolo pagina | `--text-lg` (20px), peso 600 | uno solo per schermata |
| Etichetta di sezione | `--text-sm`, maiuscolo, `letter-spacing: .04em`, `--color-text-muted` | `h4` già stilizzato |

Mono ovunque ci sia un identificatore o una misura: `--font-mono`.

## Superfici

| .ui-Ruolo | .ui-Uso |
|.ui----|.ui----|
| `--color-bg` | sfondo della pagina |
| `--color-surface` | pannelli, tabelle, campi |
| `--color-surface2` | header di tabella, hover di riga, blocchi `<pre>` |
| `--color-border` | hairline fra le sezioni |
| `--color-border-strong` | bordo di un controllo interattivo |
| `--color-text` / `--color-text-muted` / `--color-text-faint` | gerarchia del testo, tre livelli e basta |
| `--color-accent` / `--color-accent-fg` | azione primaria (inchiostro) |
| `--color-ok/warn/fail/info` | stato, e nient'altro |

Il tema segue `prefers-color-scheme`. `data-theme="light|dark"` su `<html>` lo
forza. Non scrivere media query di tema nei componenti: i token cambiano da soli.

## Componenti

- **Pannello** (`.ui-panel`): bordo hairline su `--color-surface`, header con bordo
  inferiore. Non è una card: niente ombre, niente radius abbondante.
- **Toolbar** (`.ui-toolbar`): riga di filtri e azioni sopra la tabella, con bordo
  inferiore.
- **Badge di stato** (`.ui-badge.ui-badge-ok|ui-badge-warn|ui-badge-fail|ui-badge-idle|ui-badge-info`): testo breve in
  minuscolo, pallino, bordo `currentColor`. Lo stato si legge anche senza colore.
- **Tabella**: `<thead>` con `th` maiuscolo, `td.num` allineato a destra per i
  numeri, riga hover su `--color-surface2`, ultima riga senza bordo.
- **Form**: `.ui-field` con `<label>`, controllo alto 30px, `.ui-hint` sotto, `.ui-error`
  in `--color-fail`. Il bottone primario va a destra, uno solo per form.
- **Gruppo di filtri**: pulsanti a selezione esclusiva, `role="group"` sul
  contenitore e `aria-pressed` su ogni pulsante. Selezionarne uno toglie
  `aria-pressed` a tutti gli altri: mai due filtri attivi insieme. Lo stato
  attivo è `.ui-btn[aria-pressed="true"]`, non una classe separata.
- **Log** (`<pre class="ui-log">`): mono 12px, scrollabile, colore
  esplicitamente `var(--color-text)` — i framework Bootstrap-like impostano un
  grigio chiarissimo su `<pre>` e in tema chiaro il testo sparisce. Timestamp in
  `--color-text-faint`, errori in `.ui-err`.
- **Vuoto** (`.ui-empty`): una frase che dice cosa manca e il bottone che lo
  crea. Nessuna illustrazione.
- **Avviso** (`.ui-notice`): bordo sinistro colorato di 3px, testo normale.

## Brand

Un'identità aziendale si applica solo tramite `brand.css` generato (sezione
Brand della skill, `references/brand.md`). Il brand ridefinisce **l'intera palette**, non solo l'accento: da un
colore seme si generano in OKLCh superfici, bordi e testo con una traccia della
tinta del marchio, oltre ad accento e focus. Non si cambiano a mano i colori nel
CSS dei componenti.

- I neutri tinti restano neutri: croma ≤ 0.030. Oltre, l'interfaccia sembra un
  tema, non uno strumento.
- Il secondario del brand non diventa testo (fallirebbe il contrasto): è il
  filetto da 2px sotto l'header e il colore della selezione.
- Ogni coppia è misurata: si sposta la luminosità, non la soglia.

- Gli stati `ok / warn / fail / info` **non** si brandizzano: un errore resta
  rosso anche in un brand giallo.
- Densità, raggi (≤ 6px) e assenza di ombre valgono anche sotto brand.
- Il logo va in un `<img>` con altezza 16-20px su sfondo neutro, mai come
  sfondo o watermark.
- Le icone brand stanno nello sprite `ui/brand/assets/sprite.svg`, con lo
  stesso stile delle altre: 24×24, stroke 2, `currentColor`.

## Divieti

- Gradienti (viola/blu "AI", vetro smerigliato, glow).
- Emoji come icone. Icone: sprite Tabler, `<svg class="icon">`.
- Card flottanti con ombra e radius 12px+ per raggruppare cose.
- Centratura del contenuto principale: i tool si leggono a sinistra.
- Hero, claim di marketing, testi tipo "Supercharge your workflow".
- Animazioni oltre `--duration-base`; nessun `transition: all`.
- Placeholder come etichetta: l'etichetta resta sempre visibile.
- Stato indicato solo dal colore (serve testo o forma).

## Checklist prima di dire "fatto"

```bash
# 1. Nessun colore o misura letterale fuori dai token
rg -n '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsl\(' --glob '!ui/**' src/ templates/
rg -n 'box-shadow' --glob '!ui/**' src/ templates/   # solo l'anello di focus è ammesso

# 2. Nessun gradiente, nessun radius fuori scala
rg -n 'gradient' src/ templates/          # deve essere vuoto
rg -n 'border-radius:\s*[0-9]' src/ templates/

# 3. Contrasto: testo su sfondo ≥ 4.5:1, testo grande ≥ 3:1
#    (i token sono scelti per rispettarlo; una modifica alla palette va riverificata)

# 4. La pagina regge a 1280x800 e a 1920x1080 senza scroll orizzontale
```

Prima di consegnare, apri la pagina e guarda: se sembra una landing page, hai
sbagliato qualcosa.
