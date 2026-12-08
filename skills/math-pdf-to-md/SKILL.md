---
name: math-pdf-to-md
description: >-
  Converte appunti o dispense di matematica in PDF (anche scansioni manoscritte)
  in note markdown autosufficienti: trascrizione integrale pagina per pagina,
  LaTeX per le formule, figure ricostruite con matplotlib (assi, griglia, titolo,
  scala uguale), link interni, nessun commento del trascrittore. Workflow a gate
  misurabili. Trigger: «trascrivi questo PDF», «appunti in markdown», «converti
  la dispensa», «riproduci le figure».
---

# Skill: math-pdf-to-md — da PDF matematico a nota markdown

## Quando usarla

Un PDF (scansione manoscritta o stampato) di matematica da trasformare in una
nota markdown che stia in piedi da sola: definizioni, teoremi, dimostrazioni,
esempi, figure. Non serve per PDF di testo discorsivo (`markitdown` o `pdf`),
non per documenti da modificare (`docx`, `xlsx`), non per pagine web (`crwl`).

## 0. Regole non negoziabili

Derivano da correzioni reali; ognuna ha un controllo in §3.

1. **Nulla si salta.** Ogni enunciato, ipotesi, passaggio, esempio e segno di
   fine dimostrazione del foglio deve avere un corrispondente nel markdown.
2. **Niente tracce della fonte.** Nessun marcatore di pagina, nessuna nota
   «pagina vuota», nessun frontmatter con `fonte`/`pagine`. Il documento deve
   leggersi come una dispensa, non come una trascrizione.
3. **Niente commenti dell'agente.** Divieti: `⟦…⟧`, «sic», «nel foglio è
   scritto», didascalie esplicative, note sul supporto. Le correzioni e i dubbi
   si riportano **in chat**, non nel file.
4. **Autosufficienza.** Ogni rinvio interno («Prop. 1.3», «Teor. 1.9») diventa
   link `[[#Proposizione 1.3|Prop. 1.3]]`; il documento si riorganizza per
   sezioni logiche, non per pagine.
5. **Gerarchia dei titoli.** `##` per le sezioni tematiche, `###` per i risultati
   numerati (Lemma/Proposizione/Teorema). **Esempi, dimostrazioni, osservazioni
   vanno in grassetto**, non come titoli.
6. **Formule leggibili.** Ogni passaggio di una catena separato da `\\[12pt]`,
   le righe interne allo stesso passaggio da `\\[9pt]`, i `cases` da `\\[6pt]`.
   Nessun `\blacksquare`, nessun `∎`: i segni di fine dimostrazione si tolgono.
7. **Figure senza trasparenza.** Fondo bianco pieno, leggibili su tema chiaro e
   scuro; nessuna larghezza fissa nell'embed (`![[fig.svg]]`, mai `|400`).
8. **Figure centrate e coerenti.** Stessa scala sui due assi (salvo che la fonte
   indichi altro), etichette `x`/`y` alle estremità degli assi, griglia appena
   visibile, titolo in basso, legenda se ci sono più simboli, aree di disegno dei
   pannelli multipli uguali, contenuto al centro dell'immagine.
9. **Figure generate, non ritagliate.** Meglio ridisegnare un grafico con
   matplotlib che incollare uno screenshot del foglio.

## 1. Strumenti

| Serve per | Strumento | Note |
| --- | --- | --- |
| render pagine | `pypdfium2` | 150 dpi = risoluzione nativa di quasi tutte le scansioni |
| zone illeggibili | `Pillow` | crop 2–3× con `LANCZOS` |
| formule | KaTeX | `scripts/check_katex.mjs` |
| figure | `matplotlib` + `shapely` (insiemi/intersezioni) | `scripts/figures.py` |
| diagrammi di flusso | Mermaid | validare con `mmdcheck` della skill `visuals` |
| QA figure | Chrome headless | `scripts/render_svg.sh`, `scripts/check_figure.py` |
| verifica incrociata | sotto-agente | `scripts/review_pack.py` + `references/review-prompt.md` |
| scrittura nella nota | Obsidian | vedi la skill `obsidian` per la CLI |

OCR (`tesseract`, `docling`, `marker`) **non** serve su manoscritto: legge
rumore. La trascrizione è lettura visiva, pagina per pagina.

