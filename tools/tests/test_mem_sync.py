#!/usr/bin/env python3
"""Test esaustivi di mem-sync: fusione L2 (SQLite) e driver union della L1.

    python3 ~/.agents/tools/tests/test_mem_sync.py -v

Non tocca i dati veri: ogni test crea un sandbox in una directory temporanea
con una copia di `tools/mem-sync` e lo schema copiato dal DB reale (sola
lettura), così i test usano lo schema vero e non una copia che può derivare.

Copertura:

  L2 (fusione fra macchine)
    - roundtrip export/import senza perdite (fatti e link)
    - updated_at più recente vince, in entrambe le direzioni
    - l'ordine di import non cambia il risultato (commutatività)
    - pari updated_at con contenuti diversi: entrambi gli host scelgono lo stesso
    - cancellazione soft che propaga, e aggiornamento più recente che la batte
    - superseded_by che propaga
    - link come insieme (unione, nessun duplicato)
    - import idempotente
    - riga rotta ignorata senza fermare la sync
    - `_import_remote` legge tutti i memory/global*.ndjson di origin/main
    - `cmd_sync` non esegue operazioni git (un solo client: git-sync-rs)

  L1 (driver merge=union di git)
    - aggiunte nello stesso punto su due rami: rebase pulito, entrambe le righe
    - stessa riga modificata da entrambi: union tiene entrambe le versioni
    - cancellazione su un lato e altro lato intatto: la cancellazione passa
    - cancellazione contro modifica: vince la versione modificata
    - sezioni diverse: nessuna riga persa, nessun duplicato
    - merge --no-ff, non solo rebase
    - l'attributo viaggia con il clone (arriva dal tree, non dal config locale)
    - rebase idempotente
    - CONTROLLO NEGATIVO: senza l'attributo lo stesso caso va in conflitto
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

# Test isolati dal git dell'utente: niente hook globali (gitleaks, git-lfs),
# niente credenziali, niente core.hooksPath. Vale anche per i sottoprocessi git
# lanciati da mem-sync, che ereditano questo ambiente.
os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
os.environ["GIT_CONFIG_SYSTEM"] = os.devnull
os.environ["GIT_AUTHOR_NAME"] = os.environ["GIT_COMMITTER_NAME"] = "Test"
os.environ["GIT_AUTHOR_EMAIL"] = os.environ["GIT_COMMITTER_EMAIL"] = "test@example.invalid"

AGENTS = Path(__file__).resolve().parents[2]
SRC = AGENTS / "tools" / "mem-sync"
LIVE_DB = AGENTS / "memory" / "global.db"

# Tabelle di servizio di FTS5: le crea la CREATE VIRTUAL TABLE.
SHADOW = ("facts_fts_data", "facts_fts_idx", "facts_fts_config", "facts_fts_docsize")

T1 = "2026-01-01T00:00:00+00:00"
T2 = "2026-01-02T00:00:00+00:00"
T3 = "2026-01-03T00:00:00+00:00"


# ---------------------------------------------------------------- infrastruttura

def schema() -> list[str]:
    """DDL del DB reale, letto in sola lettura.

    Salta le tabelle di servizio di FTS5 e `sqlite_sequence`: le prime le crea
    la CREATE VIRTUAL TABLE, la seconda è riservata.
    """
    if not LIVE_DB.exists():
        raise RuntimeError(f"schema non disponibile: {LIVE_DB}")
    con = sqlite3.connect(f"file:{LIVE_DB}?mode=ro", uri=True)
    righe = con.execute(
        "SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY rowid"
    ).fetchall()
    con.close()
    ddl = [sql for nome, sql in righe
           if nome not in SHADOW and not nome.startswith("sqlite_")]
    if not any("CREATE TABLE facts" in s for s in ddl):
        raise RuntimeError("schema senza tabella facts: DB inatteso")
    return ddl


def sandbox(prefisso: str = "ms") -> Path:
    """Copia di mem-sync + DB con lo schema reale, in una dir temporanea."""
    root = Path(tempfile.mkdtemp(prefix=f"{prefisso}-"))
    (root / "tools").mkdir()
    (root / "memory").mkdir()
    shutil.copy2(SRC, root / "tools" / "mem-sync")
    con = sqlite3.connect(root / "memory" / "global.db")
    for stmt in schema():
        con.execute(stmt)
    con.commit()
    con.close()
    return root


def carica(root: Path):
    """Carica la copia di mem-sync del sandbox (senza estensione .py)."""
    nome = "memsync_" + hashlib.md5(str(root).encode()).hexdigest()[:8]
    loader = SourceFileLoader(nome, str(root / "tools" / "mem-sync"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(nome, loader))
    loader.exec_module(mod)
    return mod


def silenzio(func, *args, **kwargs):
    """Chiama func senza stamparne l'output di servizio."""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kwargs)


