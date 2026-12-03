

from __future__ import annotations

import random
from collections.abc import Sequence


def choisir(candidats: Sequence[int], rng: random.Random) -> int:
  
    if not candidats:
        raise ValueError("Aucun candidat : impossible de choisir un objet.")
    return rng.choice(candidats)
