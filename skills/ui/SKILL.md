---
name: ui
description: >-
  UI per tool interni: dashboard, tabelle di stato, form, viste di log;
  scheletri CSS Pico, Tabler, Franken UI, brand aziendale, contrasto misurato.
  Non per siti pubblici o landing page: li costruisce `hallmark`; per rifinire
  schermate esistenti usare `unslop`; per progetti React/Next/Tailwind con
  `components.json` usare `shadcn` (ponte con `ui-kit/DESIGN.md`).
---

# ui — interfacce per tool interni

Tre lavori, un kit. Gli asset stanno in `~/.agents/ui-kit/`: si copiano, non si
reinventano.

| Devi… | Vai a | Dettaglio |
|---|---|---|
| costruire o modificare una pagina | [1. Costruire](#1-costruire) | `references/DESIGN.md` (contratto), `references/anti-patterns.md` |
| applicare il brand di un'azienda | [2. Brandizzare](#2-brandizzare) | `references/brand.md` |
| verificare una pagina che esiste già | [3. Revisione misurata](#3-revisione-misurata) | `references/review.md` (snippet di misura) |

## Quando usarla

| Situazione | Usa questa skill |
|---|---|
| Nuova pagina di un tool interno (pannello, dashboard, form, log) | sì |
| Modifica a una UI esistente che deve restare coerente | sì |
| Serve installare CSS, token e font in un progetto | sì |
| Applicare il brand di un'azienda al progetto | sì |
| Prima di dire che una UI è finita, o dopo un cambio di palette | sì |
| Sito pubblico, landing page, documentazione marketing | no |
| Libreria di componenti condivisa fra più progetti | no: è un progetto a sé |

## Dove stanno gli asset

Path relativi a questa skill, così valgono su Linux e macOS.

| Cosa | Percorso |
|---|---|
| Regole di design (contratto) | [references/DESIGN.md](references/DESIGN.md) — da leggere **prima** di scrivere codice |
| Catalogo anti-pattern | [references/anti-patterns.md](references/anti-patterns.md) — se il risultato "sembra AI" |
| Flusso di brandizzazione | [references/brand.md](references/brand.md) |
| Misura della qualità | [references/review.md](references/review.md) |
| DESIGN.md (brand di casa) | [../../ui-kit/DESIGN.md](../../ui-kit/DESIGN.md) — contratto in formato Stitch, 9 sezioni; sorgente dei valori: `tokens/tokens.css` |
| Installer | [../../ui-kit/install.sh](../../ui-kit/install.sh) — `install.sh <base> <progetto> [--brand <brand.json>]` |
| Token DTCG + build | [../../ui-kit/tokens/](../../ui-kit/tokens/build.py) — `build.py` genera `tokens.css` |
| CSS di densità | [../../ui-kit/base.css](../../ui-kit/base.css) — si carica dopo il framework |
| Scheletri CSS | [../../ui-kit/bases/](../../ui-kit/bases/pico.min.css) |
| Catalogo e scelta | [../../ui-kit/bases.json](../../ui-kit/bases.json), [../../ui-kit/decide.py](../../ui-kit/decide.py) |
| Font self-hosted | [../../ui-kit/fonts/](../../ui-kit/fonts/) — Inter + JetBrains Mono, OFL |
| Icone | [../../ui-kit/icons/tabler-sprite.svg](../../ui-kit/icons/tabler-sprite.svg) — 19 icone, Tabler MIT |
| Pagina di riferimento | [../../ui-kit/templates/dashboard.html](../../ui-kit/templates/dashboard.html) |

## 1. Costruire

1. **Scegli la base.** Con lo script, non a memoria:
   ```bash
   python3 ~/.agents/ui-kit/decide.py --stack css --page dashboard --density alta
   python3 ~/.agents/ui-kit/decide.py --stack react --page console --license permissiva
   python3 ~/.agents/ui-kit/decide.py --list
   ```
   Risposte: `--stack css|react`, `--page dashboard|console|form|logs|docs|prototipo`,
   `--density alta|bassa`, `--bundle piccolo`, `--license permissiva|qualsiasi`,
   `--origin devops|neutra`, `--build si|no`. Esclude per vincolo e ordina per
   aderenza spiegando i motivi. Se il progetto ha già un `ui/`, non reinstallare:
   leggi `ui/DESIGN.md` e continua con quello.
2. **Installa** (una volta per progetto):
   ```bash
   bash ~/.agents/ui-kit/install.sh tabler ./<progetto>
   ```
   Crea `<progetto>/ui/` con vendor CSS, `tokens.css`, `base.css`, font, icone,
   `dashboard.html` e `<progetto>/DESIGN.md`. Non sovrascrive senza `--force`.
3. **Leggi `<progetto>/DESIGN.md`** e costruisci partendo da `ui/dashboard.html`:
   cambia struttura e contenuti, non i token.

**Un progetto, una base.** Mescolare due sistemi produce due vocabolari di
componenti: si sceglie una volta e si resta lì. Le basi installabili oggi:
`pico`, `franken`, `tabler`, `primer`, `patternfly`, `carbon`, tutte
brandizzabili. Le basi solo React (Cloudscape, Carbon React, PatternFly React,
Primer React, Mantine, Kumo, shadcn, EUI, @grafana/ui) sono nel catalogo con
licenza e theming, ma richiedono un progetto Node: il kit non le impacchetta.

**Impaginato.** `--layout` sceglie la pagina di partenza, le altre restano in
`ui/layouts/`: `dashboard` (metriche in testa, tabella filtrabile, log e form a
fianco — pannelli operativi) e `list-detail` (elenco a sinistra, scheda e log a
destra — esplorare una risorsa alla volta). Lo stesso layout funziona su tutte
le basi: è markup e token, non componenti del framework. La diversità vera si
ottiene cambiando *presentazione*, non sommando framework.

Annota la decisione dove la vede chi arriva dopo, `ui/DECISIONI.md` o la
sezione UI dell'`AGENTS.md` del progetto:

```markdown
## UI
- base: tabler (MIT, 86 KB gzip) — pannello multi-vista con tabelle dense
- scartate: pico (troppo minimale per 4 viste), patternfly (1.8 MB senza build)
- layout: dashboard; brand: nessuno
- scelta registrata il 2026-11-29 con decide.py --stack css --page dashboard
```

## 2. Brandizzare

Se il progetto deve avere l'identità di un'azienda, non toccare `base.css`: il
brand ridefinisce solo i ruoli di accento (al più superfici, raggi, font); gli
stati `ok/warn/fail/info` restano semantici. Un brand si applica con tre file
generati — `brand.css`, gli asset (logo, marchio, icone), `contrast.md` — non
con un restyling a mano. Fonti ufficiali prima di tutto (sito del brand, press
kit, Wikimedia Commons, CSS del sito), licenza annotata per ogni file, colori
estratti dai file e non a occhio, `build.py --strict` che esce 1 sotto 4.5:1.

Il flusso completo (9 passi), il caso "il marchio non esiste online" e l'uso del
logo nell'interfaccia stanno in [references/brand.md](references/brand.md).

**Il brand viaggia anche fuori dagli tool interni.** Deck `.pptx`
(presentation-skill), presentazioni HTML (frontend-slides) e poster
(canvas-design) non passano da `install.sh`: quando uno di questi artifact
deve avere il look di casa, i token di `ui-kit/tokens/tokens.css` si mappano
a mano, una volta:

| Artifact | Mappatura dei token |
|---|---|
| deck `.pptx` | `--color-*` → palette del `deck_style`; font **per nome** (Inter / JetBrains Mono): nel file il font è un riferimento, chi non li ha installati vede il fallback — dichiarane uno leggibile |
| presentazione HTML | `:root` = i `--color-*` copiati + font self-hosted da `ui-kit/fonts/`, niente CDN |
| poster / arte | la palette parte dai token semantici; i font da `canvas-fonts/` o `ui-kit/fonts/` |

Un solo brand per artifact: o i token di casa o il brand di un'azienda dal
flusso qui sopra, mai entrambi miscelati. Se il brand cambia, si rigenera
`tokens.css` con `build.py` e l'artifact si ricostruisce dalla sua sorgente
(`outline.json`, HTML), non si ritocca il finito. I pavimenti di leggibilità
della skill di destinazione (per i deck: titoli ≥28 pt, corpo ≥16 pt) vincono
sulla palette.

## 3. Revisione misurata

La revisione si fa **misurando**, non guardando: un contrasto "a occhio" al 90%
è sbagliato, e il tema chiaro è quello che nessuno apre mai.

- Contrasto: **4.5:1** per il testo normale, **3:1** per testo ≥ 18px o
  grassetto e per i bordi dei controlli (WCAG 1.4.11), misurato in entrambi i
  temi sul colore effettivo del genitore.
- Densità: almeno **12 righe** di tabella visibili a 1280×800 con header; sotto
  le 8 il padding è da landing page.
- Pattern vietati: vedi la sezione *Verifica* qui sotto.
- Cosa riportare: un elenco (coppie sotto soglia con colore e rapporto, righe
  visibili, file con valori letterali), non un giudizio. Se il difetto è nel kit
  (`base.css`, token) si corregge **nel kit** e si rigenera con `demo.py`, non
  con un override nel progetto.

Gli snippet JavaScript per misurare (transizioni spente, sfondo del canvas,
densità) e le due trappole che producono falsi allarmi stanno in
[references/review.md](references/review.md).

## Regole

Il contratto completo è [references/DESIGN.md](references/DESIGN.md). I punti
che non si negoziano:

- solo `var(--*)` dai token, mai `#hex` o pixel letterali nei componenti;
- radius ≤ 6px, nessuna ombra (tranne l'anello di focus), nessun gradiente;
- corpo 14px, celle 13px, header colonna 11px maiuscolo, righe da ~34px;
- ID, commit, timestamp e misure in mono con `tabular-nums` (`.ui-mono`, `.ui-num`);
- colore acceso solo per stato (`ok/warn/fail/info`), azione primaria in inchiostro;
- HTML semantico: `<table>`, `<form>`+`<label>`, `<dialog>`, `<time>`;
- un brand cambia i colori, non la leggibilità: niente densità da landing page.

**Leggibilità sopra i framework.** Un framework porta la sua palette:
`body:not([cds-text])` di Clarity o `header` stilato come intestazione
applicativa rendono il testo illeggibile appena la pagina non è nel loro tema.
`base.css` normalizza in quattro punti, non opzionali: `body` con
`color`/`background` `!important`; i contenitori (`.ui-page`, `.ui-panel`,
`.ui-toolbar`, `header`, `td`, …) che dichiarano `color: var(--color-text)`;
le intestazioni dei pannelli con `background: var(--color-surface)` esplicito;
`html` con `background-color: var(--color-bg)`, perché alcuni framework
dipingono il canvas di bianco e sotto il contenuto resta una striscia chiara.

Verifica del kit: `python3 ui-kit/demo.py`, poi apri `~/ui-demo/audit.html` —
misura il contrasto di 12 basi × 2 temi (1176 coppie) e deve dire "tutte
leggibili".

## Verifica

Sulla radice del progetto, fuori dalle cartelle del kit:

```bash
rg -n '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsl\(' --glob '!ui/**' .   # deve essere vuoto
rg -n 'gradient' --glob '!ui/**' .                            # deve essere vuoto
rg -n 'box-shadow' --glob '!ui/**' .                          # solo l'anello di focus
rg -n 'transition:\s*all' --glob '!ui/**' .                    # deve essere vuoto
```

Poi apri la pagina a 1280×800: se somiglia a una landing page, o se in una
schermata ci stanno meno di 12 righe di tabella, non è finita. `ui/dashboard.html`
installata è il riferimento di densità.

## Dipendenze

`bash`, `python3` (solo libreria standard per `tokens/build.py`), un browser per
guardare il risultato e, per la misura, il browser in-app. I font sono
self-hosted, nessuna CDN: il kit funziona su rete interna o macchina isolata.

## Provenienza e licenze

| Asset | Versione | Licenza |
|---|---|---|
| Pico CSS | 2.1.1 | MIT |
| Tabler core | 1.7.5 | MIT |
| Franken UI core | 2.1.2 | MIT |
| Tabler Icons (sprite) | 3.36.1 | MIT |
| Inter / JetBrains Mono | variable, Fontsource 5.3.0 | OFL-1.1 (`fonts/LICENSE-OFL.txt`) |
| `base.css`, token, template, script | scritti per questo kit | uso libero |

Per aggiornare un asset: si scarica la nuova versione in `ui-kit/bases/`, si
aggiorna la tabella e si rilancia `install.sh <base> <progetto> --force`.
