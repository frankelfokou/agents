---
id: 7
title: "Coordination between archify, floorplan and understand-anything: comprehension vs communication, routed by question type"
status: actioned
type: internal
skill: [archify, floorplan, understand]
proposes_skill: []
target_file: []
siblings_checked: "code-comprehension family (skill-observations/skill-families.md, dichiarata 2026-12-11, confini dalla tabella di confronto ufficiale nel README di floorplan): i tre membri inclusi; satelliti understand-* esclusi (derivano da understand, stessi confini); understand-figma non installata (nessun Figma nel parco casa); diagram-design/diagrams esclusi (diagrammi autoriali, non mappe derivate dal codice)"
area: "routing fra strumenti codice→visual: confini e pipeline di handoff"
date: 2026-12-11
session_context: "Installazione su richiesta utente di floorplan e Understand-Anything (8/9 skill, figma esclusa) e coordinazione con archify gia' installata"
parked_until:
resolved: 2026-12-11
resolution: "archify: applied (routing + famiglia, payload intonso); floorplan: applied (installato 3,0 MB, confine in riga L1 e famiglia); understand: applied (8/9 skill installate, understand-figma esclusa, satelliti dichiarati nella famiglia)"
reference: "README di floorplan (tabella Floorplan/Archify/Understand Anything) come fonte dei confini; riga L1 mem:70dabbca8f6c9aeb"
commands_verified: "run: npx skills add haydenschmitty/floorplan → copied, 3,0 MB con scripts+workflow.json; run: npx skills add Egonex-AI/Understand-Anything con 8 --skill → tutte copied, understand 612 KB con pipeline completa (scan-project.mjs, extract-structure.mjs, 17 file .mjs/.py); run: du -sh → payload autosufficienti, nessuna dipendenza Node mancante (floorplan dichiara zero-deps)"
next_actor:
use_evidence:
escalated:
---

**Issue:** tre skill che trasformano codice in visual (floorplan, archify,
understand-anything) coperebbero lo stesso dominio superficialmente ("visualize
a codebase") e le loro descrizioni triggherano tutte su richiesta di mappe o
diagrammi: senza confini espliciti il description matching deciderebbe
arbitrariamente. I confini esistono gia' a monte (tabella di confronto nel
README di floorplan: floorplan = l'app che possiedo; understand = il codebase
da studiare fino alle funzioni; archify = come lo comunico), ma nessun layer
di casa li portava in contesto.

**Suggested improvement:** (attuato) riga L1 "Mappa del codice"
(mem:70dabbca8f6c9aeb) con confini e pipeline capire→comunicare; famiglia
code-comprehension nel registro con la tabella di confini e i satelliti
understand-*; nota operativa che l'Ask bar di floorplan richiede CLI
claude/codex assenti su OpenCode: le domande sulla mappa passano
dall'agente in chat leggendo floorplan/architecture.json.

**Principle:** when upstream authors publish the boundary table between their
overlapping tools, port that table into the routing layer instead of
rederiving the boundaries — the authors' cut is the one the tools were
built to satisfy.
