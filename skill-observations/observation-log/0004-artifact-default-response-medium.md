---
id: 4
title: "Default response medium becomes the interactive artifact: native OpenCode channel + archify proactive + house routing"
status: actioned
type: internal
skill: [archify]
proposes_skill: []
target_file: ["~/.config/opencode/opencode.json", "~/.config/opencode/AGENTS.md", "~/.agents/ui-kit/DESIGN.md", "~/.agents/skills/ui/SKILL.md"]
siblings_checked: "artifact-response family (skill-observations/skill-families.md, dichiarata 2026-12-11): tutti i membri (ui, dashboards, frontend-slides, canvas-design, diagram-design, web-artifacts-builder) coperti dalla riga L1 mem:8c46f4941ad8c1b8; archify-pr escluso (companion di archify, offer su PR materiali, non target di questo atto); pptx escluso (produce file .pptx, non risponde in sessione)"
area: "canale di risposta di default: chat → artifact interattivo"
date: 2026-12-11
session_context: "Implementazione su ordine utente del piano di fattibilità in 5 punti: flag nativo, archify+archify-pr via npx, routing L1, DESIGN.md di casa, web-artifacts-builder"
parked_until:
resolved: 2026-12-11
resolution: "archify: applied (npx + [archify explainer: proactive] in AGENTS.md + ARCHIFY_UPDATE_CHECK_DISABLED=1); flag experimental.artifacts via chezmo; routing L1 mem:8c46f4941ad8c1b8; DESIGN.md in ui-kit + puntatore in ui/SKILL.md; web-artifacts-builder installato"
reference: "/home/frankel/.config/opencode/plugins/task-observer-activation.ts resta il modello: canale attivato via chezmoi, verifica in sessione nuova"
commands_verified: "run: grep experimental su ~/.config/opencode/opencode.json → flag presente a riga 12 dopo chezmoi apply (2026-12-11); run: du -sh → archify 24M, archify-pr 40K, web-artifacts-builder 52K; NOT RUN: artifact_create — esposto solo dopo opencode service restart, verificabile in sessione nuova"
next_actor:
use_evidence:
escalated:
---

**Issue:** la chat è il mezzo di risposta di default anche quando la risposta
è fatta di analisi, confronti e processi che il desktop app sa rendere meglio
come pagina interattiva nel pannello. OpenCode v2.2.4+ ha il canale artifact
nativo (`artifact_create`/`artifact_update`, URL stabile, provider locale) ma
spento di default: senza un atto deliberato il mezzo resta la prosa.

**Suggested improvement:** (attuato, piano in 5 punti su ordine utente)
(1) flag `experimental.artifacts` in opencode.json via sorgente chezmoi;
(2) archify + archify-pr via npx, con `[archify explainer: proactive]` nel
AGENTS.md globale e comandi con `ARCHIFY_UPDATE_CHECK_DISABLED=1`;
(3) routing L1 "Risposta come artifact" (mem:8c46f4941ad8c1b8) + famiglia
artifact-response nel registro; (4) brand di casa in `ui-kit/DESIGN.md`
(formato Stitch, 9 sezioni) + puntatore in ui/SKILL.md; (5)
web-artifacts-builder per gli artifact complessi con stato.

**Principle:** when the host ships a native artifact channel, switching the
default response medium is a routing rule plus a mode line on the producer
skill — never a new tool to build, and never a payload edit the installer
would revert.