## 2. Workflow

Ogni fase ha un output e un gate. Non si passa alla successiva con un gate rosso.

### F1 — Render

```bash
python3 scripts/render_pages.py appunti-2.pdf /tmp/opencode/p2
```

Output: `p01.png … pNN.png` a 150 dpi.
**Gate:** una PNG per pagina del PDF; risoluzione ≥ 1000 px sul lato corto.
Se `extract_text()` restituisce testo, il PDF è digitale: usa il testo e usa le
immagini solo per figure e formule ambigue.

### F2 — Lettura integrale

Leggi **tutte** le pagine, nell'ordine, con `read`. Per ogni pagina annota in una
lista di lavoro: titoli, numerazione dei risultati, elenchi, figure, formule
dense, parti illeggibili. Sulle zone dubbie: crop 2–3× e rilettura.

**Gate — copertura:** la lista di lavoro ha una voce per ogni pagina e per ogni
risultato numerato; il conteggio dei risultati nel markdown coincide con quello
del PDF (`grep -c '^### '`).

### F3 — Struttura

Prima di scrivere il testo, decidi l'indice: sezioni tematiche, posizione di
definizioni/esempi, diagrammi utili (mappa dei risultati in cima, schema della
prova dove aiuta). Un esempio di scheletro è in `references/template.md`.

**Gate:** ogni risultato numerato ha il suo `###`, gli esempi e le dimostrazioni
sono in grassetto, ogni rinvio interno ha un bersaglio esistente.

### F4 — Scrittura

Un blocco per sezione, LaTeX per tutto ciò che è matematica, prosa italiana
piana per il resto. Le formule si trascrivono **come sono scritte**, anche se
impropria: le correzioni vanno in chat.

**Gate:** `python3 scripts/check_doc.py nota.md` → 0 errori.

### F5 — Figure

Ridisegna ogni figura con `matplotlib` (assi cartesiani) o `shapely` (insiemi),
secondo le ricette di §4. Non copiare bitmap dal PDF.

**Gate:** `python3 scripts/check_figure.py fig.png` → margini |Δ| ≤ 4 px,
padding ≥ 8 px, fondo `#ffffff`, nessun contenuto sul bordo.

### F6 — Formule

```bash
node scripts/check_katex.mjs nota.md
```

**Gate:** 0 errori.

### F7 — Revisione automatica

Rileggi il markdown come un lettore: il flusso logico regge senza il PDF?
I rinvii portano da qualche parte? Le figure hanno titolo e legenda?

**Gate:** `python3 scripts/check_doc.py` senza «link non risolti» né pattern
vietati; la nota non contiene `p. \d`, `pagina vuota`, `⟦`, `sic`, `∎`,
`blacksquare`.

### F8 — Verifica incrociata (sotto-agente)

Una verifica fatta da chi non ha scritto la nota. Prepara il pacchetto e lancia
il sotto-agente con il prompt di `references/review-prompt.md`.

```bash
python3 scripts/review_pack.py --pdf appunti-4.pdf --md nota.md --out /tmp/review4
```

Il pacchetto contiene le pagine del PDF, ogni figura rasterizzata a 344 e 700 px
e un `MANIFEST.md` con la struttura dichiarata e l'elenco di controllo.
La fase ha due metà che servono entrambe:

| Metà | Chi | Cosa |
| --- | --- | --- |
| confronto visivo | chi ha scritto la nota, che ha già letto le pagine | enunciati, numerazione, formule e figure, pagina per pagina |
| verifica indipendente | sotto-agente a contesto vuoto | coerenza interna, rinvii, numerazione, forma, ridondanze |

Il sotto-agente (ruolo `reviewer`; `builder-worker` in sola lettura se il client
non espone `reviewer`) restituisce `PASS`/`FAIL` e una tabella di rilievi con
gravità `bloccante` o `minore`. **Se il suo modello non legge immagini** — capita:
i sotto-agenti ereditano un modello che rifiuta PNG e PDF — il verdetto copre
solo la parte testuale e va dichiarato come tale, mai come `PASS` della
trascrizione.

**Gate:** confronto visivo compilato per ogni pagina **e** verdetto testuale
`PASS`, oppure nessun rilievo `bloccante` residuo.

