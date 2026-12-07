#!/usr/bin/env python3
"""Audit della forma delle risposte salvate nelle sessioni opencode.

Controlla le regole di impaginazione e di grafica salvate in memoria:
  - nessun blocco di prosa oltre 3 righe consecutive (fuori dai code fence);
  - nessun capoverso oltre 3 frasi, contate sul testo e non sulle righe;
  - ogni confronto fra opzioni in tabella o diagramma, mai in prosa;
  - presenza di elementi grafici dove il contenuto li richiede.

Legge una copia coerente del database (db + wal + shm) in /tmp/opencode,
perche' il client tiene il file aperto. Solo stdlib.

Uso:
  ~/.agents/tools/audit-risposte.py                       # ultimi 14 giorni, tutti i progetti
  ~/.agents/tools/audit-risposte.py --since 2026-11-29
  ~/.agents/tools/audit-risposte.py --include-automation  # include l'agent classifier (JSON)
  ~/.agents/tools/audit-risposte.py --json                # output macchina

Exit: 0 se nessuna violazione, 1 se almeno una.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile

DEFAULT_DB = os.path.expanduser("~/.local/share/opencode/opencode.db")
TMP_DIR = os.environ.get("OPENCODE_AUDIT_TMP") or (
    "/tmp/opencode" if os.path.isdir("/tmp/opencode") else None
)
AUTOMATION_AGENTS = {"classifier"}

LIST_RE = re.compile(r"^([-*+]\s|\d+[.)]\s|#|\||>|<!--)")
SENT_RE = re.compile(r"[.!?](?=\s|$)")
COMPARE_RE = re.compile(
    r"(\bvs\b|\bversus\b|invece di|rispetto a|miglior(e|i)|peggior(e|i)|"
    r"prima\s*/\s*ora|confronto)",
    re.IGNORECASE,
)


def snapshot(db_path: str) -> tuple[sqlite3.Connection, str]:
    """Copia db+wal+shm in una dir temporanea e apre la copia."""
    tmp = tempfile.mkdtemp(prefix="opencode-audit-", dir="/tmp/opencode")
    for suffix in ("", "-wal", "-shm"):
        src = db_path + suffix
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(tmp, os.path.basename(db_path) + suffix))
    return sqlite3.connect(os.path.join(tmp, os.path.basename(db_path))), tmp


def prose_blocks(text: str):
    """Blocchi di righe di prosa contigue fuori dai code fence."""
    fence = False
    cur: list[str] = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            fence = not fence
            if cur:
                yield cur
                cur = []
            continue
        if fence:
            continue
        if s and not LIST_RE.match(s):
            cur.append(s)
        elif cur:
            yield cur
            cur = []
    if cur:
        yield cur


def sentences(block: list[str]) -> int:
    txt = " ".join(block)
    n = len(SENT_RE.findall(txt))
    if txt and txt[-1] not in ".!?":
        n += 1
    return n


def has_graphic(text: str) -> bool:
    return (
        re.search(r"^\s*\|", text, re.M) is not None
        or "```mermaid" in text
        or "```chart" in text
        or re.search(r"^\s*(```)?\s*(xychart|quadrantChart|sankey|pie|timeline|"
                     r"sequenceDiagram|stateDiagram|mindmap|block-beta|architecture-beta)",
                     text, re.M) is not None
    )


def analyze_part(text: str) -> dict:
    worst_run = 0
    max_sent = 0
    bad_paragraphs = []
    for block in prose_blocks(text):
        worst_run = max(worst_run, len(block))
        n = sentences(block)
        max_sent = max(max_sent, n)
        if n >= 4 or len(block) > 3:
            bad_paragraphs.append((n, " ".join(block)[:100]))
    return {
        "chars": len(text),
        "prose_run": worst_run,
        "max_sentences": max_sent,
        "tables": len(re.findall(r"^\s*\|", text, re.M)),
        "mermaid": text.count("```mermaid"),
        "graphic": has_graphic(text),
        "compare_in_prose": (
            len(text) >= 600
            and bool(COMPARE_RE.search(text))
            and not has_graphic(text)
        ),
        "bad_paragraphs": bad_paragraphs,
    }


def audit(db_path: str, since: dt.date, include_automation: bool) -> dict:
    con, tmp = snapshot(db_path)
    cut = int(dt.datetime.combine(since, dt.time.min).timestamp() * 1000)
    sessions = []
    try:
        for sid, directory, title, updated, agent in con.execute(
            """select id, directory, title, time_updated, agent from session_v2
               where time_updated >= ? order by time_updated desc""",
            (cut,),
        ):
            if not include_automation and (agent or "") in AUTOMATION_AGENTS:
                continue
            parts = []
            for (data,) in con.execute(
                """select p.data from session_message m
                   join session_part p on p.message_id = m.id
                   where m.session_id = ? and m.type = 'assistant' and p.type = 'text'
                   order by m.seq, p.ordinal""",
                (sid,),
            ):
                try:
                    txt = json.loads(data).get("text", "")
                except json.JSONDecodeError:
                    continue
                if txt.strip():
                    parts.append(txt)
            if not parts:
                continue
            analyzed = [
                (i, analyze_part(p)) for i, p in enumerate(parts) if len(p) >= 300
            ]
            final = analyze_part(parts[-1])
            bad_parts = [
                {
                    "part": i,
                    "is_final": i == len(parts) - 1,
                    "paragraphs": a["bad_paragraphs"],
                    "prose_run": a["prose_run"],
                }
                for i, a in analyzed
                if a["bad_paragraphs"] or a["prose_run"] > 3
            ]
            sessions.append(
                {
                    "id": sid,
                    "dir": directory,
                    "title": title,
                    "agent": agent,
                    "when": dt.datetime.fromtimestamp(updated / 1000).strftime("%Y-%m-%d %H:%M"),
                    "parts": len(parts),
                    "final": final,
                    "violations": len(bad_parts),
                    "bad_parts": bad_parts,
                    "compare_in_prose": sum(1 for _, a in analyzed if a["compare_in_prose"]),
                }
            )
    finally:
        con.close()
        shutil.rmtree(tmp, ignore_errors=True)
    return {"sessions": sessions, "since": since.isoformat()}


def report(data: dict) -> int:
    sessions = data["sessions"]
    print(f"Sessioni analizzate: {len(sessions)} · dal {data['since']}")
    print()
    head = f"{'quando':16}{'agent':14}{'char':>6}{'frasi':>6}{'righe':>6}{'tab':>5}{'mmd':>5}{'viol':>5}  titolo"
    print(head)
    print("-" * len(head))
    for s in sessions:
        f = s["final"]
        print(
            f"{s['when']:16}{s['agent'][:13]:14}{f['chars']:>6}"
            f"{f['max_sentences']:>6}"
            f"{f['prose_run']:>6}{f['tables']:>5}{f['mermaid']:>5}{s['violations']:>5}  "
            f"{s['title'][:48]}"
        )
    print()
    print("Legenda: frasi = capoverso piu' lungo della risposta finale; ", end="")
    print("righe = blocco di prosa piu' lungo; tab = righe di tabella; ", end="")
    print("mmd = blocchi mermaid; viol = parti con almeno una violazione.")
    print()

    bad_run = [s for s in sessions if s["final"]["prose_run"] > 3]
    bad_sent = [s for s in sessions if s["final"]["bad_paragraphs"]]
    bad_any = [s for s in sessions if s["violations"]]
    cmp_prose = [s for s in sessions if s["compare_in_prose"]]
    no_graphic = [s for s in sessions if not s["final"]["graphic"] and s["final"]["chars"] > 600]

    print(f"Blocchi di prosa >3 righe, risposta finale: {len(bad_run)}")
    print(f"Capoversi con >=4 frasi, risposta finale: {len(bad_sent)}")
    print(f"Sessioni con almeno una violazione in una parte: {len(bad_any)}")
    print(f"Confronti sospetti in prosa (nessuna grafica nella parte): {len(cmp_prose)}")
    print(f"Risposte finali >600 char senza tabella/diagramma: {len(no_graphic)}")
    print()
    for s in bad_any:
        print(f"! {s['when']}  {s['title']}  [{os.path.basename(s['dir'] or '')}]")
        for bp in s["bad_parts"]:
            where = "finale" if bp["is_final"] else f"parte {bp['part']}"
            for n, snippet in bp["paragraphs"]:
                print(f"    {where}, capoverso da {n} frasi: {snippet}")
            if bp["prose_run"] > 3:
                print(f"    {where}, blocco di prosa da {bp['prose_run']} righe")
    for s in cmp_prose:
        print(f"? {s['when']}  confronto in prosa: {s['title']}")
    return 1 if (bad_any or bad_sent or bad_run) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=DEFAULT_DB, help="database opencode (default: %(default)s)")
    ap.add_argument("--since", default=None, help="data iniziale YYYY-MM-DD (default: 14 giorni fa)")
    ap.add_argument("--include-automation", action="store_true",
                    help="include gli agent di automazione (default: esclusi)")
    ap.add_argument("--json", action="store_true", help="output JSON")
    args = ap.parse_args()

    since = (
        dt.date.fromisoformat(args.since)
        if args.since
        else dt.date.today() - dt.timedelta(days=14)
    )
    data = audit(args.db, since, args.include_automation)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0 if not any(s["violations"] for s in data["sessions"]) else 1
    return report(data)


if __name__ == "__main__":
    sys.exit(main())
