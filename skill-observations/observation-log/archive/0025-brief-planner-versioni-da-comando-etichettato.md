---
id: 25
title: "Brief al planner: numeri di versione solo da comando etichettato — un dump shell ha attribuito a bun la versione di npm"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/home/frankel/.config/opencode/agents/builder.md"]
siblings_checked: "none — il target è il file di istruzioni dell'agente builder, nessuna famiglia di skill; 0020 mira a ~/.config/opencode/AGENTS.md (destinazione non scrivibile del subagent), area diversa: verificata, non restatement"
area: "delega planner / fatti d'ambiente nel brief"
date: 2026-12-20
session_context: "piano UI generata in streaming (PLAN-streaming-ui.md), sessione 2026-12-20"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/builder.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "run: which bun → exit 1 'bun not found'; run: npm --version → 10.9.9; run: node --version → v22.23.4; run: node --test /tmp/opencode/tsprobe/x.ts → TAP version 13; NOT RUN: bun (assente)"
next_actor:
use_evidence:
escalated:
---

**Issue:** Nel brief al planner per PLAN-streaming-ui ho scritto "bun 10.9.9" leggendo un dump shell in cui `node --version`, `pnpm --version`, `bun --version` e `npm --version` stampavano in sequenza senza etichette: bun non è installato e il 10.9.9 era di npm. Il planner ha costruito su quel fatto falso il runner (`bun test`) e un fallback; la mia verifica successiva ha corretto il piano. Stessa classe: un fatto d'ambiente non verificato da un comando etichettato entra nel brief e si propaga nel piano.

**Suggested improvement:** In `builder.md` (sezione delega/brief) aggiungere: ogni versione o presenza di binario nel brief al planner (o a un worker) viene da un comando che nomina il valore (`echo "bun: $(bun --version 2>&1)"`) e il brief dichiara presenza/assenza; mai da un output multi-comando non etichettato.

**Principle:** un fatto d'ambiente nel brief è un contratto: si legge da un output che nomina il valore, altrimenti il piano costruisce sopra un'invenzione.
