#!/usr/bin/env python3
"""Test offline di `tools/ddctl`: payload, conversioni e rinnovo della credenziale.

    python3 ~/.agents/tools/tests/test_ddctl.py -v

Nessuna rete e nessun accesso a Datadog: `urlopen` e il DB sono simulati in una
directory temporanea, quindi i test girano anche senza MCP attivo.

Copertura:
  - to_api: snake_case -> camelCase, scarto di new_group_delay sui non multi-alert,
    passaggio di `silenced`, campi estranei ignorati
  - verify_payload: errori bloccanti (campi, tipo, soglie, tag, priorità) e avvisi
    non bloccanti (new_group_delay, host in minuscolo)
  - _parse_for: 30m / 2h / 1d e rifiuto delle forme ambigue
  - json_of / value_of / json_data: involucri di execute_code, control character,
    blocco JSON_DATA delle risposte tabellari
  - list_monitors: paginazione a 20, pagina finale vuota, risposta malformata
  - token/_refresh: rinnovo quando scade, nessun rinnovo quando è valido,
    confronto-e-scambio (non sovrascrive se un altro ha ruotato il refresh)
"""

import importlib.machinery
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
import urllib.error

TOOL = os.path.expanduser('~/.agents/tools/ddctl')
_spec = importlib.util.spec_from_file_location(
    'ddctl', TOOL, loader=importlib.machinery.SourceFileLoader('ddctl', TOOL)
)
ddctl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ddctl)


class FakeResponse:
    def __init__(self, payload: bytes):
        self._payload = payload

    def read(self):
        return self._payload


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, 'opencode.db')
        self._orig_db = ddctl.OPENCODE_DB
        ddctl.OPENCODE_DB = self.db
        c = sqlite3.connect(self.db)
        c.execute("create table credential (id text primary key, label text, value text)")
        c.commit()
        self.conn = c

    def tearDown(self):
        ddctl.OPENCODE_DB = self._orig_db
        self.conn.close()
        self.tmp.cleanup()

    def put_cred(self, access='A', refresh='R', expires_in=3600, label='datadog'):
        cred = {
            'type': 'oauth', 'access': access, 'refresh': refresh,
            'expires': int((time.time() + expires_in) * 1000),
            'metadata': {'client': {'client_id': 'client-1'}},
        }
        self.conn.execute("insert or replace into credential (id, label, value) values (?,?,?)",
                          ('cred_1', label, json.dumps(cred, separators=(',', ':'))))
        self.conn.commit()
        return cred

    def get_cred(self):
        return json.loads(self.conn.execute("select value from credential where id='cred_1'").fetchone()[0])


class TestToApi(unittest.TestCase):
    def test_conversion_and_drop_group_delay(self):
        payload = {
            'name': 'n', 'type': 'query alert', 'query': 'min(last_5m):min:m{host:X} < 1',
            'message': 'm', 'tags': ['a:b'], 'priority': 2,
            'options': {'thresholds': {'critical': 1}, 'notify_no_data': False,
                        'new_group_delay': 60, 'evaluation_delay': 60,
                        'renotify_interval': 0, 'silenced': {'*': None}},
        }
        body, notes = ddctl.to_api(payload)
        self.assertEqual(body['options']['notifyNoData'], False)
        self.assertEqual(body['options']['evaluationDelay'], 60)
        self.assertNotIn('newGroupDelay', body['options'])
        self.assertEqual(body['options']['silenced'], {'*': None})
        self.assertEqual(len(notes), 1)
        self.assertEqual(set(body) - {'name', 'type', 'query', 'message', 'tags', 'priority', 'options'}, set())

    def test_multi_alert_keeps_group_delay(self):
        payload = {'name': 'n', 'type': 'query alert',
                   'query': 'min(last_5m):min:m{*} by {host} < 1',
                   'options': {'thresholds': {'critical': 1}, 'new_group_delay': 60}}
        body, notes = ddctl.to_api(payload)
        self.assertEqual(body['options']['newGroupDelay'], 60)
        self.assertEqual(notes, [])


class TestVerify(unittest.TestCase):
    def base(self, **kw):
        payload = {'name': 'n', 'type': 'query alert', 'query': 'avg(last_5m):avg:m{host:X} < 1',
                   'tags': ['env:produzione'], 'priority': 2,
                   'options': {'thresholds': {'critical': 1}}}
        payload.update(kw)
        return payload

    def test_conforme(self):
        errors, warnings = ddctl.verify_payload(self.base())
        self.assertEqual((errors, warnings), ([], []))

    def test_campi_obbligatori(self):
        errors, _ = ddctl.verify_payload({'type': 'query alert'})
        self.assertIn('campo obbligatorio mancante: name', errors)
        self.assertIn('campo obbligatorio mancante: query', errors)

    def test_tipo_e_soglie(self):
        errors, _ = ddctl.verify_payload(self.base(type='process alert'))
        self.assertTrue(any('tipo non previsto' in e for e in errors))
        errors, _ = ddctl.verify_payload(self.base(options={}))
        self.assertIn('mancano options.thresholds', errors)

    def test_tag_e_priorita(self):
        errors, _ = ddctl.verify_payload(self.base(tags=['Tipo']))
        self.assertTrue(any('tag in formato inatteso' in e for e in errors))
        errors, _ = ddctl.verify_payload(self.base(priority=9))
        self.assertIn('priority deve stare fra 1 e 5', errors)

    def test_avvisi_non_bloccanti(self):
        errors, warnings = ddctl.verify_payload(
            self.base(options={'thresholds': {'critical': 1}, 'new_group_delay': 60},
                      query='min(last_5m):min:m{host:rmpv-lhubdgp01} < 1'))
        self.assertEqual(errors, [])
        self.assertTrue(any('new_group_delay' in w for w in warnings))
        self.assertTrue(any('minuscolo' in w for w in warnings))


