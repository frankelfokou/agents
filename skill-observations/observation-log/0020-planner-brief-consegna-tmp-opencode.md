---
id: 20
title: "Brief del planner: destinazione non scrivibile al subagent — istruire la consegna via /tmp/opencode nel brief"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/home/frankel/.config/opencode/AGENTS.md"]
siblings_checked: "none — il target è un file di istruzioni (AGENTS.md user-scope, sorgente chezmoi), nessuna famiglia di skill coinvolta; osservazioni aperte 0018/0019 mirano allo stesso file ma ad aree diverse (script operativi su host di produzione) — verificate, non restatements"
area: "protocollo avversariale / delega planner"
date: 2026-12-16
session_context: "sync-doctor round avversariale count=6, run 18:53:59 del 2026-12-16"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/AGENTS.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "run: cp /tmp/opencode/PLAN-A-2026-12-16-mac-sleep-resume.md ~/.local/state/sync-doctor/PLAN-A-2026-12-16-mac-sleep-resume.md → 207 righe, esito ok; NOT RUN: scrittura diretta dello state dir da parte del subagent (permission denied, riportato dal planner nel suo PLAN-A §NOTA consegna)"
next_actor:
use_evidence:
escalated:
---

**Issue:** Nel round avversariale sync-doctor del 2026-12-16 il subagent planner non ha potuto scrivere PLAN-A nella destinazione naturale (~/.local/state/sync-doctor: permission denied), come già accaduto il 12-14 ("consegnato da /tmp/opencode e copiato nel state dir"). Seconda volta di fila: il planner si è autosalvato consegnando in /tmp/opencode e il builder ha copiato come T0, ma il brief non conteneva l'istruzione — il vincolo viene riscoperto a ogni round, con un tentativo di scrittura fallito e ritardo nel round.

**Suggested improvement:** Nella sezione "Recurring problems" di AGENTS.md (sorgente chezmoi), dove si descrive il brief per il planner avversario, aggiungere: quando il deliverable deve finire in una directory fuori dai permessi del subagent (state dir di automazioni, cartelle di sistema), il brief lo dichiara subito e istruisce la consegna in /tmp/opencode + copia a cura del builder come primo atto.

**Principle:** Un attrito già osservato (permission denied su una destinazione) va codificato nel brief della prossima delega, non riscoperto ogni round: il brief porta i vincoli di consegna oltre a quelli di contenuto.
