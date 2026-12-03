"""Règle de choix d'un objet parmi des candidats (Partie 1, question 2).

Pour la Partie 1, la seule règle est le **tirage uniforme** : chaque candidat
a la même probabilité d'être choisi.

Ce module est conçu pour être étendu aux parties suivantes (glouton, softmax)
sans modifier le reste du code : il suffira d'y ajouter de nouvelles fonctions
de la même forme `(candidats, rng, ...) -> indice`, utilisables comme
« politique de choix » par `tentative`.
"""

from __future__ import annotations

import random
from collections.abc import Sequence


def choisir(candidats: Sequence[int], rng: random.Random) -> int:
    """Tire uniformément un indice parmi les candidats.

    `candidats` est la liste (non vide) des indices admissibles. `rng` est un
    générateur pseudo-aléatoire initialisé par une graine, pour garantir la
    reproductibilité des expériences. Un seul tirage est consommé par appel.
    """
    if not candidats:
        raise ValueError("Aucun candidat : impossible de choisir un objet.")
    return rng.choice(candidats)
