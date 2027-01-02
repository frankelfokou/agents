#!/usr/bin/env python3
"""Test di `sync-doctor` con sandbox HOME, XDG_STATE_HOME e shim su PATH.

Ogni test esegue lo script reale in un ambiente isolato: nessun dato, processo
o servizio reale viene toccato. I test TDD (AC1, AC2, AC3, AC5) provano i buchi
B1/B2; i test di regressione tutelano i comportamenti già corretti (AC4, paused=false).
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "sync-doctor"

PGREP_SHIM = """#!/usr/bin/env bash
p="$2"
case "$p" in
  *'git-sync-rs .*watch'*) [ "${SIM_GITSYNC:-1}" = 1 ] ;;
  *'git-sync-rs-supervisor'*) [ "${SIM_SUPERVISOR:-1}" = 1 ] ;;
  *'syncthing'*) [ "${SIM_SYNCTHING:-1}" = 1 ] ;;
  *'opencode'*) [ "${SIM_OPENCODE_ACTIVE:-0}" = 1 ] ;;
  *) exit 1 ;;
esac
"""

GIT_SHIM = """#!/usr/bin/env bash
# Registra ogni invocazione: serve a contare le sonde dal vivo.
printf '%s\\n' "git $*" >>"${SIM_GIT_CALLS:-/dev/null}"
case "$3" in
  branch) printf '%s\\n' "${SIM_BRANCH:-main}" ;;
  fetch)  exit "${SIM_FETCH_RC:-0}" ;;
  rev-list) printf '%s\\n' "${SIM_BEHIND:-0}" ;;
esac
exit 0
"""

SYNCTHING_SHIM = """#!/usr/bin/env bash
printf '%s\\n' "${SIM_PAUSED:-false}"
"""

SSH_SHIM = """#!/usr/bin/env bash
if [ "${SIM_SSH_RC:-0}" != 0 ]; then exit "${SIM_SSH_RC}"; fi
printf '%s\\n' "${SIM_SSH_OUT:-main|0}"
"""

MEMSYNC_SHIM = """#!/usr/bin/env bash
exit "${SIM_MEMSYNC_RC:-0}"
"""

OPENCODE_SHIM = """#!/usr/bin/env bash
if [ "$1" = "run" ]; then
  printf '%s\\n' "$*" >>"${SIM_OPENCODE_CALLS:-/dev/null}"
  printf '%s\\n' "${SIM_AGENT_OUTPUT:-}" >> "$XDG_STATE_HOME/sync-doctor/agent-output.log"
  if [ "${SIM_WRITE_ESCALATION:-0}" = 1 ]; then
    printf '%s\\n' "${SIM_ESCALATION_TEXT:-RED: serve decisione utente}" \\
      > "$XDG_STATE_HOME/sync-doctor/ESCALATION.md"
  fi
  /bin/sleep 0.05
  exit "${SIM_AGENT_RC:-0}"
fi
exit 0
"""

PENDING_SESSION_SHIM = """#!/usr/bin/env bash
printf '%s\\n' "$*" >>"${SIM_PENDING_CALLS:-/dev/null}"
exit 0
"""

SLEEP_SHIM = """#!/usr/bin/env bash
case "${1:-}" in
  1500) exec /bin/sleep 5 ;;   # guardia reale: resta viva oltre il test
  *[!0-9.]*) exec /bin/sleep "$@" ;;
