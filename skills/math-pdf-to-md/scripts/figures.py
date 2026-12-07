#!/usr/bin/env python3
"""Aiuti per figure deterministiche di matematica (matplotlib).

    from figures import setup, grid_axes, save_centered, ellipse_poly, add_region
    setup()
    fig, ax = plt.subplots(figsize=(3.2, 3.4))
    grid_axes(ax, 5, 5)
    save_centered(fig, [ax], "fig.svg")

Cosa garantiscono:
- griglia chiara, tacche intere, `x` e `y` alle estremità con punta di freccia;
- stessa scala sui due assi (`aspect="equal"`);
- testo convertito in tracciati: nessuna dipendenza dal font di sistema;
- ritaglio simmetrico sul contenuto: la figura sta al centro dell'immagine;
- `width`/`height` rimossi dal tag `<svg>`: si adatta al riquadro.
"""
from __future__ import annotations

import pathlib
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

INK = "#1e1e1e"
MUTED = "#5c636a"
DOT = "#1971c2"
ACCENT = "#e03131"
AXIS = "#495057"
GRID = "#e7e9eb"
BG = "#ffffff"

PALETTE = ["#74c0fc", "#8ce99a", "#ffc078", "#b197fc", "#ffd8a8", "#b2f2bb"]


def setup(base_size: float = 7.5) -> None:
    plt.rcParams.update({
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": base_size,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": MUTED,
        "axes.linewidth": 0.9,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.labelsize": base_size,
        "ytick.labelsize": base_size,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.major.pad": 2,
        "ytick.major.pad": 2,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
    })


def grid_axes(ax, nx: int, ny: int, equal: bool = True) -> None:
    """Griglia 1..nx x 1..ny con assi etichettati alle estremità."""
    ax.set_xlim(0.5, nx + 0.5)
    ax.set_ylim(0.5, ny + 0.5)
    if equal:
        ax.set_aspect("equal", adjustable="box")
        ax.set_anchor("S")
    ax.set_xticks(range(1, nx + 1))
    ax.set_yticks(range(1, ny + 1))
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.annotate("", xy=(1.035, 0), xytext=(0.99, 0), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=AXIS, lw=0.9, shrinkA=0, shrinkB=0))
    ax.annotate("", xy=(0, 1.035), xytext=(0, 0.99), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=AXIS, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text(1.07, 0, "x", transform=ax.transAxes, ha="left", va="center", fontsize=7.5, color=MUTED)
    ax.text(0, 1.07, "y", transform=ax.transAxes, ha="center", va="bottom", fontsize=7.5, color=MUTED)


def save_centered(fig, axes, path, pad: float = 0.14) -> pathlib.Path:
    """Salva ritagliando un riquadro simmetrico rispetto agli assi."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    tight = fig.get_tightbbox(r)
    inv = fig.dpi_scale_trans.inverted()
    boxes = [a.get_tightbbox(r).transformed(inv) for a in axes]
    cx = (min(b.x0 for b in boxes) + max(b.x1 for b in boxes)) / 2
    hw = max(cx - tight.x0, tight.x1 - cx) + pad
    box = Bbox.from_extents(cx - hw, tight.y0 - pad, cx + hw, tight.y1 + pad)

    path = pathlib.Path(path)
    fig.savefig(path, format="svg", transparent=False, bbox_inches=box, pad_inches=0)
    plt.close(fig)
    svg = path.read_text(encoding="utf-8")
    i = svg.index("<svg")
    j = svg.index(">", i)
    head = re.sub(r'\s(width|height)="[^"]*"', "", svg[i:j])
    path.write_text(svg[:i] + head + svg[j:], encoding="utf-8")
    return path


def ellipse_poly(cx, cy, rx, ry, n: int = 720):
    """Ellisse come poligono shapely, per calcolare le regioni di un diagramma di Eulero."""
    from shapely.geometry import Polygon as SPolygon

    t = np.linspace(0, 2 * np.pi, n)
    return SPolygon(np.c_[cx + rx * np.cos(t), cy + ry * np.sin(t)])


def add_region(ax, geom, color, zorder: int = 1) -> None:
    """Colora su ax una regione shapely (anche multipoligono)."""
    for g in getattr(geom, "geoms", [geom]):
        if g.geom_type == "Polygon" and not g.is_empty:
            ax.add_patch(Polygon(np.asarray(g.exterior.coords), closed=True,
                                 facecolor=color, edgecolor="none", zorder=zorder))


def put(ax, geom, text, size: float = 8.5) -> None:
    """Scrive un'etichetta nel punto rappresentativo calcolato di una regione."""
    p = geom.representative_point()
    ax.text(p.x, p.y, text, ha="center", va="center", fontsize=size, color=INK, zorder=3)
