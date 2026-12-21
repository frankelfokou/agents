---
id: 19
title: "Su host di produzione si conserva la configurazione preesistente, si aggiunge solo il necessario"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/Users/frankel/.config/opencode/AGENTS.md"]
siblings_checked: "none — il target è un file di istruzioni (AGENTS.md), nessuna famiglia di skill coinvolta"
area: "script di provisioning / host di produzione"
date: 2026-12-15
session_context: "runbook Datadog-Tomcat: script JVM options su un host con JMX già attivo su 8199 e authenticate=true"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/AGENTS.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "none"
next_actor:
use_evidence:
escalated:
---

**Issue:** Lo script `Set-TomcatDatadogJvmOptions.ps1` proponeva di sostituire la porta JMX esistente (8199) con la 9012, `authenticate=true` con false, e di aggiungere `rmi.port` e `java.rmi.server.hostname=127.0.0.1`. L'utente ha corretto: «questo è un server di produzione, ogni modifica non deve ledere al comportamento preesistente» e «perché non lasciare authenticate=true». Quei valori appartengono a un'altra configurazione (o a un altro strumento); rimuovere l'autenticazione sarebbe una regressione di sicurezza, `hostname=127.0.0.1` cambierebbe l'indirizzo annunciato ai client RMI esistenti.

**Suggested improvement:** In AGENTS.md aggiungere la regola: su host di produzione gli script sono additivi — rilevano la configurazione preesistente (porte, autenticazione, path) e non la modificano; il valore standard va scritto solo dove la voce manca, e con avviso. Per allineare un componente esterno alla configurazione esistente si cambia il consumatore (qui: porta e credenziali del check), non l'host.

**Principle:** un host di produzione ha una configurazione che non ci appartiene: le modifiche si aggiungono al bordo di ciò che c'è, non riscrivono ciò che c'era.
