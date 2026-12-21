---
id: 23
title: "Plugin id con 'tag/' nel route fa crashare WorkContextService (No tag <id>)"
status: actioned
type: open-source
skill: [superproductivity]
proposes_skill: []
target_file: []
siblings_checked: "nessuna famiglia in skill-families.md: superproductivity senza sibling"
area: "creazione plugin / scelta dell'id e route /plugins/<id>/index"
date: 2026-12-19
session_context: "creazione plugin Super Productivity configurabile; app v20.4.0"
parked_until: ""
resolved: 2026-12-21
resolution: "superproductivity: applied, staged at skill-updates/2026-12-21/superproductivity (interactive review 2026-12-21); not installed"
reference: ""
commands_verified: "route /plugins/sp-lavoro-autotag/index in app v20.4.0 → pagina errore 'No tag sp-lavoro-autotag' in selectTagFeatureState (work-context.service.ts: regex /tag\\/.+/); route dashboard con id sp-dashboard → nessun errore; con id sp-lavoro-auto-tags → route senza 'tag/' e nessun crash"
next_actor: ""
use_evidence: ""
escalated: ""
---

**Issue:** In v20.4.0 il route della vista plugin è `/plugins/<id>/index`; `WorkContextService` tratta qualsiasi URL che contiene `tag/` come contesto tag e imposta l'active context a `split('/')[2]`. Un plugin il cui id finisce in `tag` (es. `sp-lavoro-autotag` → `...autotag/index`) fa quindi crashare l'app con `No tag sp-lavoro-autotag` aprendo la sua vista.

**Suggested improvement:** Documentare tra le trappole di creazione plugin di scegliere un id che non produca la sequenza `tag/` in `id + '/index'` (es. evitare id che terminano in `tag`), e verificare nel test del manifest. Utile anche segnalare l'upstream regex non ancorata in `WorkContextService` (`urlAfterRedirects.match(/tag\/.+/)`).

**Principle:** Un identificatore di plugin finisce in un URL che altri moduli dell'app interpretano con pattern testuali non ancorati: scegliere l'id verificando il path risultante contro i matcher di routing esistenti.
