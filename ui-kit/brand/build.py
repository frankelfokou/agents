#!/usr/bin/env python3
"""build.py — brand.json → brand.css, asset e verifiche.

Genera in <brand>/out/:
    brand.css              tutti i ruoli della palette, light e dark
    assets/logo.svg        logo ripulito (metadati e namespace rimossi)
    assets/logo-mono.svg   monocromatico, da un file senza fondo pieno
    assets/mark.svg        marchio quadrato: sigla se il brand non ha simbolo
    assets/favicon.svg     favicon vettoriale
    assets/sprite.svg      icone brand come <symbol id="i-brand-...">
    contrast.md            rapporti WCAG misurati sulla palette finale
    quality.md             qualità delle sorgenti: viewBox, raster incorporati, densità

Con --raster genera anche i PNG (favicon 32, apple-touch 180, icona 512,
logo 3x) usando resvg, così nessun contesto deve ingrandire un vettore
sbagliato: se `resvg` non c'è, lo dice e salta solo quel passo.

Uso:
    python3 build.py posteitaliane/brand.json [--strict] [--raster] [--out DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from palette import build as build_palette  # noqa: E402
from palette import contrast, dominant_colors  # noqa: E402

# ruoli che un brand può ridefinire; gli stati restano semantici
ROLES = (
    "bg", "surface", "surface2", "border", "borderStrong",
    "text", "textMuted", "textFaint",
    "accent", "accentFg", "accentHover", "focus",
    "ok", "warn", "fail", "info",
)
CRITICAL = (
    ("text", "bg", 4.5), ("text", "surface", 4.5), ("textMuted", "surface2", 4.5),
    ("textFaint", "bg", 4.5), ("accentFg", "accent", 4.5),
    ("ok", "surface", 4.5), ("warn", "surface", 4.5), ("fail", "surface", 4.5),
    ("info", "surface", 4.5), ("borderStrong", "surface", 3.0),
)


def kebab(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", value).lower()


def sanitize_svg(raw: str, *, mono: str | None = None) -> str:
    """Riduce un SVG scaricato all'essenziale e verifica che resti XML valido."""
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", raw)
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r"<metadata\b[^>]*>.*?</metadata>|<metadata\b[^>]*/>", "", svg, flags=re.S)
    svg = re.sub(
        r"<(?:sodipodi|inkscape|dc|cc|rdf):\w+\b[^>]*>.*?</(?:sodipodi|inkscape|dc|cc|rdf):\w+>",
        "", svg, flags=re.S,
    )
    svg = re.sub(r"<(?:sodipodi|inkscape|dc|cc|rdf):\w+\b[^>]*/>", "", svg, flags=re.S)
    svg = re.sub(r"<defs\b[^>]*>\s*</defs>|<defs\b[^>]*/>", "", svg)
    svg = re.sub(r'\sxmlns:[a-zA-Z]+="[^"]*"', "", svg)
    svg = re.sub(r'\s[a-zA-Z]+:[a-zA-Z-]+="[^"]*"', "", svg)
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


def inspect_svg(raw: str, name: str) -> list[str]:
    """Controlli di qualità: un asset ingrandito si vede subito in produzione."""
    notes = []
    if "<image" in raw or "data:image/" in raw:
        notes.append(f"**{name}: contiene un raster incorporato** — a qualunque dimensione si veda, la risoluzione è quella del bitmap")
    if "viewBox=" not in raw:
        notes.append(f"{name}: manca `viewBox`, l'asset si scala male")
    vb = re.search(r'viewBox="([\d.\s-]+)"', raw)
    if vb:
        parts = [float(x) for x in vb.group(1).split()]
        if len(parts) == 4 and parts[2] > 0:
            notes.append(f"{name}: viewBox {parts[2]:g}×{parts[3]:g}, rapporto {parts[2] / parts[3]:.2f}")
            if parts[2] < 32:
                notes.append(f"**{name}: unità piccolissime ({parts[2]:g})** — probabile disegno pensato per un font-icona")
    if re.search(r'<text\b', raw):
        notes.append(f"{name}: il testo è scritto come `<text>`; se il font non c'è, il logo cambia forma — meglio i tracciati")
    return notes


