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

AUDIT = """<!doctype html>
<html lang="it"><head><meta charset="utf-8"><title>audit di leggibilità</title>
<style>
 body{{font:13px/1.5 ui-monospace,monospace;margin:0;padding:24px;background:#0f1115;color:#e6eaef}}
 h1{{font-size:16px;margin:0 0 12px}} table{{border-collapse:collapse;font-size:12px}}
 td,th{{border:1px solid #262e38;padding:3px 8px;text-align:left}} .ok{{color:#4ade80}} .ko{{color:#f87171}}
 iframe{{position:absolute;left:-99999px;width:1100px;height:900px;border:0}}
</style></head><body>
<h1>Audit di leggibilità — {n_basi} basi × 2 temi</h1>
<p id="esito">misura in corso…</p>
<table id="tabella"></table>
{frames}
<script>
const frames = [...document.querySelectorAll('iframe')];
const wait = f => new Promise(r => f.contentDocument?.readyState === 'complete' ? r() : f.addEventListener('load', r, {{once:true}}));
const nums = c => (c.match(/[\d.]+/g) ?? []).map(Number);
const lum = ([r,g,b]) => {{ const k = v => {{ v/=255; return v<=0.03928 ? v/12.92 : ((v+0.055)/1.055)**2.4; }}; return 0.2126*k(r)+0.7152*k(g)+0.0722*k(b); }};
const ratio = (a,b) => {{ const la=lum(a), lb=lum(b), hi=Math.max(la,lb), lo=Math.min(la,lb); return (hi+0.05)/(lo+0.05); }};
const bgOf = (el, doc) => {{ let n = el; while (n && n !== doc.documentElement) {{ const v = nums(getComputedStyle(n).backgroundColor); if (v[3] === undefined || v[3] > 0.5) return v.slice(0,3); n = n.parentElement; }} return nums(getComputedStyle(doc.body).backgroundColor).slice(0,3); }};
const sel = 'h1, td strong, td.ui-num, th, p, label, .ui-muted, .ui-badge, button, code, pre.ui-log, header';
(async () => {{
  await Promise.all(frames.map(wait));
  // ricarica i fogli e ATTENDE il loro load: senza attesa si misura un CSS
  // a metà caricamento, e i colori risultano misti (falso allarme)
  const bust = Date.now();
  await Promise.all(frames.map(async f => {{
    const doc = f.contentDocument;
    await Promise.all([...doc.querySelectorAll('link[rel=stylesheet]')].map(l => new Promise(res => {{
      const nuovo = l.cloneNode();
      nuovo.href = l.href.split('?')[0] + '?bust=' + bust;
      nuovo.onload = nuovo.onerror = () => res();
      l.replaceWith(nuovo);
    }})));
    const st = doc.createElement('style');
    st.textContent = '*,*::before,*::after{{transition:none!important;animation:none!important}}';
    doc.head.append(st);
  }}));
  await new Promise(r => setTimeout(r, 120));
  const righe = []; let coppie = 0, minimo = 99, rotti = 0;
  const pausa = (ms) => new Promise(r => setTimeout(r, ms));
  for (const f of frames) {{
    const doc = f.contentDocument, base = f.dataset.base;
    for (const tema of ['dark','light']) {{
      doc.documentElement.setAttribute('data-theme', tema);
      await pausa(140);  // il tema cambia le variabili: si misura dopo
      let peggiore = 99, fail = [];
      for (const el of doc.querySelectorAll(sel)) {{
        coppie++;
        const cs = getComputedStyle(el);
        const r = ratio(nums(cs.color).slice(0,3), bgOf(el, doc));
        minimo = Math.min(minimo, r); peggiore = Math.min(peggiore, r);
        const soglia = parseFloat(cs.fontSize) >= 18 ? 3 : 4.5;
        if (r < soglia) fail.push(`${{el.tagName.toLowerCase()}}="${{(el.textContent||'').trim().slice(0,10)}}" ${{r.toFixed(2)}}`);
      }}
      // canvas: html e body devono essere lo stesso colore del token --color-bg
      const htmlBg = getComputedStyle(doc.documentElement).backgroundColor;
      const bodyBg = getComputedStyle(doc.body).backgroundColor;
      const hexToRgb = h => h.length === 6 ? [0,2,4].map(i => parseInt(h.slice(i,i+2),16)) : null;
      const target = hexToRgb(getComputedStyle(doc.documentElement).getPropertyValue('--color-bg').trim().replace('#',''));
      const same = c => {{ const v = nums(c); return target && Math.abs(v[0]-target[0]) < 3 && Math.abs(v[1]-target[1]) < 3 && Math.abs(v[2]-target[2]) < 3; }};
      const canvasOk = (htmlBg === 'rgba(0, 0, 0, 0)' || same(htmlBg)) && same(bodyBg);
      if (!canvasOk) {{ fail.push(`canvas html=${{htmlBg}} body=${{bodyBg}}`); }}
      rotti += fail.length;
      righe.push(`<tr><td>${{base}}</td><td>${{tema}}</td><td class="${{fail.length ? 'ko' : 'ok'}}">${{fail.length ? fail.slice(0,3).join(' · ') : 'ok'}}</td><td>${{peggiore.toFixed(2)}}</td></tr>`);
    }}
  }}
  document.getElementById('tabella').innerHTML = '<tr><th>base</th><th>tema</th><th>sotto soglia</th><th>minimo</th></tr>' + righe.join('');
  document.getElementById('esito').innerHTML = rotti
    ? `<span class="ko">${{rotti}} coppie sotto soglia</span> su ${{coppie}} misurate`
    : `<span class="ok">tutte leggibili</span> — ${{coppie}} coppie misura­te, minimo ${{minimo.toFixed(2)}}:1`;
}})();
</script>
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
    frames = "\n".join(
        f'<iframe data-base="{b}" src="{brands and json.loads(Path(brands[0]).read_text()).get("slug", "brand")}/{b}/ui/dashboard.html"></iframe>'
        for b in basi
    )
    (out / "audit.html").write_text(AUDIT.format(n_basi=len(basi), frames=frames), encoding="utf-8")
    print(f"audit: {out / 'audit.html'}")
    print(f"\nindice: {out / 'index.html'}")
    print(f"servi con: python3 -m http.server 8080 -d {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
