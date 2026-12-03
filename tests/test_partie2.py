"""Tests unitaires de la Partie 2 (qualités, glouton, softmax).

Lancer depuis la racine du dépôt :

    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from sac_a_dos.instance import charger_instance_par_nom
from sac_a_dos.mesures import mesurer_politique
from sac_a_dos.politiques import (
    choisir_glouton,
    choisir_softmax,
    distribution_softmax,
    politique_ponderee,
    scores_densite,
    scores_valeur,
)
from sac_a_dos.qualites import normaliser_min_max, qualite_densite, qualite_valeur


class TestQualites(unittest.TestCase):
    def setUp(self) -> None:
        self.instance = charger_instance_par_nom("cours_3")  # A(4,7) B(3,5) C(3,5)

    def test_qualite_valeur(self) -> None:
        self.assertEqual(qualite_valeur(self.instance), [7.0, 5.0, 5.0])

    def test_qualite_densite(self) -> None:
        densites = qualite_densite(self.instance)
        self.assertAlmostEqual(densites[0], 7 / 4)
        self.assertAlmostEqual(densites[1], 5 / 3)
        self.assertAlmostEqual(densites[2], 5 / 3)

    def test_normalisation_min_max(self) -> None:
        self.assertEqual(normaliser_min_max([2.0, 4.0, 6.0]), [0.0, 0.5, 1.0])

    def test_normalisation_tous_egaux_vaut_un(self) -> None:
        self.assertEqual(normaliser_min_max([3.0, 3.0, 3.0]), [1.0, 1.0, 1.0])


class TestSoftmax(unittest.TestCase):
    """Question 5 : premier tirage de cours_3, densités brutes, T = 0,10."""

    def setUp(self) -> None:
        self.instance = charger_instance_par_nom("cours_3")
        self.scores = qualite_densite(self.instance)
        self.candidats = [0, 1, 2]
        self.T = 0.10

    def test_distribution_totalise_un(self) -> None:
        proba = distribution_softmax(self.candidats, self.scores, self.T)
        self.assertAlmostEqual(sum(proba), 1.0)

    def test_valeurs_attendues(self) -> None:
        proba = distribution_softmax(self.candidats, self.scores, self.T)
        # Calcul de référence (fait à la main) : P ≈ [0.5350, 0.2325, 0.2325]
        self.assertAlmostEqual(proba[0], 0.5350, places=3)
        self.assertAlmostEqual(proba[1], 0.2325, places=3)
        self.assertAlmostEqual(proba[2], 0.2325, places=3)

    def test_u_060_donne_objet_B(self) -> None:
        # Cumul : A=0.535 (≤0.60), A+B=0.767 (>0.60) → B (indice 1).
        proba = distribution_softmax(self.candidats, self.scores, self.T)
        cumul = 0.0
        tire = None
        for j in self.candidats:
            cumul += proba[j]
            if cumul > 0.60:
                tire = j
                break
        self.assertEqual(tire, 1)

    def test_frequences_observees_proches(self) -> None:
        proba = distribution_softmax(self.candidats, self.scores, self.T)
        rng = random.Random(101)
        n = 40_000
        compte = {0: 0, 1: 0, 2: 0}
        for _ in range(n):
            compte[choisir_softmax(self.candidats, self.scores, self.T, rng)] += 1
        for j in self.candidats:
            self.assertAlmostEqual(compte[j] / n, proba[j], places=2)


class TestGlouton(unittest.TestCase):
    """Question 6 : les deux gloutons sur qualite_6 (K=10, V=25)."""

    def setUp(self) -> None:
        self.instance = charger_instance_par_nom("qualite_6")

    def test_glouton_valeur_choisit_le_gros_objet(self) -> None:
        # L'objet (9, 19) a la plus grande valeur → premier choix index 0.
        scores = scores_valeur(self.instance)
        rng = random.Random(1)
        self.assertEqual(choisir_glouton(list(range(6)), scores, rng), 0)

    def test_glouton_densite_choisit_un_petit_objet(self) -> None:
        # Les petits (2, 5) ont densité 2,5 > 19/9 ≈ 2,11 → premier choix parmi 1..5.
        scores = scores_densite(self.instance)
        rng = random.Random(1)
        self.assertIn(choisir_glouton(list(range(6)), scores, rng), [1, 2, 3, 4, 5])

    def test_glouton_valeur_echoue_toujours(self) -> None:
        # Après le gros objet (poids 9), aucun petit ne tient : cible 25 jamais atteinte.
        politique = politique_ponderee(scores_valeur(self.instance), temperature=0)
        ligne = mesurer_politique(self.instance, 101, politique, "glouton_valeur", 300)
        self.assertEqual(ligne.succes, 0)

    def test_glouton_densite_reussit_toujours(self) -> None:
        # Cinq petits (2,5) = poids 10, valeur 25 : témoin atteint à coup sûr.
        politique = politique_ponderee(scores_densite(self.instance), temperature=0)
        ligne = mesurer_politique(self.instance, 101, politique, "glouton_densite", 300)
        self.assertEqual(ligne.succes, 300)


class TestReproductibilitePartie2(unittest.TestCase):
    def test_softmax_reproductible(self) -> None:
        instance = charger_instance_par_nom("compromis_10")
        politique = politique_ponderee(scores_densite(instance), temperature=0.15)

        def compter() -> int:
            return mesurer_politique(instance, 303, politique, "softmax", 300).succes

        self.assertEqual(compter(), compter())


if __name__ == "__main__":
    unittest.main()
