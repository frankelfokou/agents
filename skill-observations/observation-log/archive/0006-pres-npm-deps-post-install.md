---
id: 6
title: "presentation-skill: the skills.sh install route copies files but not the Node renderer dependencies — build fails until npm install runs in the skill folder"
status: actioned
type: open-source
skill: [presentation-skill]
proposes_skill: []
target_file: []
siblings_checked: "artifact-response family (skill-observations/skill-families.md): gli altri membri esclusi (ui, dashboards, frontend-slides, canvas-design, diagram-design, archify, web-artifacts-bundle verificato a parte in 0005): nessuno ha dipendenze Node a runtime nel payload; il difetto e' specifico della pipeline di rendering di questa skill)"
area: "scripts/build_deck_pptxgenjs.js — dipendenze del renderer Node post-installazione"
date: 2026-12-11
session_context: "Batteria di test end-to-end su richiesta utente: finalize di un deck di prova subito dopo l'installazione npx"
parked_until:
resolved: 2026-12-11
resolution: "presentation-skill: excluded — payload npx; regola operativa già presente in L1+L2 (mem:31854de940e901dc, npm install dopo install/update); dipendenze Node verificate presenti su ENTRAMBE le macchine in questa run (Linux; Mac via ssh — node_modules/pptxgenjs e jszip presenti, installati dalla stessa sessione interattiva odierna prima della chiusura, checkpoint 23:04 npm-install-Mac-29-packages-verificato; probe indipendente di questa run conferma); upstream sotto soglia di ricorrenza, 1 sessione osservata (guard #3) (weekly review)"
reference: "/tmp/opencode/deck-qa (ricevuta con build rc 2) e /tmp/opencode/deck-qa2 (post-fix, 3/3 stadi accettati)"
commands_verified: "run: present.py finalize → stadio build rc 2, Error: missing dependency pptxgenjs or jszip. Run the repository setup before building; run: npm install --no-audit --no-fund → 34 packages in 3s; run: finalize → build rc 0 e deck 36 KB; run: git status in ~/.agents → node_modules non tracciato (gitignore della skill)"
next_actor: "review"
use_evidence:
escalated:
---

**Issue:** la via di installazione skills.sh (`npx skills add ...`) copia il
payload senza eseguire `npm install`: il renderer Node
(`build_deck_pptxgenjs.js`) fallisce al primo uso con "missing dependency
pptxgenjs or jszip. Run the repository setup before building" — rc 2 allo
stadio build. I README documentano `npm install` solo nella via di
installazione manuale (git clone), non in quella skills.sh che la maggior
parte degli utenti segue.

**Suggested improvement:** a monte: la skill dovrebbe bootstrappare le
dipendenze Node al primo uso (il doctor gia' esiste come punto di aggancio),
o documentare il passo nella via skills.sh. In casa: regola operativa —
dopo ogni `npx skills update presentation-skill -g -y` eseguire
`npm install` nella cartella della skill (node_modules e' coperto dal
.gitignore spedito, git-sync resta pulito; regola registrata anche in
memoria L2).

**Principle:** an installer-managed skill whose runtime needs unshipped
dependencies must state its bootstrap step on the install route most users
actually take — the copy-only route fails at first use otherwise.
