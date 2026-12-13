---
id: 5
title: "web-artifacts-builder scaffold fails its own bundler: index.html references /favicon.svg, which Parcel resolves at project root"
status: actioned
type: open-source
skill: [web-artifacts-builder]
proposes_skill: []
target_file: []
siblings_checked: "artifact-response family (skill-observations/skill-families.md): gli altri membri esclusi (ui/dashboards/frontend-slides/canvas-design/archify/diagram-design producono artifact senza scaffold bundler; il difetto è specifico della pipeline init+bundle di questa skill)"
area: "scripts/init-artifact.sh + scripts/bundle-artifact.sh — scaffold e bundling al primo avvio"
date: 2026-12-11
session_context: "Batteria di test end-to-end su richiesta utente: scaffold e bundle di un progetto React+shadcn di prova"
parked_until:
resolved: 2026-12-11
resolution: "web-artifacts-builder: excluded — payload npx riscritto da npx skills update, l'edit locale non sopravvive; workaround operativo trasportato in memoria globale L2 mem:0b1ee5c4d20b2e02 (favicon/Parcel, da eseguire prima del primo bundle-artifact.sh); fix a monte differito upstream alla soglia di ricorrenza, guard #3, 1 sessione finora (weekly review)"
reference: "/tmp/opencode/wa-test (progetto di prova) e /tmp/opencode/wa-test/bundle.html (268 KB, prodotto dopo il workaround)"
commands_verified: "run: init-artifact.sh wa-test → progetto completo (components.json, node_modules, pnpm-lock); run: bundle-artifact.sh → exit 2, @parcel/resolver-default Cannot load file './favicon.svg' in './' con public/favicon.svg presente su disco; run: sed per rimuovere il riferimento + bundle-artifact.sh → bundle.html 268 KB"
next_actor: "review"
use_evidence:
escalated:
---

**Issue:** `init-artifact.sh` genera un progetto il cui `index.html` contiene
`<link rel="icon" href="/favicon.svg">`. In dev Vite serve `public/` alla
root e il riferimento funziona; ma `bundle-artifact.sh` usa Parcel, che
risolve il path assoluto alla root del progetto, dove `favicon.svg` non
esiste (sta in `public/`). Risultato: un progetto appena scaffoldato fallisce
il proprio bundler al primo `bundle-artifact.sh` con
`@parcel/resolver-default: Cannot load file './favicon.svg'` — verificato su
installazione pulita, con `public/favicon.svg` presente su disco.

**Suggested improvement:** a monte: `init-artifact.sh` deve produrre uno
scaffold che passa il proprio bundler al primo avvio (favicon copiato alla
root, o riferimento risolvibile da Parcel). In locale, il workaround per uso:
`sed -i '/favicon.svg/d' index.html` (o `cp public/favicon.svg .`) prima del
primo bundle. Candidato a report upstream alla review.

**Principle:** a scaffold must pass its own bundler on first run — the happy
path of a generator is a test, not an afterthought.
