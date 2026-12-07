#!/usr/bin/env python3
"""Controlli su una nota markdown: link interni, titoli, pattern vietati.

Uso:  python3 check_doc.py nota.md
Uscita 0 se non ci sono errori, 1 altrimenti.
"""
import pathlib
import re
import sys

# la larghezza fissa negli embed è una scelta dell'utente: si segnala, non blocca
WARNINGS = [(r"!\[\[[^\]]*\|", "embed con larghezza fissa")]

FORBIDDEN = [
    (r"\*\*p\.\s*\d+", "marcatore di pagina"),
    (r"pagina\s+vuota", "nota su pagina vuota"),
    (r"⟦", "commento del trascrittore"),
    (r"\bsic\b", "nota «sic»"),
    (r"\bblacksquare\b", "segno di fine dimostrazione"),
    (r"∎", "segno di fine dimostrazione"),
    (r"Fonte:|fonte:", "riferimento alla fonte nel testo"),
]


def main() -> int:
    path = pathlib.Path(sys.argv[1])
    t = path.read_text(encoding="utf-8")
    problems = []

    heads = {h.strip() for h in re.findall(r"^#{1,6} (.+)$", t, re.M)}
    links = set(re.findall(r"\[\[#([^|\]]+)", t))
    unresolved = sorted(links - heads)

    display = len(re.findall(r"\$\$", t)) // 2
    inline = len(re.findall(r"(?<!\$)\$[^$\n]+\$", t))

    full = len(re.findall(r"^### ", t, re.M))
    section = len(re.findall(r"^## ", t, re.M))

    for pattern, label in FORBIDDEN:
        hits = re.findall(pattern, t)
        if hits:
            problems.append(f"{label}: {len(hits)} occorrenze ({hits[:3]})")

    for pattern, label in WARNINGS:
        hits = re.findall(pattern, t)
        if hits:
            print(f"avviso: {label}: {len(hits)} occorrenze")

    if unresolved:
        problems.append(f"link non risolti: {unresolved}")

    print(f"titoli: {section} sezioni, {full} risultati numerati")
    print(f"formule: {display} blocchi, {inline} inline")
    print(f"link interni: {len(links)} (non risolti: {len(unresolved)})")
    print(f"righe: {len(t.splitlines())}, parole: {len(t.split())}")

    if problems:
        print("\nPROBLEMI")
        for p in problems:
            print(f"- {p}")
        return 1
    print("\nok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
