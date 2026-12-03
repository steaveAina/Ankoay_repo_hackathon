"""Paquet du projet « Sac à dos 0-1 » (ISPM, M1 algorithmique avancée).

Partie 1 : validation, tirage uniforme, tentative et solveur à budget.

Architecture volontairement modulaire pour rester extensible aux parties
suivantes (glouton, softmax, programmation dynamique) sans réécrire le cœur :

    - instance   : lecture des instances JSON officielles (champ `optimum` ignoré)
    - validation : fonction `valider`
    - tirage     : fonction `choisir` (tirage uniforme ; extensible aux autres règles)
    - tentative  : construction d'une tentative et objet `Temoin`
    - solveur    : solveur à budget renvoyant OUI / INCONNU
    - mesures    : protocole reproductible et export CSV
"""

from .instance import Instance, charger_instance, charger_toutes_les_instances
from .validation import valider
from .tirage import choisir
from .tentative import Temoin, tentative
from .solveur import ResultatSolveur, solveur_a_budget
from .qualites import normaliser_min_max, qualite_densite, qualite_valeur
from .politiques import (
    choisir_glouton,
    choisir_pondere,
    choisir_softmax,
    distribution_softmax,
    politique_ponderee,
    politique_uniforme,
    scores_densite,
    scores_valeur,
)

__all__ = [
    "Instance",
    "charger_instance",
    "charger_toutes_les_instances",
    "valider",
    "choisir",
    "Temoin",
    "tentative",
    "ResultatSolveur",
    "solveur_a_budget",
    # Partie 2
    "qualite_valeur",
    "qualite_densite",
    "normaliser_min_max",
    "choisir_glouton",
    "choisir_softmax",
    "choisir_pondere",
    "distribution_softmax",
    "scores_valeur",
    "scores_densite",
    "politique_uniforme",
    "politique_ponderee",
]
