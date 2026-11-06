"""Costanti condivise: nomi dei file di output, elenchi di parole, espressioni regolari."""

from __future__ import annotations

import re

REPORT_NAME = "crosslink-report.md"
SKIP_DIRS = {"node_modules", "__pycache__", "venv", ".venv", "site-packages"}

# Parole troppo comuni per diventare un link, anche se coincidono con un titolo.
STOPWORDS = set(
    """il lo la i gli le un uno una di del della dei degli delle da dal dalla in
    con su per tra fra che chi cui non piu anche come dove quando questo questa
    quello quella sono essere stato stata gli sul sulla nel nella dei degli
    the and for with from that this these those are was were will can not
    you your our their its his her they them we us it is of to at by on or as
    an be been has have had do does did but if then than so such""".split()
)

# Heading di una sola parola che è quasi sempre un uso comune, non un riferimento.
GENERIC_HEADINGS = {
    "struttura", "servizi", "servizio", "note", "dati", "sistema", "ambito",
    "contesto", "premessa", "schema", "esempio", "tabella", "elenco",
    "riepilogo", "introduzione", "generalita", "conclusioni", "dettaglio",
}

# ---------------------------------------------------------------------------
# Zone protette
# ---------------------------------------------------------------------------

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
FENCE_RE = re.compile(r"(?ms)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$")
INLINE_CODE_RE = re.compile(r"(`+)(?!\1).+?\1", re.S)
MD_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\([^)\n]*\)")
HTML_RE = re.compile(r"<[^>\n]*>")
URL_RE = re.compile(r"(?:[a-zA-Z][a-zA-Z0-9+.\-]*://|mailto:)[^\s<>\"')]+")
HEADING_LINE_RE = re.compile(r"(?m)^[ \t]{0,3}#{1,6}[ \t][^\n]*")
SETEXT_UNDERLINE_RE = re.compile(r"(?m)^[ \t]{0,3}(?:=+|-{3,})[ \t]*$")
CAPTION_LINE_RE = re.compile(r"(?m)^[ \t]*\*[^*\n][^\n]*\*[ \t]*$")
TABLE_ROW_RE = re.compile(r"^[ \t]{0,3}\|")
TABLE_SEPARATOR_RE = re.compile(
    r"^[ \t]{0,3}\|?[ \t]*:?-{2,}:?[ \t]*(?:\|[ \t]*:?-{2,}:?[ \t]*)*\|?[ \t]*$")
BLOCKQUOTE_RE = re.compile(r"(?m)^[ \t]{0,3}>.*$")
HTML_LINE_RE = re.compile(r"(?m)^[ \t]{0,3}<[^>\n]*>.*$")
MATH_BLOCK_RE = re.compile(r"(?ms)^[ \t]{0,3}\$\$.*?^[ \t]{0,3}\$\$[ \t]*$")
PLACEHOLDER_RE = re.compile(r"\x00(\d+)\x00")

# ---------------------------------------------------------------------------
# Link, glossario e heading
# ---------------------------------------------------------------------------

ANY_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)[^)]*\)")
GLOSSARY_TERM_RE = re.compile(r"^\|\s*\*\*([^*|]+?)\*\*\s*\|")
HEADING_NUMBER_RE = re.compile(r"^\d+(?:[.\-]\d+)*[.)]?\s+")
HEADING_MARKUP_RE = re.compile(r"[*_`]+")
