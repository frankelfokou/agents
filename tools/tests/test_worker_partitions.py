#!/usr/bin/env python3
"""Test del gate `worker-partitions`.

    python3 ~/.agents/tools/tests/test_worker_partitions.py -v

Copre: manifest (commenti, errori di formato), indipendenza per file e per
pattern, dipendenze statiche (Python relativo/assoluto, TS relativo, menzione
testuale), contesto `builder`, e `verify` sui path cambiati (dentro, nuovo che
cade nel glob, fuori partizione).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "worker-partitions")
BASE = "/tmp/opencode" if os.path.isdir("/tmp/opencode") else None


class Sandbox:
    def __init__(self, files: dict[str, str]):
        self.root = tempfile.mkdtemp(prefix="worker-partitions-", dir=BASE)
        for rel, content in files.items():
            path = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)

    def manifest(self, text: str) -> str:
        path = os.path.join(self.root, "partitions.tsv")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def run(self, *args: str, stdin: str | None = None,
            manifest: str | None = None) -> subprocess.CompletedProcess:
        cmd = [sys.executable, TOOL, *args]
        if manifest is not None:
            cmd.append(manifest)
        return subprocess.run(
            cmd, cwd=self.root, capture_output=True, text=True, input=stdin,
            timeout=60,
        )

    def cleanup(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


class CheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.sb: Sandbox | None = None

    def tearDown(self) -> None:
        if self.sb:
            self.sb.cleanup()

    def check(self, files: dict[str, str], manifest: str):
        self.sb = Sandbox(files)
        m = self.sb.manifest(manifest)
        return self.sb.run("check", manifest=m)

    # --- classi valide -----------------------------------------------------

    def test_independent_contexts_ok(self):
        r = self.check(
            {"a/x.py": "X = 1\n", "b/y.py": "Y = 2\n"},
            "C1\ta/**\nC2\tb/**\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok indipendenti: 2 contesti", r.stdout)

    def test_internal_import_is_not_a_conflict(self):
        r = self.check(
            {"a/x.py": "from a.z import Z\n", "a/z.py": "Z = 1\n"},
            "C1\ta/**\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_comments_and_blank_lines_ignored(self):
        r = self.check(
            {"a/x.py": "X = 1\n", "b/y.py": "Y = 2\n"},
            "# commento\n\nC1\ta/**\tpython3 -m unittest\nC2\tb/**\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_shared_readonly_file_not_owned_is_ok(self):
        r = self.check(
            {"a/x.py": "DATA = 'common/data.json'\n",
             "b/y.py": "DATA = 'common/data.json'\n",
             "common/data.json": "{}\n"},
            "C1\ta/**\nC2\tb/**\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_builder_context_disjoint_ok(self):
        r = self.check(
            {"a/x.py": "X = 1\n", "b/y.py": "Y = 2\n",
             "tasks.md": "- [ ] a\n"},
            "C1\ta/**\nC2\tb/**\nbuilder\ttasks.md\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    # --- conflitti ---------------------------------------------------------

    def test_shared_file_is_conflict(self):
        r = self.check(
            {"a/x.py": "X = 1\n", "b/y.py": "Y = 2\n"},
            "C1\ta/**\nC2\tb/**\nC1\ta/x.py\nC2\ta/x.py\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("file condiviso `a/x.py`", r.stderr)

    def test_nested_patterns_overlap(self):
        r = self.check(
            {"src/a/x.py": "X = 1\n", "src/b/y.py": "Y = 2\n"},
            "C1\tsrc/**\nC2\tsrc/b/**\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("pattern sovrapposti", r.stderr)

    def test_python_relative_import_conflict(self):
        r = self.check(
            {"a/x.py": "from .z import Z\n", "b/y.py": "Y = 2\n",
             "a/z.py": "Z = 1\n"},
            "C1\ta/x.py\nC2\ta/z.py\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("dipendenza", r.stderr)

    def test_python_absolute_import_with_package_root(self):
        r = self.check(
            {"src/app/a.py": "from app import b\n",
             "src/app/b.py": "B = 1\n"},
            "C1\tsrc/app/a.py\nC2\tsrc/app/b.py\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("dipendenza", r.stderr)

    def test_ts_relative_import_conflict(self):
        r = self.check(
            {"a/x.ts": "import { y } from './y'\n",
             "b/y.ts": "export const y = 1\n"},
            "C1\ta/**\nC2\tb/**\n",
        )
        self.assertEqual(r.returncode, 0, r.stderr)  # './y' interno al contesto

    def test_ts_cross_context_import_conflict(self):
        r = self.check(
            {"a/x.ts": "import { y } from '../b/y'\n",
             "b/y.ts": "export const y = 1\n"},
            "C1\ta/**\nC2\tb/**\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("dipendenza", r.stderr)

    def test_markdown_mention_is_conflict(self):
        r = self.check(
            {"a/doc.md": "Vedi `b/impl.py` per i dettagli\n",
             "b/impl.py": "X = 1\n"},
            "C1\ta/doc.md\nC2\tb/impl.py\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("dipendenza", r.stderr)

    def test_builder_file_referenced_by_worker_is_conflict(self):
        r = self.check(
            {"a/x.py": "NOTE = 'tasks.md'\n", "tasks.md": "- [ ] a\n"},
            "C1\ta/**\nbuilder\ttasks.md\n",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("`builder`", r.stderr)

    def test_empty_glob_is_manifest_error(self):
        r = self.check({"a/x.py": "X = 1\n"}, "C1\tnonexistent/**\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("non corrisponde a nessun file", r.stderr)

    def test_malformed_manifest_line(self):
        r = self.check({"a/x.py": "X = 1\n"}, "C1 solo-un-campo\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("colonne TAB", r.stderr)

    def test_empty_manifest(self):
        r = self.check({"a/x.py": "X = 1\n"}, "# niente\n\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("manifest vuoto", r.stderr)

    # --- verify ------------------------------------------------------------

    def verify(self, files, manifest, changed: list[str]):
        self.sb = Sandbox(files)
        m = self.sb.manifest(manifest)
        return self.sb.run("verify", "--changed", *changed, manifest=m)

    def test_verify_paths_inside_one_partition(self):
        r = self.verify({"a/x.py": "", "b/y.py": ""}, "C1\ta/**\nC2\tb/**\n",
                        ["a/x.py", "b/y.py"])
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_verify_new_file_matching_glob_is_ok(self):
        r = self.verify({"a/x.py": "", "b/y.py": ""}, "C1\ta/**\nC2\tb/**\n",
                        ["a/nuovo.py"])
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_verify_path_outside_partitions(self):
        r = self.verify({"a/x.py": "", "b/y.py": ""}, "C1\ta/**\nC2\tb/**\n",
                        ["c/altro.py"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("FUORI PARTIZIONE", r.stderr)

    def test_verify_from_stdin(self):
        self.sb = Sandbox({"a/x.py": "", "b/y.py": ""})
        m = self.sb.manifest("C1\ta/**\nC2\tb/**\n")
        r = self.sb.run("verify", "--changed", "--root", self.sb.root,
                        manifest=m, stdin="a/x.py\nb/y.py\n")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
