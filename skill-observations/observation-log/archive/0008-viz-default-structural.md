---
id: 8
title: "Codebase visualization becomes the structural default: AGENTS.md rule + codebase-map plugin, generation consented, use and incremental update automatic"
status: actioned
type: internal
skill: [floorplan, understand, archify]
proposes_skill: []
target_file: ["~/.config/opencode/AGENTS.md", "~/.config/opencode/plugins/codebase-map.ts"]
siblings_checked: "code-comprehension family (skill-observations/skill-families.md): tutti i membri inclusi (archify, floorplan, understand) — il default li copre insieme; satelliti understand-* esclusi (derivano da understand); artifact-response family esclusa (il default riguarda la comprensione della codebase, non il canale di risposta)"
area: "default comportamentale: mappa della codebase come base delle risposte architetturali"
date: 2026-12-11
session_context: "Richiesta utente: rendere la visualizzazione della codebase con floorplan/understand/archify il default e quasi automatico"
parked_until:
resolved: 2026-12-11
resolution: "floorplan: applied (default via sezione AGENTS.md + iniezione plugin); understand: applied (stesso default, offerta una volta per sessione); archify: applied (resta il renderizzatore al punto 3 della regola); plugin codebase-map.ts in chezmoi, attivo al prossimo service restart"
reference: "~/.config/opencode/AGENTS.md (sezione Visualizzazione codebase come default) e ~/.config/opencode/plugins/codebase-map.ts (pattern del plugin task-observer-activation)"
commands_verified: "run: chezmoi apply → sezione in AGENTS.md renderizzata (grep 1) e plugin 3626 B in ~/.config/opencode/plugins/; run: find sync-conflict su sorgente → nessuno, Syncthing pausato su entrambe le macchine durante le modifiche e ripreso dopo; NOT RUN: l'iniezione del plugin — carica al prossimo opencode service restart, verificabile in sessione nuova"
next_actor:
use_evidence:
escalated:
---

**Issue:** la riga L1 "Mappa del codice" (mem:70dabbca8f6c9aeb) instrada le
richieste di visualizzazione, ma resta passiva: se l'utente non chiede la
mappa, il progetto resta non mappato e ogni domanda architetturale riparte
dalla lettura a mano dei file. "Default" richiede che lo stato (mappa
presente/assente) arrivi in contesto senza che qualcuno lo chieda.

**Suggested improvement:** (attuato) tre layer: (1) sezione "Visualizzazione
codebase come default" in AGENTS.md globale — mappa presente → base di ogni
risposta architetturale + update incrementale proposto dopo i cambi
significativi; assente in progetto con codice → offerta una volta per
sessione, generazione solo su consenso (prima run: minuti e token);
(2) plugin codebase-map.ts che inietta lo stato a ogni prompt (riga
persistente se la mappa c'è, offerta una sola volta per sessionID se non c'è,
nulla senza codice); (3) la famiglia code-comprehension registra il default
come regola condivisa. "Quasi automatico" con il confine onesto: uso e
update automatici, generazione sempre consenziente.

**Principle:** making an optional capability the default is a state
injection, not a louder instruction: the layer that knows whether the
artifact exists must put that fact into context on its own, and the
expensive first build stays behind a consent that the cheap reuse and
incremental update do not need.
