from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence

from .instance import Instance
from .qualites import normaliser_min_max, qualite_densite, qualite_valeur
from .tentative import PolitiqueChoix
from .tirage import choisir



def choisir_glouton(candidats: Sequence[int], scores: Sequence[float],
                    rng: random.Random) -> int:
    meilleur = max(scores[j] for j in candidats)
    gagnants = [j for j in candidats if scores[j] == meilleur]
    return choisir(gagnants, rng)


def distribution_softmax(candidats: Sequence[int], scores: Sequence[float],
                         temperature: float) -> list[float]:
    if temperature <= 0:
        raise ValueError("La température doit être strictement positive pour le softmax.")
    m = max(scores[j] for j in candidats)
    poids = [math.exp((scores[j] - m) / temperature) for j in candidats]
    total = sum(poids)
    return [a / total for a in poids]


def choisir_softmax(candidats: Sequence[int], scores: Sequence[float],
                    temperature: float, rng: random.Random) -> int:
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
    if temperature == 0:
        return choisir_glouton(candidats, scores, rng)
    return choisir_softmax(candidats, scores, temperature, rng)


def scores_valeur(instance: Instance, normaliser: bool = True) -> list[float]:
    q = qualite_valeur(instance)
    return normaliser_min_max(q) if normaliser else q


def scores_densite(instance: Instance, normaliser: bool = True) -> list[float]:
    q = qualite_densite(instance)
    return normaliser_min_max(q) if normaliser else q


def politique_uniforme() -> PolitiqueChoix:
    def _politique(candidats: Sequence[int], rng: random.Random) -> int:
        return choisir(candidats, rng)
    return _politique


def politique_ponderee(scores: Sequence[float], temperature: float) -> PolitiqueChoix:
    def _politique(candidats: Sequence[int], rng: random.Random) -> int:
        return choisir_pondere(candidats, scores, temperature, rng)
    return _politique
