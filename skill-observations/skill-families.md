# Skill Families

Registry per il sibling check (task-observer, `references/observation-families.md`).
Prima dichiarazione: 2026-12-11, all'installazione delle skill di presentazione.

## presentation
**Kind:** family
**Members:** presentation-skill, pptx, frontend-slides
**Coherence model:** synced-duplicates
**Shared:** il confine di routing, che vive nella riga L1 "Tipo di presentazione" (mem:14c2481578f189cd), mai nei payload: deck `.pptx` nuovo con QA → presentation-skill; modifica/estrazione/unione `.pptx` esistente → pptx; presentazione web/HTML o conversione pptx→web → frontend-slides. Le descrizioni di pptx e presentation-skill collidono su "deck/slides/presentation" (191 vs 314 B/step, skill-doctor 2026-12-11): decide la riga L1, non il description matching.
**Member-specific:** formato di output e pipeline — outline.json + renderer pptxgenjs con QA (presentation-skill), python-pptx diretto (pptx), HTML single-file con preset (frontend-slides).

## visual-art
**Kind:** family
**Members:** diagram-design, diagrams, drawio, mermaid, visuals, canvas-design
**Coherence model:** synced-duplicates
**Shared:** le regole di leggibilità di visuals/SKILL.md (contrasto verificato, `stroke` mai `fill` chiaro senza `color`) vincolano ogni membro che produce immagini, poster inclusi.
**Member-specific:** canvas-design è arte libera (poster/design PNG/PDF via design philosophy + canvas-fonts/), non diagrammi strutturati: il routing "Tipo di diagramma" esistente non lo copre; poster/arte statica → canvas-design.

## artifact-response
**Kind:** family
**Members:** archify, ui, dashboards, frontend-slides, canvas-design, diagram-design, web-artifacts-builder
**Coherence model:** shared-core
**Shared:** il routing "Risposta come artifact" (mem:8c46f4941ad8c1b8) e il brand di casa (`~/.agents/ui-kit/DESIGN.md`, formato Stitch) — ogni membro che produce un artifact li rispetta. archify-pr è il companion di archify (offer su PR materiali; `[archify pr: on-demand]` per silenziarlo).
**Member-specific:** canale e formato (explainer HTML validato, pagina tool interna, deck web, poster, bundle React, editoriale SVG/HTML); l'assegnazione per tipo sta nella riga L1, non nel description matching.

## code-comprehension
**Kind:** family
**Members:** floorplan, understand, archify
**Coherence model:** shared-core
**Shared:** il routing "Mappa del codice" (mem:70dabbca8f6c9aeb), la pipeline capire → comunicare e — dal 2026-12-11 — il default "Visualizzazione codebase come default" (sezione AGENTS.md globale + plugin `codebase-map.ts`: mappa presente → base di ogni risposta architetturale + update incrementale dopo cambi significativi; assente in progetto con codice → offerta una volta per sessione, generazione solo su consenso). Confini dichiarati a monte dalla tabella di confronto nel README di floorplan ("Floorplan, Archify or Understand Anything?"): floorplan = come funziona l'app che possiedo (health check, recent work, blueprint da PRD); understand = come funziona un codebase grande, fino alle funzioni (grafo `.ua/`, onboarding, diff impact, domini, wiki); archify = come lo mostro agli altri (10 tipi + explainer, validazione atomica). Le skill understand-* (chat, dashboard, diff, explain, domain, onboard, knowledge) sono satelliti di understand.
**Member-specific:** floorplan produce la mappa interrogabile nel progetto (Ask bar richiede CLI claude/codex, qui assenti: le domande passano dall'agente in chat via floorplan/architecture.json); understand costruisce il grafo committabile (prima run token-heavy, poi incrementale); archify produce l'artefatto finale da mostrare.
