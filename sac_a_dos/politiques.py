"""Règles de choix pondérées (Partie 2 — « Du score au tirage »).

Étend la règle de choix de la Partie 1 (tirage uniforme) à deux nouvelles
règles, pilotées par les scores des objets et une température T :

    - Glouton (T = 0) : on tire uniformément parmi les objets admissibles
      dont le score est maximal.
    - Softmax (T > 0) : on applique la fonction softmax aux scores des objets
      admissibles, puis on tire selon la distribution obtenue.

Softmax à la température T, sur l'ensemble F des candidats admissibles :

    m   = max_{j∈F} qⱼ
    aᵢ  = exp( (qᵢ − m) / T )
    Pᵢ  = aᵢ / Σ_{j∈F} aⱼ

Le retrait du maximum m avant l'exponentielle évite tout débordement
numérique sans changer les probabilités.

Ces règles s'emboîtent dans `tentative` / `solveur_a_budget` via une
« politique de choix » `(candidats, rng) -> indice` construite par les
fabriques en bas de fichier. Le cœur de la Partie 1 n'est pas modifié.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence

from .instance import Instance
from .qualites import normaliser_min_max, qualite_densite, qualite_valeur
from .tentative import PolitiqueChoix
from .tirage import choisir


# --- Choix élémentaires ----------------------------------------------------


def choisir_glouton(candidats: Sequence[int], scores: Sequence[float],
                    rng: random.Random) -> int:
    """Tire uniformément parmi les candidats de score maximal (cas T = 0)."""
    meilleur = max(scores[j] for j in candidats)
    gagnants = [j for j in candidats if scores[j] == meilleur]
    return choisir(gagnants, rng)


def distribution_softmax(candidats: Sequence[int], scores: Sequence[float],
                         temperature: float) -> list[float]:
    """Renvoie les probabilités Pᵢ du softmax, alignées sur `candidats`."""
    if temperature <= 0:
        raise ValueError("La température doit être strictement positive pour le softmax.")
    m = max(scores[j] for j in candidats)
    poids = [math.exp((scores[j] - m) / temperature) for j in candidats]
    total = sum(poids)
    return [a / total for a in poids]


def choisir_softmax(candidats: Sequence[int], scores: Sequence[float],
                    temperature: float, rng: random.Random) -> int:
    """Tire un candidat selon le softmax de ses scores (cas T > 0).

    Un seul tirage `u` dans [0, 1[ est consommé, puis on parcourt les
    probabilités cumulées et on renvoie le premier candidat dont le cumul
    dépasse strictement `u`. Si les arrondis empêchent tout dépassement, on
    renvoie le dernier candidat.
    """
    probabilites = distribution_softmax(candidats, scores, temperature)
    u = rng.random()
    cumul = 0.0
    for indice_candidat, j in enumerate(candidats):
        cumul += probabilites[indice_candidat]
        if cumul > u:
            return j
    return candidats[-1]


def choisir_pondere(candidats: Sequence[int], scores: Sequence[float],
                    temperature: float, rng: random.Random) -> int:
    """Règle de choix unifiée : glouton si T = 0, softmax si T > 0."""
    if temperature == 0:
        return choisir_glouton(candidats, scores, rng)
    return choisir_softmax(candidats, scores, temperature, rng)


# --- Construction des scores d'une instance --------------------------------


def scores_valeur(instance: Instance, normaliser: bool = True) -> list[float]:
    """Scores « par valeur » de l'instance, normalisés par défaut."""
    q = qualite_valeur(instance)
    return normaliser_min_max(q) if normaliser else q


def scores_densite(instance: Instance, normaliser: bool = True) -> list[float]:
    """Scores « par densité » de l'instance, normalisés par défaut."""
    q = qualite_densite(instance)
    return normaliser_min_max(q) if normaliser else q


# --- Fabriques de politiques de choix --------------------------------------


def politique_uniforme() -> PolitiqueChoix:
    """Politique de la Partie 1 : tirage uniforme (ne dépend pas des scores)."""
    def _politique(candidats: Sequence[int], rng: random.Random) -> int:
        return choisir(candidats, rng)
    return _politique


def politique_ponderee(scores: Sequence[float], temperature: float) -> PolitiqueChoix:
    """Politique glouton (T = 0) ou softmax (T > 0) à partir de scores fixés."""
    def _politique(candidats: Sequence[int], rng: random.Random) -> int:
        return choisir_pondere(candidats, scores, temperature, rng)
    return _politique
