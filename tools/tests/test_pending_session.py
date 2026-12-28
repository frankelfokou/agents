#!/usr/bin/env python3
"""Test di `pending-session` con sandbox HOME e shim su PATH.

Copre il contratto di escalation: sessione «Unread» per decisioni parked o
per un file ESCALATION.md di sync-doctor, mai con `--archived`.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "pending-session"

OPENCODE_SHIM = """#!/usr/bin/env bash
printf '%s\\n' "$*" >>"${SIM_OPENCODE_CALLS:-/dev/null}"
printf '{"sessionID":"ses_test"}\\n'
exit 0
"""


class PendingSessionCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="pending-session-", dir="/tmp/opencode")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.bin = self.base / "bin"
        for d in (
            self.home / ".agents/skill-observations/observation-log",
            self.home / ".config/opencode/agents",
            self.home / "Documents/Default_Opencode_Project",
            self.bin,
        ):
            d.mkdir(parents=True, exist_ok=True)
        (self.home / ".config/opencode/agents/builder.md").write_text(
            "model: opencode-go/test-flash-model\n"
        )
        p = self.bin / "opencode"
        p.write_text(OPENCODE_SHIM)
        p.chmod(0o755)

    def run_helper(self, *args: str, **env_extra: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        env.update(env_extra)
        return subprocess.run(
            ["python3", str(SCRIPT), *args],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_escalation_opens_unread_session(self) -> None:
        esc = self.base / "ESCALATION.md"
        esc.write_text("RED: branch git-sync attivo, serve merge manuale\n")
        calls = self.base / "opencode-calls.log"
        res = self.run_helper(
            "--open", "--escalation", str(esc), SIM_OPENCODE_CALLS=str(calls)
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        lines = calls.read_text().splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("run --title", lines[0])
        self.assertIn("--model opencode-go/test-flash-model", lines[0])
        self.assertNotIn("--archived", lines[0])
        self.assertIn("branch git-sync attivo", lines[0])

    def test_escalation_missing_file_is_error(self) -> None:
        calls = self.base / "opencode-calls.log"
        res = self.run_helper(
            "--open", "--escalation", str(self.base / "assente.md"), SIM_OPENCODE_CALLS=str(calls)
        )
        self.assertEqual(res.returncode, 2)
        self.assertFalse(calls.exists())

    def test_escalation_requires_open(self) -> None:
        esc = self.base / "ESCALATION.md"
        esc.write_text("diagnosi\n")
        res = self.run_helper("--check", "--escalation", str(esc))
        self.assertEqual(res.returncode, 2)

    def test_parked_still_opens_unread(self) -> None:
        obs = self.home / ".agents/skill-observations/observation-log/0099-test.md"
        obs.write_text(
            '---\nid: 99\nstatus: parked\ntitle: "Scegli opzione"\nparked_until: "risposta utente"\n---\n'
        )
        calls = self.base / "opencode-calls.log"
        res = self.run_helper("--open", SIM_OPENCODE_CALLS=str(calls))
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("--archived", calls.read_text())


if __name__ == "__main__":
    unittest.main()
