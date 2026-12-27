---
id: 29
title: "Review schedulata: un run fallito lascia last-review-date vecchio e nessun allarme"
status: actioned
type: internal
skill: []
proposes_skill: []
target_file: ["~/.agents/tools/weekly-skill-review"]
siblings_checked: "none — no skill family applies (finding on an operational wrapper, not a skill)"
area: "esito del run schedulato e marker di completamento"
date: 2026-12-21
session_context: "analisi del sistema di autoapprendimento di Hermes confrontato con task-observer"
parked_until:
resolved: 2026-12-21
resolution: "Fix applicato: weekly-skill-review scrive il marker weekly-skill-review.failure.json con ts/rc/reason/model/cause, nessun retry automatico; task-observer-activation.ts mostra il fallimento nel contesto; suite 89 test verdi in 3,791 s. target_file ~/.agents/tools/weekly-skill-review: applied."
reference:
commands_verified: "run: tail -30 ~/.local/state/weekly-skill-review.log -> 2026-12-21 12:19:07 completata rc=1, provider.go-limit GoUsageLimitError (reset 4d 1h); run: cat skill-observations/last-review-date.txt -> 2026-12-14; run: cat skill-observations/review-started.txt -> completed 2026-12-14; run: systemctl --user list-timers -> weekly-skill-review.timer last fire 2026-12-21 09:28:17, next 2026-12-28"
next_actor:
use_evidence:
escalated:
---

**Issue:** il 2026-12-21 il timer `weekly-skill-review.timer` ha fireso alle 09:28:17 e il run è terminato rc=1 alle 12:19:07 per `provider.go-limit` (GoUsageLimitError, reset tra 4d 1h). `last-review-date.txt` resta fermo al 2026-12-14 (7 giorni) e `review-started.txt` dice `completed 2026-12-14`: il wrapper scrive la riga `completata rc=1` nel log di stato ma non c'è marker di tentativo fallito né allarme.

**Suggested improvement:** nel wrapper, su `rc != 0`, scrivere `last-review-attempt.txt` con data, esito e causa, distinguendo "quota" dalla parola `usage limit` nell'output; portare l'età dell'ultima review nel contesto di sessione tramite il plugin `task-observer-activation.ts`, senza retry automatico.

**Principle:** un loop di autoapprendimento schedulato deve segnalare il proprio fallimento con la stessa evidenza con cui segnala il successo, altrimenti il sistema continua a ritenersi aggiornato su una review che non è mai avvenuta.
