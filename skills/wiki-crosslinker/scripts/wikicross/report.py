"""Report leggibile dell'intervento: cosa è stato linkato e cosa è stato scartato."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .constants import REPORT_NAME


def write_report(out: Path, stats: dict, inserted: list[dict], skipped: list[dict],
                 broken: list[dict], ambiguous: list[dict], violations: list[dict]) -> None:
    """Scrive `crosslink-report.md` con riepilogo, link inseriti e scarti motivati."""
    stamp = datetime.now().isoformat(timespec="seconds")
    rows = [
        f"# Crosslink Report — {stamp}",
        "",
        "## Riepilogo",
        "",
        f"- File scansionati: {stats['files']}",
        f"- Link inseriti: {len(inserted)} (alta confidenza)",
        f"- Candidati scartati: {len(skipped)}",
        f"- Link rotti trovati: {len(broken)}",
        f"- Termini ambigui non risolti: {len(ambiguous)}",
        f"- Violazioni delle regole: {len(violations)}",
        f"- Controllo delle regole: "
        f"{'testo in simulazione' if stats.get('dry_run') else 'testo scritto'}",
        "",
        "## Link inseriti",
        "",
        "| File | Riga | Termine | Target | Confidenza |",
        "|---|---|---|---|---|",
    ]
    rows += [f"| {r['file']} | {r['line']} | {r['term']} | {r['target']} | {r['confidence']} |"
             for r in inserted]
    rows += ["", "## Candidati scartati", "", "| File | Riga | Termine | Motivo |", "|---|---|---|---|"]
    rows += [f"| {r['file']} | {r['line']} | {r['term']} | {r['reason']} |" for r in skipped]
    rows += ["", "## Link rotti", "", "| File | Riga | Target | Tipo errore |", "|---|---|---|---|"]
    rows += [f"| {r['file']} | - | {r['target']} | {r['type']} |" for r in broken]
    rows += ["", "## Violazioni delle regole", "",
             "| File | Riga | Regola | Dettaglio |", "|---|---|---|---|"]
    rows += [f"| {r['file']} | {r['line']} | {r['rule']} | {r['detail']} |" for r in violations]
    if not violations:
        rows += ["", "Nessuna violazione."]
    rows += ["", "## Termini ambigui non risolti", "", "| File | Riga | Termine | Target candidati |",
             "|---|---|---|---|"]
    rows += [f"| {r['file']} | {r['line']} | {r['term']} | {r['candidates']} |" for r in ambiguous]
    (out / REPORT_NAME).write_text("\n".join(rows) + "\n", encoding="utf-8")
