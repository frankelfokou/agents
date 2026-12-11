# Cross-Cutting Principles

Principles that apply to all skills. Read as a mandatory checklist during
any skill creation or regeneration.

---

## Active Principles

### 1. Skills with rules must include a pre-flight verification step
**Added:** 2026-12-11
**Applies to:** all skills with explicit rules or requirements
**Requirement:** Include a verification step where the agent re-reads the skill's rules and checks its output against them before delivery. Rules that are not enforced are suggestions.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#3). Fits: visuals/SKILL.md §lint — `mmdcheck` (lint+render+contrasto) verifica ogni consegna prima che parta; AGENTS.md globale: nessuna modifica è conclusa con test rossi o assenti.

### 2. Open-source skills must use tool-agnostic language, with concrete examples first
**Added:** 2026-12-11
**Applies to:** all open-source skills
**Requirement:** Reference capabilities (browser access, file system access, web search, a scheduler) rather than hard-coding a dependency on one product. Skills are read by agents, not humans, and an agent pattern-matches against concrete tool names in its toolset — so name the concrete tool for the primary environment as an example, then give the generic fallback: "In [environment], use `[tool]`. Elsewhere, use the available equivalent." Generic-first phrasing optimises for human readability at the cost of machine actionability.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#5). Fits: dashboards/SKILL.md 73-82 — le divergenze macOS/Linux (`stat -c` vs `wc -c`, `EPOCHREALTIME` vs `python3`) sono già documentate per comando: il pattern esiste, qui diventa regola per ogni skill nuova.

### 3. Subagents must have complete inputs and verified outputs
**Added:** 2026-12-11
**Applies to:** all skills that delegate content generation to subagents
**Requirement:** Use subagents for speed, but never let them guess at data values. Safe delegations: validation, formatting checks, cross-reference checks — anything where every required input can be passed in the brief. Unsafe unless guarded: anything requiring live data. For data-bearing tasks, the parent gathers the raw data first and passes it complete; a subagent lacking a value writes a `[VERIFY: value not confirmed]` placeholder rather than a plausible invention. After the return, the parent verifies every concrete value against the source. Two sub-rules: **(visualisation)** when delegating a chart or table, pass the exact data in final display order — pre-filtered, pre-sorted — never a broader set the subagent must rank, and spot-check content accuracy against the source, not just layout; **(characterisation)** value-checking does not fire on output stated as a *judgement* — a reported conflict, defect, risk or readiness verdict has no unit to check — so any subagent claim that will reach the user as a finding must be spot-checked by the parent at whatever granularity makes it falsifiable (one grep is usually enough). Require subagents to return locatable evidence (file, line, matched string) with every claim; a claim without evidence is a claim to verify, not to relay. A wrong value fails loudly when something computes with it; a wrong characterisation is consumed by being agreed with, and agreement leaves no trace.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#7). Fits: istruzioni builder in uso — "un subagent parte a contesto vuoto: ripeti nel prompt i vincoli" e "dopo una delega verifica di persona il risultato".

### 4. Small actionable sets are presented inline AND saved to file
**Added:** 2026-12-11
**Applies to:** all skills that produce deliverable results
**Requirement:** When the result is a small set of actionable items (roughly 25 or fewer links, tasks, or similar), present it inline in the conversation AND save it to a file — the file is the persistent record, the inline list serves the immediate workflow. For larger sets the file is primary and a summary is shown inline. Do not force the user to open a file for something they will consume right now.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#10). Fits: la memoria L1/L2 già funziona così — "ogni voce su UNA riga breve: il dettaglio sta nella L2".

### 5. Skills require pruning, not just growth
**Added:** 2026-12-11
**Applies to:** all skills
**Requirement:** During every review, look for content to remove with the same deliberateness as content to add: rules from a single observation that never recurred, sections never consulted, elaborate workflows users consistently shortcut, complexity added "just in case" that never triggers. A skill that only grows eventually becomes too heavy to be useful.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#11). Fits: skill-doctor esiste esattamente per questo — pesa byte annunciati per step e chiamate reali per trovare skill costose o mai usate.

