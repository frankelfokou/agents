#!/usr/bin/env python3
"""demo.py — costruisce in un colpo solo tutte le pagine brandizzate.

Per ogni base CSS installabile e per ogni brand richiesto crea
<out>/<brand>/<base>/ui/... e un indice <out>/index.html. Gli asset pesanti
restano nei loro `<base>/ui/`, così si può aprire una pagina sola.

Uso:
    python3 demo.py                      # solo Poste, tutte le basi, in ~/ui-demo
    python3 demo.py --out /tmp/x         # altra destinazione
    python3 demo.py --brand brand/posteitaliane/brand.json --brand brand/altro/brand.json
    python3 demo.py --base tabler --base carbon

Poi: python3 -m http.server 8080 -d ~/ui-demo
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INSTALL = HERE / "install.sh"
CATALOG = HERE / "bases.json"

INDICE = """<!doctype html>
<html lang="it"><head><meta charset="utf-8"><title>ui-kit — pagine brandizzate</title>
<style>
 body{{font:14px/1.5 Inter,system-ui,sans-serif;margin:0;padding:32px;background:#0f1115;color:#e6eaef}}
 h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:15px;margin:28px 0 8px;color:#e6eaef}}
 p{{color:#9aa4b2;font-size:13px;margin:0 0 16px}}
 ul{{list-style:none;padding:0;display:grid;gap:8px;max-width:900px}}
 li{{border:1px solid #262e38;border-radius:4px;padding:10px 14px}}
 a{{color:#e6eaef;font-weight:600;text-decoration:none}} a:hover{{text-decoration:underline}}
 code{{font-family:"JetBrains Mono",monospace;font-size:12px;color:#9aa4b2}}
 span{{color:#708095;font-size:12px}}
</style></head><body>
<h1>Pagine brandizzate</h1>
<p>Stessa pagina e stesso brand su ogni base CSS installabile. Generato da <code>ui-kit/demo.py</code>.</p>
{blocchi}
</body></html>
"""


def basi_css() -> list[str]:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    return [b["id"] for b in data["bases"] if b.get("kind") == "css"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path.home() / "ui-demo")
    ap.add_argument("--brand", action="append", default=[], help="brand.json (default: posteitaliane)")
    ap.add_argument("--base", action="append", default=[], help="limita ad alcune basi")
    ap.add_argument("--layout", default="dashboard")
    args = ap.parse_args()

    brands = args.brand or [str(HERE / "brand" / "posteitaliane" / "brand.json")]
    basi = args.base or basi_css()
    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    blocchi = []
    for brand_path in brands:
        spec = json.loads(Path(brand_path).read_text(encoding="utf-8"))
        nome, slug = spec.get("name", "brand"), spec.get("slug", "brand")
        righe = []
        for base in basi:
            dest = out / slug / base
            if dest.exists():
                shutil.rmtree(dest)
            r = subprocess.run(
                ["bash", str(INSTALL), base, str(dest), "--brand", str(Path(brand_path).resolve()), "--layout", args.layout],
                capture_output=True, text=True,
            )
            if r.returncode != 0:
                print(f"! {slug}/{base}: {r.stderr.strip()[:120]}", file=sys.stderr)
                continue
            righe.append(f'    <li><a href="{slug}/{base}/ui/dashboard.html">{base}</a> '
                         f'<span>— layout {args.layout}</span><br><code>vendor/{base}.css</code></li>')
            print(f"+ {slug}/{base}")
        blocchi.append(f'<h2>{nome}</h2>\n  <ul>\n' + "\n".join(righe) + "\n  </ul>")

    (out / "index.html").write_text(INDICE.format(blocchi="\n".join(blocchi)), encoding="utf-8")
    print(f"\nindice: {out / 'index.html'}")
    print(f"servi con: python3 -m http.server 8080 -d {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
