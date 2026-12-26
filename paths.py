"""Шляхи сховища — відносно теки, де лежить сам код.

Доти в сценаріях стояли сталі шляхи машини, де їх писали:
`/home/agents/GitHub/vault-semantic-mcp/...`. На будь-якій іншій машині
(і на Windows власника) такий шлях не існує, тож сценарій падав ще до
першого рядка роботи. Тут шляхи рахуються від теки сховища.

Сусіднє сховище `shiva-sutras` лежить поруч, у тій самій теці. Якщо в
тебе воно деінде — задай `SHIVA_SUTRAS` у середовищі.
"""

from __future__ import annotations

import os
from pathlib import Path

# Тека цього сховища (там, де цей файл).
ROOT = Path(__file__).resolve().parent

# Тека, у якій лежать сховища власника поруч.
GITHUB = ROOT.parent

SHIVA_SUTRAS = Path(os.environ.get("SHIVA_SUTRAS", GITHUB / "shiva-sutras"))
