"""Accesso alla fonte esterna (World Bank API) con cache su disco.

Separare il caricamento dall'interfaccia permette di testarlo da solo:

    python3 wb.py                 # stampa righe, tempo e cache
    python3 wb.py --refresh       # ignora la cache
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import pandas as pd

API = "https://api.worldbank.org/v2/country/{countries}/indicator/{ind}"

INDICATORS = {
    "SP.POP.TOTL": "Popolazione, totale",
    "NY.GDP.PCAP.CD": "PIL pro capite (USD correnti)",
    "SP.DYN.LE00.IN": "Vita attesa alla nascita (anni)",
}

CACHE = Path(__file__).resolve().parent / ".cache"


def fetch(countries: list[str], indicator: str, years: int = 30,
          refresh: bool = False, timeout: float = 20.0) -> pd.DataFrame:
    """Scarica (o rilegge dalla cache) una serie World Bank."""
    CACHE.mkdir(exist_ok=True)
    key = f"{indicator}_{'-'.join(sorted(countries))}_{years}.json"
    path = CACHE / key

    if path.exists() and not refresh:
        payload = json.loads(path.read_text())
        origin = "cache"
    else:
        url = API.format(countries=";".join(countries), ind=indicator)
        params = {"format": "json", "per_page": 20000, "date": f"1990:2026"}
        t0 = time.perf_counter()
        r = httpx.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        payload = r.json()
        path.write_text(json.dumps(payload))
        origin = f"rete {time.perf_counter()-t0:.2f}s"

    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise RuntimeError(f"risposta inattesa dall'API per {indicator}")

    rows = []
    for item in payload[1]:
        if item.get("value") is None:
            continue
        rows.append({
            "paese": item["country"]["value"],
            "iso3": item["countryiso3code"],
            "anno": int(item["date"]),
            "valore": float(item["value"]),
            "indicatore": indicator,
            "indicatore_nome": INDICATORS.get(indicator, indicator),
        })
    df = pd.DataFrame(rows).sort_values(["paese", "anno"])
    df.attrs["origin"] = origin
    df.attrs["scaricato"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return df


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--countries", default="ITA;FRA;DEU;ESP")
    ap.add_argument("--indicator", default="SP.POP.TOTL", choices=list(INDICATORS))
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    t0 = time.perf_counter()
    df = fetch(args.countries.split(";"), args.indicator, refresh=args.refresh)
    print(f"🟢 {len(df)} righe · {df['paese'].nunique()} paesi · "
          f"anni {df['anno'].min()}-{df['anno'].max()} · "
          f"origine {df.attrs['origin']} · totale {time.perf_counter()-t0:.2f}s")
    last = df[df["anno"] == df["anno"].max()].sort_values("valore", ascending=False)
    print(last[["paese", "anno", "valore"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
