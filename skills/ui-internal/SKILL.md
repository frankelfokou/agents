---
name: ui-internal
description: |
  Interfacce per tool interni e pannelli operativi: dashboard, tabelle di
  stato, form di configurazione, viste di log. Usa questa skill quando una
  richiesta riguarda costruire o modificare una UI in un progetto, quando il
  risultato deve essere denso e leggibile invece che "generato da AI", e quando
  serve installare o scegliere lo scheletro CSS (Pico, Tabler, Franken UI) con
  token, font self-hosted e template. Non usarla per siti pubblici o landing page.
---

# ui-internal — interfacce per tool interni

Questa skill è il punto di partenza unico: dice **quale scheletro scegliere**,
**dove stanno gli asset** e **quali regole rispettare**. Gli asset non si
riscrivono e non si reinventano: si copiano dal kit con lo script.

## Quando usarla

| Situazione | Usa questa skill |
|---|---|
| Nuova pagina di un tool interno (pannello, dashboard, form, log) | sì |
| Modifica a una UI esistente che deve restare coerente | sì |
| Serve installare CSS, token e font in un progetto | sì |
| Sito pubblico, landing page, documentazione marketing | no |
| Libreria di componenti condivisa fra più progetti | no: è un progetto a sé |

## Dove stanno gli asset

Tutti i path sono relativi alla cartella di questa skill, così funzionano
identici su Linux e macOS.

| Cosa | Percorso | Note |
|---|---|---|
| Regole di design (contratto) | [references/DESIGN.md](references/DESIGN.md) | da copiare nel progetto, da leggere **prima** di scrivere codice |
| Catalogo anti-pattern | [references/anti-patterns.md](references/anti-patterns.md) | da consultare se il risultato "sembra AI" |
| Installer | [../../ui-kit/install.sh](../../ui-kit/install.sh) | `install.sh <base> <progetto> [--brand <brand.json>]` |
| Brand su richiesta | [../../ui-kit/brand/](../../ui-kit/brand/README.md) | `fetch.py` + `build.py`; usa la skill `ui-brand` |
| Token DTCG + build | [../../ui-kit/tokens/](../../ui-kit/tokens/build.py) | `build.py` genera `tokens.css` |
| CSS di densità | [../../ui-kit/base.css](../../ui-kit/base.css) | si carica dopo il framework |
| Scheletri CSS | [../../ui-kit/bases/](../../ui-kit/bases/pico.min.css) | pico, franken, tabler, primer, patternfly, carbon |
| Catalogo e scelta | [../../ui-kit/bases.json](../../ui-kit/bases.json), [../../ui-kit/decide.py](../../ui-kit/decide.py) | licenze, pesi, cosa copre, comando di installazione |
| Adattatori di brand | [../../ui-kit/brand/build.py](../../ui-kit/brand/build.py) | un CSS per framework: i suoi componenti prendono l'accento del brand |
| Font self-hosted | [../../ui-kit/fonts/](../../ui-kit/fonts/) | Inter + JetBrains Mono, OFL |
| Icone | [../../ui-kit/icons/tabler-sprite.svg](../../ui-kit/icons/tabler-sprite.svg) | sprite SVG, 19 icone, Tabler MIT |
| Pagina di riferimento | [../../ui-kit/templates/dashboard.html](../../ui-kit/templates/dashboard.html) | completa e già conforme |

## Flusso

1. **Scegli la base** con la tabella qui sotto. Se il progetto ha già un
   `ui/`, non reinstallare: leggi `ui/DESIGN.md` e continua con quello.
2. **Installa** (una volta per progetto):
   ```bash
   ../../ui-kit/install.sh tabler ./<progetto>
   ```
   Crea `<progetto>/ui/` con vendor CSS, `tokens.css`, `base.css`, font, icone,
   `dashboard.html` e `<progetto>/DESIGN.md`. Non sovrascrive nulla senza
   `--force`. Con `--brand brand/<slug>/brand.json` aggiunge `ui/brand/`
   (brand.css, logo, marchio, icone) e il relativo `<link>`.
3. **Leggi `<progetto>/DESIGN.md`** e costruisci partendo da
   `ui/dashboard.html`, modificando struttura e contenuti ma non i token.

### Brand

Se il progetto deve avere l'identità di un'azienda, non toccare `base.css`: usa la
skill `ui-brand`, che scarica gli asset ufficiali, estrae la palette e genera
`ui/brand/brand.css`. Il brand ridefinisce solo i ruoli di accento (e al più
superfici, raggi, font); gli stati `ok/warn/fail/info` restano semantici.

### Scelta della base, progetto per progetto

Non esiste una base giusta in assoluto: dipende dallo stack del progetto e dal
tipo di schermata. Il catalogo verificato (licenza, provenienza, peso,
comando di installazione) è [../../ui-kit/bases.json](../../ui-kit/bases.json);
la scelta si fa con lo script, non a memoria:

```bash
python3 ~/.agents/ui-kit/decide.py --stack css --page dashboard --density alta
python3 ~/.agents/ui-kit/decide.py --stack react --page console --license permissiva
python3 ~/.agents/ui-kit/decide.py --list
```

Risposte: `--stack css|react`, `--page dashboard|console|form|logs|docs|prototipo`,
`--density alta|bassa`, `--bundle piccolo`, `--license permissiva|qualsiasi`,
`--origin devops|neutra`, `--build si|no`. Lo script esclude per vincolo (React
senza build, licenza non permissiva) e ordina per aderenza, spiegando i motivi.

