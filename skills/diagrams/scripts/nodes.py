#!/usr/bin/env python3
"""Elenca i nodi disponibili nei moduli provider di `diagrams`.

Uso:
    nodes.py --providers                 # provider disponibili (aws, azure, gcp, k8s, ...)
    nodes.py aws.compute                 # tutti i nodi del modulo
    nodes.py aws.compute lambda          # filtro per sottostringa, case-insensitive
    nodes.py aws                        # tutti i gruppi del provider, con conteggio nodi

Il nome del modulo è quello che si importa: `diagrams.aws.compute` → `aws.compute`.
"""

from __future__ import annotations

import importlib
import pkgutil
import sys
from pathlib import Path

import diagrams


def provider_roots() -> list[str]:
    radice = Path(diagrams.__file__).parent
    return sorted(
        mod.name
        for mod in pkgutil.iter_modules([str(radice)])
        if (radice / mod.name).is_dir() and not mod.name.startswith("_")
    )


def gruppi(provider: str) -> list[tuple[str, int]]:
    radice = Path(diagrams.__file__).parent / provider
    if not radice.is_dir():
        return []
    risultato = []
    for mod in pkgutil.iter_modules([str(radice)]):
        if mod.name.startswith("_"):
            continue
        modulo = importlib.import_module(f"diagrams.{provider}.{mod.name}")
        nodi = [n for n in dir(modulo) if n[0].isupper()]
        risultato.append((mod.name, len(nodi)))
    return sorted(risultato)


def nodi(modulo: str) -> list[str]:
    mod = importlib.import_module(f"diagrams.{modulo}")
    return sorted(n for n in dir(mod) if n[0].isupper())


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__.strip())
        return 0

    if argv[0] == "--providers":
        for provider in provider_roots():
            print(provider)
        return 0

    target = argv[0]
    filtro = argv[1].lower() if len(argv) > 1 else ""

    if "." not in target:
        gruppi_disponibili = gruppi(target)
        if not gruppi_disponibili:
            print(f"Provider sconosciuto: {target}", file=sys.stderr)
            print("Disponibili: " + ", ".join(provider_roots()), file=sys.stderr)
            return 1
        for nome, quanti in gruppi_disponibili:
            print(f"{target}.{nome:<22} {quanti:>3} nodi")
        return 0

    try:
        elenco = nodi(target)
    except ModuleNotFoundError:
        print(f"Modulo sconosciuto: diagrams.{target}", file=sys.stderr)
        return 1

    if filtro:
        elenco = [n for n in elenco if filtro in n.lower()]
    if not elenco:
        print(f"Nessun nodo corrisponde a '{filtro}' in diagrams.{target}", file=sys.stderr)
        return 1
    for nome in elenco:
        print(nome)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
