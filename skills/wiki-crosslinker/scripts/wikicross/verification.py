"""Verifica delle regole di linking sul testo del documento."""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass

from .constants import (
    BLOCKQUOTE_RE,
    CAPTION_LINE_RE,
    FENCE_RE,
    FRONTMATTER_RE,
    HEADING_LINE_RE,
    HTML_LINE_RE,
    INLINE_CODE_RE,
    MATH_BLOCK_RE,
    MD_LINK_RE,
)
from .masking import mask, table_first_cell_spans
from .scanner import glossary_row_anchors, section_ids, table_ids


@dataclass(frozen=True)
class Violation:
    """Una regola di linking non rispettata, con la riga in cui compare."""

    line: int
    rule: str
    detail: str


# Zone in cui una stringa che sembra un link non è un link del documento:
# codice, frontmatter, HTML, matematica, didascalie e citazioni.
_NON_LINK_ZONES = (
    INLINE_CODE_RE,
    FENCE_RE,
    FRONTMATTER_RE,
    HTML_LINE_RE,
    MATH_BLOCK_RE,
    CAPTION_LINE_RE,
    BLOCKQUOTE_RE,
)


def _line_starts(text: str) -> list[int]:
    """Offset iniziale di ogni riga, per trasformare una posizione in riga."""
    starts = [0]
    starts.extend(index + 1 for index, char in enumerate(text) if char == "\n")
    return starts


def _line_of(starts: list[int], position: int) -> int:
    """Riga (1-based) che contiene la posizione indicata."""
    return bisect.bisect_right(starts, position)


def _inside(spans: list[tuple[int, int]], position: int) -> bool:
    """Vero se la posizione cade in uno degli span, estremi inclusi a sinistra."""
    return any(start <= position < end for start, end in spans)


def _target(raw: str) -> str:
    """Estrae la destinazione da un link Markdown, senza titolo opzionale."""
    close = raw.rfind("](")
    if close == -1:
        return ""
    inner = raw[close + 2:-1]
    parts = inner.split()
    return parts[0] if parts else ""


def check_rules(text: str) -> list[Violation]:
    """Controlla le regole di linking e restituisce le violazioni trovate.

    La sezione è l'intervallo fra un header e il successivo, di qualunque
    livello: anche una sotto-sezione è una sezione a sé. Il gruppo di
    ripetizione è la sezione per la prosa e la singola tabella per le righe
    di tabella, così una tabella non consuma il contatore della sezione.
    """
    masked, saved = mask(text)
    lines = text.splitlines()
    masked_lines = masked.splitlines()
    if len(masked_lines) != len(lines):
        # Un blocco protetto multi-riga accorcia il testo mascherato: la
        # corrispondenza fra righe e sezioni non sarebbe affidabile.
        return []

    sections = section_ids(masked_lines, saved)
    tables = table_ids(lines)
    groups: list[tuple[str, object]] = [
        ("table", tables[i]) if tables[i] is not None else ("section", sections[i])
        for i in range(len(lines))
    ]
    glossary = glossary_row_anchors(masked_lines, saved)

    starts = _line_starts(text)
    first_cells = table_first_cell_spans(text)
    heading_spans = [match.span() for match in HEADING_LINE_RE.finditer(text)]
    non_link_spans: list[tuple[int, int]] = []
    for pattern in _NON_LINK_ZONES:
        non_link_spans.extend(match.span() for match in pattern.finditer(text))

    violations: list[Violation] = []
    seen: dict[tuple[str, object], dict[str, int]] = {}

    for match in MD_LINK_RE.finditer(text):
        raw = match.group(0)
        if raw.startswith("!"):
            continue
        position = match.start()
        if _inside(non_link_spans, position):
            continue
        line = _line_of(starts, position)
        index = line - 1
        target = _target(raw)
        internal = target.startswith("#")

        if _inside(heading_spans, position):
            violations.append(Violation(
                line, "LINK_IN_HEADING", f"link dentro un titolo: {raw}"))
            continue
        if _inside(first_cells, position):
            violations.append(Violation(
                line, "LINK_IN_FIRST_COLUMN", f"link nella prima colonna: {raw}"))
            continue
        if internal and sections[index] and sections[index] == target[1:]:
            violations.append(Violation(
                line, "LINK_TO_OWN_SECTION",
                f"{raw} rimanda alla sezione che lo contiene"))
            continue
        if internal and glossary.get(index) == target[1:]:
            violations.append(Violation(
                line, "GLOSSARY_SELF_LINK",
                f"{raw} rimanda alla propria definizione di glossario"))
            continue
        if internal:
            by_target = seen.setdefault(groups[index], {})
            if target in by_target:
                violations.append(Violation(
                    line, "DUPLICATE_IN_GROUP",
                    f"{target} già linkato alla riga {by_target[target]} nello stesso gruppo"))
            else:
                by_target[target] = line

    return violations
