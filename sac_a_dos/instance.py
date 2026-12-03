"""Lecture des instances du problème au format JSON.

Les fichiers du dossier `instances/` sont ceux fournis par l'enseignant : ils
sont lus tels quels, sans jamais être modifiés. Le champ `optimum`, présent
dans chaque fichier, n'est PAS utilisé pour résoudre les instances ; il n'est
conservé qu'à titre informatif (affichage, parties ultérieures).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


# Dossier des instances officielles, situé à la racine du dépôt.
DOSSIER_INSTANCES = Path(__file__).resolve().parent.parent / "instances"


@dataclass(frozen=True)
class Instance:
    """Une instance du problème de décision du sac à dos 0-1.

    Attributs :
        nom       : identifiant de l'instance (ex. "cours_3").
        capacite  : capacité K du sac (poids maximal autorisé).
        cible     : seuil V de valeur à atteindre ou dépasser.
        objets    : liste de couples (poids, valeur) ; l'objet i est objets[i].
        noms      : noms lisibles des objets (facultatif, peut être vide).
        famille   : "independante" ou "correlee" (facultatif).
        optimum   : valeur optimale fournie dans le fichier. INFORMATIF
                    uniquement : interdit de s'en servir pour résoudre.
    """

    nom: str
    capacite: int
    cible: int
    objets: tuple[tuple[int, int], ...]
    noms: tuple[str, ...] = ()
    famille: str | None = None
    optimum: int | None = None

    @property
    def nombre_objets(self) -> int:
        """Nombre n d'objets de l'instance."""
        return len(self.objets)

    def poids(self, indice: int) -> int:
        """Poids w_i de l'objet d'indice donné."""
        return self.objets[indice][0]

    def valeur(self, indice: int) -> int:
        """Valeur v_i de l'objet d'indice donné."""
        return self.objets[indice][1]


def charger_instance(chemin: str | Path) -> Instance:
    """Charge une instance depuis un fichier JSON, sans modifier le fichier."""
    chemin = Path(chemin)
    with chemin.open("r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    # On fige les objets en tuples pour garantir qu'ils ne seront pas modifiés.
    objets = tuple((int(poids), int(valeur)) for poids, valeur in donnees["objets"])

    return Instance(
        nom=donnees["nom"],
        capacite=int(donnees["capacite"]),
        cible=int(donnees["cible"]),
        objets=objets,
        noms=tuple(donnees.get("noms", [])),
        famille=donnees.get("famille"),
        optimum=donnees.get("optimum"),  # conservé mais jamais utilisé pour résoudre
    )


def charger_instance_par_nom(nom: str, dossier: Path = DOSSIER_INSTANCES) -> Instance:
    """Charge l'instance dont le nom de fichier (sans extension) est donné."""
    return charger_instance(dossier / f"{nom}.json")


def charger_toutes_les_instances(dossier: Path = DOSSIER_INSTANCES) -> dict[str, Instance]:
    """Charge toutes les instances d'un dossier, indexées par leur nom."""
    instances: dict[str, Instance] = {}
    for chemin in sorted(Path(dossier).glob("*.json")):
        instance = charger_instance(chemin)
        instances[instance.nom] = instance
    return instances
