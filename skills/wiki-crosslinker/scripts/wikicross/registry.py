"""Registro dei termini collegabili e stima della loro confidenza."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .constants import GENERIC_HEADINGS, STOPWORDS
from .model import Doc


@dataclass(frozen=True)
class Entry:
    """Destinazione di un termine: una pagina, una sezione o una voce di glossario."""

    path: str
    anchor: str | None
    kind: str  # "page" | "section" | "glossary"
    label: str  # testo del titolo o dell'heading
    owner_title: str


def normalise(term: str) -> str:
    return re.sub(r"\s+", " ", term.strip()).casefold()


def build_registry(docs: list[Doc], min_glossary_len: int = 3) -> dict[str, list[Entry]]:
    """Associa ogni termine ai possibili target, scartando stopword e titoli ibridi."""
    registry: dict[str, list[Entry]] = {}

    def add(term: str, entry: Entry) -> None:
        term = term.strip()
        if len(term) < 2:
            return
        key = normalise(term)
        if key in STOPWORDS:
            return
        # Un titolo che inizia con articolo o preposizione produce link
        # innaturali nel testo ("il DB disaccoppiato", "le metriche custom").
        if key.split()[0] in STOPWORDS:
            return
        bucket = registry.setdefault(key, [])
        if all((e.path, e.anchor) != (entry.path, entry.anchor) for e in bucket):
            bucket.append(entry)

    for doc in docs:
        target = str(doc.path)
        add(doc.title, Entry(target, None, "page", doc.title, doc.title))
        for alias in doc.aliases:
            add(alias, Entry(target, None, "page", alias, doc.title))
        for heading in doc.headings:
            anchor = None if heading.level == 1 else heading.slug
            kind = "page" if heading.level == 1 else "section"
            add(heading.text, Entry(target, anchor, kind, heading.text, doc.title))
            if heading.plain_text and heading.plain_text != heading.text:
                add(heading.plain_text, Entry(target, anchor, kind, heading.plain_text, doc.title))
        for term, anchor, _definition in doc.glossary:
            if len(term) < min_glossary_len:
                continue
            add(term, Entry(target, anchor, "glossary", term, doc.title))
    return registry


def is_generic(entry: Entry, matched: str) -> bool:
    """Un heading di una sola parola, corto o troppo comune, non diventa un link."""
    if entry.kind != "section":
        return False
    word = matched.strip()
    if " " in word:
        return False
    return (len(word) <= 4 and not word.isupper()) or word.casefold() in GENERIC_HEADINGS


def confidence(entry: Entry, matched: str) -> str:
    if entry.kind == "page":
        return "HIGH"
    return "MEDIUM" if is_generic(entry, matched) else "HIGH"
