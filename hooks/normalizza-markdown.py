#!/usr/bin/env python3
"""Toglie gli a capo scritti a mano nei file Markdown.

Un paragrafo, una voce di elenco o una citazione finisce su una riga sola: il
testo va a capo solo quando lo decide l'editor. Non tocca frontmatter YAML,
blocchi di codice, titoli, tabelle e righe orizzontali: lì il rientro è sintassi.

Uso:
    normalizza-markdown.py file.md [...]          normalizza sul posto
    normalizza-markdown.py --check file.md [...]  elenca i file da normalizzare, esce 1
    normalizza-markdown.py --dry file.md          mostra il diff, non scrive

È idempotente: rilanciato sullo stesso file non cambia nulla.
"""
import difflib
import re
import sys

# Righe che iniziano un blocco nuovo: non vanno unite a quella precedente.
# Il confronto è sul primo carattere, così valgono anche le tabelle con i
# separatori compatti (`|---|---|`) e le citazioni che iniziano con `>`.
BLOCK_START = re.compile(r"^(#{1,6}\s|\||>|---$|\*\*\*$|[-*+]\s|\d+\.\s)")


def reflow(text):
    lines = text.split("\n")
    out, buf = [], []
    in_code = False
    in_front = bool(lines) and lines[0].strip() == "---"

    def flush():
        if buf:
            out.append(" ".join(p.strip() for p in buf if p.strip()))
            buf.clear()

    for n, line in enumerate(lines):
        stripped = line.strip()

        if in_front:
            out.append(line)
            if n > 0 and stripped == "---":
                in_front = False
            continue

        if stripped.startswith("```"):
            flush()
            in_code = not in_code
            out.append(line.rstrip())
            continue
        if in_code:
            out.append(line)
            continue

        if stripped == "":
            flush()
            out.append("")
            continue

        if BLOCK_START.match(stripped):
            flush()
            buf.append(line)
            continue

        buf.append(line)

    flush()

    cleaned = []
    for line in out:
        if line == "" and cleaned and cleaned[-1] == "":
            continue
        cleaned.append(line)
    while cleaned and cleaned[-1] == "":
        cleaned.pop()
    return "\n".join(cleaned) + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    dry = "--dry" in sys.argv
    if not args:
        sys.exit(__doc__)

    changed = 0
    for path in args:
        try:
            src = open(path, encoding="utf-8").read()
        except OSError as e:
            print(f"non leggibile: {path} ({e.strerror})")
            continue
        dst = reflow(src)
        if dst == src:
            if not check:
                print("già a posto", path)
            continue
        changed += 1
        if check:
            print("da normalizzare", path)
        elif dry:
            sys.stdout.writelines(difflib.unified_diff(
                src.splitlines(True), dst.splitlines(True), path, path + " (normalizzato)", n=2))
        else:
            open(path, "w", encoding="utf-8").write(dst)
            print("normalizzato", path)

    if check:
        print(f"{changed} file da normalizzare")
        sys.exit(1 if changed else 0)


if __name__ == "__main__":
    main()
