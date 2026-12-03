"""Partie 3 — trouver un réglage et le justifier (questions 7 et 8).

Lance, depuis la racine du dépôt :

    python scripts/mesurer_partie3.py

Ce script, sur l'instance `compromis_10` (K = 6, V = 10) :
  1. Q7 : mesure l'uniforme, le glouton par densité (T = 0) et le softmax aux
     températures 0,05 / 0,15 / 0,30 / 0,70 / 2 sur les densités normalisées.
     Graines 101, 202, 303 ; 300 tentatives par graine. Une ligne par réglage
     et par graine est enregistrée dans un CSV.
  2. Q8 : calcule le taux de chaque réglage (succès total / tentatives totales),
     identifie le meilleur et trace la courbe du taux en fonction de T (SVG).
"""

from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from sac_a_dos.graphique import ecrire_courbe_svg
from sac_a_dos.instance import charger_instance_par_nom
from sac_a_dos.mesures import (
    GRAINES_REFERENCE,
    TENTATIVES_PAR_GRAINE,
    ecrire_csv,
    mesurer_politique_sur_graines,
)
from sac_a_dos.politiques import politique_ponderee, politique_uniforme, scores_densite

# Températures demandées par l'énoncé.
TEMPERATURES = (0.05, 0.15, 0.30, 0.70, 2.0)


def main() -> None:
    instance = charger_instance_par_nom("compromis_10")
    scores = scores_densite(instance)  # densités normalisées, calculées une fois

    # Liste des réglages : (étiquette CSV, politique, T pour la courbe ou None).
    reglages = [("uniforme", politique_uniforme(), None),
                ("glouton_densite", politique_ponderee(scores, 0.0), 0.0)]
    for temperature in TEMPERATURES:
        reglages.append((f"softmax_T{temperature:g}",
                         politique_ponderee(scores, temperature), temperature))

    toutes_les_lignes = []
    taux_par_reglage: dict[str, float] = {}

    print(f"Q7 — mesures sur « {instance.nom} » (K = {instance.capacite}, V = {instance.cible})")
    print(f"  {'réglage':>16} {'succès/tentatives':>20} {'taux':>8}")
    for etiquette, politique, _ in reglages:
        lignes = mesurer_politique_sur_graines(
            instance, politique, etiquette, GRAINES_REFERENCE, TENTATIVES_PAR_GRAINE
        )
        toutes_les_lignes.extend(lignes)
        total_succes = sum(l.succes for l in lignes)
        total_tentatives = sum(l.nb_tentatives for l in lignes)
        taux = total_succes / total_tentatives if total_tentatives else 0.0
        taux_par_reglage[etiquette] = taux
        print(f"  {etiquette:>16} {f'{total_succes}/{total_tentatives}':>20} {taux:>8.3f}")

    # Écriture du CSV (une ligne par réglage et par graine).
    chemin_csv = RACINE / "resultats" / "partie3_compromis_10.csv"
    ecrire_csv(toutes_les_lignes, chemin_csv)
    print(f"  → CSV écrit : {chemin_csv.relative_to(RACINE)}")

    # Q8 : courbe taux = f(T) pour glouton (T=0) et softmax, référence uniforme.
    points = [(t, taux_par_reglage[etiquette])
              for etiquette, _, t in reglages if t is not None]
    points.sort(key=lambda p: p[0])
    chemin_svg = RACINE / "resultats" / "partie3_courbe_compromis_10.svg"
    ecrire_courbe_svg(chemin_svg, points, taux_uniforme=taux_par_reglage["uniforme"])
    print(f"  → Courbe écrite : {chemin_svg.relative_to(RACINE)}")

    # Meilleur réglage (en incluant l'uniforme comme référence).
    meilleur = max(taux_par_reglage, key=taux_par_reglage.get)
    print(f"\nQ8 — meilleur réglage essayé : {meilleur} "
          f"(taux {taux_par_reglage[meilleur]:.3f})")


if __name__ == "__main__":
    main()
