---
id: 14
title: "Un contatore di riepilogo non è evidenza della struttura del dato"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["/Users/frankel/.config/opencode/AGENTS.md"]
siblings_checked: "none — il target è un file di istruzioni (AGENTS.md), nessuna famiglia di skill coinvolta"
area: "iron laws / evidence before assertions"
date: 2026-12-14
session_context: "diagnosi APM Datadog su Tomcat: span DB invisibili nelle trace"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/AGENTS.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "none"
next_actor:
use_evidence:
escalated:
---

**Issue:** In una sessione di diagnosi ho letto `Traces received: 66` / `Spans received: 66` nel blocco APM di `agent status` e ne ho dedotto "1,0 span per trace", presentandolo in tabella come prova. La vista Spans dell'utente mostrava trace da 6 a 116 span: quel contatore misura il traffico del minuto verso il receiver, non la composizione delle trace. L'inferenza ha indirizzato la diagnosi su una pista sbagliata per un turno, corretta solo quando l'utente ha mostrato la schermata.

**Suggested improvement:** Nella sezione iron laws di AGENTS.md, accanto a "no completion claims without fresh verification evidence", aggiungere il caso esplicito: un aggregato di trasporto (contatore di receiver, somma di payload, riga di stato) non è evidenza della struttura del dato; rapporto, cardinalità e composizione si affermano solo dopo una query sulla fonte che li espone direttamente, altrimenti la frase va scritta come ipotesi con il test che la verifica.

**Principle:** Un aggregato di trasporto descrive il volume, non la forma: dedurne struttura è inventare, e la correzione costa un turno all'utente che deve mostrare il dato vero.
