from __future__ import annotations

from .instance import Instance


def qualite_valeur(instance: Instance) -> list[float]:
    return [float(instance.valeur(i)) for i in range(instance.nombre_objets)]


def qualite_densite(instance: Instance) -> list[float]:
    return [instance.valeur(i) / instance.poids(i) for i in range(instance.nombre_objets)]


def normaliser_min_max(scores: list[float]) -> list[float]:
    minimum = min(scores)
    maximum = max(scores)
    etendue = maximum - minimum
    if etendue == 0:
        return [1.0 for _ in scores]
    return [(q - minimum) / etendue for q in scores]
