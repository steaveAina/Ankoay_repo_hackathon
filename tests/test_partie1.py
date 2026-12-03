"""Tests unitaires de la Partie 1 (bibliothèque standard : unittest).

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
from sac_a_dos.solveur import INCONNU, OUI, solveur_a_budget
from sac_a_dos.tentative import tentative
from sac_a_dos.validation import valider


class TestValidation(unittest.TestCase):
    """Vérifie la fonction `valider` sur l'instance du cours (K=6, V=10)."""

    def setUp(self) -> None:
        # cours_3 : A (4, 7), B (3, 5), C (3, 5)
        self.instance = charger_instance_par_nom("cours_3")

    def test_bc_est_un_temoin(self) -> None:
        # {B, C} : poids 6 ≤ 6, valeur 10 ≥ 10 → témoin.
        self.assertTrue(valider(self.instance, [1, 2]))

    def test_ab_depasse_la_capacite(self) -> None:
        # {A, B} : poids 7 > 6 → refusé même si la valeur (12) atteint la cible.
        self.assertFalse(valider(self.instance, [0, 1]))

    def test_a_seul_sous_la_cible(self) -> None:
        # {A} : poids 4 ≤ 6 mais valeur 7 < 10 → refusé.
        self.assertFalse(valider(self.instance, [0]))

    def test_indice_hors_bornes_refuse(self) -> None:
        self.assertFalse(valider(self.instance, [0, 99]))

    def test_doublon_refuse(self) -> None:
        self.assertFalse(valider(self.instance, [1, 1, 2]))


class TestTentative(unittest.TestCase):
    """Un témoin renvoyé par une tentative est toujours valide."""

    def test_temoin_renvoye_est_valide(self) -> None:
        instance = charger_instance_par_nom("cours_3")
        rng = random.Random(101)
        trouve = False
        for _ in range(300):
            temoin = tentative(instance, rng)
            if temoin is not None:
                self.assertTrue(valider(instance, temoin.indices))
                trouve = True
        self.assertTrue(trouve, "aucun témoin trouvé en 300 tentatives sur cours_3")

    def test_instance_impossible_ne_renvoie_jamais_de_temoin(self) -> None:
        instance = charger_instance_par_nom("impossible_3")
        rng = random.Random(101)
        for _ in range(300):
            self.assertIsNone(tentative(instance, rng))


class TestSolveurABudget(unittest.TestCase):
    """Le solveur répond OUI sur cours_3 et INCONNU sur impossible_3."""

    def test_oui_sur_cours_3(self) -> None:
        instance = charger_instance_par_nom("cours_3")
        resultat = solveur_a_budget(instance, 300, random.Random(101))
        self.assertEqual(resultat.reponse, OUI)
        self.assertIsNotNone(resultat.temoin)
        self.assertTrue(valider(instance, resultat.temoin.indices))

    def test_inconnu_sur_impossible_3(self) -> None:
        instance = charger_instance_par_nom("impossible_3")
        resultat = solveur_a_budget(instance, 300, random.Random(101))
        self.assertEqual(resultat.reponse, INCONNU)
        self.assertIsNone(resultat.temoin)
        self.assertEqual(resultat.tentatives_faites, 300)


class TestReproductibilite(unittest.TestCase):
    """À graine égale, les mesures sont identiques d'une exécution à l'autre."""

    def test_meme_graine_meme_nombre_de_succes(self) -> None:
        instance = charger_instance_par_nom("cours_3")

        def compter_succes() -> int:
            rng = random.Random(202)
            return sum(1 for _ in range(300) if tentative(instance, rng) is not None)

        self.assertEqual(compter_succes(), compter_succes())


if __name__ == "__main__":
    unittest.main()
