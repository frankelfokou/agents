---
id: 16
title: "presentation-skill: __pycache__ nella tree — terza istanza della classe 0011/0012 (5 pyc)"
status: actioned
type: internal
skill: [presentation-skill]
proposes_skill: []
target_file: []
siblings_checked: "classe __pycache__ gia clusterizzata: 0011 dashboards (cat. a), 0012 math-pdf-to-md (cat. a) — una sola decisione per la classe; presentation-skill cat. (b) npx-managed (in .skill-lock.json): la tree la riscrive npx a ogni update, pulizia locale sicura ma effimera, regola -B durevole via upstream — nessun altro membro della classe"
area: "pulizia della tree della skill — artefatti build vs contenuto"
date: 2026-12-14
session_context: "Review schedulata 2026-12-14 (scheduled-autonomous): validatore su tutta la live set, sweep superset oltre le sole category-a"
parked_until:
resolved: 2026-12-27
resolution: "presentation-skill: applied — rimossi i 18 .pyc in presentation-skill/scripts/__pycache__ e installata prevenzione strutturale via no_pycache.pth nella user-site, verificata su entrambe le macchine"
reference: "skill-observations/reviews/2026-12-14/REVIEW.md (Log integrity: validatore presentation-skill FAIL)"
commands_verified: "run: python3 -B ~/.agents/skills/task-observer/scripts/validate-skill-bundle.py ~/.agents/skills/presentation-skill -> FAIL rc 1, 5 build artefact in scripts/__pycache__ (visual_review_receipt, visual_review, design_tokens, source_fidelity, render_cache — .cpython-315.pyc), run 2026-12-14"
next_actor: "review"
use_evidence:
escalated:
---

**Issue:** validate-skill-bundle.py su `~/.agents/skills/presentation-skill`
(categoria (b), npx-managed) falla per 5 artefatti build in
`scripts/__pycache__/`: visual_review_receipt, visual_review, design_tokens,
source_fidelity, render_cache — tutti `.cpython-315.pyc`. Stessa classe di
0011 (dashboards) e 0012 (math-pdf-to-md): la classe conta ora tre skill;
questa è l'unica istanza su un albero che npx riscrive a ogni update.

**Suggested improvement:** pulizia locale della sola `__pycache__` (cache
rigenerabile, nessun contenuto toccato) — decisione clusterizzata con
0011/0012, una sola scelta binaria per la classe. La regola duratura
(eseguire gli script delle skill con `-B` o `PYTHONPYCACHEPREFIX` fuori
tree) per una skill (b) vive upstream: route report upstream quando la
soglia di ricorrenza (guard #3) sarà raggiunta.

**Principle:** a generated artefact inside a content tree fails the very gate
that exists to keep content clean — regenerable caches must land outside the
reviewed tree; su un albero foreign-maintained la pulizia locale è sicura ma
effimera, e la regola durevole appartiene a chi mantiene l'albero.
