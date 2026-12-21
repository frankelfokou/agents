---
id: 26
title: "API presente non vuol dire tool esposto al modello: verificare il catalogo tool della sessione prima di costruire su una chiamata"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/home/frankel/.config/opencode/agents/planner.md"]
siblings_checked: "none — target è il profilo del planner (sorgente chezmoi), nessuna famiglia di skill; 0020 e 0025 mirano a builder.md/AGENTS.md, area diversa: verificate, non restatements"
area: "brief del planner / probe di fattibilità"
date: 2026-12-20
session_context: "implementazione opencode-generative-ui (PLAN-streaming-ui v3), 2026-12-20"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/planner.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "run: GET /api/session/{id}/context → nessun artifact_create/artifact_update; run: GET /api/experimental/flag → elenco flag senza artifacts; run: risposta del modello in ses_d6b46473bffeuY85kkdJfPMoHI → 'artifact_create e artifact_update non sono tra i tool disponibili'; run: cattura /api/event (762 e 398 righe) → 0 eventi session.tool.input.delta"
next_actor:
use_evidence:
escalated:
---

**Issue:** Il piano dava per scontato che l'agente potesse chiamare artifact_create/artifact_update (API /api/experimental/artifacts esistente e plugin opencode.tool.artifact attivo) e che i delta di tool input arrivassero su /api/event (enumerati nell'OpenAPI 2.6.6). Sul campo: i due tool non sono nel catalogo della sessione, la flag artifacts non compare in /api/experimental/flag, e session.tool.input.delta non è mai stato emesso (2.5.1 e 2.6.6); solo session.text.delta/reasoning.delta e input.started/ended con testo completo. Il canale (b) del piano non è percorribile oggi e il tracker ha dovuto aggiungere il canale (a).

**Suggested improvement:** Nel profilo del planner, tra i fatti di contesto di un brief, richiedere che una capacità con cui si vuole far agire il modello sia verificata nel catalogo tool della sessione (non solo nell'API) e che un evento su cui si costruisce un canale di streaming sia visto in una cattura reale, prima di darlo per disponibile nel design.

**Principle:** la disponibilità di un'API non implica che il modello abbia il tool: il catalogo della sessione e una cattura reale dell'evento sono le due prove minime prima di costruire sopra.

**Aggiornamento 2026-12-20 (causa vera):** il tool non compariva perché la policy dell'agente `builder` è deny-all (`action: "*"` → deny): aggiungendo `action: <tool> resource: "*" effect: allow` nel sorgente chezmoi del profilo, il tool del plugin compare e viene chiamato. La verifica del catalogo tool resta utile, ma prima di concludere che il server non lo registra si controlla la policy di permessi dell'agente.
