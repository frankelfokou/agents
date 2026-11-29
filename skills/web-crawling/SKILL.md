---
name: web-to-markdown
description: Estrae il testo di una pagina web in Markdown seguendo l'ordine più economico: prima r.jina.ai (zero install), poi Crawl4AI locale (`crwl`) per pagine guidate da JavaScript, crawl di più URL, output strutturato o contenuti che non devono uscire dalla macchina. Usa questa skill quando serve il contenuto testuale di un URL, di documentazione, di un articolo o di un annuncio; per PDF, docx e xlsx usa `markitdown`, per i siti che bloccano leggi la sezione "Se la pagina è bloccata".
---

# Web → Markdown

## Regola di base

- L'output è **Markdown**. Un altro formato (dataset da elaborare, tabelle enormi, valori da
  mettere in un foglio di calcolo) si decide **prima** con l'utente, non dopo.
- Una pagina intera non si incolla in chat: si salva su file e si citano le righe che servono.
- Rispetta `robots.txt` e i ToS del sito: per volumi alti questo non sostituisce un'API.

## Livello 1 — r.jina.ai (default)

Zero installazioni, una richiesta HTTP, markdown già pulito. Va bene per la maggior parte
delle pagine, anche con JavaScript.

```bash
curl -sS --max-time 60 "https://r.jina.ai/https://example.com" -o /tmp/opencode/page.md
```

- Senza API key il rate limit è basso (~20 req/min): per più URL metti una pausa o passa al
  livello 2.
- Fallisce su siti con Cloudflare o con anti-bot aggressivo. Segnali nel corpo della risposta:
  `Just a moment`, `Performing security verification`, `Enable JavaScript`,
  `upstream connect error`. In quel caso passa al livello 2, che lì spesso funziona.
- L'URL esce dalla macchina (passa dai server Jina). Se il contenuto è riservato: livello 2.

## Livello 2 — Crawl4AI locale (`crwl`)

Browser headless locale, nessun dato che esce, markdown nativo. Da usare per pagine pesanti di
JavaScript, crawl di più URL, oppure quando serve la privacy. Con `playwright-stealth` passa anche
dove `curl` prende 403 e Jina viene respinto: verificato su `idealista.it`, homepage e pagine di
ricerca (29/11/2026).

```bash
CRWL=~/.local/share/venvs/crawl4ai/bin/crwl

$CRWL "https://example.com" -o markdown                  # markdown su stdout
$CRWL "https://example.com" -o markdown -O /tmp/opencode/page.md   # su file
$CRWL "https://example.com" -o md-fit                    # ripulito per il contesto LLM
$CRWL "https://example.com" -o all                       # risultato completo (JSON: html, markdown, link, media)
$CRWL "https://example.com" --deep-crawl bfs --max-pages 20 -o markdown
$CRWL "https://example.com" -b headless=false            # browser visibile (debug)
```

- `-o` accetta `all`, `json`, `markdown`/`md`, `markdown-fit`/`md-fit`.
- Estrazione strutturata: `-e config.json` con una `JsonCssExtractionStrategy` (selettori CSS,
  nessun LLM), poi `-o json`. `-j` invece è estrazione via LLM: richiede una API key e non è il
  default da usare.
- `-c key=value` imposta parametri del crawler (es. `-c css_selector=...`), `-b key=value` quelli
  del browser, `-p <profilo>` usa un profilo browser salvato.
- Sempre per path assoluto: `crwl` vive dentro il venv, non nel PATH.

## Se la pagina è bloccata (Cloudflare, idealista e simili)

Prima prova `crwl`: con `playwright-stealth` passa spesso dove `curl` prende 403 e Jina risponde
`upstream connect error` — verificato su `idealista.it`, homepage e ricerca annunci comprese. Il
challenge può però arrivare dopo N richieste. Se il markdown contiene `Just a moment`, `Performing
security verification`, `captcha` o `Access denied`:

1. **Browser in-app**, solo se la sessione è agganciata alla desktop app. Verifica prima con
   `tabs.list`: se torna un `tabID` funziona, se torna solo `Browser output is untrusted page
   data` la desktop app non è agganciata e il browser è inerte. Con il tab aperto, il testo si
   prende con `evaluate`: `return document.body.innerText`.
2. **Firecrawl** (free tier, 1000 crediti/mese, serve API key) come piano B.
3. Se nessuno dei due è disponibile: dillo all'utente e fermati. Non scaricare 300 MB di browser
   alternative sperando che passi.

## Documenti

PDF, docx, pptx, xlsx: non è un problema di web, usa la skill `markitdown`.

## Installazione e riparazione

Il venv è `~/.local/share/venvs/crawl4ai` (Python di sistema, **pip, non uv**). Ricostruzione
completa:

```bash
VENV=~/.local/share/venvs/crawl4ai
python3 -m venv "$VENV"
"$VENV/bin/pip" install "lxml==6.2.0"      # vedi nota 1
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 "$VENV/bin/pip" install crawl4ai   # vedi nota 2
"$VENV/bin/playwright" install chromium    # ~300 MB in ~/.cache/ms-playwright
"$VENV/bin/crawl4ai-doctor"                # diagnostica
```

- **Nota 1 — lxml.** Su cp315 (Python 3.15) `lxml 6.2.1` non ha wheel e proverebbe a compilare,
  chiedendo `libxml2-devel`/`libxslt-devel` che non ci sono. La 6.2.0 ha la wheel: installandola
  per prima, pip non la tocca più perché `lxml<7,>=5.3` è già soddisfatto.
- **Nota 2 — fastuuid.** Dipendenza di `unclecode-litellm`; su cp315 compila con Rust e `pyo3
  0.26` si ferma con `Maximum supported version (3.14)`. L'env var sblocca la build via stable
  ABI; senza, `pip install crawl4ai` fallisce con `failed-wheel-build-for-install`.
- La cache dei browser (`~/.cache/ms-playwright`) sopravvive alla ricreazione del venv: se la
  revisione coincide, Playwright non riscarica nulla.

## Verifica

```bash
~/.local/share/venvs/crawl4ai/bin/crwl https://example.com -o markdown | head -20
```

Deve uscire markdown con il contenuto della pagina. Se il browser non parte, `crawl4ai-doctor`
elenca le librerie di sistema mancanti.
