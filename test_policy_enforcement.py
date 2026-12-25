#!/usr/bin/env python3
"""Проби політики shunya-bhumi-access-v0: захищені шляхи й відмова в записі."""
import contextlib
import io
import os
import sys
import tempfile
import unittest

from policy_enforcement import PolicyBlocked, check_write, is_protected, load_policy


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


if __name__ == "__main__":
    unittest.main()
