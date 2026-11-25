---
name: markitdown
description: |
  Convert any document or media file to Markdown with Microsoft MarkItDown, for reading,
  summarizing, searching or feeding an LLM pipeline. Use for PDF, Word (.docx), PowerPoint
  (.pptx), Excel (.xlsx/.xls), HTML, EPUB, CSV, JSON, XML, ZIP, Outlook .msg, images, audio
  and YouTube URLs — especially when you need the *text* of a file rather than a faithful
  copy, or when you want one tool for mixed formats (batch conversion, knowledge base
  ingestion, quick inspection of a deck or spreadsheet). Do NOT use it when the deliverable
  is an edited Office file or a high-fidelity layout: use the docx, pdf, pptx or xlsx skill.
license: MIT (MarkItDown, Microsoft)
---

# MarkItDown: file → Markdown

Wrapper operativo attorno a [microsoft/markitdown](https://github.com/microsoft/markitdown), utility Python che converte documenti in Markdown pensato per essere letto da un modello: titoli, liste, tabelle e link vengono preservati, l'impaginazione no.

## Quando usarla

| Situazione | Perché markitdown |
|---|---|
| Leggere il contenuto di un PDF, DOCX, PPTX, XLSX senza modificarlo | un solo comando, output pulito e token-efficient |
| Convertire una cartella mista di documenti in `.md` | `scripts/convert.sh` gestisce file e cartelle |
| Alimentare un indice, una ricerca semantica o un RAG | Markdown è il formato di ingestione naturale |
| Estrarre il testo da HTML, EPUB, CSV, JSON, XML, ZIP, `.msg` | convertitori dedicati, senza scrivere parser |
| Trascrivere un URL YouTube o i metadati EXIF di un'immagine | supportato, ma richiede rete (vedi *Limiti*) |

**Non usarla** quando serve alta fedeltà o un file Office in uscita: per creare o modificare `.docx`, `.pptx`, `.xlsx` o PDF usare le skill `docx`, `pptx`, `xlsx`, `pdf`. Per un foglio di calcolo in cui contano le coordinate delle celle, markitdown non le espone: aprire con `openpyxl`.

## Comandi

```bash
markitdown file.pdf                      # Markdown su stdout
markitdown file.pdf -o file.md           # su file
cat file.pdf | markitdown                # da stdin
markitdown --list-plugins                # plugin di terze parti installati
markitdown --use-plugins file.pdf        # abilita i plugin
```

Batch, con output in una cartella dedicata:

```bash
~/.agents/skills/markitdown/scripts/convert.sh -o markdown/ documenti/
```

Lo script converte ogni file trovato, mantiene il nome base e stampa `OK`/`ERR` per file; non si ferma al primo errore e non sovrascrive altro che i `.md` di destinazione.

## API Python

```python
from markitdown import MarkItDown

md = MarkItDown(enable_plugins=False)
print(md.convert("report.docx").markdown)   # .text_content è il nome legacy
```

Per un file locale conviene `md.convert_local("report.docx")`: `convert()` accetta anche URI remoti, quindi è più permissivo di quanto serva.

## Limiti da tenere presenti

- **Non è un convertitore ad alta fedeltà.** L'output è per il modello, non per la stampa: colonne, posizionamento e stili vanno persi.
- **PDF scansionati**: nessun OCR. Se il testo estratto è vuoto o insensato, passare a `pytesseract` + `pdf2image` (skill `pdf`).
- **Excel**: una tabella Markdown per foglio, senza coordinate di cella e senza formule valutate. Per modifiche usare `openpyxl`.
- **Immagini e audio**: didascalia e trascrizione passano da servizi cloud (`llm_client`, Azure), non funzionano offline; senza client si ottengono solo i metadati EXIF.
- **Azure Document Intelligence / Content Understanding**: solo se l'utente ha endpoint e chiave; sono chiamate fatturate. Non attivarle di iniziativa.
- **Sicurezza**: markitdown legge con i privilegi del processo e segue gli URI che riceve. Non passargli input non fidati (path arbitrari, URL interni) in contesti condivisi.

## Dipendenze

`markitdown` richiede Python 3.10–3.14 e i suoi extra. Su questa macchina è installato in user-site con Python 3.14 di Homebrew (`/opt/homebrew/opt/python@3.14`), che è il `python3` del PATH:

```bash
python3 -m pip install --user --break-system-packages 'markitdown[all]'
```

`[all]` copre PDF, DOCX, PPTX, XLSX/XLS, Outlook, audio e YouTube. Extra singoli: `[pdf]`, `[docx]`, `[pptx]`, `[xlsx]`, `[xls]`, `[outlook]`, `[audio-transcription]`, `[youtube-transcription]`, `[az-doc-intel]`, `[az-content-understanding]`.

Verifica rapida:

```bash
python3 -c "import markitdown, sys; print(markitdown.__version__, sys.version.split()[0])"
markitdown --help | head -5
```

## Fonte

Skill scritta in questa cartella a partire dalla documentazione ufficiale di [microsoft/markitdown](https://github.com/microsoft/markitdown) (licenza MIT), non copiata da una skill di terzi.
