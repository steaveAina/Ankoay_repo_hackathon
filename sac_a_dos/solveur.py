
from __future__ import annotations

import random
from dataclasses import dataclass

from .instance import Instance
from .tentative import PolitiqueChoix, Temoin, tentative
from .tirage import choisir


# Les deux réponses possibles du solveur à budget.
OUI = "OUI"
INCONNU = "INCONNU"


@dataclass(frozen=True)
class ResultatSolveur:
 
    reponse: str
    temoin: Temoin | None
    tentatives_faites: int
    budget: int


def solveur_a_budget(
    instance: Instance,
    budget: int,
    rng: random.Random,
    politique_choix: PolitiqueChoix = choisir,
) -> ResultatSolveur:
   
    for numero in range(1, budget + 1):
        temoin = tentative(instance, rng, politique_choix)
        if temoin is not None:
            return ResultatSolveur(
                reponse=OUI,
                temoin=temoin,
                tentatives_faites=numero,
                budget=budget,
            )

    return ResultatSolveur(
        reponse=INCONNU,
        temoin=None,
        tentatives_faites=budget,
        budget=budget,
    )