### 6. Browser automation is a costly last resort
**Added:** 2026-12-11
**Applies to:** all skills that use or recommend browser automation
**Requirement:** Browser tool payloads compound as a conversation grows. Any skill that uses them must document the cost, offer non-browser alternatives where they exist, position the non-browser path as the default when equally effective, and include a checkpoint for sessions that exceed a small number of browser calls. Escalate strictly: fetch or search tools first, the browser only after those have failed on a specific source, and where the browser is needed but unavailable, wait for the user rather than skipping, aborting, or inventing an alternative.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#18). Fits: AGENTS.md §"Estrazione web" — la scala curl → crwl → browser in-app con "se nessuna via funziona, dillo" è già la regola di casa.

### 7. Skills recommending API access must note network-sandbox implications
**Added:** 2026-12-11
**Applies to:** all skills that recommend direct access to a third-party API
**Requirement:** Note that users in sandboxed environments (desktop agents, corporate proxies) may need to allowlist the API's domain in their network settings and restart the application before the call succeeds, and name the domain(s) where known. Otherwise the user discovers the blocker through failed requests mid-workflow.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#19). Fits: trappola context7 in memoria — stato MCP per-directory congelato dopo un blackout DNS, scoperto mid-workflow, si sblocca solo con restart: il blocco che il principio vuole prevenire è già successo.

### 8. Skills contain only behaviour-changing content
**Added:** 2026-12-11
**Applies to:** all skills, open-source and internal
**Requirement:** Keep only content that changes the agent's behaviour at execution time. Changelogs, version notes, history sections, credits, self-narrating prose, and maintainer-facing context belong in a supporting document, in commit history, or in a README — not in the skill. The test: would removing this line change how the agent behaves? This does NOT cut examples, anti-patterns, or worked scenarios — those are load-bearing for rule adherence, because bare rules get violated more reliably than rules with context. Every non-load-bearing line is token cost paid on every load with no behavioural payoff.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#20). Fits: skill-doctor misura il costo per step dei byte annunciati; task-observer limita il proprio core a 600 righe via references/ceilings.txt.

### 9. Never aggregate across structurally different segments, or against an unmeasured baseline
**Added:** 2026-12-11
**Applies to:** all skills that report a metric summed, averaged, or ranked over more than one segment (market, brand, client, instrument, template, channel, time bucket), and all skills that attribute a failing check to a change
**Requirement:** Before aggregating, check whether the segments are structurally comparable — same instrument, same population size, same denominator behaviour. If not, report per segment first, and aggregate only with the heterogeneity stated. Aggregation is an editorial decision, not a neutral default. The diagnostic: an aggregate over heterogeneous segments always flatters one segment and buries another, **and the buried one is usually the finding** — so when an aggregate produces a "weakness", check whether a small segment is being drowned by a large one before reporting it. The same error across time: a check that fails after a change is attributed to the change only once the baseline is measured. Run the check on the untouched state first — the base commit, the file before the edit, the harness's own command on the unmodified tree — and compare the two runs; a failure already present at the baseline is inherited, and is reported as such, not fixed as if the change had introduced it. "Before" and "after" are two segments, and a comparison in which one of them was assumed green rather than measured is an aggregate over a segment nobody looked at.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#23). Fits: memoria "Risposte empiriche" — ogni numero con valore, unità, base di confronto, finestra temporale, n e fonte; medie senza dispersione vietate.

