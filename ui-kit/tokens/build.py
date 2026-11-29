#!/usr/bin/env python3
"""Genera tokens.css e tokens.tailwind.css dai token DTCG del kit.

Solo libreria standard: funziona identico su Linux e macOS senza installare
nulla. I riferimenti `{gruppo.token}` sono risolti prima dell'emissione.

Uso:
    python3 build.py            # scrive accanto a sé tokens.css e tokens.tailwind.css
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = re.compile(r"^\{([^{}]+)\}$")


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def flatten(node: dict, prefix: list[str] | None = None) -> dict[tuple[str, ...], dict]:
    """Appiattisce l'albero DTCG in {percorso: nodo-con-$value}."""
    prefix = prefix or []
    out = {}
    for key, value in node.items():
        if key.startswith("$"):
            continue
        if isinstance(value, dict) and "$value" in value:
            out[tuple(prefix + [key])] = value
        elif isinstance(value, dict):
            out.update(flatten(value, prefix + [key]))
    return out


def kebab(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", value).replace("_", "-").lower()


def css_value(node: dict, primitives: dict, resolving: tuple[str, ...] = ()) -> str:
    raw = node["$value"]
    if node.get("$type") == "fontFamily":
        family = ", ".join(f'"{f}"' if " " in f else f for f in raw)
        return family
    if not isinstance(raw, str):
        return str(raw)
    match = REF.match(raw.strip())
    if not match:
        return raw
    path = tuple(match.group(1).split("."))
    if path not in primitives:
        raise SystemExit(f"riferimento non risolto: {raw}")
    if path in resolving:
        raise SystemExit(f"riferimento circolare: {' -> '.join(resolving + path)}")
    return css_value(primitives[path], primitives, resolving + path)


def declarations(primitives: dict, semantic: dict, theme: str) -> list[str]:
    lines = []
    for path, node in primitives.items():
        if len(path) > 1 and path[0] == "color":
            name = "--color-" + "-".join(kebab(p) for p in path[1:])
        else:
            name = "--" + "-".join(kebab(p) for p in path)
        lines.append(f"  {name}: {css_value(node, primitives)};")
    for role, node in semantic[theme].items():
        lines.append(f"  --color-{kebab(role)}: {css_value(node, primitives)};")
    return lines


def main() -> int:
    base = load("base.json")
    semantic = load("semantic.json")
    primitives = flatten(base)

    light = declarations(primitives, semantic, "light")
    dark = declarations(primitives, semantic, "dark")

    css = [
        "/* Generato da build.py — non modificare a mano. Sorgenti: base.json, semantic.json */",
        ":root {",
        *light,
        "  color-scheme: light;",
        "}",
        "",
        "@media (prefers-color-scheme: dark) {",
        '  :root:not([data-theme="light"]) {',
        *[f"  {line}" for line in dark],
        "    color-scheme: dark;",
        "  }",
        "}",
        "",
        '[data-theme="dark"] {',
        *dark,
        "  color-scheme: dark;",
        "}",
        "",
    ]
    (HERE / "tokens.css").write_text("\n".join(css), encoding="utf-8")

    tailwind = [
        '/* Generato da build.py - Tailwind v4: @import "./tokens.tailwind.css"; */',
        "@theme {",
    ]
    for role, node in semantic["light"].items():
        value = css_value(node, primitives)
        tailwind.append(f"  --color-{kebab(role)}: {value};")
    for path, node in primitives.items():
        if path[0] in {"space", "radius", "text", "line", "duration", "font"}:
            tailwind.append(f"  --{'-'.join(kebab(p) for p in path)}: {css_value(node, primitives)};")
    tailwind += ["}", ""]
    (HERE / "tokens.tailwind.css").write_text("\n".join(tailwind), encoding="utf-8")

    print(f"scritto {HERE / 'tokens.css'} ({len(css)} righe)")
    print(f"scritto {HERE / 'tokens.tailwind.css'} ({len(tailwind)} righe)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
