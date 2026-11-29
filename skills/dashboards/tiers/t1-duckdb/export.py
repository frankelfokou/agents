#!/usr/bin/env python3
"""T1 · DuckDB come motore: legge la fonte (locale o HTTP), aggrega con SQL,
scrive un JSON statico che la pagina HTML consuma senza rete.

    python3 export.py                       # fonte remota di default
    python3 export.py --src file.csv --out data.json
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb

DEFAULT_SRC = ("https://raw.githubusercontent.com/plotly/datasets/"
               "master/gapminderDataFiveYear.csv")

SQL_POINTS = """
SELECT country, continent, year, lifeExp, gdpPercap, pop
FROM read_csv_auto('{src}')
ORDER BY year, country
"""

SQL_BY_YEAR = """
SELECT year, continent,
       count(*)                      AS n,
       round(avg(lifeExp), 2)        AS life_mean,
       round(avg(gdpPercap), 0)      AS gdp_mean,
       max(lifeExp)                  AS life_max,
       min(lifeExp)                  AS life_min
FROM read_csv_auto('{src}')
GROUP BY 1, 2
ORDER BY 1, 2
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC, help="file locale o URL (CSV/Parquet/JSON)")
    ap.add_argument("--out", default="data.json")
    ap.add_argument("--pretty", action="store_true", help="JSON indentato (piu' leggibile, piu' grande)")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    out = (here / args.out) if not Path(args.out).is_absolute() else Path(args.out)

    con = duckdb.connect()
    t0 = time.perf_counter()

    points = con.execute(SQL_POINTS.format(src=args.src)).fetch_arrow_table()
    by_year = con.execute(SQL_BY_YEAR.format(src=args.src)).fetchall()
    t_query = time.perf_counter() - t0

    payload = {
        "meta": {
            "source": args.src,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "rows": points.num_rows,
            "query_seconds": round(t_query, 3),
            "engine": f"duckdb {duckdb.__version__}",
        },
        "columns": ["country", "continent", "year", "lifeExp", "gdpPercap", "pop"],
        "points": points.to_pylist(),
        "by_year": [
            {"year": y, "continent": c, "n": n, "life_mean": lm,
             "gdp_mean": g, "life_max": lmax, "life_min": lmin}
            for y, c, n, lm, g, lmax, lmin in by_year
        ],
    }

    t1 = time.perf_counter()
    out.write_text(json.dumps(payload, indent=1 if args.pretty else None,
                              separators=None if args.pretty else (",", ":")))
    size = out.stat().st_size

    print(f"🟢 {out.name}: {size/1024:.1f} KB · {points.num_rows} righe · "
          f"query {t_query*1000:.0f} ms · scrittura {(time.perf_counter()-t1)*1000:.0f} ms "
          f"· totale {(time.perf_counter()-t0)*1000:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
