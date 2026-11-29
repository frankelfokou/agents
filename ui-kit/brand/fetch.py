#!/usr/bin/env python3
"""fetch.py — scarica gli asset di brand elencati in un file brand.json.

Non indovina nulla: ogni URL sta nel brand.json con la sua licenza, e qui
viene solo scaricato, verificato e registrato (sha256 + data + content-type).

Uso:
    python3 fetch.py posteitaliane.json [--force]

Scrive in <cartella>/assets/ e aggiorna <cartella>/assets/SOURCES.md.
Rifiuta schemi diversi da http/https, risposte non 2xx, content-type fuori
whitelist e file oltre --max-bytes (default 2 MiB).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ALLOWED = {
    "image/svg+xml",
    "image/png",
    "image/jpeg",
    "image/webp",
    "font/woff2",
    "application/font-woff2",
    "text/css",
    "text/html",  # solo per estrarre colori, non diventa asset
}
UA = "ui-kit-fetch/1 (+https://opencode.ai)"


def download(url: str, dest: Path, max_bytes: int) -> tuple[str, str, int]:
    if not url.startswith(("http://", "https://")):
        raise SystemExit(f"rifiutato: schema non http(s) in {url}")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if ctype not in ALLOWED:
                raise SystemExit(f"rifiutato: content-type {ctype!r} per {url}")
            data = r.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise SystemExit(f"rifiutato: oltre {max_bytes} byte: {url}")
            final = r.geturl()
    except urllib.error.URLError as e:
        raise SystemExit(f"errore di rete su {url}: {e}") from e
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return ctype, final, len(data)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("brand", type=Path, help="file brand.json")
    ap.add_argument("--force", action="store_true", help="riscarica anche se il file esiste")
    ap.add_argument("--max-bytes", type=int, default=2 * 1024 * 1024)
    args = ap.parse_args()

    spec = json.loads(args.brand.read_text(encoding="utf-8"))
    base = args.brand.resolve().parent
    assets = base / "assets"
    rows = []

    for src in spec.get("sources", []):
        url, save_as = src["url"], src.get("save_as")
        if not save_as:
            continue
        dest = assets / save_as
        if dest.exists() and not args.force:
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            rows.append((save_as, url, "cached", src.get("license", ""), digest))
            print(f"= {save_as} (già presente)")
            continue
        ctype, final, size = download(url, dest, args.max_bytes)
        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
        rows.append((save_as, final, f"{ctype} {size}B", src.get("license", ""), digest))
        print(f"+ {save_as}  {ctype}  {size}B  {digest[:12]}")

    sources_md = base / "assets" / "SOURCES.md"
    lines = [
        f"# Sorgenti degli asset — {spec.get('name', spec.get('slug', 'brand'))}",
        "",
        f"Scaricati il {dt.date.today().isoformat()} con `brand/fetch.py`.",
        "",
        "| File | URL | Tipo/taglia | Licenza | sha256 |",
        "|---|---|---|---|---|",
    ]
    for name, url, info, license_, digest in rows:
        lines.append(f"| `{name}` | {url} | {info} | {license_} | `{digest[:16]}…` |")
    lines += [
        "",
        "Gli asset di un marchio restano del titolare: questo file esiste per",
        "tracciare provenienza e licenza, non per concederne l'uso.",
    ]
    sources_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nscritto {sources_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