class TestParseFor(unittest.TestCase):
    def test_durate(self):
        self.assertEqual(ddctl._parse_for('30m'), 1800)
        self.assertEqual(ddctl._parse_for('2h'), 7200)
        self.assertEqual(ddctl._parse_for('1d'), 86400)

    def test_rifiuta_forme_ambigue(self):
        with self.assertRaises(SystemExit):
            ddctl._parse_for('due ore')


class TestJsonHelpers(unittest.TestCase):
    def test_envelope_execute_code(self):
        resp = {'result': {'content': [{'type': 'text', 'text': '{"outcome":"success","value":{"id":7}}'}]}}
        self.assertEqual(ddctl.value_of(resp), {'id': 7})

    def test_control_character(self):
        resp = {'result': {'content': [{'type': 'text', 'text': '[{"name":"a\x01b"}]'}]}}
        self.assertEqual(ddctl.json_of(resp), [{'name': 'a\x01b'}])

    def test_blocco_json_data(self):
        txt = '<METADATA>x</METADATA>\n<JSON_DATA>\n[{"expression":"q"}]\n</JSON_DATA>'
        self.assertEqual(ddctl.json_data({'result': {'content': [{'type': 'text', 'text': txt}]}}),
                         '[{"expression":"q"}]')


class FakeSession:
    def __init__(self, pages):
        self.pages = list(pages)
        self.calls = []

    def call(self, tool, args):
        self.calls.append(args['start_at'])
        page = self.pages.pop(0)
        text = page if isinstance(page, str) else json.dumps(page)
        return {'result': {'content': [{'type': 'text', 'text': text}]}}


class TestListMonitors(unittest.TestCase):
    def test_pagina_a_20_e_coda(self):
        first = [{'id': i} for i in range(20)]
        sess = FakeSession([first, [{'id': 20}]])
        found = ddctl.list_monitors(sess, 'x')
        self.assertEqual(len(found), 21)
        self.assertEqual(sess.calls, [0, 20])

    def test_pagina_finale_vuota_non_e_errore(self):
        first = [{'id': i} for i in range(20)]
        sess = FakeSession([first, ''])
        self.assertEqual(len(ddctl.list_monitors(sess, 'x')), 20)

    def test_risposta_malformata(self):
        sess = FakeSession(['non json'])
        with self.assertRaises(SystemExit):
            ddctl.list_monitors(sess, 'x')


class TestToken(Base):
    def test_token_valido_non_rinnova(self):
        self.put_cred(access='VECCHIO', expires_in=3600)
        self.assertEqual(ddctl.token(), 'VECCHIO')

    def test_token_in_scadenza_rinnova_e_scrive(self):
        self.put_cred(access='VECCHIO', refresh='R1', expires_in=10)
        orig = ddctl.urllib.request.urlopen
        ddctl.urllib.request.urlopen = lambda *a, **k: FakeResponse(
            json.dumps({'access_token': 'NUOVO', 'refresh_token': 'R2', 'expires_in': 3600}).encode())
        try:
            self.assertEqual(ddctl.token(), 'NUOVO')
        finally:
            ddctl.urllib.request.urlopen = orig
        cred = self.get_cred()
        self.assertEqual(cred['access'], 'NUOVO')
        self.assertEqual(cred['refresh'], 'R2')
        self.assertNotIn('_seen', json.dumps(cred))

    def test_confronto_e_scambio_non_sovrascrive(self):
        """Se l'app ha ruotato il refresh nel frattempo, il nostro valore non vince."""
        self.put_cred(access='VECCHIO', refresh='R1', expires_in=10)

        def rotating(*a, **k):
            # simula l'app che scrive una credenziale nuova mentre noi rinnoviamo
            self.put_cred(access='APP', refresh='R-APP', expires_in=3600)
            return FakeResponse(json.dumps({'access_token': 'MIO', 'refresh_token': 'R2', 'expires_in': 3600}).encode())

        orig = ddctl.urllib.request.urlopen
        ddctl.urllib.request.urlopen = rotating
        try:
            ddctl.token()
        finally:
            ddctl.urllib.request.urlopen = orig
        cred = self.get_cred()
        self.assertEqual(cred['refresh'], 'R-APP', 'la credenziale dell\'app non va sovrascritta')
        self.assertEqual(cred['access'], 'APP')

    def test_refresh_rifiutato_esce_con_errore(self):
        self.put_cred(expires_in=10)

        def boom(*a, **k):
            raise urllib.error.HTTPError('u', 400, 'invalid_grant', {}, None)

        orig = ddctl.urllib.request.urlopen
        ddctl.urllib.request.urlopen = boom
        try:
            with self.assertRaises(SystemExit):
                ddctl.token()
        finally:
            ddctl.urllib.request.urlopen = orig

    def test_credenziale_assente(self):
        with self.assertRaises(SystemExit):
            ddctl._row()


if __name__ == '__main__':
    unittest.main(verbosity=2)
