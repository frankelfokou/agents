"""Strato semantico: confronto tra il contesto dell'occorrenza e quello del target.

È un adattamento dell'algoritmo di Lesk: si misurano le parole piene in comune
tra i due contesti con il coefficiente di Dice. Serve a scartare le occorrenze
in cui il termine è usato con un significato diverso e a scegliere il target
giusto quando lo stesso termine punta a più sezioni.
"""

from __future__ import annotations

import re
import unicodedata

from .constants import STOPWORDS
from .registry import Entry


def fold_text(text: str) -> str:
    """Rimuove accenti e normalizza le maiuscole, senza toccare le parole."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.casefold()


STOPWORDS_FOLD = {fold_text(w) for w in STOPWORDS}


def content_words(text: str) -> set[str]:
    """Parole piene del testo: niente stopword, numeri, articoli o preposizioni."""
    words = re.findall(r"[a-z0-9]+", fold_text(text))
    return {w for w in words if len(w) > 1 and not w.isdigit() and w not in STOPWORDS_FOLD}


def dice(a: set[str], b: set[str]) -> float:
    """Coefficiente di Dice: 0 se non c'è sovrapposizione, 1 se i due insiemi coincidono."""
    if not a or not b:
        return 0.0
    return 2 * len(a & b) / (len(a) + len(b))


def window_context(line: str, start: int, end: int, radius: int = 10) -> str:
    """Finestra di parole attorno all'occorrenza, usata come contesto."""
    before = re.findall(r"\S+", line[:start])[-radius:]
    after = re.findall(r"\S+", line[end:])[:radius]
    return " ".join(before + [line[start:end]] + after)


def semantic_disambiguate(entries: list[Entry], occ_ctx: str,
                          contexts_by_path: dict[str, dict[str, str]],
                          threshold: float) -> Entry | None:
    """Sceglie il target con il contesto più affine all'occorrenza.

    Restituisce un Entry solo se il migliore supera la soglia e batte il
    secondo in modo stretto; altrimenti il termine resta ambiguo.
    """
    occ = content_words(occ_ctx)
    scored = []
    for entry in entries:
        target_ctx = contexts_by_path.get(entry.path, {}).get(entry.anchor or "", "")
        scored.append((dice(occ, content_words(target_ctx)), entry))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    best = scored[0]
    second = scored[1] if len(scored) > 1 else (-1.0, None)
    if best[0] >= threshold and best[0] > second[0]:
        return best[1]
    return None
