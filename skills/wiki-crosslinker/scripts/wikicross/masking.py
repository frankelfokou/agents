"""Protezione delle zone che non devono mai essere modificate.

Il testo viene sostituito da segnaposto `\\x00<n>\\x00` prima della scansione e
ripristinato alla fine: così le regole di link non vedono codice, link, tag,
heading, didascalie e frontmatter.
"""

from __future__ import annotations

from .constants import (
    BLOCKQUOTE_RE,
    CAPTION_LINE_RE,
    FENCE_RE,
    FRONTMATTER_RE,
    HEADING_LINE_RE,
    HTML_LINE_RE,
    HTML_RE,
    INLINE_CODE_RE,
    MATH_BLOCK_RE,
    MD_LINK_RE,
    PLACEHOLDER_RE,
    SETEXT_UNDERLINE_RE,
    TABLE_ROW_RE,
    TABLE_SEPARATOR_RE,
    URL_RE,
)

_PROTECTED_PATTERNS = (
    FRONTMATTER_RE,
    FENCE_RE,
    MATH_BLOCK_RE,
    INLINE_CODE_RE,
    MD_LINK_RE,
    HTML_RE,
    URL_RE,
    HEADING_LINE_RE,
    SETEXT_UNDERLINE_RE,
    CAPTION_LINE_RE,
    BLOCKQUOTE_RE,
    HTML_LINE_RE,
)


def _is_table_separator(line: str) -> bool:
    stripped = line.strip()
    return "|" in stripped and bool(TABLE_SEPARATOR_RE.match(stripped))


def table_first_cell_spans(text: str) -> list[tuple[int, int]]:
    """Span della prima cella di ogni riga di tabella.

    Le altre celle restano scansionabili: i link sono ammessi nelle colonne
    dalla seconda in poi. Proteggere una cella per volta mantiene allineati i
    numeri di riga del documento.
    """
    lines = text.splitlines(keepends=True)
    if not lines:
        return []
    offsets: list[int] = []
    position = 0
    for line in lines:
        offsets.append(position)
        position += len(line)

    flagged = [bool(TABLE_ROW_RE.match(line)) for line in lines]
    for index, line in enumerate(lines):
        if not _is_table_separator(line):
            continue
        flagged[index] = True
        previous = index - 1
        while previous >= 0 and "|" in lines[previous] and lines[previous].strip():
            flagged[previous] = True
            previous -= 1
        following = index + 1
        while following < len(lines) and "|" in lines[following] and lines[following].strip():
            flagged[following] = True
            following += 1

    spans: list[tuple[int, int]] = []
    for index, marked in enumerate(flagged):
        if not marked:
            continue
        line = lines[index]
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        content_end = len(line.rstrip("\r\n"))
        if stripped.startswith("|"):
            second = stripped.find("|", 1)
            end = content_end if second == -1 else indent + second
            spans.append((offsets[index] + indent, offsets[index] + end))
        else:
            first = stripped.find("|")
            if first != -1:
                spans.append((offsets[index] + indent, offsets[index] + indent + first))
    return spans


def _spans(text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for rx in _PROTECTED_PATTERNS:
        spans.extend(m.span() for m in rx.finditer(text) if m.end() > m.start())
    spans.extend(table_first_cell_spans(text))
    return spans


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def mask(text: str) -> tuple[str, list[str]]:
    """Sostituisce le zone protette con segnaposto, conservando il contenuto."""
    saved: list[str] = []
    out: list[str] = []
    cursor = 0
    for start, end in _merge(_spans(text)):
        out.append(text[cursor:start])
        saved.append(text[start:end])
        out.append(f"\x00{len(saved) - 1}\x00")
        cursor = end
    out.append(text[cursor:])
    return "".join(out), saved


def unmask(text: str, saved: list[str]) -> str:
    """Rimette al loro posto le zone protette, nell'ordine originale."""
    if not saved:
        return text
    return PLACEHOLDER_RE.sub(lambda m: saved[int(m.group(1))], text)
