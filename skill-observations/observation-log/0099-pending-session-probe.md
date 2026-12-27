---
id: 99
title: "Probe verifica pending-session: decisione di test"
status: parked
type: internal
skill: []
proposes_skill: []
target_file: []
siblings_checked: "checked — probe temporaneo di verifica, nessuna skill coinvolta; rimosso subito dopo il test"
area: "verifica pend-session --open"
date: 2026-12-27
session_context: "verifica end-to-end sessione visibile per decisioni parked"
parked_until: "risposta di test (sì/no) — osservazione temporanea da rimuovere"
resolved:
resolution:
reference:
commands_verified:
next_actor:
use_evidence:
escalated:
---

**Issue:** Probe temporaneo per verificare che `pending-session --open` apra una sessione OpenCode visibile con titolo esplicito.

**Suggested improvement:** Nessuna; da rimuovere dopo il test.

**Principle:** Una sessione visibile per le decisioni parked deve comparire nella lista sessioni senza `--archived`.