def scrittura(db: Path, sql: str, params: tuple = ()) -> None:
    con = sqlite3.connect(db)
    con.execute(sql, params)
    con.commit()
    con.close()


def fatto(db: Path, uid: str, body: str, updated_at: str = T1,
          deleted_at: str | None = None, superseded_by: str | None = None) -> None:
    h = hashlib.sha256(body.encode()).hexdigest()
    scrittura(db,
              "INSERT OR REPLACE INTO facts (uid,kind,title,body,tags,source,project,hash,"
              "created_at,updated_at,deleted_at,superseded_by) "
              "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
              (uid, "note", f"titolo {uid}", body, "", "", "", h,
               T1, updated_at, deleted_at, superseded_by))


def leggi(db: Path, uid: str):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    r = con.execute("SELECT * FROM facts WHERE uid=?", (uid,)).fetchone()
    con.close()
    return dict(r) if r else None


def conta(db: Path, tabella: str) -> int:
    con = sqlite3.connect(db)
    n = con.execute(f"SELECT count(*) FROM {tabella}").fetchone()[0]
    con.close()
    return n


def link(db: Path, da: str, a: str, relazione: str = "related") -> None:
    scrittura(db, "INSERT OR IGNORE INTO links (from_uid,to_uid,relation,created_at) "
                  "VALUES (?,?,?,?)", (da, a, relazione, T1))


def leggi_link(db: Path) -> set[tuple]:
    con = sqlite3.connect(db)
    out = set(con.execute("SELECT from_uid,to_uid,relation FROM links").fetchall())
    con.close()
    return out


def specchio(mod) -> list[dict]:
    """Scrive lo specchio della macchina e ne restituisce i record."""
    con = mod.connect()
    try:
        silenzio(mod.cmd_export, con)
    finally:
        con.close()
    return mod.read_mirror(mod.MIRROR)


def importa(mod, records: list[dict], sorgente: str = "altra") -> tuple[int, int]:
    con = mod.connect()
    try:
        return silenzio(mod.cmd_import, con, records, sorgente)
    finally:
        con.close()


# ---------------------------------------------------------------- L2: fusione

