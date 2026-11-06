"""Scansione del testo: candidati, regole di esclusione e disambiguazione."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

from .constants import MD_LINK_RE, PLACEHOLDER_RE, TABLE_ROW_RE, TABLE_SEPARATOR_RE
from .masking import mask
from .model import Doc, heading_slug
from .registry import Entry, confidence, normalise
from .semantic import content_words, dice, semantic_disambiguate, window_context


@dataclass
class Candidate:
    """Occorrenza che ha superato tutti i filtri e può diventare un link."""

    line: int
    paragraph: int
    start: int
    end: int
    matched: str
    entry: Entry
    confidence: str
    url: str = ""


def paragraph_ids(lines: list[str]) -> list[int]:
    """Numera i paragrafi: le righe vuote chiudono il paragrafo (-1)."""
    ids: list[int] = []
    current = 0
    previous_blank = True
    for line in lines:
        blank = not line.strip()
        if blank:
            previous_blank = True
            ids.append(-1)
            continue
        if previous_blank:
            current += 1
        previous_blank = False
        ids.append(current)
    return ids


def section_ids(lines: list[str], saved: list[str]) -> list[str | None]:
    """Per ogni riga, l'ancora della sezione che la contiene.

    Una riga appartiene all'ultimo heading che la precede. Prima del primo
    heading la sezione è `None`. Le righe di heading sono protette dal
    mascheramento: il loro contenuto va recuperato da `saved`.
    """
    ids: list[str | None] = []
    current: str | None = None
    pending: str | None = None  # <a id="..."> che precede l'heading
    used: dict[str, int] = {}
    for line in lines:
        stripped = line.strip()
        placeholder = PLACEHOLDER_RE.fullmatch(stripped)
        raw = saved[int(placeholder.group(1))] if placeholder else line
        heading = re.match(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", raw)
        if heading:
            _clean, _plain, auto = heading_slug(heading.group(2).strip(), used)
            current = pending or auto
            pending = None
        else:
            anchor = re.search(r'<a\s+[^>]*id="([^"]+)"', raw)
            if anchor:
                pending = anchor.group(1)
        ids.append(current)
    return ids


def table_ids(lines: list[str]) -> list[int | None]:
    """Per ogni riga, l'indice della prima riga della tabella che la contiene.

    Riconosce sia le tabelle con la pipe iniziale sia quelle senza, usando la
    riga di separazione come ancora: le righe consecutive che contengono una
    pipe formano una tabella, una riga di altro tipo la chiude. Serve a dare a
    ogni tabella un contatore di link separato da quello della sezione che la
    ospita, come se fosse una sezione a sé: un link nella prosa della sezione
    non impedisce lo stesso link in una tabella, e ogni tabella ha il proprio
    limite di ripetizioni.
    """
    flagged = [bool(TABLE_ROW_RE.match(line)) for line in lines]
    for index, line in enumerate(lines):
        stripped = line.strip()
        if "|" not in stripped or not TABLE_SEPARATOR_RE.match(stripped):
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

    ids: list[int | None] = []
    current: int | None = None
    for index, marked in enumerate(flagged):
        if marked:
            if current is None:
                current = index
            ids.append(current)
        else:
            current = None
            ids.append(None)
    return ids


def _word_before(text: str, saved: list[str]) -> str | None:
    """Ultima parola prima del termine, risolvendo anche i link già presenti."""
    match = re.search(r"(\x00(\d+)\x00|[A-Za-zÀ-ÿ][\wÀ-ÿ]*)[ \t]*[+/&-]?[ \t]*$", text)
    if not match:
        return None
    if match.group(2) is not None:
        raw = saved[int(match.group(2))]
        label = re.match(r"!?\[([^\]]*)\]", raw)
        return label.group(1) if label else raw
    return match.group(1)


def glossary_row_anchors(lines: list[str], saved: list[str]) -> dict[int, str]:
    """Mappa la riga di definizione di un glossario alla sua ancora.

    Serve a non linkare un termine dentro la propria definizione. La prima
    colonna della riga è mascherata, ma la definizione può citare il termine.
    """
    anchors: dict[int, str] = {}
    pending: str | None = None
    for index, line in enumerate(lines):
        raw = line
        if "\x00" in line:
            parts = re.split(r"(\x00\d+\x00)", line)
            rebuilt = []
            for part in parts:
                token = re.fullmatch(r"\x00(\d+)\x00", part)
                rebuilt.append(saved[int(token.group(1))] if token else part)
            raw = "".join(rebuilt)
        anchor = re.search(r'<a\s+[^>]*id="(gloss-[^"]+)"', raw)
        if anchor:
            pending = anchor.group(1)
            continue
        if pending is None:
            continue
        cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"\*\*[^*]+\*\*", cells[0]):
            anchors[index] = pending
            pending = None
        elif raw.strip():
            pending = None
    return anchors


def in_compound(line: str, start: int, end: int, term: str, saved: list[str],
                known_keys: set[str]) -> bool:
    """Vero se il termine è dentro un nome composto introdotto da una sigla.

    Conta solo una sigla tutta maiuscola **prima** del termine, come «PASS»
    in «PASS Motor»: la sigla forma un nome proprio e il termine da solo non
    è referenziabile. Le parole in maiuscole miste («Online», «Data Hub»,
    «Vita») sono modificatori e non formano composti; una sigla che è a sua
    volta un termine registrato (come «CDC» in «CDC offloading») resta
    collegabile, così si linkano entrambe le parti. Le parole che seguono il
    termine non creano composti: «FEU UP», «FEU DIGITAL» e «PV-DIGITAL
    GPWEB2» restano collegabili sulla prima parte.
    """
    if " " in term.strip():
        return False
    previous = _word_before(line[:start], saved)
    return bool(
        previous and len(previous) >= 2 and previous.isupper()
        and normalise(previous) not in known_keys
    )


def disambiguate(entries: list[Entry], context: str) -> Entry | None:
    """Fallback lessicale: sceglie un target se il contesto ne indica uno solo."""
    same_doc = {e.path for e in entries}
    if len(same_doc) == 1:
        return next((e for e in entries if e.kind == "page"), entries[0])
    haystack = context.casefold()
    hits = [e for e in entries if e.owner_title.casefold() in haystack or e.label.casefold() in haystack]
    if len({e.path for e in hits}) == 1:
        return hits[0]
    return None


def _needs_semantic_check(matched: str) -> bool:
    """Il controllo sul contenuto serve solo per parole comuni e ambigue.

    Sigle, nomi propri e termini tecnici lunghi si riconoscono già dal
    confronto lessicale: applicare anche il filtro sul contesto rischierebbe
    di scartare rimandi corretti.
    """
    term = matched.strip()
    return " " not in term and term[:1].islower() and len(term) <= 6


def scan(doc: Doc, registry: dict[str, list[Entry]], terms_rx: re.Pattern[str] | None,
         skipped: list[dict], ambiguous: list[dict], max_per_term: int = 0,
         semantic_threshold: float = 0.08,
         contexts_by_path: dict[str, dict[str, str]] | None = None) -> list[Candidate]:
    """Trova le occorrenze dei termini e applica in ordine tutti i filtri.

    Il livello lessicale propone le occorrenze; quello semantico interviene
    sempre nella scelta tra più target e nella verifica delle voci di
    glossario, dove il significato della frase conta davvero.
    """
    masked, saved = mask(doc.text)
    lines = masked.splitlines()
    paragraphs = paragraph_ids(lines)
    sections = section_ids(lines, saved)
    # Le tabelle si riconoscono sulle righe originali: il mascheramento
    # sostituisce la prima cella, pipe iniziale compresa.
    original_lines = doc.text.splitlines()
    tables = table_ids(original_lines) if len(original_lines) == len(lines) else [None] * len(lines)
    groups: list[tuple[str, int | None]] = [
        ("table", tables[i]) if tables[i] is not None else ("section", sections[i])
        for i in range(len(lines))
    ]
    glossary_rows = glossary_row_anchors(lines, saved)

    # Link già presenti: servono al limite opzionale e alla regola «primo per gruppo».
    # Il gruppo è la sezione per la prosa e la singola tabella per le righe di
    # tabella: una tabella non consuma il contatore della sezione e viceversa.
    # Si cercano dentro tutto il contenuto mascherato, non solo quando il link è
    # l'intero span: così contano anche i link in grassetto e quelli nella prima
    # colonna di una tabella, che il mascheramento nasconde ma che restano link.
    group_links: dict[tuple[str, int | None], set[str]] = {}
    existing_links: dict[str, int] = {}
    for index, line in enumerate(lines):
        for placeholder in PLACEHOLDER_RE.finditer(line):
            content = saved[int(placeholder.group(1))].strip()
            for link in MD_LINK_RE.finditer(content):
                raw_url = link.group(0)
                url = raw_url[raw_url.rfind("](") + 2:-1]
                if url.startswith("./"):
                    url = url[2:]
                existing_links[url] = existing_links.get(url, 0) + 1
                group_links.setdefault(groups[index], set()).add(url)

    candidates: list[Candidate] = []
    used: dict[str, int] = {}
    known_keys = set(registry)

    for index, line in enumerate(lines):
        if not line.strip() or "\x00" == line.strip():
            continue
        matches = terms_rx.finditer(line) if terms_rx else []
        for match in matches:
            matched = match.group(0)
            key = normalise(matched)
            entries = registry.get(key)
            if not entries:
                continue
            pid = paragraphs[index]
            occ_ctx = window_context(line, match.start(), match.end())

            if len(entries) == 1:
                entry = entries[0]
            else:
                entry = semantic_disambiguate(
                    entries, occ_ctx, contexts_by_path or {}, semantic_threshold)
                if entry is None:
                    entry = disambiguate(entries, line)
            if entry is None:
                ambiguous.append({
                    "file": str(doc.path), "line": index + 1, "term": matched,
                    "candidates": ", ".join(sorted({e.path for e in entries})),
                })
                continue

            section = sections[index]
            group = groups[index]
            if entry.kind != "page" and entry.path == str(doc.path) and entry.anchor == section:
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": "link alla sezione corrente"})
                continue
            if index in glossary_rows and entry.anchor == glossary_rows[index]:
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": "link alla voce di glossario che la definisce"})
                continue

            if entry.kind == "glossary" and _needs_semantic_check(matched):
                target_ctx = (contexts_by_path or {}).get(entry.path, {}).get(entry.anchor or "", "")
                occ_words = content_words(occ_ctx)
                target_words = content_words(target_ctx)
                if occ_words and target_words:
                    score = dice(occ_words, target_words)
                    if score < semantic_threshold:
                        skipped.append({
                            "file": str(doc.path), "line": index + 1, "term": matched,
                            "reason": f"semantic mismatch (Dice {score:.2f} < {semantic_threshold})",
                        })
                        continue

            if entry.path == str(doc.path):
                if entry.kind == "page":
                    skipped.append({"file": str(doc.path), "line": index + 1,
                                    "term": matched, "reason": "link alla pagina stessa"})
                    continue
                url = f"#{entry.anchor}"
            else:
                target = os.path.relpath(entry.path, doc.path.parent).replace(os.sep, "/")
                url = target + (f"#{entry.anchor}" if entry.anchor else "")

            if url in group_links.get(group, set()):
                where = "la tabella" if group[0] == "table" else "la sezione"
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": f"{where} contiene già un link a questo target"})
                continue
            if in_compound(line, match.start(), match.end(), matched, saved, known_keys):
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": "fa parte di un nome composto, come PASS Motor"})
                continue
            conf = confidence(entry, matched)
            if conf != "HIGH":
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": f"confidenza {conf}: termine troppo generico"})
                continue
            if max_per_term and existing_links.get(url, 0) + used.get(key, 0) >= max_per_term:
                skipped.append({"file": str(doc.path), "line": index + 1, "term": matched,
                                "reason": f"limite di {max_per_term} link per termine gia raggiunto"})
                continue

            candidates.append(Candidate(index, pid, match.start(), match.end(), matched, entry, conf, url))
            group_links.setdefault(group, set()).add(url)
            used[key] = used.get(key, 0) + 1
    return candidates
