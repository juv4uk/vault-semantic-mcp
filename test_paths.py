"""Проба-свідок: у сценаріях немає сталих шляхів машини.

Доти шляхи вказували на теку машини, де код писали:
`/home/agents/GitHub/vault-semantic-mcp/...`. На іншій машині (і на Windows
власника) такого шляху немає, тож сценарій падав до першого рядка роботи.

Проба червоніє, щойно хтось знову впише сталий шлях, і перевіряє, що
`paths.ROOT` справді вказує на теку сховища.
"""

from __future__ import annotations

import importlib
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import paths


class PathsTests(unittest.TestCase):
    def test_no_machine_paths_left(self):
        offenders = []
        for path in sorted(ROOT.glob("*.py")) + sorted(ROOT.glob("*.sh")):
            if path.name == Path(__file__).name:
                continue
            text = path.read_text(encoding="utf-8")
            if "/home/agents" in text and path.name != "paths.py":
                offenders.append(path.name)
        self.assertEqual([], offenders, "сталий шлях машини: беріть paths.ROOT")

    def test_root_is_the_repository_directory(self):
        self.assertTrue((paths.ROOT / "config.json").is_file())
        self.assertTrue((paths.ROOT / "paths.py").is_file())
        self.assertEqual(paths.GITHUB, paths.ROOT.parent)

    def test_shiva_sutras_can_be_moved_by_environment(self):
        old = os.environ.get("SHIVA_SUTRAS")
        os.environ["SHIVA_SUTRAS"] = str(ROOT / "external-sources")
        try:
            moved = importlib.reload(paths)
            self.assertEqual(moved.SHIVA_SUTRAS, ROOT / "external-sources")
        finally:
            if old is None:
                os.environ.pop("SHIVA_SUTRAS", None)
            else:
                os.environ["SHIVA_SUTRAS"] = old
            importlib.reload(paths)

    def test_every_script_that_uses_root_imports_paths(self):
        offenders = []
        for path in sorted(ROOT.glob("*.py")):
            text = path.read_text(encoding="utf-8")
            if ("str(ROOT" in text or "str(SHIVA_SUTRAS" in text) and "from paths import" not in text:
                offenders.append(path.name)
        self.assertEqual([], offenders)


if __name__ == "__main__":
    unittest.main()
