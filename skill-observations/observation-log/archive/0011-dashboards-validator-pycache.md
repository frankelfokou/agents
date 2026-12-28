---
id: 11
title: "dashboards: build artefact __pycache__ nella tree della skill falla il gate del validatore"
status: actioned
type: internal
skill: [dashboards]
proposes_skill: []
target_file: []
siblings_checked: "skill di casa verificate nella stessa run di review 2026-12-11: visuals, ui, skill-doctor passano il validatore; il difetto e specifico della tree di dashboards (artefatto build committato), nessun altro membro da propagare"
area: "pulizia della tree della skill — artefatti build vs contenuto"
date: 2026-12-11
session_context: "Prima review completa delle osservazioni (fallback interattiva 2026-12-11): validatore eseguito sulle skill di casa"
parked_until:
resolved: 2026-12-27
resolution: "dashboards: applied — rimossi i .pyc in dashboards/tiers/t3-streamlit/__pycache__ e installata prevenzione strutturale via run_onchange_after_no-pycache.sh.tmpl (no_pycache.pth nella user-site, sys.dont_write_bytecode=True), verificata su Linux 3.15 e Mac 3.14"
reference: "skill-observations/reviews/2026-12-11/decision-list.md (sezione D4)"
commands_verified: "run: python3 ~/.agents/skills/task-observer/scripts/validate-skill-bundle.py ~/.agents/skills/dashboards -> FAIL (build artefact tiers/t3-streamlit/__pycache__/wb.cpython-315.pyc); run: stesso comando su visuals, ui, skill-doctor -> OK (stessa run)"
next_actor: "review"
use_evidence:
escalated: "- 2026-12-11 pulizia dell'artefatto (rm della sola __pycache__, rigenerabile, nessun contenuto toccato) chiesta in review e non selezionata nell'approvazione selettiva; riproporre come scelta binaria alla prossima review; - 2026-12-11 (review schedulata) scelta binaria riproposta e allargata alla classe — ripulire i __pycache__ da dashboards e math-pdf-to-md (osservazione 0012)? raccomandato sì — cache rigenerabile, nessun contenuto toccato, il validatore ripasserebbe; - 2026-12-14 (review schedulata, Mac) nessuna risposta: parked (fase 3 della regola escalation); classe __pycache__ allargata in questa run: docx e xlsx FAIL al validatore su tree Mac (cpython-314); raccomandato resta sì"
---

**Issue:** validate-skill-bundle.py su `~/.agents/skills/dashboards` (skill di casa,
categoria a) falla per un artefatto build nella tree: `tiers/t3-streamlit/__pycache__/`
con `wb.cpython-315.pyc`. La cache Python non è contenuto, si rigenera a ogni esecuzione
degli script della skill, e il gate esiste proprio per tenere la tree pulita.

**Suggested improvement:** rimuovere la directory `__pycache__` (nessun contenuto
toccato) e verificare che il validatore passi; per il futuro, puntare
`PYTHONPYCACHEPREFIX` (o eseguire con `-B`) negli script della skill, così la cache
non atterra mai nella tree.

**Principle:** a generated artefact inside a content tree fails the very gate that
exists to keep content clean — the cache must land outside the reviewed tree, and a
gate failure is the review's signal to clean, never noise to suppress.
