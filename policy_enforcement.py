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
    text = str(rel_path).replace("\\", "/").strip()
    while text.startswith("./"):
        text = text[2:]
    return text.lstrip("/")


def _compile(pattern: str) -> re.Pattern:
    parts = pattern.split("/")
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


def check_write(rel_path: str, *, allow_protected: bool = False, policy: dict | None = None) -> None:
    """Відмовити (PolicyBlocked) у записі в захищений шлях без явного дозволу."""
    policy = policy or load_policy()
    if is_protected(rel_path, policy) and not allow_protected:
        raise PolicyBlocked(
            f"захищений шлях {_normalise(rel_path)!r} "
            f"({policy['protected_path_behavior']}); політика {policy['policy_version']}: "
            f"{policy['failure_mode']}. Явний дозвіл власника — прапорець --allow-protected."
        )
