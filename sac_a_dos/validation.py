"""Validation d'une décision (Partie 1, question 2).

Une décision est donnée par la liste des indices des objets emportés
(ceux pour lesquels x_i = 1). Une décision est un « témoin » si, et seulement si :

    - chaque indice est valide (compris entre 0 et n-1) ;
    - aucun indice n'apparaît en double ;
    - le poids emporté  Σ w_i x_i  ne dépasse pas la capacité K ;
    - la valeur emportée Σ v_i x_i  atteint ou dépasse le seuil V.
"""

from __future__ import annotations

from collections.abc import Iterable

from .instance import Instance


def valider(instance: Instance, indices: Iterable[int]) -> bool:
    """Indique si la décision décrite par `indices` est un témoin.

    `indices` est l'ensemble des objets emportés (x_i = 1). On vérifie d'abord
    la cohérence des indices (validité, pas de doublon), puis les deux
    inégalités de capacité et de cible.
    """
    indices = list(indices)
    n = instance.nombre_objets

    # 1) Validité des indices : chacun doit désigner un objet existant.
    for indice in indices:
        if not isinstance(indice, int) or indice < 0 or indice >= n:
            return False

    # 2) Absence de doublon : un objet ne peut pas être emporté deux fois.
    if len(set(indices)) != len(indices):
        return False

    # 3) Calcul du poids total et de la valeur totale emportés.
    poids_total = sum(instance.poids(i) for i in indices)
    valeur_totale = sum(instance.valeur(i) for i in indices)

    # 4) Les deux inégalités du problème de décision.
    if poids_total <= instance.capacite and valeur_totale >= instance.cible:
        return True

    return False
