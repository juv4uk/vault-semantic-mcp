#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Проби до sanskrit_transliteration.py: круговий обіг IAST ↔ SLP1 ↔ деванагарі.

Запуск: python3 test_sanskrit_transliteration.py
"""
from __future__ import annotations

import unittest

import sanskrit_transliteration as t


class RoundTrip(unittest.TestCase):
    def test_retroflex_la_survives_round_trip(self) -> None:
        self.assertEqual(t.deva_to_slp1("ळ"), "La")
        self.assertEqual(t.slp1_to_iast("L"), "ḷ")
        self.assertEqual(t.slp1_to_iast(t.deva_to_slp1("ळ")), "ḷa")

    def test_word_with_retroflex_la(self) -> None:
        self.assertEqual(t.slp1_to_iast(t.deva_to_slp1("कमळ")), "kamaḷa")

    def test_other_letters_unchanged(self) -> None:
        self.assertEqual(t.slp1_to_iast(t.deva_to_slp1("संस्कृतम्")), "saṃskṛtam")


if __name__ == "__main__":
    unittest.main(verbosity=2)
