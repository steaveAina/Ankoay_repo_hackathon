from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


DOSSIER_INSTANCES = Path(__file__).resolve().parent.parent / "instances"


@dataclass(frozen=True)
class Instance:
   
    nom: str
    capacite: int
    cible: int
    objets: tuple[tuple[int, int], ...]
    noms: tuple[str, ...] = ()
    famille: str | None = None
    optimum: int | None = None

    @property
    def nombre_objets(self) -> int:
        return len(self.objets)

    def poids(self, indice: int) -> int:
        return self.objets[indice][0]

    def valeur(self, indice: int) -> int:
        return self.objets[indice][1]


def charger_instance(chemin: str | Path) -> Instance:
    chemin = Path(chemin)
    with chemin.open("r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    objets = tuple((int(poids), int(valeur)) for poids, valeur in donnees["objets"])

    return Instance(
        nom=donnees["nom"],
        capacite=int(donnees["capacite"]),
        cible=int(donnees["cible"]),
        objets=objets,
        noms=tuple(donnees.get("noms", [])),
        famille=donnees.get("famille"),
        optimum=donnees.get("optimum"),  
    )


def charger_instance_par_nom(nom: str, dossier: Path = DOSSIER_INSTANCES) -> Instance:
    return charger_instance(dossier / f"{nom}.json")


def charger_toutes_les_instances(dossier: Path = DOSSIER_INSTANCES) -> dict[str, Instance]:
    instances: dict[str, Instance] = {}
    for chemin in sorted(Path(dossier).glob("*.json")):
        instance = charger_instance(chemin)
        instances[instance.nom] = instance
    return instances
