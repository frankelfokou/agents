#!/usr/bin/env python3
"""Test della run schedulata weekly-skill-review e del contratto del marker.

Ogni test crea una sandbox con HOME, XDG_STATE_HOME e shim `opencode`,
`notify-send` e `sleep` su PATH. Nessun test tocca i dati reali.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRAPPER = ROOT / "weekly-skill-review"
PLUGIN = Path.home() / ".local/share/chezmoi/dot_config/opencode/plugins/private_task-observer-activation.ts"
MARKER = "weekly-skill-review.failure.json"


OPENCODE_SHIM = """#!/usr/bin/env bash
if [ "$1" = "service" ]; then exit 0; fi
if [ "$1" = "run" ]; then
  if [ -n "${SIM_OUTPUT:-}" ]; then printf '%s\\n' "$SIM_OUTPUT"; fi
  if [ "${SIM_COMPLETE:-0}" = "1" ]; then
    printf 'completed %s\\n' "$(date +%F)" > "$HOME/.agents/skill-observations/review-started.txt"
  fi
  /bin/sleep "${SIM_RUNTIME:-0}"
  exit "${SIM_RC:-0}"
fi
exit 0
"""

NOTIFY_SHIM = """#!/usr/bin/env bash
printf 'x' >> "$XDG_STATE_HOME/notify.count"
exit 0
"""

# Il guard reale e' 2700 s: lo shim lo accorcia a 0,15 s per la suite.
SLEEP_SHIM = """#!/usr/bin/env bash
case "${1:-}" in
  *[!0-9.]*) exec /bin/sleep "$@" ;;
