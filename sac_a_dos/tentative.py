"""Construction d'une tentative (Partie 1, question 3).

Une tentative part du sac vide puis ajoute des objets un par un :

    1. On teste la cible : si la valeur emportée atteint déjà V, on s'arrête
       et on renvoie un témoin.
    2. Sinon on liste les objets encore inutilisés (x_j = 0) qui tiennent
       encore dans le sac (w_j + poids courant <= K).
    3. Si cette liste est vide, la tentative échoue (aucun témoin).
    4. Sinon on tire un seul objet parmi eux (règle de choix) et on l'ajoute.
    5. On recommence à l'étape 1.

Chaque nouvelle tentative repart du sac vide.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .instance import Instance
from .tirage import choisir
from .validation import valider


# Une « politique de choix » prend la liste des candidats et le générateur,
# et renvoie l'indice choisi. Par défaut : le tirage uniforme de la Partie 1.
PolitiqueChoix = Callable[[Sequence[int], random.Random], int]


@dataclass(frozen=True)
class Temoin:
    """Un témoin : une décision valide trouvée par une tentative.

    Attributs :
        indices : indices des objets emportés, triés par ordre croissant.
        poids   : poids total emporté  Σ w_i x_i.
        valeur  : valeur totale emportée Σ v_i x_i.
    """

    indices: tuple[int, ...]
    poids: int
    valeur: int


def tentative(
    instance: Instance,
    rng: random.Random,
    politique_choix: PolitiqueChoix = choisir,
) -> Temoin | None:
    """Réalise une tentative et renvoie un témoin, ou `None` en cas d'échec.

    `politique_choix` permet de brancher d'autres règles de choix aux parties
    suivantes ; par défaut c'est le tirage uniforme (`choisir`).
    """
    pris: list[int] = []          # indices des objets emportés (x_i = 1)
    poids_courant = 0
    valeur_courante = 0

    while True:
        # 1) La cible est-elle déjà atteinte ? Si oui, on tient un témoin.
        if valeur_courante >= instance.cible:
            temoin = Temoin(
                indices=tuple(sorted(pris)),
                poids=poids_courant,
                valeur=valeur_courante,
            )
            # Sécurité : on ne renvoie qu'un témoin effectivement validé.
            assert valider(instance, temoin.indices)
            return temoin

        # 2) Objets encore inutilisés qui tiennent encore dans le sac.
        candidats = [
            j
            for j in range(instance.nombre_objets)
            if j not in pris and instance.poids(j) + poids_courant <= instance.capacite
        ]

        # 3) Plus aucun objet admissible : la tentative échoue.
        if not candidats:
            return None

        # 4) On tire un seul objet et on l'ajoute au sac.
        j = politique_choix(candidats, rng)
        pris.append(j)
        poids_courant += instance.poids(j)
        valeur_courante += instance.valeur(j)
