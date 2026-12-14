---
id: 12
title: "math-pdf-to-md: build artefact __pycache__ nella tree falla il validatore (classe di 0011, due istanze su 19)"
status: parked
type: internal
skill: [math-pdf-to-md]
proposes_skill: []
target_file: []
siblings_checked: "nessuna famiglia dichiarata per math-pdf-to-md (skill-families.md); sweep del validatore su tutte le 19 skill di casa in questa run — __pycache__ presente solo in dashboards (osservazione 0011) e qui; classe clusterizzata con 0011, una sola decisione"
area: "pulizia della tree della skill — artefatti build vs contenuto"
date: 2026-12-11
session_context: "Review schedulata (scheduled-autonomous): validatore eseguito sull'intera live set di casa (19 skill), non solo sulle 4 della run interattiva precedente"
parked_until: "the user answers (sì/no): ripulire gli __pycache__ della classe artefatti build — dashboards e math-pdf-to-md (tree Linux, non verificabile da Mac) + docx e xlsx (tree Mac, trovati in questa run)? raccomandato sì — cache rigenerabile, nessun contenuto toccato"
resolved:
resolution:
reference: "skill-observations/reviews/2026-12-11/REVIEW.md (sezione Log integrity); validatore rc 1 su scripts/__pycache__/figures.cpython-315.pyc"
commands_verified: "run: python3 validate-skill-bundle.py ~/.agents/skills/math-pdf-to-md -> FAIL rc 1 (build artefact scripts/__pycache__/figures.cpython-315.pyc); stessa run — 16/19 skill di casa OK, dashboards FAIL (0011), diagrams FAIL (citazione, staged in questa run)"
next_actor: "review"
use_evidence:
escalated: "- 2026-12-11 scelta binaria (cluster con 0011) — ripulire i __pycache__ da dashboards e math-pdf-to-md? raccomandato sì — cache rigenerabile, nessun contenuto toccato, il validatore ripasserebbe; - 2026-12-14 (review schedulata, Mac) nessuna risposta: parked (fase 3 della regola escalation); classe __pycache__ allargata in questa run: docx e xlsx FAIL al validatore su tree Mac (cpython-314); raccomandato resta sì"
---

**Issue:** validate-skill-bundle.py su `~/.agents/skills/math-pdf-to-md` (skill di
casa, categoria a) falla per un artefatto build nella tree:
`scripts/__pycache__/` con `figures.cpython-315.pyc`. Stesso meccanismo già
registrato per dashboards nell'osservazione 0011; la classe conta ora due
istanze su 19 skill di casa, trovate solo perché questa run ha validato
l'intera live set.

**Suggested improvement:** rimuovere la sola directory `__pycache__` (cache
rigenerabile, nessun contenuto toccato) e verificare che il validatore passi —
decisione clusterizzata con 0011, una sola scelta binaria per la classe. Per il
futuro: eseguire gli script Python delle skill di casa con `-B` (o
`PYTHONPYCACHEPREFIX` fuori dalla tree) così la cache non atterra mai nel
contenuto.

**Principle:** a generated artefact inside a content tree fails the very gate
that exists to keep content clean — regenerable caches must land outside the
reviewed tree, and a repeated gate failure of the same class is one decision
for the cluster, never two.
