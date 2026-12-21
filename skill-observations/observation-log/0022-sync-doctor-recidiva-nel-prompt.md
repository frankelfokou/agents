---
id: 22
title: "sync-doctor: la recidiva sta in history.log ma il prompt non la porta al turno"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/sync-doctor"]
siblings_checked: "checked — registro famiglie (skill-families.md) letto: nessuna coinvolta (presentation/visual-art/artifact-response/code-comprehension); sync-doctor è tool utente, non skill — instance-specific, no propagation"
area: "prompt di invocazione e report del guardiano orario"
date: 2026-12-17
session_context: "run RED=1 del 2026-12-17 15:16 (burst DNS autorisolto), terza sessione sulla famiglia fetch-RED"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/sync-doctor.patch (interactive review 2026-12-21); not installed"
commands_verified: "run cat history.log -> 2 fix 15/12 + 1 fix 10/17 stessa famiglia, letti solo al 3o giro di comandi; run adversarial-plan note git-sync-dns -> triggered=false count=1/3, chiamato al 4o comando invece che al 1o (regola AGENTS.md 'primo comando' non eseguibile al turno 1: recidiva invisibile); run scutil --dns -> resolver 10.140.251.21 via cavo, uplink diverso dall'escalation 15/12 letta solo dopo la diagnosi"
reference:
next_actor:
use_evidence:
  - 2026-12-19 used — run 15:59, terza sessione famiglia RED processo; recidiva letta da history.log/agent-output.log al 3o comando, marker sync-doctor notato 3/3 e protocollo avversario attivato prima dell'implementazione
  - 2026-12-20 used — run 15:01 RED Mac (3ª oggi), recidiva letta da history.log al 1o batch di lavoro e adversarial-plan note nello stesso batch (count 2/3, non triggered); diagnosi 13:53/14:04 riusata senza ri-scavare; prompt portava le trappole ma non la recidiva odierna
  - 2026-12-20 used — run 18:02:06 RED pause-race: recidiva e famiglie chiuse lette al 1o batch di lavoro (history.log + ESCALATION.md prima delle sonde), diagnosi 13:53/14:04/17:02 riusata senza ri-scavare; nessun adversarial-plan (famiglia RED nuova, prima occorrenza)
escalated:
---

**Issue:** Terza sessione sync-doctor sulla stessa famiglia di guasto (fetch-RED da DNS esterno: 15/12 09:20 RESOLTO, 15/12 12:49 ESCALATO, 17/12 15:16 oggi). L'agente ha ri-derivato l'intera diagnosi dal log grezzo per 3-4 giri di comandi prima di trovare in history.log/ESCALATION.md che la famiglia era già classificata, con opzioni già escalate al proprietario, e che la diagnosi del 15/12 (hotspot Android) non descriveva più l'uplink attuale (LAN via cavo, resolver DHCP 10.140.251.21). La regola AGENTS.md «adversarial-plan note come primo comando sui problemi ricorrenti» è stata onorata solo al 4o comando perché all'inizio del turno la recidiva non era visibile: né il report né il prompt la portano.

**Suggested improvement:** Il prompt della sessione headless (o il report v4) dovrebbe portare una riga di recidiva calcolata dal check stesso — «RED identico a <date> (<n>a volta): vedi history.log/ESCALATION.md» — leggendo le righe `fix` di history.log prima di invocare l'agente. Complementare: l'hint per famiglia (opzione d dell'ESCALATION 17/12) etichetta «causa probabile DNS esterno» nel report senza consumare l'invocazione.

**Principle:** In un guardiano ricorrente la storia del trigger è parte della diagnosi: chi invoca l'agente porta la recidiva nel contesto iniziale, non la lascia ri-scavare. Una regola «primo comando» che dipende da un fatto non visibile al turno 1 può solo arrivare tardi: rendere il fatto visibile è il fix strutturale.
