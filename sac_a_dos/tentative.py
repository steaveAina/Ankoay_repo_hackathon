
from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .instance import Instance
from .tirage import choisir
from .validation import valider



PolitiqueChoix = Callable[[Sequence[int], random.Random], int]


@dataclass(frozen=True)
class Temoin:
 
    indices: tuple[int, ...]
    poids: int
    valeur: int


def tentative(
    instance: Instance,
    rng: random.Random,
    politique_choix: PolitiqueChoix = choisir,
) -> Temoin | None:
    
    pris: list[int] = []         
    poids_courant = 0
    valeur_courante = 0

    while True:
        if valeur_courante >= instance.cible:
            temoin = Temoin(
                indices=tuple(sorted(pris)),
                poids=poids_courant,
                valeur=valeur_courante,
            )
            
            assert valider(instance, temoin.indices)
            return temoin

        
        candidats = [
            j
            for j in range(instance.nombre_objets)
            if j not in pris and instance.poids(j) + poids_courant <= instance.capacite
        ]

       
        if not candidats:
            return None

      
        j = politique_choix(candidats, rng)
        pris.append(j)
        poids_courant += instance.poids(j)
        valeur_courante += instance.valeur(j)
