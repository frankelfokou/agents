"""Modello dei documenti: heading, ancore, glossario e contesti delle sezioni."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .constants import GLOSSARY_TERM_RE, HEADING_MARKUP_RE, HEADING_NUMBER_RE


def slugify(value: str) -> str:
    """Ancora in stile GitHub: minuscolo, niente punteggiatura, spazi in trattini."""
    value = value.strip().lower()
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE)
    value = re.sub(r"[-\s]+", "-", value).strip("-")
    return value or "sezione"


def clean_heading(raw: str) -> tuple[str, str]:
    """Restituisce (testo per il link, testo senza numerazione)."""
    text = re.sub(r"<[^>]+>", "", raw)
    text = HEADING_MARKUP_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    plain = HEADING_NUMBER_RE.sub("", text).strip()
    return text, plain


def heading_slug(raw: str, used: dict[str, int]) -> tuple[str, str, str]:
    """Restituisce (testo pulito, testo senza numerazione, ancora automatica unica).

    `used` tiene il conteggio delle ancore già assegnate: la seconda occorrenza
    dello stesso heading riceve il suffisso `-1`, la terza `-2` e così via.
    """
    clean, plain = clean_heading(raw)
    base = slugify(clean)
    count = used.get(base, 0)
    used[base] = count + 1
    auto = base if count == 0 else f"{base}-{count}"
    return clean, plain, auto


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, list[str]], int]:
    """Legge il frontmatter YAML minimale: chiavi scalari o liste tra parentesi."""
    if not lines or lines[0].strip() != "---":
        return {}, -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fields: dict[str, list[str]] = {}
            for raw in lines[1:i]:
                m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", raw)
                if not m:
                    continue
                key = m.group(1).lower()
                value = m.group(2).strip().strip("[]")
                values = [v.strip().strip("'\"") for v in value.split(",") if v.strip()]
                fields[key] = values
            return fields, i
    return {}, -1


@dataclass
class Heading:
    level: int
    text: str
    slug: str
    auto_slug: str = ""
    plain_text: str = ""


@dataclass
class Doc:
    path: Path
    text: str
    title: str
    aliases: list[str] = field(default_factory=list)
    headings: list[Heading] = field(default_factory=list)
    extra_anchors: set[str] = field(default_factory=set)
    glossary: list[tuple[str, str, str]] = field(default_factory=list)
    contexts: dict[str, str] = field(default_factory=dict)

    @property
    def slugs(self) -> set[str]:
        """Tutte le ancore valide del documento (esplicite, heading, automatiche)."""
        values: set[str] = set(self.extra_anchors)
        for heading in self.headings:
            values.add(heading.slug)
            if heading.auto_slug:
                values.add(heading.auto_slug)
        return values


def glossary_terms(lines: list[str]) -> list[tuple[str, str, str]]:
    """Triple (voce, ancora, definizione) per le voci di glossario con `<a id>`.

    Riconosce sia il caso in cui la voce sta nella stessa riga dell'ancora,
    sia quello in cui l'ancora occupa una riga di tabella e la voce è nella
    riga successiva. La definizione è la cella che segue la voce nella stessa
    riga di tabella e serve al confronto semantico.
    """
    found: list[tuple[str, str, str]] = []
    for index, line in enumerate(lines):
        anchor = re.search(r'<a\s+[^>]*id="([^"]+)"', line)
        if not anchor:
            continue
        inline = re.match(r"\s*\*\*([^*|]+?)\*\*", line[anchor.end():])
        if inline:
            rest = line[anchor.end() + inline.end():]
            definition = rest.split("|", 1)[1].strip() if "|" in rest else ""
            found.append((inline.group(1).strip(), anchor.group(1), definition))
            continue
        for following in range(index + 1, min(index + 4, len(lines))):
            candidate = lines[following].strip()
            if not candidate:
                continue
            match = GLOSSARY_TERM_RE.match(candidate)
            if match:
                cells = [c.strip() for c in candidate.strip("|").split("|")]
                definition = cells[1] if len(cells) > 1 else ""
                found.append((match.group(1).strip(), anchor.group(1), definition))
            break
    return found


def load_doc(path: Path) -> Doc:
    """Legge un file e ne estrae titolo, heading, ancore, glossario e contesti."""
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    fields, _ = parse_frontmatter(lines)

    title = (fields.get("title") or [""])[0].strip()
    aliases = fields.get("aliases") or fields.get("alias") or []

    headings: list[Heading] = []
    contexts: dict[str, str] = {}
    used: dict[str, int] = {}
    in_fence = False
    explicit: str | None = None  # <a id="..."> che precede un heading
    body_owner: str | None = None
    body_buf: list[str] = []
    for index, line in enumerate(lines):
        if re.match(r"^[ \t]{0,3}(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        anchor = re.search(r'<a\s+[^>]*id="([^"]+)"', line)
        if anchor:
            if body_owner and body_buf:
                contexts[body_owner] = " ".join(body_buf)
                body_buf = []
            explicit = anchor.group(1)
            continue
        m = re.match(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", line)
        if not m:
            if line.strip():
                explicit = None
            if body_owner and line.strip() and not line.lstrip().startswith("|") \
                    and len(" ".join(body_buf).split()) < 60:
                body_buf.append(line.strip())
            continue
        if body_owner and body_buf:
            contexts[body_owner] = " ".join(body_buf)
            body_buf = []
        raw = m.group(2).strip()
        clean, plain, auto = heading_slug(raw, used)
        headings.append(Heading(len(m.group(1)), clean, explicit or auto, auto, plain))
        body_owner = headings[-1].slug
        body_buf = []
        explicit = None
    if body_owner and body_buf:
        contexts[body_owner] = " ".join(body_buf)

    if not title:
        first_h1 = next((h.text for h in headings if h.level == 1), "")
        title = first_h1 or path.stem

    glossary = glossary_terms(lines)
    for _term, anchor, definition in glossary:
        if definition.strip():
            contexts.setdefault(anchor, definition)

    return Doc(
        path=path,
        text=text,
        title=title,
        aliases=aliases,
        headings=headings,
        extra_anchors=set(re.findall(r'<a\s+[^>]*id="([^"]+)"', text)),
        glossary=glossary,
        contexts=contexts,
    )
