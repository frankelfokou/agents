#!/usr/bin/env python3
"""palette.py — genera una palette coerente da un colore di brand.

Da un colore seme (e un eventuale secondario) costruisce tutti i ruoli del kit
in OKLCH: i neutri prendono una traccia della tinta del brand, le superfici
seguono una scala regolare di luminosità, e ogni coppia testo/sfondo viene
portata sopra soglia modificando *la luminosità*, mai la soglia.

Solo libreria standard: nessuna dipendenza su nessuna delle due macchine.

Uso come libreria:
    from palette import build, dominant_colors
    pal = build("#0047bb", secondary="#eedc00")
    pal["light"]["bg"], pal["dark"]["accent"]

Da riga di comando (per ispezionare):
    python3 palette.py "#0047bb" [--secondary "#eedc00"] [--json]
"""

from __future__ import annotations

import json
import math
import re
import sys

# ---------------------------------------------------------------- colore/OKLCH


def hex_to_rgb(value: str) -> tuple[float, float, float]:
    h = value.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def rgb_to_hex(rgb: tuple[float, float, float]) -> str:
    def q(c: float) -> int:
        return max(0, min(255, round(c * 255)))
    return "#{:02x}{:02x}{:02x}".format(*(q(c) for c in rgb))


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def hex_to_oklch(value: str) -> tuple[float, float, float]:
    r, g, b = (_srgb_to_linear(c) for c in hex_to_rgb(value))
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l_, m_, s_))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Converte in sRGB, riducendo la croma fino a rientrare nel gamut."""
    def to_rgb(L: float, C: float) -> tuple[float, float, float]:
        hr = math.radians(H)
        a, b = C * math.cos(hr), C * math.sin(hr)
        l_ = L + 0.3963377774 * a + 0.2158037573 * b
        m_ = L - 0.1055613458 * a - 0.0638541728 * b
        s_ = L - 0.0894841775 * a - 1.2914855480 * b
        l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
        return (
            +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
        )

    for attempt in range(24):
        lin = to_rgb(L, C * (1 - attempt / 24) if attempt else C)
        if all(-0.0005 <= v <= 1.0005 for v in lin):
            return rgb_to_hex(tuple(_linear_to_srgb(max(0.0, min(1.0, v))) for v in lin))
    return rgb_to_hex(tuple(_linear_to_srgb(max(0.0, min(1.0, v))) for v in to_rgb(L, 0)))


def luminance(hex_color: str) -> float:
    r, g, b = (_srgb_to_linear(c) for c in hex_to_rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _fits(fg: str, bg: str, target: float) -> bool:
    return contrast(fg, bg) >= target


def fit_contrast(lch: tuple[float, float, float], bg: str, target: float, *, darker: bool) -> tuple[float, float, float]:
    """Muove la luminosità (non la tinta) finché la coppia non passa."""
    L, C, H = lch
    for _ in range(40):
        if _fits(oklch_to_hex(L, C, H), bg, target):
            return L, C, H
        L += -0.01 if darker else 0.01
        if L <= 0.02 or L >= 0.99:
            break
    return max(0.02, min(0.99, L)), C, H


# ------------------------------------------------------------------- palette

# ruoli generati; gli stati restano semantici come tinta, cambia solo la
# luminosità per garantire leggibilità sul tema
STATUS_HUES = {"ok": 150.0, "warn": 80.0, "fail": 25.0, "info": 250.0}


def build(seed: str, secondary: str | None = None, *, tint: float = 1.0) -> dict:
    """Costruisce light e dark da un colore seme.

    `tint` scala quanta tinta del brand entra nei neutri (1 = default, 0 =
    neutri grigi puri). La tinta non supera mai croma 0.03: oltre, i grigi
    diventano colorati e l'interfaccia sembra un tema, non uno strumento.
    """
    Ls, Cs, Hs = hex_to_oklch(seed)
    neutral_c = min(0.030, Cs * 0.16) * tint

    def n(L: float, c: float | None = None) -> str:
        return oklch_to_hex(L, (c if c is not None else neutral_c), Hs)

    light: dict[str, str] = {}
    light["bg"] = n(0.982, neutral_c * 0.55)
    light["surface"] = n(0.996, neutral_c * 0.25)
    light["surface2"] = n(0.958, neutral_c * 0.80)
    light["border"] = n(0.905, neutral_c * 0.95)
    light["text"] = n(0.235, neutral_c * 1.6)
    light["textMuted"] = n(0.470, neutral_c * 1.5)
    light["textFaint"] = n(0.560, neutral_c * 1.4)
    # il testo è testo a ogni dimensione: si porta sopra 4.5:1 sul fondo reale
    for role in ("text", "textMuted", "textFaint"):
        L, C, H = hex_to_oklch(light[role])
        L, C, H = fit_contrast((L, C, H), light["bg"], 4.5, darker=True)
        light[role] = oklch_to_hex(L, C, H)

    dark: dict[str, str] = {}
    dark["bg"] = n(0.185, neutral_c * 1.1)
    dark["surface"] = n(0.225, neutral_c * 1.2)
    dark["surface2"] = n(0.275, neutral_c * 1.4)
    dark["border"] = n(0.335, neutral_c * 1.5)
    dark["text"] = n(0.945, neutral_c * 0.5)
    dark["textMuted"] = n(0.745, neutral_c * 1.0)
    dark["textFaint"] = n(0.640, neutral_c * 1.1)
    for role in ("text", "textMuted", "textFaint"):
        L, C, H = hex_to_oklch(dark[role])
        L, C, H = fit_contrast((L, C, H), dark["bg"], 4.5, darker=False)
        dark[role] = oklch_to_hex(L, C, H)

    # bordi dei controlli: 3:1 sul fondo (WCAG 1.4.11), non decorativi
    for theme, mapping in ((light, "light"), (dark, "dark")):
        base_bg = theme["surface"] if mapping == "light" else theme["surface2"]
        L, C, H = hex_to_oklch(theme["border"])
        L, C, H = fit_contrast((L, C, H), base_bg, 3.0, darker=(mapping == "light"))
        theme["borderStrong"] = oklch_to_hex(L, C, H)

    # accenti: il seme in chiaro, schiarito in scuro finché il testo passa
    accent_light = seed
    fg_light = "#ffffff" if contrast("#ffffff", accent_light) >= contrast("#0f1115", accent_light) else "#0f1115"
    L, C, H = fit_contrast(hex_to_oklch(accent_light), light["surface"], 4.5, darker=True)
    accent_light = oklch_to_hex(L, C, H)
    fg_light = "#ffffff" if contrast("#ffffff", accent_light) >= 4.5 else "#0f1115"
    light["accent"] = accent_light
    light["accentFg"] = fg_light
    light["accentHover"] = oklch_to_hex(max(0.02, L - 0.07), C, H)
    light["focus"] = accent_light

    La, Ca, Ha = hex_to_oklch(seed)
    La = max(La, 0.68)
    La, Ca, Ha = fit_contrast((La, Ca, Ha), dark["surface"], 4.5, darker=False)
    accent_dark = oklch_to_hex(La, Ca, Ha)
    dark["accent"] = accent_dark
    dark["accentFg"] = "#0f1115" if contrast("#0f1115", accent_dark) >= contrast("#ffffff", accent_dark) else "#ffffff"
    dark["accentHover"] = oklch_to_hex(min(0.97, La + 0.08), Ca, Ha)
    dark["focus"] = accent_dark

    # stati: tinta fissa, luminosità aggiustata sul tema. Se la tinta del brand
    # è troppo vicina a quella di uno stato, quello stato si sposta: un brand
    # blu non deve rendere "info" indistinguibile dall'azione primaria.
    for name, hue in STATUS_HUES.items():
        delta = abs((hue - Hs + 180) % 360 - 180)
        if delta < 30:
            hue = 200.0 if name == "info" else (hue + 45) % 360
        C = 0.15
        L, C, H = fit_contrast((0.52, C, hue), light["surface"], 4.5, darker=True)
        light[name] = oklch_to_hex(L, C, H)
        L, C, H = fit_contrast((0.80, 0.13, hue), dark["surface"], 4.5, darker=False)
        dark[name] = oklch_to_hex(L, C, H)

    out = {"light": light, "dark": dark, "meta": {"seed": seed, "secondary": secondary, "hue": round(Hs, 1)}}
    if secondary:
        out["secondary"] = secondary
    return out


def dominant_colors(svg_or_css: str, limit: int = 4) -> list[str]:
    """Colori più frequenti in un SVG o CSS, esclusi bianco, nero e grigi.

    Serve per non scrivere a mano il seme: si legge dal file ufficiale.
    """
    counts: dict[str, int] = {}
    for m in re.finditer(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", svg_or_css):
        value = "#" + m.group(1).lower()
        if len(value) == 4:
            value = "#" + "".join(c * 2 for c in value[1:])
        L, C, _ = hex_to_oklch(value)
        if C < 0.04 or L > 0.96 or L < 0.05:  # neutri: non sono la tinta del brand
            continue
        counts[value] = counts.get(value, 0) + 1
    return [c for c, _ in sorted(counts.items(), key=lambda kv: -kv[1])][:limit]


def report(pal: dict) -> str:
    rows = []
    for theme in ("light", "dark"):
        colors = pal[theme]
        for fg, bg, target in (
            ("text", "bg", 4.5), ("text", "surface", 4.5), ("textMuted", "surface2", 4.5),
            ("textFaint", "bg", 4.5), ("accentFg", "accent", 4.5),
            ("ok", "surface", 4.5), ("warn", "surface", 4.5), ("fail", "surface", 4.5),
            ("info", "surface", 4.5), ("borderStrong", "surface", 3.0),
        ):
            r = contrast(colors[fg], colors[bg])
            rows.append(f"| {theme} | `{fg}` su `{bg}` | {r:.2f} | {target} | {'ok' if r >= target else '**BASSO**'} |")
    return "\n".join(rows)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    secondary = None
    if "--secondary" in sys.argv:
        secondary = sys.argv[sys.argv.index("--secondary") + 1]
    pal = build(args[0], secondary)
    if "--json" in sys.argv:
        print(json.dumps(pal, indent=2))
    else:
        print("| tema | coppia | rapporto | soglia | esito |")
        print("|---|---|---|---|---|")
        print(report(pal))
    return 0


if __name__ == "__main__":
    sys.exit(main())