esac
exec /bin/sleep 0.05
"""

DNS_FALLBACK_SHIM = """#!/usr/bin/env bash
printf '%s\\n' "dns-fallback $*" >>"${SIM_DNS_CALLS:-/dev/null}"
exit 0
"""

DIG_SHIM = """#!/usr/bin/env bash
printf '%s\\n' "dig $*" >>"${SIM_DNS_CALLS:-/dev/null}"
if [ "${SIM_DNS_OK:-1}" = 0 ]; then exit 9; fi
printf '%s\\n' "140.82.121.4"
exit 0
"""


class SyncDoctorCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="sync-doctor-", dir="/tmp/opencode")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.state = self.base / "state"
        self.bin = self.base / "bin"
        for d in (
            self.home / ".agents",
            self.home / ".agents/tools",
            self.home / ".local/share/chezmoi",
            self.home / "Documents/Defaul_Opencode_Project",
            self.home / ".config/opencode/agents",
            self.home / "Library/Logs",
            self.state / "sync-doctor",
            self.bin,
        ):
            d.mkdir(parents=True, exist_ok=True)
        (self.home / ".config/opencode/agents/planner.md").write_text(
            "model: opencode-go/test-pro-model\n"
        )
        (self.home / ".config/opencode/agents/builder.md").write_text(
            "model: opencode-go/test-flash-model\n"
        )
        # sync-doctor invoca mem-sync per path assoluto ($HOME/.agents/tools/mem-sync)
        (self.home / ".agents/tools/mem-sync").write_text(MEMSYNC_SHIM)
        (self.home / ".agents/tools/mem-sync").chmod(0o755)
        (self.home / ".agents/tools/pending-session").write_text(PENDING_SESSION_SHIM)
        (self.home / ".agents/tools/pending-session").chmod(0o755)
        (self.home / ".local/bin").mkdir(parents=True, exist_ok=True)
        dns_fallback = self.home / ".local/bin/dns-fallback"
        dns_fallback.write_text(DNS_FALLBACK_SHIM)
        dns_fallback.chmod(0o755)
        for name, body in (
            ("pgrep", PGREP_SHIM),
            ("git", GIT_SHIM),
            ("syncthing", SYNCTHING_SHIM),
            ("ssh", SSH_SHIM),
            ("mem-sync", MEMSYNC_SHIM),
            ("opencode", OPENCODE_SHIM),
            ("sleep", SLEEP_SHIM),
            ("dig", DIG_SHIM),
        ):
            p = self.bin / name
            p.write_text(body)
            p.chmod(0o755)

    def run_doctor(self, **sim: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.update(
            HOME=str(self.home),
            XDG_STATE_HOME=str(self.state),
            PATH=str(self.bin) + os.pathsep + env.get("PATH", ""),
        )
        for k, v in sim.items():
            env[k] = v
        return subprocess.run(
            ["bash", str(SCRIPT), "--no-agent"],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def run_headless(self, **sim: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.update(
            HOME=str(self.home),
            XDG_STATE_HOME=str(self.state),
            PATH=str(self.bin) + os.pathsep + env.get("PATH", ""),
        )
        for k, v in sim.items():
            env[k] = v
        # --force-agent entra nel ramo headless anche senza RED deterministici
        return subprocess.run(
            ["bash", str(SCRIPT), "--force-agent"],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def report(self) -> str:
        return (self.state / "sync-doctor/report.txt").read_text()

    def history(self) -> str:
        return (self.state / "sync-doctor/history.log").read_text()

    def sync_log_path(self) -> Path:
        # sync-doctor usa ~/Library/Logs su Darwin e $XDG_STATE_HOME su Linux.
        return (
            self.home / "Library/Logs/git-sync-rs.log"
            if sys.platform == "darwin"
            else self.state / "git-sync-rs.log"
        )

    def write_sync_log(self, minutes_ago: int, message: str) -> None:
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - minutes_ago * 60))
        self.sync_log_path().write_text(
            f"{stamp}Z ERROR git_sync_rs::watch: Sync failed; will retry error={message}\n"
        )

    def write_sync_log_many(self, minutes_ago: int, count: int, message: str) -> None:
        """Piu' fallimenti distinti nella finestra STALE_MIN (burst)."""
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - minutes_ago * 60))
        body = "".join(
            f"{stamp}Z ERROR git_sync_rs::sync: Git fetch failed: Git command failed: {message}\n"
            f"{stamp}Z ERROR git_sync_rs::watch: perform_sync finished with error error=Git command failed: {message}\n"
            for _ in range(count)
        )
        self.sync_log_path().write_text(body)

    def age_marker(self, minutes: int) -> None:
        p = self.state / "sync-doctor/paused.since"
        old = time.time() - minutes * 60
        os.utime(p, (old, old))

    # --- TDD: buchi B1 / B2 ---------------------------------------------------

    def test_pause_with_active_opencode_is_note(self) -> None:
        self.run_doctor(SIM_PAUSED="true", SIM_OPENCODE_ACTIVE="1")
        self.assertNotIn("RED  syncthing: chezmoi-sync IN PAUSA", self.report())
        self.assertIn("NOTE", self.report())

    def test_pause_fresh_is_note_then_red_after_grace(self) -> None:
        first = self.run_doctor(SIM_PAUSED="true")
        self.assertNotIn("RED  syncthing: chezmoi-sync IN PAUSA", first.stdout)
        self.assertTrue((self.state / "sync-doctor/paused.since").exists())
        self.age_marker(45)
        second = self.run_doctor(SIM_PAUSED="true")
        self.assertIn("RED  syncthing: chezmoi-sync IN PAUSA", second.stdout)

    def test_headless_uses_flash_model(self) -> None:
        """La sessione headless di diagnostica usa il modello FLASH del giorno.

        Non il pro: la diagnosi e' lettura di log e comandi, e il modello pro
        e' il piu' caro della quota. builder.md e' il primo flash per indice
        qualita'/prezzo, aggiornato dall'autoswitch su entrambe le macchine.
        """
        calls = self.base / "opencode-calls.log"
        self.run_headless(SIM_OPENCODE_CALLS=str(calls))
        self.assertTrue(calls.exists(), "la sessione headless non e' partita")
        line = calls.read_text().strip().splitlines()[0]
        self.assertIn("--model opencode-go/test-flash-model", line)
        self.assertNotIn("test-pro-model", line)

    def test_escalation_opens_unread_session(self) -> None:
        """Se l'agente headless scrive ESCALATION.md, apre una sessione Unread."""
        calls = self.base / "pending-calls.log"
        self.run_headless(SIM_WRITE_ESCALATION="1", SIM_PENDING_CALLS=str(calls))
        self.assertTrue(calls.exists(), "nessuna sessione Unread aperta per l'escalation")
        line = calls.read_text().strip()
        self.assertIn("--open --escalation", line)
        self.assertIn("--model opencode-go/test-flash-model", line)
        self.assertNotIn("--archived", line)

    def test_no_escalation_opens_no_unread_session(self) -> None:
        """Conflitto risolto dall'agente headless: nessuna sessione Unread."""
        calls = self.base / "pending-calls.log"
        self.run_headless(SIM_WRITE_ESCALATION="0", SIM_PENDING_CALLS=str(calls))
        self.assertFalse(calls.exists(), "sessione Unread aperta senza escalation")

    def test_same_escalation_not_repeated(self) -> None:
        """Due tick con la stessa ESCALATION.md aprono una sola sessione Unread."""
        calls = self.base / "pending-calls.log"
        self.run_headless(SIM_WRITE_ESCALATION="1", SIM_PENDING_CALLS=str(calls))
        (self.state / "sync-doctor/ESCALATION.md").write_text("RED: serve decisione utente\n")
        self.run_headless(SIM_WRITE_ESCALATION="0", SIM_PENDING_CALLS=str(calls))
        self.assertEqual(len(calls.read_text().strip().splitlines()), 1)

    def test_headless_golimit_classified(self) -> None:
        self.run_headless(
            SIM_AGENT_RC="1",
            SIM_AGENT_OUTPUT='provider.go-limit 429 "OpenCode Go weekly usage limit reached"',
        )
        self.assertIn("quota provider esaurita", self.history())
        self.assertNotIn("FALLENCITA", self.history())
        # classe non valida: rc=1 senza quota resta FALLENCITA
        (self.state / "sync-doctor/agent-output.log").write_text("")
        self.run_headless(SIM_AGENT_RC="1", SIM_AGENT_OUTPUT="errore interno inatteso")
        self.assertIn("FALLENCITA rc=1", self.history())

    def test_pause_true_alone_is_not_red(self) -> None:
        res = self.run_doctor(SIM_PAUSED="true")
        self.assertNotIn("RED  syncthing: chezmoi-sync IN PAUSA", res.stdout)
        self.assertIn("NOTE", res.stdout)

    # --- TDD: la finestra temporale da sola non dichiara uno stallo ----------

    def test_burst_with_live_fetch_ok_is_not_red(self) -> None:
        """Bug 0031: il log e' error-only, l'ultimo errore non si cancella.

        Un burst di fallimenti fetch entro ACTIVE_MIN, con la sonda DAL VIVO che
        torna rc=0 (rete tornata, guasto finito), non e' uno stallo attivo:
        il RED qui consumerebbe una sessione LLM a vuoto.
        """
        self.write_sync_log_many(2, 6, "git fetch origin main")
        res = self.run_doctor(SIM_FETCH_RC="0", SIM_BEHIND="0")
        self.assertNotIn("RED  git-sync:", res.stdout)
        self.assertIn("NOTE", res.stdout)

    def test_burst_with_live_fetch_failing_is_red(self) -> None:
        """Il guasto ancora in corso (sonda dal vivo che fallisce) resta ROSSO."""
        self.write_sync_log_many(2, 6, "git fetch origin main")
        res = self.run_doctor(SIM_FETCH_RC="1", SIM_BEHIND="0")
        self.assertIn("RED  git-sync:", res.stdout)

    def test_dns_fallback_runs_before_live_probe(self) -> None:
        """sync-doctor ripara il DNS prima della sonda live (famiglia git-sync-dns)."""
        calls = self.base / "dns-calls.log"
        self.write_sync_log_many(2, 6, "git fetch origin main")
        self.run_doctor(SIM_FETCH_RC="1", SIM_DNS_OK="1", SIM_DNS_CALLS=str(calls))
        lines = calls.read_text().splitlines()
        self.assertTrue(any(l.startswith("dns-fallback") for l in lines), lines)
        self.assertLess(
            next(i for i, l in enumerate(lines) if l.startswith("dns-fallback")),
            next(i for i, l in enumerate(lines) if l.startswith("dig")),
            "dns-fallback deve girare prima della verifica di rete",
        )

    def test_verified_network_outage_is_note_not_red(self) -> None:
        """Outage di rete verificato (nessun resolver pubblico risponde) = NOTE.

        Non e' un conflitto di sincronizzazione: non deve aprire una sessione
        LLM a vuoto (7 sessioni spese sulla famiglia git-sync-dns fino al 02/01).
        """
        self.write_sync_log_many(2, 6, "git fetch origin main")
        res = self.run_doctor(SIM_FETCH_RC="1", SIM_DNS_OK="0")
        self.assertNotIn("RED  git-sync:", res.stdout)
        self.assertIn("outage di rete", res.stdout)

    def test_burst_with_repo_behind_is_red(self) -> None:
        """Il fetch torna rc=0 ma il repo e' indietro: il sync non e' guarito."""
        self.write_sync_log_many(2, 6, "git fetch origin main")
        res = self.run_doctor(SIM_FETCH_RC="0", SIM_BEHIND="4")
        self.assertIn("RED  git-sync:", res.stdout)

    def test_live_fetch_is_called_once(self) -> None:
        """La sonda dal vivo gira UNA volta per ciclo.

        Prima della modifica il file eseguiva due `git fetch`: uno per la
        riga di allineamento e uno (in piu', per il verdetto). Il probe gira
        ogni ora: due fetch sono due round di rete gratuiti.
        """
        calls = self.base / "git-calls.log"
        self.write_sync_log_many(2, 6, "git fetch origin main")
        self.run_doctor(SIM_FETCH_RC="0", SIM_BEHIND="0", SIM_GIT_CALLS=str(calls))
        fetches = [l for l in calls.read_text().splitlines() if " fetch " in l]
        self.assertEqual(
            len(fetches), 1, f"attesa una sola sonda dal vivo, trovate {len(fetches)}"
        )

    def test_two_notes_are_distinguishable(self) -> None:
        """I due NOTE del ramo fetch/push dicono cose diverse.

        Il primo (fallimenti fuori ACTIVE_MIN) parla di blip recuperati; il
        secondo (fallimenti freschi con sonda sana) dichiara il guasto gia'
        risolto. Devono restare distinguibili: e' la differenza fra "non
        guardare" e "guardare, non c'e' piu' niente".
        """
        # 30 min fa: dentro la finestra STALE_MIN (45) ma fuori ACTIVE_MIN (10).
        # Un solo fallimento: sotto STALE_FAILS, quindi niente rosso.
        self.write_sync_log_many(30, 1, "git fetch origin main")
        old = self.run_doctor(SIM_FETCH_RC="0", SIM_BEHIND="0")
        self.assertIn("blip recuperati", old.stdout)
        self.assertNotIn("gia' risolto", old.stdout)

        self.write_sync_log_many(2, 6, "git fetch origin main")
        fresh = self.run_doctor(SIM_FETCH_RC="0", SIM_BEHIND="0")
        self.assertIn("già risolto", fresh.stdout)
        self.assertNotIn("blip recuperati", fresh.stdout)

    # --- Regressione: comportamenti già corretti ------------------------------

    def test_commit_failed_in_window_is_red(self) -> None:
        self.write_sync_log(2, "Git command failed: git commit")
        res = self.run_doctor()
        self.assertIn("RED  git-sync: commit bloccata", res.stdout)

    def test_commit_failed_out_of_window_is_note(self) -> None:
        self.write_sync_log(60, "Git command failed: git commit")
        res = self.run_doctor()
        self.assertNotIn("RED  git-sync: commit bloccata", res.stdout)
        self.assertNotIn("RED  git-sync:", res.stdout)

    def test_pause_false_is_green(self) -> None:
        res = self.run_doctor(SIM_PAUSED="false")
        self.assertIn("OK   syncthing: chezmoi-sync attiva", res.stdout)
        self.assertNotIn("RED", res.stdout)


if __name__ == "__main__":
    unittest.main()