- Un `bloccante` si corregge e la verifica si rilancia sul pacchetto rigenerato.
- I `minore` si correggono se non toccano il contenuto, altrimenti si riportano
  in chat.
- Non accettare un `PASS` senza la tabella: un verdetto senza rilievi citati non
  dice cosa è stato guardato.

### F9 — Consegna

Riepilogo in chat: pagine, risultati, formule, figure, gate superati, verdetto
della verifica e residui. Commit con messaggio esplicito.

## 3. Gate, in forma misurabile

| Gate | Comando | Soglia |
| --- | --- | --- |
| Copertura pagine | `ls p*.png \| wc -l` vs `len(PdfReader)` | uguali |
| Risultati numerati | `grep -c '^### '` vs conteggio da F2 | uguali |
| Formule valide | `node scripts/check_katex.mjs` | 0 errori |
| Link interni | `python3 scripts/check_doc.py` | 0 non risolti |
| Pattern vietati | `python3 scripts/check_doc.py` | 0 occorrenze |
| Figure centrate | `python3 scripts/check_figure.py` | \|Δ\| ≤ 4 px |
| Figure senza taglio | `python3 scripts/check_figure.py` | padding ≥ 8 px |
| Figure leggibili in tema scuro | `scripts/render_svg.sh --dark` | fondo bianco, contenuto ≠ bordo |
| Mermaid | `mmdcheck` | render ok |
| Verifica incrociata | sotto-agente su `review_pack` | verdetto `PASS`, 0 bloccanti |

## 4. Ricette per le figure

### 4.1 Assi cartesiani (matplotlib)

Usa `scripts/figures.py`: contiene `grid_axes()` (griglia chiara, tacche
intere, `x` e `y` alle estremità con punta di freccia, `aspect="equal"`) e
`save_centered()` (ritaglio simmetrico sul contenuto, `svg.fonttype="path"`,
niente `width`/`height` nel tag `<svg>`).

Regole: stesso numero di unità per unità su `x` e `y`; pannelli multipli con
`subplots` e `anchor="S"`; titolo dell'immagine in basso con `fig.text(0.5, …)`;
tag dei pannelli alla stessa quota.

### 4.2 Insiemi (shapely)

Le regioni si calcolano, non si ritagliano: `e1.intersection(e2).difference(e3)`
ecc. Colori pieni distinti, mai tratteggi. Ogni numero sta nel
`representative_point()` della propria regione; legenda con i campioni.

### 4.3 Diagrammi di flusso (Mermaid)

Mappa dei risultati in cima al documento, schema della prova dove serve.
Validare con `mmdcheck`.

## 5. Trappole

| Trappola | Effetto | Rimedio |
| --- | --- | --- |
| testi SVG lunghi | in Obsidian il testo SVG usa un font di sistema largo: esce dalla tela e si taglia | `svg.fonttype="path"`, margini generosi |
| `![[fig.svg\|420]]` | l'embed ha larghezza fissa: si taglia nei pannelli stretti | togliere il suffisso, mai ridimensionare con la maniglia |
| fondo trasparente | figura invisibile su tema scuro | `<rect fill="#ffffff">` a tutta la tela |
| linter di Obsidian | riformatta frontmatter e liste appena salvi | rileggere dopo ogni scrittura |
| auto-commit (`git-sync-rs`) | committa mentre lavori | `git status` prima di ogni commit manuale |
| formule fitte | catene illeggibili | `\\[12pt]` fra i passaggi, `\\[9pt]` dentro |
| segni di fine prova | `■` sparsi | tolti: `\blacksquare` e `∎` non si usano |
| numerazione della fonte | «Prop. 2» che punta a 1.3 | normalizzare nel link, riportare in chat |

## 6. Checklist di consegna

- [ ] tutte le pagine lette, nessun enunciato mancante
- [ ] zero riferimenti alla paginazione e alla fonte
- [ ] zero commenti del trascrittore nel file
- [ ] link interni risolti, titoli coerenti
- [ ] formule: 0 errori KaTeX, catene spaziate
- [ ] figure: assi etichettati, griglia, titolo, legenda, scala uguale, centrate
- [ ] figure: fondo bianco, nessun taglio a 344 px e 700 px
- [ ] mermaid validato
- [ ] verifica incrociata: `PASS` o bloccanti chiusi
- [ ] riepilogo in chat + commit
