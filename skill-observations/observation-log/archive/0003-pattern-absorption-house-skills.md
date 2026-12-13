---
id: 3
title: "House skills absorb the generic patterns behind two rejected third-party skills: brand application and Strunk craft rules"
status: actioned
type: internal
skill: [ui, humanize-skills]
proposes_skill: []
target_file: []
siblings_checked: "visual-art family (skill-observations/skill-families.md): per il brand gli altri membri (diagram-design, diagrams, drawio, mermaid, visuals, canvas-design) esclusi (il brand di casa viaggia via token DTCG di ui-kit, non via profilo diagramma: verificato in ui-kit/README.md e tokens/tokens.css); humanize-skills: nessuna famiglia (unica skill di scrittura installata); brand-guidelines e write-concisely valutate e rifiutate come skill (contenuto Anthropic-specifico, Strunk EN-specifico)"
area: "brandizzazione di artifact non-HTML (deck, HTML, poster); layer di mestiere della prosa in humanize"
date: 2026-12-11
session_context: "Confronto su richiesta utente dopo l'analisi delle 7 skill candidate: brand-guidelines vs ui-kit e write-concisely vs humanize-skills; entrambi i pattern generici assorbiti nelle skill di casa su ordine esplicito"
parked_until:
resolved: 2026-12-11
resolution: "ui: applied (blocco il brand viaggia in SKILL.md sezione 2); humanize-skills: applied (references/concision.md nuovo, puntatore in Reference index, marcatore adattamento esteso)"
reference: "/home/frankel/.agents/skills/ui/SKILL.md (sezione 2, blocco 'il brand viaggia') e /home/frankel/.agents/skills/humanize-skills/references/concision.md"
commands_verified: "run: grep -in per active voice/needless/concise/concrete/parallel su humanize references/core-rules.md → 2 regole Strunk gia coperte (5.1 filler, 2.1 negative parallelism), 0 hit per active voice (2026-12-11); run: audit riferimenti post-edit su ui e humanize-skills (il comando seguente) → nessun file referenziato mancante"
next_actor:
use_evidence:
escalated:
---

**Issue:** due skill di terze parti rifiutate portavano pero' pattern generici
validi: brand-guidelines dimostra l'applicazione di un brand a un artifact
(che pero' Anthropic-specifica: palette #d97757 e codice python-pptx), e
write-concisely porta le regole di composizione di Strunk (che pero' e'
EN-specifico nelle regole d'uso e nel glossario, mentre la casa scrive in
italiano). Il pattern del brand non aveva una via per i deck/HTML/poster (ui-kit
fermava ai tool interni), e humanize non copriva il mestiere della prosa
(voce attiva, forma positiva, concretezza: grep su core-rules.md, 0 hit per
active voice).

**Suggested improvement:** (attuato) ui assorbe la mappatura del brand per
artifact non-HTML (token DTCG → deck_style / :root CSS / palette poster, un
solo brand per artifact, rebuild dalla sorgente mai ritocco); humanize assorbe
le 5 regole Strunk portatili come layer on-demand bilingue (references/
concision.md, it+en) con il marcatore di adattamento esteso per il reapply
post-update. Le regole d'uso EN e il glossario restano escluse: quel territorio
e' dei file lingua.

**Principle:** when a rejected third-party skill carries a generic pattern
with vendor-specific content, port the pattern into the house-owned skill that
owns the territory — with a provenance marker if that skill tracks upstream —
rather than installing the vendor's version alongside it.
