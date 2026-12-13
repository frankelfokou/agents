---
id: 10
title: "Cross-machine test battery surfaced a two-day silent sync stall: gitleaks false positives on npx skill payloads blocked all commits; Mac stranded on a conflict branch"
status: actioned
type: internal
skill: [presentation-skill, task-observer]
proposes_skill: []
target_file: ["~/.agents/.gitleaksignore", "~/.local/state/git-sync-rs.log"]
siblings_checked: "artifact-response + code-comprehension families: tutti i membri esclusi (il difetto non riguarda le skill ma il loro trasporto nel repo: i payload con chiavi di esempio innescano l'hook dei segreti di casa); valutati anche i 192 finding uno per uno: 191 in presentation-skill/decks (hash di oggetti dei deck di showcase), 1 in task-observer/scripts (pattern regex del validatore) — nessun segreto reale"
area: "interazione payload skill npx <-> hook gitleaks del repo ~/.agents"
date: 2026-12-11
session_context: "Batteria di test cross-macchina su richiesta utente: la verifica Mac ha mostrato la memoria ferma a ieri, portando allo stallo della sync"
parked_until:
resolved: 2026-12-11
resolution: "presentation-skill: applied (192 fingerprint verificati falsi-positivi e ignorati, payload intonso); task-observer: applied (1 fingerprint ignorato); il resto dell'attuazione sta in .gitleaksignore + merge d7a320d + trappole L1 mem:272d5d6be4e288e9 e mem:8bf877a992aaf82a"
reference: "~/.agents/.gitleaksignore (192 fingerprint) e le due trappole promosse in L1 (mem:272d5d6be4e288e9, mem:8bf877a992aaf82a)"
commands_verified: "run: gitleaks protect --staged --report-format json → 192 finding, tutti generic-api-key, 191 presentation-skill/decks + 1 task-observer; run: sed -n sulla riga 361 del manifest → chiave hash di un oggetto del deck, falso positivo confermato; run: dopo .gitleaksignore → commit 6a9c6bb (1705 file, l'intera giornata) e push; run: merge origin/main nel branch di conflitto Mac → 4 conflitti risolti, commit d7a320d, push, main ff; run: log Linux mostra ac57035 auto: macbook-frankel → ciclo bidirezionale ripristinato"
next_actor:
use_evidence:
escalated:
---

**Issue:** il test Mac ha scoperto che git-sync-rs era fermo da mezzanotte su
Linux e da due giorni su Mac (branch di conflitto mai abbandonato): la
memoria L1 del Mac non aveva nessuna riga di oggi e il workspace non era mai
arrivato. Causa radice su entrambe: l'hook pre-commit gitleaks segnala le
chiavi di esempio nei payload skill (generic-api-key) e rifiuta ogni commit;
il log della sync lo diceva chiaramente ma nulla lo notificava.

**Suggested improvement:** (attuato) .gitleaksignore con i 192 fingerprint
verificati falsi-positivi (viaggia nel repo); merge esplicito di origin/main
nel branch di conflitto Mac con risoluzione puntuale (lock→sovrainsiete,
payload→più recente, union per MEMORY.md, mirror per-host puliti per design,
symlink s-tracciato); main ff e push; due trappole promosse in L1 con il
sintomo (auto-commit che non appaiono) e il protocollo di ripristino.

**Principle:** a secret-scanning hook that must never be bypassed will
false-positive on third-party payloads that ship example keys — the
allowlist is per-fingerprint and reviewed, and the failure mode it produces
(a silently stalled sync) must itself be a monitored symptom, because the
hook working correctly and the sync being dead look identical from outside.
