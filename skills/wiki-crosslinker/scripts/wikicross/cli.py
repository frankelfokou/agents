"""Punto di ingresso: argomenti, orchestrazione, messaggi."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

from .constants import REPORT_NAME, SKIP_DIRS
from .linker import apply_candidates
from .model import load_doc
from .registry import build_registry
from .report import write_report
from .scanner import scan
from .validation import validate
from .verification import check_rules


def collect(root: Path) -> list[Path]:
    """Elenca i file `.md` da analizzare, saltando le cartelle di servizio."""
    if root.is_file():
        return [root]
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d not in SKIP_DIRS)
        for name in sorted(filenames):
            if not name.endswith(".md") or name == REPORT_NAME:
                continue
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            found.append(path)
    return found


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Inserisce link incrociati in una wiki Markdown.")
    parser.add_argument("target", help="file .md oppure cartella")
    parser.add_argument("--dry-run", action="store_true",
                        help="calcola i link senza scrivere sui file")
    parser.add_argument("--verbose", action="store_true",
                        help="stampa l'elenco dei link inseriti")
    parser.add_argument("--max-per-term", type=int, default=0,
                        help="limite opzionale di link per termine in un documento "
                             "(0 = nessun limite, valore predefinito)")
    parser.add_argument("--semantic-threshold", type=float, default=0.08,
                        help="soglia del confronto semantico per le voci di glossario "
                             "(default 0.08)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    root = Path(args.target).resolve()
    if not root.exists():
        print(f"Percorso inesistente: {root}", file=sys.stderr)
        return 1

    paths = collect(root)
    docs = [load_doc(p) for p in paths]
    docs = [d for d in docs if len(d.text.split()) >= 3]
    docs_by_path = {str(d.path): d for d in docs}
    contexts_by_path = {str(d.path): d.contexts for d in docs}

    registry = build_registry(docs, 3)
    terms = sorted(registry, key=len, reverse=True)
    terms_rx = None
    if terms:
        pattern = "|".join(re.escape(t).replace(r"\ ", r"\s+") for t in terms)
        terms_rx = re.compile(rf"(?<!\w)(?:{pattern})(?!\w)", re.IGNORECASE)

    inserted: list[dict] = []
    skipped: list[dict] = []
    ambiguous: list[dict] = []

    for doc in docs:
        candidates = scan(doc, registry, terms_rx, skipped, ambiguous,
                          max_per_term=args.max_per_term,
                          semantic_threshold=args.semantic_threshold,
                          contexts_by_path=contexts_by_path)
        new_text = apply_candidates(doc, candidates, inserted)
        if new_text != doc.text and not args.dry_run:
            doc.path.write_text(new_text, encoding="utf-8")
            doc.text = new_text

    broken: list[dict] = []
    validate(docs_by_path, broken)

    violations: list[dict] = []
    for doc in docs:
        for item in check_rules(doc.text):
            violations.append({"file": str(doc.path), "line": item.line,
                               "rule": item.rule, "detail": item.detail})

    out = root if root.is_dir() else root.parent
    write_report(out, {"files": len(docs), "dry_run": args.dry_run},
                 inserted, skipped, broken, ambiguous, violations)

    if args.verbose:
        for row in inserted:
            print(f"{row['file']}:{row['line']} {row['term']} -> {row['target']}")
    mode = "simulazione" if args.dry_run else "scrittura"
    print(f"OK ({mode}): {len(inserted)} link inseriti, {len(skipped)} scartati, "
          f"{len(ambiguous)} ambigui, {len(broken)} link rotti, "
          f"{len(violations)} violazioni delle regole. Report: {out / REPORT_NAME}")
    return 0
