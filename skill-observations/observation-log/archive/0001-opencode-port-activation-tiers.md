---
id: 1
title: "DECIDED: OpenCode port: auto-loaded plugin + AGENTS.md block are the activation tiers; all adaptation lives outside the npx-managed payload"
status: actioned
type: open-source
skill: [task-observer]
proposes_skill: []
target_file: []
siblings_checked: "skill-management set (no registry yet): skill-doctor — excluded (skill-doctor/SKILL.md, sezioni Comando e Limiti: report CLI on-demand sul database delle sessioni, nessun layer di attivazione always-on da portare)"
area: "references/environments.md — activation tiers and environment mappings for non-Claude hosts"
date: 2026-12-11
session_context: "Prima installazione e adattamento OpenCode di task-observer v3.14.0 (install session); backfill pass su 28 skill installate"
parked_until:
resolved: 2026-12-11
resolution: "task-observer: excluded — upstream declinato dall'utente (decisione 2026-12-11 registrata nell'entry); trasporto locale completato e verificato in questa run: L2 mem:5699383f42d5cb5e + riga L1 in MEMORY.md + plugin task-observer-activation.ts attivo (context key iniettata in questa sessione); nessun edit al payload npx (weekly review)"
reference: "/home/frankel/.config/opencode/plugins/task-observer-activation.ts e /home/frankel/.config/opencode/AGENTS.md (sezione task-observer activation)"
commands_verified: "run: grep per adversarial, loopguard, rtk, openspec-context in ~/.config/opencode/opencode.json → nessuna corrispondenza (exit 1), i 4 plugin .ts locali girano senza registrazione (verifica empirica su questa installazione, non sui docs); NOT RUN: l'iniezione del plugin nuovo — richiede opencode service restart, che chiuderebbe la sessione che scrive questa entry"
next_actor: "review"
use_evidence:
escalated:
---

**Issue:** task-observer's activation and environment guidance is written for
Claude hosts: CLAUDE.md instruction blocks, SessionStart hooks returning
`hookSpecificOutput.additionalContext`, `~/.claude` roots. Ported to OpenCode
none of that maps directly, and the bundle's only OpenCode note
(references/environments.md, "Other agent tools that read the same skills
folder") covers the inverse case — OpenCode reading a user-level CLAUDE.md
when `~/.config/opencode/AGENTS.md` is absent — not a dedicated OpenCode
setup. The mapping that works on this host:

1. The always-loaded instruction file is the global
   `~/.config/opencode/AGENTS.md` (chezmoi-managed, injected into every
   session regardless of folder): the tier-2/3 activation block lives there.
2. The enforced tier-4 layer is a plugin auto-loaded from
   `~/.config/opencode/plugins/*.ts` with no registration entry in
   `opencode.json` — four local plugins already run this way (grep for
   their names in the config returns nothing). The injection API is
   `ctx.session.hook("prompt")` plus `ctx.session.instructions.entry.put`,
   which refreshes a context block at each step boundary without appending a
   turn (no synthetic-loop risk, the failure mode the reference itself
   warns about).
3. The payload folder is owned by the npx `skills` CLI (lock in
   `~/.agents/.skill-lock.json`): `npx skills update task-observer` rewrites
   it, so every local adaptation — block, plugin, workspace — must live
   outside the bundle.

**Suggested improvement:** add an OpenCode row to the environment mappings
in references/environments.md: instruction file = the global AGENTS.md;
session-start hook equivalent = an auto-loaded plugin using
`session.instructions.entry.put`, with paths computed via `homedir()` so one
file serves Linux and macOS; payload manager = the npx skills CLI, with the
explicit warning that host adaptation lives outside the installed folder. An
upstream feedback report can carry this.

**Principle:** when porting an ambient skill to a new host, map the
activation tiers onto whatever that host already auto-loads and injects
without a user action — that is the enforced tier — and keep every local
adaptation out of any payload an external installer rewrites.

- 2026-12-11 decision: l'utente ha declinato il report upstream per la repo
  rebelytics; l'entry resta aperta e la prossima review locale decide cosa
  farne (next_actor: review).