class FusioneL2(unittest.TestCase):
    """La memoria L2 di due host deve convergere, qualunque sia l'ordine."""

    def setUp(self):
        self.a = sandbox("a")
        self.b = sandbox("b")
        self.ma = carica(self.a)
        self.mb = carica(self.b)
        self.dba = self.a / "memory" / "global.db"
        self.dbb = self.b / "memory" / "global.db"

    def tearDown(self):
        shutil.rmtree(self.a, ignore_errors=True)
        shutil.rmtree(self.b, ignore_errors=True)

    def test_roundtrip_senza_perdite(self):
        fatto(self.dba, "u1", "corpo uno")
        fatto(self.dba, "u2", "corpo due")
        link(self.dba, "u1", "u2", "depends_on")
        importa(self.mb, specchio(self.ma))
        self.assertEqual(conta(self.dbb, "facts"), 2)
        self.assertEqual(leggi(self.dbb, "u1")["body"], "corpo uno")
        self.assertEqual(leggi_link(self.dbb), {("u1", "u2", "depends_on")})

    def test_updated_at_piu_recente_vince_da_a_a_b(self):
        fatto(self.dba, "u1", "nuovo", updated_at=T2)
        fatto(self.dbb, "u1", "vecchio", updated_at=T1)
        importa(self.mb, specchio(self.ma))
        self.assertEqual(leggi(self.dbb, "u1")["body"], "nuovo")

    def test_updated_at_piu_recente_vince_da_b_ad_a(self):
        fatto(self.dba, "u1", "vecchio", updated_at=T1)
        fatto(self.dbb, "u1", "nuovo", updated_at=T2)
        importa(self.ma, specchio(self.mb))
        self.assertEqual(leggi(self.dba, "u1")["body"], "nuovo")

    def test_ordine_di_import_non_conta(self):
        """Due record dello stesso uid: il risultato non dipende dall'ordine."""
        fatto(self.dba, "u1", "vecchio", updated_at=T1)
        fatto(self.dba, "u1", "nuovo", updated_at=T2)
        recs = specchio(self.ma)
        c = sandbox("c")
        try:
            mc = carica(c)
            importa(mc, recs)
            importa(mc, list(reversed(recs)))
            self.assertEqual(leggi(c / "memory" / "global.db", "u1")["body"], "nuovo")
        finally:
            shutil.rmtree(c, ignore_errors=True)

    def test_pari_data_converge_sullo_stesso_vincente(self):
        """Stesso uid, stesso updated_at, contenuti diversi: A→B == B→A."""
        fatto(self.dba, "u1", "corpo di A", updated_at=T1)
        fatto(self.dbb, "u1", "corpo di B", updated_at=T1)
        importa(self.mb, specchio(self.ma))
        importa(self.ma, specchio(self.mb))
        corpo_a = leggi(self.dba, "u1")["body"]
        corpo_b = leggi(self.dbb, "u1")["body"]
        self.assertEqual(corpo_a, corpo_b,
                         "con updated_at uguali i due host devono scegliere lo stesso")

    def test_cancellazione_soft_propaga(self):
        fatto(self.dba, "u1", "corpo", updated_at=T1, deleted_at=T2)
        importa(self.mb, specchio(self.ma))
        self.assertEqual(leggi(self.dbb, "u1")["deleted_at"], T2)

    def test_aggiornamento_piu_recente_batte_la_cancellazione(self):
        fatto(self.dba, "u1", "corpo", updated_at=T2, deleted_at=T2)
        fatto(self.dbb, "u1", "rivisto", updated_at=T3)
        importa(self.mb, specchio(self.ma))
        riga = leggi(self.dbb, "u1")
        self.assertEqual(riga["body"], "rivisto")
        self.assertIsNone(riga["deleted_at"])

    def test_superseded_by_propaga(self):
        fatto(self.dba, "u1", "corpo", updated_at=T2, superseded_by="u2")
        importa(self.mb, specchio(self.ma))
        self.assertEqual(leggi(self.dbb, "u1")["superseded_by"], "u2")

    def test_link_sono_insieme(self):
        fatto(self.dba, "u1", "a")
        fatto(self.dba, "u2", "b")
        fatto(self.dba, "u3", "c")
        link(self.dba, "u1", "u2")
        link(self.dbb, "u2", "u3")
        importa(self.mb, specchio(self.ma))
        importa(self.ma, specchio(self.mb))
        atteso = {("u1", "u2", "related"), ("u2", "u3", "related")}
        self.assertEqual(leggi_link(self.dba), atteso)
        self.assertEqual(leggi_link(self.dbb), atteso)

    def test_import_idempotente(self):
        fatto(self.dba, "u1", "corpo")
        recs = specchio(self.ma)
        importa(self.mb, recs)
        nuovo, aggiornato = importa(self.mb, recs)
        self.assertEqual((nuovo, aggiornato), (0, 0))

    def test_riga_rotta_ignorata(self):
        recs = [{"t": "fact"},
                {"t": "fact", "uid": ""},
                {"t": "fact", "uid": "u8", "body": "senza titolo", "updated_at": T1, "hash": "h"},
                {"t": "fact", "uid": "u9", "title": "t", "body": "ok",
                 "updated_at": T1, "hash": "h"}]
        importa(self.mb, recs)
        self.assertEqual(conta(self.dbb, "facts"), 1, "solo la riga completa entra")

    def test_specchio_vuoto_non_rompe(self):
        self.assertEqual(importa(self.mb, []), (0, 0))
        self.assertEqual(conta(self.dbb, "facts"), 0)

    def test_export_idempotente(self):
        fatto(self.dba, "u1", "corpo")
        specchio(self.ma)
        con = self.ma.connect()
        try:
            self.assertFalse(silenzio(self.ma.write_mirror, self.ma.build_mirror(con)),
                             "nessuna scrittura se il contenuto non cambia")
        finally:
            con.close()

    def test_cancellazione_hard_risorge(self):
        """Limite noto: il delete HARD non viaggia. Si usa il soft delete.

        Il test lo fissa perché la resurrection è una sorpresa costosa: se
        l'altra macchina ha ancora il fatto, il primo import lo riporta dentro.
        """
        fatto(self.dba, "u1", "corpo")
        importa(self.mb, specchio(self.ma))          # B ha il fatto
        scrittura(self.dba, "DELETE FROM facts WHERE uid=?", ("u1",))
        importa(self.mb, specchio(self.ma))          # A non ha nulla da dire
        self.assertEqual(conta(self.dbb, "facts"), 1)
        importa(self.ma, specchio(self.mb))          # B lo riporta indietro
        self.assertEqual(conta(self.dba, "facts"), 1, "il fatto rinasce su A")

    def test_link_non_si_rimuovono(self):
        """Limite noto: i link sono un insieme che cresce, non hanno tombstone."""
        fatto(self.dba, "u1", "a")
        fatto(self.dba, "u2", "b")
        link(self.dba, "u1", "u2")
        importa(self.mb, specchio(self.ma))
        scrittura(self.dbb, "DELETE FROM links WHERE from_uid=?", ("u1",))
        importa(self.mb, specchio(self.ma))          # il link torna su B
        self.assertIn(("u1", "u2", "related"), leggi_link(self.dbb))

    def test_specchio_e_per_host(self):
        self.assertEqual(self.ma.MIRROR.name, f"global.{self.ma.MOUNT}.ndjson")
        self.assertTrue(self.ma.MOUNT and "/" not in self.ma.MOUNT)

    def test_import_remote_legge_tutti_i_file(self):
        """`_import_remote` prende ogni global*.ndjson da origin/main."""
        self.ma.git("init", "-q", "-b", "main", check=True)
        self.ma.git("add", "-A", check=True)
        self.ma.git("-c", "user.name=T", "-c", "user.email=t@t",
                    "commit", "-q", "-m", "base", check=True)
        fatto(self.dba, "u1", "da A")
        specchio(self.ma)                       # memory/global.<host>.ndjson
        shutil.copy2(self.ma.MIRROR, self.a / "memory" / "global.altro.ndjson")
        self.ma.git("add", "-A", check=True)
        self.ma.git("-c", "user.name=T", "-c", "user.email=t@t",
                    "commit", "-q", "-m", "specchi", check=True)
        self.ma.git("update-ref", "refs/remotes/origin/main", "HEAD", check=True)
        con = self.mb.connect()
        try:
            # il repo è in A, il DB di destinazione è quello di B
            silenzio(self.ma._import_remote, con)
        finally:
            con.close()
        self.assertEqual(conta(self.dbb, "facts"), 1)

    def test_cmd_sync_non_tocca_git(self):
        """mem-sync scrive il file e basta: di git si occupa git-sync-rs."""
        self.ma.git("init", "-q", "-b", "main", check=True)
        fatto(self.dba, "u1", "corpo")
        con = self.ma.connect()
        try:
            silenzio(self.ma.cmd_sync, con)
        finally:
            con.close()
        self.assertTrue(self.ma.MIRROR.exists(), "lo specchio deve essere scritto")
        self.assertNotEqual(self.ma.git("log", "--oneline", check=False).returncode, 0,
                            "nessun commit: il sandbox non deve averne")


