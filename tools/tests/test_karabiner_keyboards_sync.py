#!/usr/bin/env python3
"""Test di karabiner-keyboards-sync: selezione device, piano e scrittura.

    python3 ~/.agents/tools/tests/test_karabiner_keyboards_sync.py -v

Copre: filtro dei dispositivi (solo tastiere non virtuali con una classe che
Karabiner ignora di default), chiave canonica, aggiunta della voce mancante,
idempotenza, rimozione solo delle voci proprie alla disconnessione, voci
modificate a mano lasciate intatte, dry-run senza scrittura, CLI che fallisce
senza toccare nulla, guardia di piattaforma (su Linux main() esce 0 senza
scrivere).
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

TOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "karabiner-keyboards-sync")
loader = SourceFileLoader("karabiner_keyboards_sync", TOOL)
spec = importlib.util.spec_from_loader("karabiner_keyboards_sync", loader)
kks = importlib.util.module_from_spec(spec)
loader.exec_module(kks)

THOCK = {"is_keyboard": True, "is_pointing_device": True,
         "product_id": 592, "vendor_id": 1452}
TKL = {"is_keyboard": True, "vendor_id": 1, "product_id": 2}


def device(identifiers: dict) -> dict:
    return {"product": "X", "device_identifiers": identifiers}


class SelectTest(unittest.TestCase):
    def test_tastiera_semplice_non_serve(self):
        out = kks.select_identifiers([device(TKL)])
        self.assertEqual(out, {})

    def test_tastiera_con_pointing_consumer_gamepad(self):
        for flag in ("is_pointing_device", "is_consumer", "is_game_pad"):
            di = {"is_keyboard": True, flag: True, "vendor_id": 1, "product_id": 2}
            out = kks.select_identifiers([device(di)])
            self.assertEqual(len(out), 1, flag)
            self.assertEqual(list(out.values())[0], di)

    def test_esclude_virtuale_e_non_tastiera(self):
        virt = {"is_keyboard": True, "is_pointing_device": True,
                "is_virtual_device": True}
        mouse = {"is_pointing_device": True, "product_id": 1, "vendor_id": 1}
        self.assertEqual(kks.select_identifiers([device(virt), device(mouse)]), {})

    def test_due_dispositivi_identici_si_fondono(self):
        out = kks.select_identifiers([device(THOCK), device(dict(THOCK))])
        self.assertEqual(len(out), 1)


class NormKeyTest(unittest.TestCase):
    def test_campi_omessi_uguali_ai_default(self):
        self.assertEqual(kks.norm_key({"is_keyboard": True}),
                         kks.norm_key({"is_keyboard": True, "vendor_id": 0,
                                       "is_pointing_device": False,
                                       "transport": ""}))

    def test_campi_diversi_non_uguali(self):
        self.assertNotEqual(kks.norm_key(THOCK),
                            kks.norm_key(dict(THOCK, is_pointing_device=False)))

    def test_chiavi_ignote_ignorate(self):
        self.assertEqual(kks.norm_key(dict(THOCK, futuro=True)),
                         kks.norm_key(THOCK))


class IsOursTest(unittest.TestCase):
    def test_voce_propria(self):
        self.assertTrue(kks.is_ours(kks.make_entry(THOCK)))

    def test_modificata_a_mano(self):
        self.assertFalse(kks.is_ours(dict(kks.make_entry(THOCK), ignore=True)))
        self.assertFalse(kks.is_ours(dict(kks.make_entry(THOCK),
                                          manipulate_caps_lock_led=False)))
        self.assertFalse(kks.is_ours(dict(kks.make_entry(THOCK), extra=1)))


class PlanTest(unittest.TestCase):
    def test_aggiunge_e_idempotente(self):
        profile = {"devices": []}
        connected = {kks.norm_key(THOCK): THOCK}
        added, removed, state = kks.plan(profile, connected, {})
        self.assertEqual((len(added), removed), (1, []))
        self.assertEqual(profile["devices"], [kks.make_entry(THOCK)])
        self.assertEqual(state, connected)
        added, removed, state2 = kks.plan(profile, connected, state)
        self.assertEqual((added, removed), ([], []))
        self.assertEqual(len(profile["devices"]), 1)
        self.assertEqual(state2, state)

    def test_voice_esistente_non_duplicata(self):
        existing = kks.make_entry(THOCK)
        profile = {"devices": [existing]}
        added, _, _ = kks.plan(profile, {kks.norm_key(THOCK): THOCK}, {})
        self.assertEqual(added, [])
        self.assertEqual(profile["devices"], [existing])

    def test_disconnesso_rimuove_solo_le_proprie(self):
        key = kks.norm_key(THOCK)
        profile = {"devices": [kks.make_entry(THOCK)]}
        added, removed, state = kks.plan(profile, {}, {key: THOCK})
        self.assertEqual((added, removed), ([], [key]))
        self.assertEqual(profile["devices"], [])
        self.assertEqual(state, {})

    def test_disconnesso_voce_a_mano_resta(self):
        key = kks.norm_key(THOCK)
        modified = dict(kks.make_entry(THOCK), ignore=True)
        profile = {"devices": [modified]}
        added, removed, state = kks.plan(profile, {}, {key: THOCK})
        self.assertEqual((added, removed), ([], []))
        self.assertEqual(profile["devices"], [modified])
        self.assertEqual(state, {})

    def test_senza_devices_crea_lista(self):
        profile = {}
        kks.plan(profile, {kks.norm_key(THOCK): THOCK}, {})
        self.assertEqual(len(profile["devices"]), 1)


class RunTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="kks-"))
        self.config = self.root / "karabiner.json"
        self.state = self.root / "state.json"
        self.cli = self.root / "fake-cli"
        self.config.write_text(json.dumps({
            "profiles": [
                {"name": "other", "selected": False, "devices": []},
                {"name": "Default profile", "selected": True, "devices": []},
            ],
            "global": {"keep": True},
        }))

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def fake_cli(self, devices=None, fail=False):
        if fail:
            self.cli.write_text("#!/bin/sh\necho boom >&2\nexit 1\n")
        else:
            payload = json.dumps([device(d) for d in (devices or [])])
            self.cli.write_text(f"#!/bin/sh\ncat <<'EOF'\n{payload}\nEOF\n")
        os.chmod(self.cli, 0o755)

    def selected(self) -> dict:
        cfg = json.loads(self.config.read_text())
        return next(p for p in cfg["profiles"] if p.get("selected"))

    def test_aggiunge_e_scrive_stato(self):
        self.fake_cli([THOCK, TKL])
        self.assertEqual(kks.run(self.cli, self.config, self.state), 0)
        self.assertEqual(self.selected()["devices"], [kks.make_entry(THOCK)])
        self.assertIn(kks.norm_key(THOCK), json.loads(self.state.read_text()))
        cfg = json.loads(self.config.read_text())
        self.assertEqual(cfg["global"], {"keep": True})
        self.assertEqual(cfg["profiles"][0]["devices"], [])

    def test_dry_run_non_scrive(self):
        self.fake_cli([THOCK])
        before = self.config.read_text()
        self.assertEqual(kks.run(self.cli, self.config, self.state, dry_run=True), 0)
        self.assertEqual(self.config.read_text(), before)
        self.assertFalse(self.state.exists())

    def test_disconnesso_rimuove(self):
        self.fake_cli([THOCK])
        kks.run(self.cli, self.config, self.state)
        self.fake_cli([])
        self.assertEqual(kks.run(self.cli, self.config, self.state), 0)
        self.assertEqual(self.selected()["devices"], [])
        self.assertEqual(json.loads(self.state.read_text()), {})

    def test_cli_fallito_non_tocca(self):
        self.fake_cli(fail=True)
        before = self.config.read_text()
        self.assertEqual(kks.run(self.cli, self.config, self.state), 0)
        self.assertEqual(self.config.read_text(), before)
        self.assertFalse(self.state.exists())

    def test_senza_profilo_selezionato(self):
        self.fake_cli([THOCK])
        self.config.write_text(json.dumps({"profiles": []}))
        self.assertEqual(kks.run(self.cli, self.config, self.state), 0)
        self.assertEqual(json.loads(self.config.read_text()), {"profiles": []})


class PlatformTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="kks-"))
        self.config = self.root / "karabiner.json"
        self.state = self.root / "state.json"
        self.cli = self.root / "fake-cli"
        payload = json.dumps([device(THOCK)])
        self.cli.write_text(f"#!/bin/sh\ncat <<'EOF'\n{payload}\nEOF\n")
        os.chmod(self.cli, 0o755)
        self.config.write_text(json.dumps({
            "profiles": [{"name": "p", "selected": True, "devices": []}],
        }))

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def args(self):
        return ["--cli", str(self.cli), "--config", str(self.config),
                "--state", str(self.state)]

    def test_su_linux_non_fa_nulla(self):
        self.assertFalse(kks.supported_platform() and sys.platform != "linux")
        before = self.config.read_text()
        err = io.StringIO()
        with mock.patch.object(sys, "platform", "linux"), \
                contextlib.redirect_stderr(err):
            rc = kks.main(self.args())
        self.assertEqual(rc, 0)
        self.assertEqual(self.config.read_text(), before)
        self.assertFalse(self.state.exists())
        self.assertIn("solo macOS", err.getvalue())

    def test_su_darwin_lavora(self):
        with mock.patch.object(sys, "platform", "darwin"):
            self.assertTrue(kks.supported_platform())
            rc = kks.main(self.args())
        self.assertEqual(rc, 0)
        self.assertIn(kks.norm_key(THOCK), json.loads(self.state.read_text()))
        cfg = json.loads(self.config.read_text())
        self.assertEqual(cfg["profiles"][0]["devices"], [kks.make_entry(THOCK)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
