# Weekly Skill Review — 2026-12-21 (scheduled-autonomous, discriminated record)

Same-day second review: the interactive review 2026-12-21 already ran (~22:12–22:17) and staged 14 observations (0014–0028) into `skill-updates/2026-12-21/`. This scheduled run fires after it and finds no OPEN observations, so it short-circuits at Step 1 (no cross-check, no apply). This record lives beside the interactive record at `reviews/2026-12-21/REVIEW.md` to avoid overwriting it.

## Outcome

**no open observations or outstanding principles** — 0 OPEN at run start (scan: files 18, parsed 18, open=0, actioned=15, parked=3). No observation status changed this run → `last-triage-attempt.txt` written, `last-review-date.txt` untouched (stays 2026-12-21).

## Reconciliation gate (staged work, this run)

All 4 skill copies and all 6 state-file patches remain **uninstalled (state (c))** — live carries none of the staged fixes:

| Staged copy | State | Evidence (diff-staged.sh vs live) |
| --- | --- | --- |
| `2026-12-11/diagrams` | (c) — 3rd review uninstalled | SKILL.md body: staged line 25 = qualified `diagram-design/references/type-<nome>.md`; live = unqualified `references/type-<nome>.md` (the gate bug). Live unchanged since 2026-12-08 (`919d99c`) |
| `2026-12-21/dashboards` | (c) | staged has 4 lines (obs 0027, "nessun pannello senza fonte verificata") absent from live; live last commit 2026-11-30 |
| `2026-12-21/datadog` | (c) | staged has 1 line (obs 0017, `http_check`/`skip_proxy`) absent from live; live last commit 2026-12-14 (`7d5935f`, macbook) |
| `2026-12-21/superproductivity` | (c) | staged has 9 fix lines (obs 0021/0023: Community tab, installed≠enabled, plugin-id `tag`) + IndexedDB wording `*.log` **e** `*.ldb`; live unchanged since 2026-11-30 |

State files (reconciled by recorded hash): `sync-doctor` live sha256 `086197d5e427e126…` (15908 B) still matches the base the 2026-12-21 patch was made from → patch still applicable. The four chezmoi-source patches (AGENTS.md, builder.md, planner.md, opencode-model-autoswitch) target sources untouched since staging (git clean). The 2026-12-14 `sync-doctor` patch is SUPERSEDED by the 12-21 re-stage (already recorded).

No manifest entry removed (all (c)), no unmarked staging directory, no uninstalled copy pruned.

**Escalation (carried, not re-asked this run):** `diagrams` 2026-12-11 is at its 3rd review uninstalled — the binary install/discard decision is overdue (already in `PENDING.md` §Decisioni pendenti).

## Parked (re-checked, conditions unmet)

| Id | Skill | Unparks when |
| --- | --- | --- |
| 0011 | dashboards | user answers the binary `__pycache__` cleanup question (class decision) |
| 0012 | math-pdf-to-md | same class decision as 0011 |
| 0016 | presentation-skill | same class decision as 0011/0012 |

No user present in a scheduled run → all three stay parked. The class now counts 4+ skills (dashboards, math-pdf-to-md, presentation-skill + docx/xlsx found on the Mac tree in the 12-14 run); the single binary question covers the whole class.

## Log integrity

- duplicate ids: none (scan suspect=0, resurrected=0, archive-suspect=0).
- `skill:` name normalisation: none — no open entries.
- inbox drain / run-output harvest / feedback channels: none — no inbox file, no `[RUN OUTPUT PATHS]` or `[FEEDBACK CHANNELS]` lines configured in this workspace.
- validator sweep (Step 2): skipped — short-circuit; the `__pycache__` class is parked (out of the sweep's open scope).

## Skipped this run

Step 2 (skill inventory + live-set validator sweep), Step 3 (cross-check — no open), Step 4 (principles cross-check + family drift audit — monthly cadence, last run 12-14, library unchanged), Step 5 (apply — no anchor claimed, nothing to seed). Reconciliation gate and parked re-check (Step 1) ran.

0 bundles staged, 0 bundles presented
keep-two (as of 22:25): 0 copies pruned, 4 kept as uninstalled, 0 pending a grant
