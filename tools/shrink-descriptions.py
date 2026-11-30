#!/usr/bin/env python3
"""Riscrive le description delle skill mantenendo le parole chiave.

Una description si paga a ogni step (skill-doctor): questo script la accorcia
senza togliere i termini che servono al modello per sceglierla. La versione
lunga resta in git: `git show HEAD:skills/<id>/SKILL.md`.
"""

import re
import sys
import textwrap
from pathlib import Path

NEW = {
    "dashboards": "Dashboard e simulazioni da dati locali o esterni: pagina HTML statica, DuckDB+JSON, marimo per what-if, Streamlit con filtri e KPI. Verifica con `tools/verify.sh`.",
    "diagrams": "Diagrammi di architettura cloud/infra come codice Python (`diagrams`, Graphviz): AWS, Azure, GCP, Kubernetes, on-prem, SaaS, C4. Non per flussi logici (mermaid) o disegni a mano (drawio).",
    "docx": "Word: crea, legge, modifica .docx/.dotx, template, indici, intestazioni, immagini, revisioni e commenti. Trigger: 'Word doc', 'report', 'memo', 'letter'. Non PDF, fogli o Google Docs.",
    "drawio": "Disegni modificabili .drawio: flowchart, architettura, ER, sequence, class, network, mockup, wireframe; conversione Mermaid→draw.io ed export PNG/SVG/PDF via CLI desktop.",
    "humanize-skills": "Riscrive un testo perché suoni scritto da una persona e non generico da AI: passata di superficie e di struttura, 10 modalità (general, academic, medical, legal, business, resume, ux, creative, social, technical), 20 lingue, opzioni --audit/--strict/--light.",
    "infra-review": "Revisione read-only di Dockerfile/Containerfile, manifest Kubernetes (YAML, Helm, Kustomize) e piani Terraform: multi-stage, non-root, segreti, securityContext, probe, limiti, destroy/replace, IAM, rete.",
    "markitdown": "Converte in Markdown qualsiasi documento o media (PDF, docx, pptx, xlsx, HTML, EPUB, CSV, JSON, XML, ZIP, .msg, immagini, audio, YouTube) per leggerne il testo. Non per Office da modificare: usa docx/pdf/pptx/xlsx.",
    "mermaid": "Diagrammi Mermaid: flowchart, sequence, class, ER, state, C4, gantt, timeline, journey, mindmap, quadrant, gitGraph, pie; sintassi, temi, render SVG/PNG/PDF con `mmdc`.",
    "openspec": "Punto di partenza per OpenSpec: richiesta OpenSpec che non nomina una skill, dubbio su dove iniziare, stato di un change, o più passi insieme.",
    "openspec-apply-change": "Implementa i task di un change OpenSpec. Trigger: iniziare o continuare l'implementazione, 'openspec apply', 'opsx apply', 'openspec implement'.",
    "openspec-archive-change": "Archivia un change OpenSpec completato, dopo l'implementazione. Trigger: 'openspec archive', 'opsx archive'.",
    "openspec-explore": "Modalità explore di OpenSpec: partner di ragionamento per idee, problemi e requisiti prima o durante un change. Trigger: 'openspec explore', 'opsx explore'.",
    "openspec-propose": "Propone un change OpenSpec completo in un passo: proposal, design, specs e tasks pronti da implementare. Trigger: 'openspec propose', 'opsx propose'.",
    "openspec-sync-specs": "Sincronizza le delta spec di un change nelle spec principali senza archiviare. Trigger: 'openspec sync', 'opsx sync'.",
    "openspec-update-change": "Rivede gli artefatti di un change OpenSpec esistente e li tiene coerenti fra loro. Trigger: 'openspec update change', 'opsx update'. Non è il comando CLI `openspec update`.",
    "pdf": "PDF: legge ed estrae testo e tabelle, unisce, divide, ruota, watermark, crea, compila form, cifra e decifra, estrae immagini, OCR su scansioni.",
    "pptx": "Slide .pptx/.potx in input o output: crea deck e presentazioni, legge ed estrae testo, modifica, unisce o divide, template, layout, note e commenti. Trigger: 'deck', 'slides', 'presentation'.",
    "rust-loop": "Verifica un cambio Rust end-to-end: fmt, clippy, test e combinazioni di feature, con diff minimo. Quando modifichi Rust o un build/test fallisce.",
    "skill-doctor": "Costo e uso reale delle skill opencode: byte annunciati per step, chiamate dal database delle sessioni. Usala per sapere quali skill pesano e quali non usi.",
    "superproductivity": "Task di Super Productivity via Local REST API (`sp-api`): task di oggi, ricerca, creazione, completamento, archiviazione, tempo tracciato, progetti, tag, abitudini; plugin via CDP (`sp-plugin-install.py`).",
    "ui": "UI per tool interni: dashboard, tabelle di stato, form, viste di log; scheletri CSS Pico, Tabler, Franken UI, brand aziendale, contrasto misurato. Non per siti pubblici o landing page.",
    "visuals": "Leggibilità visiva: tipo di diagramma Mermaid per contenuto, palette semantica colori+emoji, tabelle compatte, contrasto verificato; `mmdcheck` e `theme.json`. Ogni figura con numeri, unità e fonte.",
    "web-crawling": "Crawl di pagine web ed estrazione del contenuto in Markdown; siti con JS, login o anti-bot richiedono conferma su formato e via; Crawl4AI (`crwl`). Non per PDF/docx/xlsx (markitdown).",
    "xlsx": "Fogli di calcolo come input o output: legge, modifica e ripara .xlsx/.xlsm/.xltx/.csv/.tsv, formule, formattazione, grafici, pulizia dati, conversione fra formati. Non per Word, report HTML o script.",
}

DESC = re.compile(r"^description:.*(?:\n[ \t]+.*)*$", re.M)


def main() -> int:
    root = Path(__file__).resolve().parent.parent / "skills"
    changed = 0
    for skill_id, text in NEW.items():
        path = root / skill_id / "SKILL.md"
        if not path.is_file():
            print(f"MANCA {skill_id}")
            continue
        source = path.read_text()
        match = re.match(r"\A---\n(.*?)\n---\n", source, re.S)
        if not match:
            print(f"SENZA FRONTMATTER {skill_id}")
            continue
        frontmatter = match.group(1)
        wrapped = textwrap.fill(text, width=78)
        block = "description: >-\n" + "\n".join("  " + line for line in wrapped.splitlines())
        if not DESC.search(frontmatter):
            print(f"SENZA DESCRIPTION {skill_id}")
            continue
        new_frontmatter = DESC.sub(block, frontmatter, count=1)
        path.write_text(source.replace(frontmatter, new_frontmatter, 1))
        changed += 1
    print(f"riscritte: {changed}/{len(NEW)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
