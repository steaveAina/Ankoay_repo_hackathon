"""Qualités des objets (Partie 2 — « Quelle qualité donner à un objet ? »).

On associe à chaque objet un score (sa « qualité ») selon deux critères :

    - par valeur   : qᵢ = vᵢ
    - par densité  : qᵢ = vᵢ / wᵢ

Pour comparer les scores d'une expérience à l'autre, on les ramène une fois
par instance dans l'intervalle [0, 1] par une normalisation min-max :

    q'ᵢ = (qᵢ − min q) / (max q − min q)

Si tous les scores sont égaux (max = min), on leur donne la même valeur 1,0.
Exception prévue par l'énoncé : la question 5 (cours_3) utilise les densités
BRUTES, non normalisées.
"""

from __future__ import annotations

from .instance import Instance


def qualite_valeur(instance: Instance) -> list[float]:
    """Score de chaque objet égal à sa valeur : qᵢ = vᵢ."""
    return [float(instance.valeur(i)) for i in range(instance.nombre_objets)]


def qualite_densite(instance: Instance) -> list[float]:
    """Score de chaque objet égal à sa densité : qᵢ = vᵢ / wᵢ (wᵢ > 0)."""
    return [instance.valeur(i) / instance.poids(i) for i in range(instance.nombre_objets)]


def normaliser_min_max(scores: list[float]) -> list[float]:
    """Ramène les scores dans [0, 1]. Si tous égaux, renvoie 1,0 pour chacun."""
    minimum = min(scores)
    maximum = max(scores)
    etendue = maximum - minimum
    if etendue == 0:
        return [1.0 for _ in scores]
    return [(q - minimum) / etendue for q in scores]
