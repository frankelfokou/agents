#!/usr/bin/env python3
"""Misura la figura resa da render_svg.sh: fondo proprio, margini, centratura.

Uso:  python3 check_figure.py figura.png [--tol 4] [--pad 6]

Il fondo dell'immagine è scuro, la figura ha un'area chiara propria: il controllo
ritaglia quell'area e misura i margini dell'inchiostro al suo interno.
Esce 0 se la figura è centrata entro la tolleranza e il contenuto non tocca il
bordo; 1 altrimenti.
"""
import argparse
import sys

import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--tol", type=int, default=4, help="scarto massimo fra margini orizzontali (px)")
    ap.add_argument("--tol-y", type=int, default=8,
                    help="scarto massimo fra margini verticali (px): il titolo in basso pesa")
    ap.add_argument("--pad", type=int, default=6, help="distanza minima del contenuto dal bordo (px)")
    ap.add_argument("--ink", type=int, default=200, help="soglia di inchiostro (0-255)")
    args = ap.parse_args()

    from PIL import Image

    a = np.asarray(Image.open(args.png).convert("L"))
    light = a > 200
    if not light.any():
        print(f"{args.png}: nessuna area chiara (figura senza fondo proprio?)")
        return 1

    rows = np.where(light.any(axis=1))[0]
    cols = np.where(light.any(axis=0))[0]
    y0, y1, x0, x1 = rows.min(), rows.max(), cols.min(), cols.max()
    card = a[y0:y1 + 1, x0:x1 + 1]
    corners = [card[0, 0], card[0, -1], card[-1, 0], card[-1, -1]]
    white = all(c > 250 for c in corners)

    ink = card < args.ink
    if not ink.any():
        print(f"{args.png}: area chiara ma nessun contenuto")
        return 1
    r = np.where(ink.any(axis=1))[0]
    c = np.where(ink.any(axis=0))[0]
    left, right = int(c.min()), int(card.shape[1] - 1 - c.max())
    top, bottom = int(r.min()), int(card.shape[0] - 1 - r.max())

    print(f"{args.png}: figura {card.shape[1]}x{card.shape[0]} px | angoli bianchi: "
          f"{'sì' if white else 'NO'}")
    print(f"  sx={left} dx={right} (Δ={abs(left-right)}) | alto={top} basso={bottom} "
          f"(Δ={abs(top-bottom)})")

    ok = True
    if not white:
        print("  errore: il fondo della figura non è bianco pieno")
        ok = False
    if abs(left - right) > args.tol:
        print(f"  errore: non centrata in orizzontale (Δ {abs(left-right)} > {args.tol} px)")
        ok = False
    if abs(top - bottom) > args.tol_y:
        print(f"  errore: non centrata in verticale (Δ {abs(top-bottom)} > {args.tol_y} px)")
        ok = False
    if min(left, right, top, bottom) < args.pad:
        print(f"  errore: contenuto troppo vicino al bordo (min {min(left, right, top, bottom)} < {args.pad} px)")
        ok = False
    print("  ok" if ok else "  KO")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
