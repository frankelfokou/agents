---
id: 18
title: "Script operativi: mai riavviare servizi, il riavvio è dell'operatore"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/Users/frankel/.config/opencode/AGENTS.md"]
siblings_checked: "none — il target è un file di istruzioni (AGENTS.md), nessuna famiglia di skill coinvolta"
area: "script produzione / operazioni sui servizi"
date: 2026-12-15
session_context: "runbook Datadog-Tomcat: script PowerShell di configurazione per Tomcat e Datadog Agent"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/AGENTS.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "none"
next_actor:
use_evidence:
escalated:
---

**Issue:** Nella riscrittura del runbook Datadog-Tomcat ho aggiunto due script PowerShell con switch `-Restart` che chiamavano `Restart-Service` su `Tomcat9` e su `datadogagent`. L'utente ha corretto: i riavvii dei servizi sono operazioni riservate, da fare a mano, mai dentro gli script. Ho rimosso gli switch e i blocchi di riavvio.

**Suggested improvement:** In AGENTS.md, sezione Working style, aggiungere la regola: gli script che l'agente produce non riavviano e non fermano servizi (Windows service, systemd, launchd); scrivono configurazione, verificano e stampano il comando di riavvio da eseguire a mano. Il riavvio resta sempre un passo esplicito dell'operatore.

**Principle:** Un riavvio di servizio tocca disponibilità e finestre di manutenzione: nessuno script lo fa, nemmeno dietro un flag; lo script prepara, l'operatore decide quando.
