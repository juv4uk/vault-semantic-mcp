#!/usr/bin/env python3
"""Виконання політики shunya-bhumi-access-v0 (policy/shunya-bhumi-access-v0.json).

Політика каже: захищені шляхи — read-only-unless-explicitly-authorized, а при
порушенні діє failure_mode BLOCKED; підвищені можливості (create, write)
потребують явного схвалення власника. Цей модуль — код, який це виконує:
`is_protected(шлях)` каже, чи шлях захищений, а `check_write(шлях)` відмовляє
(PolicyBlocked) у записі туди без явного дозволу.

Явний дозвіл власника — прапорець `--allow-protected` у apply_vault_tags.py і
apply_vault_tags_v2.py; він передається сюди як allow_protected=True.
"""
from __future__ import annotations

import json
import os
import posixpath
import re
from pathlib import Path

POLICY_PATH = Path(__file__).resolve().parent / "policy" / "shunya-bhumi-access-v0.json"
POLICY_NAME = "shunya-bhumi-access-v0"


class PolicyBlocked(PermissionError):
    """Запис відхилено політикою (failure_mode BLOCKED)."""


def load_policy(path: str | Path | None = None) -> dict:
    with open(path or POLICY_PATH, encoding="utf-8") as source:
        return json.load(source)


def _normalise(rel_path: str) -> str:
    """Канонічний вигляд relative path для порівняння з protected_paths.

    posixpath.normpath знімає «.» і «..» всередині шляху, casefold робить
    порівняння без уваги до регістру (на NTFS /mnt/c регістр не розрізняє,
    тож «00-GENESIS/…» — той самий захищений каталог; краще зайва відмова).
    """
    text = str(rel_path).replace("\\", "/").strip()
    if not text:
        return ""
    text = posixpath.normpath(text)
    while text.startswith("./"):
        text = text[2:]
    return text.lstrip("/").casefold()


def _compile(pattern: str) -> re.Pattern:
    parts = pattern.casefold().split("/")
    out = ["^"]
    for index, part in enumerate(parts):
        last = index == len(parts) - 1
        if part == "**":
            out.append(".*" if last else "(?:[^/]+/)*")
        else:
            out.append(re.escape(part).replace(r"\*", "[^/]*"))
            if not last:
                out.append("/")
    out.append("$")
    return re.compile("".join(out))


def is_protected(rel_path: str, policy: dict | None = None) -> bool:
    """Чи шлях (відносно сховища) належить до захищених політикою."""
    policy = policy or load_policy()
    text = _normalise(rel_path)
    return any(_compile(pattern).match(text) for pattern in policy["protected_paths"])


def vault_relative_path(target_path: str, vault_root: str) -> str:
    """Канонічний relative path цілі в межах кореня сховища.

    PolicyBlocked, якщо ціль (після realpath: symlink і «..» розкрито) лежить
    поза коренем. Fail-closed: будь-яка помилка нормалізації — відмова.
    """
    try:
        root = os.path.realpath(str(vault_root))
        target = os.path.realpath(str(target_path))
        if not root or os.path.commonpath([root, target]) != root:
            raise PolicyBlocked(
                f"ціль {target!r} поза коренем сховища {root!r}; "
                f"політика {POLICY_NAME}: запис поза VAULT заборонено"
            )
        return os.path.relpath(target, root).replace(os.sep, "/")
    except PolicyBlocked:
        raise
    except (OSError, ValueError) as error:
        raise PolicyBlocked(f"не вдалося нормалізувати шлях {target_path!r}: {error}") from error


def resolve_vault_path(vault_root: str, vault_file: str) -> tuple[str, str]:
    """(канонічна ціль, канонічний relative path) для vault_file із даних.

    Відхиляє абсолютні шляхи, літеру диска й UNC-префікс; решту розв'язує
    realpath і перевіряє, що ціль у межах кореня (symlink-компоненти назовні
    теж ловляться тут).
    """
    text = str(vault_file)
    if text.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", text):
        raise PolicyBlocked(
            f"vault_file {text!r} — абсолютний, drive або UNC шлях; "
            f"дозволено лише шлях відносно VAULT"
        )
    target = os.path.join(str(vault_root), text)
    rel = vault_relative_path(target, vault_root)
    return os.path.realpath(target), rel


def check_write(rel_path: str, *, allow_protected: bool = False, policy: dict | None = None) -> None:
    """Відмовити (PolicyBlocked) у записі в захищений шлях без явного дозволу."""
    policy = policy or load_policy()
    # Абсолютний, drive або UNC шлях — не шлях відносно сховища: _normalise
    # зрізав би косу риску чи літеру диска, і чужий шлях став би схожим на
    # звичайний відносний. Тому відмовляємо тут, до нормалізації, і навіть
    # тоді, коли власник дозволив захищені шляхи.
    raw = str(rel_path).strip()
    if raw.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", raw):
        raise PolicyBlocked(
            f"шлях {raw!r} — абсолютний, drive або UNC, а не шлях відносно сховища; "
            f"політика {POLICY_NAME}: {policy['failure_mode']}"
        )
    text = _normalise(rel_path)
    if text == ".." or text.startswith("../"):
        raise PolicyBlocked(
            f"шлях {str(rel_path)!r} виходить за корінь сховища; політика {POLICY_NAME}: {policy['failure_mode']}"
        )
    if is_protected(rel_path, policy) and not allow_protected:
        raise PolicyBlocked(
            f"захищений шлях {_normalise(rel_path)!r} "
            f"({policy['protected_path_behavior']}); політика {policy['policy_version']}: "
            f"{policy['failure_mode']}. Явний дозвіл власника — прапорець --allow-protected."
        )
