"""Motore della skill wiki-crosslinker.

Il pacchetto è diviso per responsabilità:

- `constants` — nomi dei file, elenchi di parole, espressioni regolari.
- `masking` — protezione delle zone che non vanno toccate.
- `model` — documento, heading, glossario e contesti delle sezioni.
- `registry` — termini collegabili e stima della confidenza.
- `semantic` — Lesk adattato con coefficiente di Dice.
- `scanner` — candidati, regole di esclusione, disambiguazione.
- `linker` — inserimento dei link nel testo.
- `validation` — controllo dei link già presenti.
- `report` — report leggibile dell'intervento.
- `cli` — argomenti, orchestrazione, messaggi.
"""

__all__ = [
    "constants",
    "masking",
    "model",
    "registry",
    "semantic",
    "scanner",
    "linker",
    "validation",
    "report",
    "cli",
]
