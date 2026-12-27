---
id: 15
title: "Simbolo dichiarato morto da una ricerca troncata: usare rg su tutto l'albero o vulture"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.config/opencode/agents/builder.md"]
siblings_checked: "nessuna famiglia: il target e' un profilo agente (target_file), non una skill"
area: "refactor: rimozione di codice morto"
date: 2026-12-14
session_context: "allineamento di devel/report alle linee guida (split del monolite in pvreport/)"
parked_until:
resolved: 2026-12-21
resolution: "Applied to staged copy skill-updates/2026-12-21/_target-files/builder.md.patch (interactive review 2026-12-21); not installed"
reference:
commands_verified: "grep -rn kpi_caption pvreport | head -5 -> solo __init__, conclusione errata; rm delle due funzioni -> test da 98 a 70, ImportError in document.py"
next_actor:
use_evidence:
escalated:
---

**Issue:** durante lo split del monolite ho rimosso `kpi_caption` e `kpi_table`
come "codice morto" perche' `grep -rn "kpi_caption\|kpi_table" pvreport | head -5`
mostrava solo `__init__`. In realta' `document.py` li usava piu' sotto, nella
sezione delle card: la suite e' passata da 98 test verdi a 70 con `ImportError`,
e ho dovuto ripristinare le due funzioni dal file di backup.

**Suggested improvement:** nel profilo `builder`, sezione implementazione,
sostituire "se non esiste un test, esegui il comando" con due righe: (1) per
dichiarare morto un simbolo serve una ricerca **completa** (`rg -w <nome>` su
tutto l'albero, o `vulture pvreport`), mai un output troncato con `head`/`tail`;
(2) se la ricerca non e' conclusiva, si rimuove e si lancia subito la suite: il
costo e' tre righe di errore, il costo dell'errore opposto e' un ripristino da
backup.

**Principle:** un'assenza va provata con una ricerca completa e non troncata;
altrimenti stai misurando l'output, non il codice.
