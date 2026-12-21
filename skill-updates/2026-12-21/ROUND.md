# Round 2026-12-21 — interactive review, approved "Approva tutte"

Producer: interactive in-session review (2026-12-21), record at
`skill-observations/reviews/2026-12-21/REVIEW.md`. 14 OPEN observations
(0014–0028) were staged; 0029 was already actioned by another session with its
own fix (weekly-skill-review failure marker + 89 green tests) and was not
re-applied. Nothing in this round is installed: staged copies are for the user
to install or discard.

## Skill bundles (3 skills, 4 observations)

| Skill | Ids | Change | Bundle |
| --- | --- | --- | --- |
| datadog | 0017 | `http_check` behind global `proxy:` → `Tunnel connection failed: 303`, signature `can_connect=0` without `response_time`/`days_left`; fix `skip_proxy: true` | `datadog.skill` |
| superproductivity | 0021, 0023 | Community tab before the installer; installed ≠ enabled (toggle + `state.pluginMetadata`); `*.log` in IndexedDB check; plugin id ending in `tag` crashes the route | `superproductivity.skill` |
| dashboards | 0027 | No panel without a verified source; three-column classification (available now / needs instrumentation / needs export or DB) | `dashboards.skill` |

Seeded from the live trees under `~/.agents/skills/<name>`; build artefacts
(`__pycache__`) were excluded from the staged copies after the validator
flagged them. `validate-skill-bundle.py <staged-dir> --live <live-dir>
--pack <bundle.skill>` exited 0 for all three; pack round-trip was byte-identical
(1 / 4 / 12 members). Frontmatter `name:` was quoted by the packer in the staged
SKILL.md of superproductivity and dashboards.

Install: unpack each `<skill>.skill` over `~/.agents/skills/<skill>` after
comparing with `diff-staged.sh <staged-dir> <live-dir>`.

## Non-skill patches (5 files, 10 observations + re-stage)

| Patch (under `_target-files/`) | Live target | Ids | Change |
| --- | --- | --- | --- |
| `AGENTS.md.patch` | `~/.local/share/chezmoi/dot_config/opencode/private_AGENTS.md.tmpl` | 0014, 0018, 0019, 0020 | transport aggregates are not structure evidence; scripts never restart services; production hosts stay additive; brief names the `/tmp/opencode` delivery path |
| `builder.md.patch` | `~/.local/share/chezmoi/dot_config/opencode/agents/private_builder.md` | 0015, 0025 | dead-code claim needs a full-tree search; binary versions come from a labelled command in the brief |
| `planner.md.patch` | `~/.local/share/chezmoi/dot_config/opencode/agents/private_planner.md` | 0026 | verify tool catalog + real event capture before designing on a capability; check agent permission policy first |
| `sync-doctor.patch` | `~/.agents/tools/sync-doctor` | 0013 (re-stage), 0022, 0024 | restore PATH in the Mac ssh probe; recurrence line from `history.log` in the headless prompt; pause-age discrimination via `paused-prev.txt` (option b) |
| `opencode-model-autoswitch.patch` | `~/.local/share/chezmoi/dot_local/bin/private_executable_opencode-model-autoswitch` | 0028 | log exit code, timestamp, last 3 stderr lines and classify `usage limit` as quota |

All five patches were generated with `stage-patch.sh` and passed
`patch --dry-run -u <live> -i <patch>` with no errors. `set-fields.sh --check`
accepted 42 operations over 14 observation files; the write pass re-read every
file against the checked text and marked all 14 `status: actioned` with today's
date and the staged path in `resolution:`.

## Superseded and pending

- The 2026-12-14 `sync-doctor` PATH patch is superseded by this round's
  `sync-doctor.patch`, which re-applies the PATH fix to the current live base
  (live sha256 `086197d5`, evolved from the 12-14 anchor `842d3e88`). Do not
  install the stale 12-14 patch.
- 0024 was staged as recommended option (b): RED only when the previous hourly
  run also saw `paused=true`. The entry explicitly notes that the human choice
  among options (a)/(b)/(c) in `ESCALATION.md` is still open.
- The `diagrams` 2026-12-11 staged bundle remains uninstalled at state (c) and
  needs its binary install/discard decision; it was NOT changed in this round.
- The `__pycache__` class (0011/0012/0016, parked) still needs a deletion grant
  and a cross-machine sweep; this round only removed build artefacts from its
  own staged copies.

## Install order

1. Pause `chezmoi-sync` on BOTH machines (already done at review start; resume
   after the install).
2. Apply the three agent-file patches to the chezmoi SOURCES, then `chezmoi apply`.
3. Apply `sync-doctor.patch` to `~/.agents/tools/sync-doctor` (git-synced, no
   Syncthing pause needed for it) and `opencode-model-autoswitch.patch` to its
   chezmoi source.
4. Unpack the three `.skill` bundles over the live skill dirs.
5. Verify with the recorded commands in REVIEW.md and `bash tests/run_tests.sh`.