### 10. Fetch the instance before describing it
**Added:** 2026-12-11
**Applies to:** all skills that describe, classify, or verify a specific artefact — a URL, a DOM element, a host, a record, a file — from evidence about it
**Requirement:** Before asserting what a specific artefact *is*, obtain the artefact itself rather than reasoning from a signal that correlates with it. Surface patterns are evidence *about* an artefact and get substituted for it because they are already in hand while fetching costs a call; the substitution is invisible in the output, because an inference from a familiar-looking pattern reads exactly like a verified fact. Typical errors: a matching DNS record read as proof a host served content when it served a redirect; a URL sweep read as evidence of what links to those URLs; character proximity in serialised HTML read as DOM containment; a URL's shape read as its page type when the dataset carried a page-type column. The diagnostic: name the evidence a claim rests on and ask whether it is the artefact or a correlate; if a correlate, ask what fetching the artefact would cost — usually one call. Two corollaries: where a dataset already classifies the entity, read its field rather than re-deriving it; where direct access is blocked, prefer another response-level channel (an inspection tool, a rendered view) over an infrastructure-level signal.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#24). Fits: AGENTS.md globale — "Investigate before asserting: read the actual config, log or file and quote the path. Never invent flags or commands."

### 11. Every skill ships as a bundle and is structured for progressive disclosure, regardless of size
**Added:** 2026-12-11
**Applies to:** all skills, open-source and internal
**Requirement:** A skill is a directory, delivered and installed as one bundle, whether it currently holds one file or twenty — there is no single-file delivery format. Its structure follows progressive disclosure from the first draft: SKILL.md carries the mental model, the rules that change behaviour on every invocation, and a pointer list with explicit load triggers; everything consulted only during one kind of episode (tool inventories, recipes, taxonomies, per-variant detail, gotcha catalogues, contract or clause extracts) lives in `references/`. A line-count threshold (around 500 lines) marks only the point at which an existing, not-yet-split skill gets retrofitted; it does not gate the structure of new or substantially revised work. Rationale: a rule that switches on artefact size creates two formats for one thing and a boundary every consumer must re-derive, and one format removes the bare-SKILL.md truncation class of install failures outright.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#27). Fits: audit 2026-12-11 delle 28 skill installate — layout SKILL.md + references/ + scripts/ uniforme e funzionante su tutta la libreria.

### 12. A skill holds method; dated values live in a workspace file the skill names
**Added:** 2026-12-11
**Applies to:** all skills, open-source and internal
**Requirement:** A skill holds method, rules and workflow — what is as true next year as today. Anything with a date or a current value — goals, figures, rates, schedules, client and source mappings, logs — lives in a workspace file the skill names (in its reference index, starter #13, not imported). The skill is the single owner of the method; the file is the single owner of the values. When two skills need the same value, both point at the file and neither copies it. Rationale: a dated value inside a skill goes stale silently — the skill is loaded as if it were current, changing a number takes a skill review, and copies held by two skills diverge. A value in a workspace file is updated without a review and lives in one place.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#29). Fits: visuals + `theme.json` — il tema non è dentro la skill ma in un file esterno che la skill nomina: il pattern già in funzione.

### 13. Adapted content pins its source and ships a diff check
**Added:** 2026-12-11
**Applies to:** every skill that adapts text (prompts, rules, procedures) from an external source that keeps changing; installed-whole skills are updated by their installer instead
**Requirement:** Record where adapted content came from in a form a script can check: the source, the exact version taken (a pinned commit, or a URL with its retrieval date), the paths watched, and a map from each upstream part to the place in the skill that holds it. "What changed since" is one command. The pin moves every time the diff is reviewed, whether or not anything was taken, or the same diff is reviewed again next time. A skill with nothing to pull says so (`none`), so absence of the record is never ambiguous.
**Propagation:** opportunistic
**Status:** active
**Origin:** imported from starter set (#30). Fits: ~/.agents/.skill-lock.json pinna source+commit per le skill npx (diagram-design, openspec, task-observer) e il pattern chezmoi installer dichiara l'aggiornamento: la traccia già esiste, qui diventa regola per ogni adattamento futuro.