# ---------------------------------------------------------------- L1: union

class GitCase(unittest.TestCase):
    """Base con un repo git usa-e-getta e un MEMORY.md a una riga."""

    CON_ATTRIBUTO = True

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="l1-"))
        self.r = self.tmp / "repo"
        self.r.mkdir()
        self.g("init", "-q", "-b", "main")
        if self.CON_ATTRIBUTO:
            (self.r / ".gitattributes").write_text("memory/MEMORY.md merge=union\n")
        (self.r / "memory").mkdir()
        self.scrivi("- base\n")
        self.commit("base")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def g(self, *args, check=True):
        return subprocess.run(
            ["git", "-C", str(self.r), "-c", "user.name=T", "-c", "user.email=t@t",
             "-c", "core.hooksPath=/dev/null", *args],
            capture_output=True, text=True, check=check)

    def scrivi(self, testo: str) -> None:
        (self.r / "memory" / "MEMORY.md").write_text(testo)

    def leggi(self) -> str:
        return (self.r / "memory" / "MEMORY.md").read_text()

    def righe(self) -> list[str]:
        return [r for r in self.leggi().splitlines() if r.strip()]

    def commit(self, msg: str) -> None:
        self.g("add", "-A")
        self.g("commit", "-q", "-m", msg)

    def ramo(self, nome: str, contenuto: str) -> None:
        self.g("checkout", "-q", "-B", nome)
        self.scrivi(contenuto)
        self.commit(nome)

    def rebase(self, onto: str):
        return self.g("rebase", onto, check=False)

    def ramo_contro_main(self, contenuto_ramo: str, contenuto_main: str):
        """Prepara le due versioni e ribasa il RAMO su main (come git-sync-rs)."""
        self.ramo("ramo", contenuto_ramo)
        self.g("checkout", "-q", "main")
        self.scrivi(contenuto_main)
        self.commit("main")
        self.g("checkout", "-q", "ramo")
        return self.rebase("main")


