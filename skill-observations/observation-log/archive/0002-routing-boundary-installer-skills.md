---
id: 2
title: "Routing boundary for installer-managed skills with colliding descriptions lives in the always-loaded instruction layer, never in the payloads"
status: actioned
type: internal
skill: [presentation-skill, pptx, frontend-slides, canvas-design]
proposes_skill: []
target_file: []
siblings_checked: "presentation family (skill-observations/skill-families.md, dichiarato 2026-12-11): pptx, frontend-slides — inclusi come target; visual-art family: canvas-design incluso, gli altri membri (diagram-design, diagrams, drawio, mermaid, visuals) esclusi (il routing dei diagrammi è già coperto dalla riga L1 Tipo di diagramma, verificata in MEMORY.md Convenzioni)"
area: "routing fra skill di presentazione; descrizioni in collisione sul dominio deck/slides"
date: 2026-12-11
session_context: "Analisi di 7 skill candidate su richiesta utente; 3 installate via npx (presentation-skill, frontend-slides, canvas-design), 3 rifiutate come già coperte, theme-factory esclusa per sovrapposizione con i preset delle prime due"
parked_until:
resolved: 2026-12-11
resolution: "presentation-skill: applied (confine nella riga L1 mem:14c2481578f189cd); pptx: applied; frontend-slides: applied; canvas-design: applied; confine dichiarato in skill-observations/skill-families.md, payload intonsi"
reference:
commands_verified: "run: skill-doctor → presentation-skill 314 B/step, frontend-slides 311, canvas-design 289, pptx 191 (n=4, 2026-12-11); run: python3 scripts/present.py doctor → tutte le dipendenze presenti in user-site, versioni più nuove dei pin della skill; NOT RUN: build completo di prova (nessun deck richiesto in questa sessione)"
next_actor:
use_evidence:
escalated:
---

**Issue:** la descrizione di pptx trigghera su "deck, slides, presentation"
(frontmatter di pptx/SKILL.md) e presentation-skill compete sullo stesso
dominio: senza un livello di routing il description matching decide da solo
quale skill costruisce un deck nuovo, e la scelta è arbitraria perché entrambe
possono farlo. Tre skill npx-managed sono entrate nello stesso dominio visivo
in un colulo solo, rendendo il problema concreto.

**Suggested improvement:** (attuato) riga di routing in memoria L1 globale
("Tipo di presentazione", mem:14c2481578f189cd) + registro famiglie
(skill-observations/skill-families.md) con i confini dichiarati. Il confine
vive fuori da ogni payload: npx skills update resta l'unico scrittore di
ciascuna skill e nessuna edit locale (descrizioni, autoinvoke) può essere
revertita da un update.

**Principle:** when two installer-managed skills compete for one trigger
domain, the boundary belongs in an always-loaded routing layer outside both
payloads — never in an edited description or frontmatter, which the
installer reverts at the first update.
