"""Inserimento dei link nel testo, dal fondo della riga verso l'inizio."""

from __future__ import annotations

from .masking import mask, unmask
from .model import Doc
from .scanner import Candidate


def apply_candidates(doc: Doc, candidates: list[Candidate], inserted: list[dict]) -> str:
    """Sostituisce le occorrenze scelte con i link e restituisce il nuovo testo.

    Le sostituzioni di una stessa riga partono dalla fine: così gli indici
    delle occorrenze precedenti restano validi anche dopo l'inserimento.
    """
    masked, saved = mask(doc.text)
    lines = masked.splitlines()
    per_line: dict[int, list[Candidate]] = {}
    for candidate in candidates:
        if candidate.confidence != "HIGH":
            continue
        per_line.setdefault(candidate.line, []).append(candidate)

    for index, items in per_line.items():
        line = lines[index]
        for candidate in sorted(items, key=lambda c: -c.start):
            link = f"[{candidate.matched}]({candidate.url})"
            line = line[: candidate.start] + link + line[candidate.end:]
            inserted.append({
                "file": str(doc.path),
                "line": index + 1,
                "term": candidate.matched,
                "target": candidate.url,
                "confidence": candidate.confidence,
            })
        lines[index] = line

    new_text = "\n".join(lines)
    if doc.text.endswith("\n"):
        new_text += "\n"
    return unmask(new_text, saved)
