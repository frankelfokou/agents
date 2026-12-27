---
id: 28
title: "Diagnosi automazione headless: la sola ultima riga di stderr confonde quota, agente e rete"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.local/share/chezmoi/dot_local/bin/private_executable_opencode-model-autoswitch"]
siblings_checked: "none — no skill family applies (finding on an operational script, not a skill)"
area: "logging degli errori del passo LLM"
date: 2026-12-21
session_context: "diagnosi funzionamento opencode-model-autoswitch e verifica sconti modelli"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/opencode-model-autoswitch.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "run: grep -E 'classificazione LLM fallita' ~/Library/Logs/opencode-model-autoswitch/autoswitch.log -> 5 cause diverse in 4 giorni (ENOTFOUND, timeout WebSocket, JSON invalido, 'Agent not found: classifier'); run: opencode run --agent classifier -> stessa risposta oggi: 'OpenCode Go monthly usage limit reached' (dopo 45+ min di attesa, esito letto come 'Agent not found'); run: opencode run --agent classifier da / con env -i -> agente risolto (solo quota)"
next_actor:
use_evidence:
escalated:
---

**Issue:** nei run del 20 e 21 dicembre lo script registra `classificazione LLM fallita: Error: Agent not found: "classifier"` e ripiega sulle regole di riserva, ma l'agente esiste: lo stesso comando eseguito a mano risolve l'agente e fallisce per quota Go esaurita. Lo script logga solo `tail -n 1` di stderr, quindi quattro cause diverse (quota, timeout, DNS, agente non caricato dopo sleep/wake) producono lo stesso messaggio generico e la diagnosi richiede probe manuali.

**Suggested improvement:** nel passo `opencode run` registrare più di una riga di stderr (ultime 3) più il codice di uscita e l'orario, e distinguere esplicitamente "quota" (la parola `usage limit` nell'output) dagli altri errori; un errore di quota non è un guasto dell'agente e non deve fallire in silenzio ogni run.

**Principle:** un'automazione che lascia solo l'ultima riga di stderr trasforma cause strutturalmente diverse nello stesso sintomo, e l'assenza di un agente caricato subito dopo un risveglio viene attribuita all'agente invece che allo stato del servizio.
