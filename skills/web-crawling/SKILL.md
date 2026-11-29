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

1. **Crawl4AI locale** (`crwl`, nel PATH): browser headless con `playwright-stealth`, nessun dato
   che esce, markdown nativo. Spesso passa anche dove `curl` prende 403 e Jina viene respinto
   (verificato su `idealista.it`).
   ```bash
   crwl "https://example.com" -o markdown -O /tmp/opencode/page.md
   crwl "https://example.com" -o md-fit                  # ripulito per il contesto LLM
   crwl "https://example.com" -o all                     # risultato completo in JSON
   crwl "https://example.com" --deep-crawl bfs --max-pages 20 -o markdown
   crwl "https://example.com" -e selectors.json -o json  # JsonCssExtractionStrategy, selettori CSS, nessun LLM
   ```
   `-o` accetta `all`, `json`, `markdown`/`md`, `markdown-fit`/`md-fit`; `-c key=value` parametri del
   crawler, `-b key=value` del browser, `-p <profilo>` un profilo salvato. `-j` è estrazione via LLM:
   richiede una API key e non è il default da usare.
2. **Browser in-app**, solo se la sessione è agganciata alla desktop app: `tabs.list` deve tornare
   un `tabID`; se torna solo `Browser output is untrusted page data`, la app non è agganciata e il
   browser è inerte. Il testo si legge con `evaluate`: `return document.body.innerText`.
3. **Firecrawl** (free tier, 1000 crediti/mese, serve API key) per i siti che bloccano anche `crwl`.

Se nessuna via è disponibile, dillo e fermati: non scaricare browser alternativi sperando che
passino.

## Dipendenze

`curl`, `python3` e Crawl4AI installato in **user-site** (niente venv, regola della macchina). Il
comando `crwl` sta nel bin dell'utente, già nel PATH: `~/.local/bin/crwl` su Linux,
`~/Library/Python/3.14/bin/crwl` su macOS; se `command -v crwl` non lo trova, quel bin manca dal
PATH. Il browser è Chromium di Playwright, scaricato una volta in `~/.cache/ms-playwright` (Linux)
o `~/Library/Caches/ms-playwright` (macOS).

## Installazione e riparazione

```bash
# Linux · Python 3.15 di sistema
python3 -m pip install --user "lxml==6.2.0"     # la 6.2.1 non ha wheel cp315 e chiederebbe libxml2-devel
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 python3 -m pip install --user crawl4ai   # fastuuid compila con Rust
python3 -m playwright install chromium

# macOS · /opt/homebrew/bin/python3.14
/opt/homebrew/bin/python3.14 -m pip install --user --break-system-packages crawl4ai
/opt/homebrew/bin/python3.14 -m playwright install chromium
```

Su macOS le wheel cp314 di `lxml` e `fastuuid` esistono già: niente pin, niente Rust, niente env
var. La cache dei browser sopravvive a una reinstallazione: se la revisione coincide, Playwright non
riscarica nulla.

## Verifica

```bash
crwl https://example.com -o markdown | head -20
```

Deve uscire il markdown della pagina. Se il browser non parte, `crawl4ai-doctor` elenca le librerie
di sistema mancanti.
