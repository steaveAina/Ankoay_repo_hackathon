"""Reproduit le « premier contrôle » de la Partie 1.

Lance, depuis la racine du dépôt :

    python scripts/mesurer_partie1.py

Ce script :
  1. mesure le taux de succès de la tentative uniforme sur `cours_3`
     (graines 101, 202, 303 ; 300 tentatives par graine) ;
  2. écrit les mesures dans `resultats/partie1_cours_3.csv` ;
  3. exécute le solveur à budget sur `cours_3` (attendu : OUI)
     et sur `impossible_3` (attendu : INCONNU).
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

# Permet de lancer le script directement depuis la racine du dépôt.
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

# Sous Windows, la console peut être en cp1252 et refuser les caractères
# « ≤ », « ≥ », « → ». On force l'UTF-8 quand c'est possible.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from sac_a_dos.instance import charger_instance_par_nom
from sac_a_dos.mesures import (
    GRAINES_REFERENCE,
    TENTATIVES_PAR_GRAINE,
    ecrire_csv,
    mesurer_sur_graines,
)
from sac_a_dos.solveur import solveur_a_budget

BUDGET = 300  # budget de tentatives du solveur à budget


def mesurer_cours_3() -> None:
    """Mesure la tentative uniforme sur cours_3 et écrit le CSV."""
    instance = charger_instance_par_nom("cours_3")
    lignes = mesurer_sur_graines(instance, GRAINES_REFERENCE, TENTATIVES_PAR_GRAINE)

    chemin_csv = RACINE / "resultats" / "partie1_cours_3.csv"
    ecrire_csv(lignes, chemin_csv)

    print(f"Taux de succès de la tentative uniforme sur « {instance.nom} »")
    print(f"  (K = {instance.capacite}, V = {instance.cible})")
    print(f"  {'graine':>8} {'tentatives':>12} {'succès':>8} {'taux':>8}")
    total_succes = total_tentatives = 0
    for ligne in lignes:
        total_succes += ligne.succes
        total_tentatives += ligne.nb_tentatives
        print(
            f"  {ligne.graine:>8} {ligne.nb_tentatives:>12} "
            f"{ligne.succes:>8} {ligne.taux:>8.3f}"
        )
    taux_global = total_succes / total_tentatives if total_tentatives else 0.0
    print(
        f"  {'TOTAL':>8} {total_tentatives:>12} "
        f"{total_succes:>8} {taux_global:>8.3f}"
    )
    print(f"  → CSV écrit : {chemin_csv.relative_to(RACINE)}\n")


def executer_solveur(nom_instance: str) -> None:
    """Exécute le solveur à budget sur une instance et affiche sa réponse."""
    instance = charger_instance_par_nom(nom_instance)
    rng = random.Random(GRAINES_REFERENCE[0])
    resultat = solveur_a_budget(instance, BUDGET, rng)

    print(f"Solveur à budget sur « {instance.nom} » "
          f"(K = {instance.capacite}, V = {instance.cible}, budget = {BUDGET})")
    print(f"  Réponse            : {resultat.reponse}")
    print(f"  Tentatives faites  : {resultat.tentatives_faites}")
    if resultat.temoin is not None:
        noms = instance.noms
        etiquettes = (
            [noms[i] for i in resultat.temoin.indices] if noms else list(resultat.temoin.indices)
        )
        print(f"  Témoin             : objets {list(resultat.temoin.indices)} {etiquettes}")
        print(f"                       poids {resultat.temoin.poids} ≤ {instance.capacite}, "
              f"valeur {resultat.temoin.valeur} ≥ {instance.cible}")
    print()


def main() -> None:
    mesurer_cours_3()
    executer_solveur("cours_3")
    executer_solveur("impossible_3")


if __name__ == "__main__":
    main()
