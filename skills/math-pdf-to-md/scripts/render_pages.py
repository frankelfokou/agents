#!/usr/bin/env python3
"""Render pagina per pagina di un PDF in PNG, a risoluzione nativa.

Uso:
    python3 render_pages.py documento.pdf /tmp/opencode/p2 [--dpi 150]
    python3 render_pages.py documento.pdf /tmp/opencode/p2 --crop 5 60,300,700,900 --zoom 3

--crop accetta: numero di pagina (1-based), riquadro x0,y0,x1,y1 sui pixel della
pagina intera, fattore di ingrandimento. Utile per le zone dense di simboli.
"""
import argparse
import pathlib
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("outdir")
    ap.add_argument("--dpi", type=int, default=150, help="risoluzione di render (default 150)")
    ap.add_argument("--crop", nargs=3, metavar=("PAGINA", "RIQUADRO", "ZOOM"))
    args = ap.parse_args()

    import pypdfium2 as pdfium

    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    doc = pdfium.PdfDocument(args.pdf)
    scale = args.dpi / 72

    if args.crop:
        page_no, box, zoom = args.crop
        x0, y0, x1, y1 = (int(v) for v in box.split(","))
        img = doc[int(page_no) - 1].render(scale=scale).to_pil()
        crop = img.crop((x0, y0, x1, y1))
        f = float(zoom)
        from PIL import Image

        crop = crop.resize((int(crop.width * f), int(crop.height * f)), Image.LANCZOS)
        path = out / f"crop_p{int(page_no):02d}.png"
        crop.save(path)
        print(path)
        return 0

    for i, page in enumerate(doc, 1):
        img = page.render(scale=scale).to_pil()
        path = out / f"p{i:02d}.png"
        img.save(path)
    print(f"{len(doc)} pagine -> {out} ({img.size[0]}x{img.size[1]} px, {args.dpi} dpi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