# Adattatori: mappano la nostra palette sulle variabili dei framework, così
# anche i LORO componenti (pf-v6-c-button, cds--btn, btn, …) prendono il brand.
ADAPTERS = {
    "pico": ("pico.min.css", {
        "--pico-primary": "accent", "--pico-primary-background": "accent",
        "--pico-primary-hover": "accentHover", "--pico-color": "text",
        "--pico-background-color": "bg", "--pico-card-background-color": "surface",
        "--pico-border-color": "border", "--pico-muted-color": "textMuted",
    }),
    "tabler": ("tabler.min.css", {
        "--tblr-primary": "accent", "--tblr-body-bg": "bg",
        "--tblr-body-color": "text", "--tblr-border-color": "border",
        "--tblr-bg-surface": "surface", "--tblr-link-color": "accent",
    }),
    "primer": ("primer.css", {
        "--fgColor-accent": "accent", "--fgColor-default": "text",
        "--fgColor-muted": "textMuted", "--bgColor-default": "bg",
        "--bgColor-muted": "surface2", "--borderColor-default": "border",
        "--fgColor-success": "ok", "--fgColor-danger": "fail",
        "--fgColor-attention": "warn", "--bgColor-accent-emphasis": "accent",
    }),
    "patternfly": ("patternfly.min.css", {
        "--pf-t--global--color--brand--default": "accent",
        "--pf-t--global--color--brand--hover": "accentHover",
        "--pf-t--global--color--brand--clicked": "accentHover",
        "--pf-t--global--color--status--success--default": "ok",
        "--pf-t--global--color--status--danger--default": "fail",
        "--pf-t--global--color--status--warning--default": "warn",
        "--pf-t--global--background--color--primary--default": "bg",
        "--pf-t--global--background--color--primary--hover": "surface2",
        "--pf-t--global--background--color--secondary--default": "surface",
        "--pf-t--global--text--color--regular": "text",
        "--pf-t--global--border--color--default": "border",
    }),
    "carbon": ("carbon.min.css", {
        "--cds-background": "bg", "--cds-layer": "surface",
        "--cds-layer-accent": "surface2", "--cds-border-subtle": "border",
        "--cds-text-primary": "text", "--cds-text-secondary": "textMuted",
        "--cds-interactive": "accent", "--cds-support-success": "ok",
        "--cds-support-error": "fail", "--cds-support-warning": "warn",
        "--cds-support-info": "info",
        "--cds-button-primary": "accent", "--cds-button-primary-hover": "accentHover",
        "--cds-button-primary-active": "accentHover",
        "--cds-button-danger-primary": "fail", "--cds-button-danger-hover": "fail",
    }),
}


def write_adapters(out: Path, roles: dict, bases_dir: Path) -> list[str]:
    """Un file per framework, con i soli ruoli che quel framework conosce."""
    adir = out / "adapters"
    adir.mkdir(parents=True, exist_ok=True)
    scritti = []
    for name, (css_file, mapping) in ADAPTERS.items():
        css_path = bases_dir / css_file
        known = css_path.read_text(encoding="utf-8", errors="replace") if css_path.exists() else ""
        ignoti = [var for var in mapping if known and var not in known]
        lines = [f"/* {name}.css — adattatore di brand generato da brand/build.py",
                 "   Da caricare dopo il CSS del framework. */", ":root {"]
        for var, role in mapping.items():
            lines.append(f"  {var}: {roles['light'][role]};")
        lines += ["}", "", '[data-theme="dark"] {']
        for var, role in mapping.items():
            lines.append(f"  {var}: {roles['dark'][role]};")
        lines += ["}", "", "@media (prefers-color-scheme: dark) {",
                  '  :root:not([data-theme="light"]) {']
        for var, role in mapping.items():
            lines.append(f"    {var}: {roles['dark'][role]};")
        lines += ["  }", "}", ""]
        (adir / f"{name}.css").write_text("\n".join(lines), encoding="utf-8")
        scritti.append(f"{name}.css ({len(mapping)} variabili" + (f", {len(ignoti)} non trovate nel CSS" if ignoti else "") + ")")
    return scritti


def lettermark(letters: str, bg: str, fg: str, radius: float = 4) -> str:
    size = 64
    font = 26 if len(letters) <= 2 else 20
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" '
        f'aria-label="{letters}">'
        f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>'
        f'<text x="50%" y="50%" dy=".35em" text-anchor="middle" fill="{fg}" '
        f'font-family="Inter, \'DejaVu Sans\', Arial, sans-serif" font-weight="700" font-size="{font}">{letters}</text>'
        f"</svg>\n"
    )


