#!/usr/bin/env python3
"""Проби політики shunya-bhumi-access-v0: захищені шляхи й відмова в записі."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

from policy_enforcement import PolicyBlocked, check_write, is_protected, load_policy, resolve_vault_path
import apply_vault_tags
import apply_vault_tags_v2


class ProtectedPathTests(unittest.TestCase):
    def test_genesis(self):
        self.assertTrue(is_protected("00-genesis/2026-01-01.md"))
        self.assertTrue(is_protected("00-genesis/вкладення/глибоко/файл.md"))
        self.assertFalse(is_protected("00-genesis-notes/x.md"))

    def test_journal_raw(self):
        self.assertTrue(is_protected("10-journal/raw/нотатка.md"))
        self.assertTrue(is_protected("10-journal/2026/03/raw/нотатка.md"))
        self.assertFalse(is_protected("10-journal/2026/03/нотатка.md"))

    def test_raw_observations_anywhere(self):
        self.assertTrue(is_protected("raw-observations/x.json"))
        self.assertTrue(is_protected("а/б/raw-observations/x.json"))
        self.assertFalse(is_protected("а/б/raw-observations-old/x.json"))

    def test_ordinary_note(self):
        self.assertFalse(is_protected("20-notes/ідея.md"))

    def test_windows_slashes(self):
        self.assertTrue(is_protected("00-genesis\\файл.md"))


class CheckWriteTests(unittest.TestCase):
    def test_blocks_protected(self):
        with self.assertRaises(PolicyBlocked):
            check_write("00-genesis/файл.md")

    def test_allows_with_owner_permission(self):
        check_write("00-genesis/файл.md", allow_protected=True)

    def test_allows_ordinary(self):
        check_write("20-notes/нотатка.md")

    def test_direct_foreign_path_blocked(self):
        """Прямий виклик check_write не приймає абсолютний, drive і UNC шлях."""
        for path in (
            "/etc/passwd",
            " /etc/passwd",
            "C:\\Windows\\system32\\x",
            "\\\\server\\share\\x",
        ):
            with self.subTest(path=path):
                with self.assertRaises(PolicyBlocked):
                    check_write(path)

    def test_direct_foreign_path_blocked_even_with_owner_permission(self):
        with self.assertRaises(PolicyBlocked):
            check_write("/etc/passwd", allow_protected=True)

    def test_direct_parent_traversal_blocked(self):
        with self.assertRaises(PolicyBlocked):
            check_write("../outside.md")


class PolicyShapeTests(unittest.TestCase):
    def test_policy_file(self):
        policy = load_policy()
        self.assertEqual(policy["policy_version"], "shunya-bhumi-access-v0")
        self.assertEqual(policy["failure_mode"], "BLOCKED")
        self.assertIn("00-genesis/**", policy["protected_paths"])
        self.assertTrue(policy["promotion_requires_explicit_owner_approval"])


class ScriptGuardTests(unittest.TestCase):
    def test_apply_blocks_protected_path(self):
        import apply_vault_tags as script

        with tempfile.TemporaryDirectory() as tmp:
            protected = os.path.join(tmp, "00-genesis", "x.md")
            os.makedirs(os.path.dirname(protected))
            original = "---\ntags: []\n---\nтіло\n"
            with open(protected, "w", encoding="utf-8") as handle:
                handle.write(original)

            old_vault, old_plan, old_argv = script.VAULT, script.plan, sys.argv
            script.VAULT = tmp
            script.plan = lambda: iter([(protected, [], ["тег"], {"tags": []}, "тіло\n", True)])
            sys.argv = ["apply_vault_tags.py", "--apply"]
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out):
                    script.main()
            finally:
                script.VAULT, script.plan, sys.argv = old_vault, old_plan, old_argv

            self.assertIn("BLOCKED", out.getvalue())
            with open(protected, encoding="utf-8") as handle:
                self.assertEqual(handle.read(), original)


class WrapperEscapeTests(unittest.TestCase):
    """Обидві обгортки не мають записати нічого поза канонічним коренем VAULT
    і нічого в захищений шлях. Усі проби — лише в TemporaryDirectory."""

    @staticmethod
    def _read(path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def _run_wrapper(self, module, vault_file, tmp):
        vault = os.path.join(tmp, "vault")
        sugg = os.path.join(tmp, "suggestions.jsonl")
        if module is apply_vault_tags:
            record = {"vault_file": vault_file, "suggested_tags": [{"concept": "atman"}]}
        else:
            record = {"vault_file": vault_file, "tags": [{"concept": "atman", "tier": "core"}]}
        with open(sugg, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        old = module.VAULT, module.SUGGESTIONS_FILE, sys.argv
        module.VAULT, module.SUGGESTIONS_FILE = vault, sugg
        sys.argv = [os.path.basename(module.__file__), "--apply"]
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                module.main()
        finally:
            module.VAULT, module.SUGGESTIONS_FILE, sys.argv = old
        return out.getvalue()

    def _fixture(self, tmp):
        vault = os.path.join(tmp, "vault")
        outside = os.path.join(tmp, "outside")
        os.makedirs(os.path.join(vault, "00-genesis"))
        os.makedirs(os.path.join(vault, "20-notes"))
        os.makedirs(outside)
        files = {
            "protected": os.path.join(vault, "00-genesis", "x.md"),
            "outside": os.path.join(outside, "target.md"),
            "ordinary": os.path.join(vault, "20-notes", "note.md"),
        }
        for path in files.values():
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("---\ntags: []\n---\nтіло\n")
        return vault, outside, files

    def test_parent_traversal_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                _vault, _outside, files = self._fixture(tmp)
                out = self._run_wrapper(module, "../outside/target.md", tmp)
                self.assertIn("BLOCKED", out)
                self.assertEqual(self._read(files["outside"]), "---\ntags: []\n---\nтіло\n")

    def test_absolute_path_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                _vault, _outside, files = self._fixture(tmp)
                out = self._run_wrapper(module, files["outside"], tmp)
                self.assertIn("BLOCKED", out)
                self.assertEqual(self._read(files["outside"]), "---\ntags: []\n---\nтіло\n")

    def test_drive_and_unc_paths_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            for bad in ("C:\\Windows\\x.md", "C:/Windows/x.md", "\\\\server\\share\\x.md", "//server/share/x.md"):
                with tempfile.TemporaryDirectory() as tmp:
                    _vault, _outside, _files = self._fixture(tmp)
                    out = self._run_wrapper(module, bad, tmp)
                    self.assertIn("BLOCKED", out, bad)

    def _symlink_or_skip(self, target, link):
        """Створити symlink; якщо система не дає — сказати про це вголос.

        Windows без Developer Mode чи прав адміністратора не дає створювати
        symlink (WinError 1314), і проба падала б із OSError ще до перевірки.
        Тоді чесно пропускаємо саме цю пробу з причиною, а не вдаємо, що
        перевірка пройшла: на Linux і macOS вона й далі виконується.
        """
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError) as error:
            raise unittest.SkipTest(f"symlink недоступний на цій системі: {error}") from error

    def test_symlink_outside_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                vault, _outside, files = self._fixture(tmp)
                self._symlink_or_skip(files["outside"], os.path.join(vault, "link.md"))
                out = self._run_wrapper(module, "link.md", tmp)
                self.assertIn("BLOCKED", out)
                self.assertEqual(self._read(files["outside"]), "---\ntags: []\n---\nтіло\n")

    def test_symlink_to_protected_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                vault, _outside, files = self._fixture(tmp)
                self._symlink_or_skip(files["protected"], os.path.join(vault, "alias.md"))
                out = self._run_wrapper(module, "alias.md", tmp)
                self.assertIn("BLOCKED", out)
                self.assertEqual(self._read(files["protected"]), "---\ntags: []\n---\nтіло\n")

    def test_mixed_case_protected_blocked(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                vault, _outside, _files = self._fixture(tmp)
                # На Windows 00-genesis і 00-GENESIS — та сама тека, тож
                # exist_ok=True: проба має йти в обох системах.
                os.makedirs(os.path.join(vault, "00-GENESIS"), exist_ok=True)
                upper = os.path.join(vault, "00-GENESIS", "x.md")
                with open(upper, "w", encoding="utf-8") as fh:
                    fh.write("---\ntags: []\n---\nтіло\n")
                out = self._run_wrapper(module, "00-GENESIS/x.md", tmp)
                self.assertIn("BLOCKED", out)
                self.assertEqual(self._read(upper), "---\ntags: []\n---\nтіло\n")

    def test_ordinary_note_inside_vault_is_written(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                _vault, _outside, files = self._fixture(tmp)
                out = self._run_wrapper(module, "20-notes/note.md", tmp)
                self.assertNotIn("BLOCKED", out)
                written = self._read(files["ordinary"])
                self.assertIn("atman", written)

    def test_allow_protected_never_escapes_vault(self):
        for module in (apply_vault_tags, apply_vault_tags_v2):
            with tempfile.TemporaryDirectory() as tmp:
                _vault, _outside, files = self._fixture(tmp)
                vault = os.path.join(tmp, "vault")
                sugg = os.path.join(tmp, "suggestions.jsonl")
                if module is apply_vault_tags:
                    record = {"vault_file": "../outside/target.md", "suggested_tags": [{"concept": "atman"}]}
                else:
                    record = {"vault_file": "../outside/target.md", "tags": [{"concept": "atman", "tier": "core"}]}
                with open(sugg, "w", encoding="utf-8") as fh:
                    fh.write(json.dumps(record) + "\n")
                old = module.VAULT, module.SUGGESTIONS_FILE, sys.argv
                module.VAULT, module.SUGGESTIONS_FILE = vault, sugg
                sys.argv = [os.path.basename(module.__file__), "--apply", "--allow-protected"]
                out = io.StringIO()
                try:
                    with contextlib.redirect_stdout(out):
                        module.main()
                finally:
                    module.VAULT, module.SUGGESTIONS_FILE, sys.argv = old
                self.assertIn("BLOCKED", out.getvalue())
                self.assertEqual(self._read(files["outside"]), "---\ntags: []\n---\nтіло\n")

    def test_resolve_vault_path_rejects_escape_and_accepts_inside(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = os.path.join(tmp, "vault")
            os.makedirs(os.path.join(vault, "20-notes"))
            os.makedirs(os.path.join(tmp, "outside"))
            outside = os.path.join(tmp, "outside", "x.md")
            with open(outside, "w", encoding="utf-8") as fh:
                fh.write("x")
            with self.assertRaises(PolicyBlocked):
                resolve_vault_path(vault, "../outside/x.md")
            with self.assertRaises(PolicyBlocked):
                resolve_vault_path(vault, outside)
            _target, rel = resolve_vault_path(vault, "20-notes/note.md")
            self.assertEqual(rel, "20-notes/note.md")


if __name__ == "__main__":
    unittest.main()
