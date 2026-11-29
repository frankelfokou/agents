#!/usr/bin/env python3
"""build.py — trasforma un brand.json in brand.css + asset pronti da usare.

Produce, in <brand>/out/:
    brand.css        override dei token, da caricare DOPO tokens.css
    assets/logo.svg  logo ripulito (metadati e namespace rimossi)
    assets/logo-mono.svg  versione monocromatica (currentColor)
    assets/mark.svg  marchio quadrato: logo se c'è, sigla altrimenti
    assets/favicon.svg   favicon quadrata
    assets/sprite.svg    icone brand come <symbol id="i-brand-...">
    contrast.md      rapporti WCAG delle coppie testo/sfondo

Non inventa colori: se una coppia non raggiunge la soglia lo dice e, con
--strict, esce con errore.

Uso:
    python3 build.py posteitaliane.json [--strict] [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ruoli che un brand può ridefinire; gli stati restano semantici di proposito
ROLES = (
    "bg", "surface", "surface2", "border", "borderStrong",
    "text", "textMuted", "textFaint",
    "accent", "accentFg", "accentHover", "focus",
)
CRITICAL = (("text", "bg", 4.5), ("text", "surface", 4.5), ("accentFg", "accent", 4.5))


def kebab(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", value).lower()


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def mix(hex_color: str, other: str, weight: float) -> str:
    a, b = hex_color.lstrip("#"), other.lstrip("#")
    out = []
    for i in (0, 2, 4):
        ca, cb = int(a[i:i + 2], 16), int(b[i:i + 2], 16)
        out.append(round(ca * weight + cb * (1 - weight)))
    return "#" + "".join(f"{c:02x}" for c in out)


def sanitize_svg(raw: str, *, mono: str | None = None) -> str:
    """Riduce un SVG scaricato all'essenziale: via dichiarazione XML, metadati
    degli editor, attributi con namespace e unità fisiche. Verifica con un
    parser che il risultato sia ancora XML valido."""
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", raw)
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r"<metadata\b[^>]*>.*?</metadata>|<metadata\b[^>]*/>", "", svg, flags=re.S)
    svg = re.sub(
        r"<(?:sodipodi|inkscape|dc|cc|rdf):\w+\b[^>]*>.*?</(?:sodipodi|inkscape|dc|cc|rdf):\w+>",
        "", svg, flags=re.S,
    )
    svg = re.sub(r"<(?:sodipodi|inkscape|dc|cc|rdf):\w+\b[^>]*/>", "", svg, flags=re.S)
    svg = re.sub(r"<defs\b[^>]*>\s*</defs>|<defs\b[^>]*/>", "", svg)
    svg = re.sub(r'\sxmlns:[a-zA-Z]+="[^"]*"', "", svg)      # namespace dichiarati
    svg = re.sub(r'\s[a-zA-Z]+:[a-zA-Z-]+="[^"]*"', "", svg)   # attributi con namespace
    svg = re.sub(r'\sversion="[^"]*"', "", svg)
    if "viewBox=" not in svg:
        w = re.search(r'width="([\d.]+)', svg)
        h = re.search(r'height="([\d.]+)', svg)
        if w and h:
            svg = svg.replace("<svg", f'<svg viewBox="0 0 {w.group(1)} {h.group(1)}"', 1)
    svg = re.sub(r'\swidth="[^"]*mm"|\sheight="[^"]*mm"', "", svg)
    svg = re.sub(r"\s+", " ", svg).replace("> <", "><")
    if mono:
        svg = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', f'fill="{mono}"', svg)
        svg = re.sub(r"fill:(#[0-9a-fA-F]{3,6})", f"fill:{mono}", svg)
    svg = svg.strip() + "\n"
    import xml.etree.ElementTree as ET
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        raise SystemExit(f"sanitize_svg ha prodotto XML non valido: {e}")
    return svg


def lettermark(letters: str, bg: str, fg: str, radius: float = 4) -> str:
    size = 64
    font = 26 if len(letters) <= 2 else 20
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" '
        f'aria-label="{letters}">'
        f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>'
        f'<text x="50%" y="50%" dy=".35em" text-anchor="middle" fill="{fg}" '
        f'font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="{font}">{letters}</text>'
        f"</svg>\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("brand", type=Path)
    ap.add_argument("--strict", action="store_true", help="esce con errore se una coppia critica non passa")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    spec = json.loads(args.brand.read_text(encoding="utf-8"))
    base = args.brand.resolve().parent
    out = args.out or base / "out"
    (out / "assets").mkdir(parents=True, exist_ok=True)

    colors = spec.get("colors", {})
    light = {k: v for k, v in colors.get("light", {}).items() if k in ROLES}
    dark = {k: v for k, v in colors.get("dark", {}).items() if k in ROLES}
    unknown = sorted(set(colors.get("light", {})) - set(ROLES))
    if unknown:
        print(f"! ruoli ignorati (non brandizzabili): {', '.join(unknown)}", file=sys.stderr)

    # riempie i buchi prima di generare un derivato
    if "accentHover" not in light and "accent" in light:
        light["accentHover"] = mix(light["accent"], "#000000", 0.85)
    if "accentHover" not in dark and "accent" in dark:
        dark["accentHover"] = mix(dark["accent"], "#ffffff", 0.85)

    css = [
        f"/* brand.css — generato da brand/build.py per {spec.get('name', '')}",
        "   Si carica dopo tokens.css: ridefinisce solo i ruoli elencati. */",
        ":root {",
    ]
    for role, value in light.items():
        css.append(f"  --color-{kebab(role)}: {value};")
    for role, value in spec.get("radius", {}).items():
        css.append(f"  --radius-{role}: {value};")
    if spec.get("font", {}).get("sans"):
        family = ", ".join(f'"{f}"' if " " in f else f for f in spec["font"]["sans"])
        css.append(f"  --font-sans: {family};")
    css.append("}")
    if dark:
        css.append("")
        css.append('[data-theme="dark"] {')
        for role, value in dark.items():
            css.append(f"  --color-{kebab(role)}: {value};")
        css.append("}")
        css.append("")
        css.append("@media (prefers-color-scheme: dark) {")
        css.append('  :root:not([data-theme="light"]) {')
        for role, value in dark.items():
            css.append(f"    --color-{kebab(role)}: {value};")
        css.append("  }")
        css.append("}")
    logo = spec.get("logo", {})
    # logo ripulito + monocromatico
    logo_src = base / "assets" / logo.get("file", "logo.svg") if logo.get("file") else None
    mono_src = base / "assets" / logo["mono_file"] if logo.get("mono_file") else None
    if logo_src and logo_src.exists():
        raw = logo_src.read_text(encoding="utf-8", errors="replace")
        (out / "assets" / "logo.svg").write_text(sanitize_svg(raw), encoding="utf-8")
        if mono_src and mono_src.exists():
            (out / "assets" / "logo-mono.svg").write_text(
                sanitize_svg(mono_src.read_text(encoding="utf-8", errors="replace"), mono="currentColor"),
                encoding="utf-8",
            )
        elif logo.get("mono_file"):
            print(f"! mono_file mancante: {logo['mono_file']}", file=sys.stderr)
        css.append("")
        css.append(':root { --brand-logo: url("assets/logo.svg"); }')
        print(f"+ logo.svg / logo-mono.svg da {logo_src.name}")

    # marchio quadrato: sigla (se il brand non ha un simbolo proprio)
    mark = spec.get("mark", {})
    if mark.get("letters"):
        bg = mark.get("bg") or light.get("accent", "#111111")
        fg = mark.get("fg") or light.get("accentFg", "#ffffff")
        svg = lettermark(mark["letters"], bg, fg, float(mark.get("radius", 4)))
        (out / "assets" / "mark.svg").write_text(svg, encoding="utf-8")
        (out / "assets" / "favicon.svg").write_text(svg, encoding="utf-8")
        print(f"+ mark.svg / favicon.svg («{mark['letters']}»)")

    # icone aggiuntive definite a mano nel brand.json
    icons = spec.get("icons", [])
    if icons:
        symbols = []
        for icon in icons:
            name = icon["name"]
            body = "".join(icon.get("paths", []))
            symbols.append(
                f'<symbol id="i-brand-{name}" viewBox="0 0 24 24" fill="none" '
                f'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                f'stroke-linejoin="round">{body}</symbol>'
            )
        (out / "assets" / "sprite.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">'
            + "".join(symbols) + "</svg>\n",
            encoding="utf-8",
        )
        print(f"+ sprite.svg ({len(symbols)} icone brand)")

    (out / "brand.css").write_text("\n".join(css) + "\n", encoding="utf-8")

    # contrasto: si misura, non si spera
    rows, failures = [], 0
    for theme, spec_colors in (("light", light), ("dark", dark or {})):
        if not spec_colors:
            continue
        for fg, bg, threshold in CRITICAL:
            if fg in spec_colors and bg in spec_colors:
                ratio = contrast(spec_colors[fg], spec_colors[bg])
                ok = ratio >= threshold
                failures += 0 if ok else 1
                rows.append(f"| {theme} | `{fg}` su `{bg}` | {ratio:.2f} | {threshold} | {'ok' if ok else '**BASSO**'} |")
    report = [
        f"# Contrasto — {spec.get('name', '')}",
        "",
        "Calcolato dai colori di `brand.json`, non dal tema finale.",
        "",
        "| tema | coppia | rapporto | soglia | esito |",
        "|---|---|---|---|---|",
        *rows,
    ]
    (out / "contrast.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    print(f"\nscritto {out / 'brand.css'}")
    print("\n".join(rows) if rows else "nessuna coppia da verificare")
    if failures and args.strict:
        print(f"\n{failures} coppie sotto soglia: correggi brand.json", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
