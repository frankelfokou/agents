#!/usr/bin/env python3
"""Verifica che una skill rispetti il formato di opencode, senza dipendenze esterne.

Controlla, per ogni cartella passata (default: tutte le skill in `skills/`):

- presenza di `SKILL.md`;
- frontmatter YAML delimitato da `---` con `name` e `description` non vuoti;
- `name` allineato al nome della cartella (kebab-case);
- nessun residuo di packaging per altri agenti (`.claude-plugin`, `.cursor-plugin`,
  `plugin.json`, `marketplace.json`);
- link relativi a file locali che esistano davvero;
- path assoluti di un'altra macchina (`/Users/<altro>`, `/home/<altro>`).

Uso:
    python3 validate-skill.py [cartella-skill ...]

Esce con 0 se tutto passa, 1 se almeno una skill ha problemi.
"""

from __future__ import annotations

import getpass
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "skills"

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
RESIDUI = (".claude-plugin", ".cursor-plugin", "plugin.json", "marketplace.json")
PATH_ALTRI = re.compile(r"(?<![\w.-])/(?:Users|home)/([A-Za-z0-9._-]+)")
UTENTE = getpass.getuser()


def field(frontmatter: str, name: str) -> str | None:
    """Valore di un campo di primo livello, anche multilinea con `|` o `>`."""
    match = re.search(rf"^{name}:\s*(.*)$", frontmatter, re.M)
    if not match:
        return None
    valore = match.group(1).strip()
    if valore in {"|", ">", "|-", ">-"}:
        righe = []
        for riga in frontmatter[match.end():].splitlines():
            if riga and not riga.startswith((" ", "\t")):
                break
            righe.append(riga.strip())
        valore = " ".join(r for r in righe if r)
    return valore.strip('"').strip("'").strip()


def check(cartella: Path) -> list[str]:
    problemi: list[str] = []
    skill = cartella / "SKILL.md"
    if not skill.is_file():
        return [f"{cartella.name}: manca SKILL.md"]

    testo = skill.read_text(encoding="utf-8")
    match = FRONTMATTER.match(testo)
    if not match:
        return [f"{cartella.name}: frontmatter assente o non delimitato da ---"]
    frontmatter = match.group(1)

    nome = field(frontmatter, "name")
    descrizione = field(frontmatter, "description")
    if not nome:
        problemi.append(f"{cartella.name}: manca il campo name")
    elif not KEBAB.match(nome):
        problemi.append(f"{cartella.name}: name '{nome}' non è kebab-case")
    elif nome != cartella.name:
        problemi.append(
            f"{cartella.name}: name '{nome}' diverso dalla cartella (l'ID in opencode è il nome della cartella)"
        )
    if not descrizione:
        problemi.append(f"{cartella.name}: manca il campo description")
    elif len(descrizione) < 40:
        problemi.append(
            f"{cartella.name}: description troppo corta ({len(descrizione)} caratteri): deve dire quando usare la skill"
        )

    for residuo in RESIDUI:
        if residuo in testo:
            problemi.append(f"{cartella.name}: residuo di packaging per altri agenti: {residuo}")

    for altro in sorted(set(PATH_ALTRI.findall(testo))):
        if altro != UTENTE:
            problemi.append(f"{cartella.name}: path di un'altra macchina: /Users/{altro} o /home/{altro}")

    for link in MD_LINK.findall(testo):
        if link.startswith(("http://", "https://", "mailto:", "#", "skill://")):
            continue
        bersaglio = (cartella / link.split("#", 1)[0]).resolve()
        if link.split("#", 1)[0] and not bersaglio.exists():
            problemi.append(f"{cartella.name}: link a file inesistente: {link}")

    return problemi


def main(argv: list[str]) -> int:
    cartelle = [Path(a).resolve() for a in argv] or sorted(
        p for p in ROOT.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
    )
    if not cartelle:
        print("Nessuna skill trovata.", file=sys.stderr)
        return 1

    totale = 0
    for cartella in cartelle:
        problemi = check(cartella)
        totale += len(problemi)
        stato = "OK " if not problemi else "ERR"
        print(f"{stato} {cartella.name}")
        for problema in problemi:
            print(f"    - {problema}")

    return 0 if totale == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
