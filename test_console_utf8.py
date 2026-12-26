"""Проба-свідок: lookup_concept.py не падає на Windows через кодування виводу.

Власник працює на Windows. Там перенаправлений stdout (файл, канал, `|`)
кодується в cp1251, і друк стрілки `→` чи українських лапок «…» валить
скрипт `UnicodeEncodeError` ще до результату. Проба запускає справжній
скрипт із `PYTHONIOENCODING=cp1251` на маленькому підставному sidecar-і
й вимагає код 0 і ту саму стрілку у виводі.

Запуск: python3 test_console_utf8.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class LookupConceptConsoleTests(unittest.TestCase):
    def test_file_mode_survives_cp1251_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            ksetra = Path(tmp) / "ksetra"
            ksetra.mkdir()
            record = {
                "corpus_file": "a-test.md",
                "status": "semantic-suggest",
                "suggested_tags": [{"concept": "anumāna", "sim": 0.5}],
            }
            (ksetra / "corpus_semantic_tags.suggestions.jsonl").write_text(
                json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            env = dict(os.environ, SHIVA_SUTRAS=tmp, PYTHONIOENCODING="cp1251")
            proc = subprocess.run(
                [sys.executable, str(HERE / "lookup_concept.py"), "--file", "a"],
                env=env,
                capture_output=True,
            )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace")[-2000:])
        self.assertIn("→", proc.stdout.decode("utf-8", "replace"))


class ConsoleHelperTests(unittest.TestCase):
    def test_utf8_console_switches_a_cp1251_stream_to_utf8(self):
        import io
        import console as console_module

        original_out, original_err = sys.stdout, sys.stderr
        stream = io.TextIOWrapper(io.BytesIO(), encoding="cp1251", errors="strict")
        try:
            sys.stdout = stream
            console_module.utf8_console()
            self.assertEqual(sys.stdout.encoding.lower(), "utf-8")
            print("→ «так»")  # не падає на стрілці й лапках
        finally:
            sys.stdout = original_out
            sys.stderr = original_err

    def test_experiment_script_enables_utf8_before_its_first_print(self):
        text = (HERE / "experiment_devanagari_anchors.py").read_text(encoding="utf-8")
        self.assertIn("utf8_console()", text)
        self.assertLess(text.index("utf8_console()"), text.index("print("))


if __name__ == "__main__":
    unittest.main()