def rasterize(svg: Path, out_png: Path, width: int) -> bool:
    resvg = shutil.which("resvg") or str(Path.home() / ".local/bin/resvg")
    if not Path(resvg).exists():
        return False
    out_png.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        [resvg, "--quiet", "--width", str(width), str(svg), str(out_png)],
        capture_output=True, text=True,
    )
    return r.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("brand", type=Path)
    ap.add_argument("--strict", action="store_true", help="esce 1 se una coppia critica non passa")
    ap.add_argument("--raster", action="store_true", help="genera anche i PNG con resvg")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    spec = json.loads(args.brand.read_text(encoding="utf-8"))
    base = args.brand.resolve().parent
    out = args.out or base / "out"
    (out / "assets").mkdir(parents=True, exist_ok=True)

    logo_spec = spec.get("logo", {})
    logo_src = base / "assets" / logo_spec["file"] if logo_spec.get("file") else None
    mono_src = base / "assets" / logo_spec["mono_file"] if logo_spec.get("mono_file") else None

    # ---- palette: seme esplicito oppure estratto dal logo ----
    pal_spec = spec.get("palette", {})
    seed = pal_spec.get("seed")
    quality: list[str] = []
    if logo_src and logo_src.exists():
        if logo_src.suffix.lower() != ".svg":
            quality.append(
                f"**{logo_src.name}: logo raster** — la definizione è quella dei pixel; "
                "chiedi la versione SVG o almeno una PNG a 4x dell'uso previsto"
            )
        else:
            quality += inspect_svg(logo_src.read_text(encoding="utf-8", errors="replace"), logo_spec.get("file", "logo.svg"))
        if not seed and pal_spec.get("auto"):
            found = dominant_colors(logo_src.read_text(encoding="utf-8", errors="replace"))
            if found:
                seed = found[0]
                quality.append(f"seme estratto dal logo: {seed} (candidati: {', '.join(found)})")
    if not seed:
        seed = spec.get("colors", {}).get("light", {}).get("accent")
    if not seed:
        raise SystemExit("nessun seme: aggiungi palette.seed, palette.auto con un logo, o colors.light.accent")

    generated = build_palette(seed, pal_spec.get("secondary"))
    roles: dict[str, dict[str, str]] = {}
    for theme in ("light", "dark"):
        merged = dict(generated[theme])
        merged.update({k: v for k, v in spec.get("colors", {}).get(theme, {}).items() if k in ROLES})
        roles[theme] = {k: v for k, v in merged.items() if k in ROLES}
    unknown = sorted(set(spec.get("colors", {}).get("light", {})) - set(ROLES))
    if unknown:
        print(f"! ruoli ignorati: {', '.join(unknown)}", file=sys.stderr)

    css = [
        f"/* brand.css — {spec.get('name', '')}, generato da brand/build.py",
        f"   Seme: {seed} | secondario: {generated.get('secondary') or '—'}",
        "   Si carica dopo tokens.css: ridefinisce la palette, non le regole di layout. */",
        ":root {",
    ]
    for role, value in roles["light"].items():
        css.append(f"  --color-{kebab(role)}: {value};")
    if generated.get("secondary"):
        css.append(f"  --brand-secondary: {generated['secondary']};")
        css.append(f"  --brand-rule: 2px solid {generated['secondary']};")
    for role, value in spec.get("radius", {}).items():
        css.append(f"  --radius-{role}: {value};")
    if spec.get("font", {}).get("sans"):
        family = ", ".join(f'"{f}"' if " " in f else f for f in spec["font"]["sans"])
        css.append(f"  --font-sans: {family};")
    css.append("}")
    css += ["", '[data-theme="dark"] {']
    css += [f"  --color-{kebab(role)}: {value};" for role, value in roles["dark"].items()]
    css += ["}", "", "@media (prefers-color-scheme: dark) {", '  :root:not([data-theme="light"]) {']
    css += [f"    --color-{kebab(role)}: {value};" for role, value in roles["dark"].items()]
    css += ["  }", "}"]

    # ---- asset ----
    if logo_src and logo_src.exists():
        raw = logo_src.read_text(encoding="utf-8", errors="replace")
        sanitized = sanitize_svg(raw)
        (out / "assets" / "logo.svg").write_text(sanitized, encoding="utf-8")
        ratio = None
        vb = re.search(r'viewBox="([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)"', sanitized)
        if vb and float(vb.group(4)) > 0:
            ratio = float(vb.group(3)) / float(vb.group(4))
        # Il path è relativo a base.css (ui/base.css), che è dove il var() viene
        # consumato: un url() dentro una custom property si risolve lì, non in
        # brand.css. Il layout è fissato dall'installer, quindi il percorso è noto.
        logo_for_css = "brand/assets/logo-mono.svg" if (mono_src and mono_src.exists()) else "brand/assets/logo.svg"
        css += ["", f':root {{ --brand-logo: url("{logo_for_css}"); }}']
        if ratio:
            css += [f":root {{ --brand-logo-ratio: {ratio:.3f}; }}"]
        if mono_src and mono_src.exists():
            (out / "assets" / "logo-mono.svg").write_text(
                sanitize_svg(mono_src.read_text(encoding="utf-8", errors="replace"), mono="currentColor"),
                encoding="utf-8",
            )

    mark = spec.get("mark", {})
    if mark.get("letters"):
        svg = lettermark(mark["letters"], mark.get("bg") or roles["light"]["accent"],
                         mark.get("fg") or roles["light"]["accentFg"], float(mark.get("radius", 4)))
        (out / "assets" / "mark.svg").write_text(svg, encoding="utf-8")
        (out / "assets" / "favicon.svg").write_text(svg, encoding="utf-8")

    icons = spec.get("icons", [])
    if icons:
        symbols = [
            f'<symbol id="i-brand-{i["name"]}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + "".join(i.get("paths", [])) + "</symbol>"
            for i in icons
        ]
        (out / "assets" / "sprite.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">'
            + "".join(symbols) + "</svg>\n", encoding="utf-8",
        )

    (out / "brand.css").write_text("\n".join(css) + "\n", encoding="utf-8")
    adattatori = write_adapters(out, roles, HERE / "bases")
    quality.extend("adattatore " + a for a in adattatori)

    # ---- PNG: nessun contesto deve ingrandire un vettore ----
    if args.raster:
        made = []
        mark_svg = out / "assets" / "favicon.svg"
        for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon-180.png"), (512, "icon-512.png")):
            if mark_svg.exists() and rasterize(mark_svg, out / "assets" / name, size):
                made.append(f"{name} ({size}px)")
        logo_out = out / "assets" / "logo.svg"
        if logo_out.exists():
            vb = re.search(r'viewBox="0 0 ([\d.]+)', logo_out.read_text(encoding="utf-8"))
            width = max(1200, int(float(vb.group(1)) * 3)) if vb else 1200
            if rasterize(logo_out, out / "assets" / "logo@3x.png", width):
                made.append(f"logo@3x.png ({width}px)")
        quality.append("PNG generati: " + (", ".join(made) if made else "nessuno (resvg assente?)"))

    # ---- misure ----
    rows, failures = [], 0
    for theme in ("light", "dark"):
        colors = roles[theme]
        for fg, bg, target in CRITICAL:
            if fg in colors and bg in colors:
                ratio = contrast(colors[fg], colors[bg])
                ok = ratio >= target
                failures += 0 if ok else 1
                rows.append(f"| {theme} | `{fg}` su `{bg}` | {ratio:.2f} | {target} | {'ok' if ok else '**BASSO**'} |")
    (out / "contrast.md").write_text(
        f"# Contrasto — {spec.get('name', '')}\n\nSeme `{seed}`. Palette generata in OKLCH, misure sulla palette finale.\n\n"
        "| tema | coppia | rapporto | soglia | esito |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    (out / "quality.md").write_text(
        f"# Qualità degli asset — {spec.get('name', '')}\n\n" + "\n".join(f"- {q}" for q in quality) + "\n",
        encoding="utf-8",
    )

    print(f"palette da seme {seed}" + (f" + {generated['secondary']}" if generated.get("secondary") else ""))
    print("\n".join(rows))
    print("\nqualità:\n" + "\n".join(f"  - {q}" for q in quality))
    print(f"\nscritto {out}")
    if failures and args.strict:
        print(f"\n{failures} coppie sotto soglia", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
