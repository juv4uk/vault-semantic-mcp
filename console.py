"""Спільний UTF-8 вивід для сценаріїв сховища.

На Windows перенаправлений stdout/stderr (файл, канал, `|`) кодується в
cp1251, тож друк стрілки `→` чи українських лапок «…» валить скрипт
`UnicodeEncodeError` ще до результату. Сценарії, що друкують не-ASCII,
кличуть `utf8_console()` перед першим друком.

Зразок: `ukrainian-books/scripts/console.py`.
"""

from __future__ import annotations

import sys


def utf8_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
