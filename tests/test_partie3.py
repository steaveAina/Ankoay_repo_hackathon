"""Tests unitaires de la Partie 3 (balayage de T, courbe).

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

from sac_a_dos.graphique import courbe_taux_temperature
from sac_a_dos.instance import charger_instance_par_nom
from sac_a_dos.mesures import mesurer_politique
from sac_a_dos.politiques import politique_ponderee, politique_uniforme, scores_densite


class TestCompromis10(unittest.TestCase):
    """Sur compromis_10, le glouton est piégé et le softmax modéré gagne."""

    def setUp(self) -> None:
        self.instance = charger_instance_par_nom("compromis_10")
        self.scores = scores_densite(self.instance)

    def test_glouton_densite_echoue(self) -> None:
        # L'objet A (densité max) mène à une impasse : la cible n'est jamais atteinte.
        politique = politique_ponderee(self.scores, 0.0)
        ligne = mesurer_politique(self.instance, 101, politique, "glouton_densite", 300)
        self.assertEqual(ligne.succes, 0)

    def test_softmax_modere_bat_uniforme(self) -> None:
        # Un softmax à T = 0,15 doit faire nettement mieux que l'uniforme.
        taux_uniforme = mesurer_politique(
            self.instance, 101, politique_uniforme(), "uniforme", 300
        ).taux
        taux_softmax = mesurer_politique(
            self.instance, 101, politique_ponderee(self.scores, 0.15), "softmax", 300
        ).taux
        self.assertGreater(taux_softmax, taux_uniforme)


class TestCourbeSVG(unittest.TestCase):
    """Le générateur de courbe produit un SVG bien formé."""

    def test_svg_bien_forme(self) -> None:
        points = [(0.0, 0.0), (0.05, 0.38), (0.15, 0.56), (0.3, 0.43), (0.7, 0.13), (2.0, 0.05)]
        svg = courbe_taux_temperature(points, taux_uniforme=0.02)
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.strip().endswith("</svg>"))
        self.assertIn("<polyline", svg)
        self.assertIn("Température T", svg)
        self.assertIn("uniforme", svg)

    def test_un_seul_point_ne_plante_pas(self) -> None:
        svg = courbe_taux_temperature([(0.15, 0.5)])
        self.assertIn("<circle", svg)


if __name__ == "__main__":
    unittest.main()
