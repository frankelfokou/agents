"""Controllo dei link già presenti: file di destinazione e ancore esistono?"""

from __future__ import annotations

import re
from pathlib import Path

from .constants import ANY_LINK_RE
from .model import Doc, load_doc


def validate(docs_by_path: dict[str, Doc], broken: list[dict]) -> None:
    """Raccoglie i link rotti; i documenti di destinazione vengono caricati se serve."""
    for path, doc in list(docs_by_path.items()):
        base = Path(path).parent
        # I link sono protetti dal mascheramento: validiamo sul testo originale.
        for match in ANY_LINK_RE.finditer(doc.text):
            url = match.group(1)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", url) or url.startswith("#"):
                if url.startswith("#"):
                    if url[1:] and url[1:] not in doc.slugs:
                        broken.append({"file": path, "target": url, "type": "ANCHOR_MISSING"})
                continue
            target_part, _, anchor = url.partition("#")
            resolved = (base / target_part).resolve()
            if not resolved.exists():
                broken.append({"file": path, "target": url, "type": "TARGET_MISSING"})
            elif anchor:
                target_path = str(resolved)
                target_doc = docs_by_path.get(target_path)
                if target_doc is None and resolved.suffix == ".md" and resolved.is_file():
                    target_doc = load_doc(resolved)
                    docs_by_path[target_path] = target_doc
                if target_doc is not None and anchor not in target_doc.slugs:
                    broken.append({"file": path, "target": url, "type": "ANCHOR_MISSING"})
