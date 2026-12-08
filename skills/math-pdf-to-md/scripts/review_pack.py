#!/usr/bin/env python3
"""Prepara il pacchetto per la verifica incrociata (fase F8).

    python3 review_pack.py --pdf appunti.pdf --md nota.md --out /tmp/review

Crea, in --out:
    pages/pNN.png     le pagine del PDF, 120 dpi, una per pagina
    figures/*.png     ogni figura SVG citata nella nota, rasterizzata a 344 px
    MANIFEST.md       cosa guardare e con quale elenco di controllo

Il sotto-agente di verifica legge il manifest e i file che elenca.
"""
import argparse
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--md", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpi", type=int, default=120)
    ap.add_argument("--width", type=int, default=344)
    args = ap.parse_args()

    import pypdfium2 as pdfium

    md = pathlib.Path(args.md).resolve()
    pdf = pathlib.Path(args.pdf).resolve()
    out = pathlib.Path(args.out)
    pages, figs = out / "pages", out / "figures"
    pages.mkdir(parents=True, exist_ok=True)
    figs.mkdir(parents=True, exist_ok=True)

    doc = pdfium.PdfDocument(str(pdf))
    for i, page in enumerate(doc, 1):
        page.render(scale=args.dpi / 72).to_pil().save(pages / f"p{i:02d}.png")

    text = md.read_text(encoding="utf-8")
    refs = re.findall(r"!\[\[([^\]|]+\.svg)", text)
    base = md.parent
    for ref in refs:
        # Obsidian risolve per nome: prova accanto alla nota, in images/, poi nel vault
        name = pathlib.Path(ref).name
        cand = [base / ref, base / "images" / name]
        src = next((c.resolve() for c in cand if c.exists()), None)
        if src is None:
            hits = list(base.parent.glob(f"**/{name}"))
            src = hits[0].resolve() if hits else None
        if src is None:
            print(f"figura mancante: {ref}", file=sys.stderr)
            continue
        stem = src.stem
        for w in (args.width, 700):
            subprocess.run([str(HERE / "render_svg.sh"), str(src), str(w),
                            "--out", str(figs / f"{stem}_{w}.png")],
                           check=False, stdout=subprocess.DEVNULL)

    heads = re.findall(r"^#{2,3} (.+)$", text, re.M)
    math_n = len(re.findall(r"\$\$", text)) // 2 + len(re.findall(r"(?<!\$)\$[^$\n]+\$", text))
    manifest = [
        "# Pacchetto di verifica",
        "",
        f"- PDF di origine: `{pdf}` ({len(doc)} pagine → `pages/`)",
        f"- Nota prodotta: `{md}` ({len(text.splitlines())} righe, {math_n} espressioni matematiche)",
        f"- Figure: {len(refs)} ({', '.join(refs) if refs else 'nessuna'}) → `figures/`, a 344 px e 700 px",
        "",
        "## Struttura dichiarata dalla nota",
        "",
        *[f"- `{h}`" for h in heads],
        "",
        "## Elenco di controllo",
        "",
        "1. **Copertura** — ogni enunciato, ipotesi, passaggio di dimostrazione, esempio e",
        "   osservazione del PDF ha un corrispondente nella nota. Elenca ciò che manca",
        "   (pagina del PDF → punto della nota) e ciò che è in più.",
        "2. **Fedeltà delle formule** — simboli, indici, estremi delle somme, casi.",
        "   Segnala le differenze con la formula del PDF accanto.",
        "3. **Figure** — per ognuna: assi con `x` e `y` alle estremità, griglia, titolo in",
        "   basso, legenda se ci sono più simboli, stessa scala sui due assi salvo diversa",
        "   indicazione del PDF, contenuto centrato, nessun taglio a 344 e 700 px,",
        "   numeri e regioni coerenti con il disegno originale.",
        "4. **Autosufficienza** — nessun riferimento a pagine o alla trascrizione, rinvii",
        "   interni risolti, ordine logico che regge senza il PDF.",
        "5. **Forma** — grassetto (non titoli) per esempi e dimostrazioni, catene di",
        "   uguaglianze spaziate, nessun segno di fine dimostrazione.",
        "",
        "## Come riportare",
        "",
        "Verdetto unico `PASS` oppure `FAIL`, poi una tabella:",
        "",
        "| Gravità | Dove (PDF) | Dove (nota) | Cosa |",
        "| --- | --- | --- | --- |",
        "",
        "Gravità: `bloccante` (contenuto mancante o errato, figura sbagliata o tagliata),",
        "`minore` (forma, ordine, dettaglio leggibile). Non modificare alcun file.",
    ]
    (out / "MANIFEST.md").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    print(f"{len(doc)} pagine, {len(refs)} figure -> {out}/MANIFEST.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
