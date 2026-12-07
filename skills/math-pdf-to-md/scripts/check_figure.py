#!/usr/bin/env python3
"""Misura la figura: fondo bianco, margini, centratura, nessun taglio.

Uso:  python3 check_figure.py figura.png [--tol 4] [--pad 8]

Il PNG deve essere la figura renderizzata su fondo bianco (vedi render_svg.sh).
Esce 0 se i margini sono simmetrici entro la tolleranza e il contenuto non tocca
il bordo; 1 altrimenti.
"""
import argparse
import sys

import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--tol", type=int, default=4, help="scarto massimo fra margini (px)")
    ap.add_argument("--pad", type=int, default=8, help="distanza minima del contenuto dal bordo (px)")
    ap.add_argument("--ink", type=int, default=200, help="soglia di inchiostro (0-255)")
    args = ap.parse_args()

    from PIL import Image

    im = Image.open(args.png).convert("L")
    a = np.asarray(im)

    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    white = all(c > 250 for c in corners)

    ink = a < args.ink
    if not ink.any():
        print("figura vuota")
        return 1
    rows = np.where(ink.any(axis=1))[0]
    cols = np.where(ink.any(axis=0))[0]
    left, right = int(cols.min()), int(a.shape[1] - 1 - cols.max())
    top, bottom = int(rows.min()), int(a.shape[0] - 1 - rows.max())

    print(f"{args.png}: {a.shape[1]}x{a.shape[0]} px | fondo bianco: {'sì' if white else 'NO'}")
    print(f"  sx={left} dx={right} (Δ={abs(left-right)}) | alto={top} basso={bottom} (Δ={abs(top-bottom)})")

    ok = True
    if not white:
        print("  errore: la figura non ha fondo bianco pieno")
        ok = False
    if abs(left - right) > args.tol:
        print(f"  errore: non centrata in orizzontale (Δ {abs(left-right)} px > {args.tol})")
        ok = False
    if abs(top - bottom) > args.tol:
        print(f"  errore: non centrata in verticale (Δ {abs(top-bottom)} px > {args.tol})")
        ok = False
    if min(left, right, top, bottom) < args.pad:
        print(f"  errore: contenuto troppo vicino al bordo (min {min(left,right,top,bottom)} px < {args.pad})")
        ok = False
    print("  ok" if ok else "  KO")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