class UnionL1(GitCase):
    """Il driver merge=union su memory/MEMORY.md."""

    def assert_pulito(self):
        self.assertNotIn("<<<<<<<", self.leggi())
        self.assertNotIn(">>>>>>>", self.leggi())
        self.assertEqual(self.g("status", "--porcelain").stdout.strip(), "",
                         "nessun file in conflitto dopo il rebase")

    def test_aggiunte_nello_stesso_punto(self):
        res = self.ramo_contro_main("- base\n- dal ramo\n", "- base\n- da main\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        self.assertIn("- dal ramo", self.righe())
        self.assertIn("- da main", self.righe())

    def test_stessa_riga_modificata_da_entrambi(self):
        res = self.ramo_contro_main("- X-ramo\n", "- X-main\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        self.assertIn("- X-main", self.righe())
        self.assertIn("- X-ramo", self.righe())

    def test_cancellazione_separata_da_una_modifica(self):
        """Hunk lontani: la cancellazione di un lato passa anche con union."""
        self.scrivi("- A\n- B\n- C\n")
        self.commit("tre righe")
        res = self.ramo_contro_main("- A\n- C\n", "- A\n- B\n- C\n- D\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        righe = self.righe()
        self.assertNotIn("- B", righe, "la cancellazione deve passare")
        self.assertIn("- D", righe)

    def test_cancellazione_contigua_a_una_modifica(self):
        """Limite noto di union: hunk adiacenti → tiene entrambe le versioni.

        Il test lo fissa di proposito: se un giorno il comportamento cambia
        (per esempio passando a un merge driver nostro) questo test fallisce e
        ci costringe a prenderne atto.
        """
        self.scrivi("- A\n- B\n")
        self.commit("due righe")
        res = self.ramo_contro_main("- A\n", "- A\n- B\n- C\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        righe = self.righe()
        self.assertIn("- B", righe, "hunk adiacente: union conserva la riga")
        self.assertIn("- C", righe)

    def test_cancellazione_contro_modifica(self):
        self.scrivi("- base\n- B\n")
        self.commit("due righe")
        self.ramo_contro_main("- base\n", "- base\n- B2\n")
        self.assert_pulito()
        self.assertIn("- B2", self.righe(), "vince la versione modificata")

    def test_sezioni_diverse_senza_duplicati(self):
        res = self.ramo_contro_main("- testa\n- base\n", "- base\n- coda\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        righe = self.righe()
        for attesa in ("- testa", "- base", "- coda"):
            self.assertEqual(righe.count(attesa), 1, f"{attesa} una sola volta")

    def test_merge_oltre_al_rebase(self):
        self.ramo("ramo", "- base\n- dal ramo\n")
        self.g("checkout", "-q", "main")
        self.scrivi("- base\n- da main\n")
        self.commit("main")
        res = self.g("merge", "--no-ff", "-m", "unione", "ramo", check=False)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assert_pulito()
        self.assertIn("- dal ramo", self.righe())
        self.assertIn("- da main", self.righe())

    def test_attributo_viaggia_con_il_clone(self):
        """L'attributo sta nel tree: un clone lo eredita senza config locale."""
        bare = self.tmp / "origin.git"
        subprocess.run(["git", "clone", "--bare", "-q", str(self.r), str(bare)], check=True)
        clone = self.tmp / "clone"
        subprocess.run(["git", "clone", "-q", str(bare), str(clone)], check=True)
        out = subprocess.run(["git", "-C", str(clone), "check-attr", "merge",
                              "memory/MEMORY.md"], capture_output=True, text=True, check=True)
        self.assertIn("union", out.stdout)

    def test_rebase_idempotente(self):
        self.ramo_contro_main("- base\n- dal ramo\n", "- base\n- da main\n")
        prima = self.leggi()
        self.rebase("main")                  # già allineato: non deve cambiare nulla
        self.assertEqual(self.leggi(), prima)
        self.assertEqual(self.g("status", "--porcelain").stdout.strip(), "")


class SenzaAttributo(GitCase):
    """Controllo negativo: senza `merge=union` lo stesso caso va in conflitto.

    Dimostra che la non-conflittualità dipende dall'attributo: se qualcuno lo
    toglie da `.gitattributes`, i test di `UnionL1` falliscono con i marker.
    """

    CON_ATTRIBUTO = False

    def test_senza_attributo_si_ferma(self):
        res = self.ramo_contro_main("- base\n- dal ramo\n", "- base\n- da main\n")
        self.assertNotEqual(res.returncode, 0, "senza attributo il rebase deve fallire")
        self.assertIn("<<<<<<<", self.leggi(), "e lasciare i marker di conflitto")


class AuditL2(unittest.TestCase):
    """mem-sync audit: cosa è un problema (exit 1) e cosa un avviso (exit 0)."""

    U1 = "aaaaaaaaaaaaaaaa"      # gli uid veri sono esadecimali: il regex dei marker lo pretende

    def setUp(self):
        self.a = sandbox("aud")
        self.ma = carica(self.a)
        self.db = self.a / "memory" / "global.db"
        self.l1 = self.ma.L1

    def tearDown(self):
        shutil.rmtree(self.a, ignore_errors=True)

    def sync_finto(self, messaggio: str = "specchio") -> None:
        """Esporta lo specchio e lo pubblica come origin/main."""
        if not (self.a / ".git").exists():
            self.ma.git("init", "-q", "-b", "main", check=True)
        con = self.ma.connect()
        try:
            silenzio(self.ma.cmd_export, con)
        finally:
            con.close()
        self.ma.git("add", "-A", check=True)
        self.ma.git("commit", "-q", "-m", messaggio, check=True)
        self.ma.git("update-ref", "refs/remotes/origin/main", "HEAD", check=True)

    def audit(self, **kw) -> int:
        con = self.ma.connect()
        try:
            return silenzio(self.ma.cmd_audit, con, **kw)
        finally:
            con.close()

    def scrivi_remoto(self, nome: str, records: list[dict]) -> None:
        righe = "\n".join(json.dumps(r, ensure_ascii=False) for r in records)
        (self.a / "memory" / nome).write_text(righe + "\n")
        self.ma.git("add", "-A", check=True)
        self.ma.git("commit", "-q", "-m", nome, check=True)
        self.ma.git("update-ref", "refs/remotes/origin/main", "HEAD", check=True)

    @staticmethod
    def record(uid: str, body: str, updated_at: str = T1) -> dict:
        return {"t": "fact", "uid": uid, "kind": "note", "title": "t", "body": body,
                "tags": "", "source": "", "project": "",
                "hash": hashlib.sha256(body.encode()).hexdigest(),
                "created_at": T1, "updated_at": updated_at,
                "deleted_at": None, "superseded_by": None}

    def coppia_ordinata(self):
        """Due corpi con lo stesso updated_at, dal vincitore al perdente."""
        a, b = "AAA", "ZZZ"
        ka = (hashlib.sha256(a.encode()).hexdigest(), a)
        kb = (hashlib.sha256(b.encode()).hexdigest(), b)
        return (a, b) if ka > kb else (b, a)

    def test_audit_pulito(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        self.l1.write_text(f"- **voce** — testo <!-- mem:{self.U1} -->\n")
        self.assertEqual(self.audit(), 0)

    def test_audit_marker_orfano(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        self.l1.write_text("- **voce** — testo <!-- mem:ffffffffffffffff -->\n")
        self.assertEqual(self.audit(), 1)

    def test_audit_marker_duplicato(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        self.l1.write_text(f"- **a** — x <!-- mem:{self.U1} -->\n"
                           f"- **b** — y <!-- mem:{self.U1} -->\n")
        self.assertEqual(self.audit(), 1)

    def test_audit_specchio_orfano(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        with self.ma.MIRROR.open("a") as fh:
            fh.write(json.dumps({"t": "fact", "uid": "bbbbbbbbbbbbbbbb",
                                 "hash": "h", "body": "x"}) + "\n")
        self.assertEqual(self.audit(), 1)

    def test_audit_divergenza_pari_data(self):
        vincente, perdente = self.coppia_ordinata()
        fatto(self.db, self.U1, perdente)                 # il DB NON ha il vincitore
        self.sync_finto()
        self.scrivi_remoto("global.altro.ndjson", [self.record(self.U1, vincente)])
        self.assertEqual(self.audit(), 1,
                         "stesso updated_at e contenuto diverso è una divergenza")

    def test_audit_db_gia_vincitore_non_e_divergenza(self):
        vincente, perdente = self.coppia_ordinata()
        fatto(self.db, self.U1, vincente)                 # il DB ha il vincitore
        self.sync_finto()
        self.scrivi_remoto("global.altro.ndjson", [self.record(self.U1, perdente)])
        self.assertEqual(self.audit(), 0,
                         "il merge sceglierebbe lo stesso vincitore: nessun problema")

    def test_audit_da_importare_e_avviso(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        self.scrivi_remoto("global.altro.ndjson",
                           [self.record("cccccccccccccccc", "altro")])
        self.assertEqual(self.audit(), 0, "un fatto da importare non è un errore")
        self.assertEqual(self.audit(strict=True), 1, "con --strict sì")

    def test_audit_link_orfano_e_avviso(self):
        fatto(self.db, self.U1, "corpo")
        self.sync_finto()
        link(self.db, self.U1, "fantasma")
        self.assertEqual(self.audit(), 0)
        self.assertEqual(self.audit(strict=True), 1)

    def test_audit_storia_trova_il_fatto_sparito(self):
        fatto(self.db, self.U1, "corpo")
        fatto(self.db, "bbbbbbbbbbbbbbbb", "effimero")
        self.sync_finto("con effimero")
        scrittura(self.db, "DELETE FROM facts WHERE uid=?", ("bbbbbbbbbbbbbbbb",))
        self.sync_finto("senza effimero")
        self.assertEqual(self.audit(), 0, "senza --storia il fatto sparito non si vede")
        self.assertEqual(self.audit(storia=True), 1, "con --storia sì")


if __name__ == "__main__":
    unittest.main(verbosity=2)
