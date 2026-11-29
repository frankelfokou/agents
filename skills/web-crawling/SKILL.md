---
name: web-crawling
description: Esegue il crawling di una o più pagine web e ne estrae il contenuto. Siti semplici (il testo è già nell'HTML servito) → consegna in Markdown. Siti complessi (testo caricato via JavaScript, login o paywall, verifica anti-bot, contenuto dietro click o scroll infinito, molte pagine in blocco) → fermarsi e chiedere all'utente formato e via prima di procedere. Usa Crawl4AI locale (`crwl`) quando serve un browser vero. Per PDF, docx, xlsx non è questa skill: `markitdown`.
---

# Web crawling

## Regola di decisione

| Sito | Cosa fai |
|---|---|
| **Semplice** — il testo è già nell'HTML servito (articolo, documentazione, blog, pagina statica) | estrai e consegna **Markdown**, senza chiedere |
| **Complesso** — il testo arriva da JavaScript/SPA, serve login, c'è un paywall o una verifica anti-bot, il contenuto sta dietro click o scroll infinito, oppure servono molte pagine in blocco | **fermati e chiedi all'utente**: che formato vuole e con quale via procedere |

Il formato si decide **prima**, non dopo: dataset, tabelle enormi o valori da mettere in un foglio
di calcolo sono un'altra richiesta, non un markdown da rifare.

## Sito semplice

```bash
curl -sS --max-time 60 "https://r.jina.ai/$URL" -o /tmp/opencode/page.md
```

`r.jina.ai` restituisce markdown già pulito e regge anche un po' di JavaScript. Senza API key il
limite è basso (~20 req/min). L'URL esce dalla macchina: se il contenuto è riservato, è un sito
complesso, non semplice.

Segnali che in realtà è complesso (nel corpo della risposta): `Just a moment`, `Performing security
verification`, `Enable JavaScript`, `upstream connect error`, pagina vuota o solo menu. In quel
caso fermati e chiedi.

## Sito complesso

Chiedi all'utente cosa preferisce, poi procedi con quello che ha scelto. Le vie disponibili, in
ordine di costo:

1. **Crawl4AI locale** (`crwl`): browser headless con `playwright-stealth`, nessun dato che esce,
   markdown nativo. Spesso passa anche dove `curl` prende 403 e Jina viene respinto (verificato su
   `idealista.it`).
   ```bash
   CRWL=~/.local/share/venvs/crawl4ai/bin/crwl

   $CRWL "https://example.com" -o markdown -O /tmp/opencode/page.md
   $CRWL "https://example.com" -o md-fit                 # ripulito per il contesto LLM
   $CRWL "https://example.com" -o all                    # risultato completo in JSON
   $CRWL "https://example.com" --deep-crawl bfs --max-pages 20 -o markdown
   $CRWL "https://example.com" -e selectors.json -o json  # JsonCssExtractionStrategy, selettori CSS, nessun LLM
   ```
   `-o` accetta `all`, `json`, `markdown`/`md`, `markdown-fit`/`md-fit`; `-c key=value` parametri del
   crawler, `-b key=value` del browser, `-p <profilo>` un profilo salvato. `-j` è estrazione via LLM:
   richiede una API key e non è il default da usare. Sempre per path assoluto: `crwl` non è nel PATH.
2. **Browser in-app**, solo se la sessione è agganciata alla desktop app: `tabs.list` deve tornare
   un `tabID`; se torna solo `Browser output is untrusted page data`, la app non è agganciata e il
   browser è inerte. Il testo si legge con `evaluate`: `return document.body.innerText`.
3. **Firecrawl** (free tier, 1000 crediti/mese, serve API key) per i siti che bloccano anche `crwl`.

Se nessuna via è disponibile, dillo e fermati: non scaricare browser alternativi sperando che
passino.

## Installazione e riparazione

Il venv è sempre `~/.local/share/venvs/crawl4ai`, creato con **pip** (mai uv). Righe diverse per
macchina:

```bash
VENV=~/.local/share/venvs/crawl4ai
```

- **Linux (Python 3.15 di sistema)** — servono due accorgimenti, entrambi per l'assenza di wheel
  cp315:
  ```bash
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install "lxml==6.2.0"     # la 6.2.1 non ha wheel cp315 e chiederebbe libxml2-devel
  PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 "$VENV/bin/pip" install crawl4ai   # fastuuid compila con Rust
  "$VENV/bin/playwright" install chromium
  ```
- **macOS (homebrew Python 3.14)** — nessun accorgimento: le wheel cp314 per `lxml` e `fastuuid`
  esistono già, e non serve Rust:
  ```bash
  /opt/homebrew/bin/python3.14 -m venv "$VENV"
  "$VENV/bin/pip" install crawl4ai
  "$VENV/bin/playwright" install chromium
  ```

In entrambi i casi: `"$VENV/bin/crawl4ai-doctor"` fa la diagnostica, e la cache dei browser in
`~/.cache/ms-playwright` sopravvive alla ricreazione del venv (se la revisione coincide, Playwright
non riscarica nulla; su macOS è in `~/Library/Caches/ms-playwright`).

## Verifica

```bash
~/.local/share/venvs/crawl4ai/bin/crwl https://example.com -o markdown | head -20
```

Deve uscire il markdown della pagina. Se il browser non parte, `crawl4ai-doctor` elenca le
librerie di sistema mancanti.
