#!/usr/bin/env python3
"""decide.py — sceglie la base UI progetto per progetto, e dice perché.

La scelta non è "quale framework è migliore": è "quale base costa meno per
questo progetto". Qui si risponde con dei vincoli, non con un ranking assoluto.

Esempi:
    python3 decide.py --stack css --page dashboard --density alta
    python3 decide.py --stack react --page console --license permissiva
    python3 decide.py --list
    python3 decide.py --stack css --page logs --json

Le risposte sono deterministiche: stessi vincoli, stessa scelta.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE / "bases.json"

PAGES = {
    "dashboard": {"fits": ["dashboard", "console", "tabelle", "dashboard multi-vista"], "nome": "pannello con più viste"},
    "console": {"fits": ["console", "dashboard", "tabelle dense", "tabelle", "infrastruttura"], "nome": "console infrastrutturale"},
    "form": {"fits": ["form", "pagina singola", "wizard", "wizard multi-step"], "nome": "form e configurazione"},
    "logs": {"fits": ["dashboard", "console", "tabelle dense", "log", "observability"], "nome": "log e osservabilità"},
    "docs": {"fits": ["developer portal", "documentazione tecnica", "code review", "CI/CD"], "nome": "portale per sviluppatori"},
    "prototipo": {"fits": ["prototipo", "pagina singola", "form"], "nome": "prototipo veloce"},
}


def load() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def score(entry: dict, args) -> tuple[int, list[str]]:
    """Punteggio e motivazioni. I filtri duri escludono, non penalizzano."""
    motivi: list[str] = []
    punti = 0

    if args.page:
        richiesti = PAGES[args.page]["fits"]
        colpi = [f for f in richiesti if f in entry.get("fits", [])]
        if colpi:
            punti += 3 * len(colpi)
            motivi.append(f"copre {args.page} ({', '.join(colpi[:3])})")
        else:
            motivi.append(f"nessuna casella per {args.page}")
            punti -= 3

    if args.density == "alta" and "tabelle" in entry.get("fits", []):
        punti += 2
        motivi.append("nato per tabelle dense")
    if args.density == "bassa" and entry.get("gzip_kb", 999) < 60:
        punti += 1
        motivi.append("impatto minimo sulla pagina")

    if args.bundle == "piccolo":
        if entry.get("gzip_kb", 999) <= 90:
            punti += 2
            motivi.append(f"{entry['gzip_kb']} KB gzip")
        else:
            punti -= 4
            motivi.append(f"{entry['gzip_kb']} KB gzip: sopra il budget")

    lic = entry.get("license", "")
    if args.license == "permissiva":
        if any(x in lic for x in ("SSPL", "Elastic", "AGPL")):
            motivi.append("licenza non permissiva")
            punti -= 6
        elif "MIT" in lic or "Apache" in lic:
            punti += 1
            motivi.append("licenza permissiva")

    if args.origin == "devops" and entry.get("origin", "").lower() in (
        "red hat", "aws", "github", "grafana labs", "cloudflare", "elastic", "ibm",
    ):
        punti += 2
        motivi.append(f"proviene da {entry['origin']}")
    if args.origin == "neutra" and entry.get("origin") == "community":
        punti += 1
        motivi.append("nessuna identità aziendale imposta")

    return punti, motivi


def hard_filter(entry: dict, args) -> str | None:
    kind = entry.get("kind", "react")
    if args.stack == "css" and kind != "css":
        return "richiede un build React"
    if args.stack == "react" and kind != "react":
        return "solo CSS, pensato per HTML server-side"
    if args.build == "no" and kind == "react":
        return "richiede un build"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stack", choices=["css", "react"], help="cosa può usare il progetto")
    ap.add_argument("--page", choices=sorted(PAGES), help="il tipo di schermata dominante")
    ap.add_argument("--density", choices=["alta", "bassa"], default="alta")
    ap.add_argument("--bundle", choices=["piccolo", "qualsiasi"], default="qualsiasi")
    ap.add_argument("--license", choices=["permissiva", "qualsiasi"], default="permissiva")
    ap.add_argument("--origin", choices=["devops", "neutra"], help="vuoi l'estetica di uno strumento DevOps o no")
    ap.add_argument("--build", choices=["si", "no"], help="il progetto ha una pipeline di build")
    ap.add_argument("--list", action="store_true", help="elenca il catalogo")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    data = load()
    if args.list:
        for e in data["bases"] + data["react"]:
            kind = e.get("kind", "react")
            print(f"{e['id']:16} {kind:5} {e['license']:32} {e.get('gzip_kb', '—'):>5} KB  {e['name']}")
        print(f"\nverificato: {data['verified']}")
        return 0

    if not args.stack:
        ap.error("serve --stack css|react (oppure --list)")

    candidati = data["bases"] if args.stack == "css" else data["react"]
    esclusi, valutati = [], []
    for entry in candidati:
        motivo = hard_filter(entry, args)
        if motivo:
            esclusi.append((entry["id"], motivo))
            continue
        punti, motivi = score(entry, args)
        valutati.append((punti, entry, motivi))
    valutati.sort(key=lambda t: -t[0])

    if args.json:
        print(json.dumps({
            "scelta": valutati[0][1]["id"] if valutati else None,
            "classifica": [{"id": e["id"], "punti": p, "motivi": m} for p, e, m in valutati],
            "esclusi": [{"id": i, "motivo": m} for i, m in esclusi],
        }, indent=2, ensure_ascii=False))
        return 0

    if not valutati:
        print("nessuna base compatibile con questi vincoli", file=sys.stderr)
        return 1

    p, best, motivi = valutati[0]
    print(f"base scelta: {best['id']}  ({best['name']}, {best['license']})")
    print(f"  perché: {'; '.join(motivi)}")
    if best.get("why"):
        print(f"  natura: {best['why']}")
    if best.get("avoid"):
        print(f"  evitala se: {', '.join(best['avoid'])}")
    print(f"  installa: {best.get('install') or 'vedi documentazione'}")
    print(f"  pagina di partenza: ui/dashboard.html")
    print()
    print("alternative, in ordine:")
    for p2, e, m in valutati[1:3]:
        print(f"  {e['id']:12} {p2:>3} pt  {e['license']:10} {'; '.join(m[:2])}")
    if esclusi:
        print("\nescluse dai vincoli:")
        for i, m in esclusi:
            print(f"  {i:12} {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