esac
exec /bin/sleep 0.15
"""


class WeeklyReviewCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="weekly-review-", dir="/tmp/opencode")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.state = self.base / "state"
        self.bin = self.base / "bin"
        for d in (
            self.home / ".agents/skill-observations",
            self.home / ".config/opencode/agents",
            self.home / "Documents/Defaul_Opencode_Project",
            self.state,
            self.bin,
        ):
            d.mkdir(parents=True, exist_ok=True)
        (self.home / ".agents/skill-observations/scheduled-task-draft.md").write_text("prompt di test\n")
        (self.home / ".agents/skill-observations/review-started.txt").write_text("completed 2026-12-14\n")
        (self.home / ".config/opencode/agents/planner.md").write_text("model: opencode-go/test-model\n")
        shutil.copy2(WRAPPER, self.bin / "weekly-skill-review")
        for name, body in (
            ("opencode", OPENCODE_SHIM),
            ("notify-send", NOTIFY_SHIM),
            ("sleep", SLEEP_SHIM),
        ):
            p = self.bin / name
            p.write_text(body)
            p.chmod(0o755)

    def run_wrapper(self, **sim: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.update(
            HOME=str(self.home),
            XDG_STATE_HOME=str(self.state),
            PATH=str(self.bin) + os.pathsep + env.get("PATH", ""),
        )
        for k, v in sim.items():
            env[k] = v
        return subprocess.run(
            ["bash", str(self.bin / "weekly-skill-review")],
            env=env,
            capture_output=True,
            text=True,
            timeout=20,
        )

    def marker(self) -> dict | None:
        p = self.state / MARKER
        if not p.exists():
            return None
        return json.loads(p.read_text())

    def notifications(self) -> int:
        p = self.state / "notify.count"
        return p.read_text().count("x") if p.exists() else 0

    def last_review(self) -> str:
        p = self.home / ".agents/skill-observations/last-review-date.txt"
        return p.read_text().strip() if p.exists() else ""

    # S1
    def test_run_failure_quota_is_classified(self) -> None:
        self.run_wrapper(SIM_RC="1", SIM_OUTPUT="OpenCode Go monthly usage limit reached")
        m = self.marker()
        self.assertIsNotNone(m, "una run fallita deve lasciare il marker")
        self.assertEqual(m["reason"], "run")
        self.assertEqual(m["cause"], "quota")
        self.assertEqual(m["rc"], 1)
        self.assertEqual(self.last_review(), "")

    # S1b
    def test_run_failure_other_cause_is_not_quota(self) -> None:
        self.run_wrapper(SIM_RC="2", SIM_OUTPUT="connection refused")
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["cause"], "altro")
        self.assertNotEqual(m["cause"], "quota")

    # S2
    def test_marker_schema_contract(self) -> None:
        self.run_wrapper(SIM_RC="1")
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(set(m), {"ts", "rc", "reason", "model", "cause"})
        self.assertIn(m["reason"], {"prompt-missing", "model-missing", "run", "timeout", "agent-incomplete"})

    # S3
    def test_prompt_missing(self) -> None:
        (self.home / ".agents/skill-observations/scheduled-task-draft.md").unlink()
        r = self.run_wrapper()
        self.assertEqual(r.returncode, 1)
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["reason"], "prompt-missing")
        self.assertEqual(self.notifications(), 1)

    # S4
    def test_model_missing(self) -> None:
        (self.home / ".config/opencode/agents/planner.md").write_text("niente qui\n")
        r = self.run_wrapper()
        self.assertEqual(r.returncode, 1)
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["reason"], "model-missing")
        self.assertEqual(self.notifications(), 1)

    # S5
    def test_timeout_marks(self) -> None:
        self.run_wrapper(WEEKLY_REVIEW_GUARD_SECONDS="1", SIM_RUNTIME="3")
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["reason"], "timeout")

    # S6
    def test_agent_incomplete(self) -> None:
        (self.home / ".agents/skill-observations/review-started.txt").write_text("started 2026-12-21 step5\n")
        r = self.run_wrapper(SIM_RC="0", SIM_COMPLETE="0")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.marker()["reason"], "agent-incomplete")

    # S7
    def test_failure_then_new_tick_invokes_once(self) -> None:
        self.run_wrapper(SIM_RC="1")
        counter = self.state / "invocations"
        (self.bin / "opencode").write_text(
            OPENCODE_SHIM.replace('if [ "$1" = "service" ]; then exit 0; fi',
                                  'if [ "$1" = "service" ]; then exit 0; fi\n'
                                  'if [ "$1" = "run" ]; then printf x >> "$XDG_STATE_HOME/invocations"; fi')
        )
        self.run_wrapper(SIM_RC="1")
        self.assertEqual(counter.read_text().count("x"), 1)
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["rc"], 1)

    # S8
    def test_success_clears_failure(self) -> None:
        self.run_wrapper(SIM_RC="1")
        self.assertIsNotNone(self.marker())
        before = self.notifications()
        self.run_wrapper(SIM_RC="0", SIM_COMPLETE="1")
        self.assertIsNone(self.marker(), "un successo deve rimuovere il marker")
        self.assertNotEqual(self.last_review(), "")
        self.assertEqual(self.notifications(), before, "un successo non notifica")

    # S9
    def test_unwritable_state_fails_visibly(self) -> None:
        shutil.rmtree(self.state)
        self.state.write_text("non una directory\n")
        r = self.run_wrapper(SIM_RC="1")
        self.assertNotEqual(r.returncode, 0, "uno stato non scrivibile non puo' essere un successo")
        self.assertIn("stato non scrivibile", r.stdout + r.stderr)

    # S11 — il modello con virgolette non rompe il JSON del marker
    def test_model_with_quote_is_escaped(self) -> None:
        (self.home / ".config/opencode/agents/planner.md").write_text('model: opencode-go/test"model\n')
        self.run_wrapper(SIM_RC="1")
        m = self.marker()
        self.assertIsNotNone(m)
        self.assertEqual(m["model"], 'opencode-go/test"model')

    # S10 — contratto del lettore TS, non esercizio del runtime opencode
    def test_plugin_contract(self) -> None:
        src = PLUGIN.read_text()
        self.assertIn("FAILURE_FILE", src)
        self.assertIn("lastFailure", src)
        self.assertIn("Ultima review skill fallita", src)
        self.assertIn("weekly-skill-review.failure.json", src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