**Un progetto, una base.** Mescolare due sistemi in un'applicazione produce due
vocabolari di componenti: si sceglie una volta, si annota la scelta e si resta lì.

Le basi installabili oggi, tutte brandizzabili: `pico`, `franken`, `tabler`,
`primer`, `patternfly`, `carbon`. Le basi solo React (Cloudscape, Carbon React,
PatternFly React, Primer React, Mantine, Kumo, shadcn, EUI, @grafana/ui) sono nel
catalogo con licenza, uso interno ammesso e meccanismo di theming, ma richiedono
un progetto Node: il kit non le impacchetta.

### Brandizzare anche i componenti del framework

`build.py` genera un adattatore per ogni framework che espone variabili CSS
(`pico`, `tabler`, `primer`, `patternfly`, `carbon`): mappa la palette sui loro
token, così `.pf-v6-c-button`, `.cds--btn`, `.btn` prendono l'accento del brand.
`install.sh --brand` collega quello giusto nella pagina.

Limite da conoscere: mappare **superfici e testo** di un framework rompe i suoi
interni (in PatternFly i label derivano sfondo e testo dagli stessi token e
diventano illeggibili). L'adattatore tocca accento e stati; il tema completo si
fa con l'API di theming del framework, non con override CSS.

Annota la decisione nel progetto, dove la vede chi arriva dopo — `ui/DECISIONI.md`
o la sezione UI dell'`AGENTS.md` del progetto:

```markdown
## UI
- base: tabler (MIT, 86 KB gzip) — pannello multi-vista con tabelle dense
- scartate: pico (troppo minimale per 4 viste), patternfly (1.8 MB senza build)
- layout: dashboard; brand: nessuno
- scelta registrata il 2026-11-29 con decide.py --stack css --page dashboard
```

### Come si presenta

La base non decide l'impaginato. `--layout` sceglie la pagina di partenza, gli
altri restano copiati in `ui/layouts/`:

| Layout | Presentazione | Adatto a |
|---|---|---|
| `dashboard` (default) | metriche in testa, tabella filtrabile, log e form a fianco | pannelli operativi, stato di più servizi |
| `list-detail` | elenco a sinistra, scheda e log a destra, frecce su/giù | esplorare una risorsa alla volta (pod, host, tenant) |

Lo stesso layout funziona su tutte le basi: è markup e token, non componenti del
framework. Per questo la diversità vera si ottiene cambiando *presentazione*,
non sommando framework.

## Regole

Il contratto completo è [references/DESIGN.md](references/DESIGN.md). I punti
che non si negoziano:

- solo `var(--*)` dai token, mai `#hex` o pixel letterali nei componenti;
- radius ≤ 6px, nessuna ombra (tranne l'anello di focus), nessun gradiente;
- corpo 14px, celle 13px, header colonna 11px maiuscolo, righe da ~34px;
- ID, commit, timestamp e misure in mono con `tabular-nums` (`.ui-mono`, `.ui-num`);
- colore acceso solo per stato (`ok/warn/fail/info`), azione primaria in
  inchiostro;
- HTML semantico: `<table>`, `<form>`+`<label>`, `<dialog>`, `<time>`.

### Leggibilità sopra i framework

Un framework porta la sua palette: `body:not([cds-text])` di Clarity o `header`
stilato come intestazione applicativa rendono il testo illeggibile appena la
pagina non è nel loro tema. `base.css` normalizza in tre punti, e non sono
opzionali:

- `body` con `color`/`background` `!important`: la pagina usa la nostra palette;
- i contenitori (`.ui-page`, `.ui-panel`, `.ui-toolbar`, `header`, `td`, …)
  dichiarano `color: var(--color-text)`: senza, ereditano quella del framework;
- le intestazioni dei pannelli hanno `background: var(--color-surface)` esplicito:
  Clarity dipinge `header` con il suo sfondo scuro;
- `html` ha `background-color: var(--color-bg)`: alcuni framework dipingono il
  canvas di bianco e sotto il contenuto resta una striscia chiara.

Verifica: `python3 ui-kit/demo.py` e apri `~/ui-demo/audit.html` — misura il
contrasto di 12 basi × 2 temi (1176 coppie) e deve dire "tutte leggibili".

## Verifica

Quando la pagina esiste già, la verifica misurata (contrasto nei due temi,
densità, pattern vietati) sta nella skill `ui-review`: non si ripete qui a occhio.

Prima di dichiarare finita una UI:

```bash
rg -n '#[0-9a-fA-F]{3,8}\b|rgba?\(|hsl\(' --glob '!ui/**' .   # deve essere vuoto
rg -n 'box-shadow' --glob '!ui/**' .                          # solo l'anello di focus
rg -n 'gradient' --glob '!ui/**' .                            # deve essere vuoto
```

Poi apri la pagina a 1280x800: se somiglia a una landing page, o se in una
schermata ci stanno meno di 15 righe di tabella, non è finita. La pagina
`ui/dashboard.html` installata è il riferimento di densità.

## Dipendenze

Nessuna installazione: `bash`, `python3` (solo libreria standard per
`tokens/build.py`) e un browser per guardare il risultato. I font sono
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

Per aggiornare un asset si scarica la nuova versione in `ui-kit/bases/`,
si aggiorna la tabella e si rilancia `install.sh <base> <progetto> --force`.
