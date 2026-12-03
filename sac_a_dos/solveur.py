"""Solveur à budget (Partie 1, « Premier contrôle »).

Le solveur enchaîne des tentatives indépendantes, chacune repartant du sac
vide, et s'arrête dès qu'une tentative renvoie un témoin :

    - s'il trouve un témoin avant d'épuiser le budget, il répond OUI ;
    - sinon il répond INCONNU.

INCONNU n'est PAS « NON » : comme la recherche est aléatoire et le budget
fini, l'échec de toutes les tentatives ne prouve pas qu'aucune solution
n'existe. On peut seulement conclure qu'on n'en a pas trouvé dans le budget.
"""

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
    """Résultat d'un appel au solveur à budget.

    Attributs :
        reponse            : "OUI" ou "INCONNU".
        temoin             : le témoin trouvé (si OUI), sinon None.
        tentatives_faites  : nombre de tentatives réellement effectuées.
        budget             : budget maximal autorisé.
    """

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
    """Enchaîne jusqu'à `budget` tentatives et s'arrête au premier témoin."""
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
