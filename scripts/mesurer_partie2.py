"""Partie 2 — du score au tirage (questions 5 et 6).

Lance, depuis la racine du dépôt :

    python scripts/mesurer_partie2.py

Ce script :
  1. Q5 : calcule les probabilités softmax du premier tirage de `cours_3`
     (densités BRUTES, T = 0,10), vérifie qu'elles totalisent 1 et indique
     l'objet tiré pour u = 0,60 (ordre A, B, C).
  2. Q6 : vérifie le tirage pondéré sur une liste fixe (fréquences observées
     vs probabilités attendues).
  3. Q6 : mesure l'uniforme et les deux gloutons (valeur, densité) sur
     `qualite_6` (graines 101, 202, 303 ; 300 tentatives), écrit le CSV.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from sac_a_dos.instance import charger_instance_par_nom
from sac_a_dos.mesures import (
    GRAINES_REFERENCE,
    TENTATIVES_PAR_GRAINE,
    ecrire_csv,
    mesurer_politique_sur_graines,
)
from sac_a_dos.politiques import (
    choisir_softmax,
    distribution_softmax,
    politique_ponderee,
    politique_uniforme,
    scores_densite,
    scores_valeur,
)
from sac_a_dos.qualites import qualite_densite

TEMPERATURE_Q5 = 0.10
U_Q5 = 0.60


def question_5() -> None:
    """Probabilités softmax du premier tirage de cours_3 (densités brutes)."""
    instance = charger_instance_par_nom("cours_3")
    scores = qualite_densite(instance)              # densités BRUTES (non normalisées)
    candidats = list(range(instance.nombre_objets))  # sac vide : A, B, C tous admissibles
    probabilites = distribution_softmax(candidats, scores, TEMPERATURE_Q5)
    noms = instance.noms or [str(i) for i in candidats]

    print(f"Q5 — cours_3, densités brutes, T = {TEMPERATURE_Q5}")
    print(f"  {'objet':>6} {'densité qᵢ':>12} {'Pᵢ':>10} {'cumul':>10}")
    cumul = 0.0
    objet_tire = None
    for rang, j in enumerate(candidats):
        cumul += probabilites[rang]
        if objet_tire is None and cumul > U_Q5:
            objet_tire = noms[j]
        print(f"  {noms[j]:>6} {scores[j]:>12.4f} {probabilites[rang]:>10.4f} {cumul:>10.4f}")
    print(f"  Somme des probabilités : {sum(probabilites):.6f}")
    print(f"  Objet tiré pour u = {U_Q5} (ordre {', '.join(noms)}) : {objet_tire}\n")


def question_6_verification(nb_tirages: int = 100_000, graine: int = 101) -> None:
    """Fréquences observées du tirage pondéré vs probabilités attendues (Q5)."""
    instance = charger_instance_par_nom("cours_3")
    scores = qualite_densite(instance)
    candidats = list(range(instance.nombre_objets))
    attendues = distribution_softmax(candidats, scores, TEMPERATURE_Q5)
    noms = instance.noms or [str(i) for i in candidats]

    rng = random.Random(graine)
    compte = {j: 0 for j in candidats}
    for _ in range(nb_tirages):
        compte[choisir_softmax(candidats, scores, TEMPERATURE_Q5, rng)] += 1

    print(f"Q6 — vérification du tirage pondéré ({nb_tirages} tirages, graine {graine})")
    print(f"  {'objet':>6} {'attendue':>10} {'observée':>10}")
    for rang, j in enumerate(candidats):
        observee = compte[j] / nb_tirages
        print(f"  {noms[j]:>6} {attendues[rang]:>10.4f} {observee:>10.4f}")
    print()


def question_6_mesures() -> None:
    """Uniforme et deux gloutons sur qualite_6, CSV à l'appui."""
    instance = charger_instance_par_nom("qualite_6")

    reglages = [
        ("uniforme", politique_uniforme()),
        ("glouton_valeur", politique_ponderee(scores_valeur(instance), temperature=0)),
        ("glouton_densite", politique_ponderee(scores_densite(instance), temperature=0)),
    ]

    toutes_les_lignes = []
    print(f"Q6 — mesures sur « {instance.nom} » (K = {instance.capacite}, V = {instance.cible})")
    print(f"  {'réglage':>16} {'succès/tentatives':>20} {'taux':>8}")
    for reglage, politique in reglages:
        lignes = mesurer_politique_sur_graines(
            instance, politique, reglage, GRAINES_REFERENCE, TENTATIVES_PAR_GRAINE
        )
        toutes_les_lignes.extend(lignes)
        total_succes = sum(l.succes for l in lignes)
        total_tentatives = sum(l.nb_tentatives for l in lignes)
        taux = total_succes / total_tentatives if total_tentatives else 0.0
        print(f"  {reglage:>16} {f'{total_succes}/{total_tentatives}':>20} {taux:>8.3f}")

    chemin_csv = RACINE / "resultats" / "partie2_qualite_6.csv"
    ecrire_csv(toutes_les_lignes, chemin_csv)
    print(f"  → CSV écrit : {chemin_csv.relative_to(RACINE)}\n")


def main() -> None:
    question_5()
    question_6_verification()
    question_6_mesures()


if __name__ == "__main__":
    main()
