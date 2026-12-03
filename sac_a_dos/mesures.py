from __future__ import annotations

import csv
import random
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from .instance import Instance
from .tentative import PolitiqueChoix, tentative

GRAINES_REFERENCE = (101, 202, 303)
TENTATIVES_PAR_GRAINE = 300

COLONNES_CSV = ("instance", "reglage", "graine", "nb_tentatives", "succes", "taux")


@dataclass(frozen=True)
class LigneMesure:
    """Une ligne de mesure : un réglage mesuré sur une graine."""

    instance: str
    reglage: str
    graine: int
    nb_tentatives: int
    succes: int
    taux: float


def mesurer_tentative_uniforme(
    instance: Instance,
    graine: int,
    nb_tentatives: int = TENTATIVES_PAR_GRAINE,
) -> LigneMesure:
    rng = random.Random(graine)
    succes = sum(
        1 for _ in range(nb_tentatives) if tentative(instance, rng) is not None
    )
    return LigneMesure(
        instance=instance.nom,
        reglage="uniforme",
        graine=graine,
        nb_tentatives=nb_tentatives,
        succes=succes,
        taux=succes / nb_tentatives if nb_tentatives else 0.0,
    )


def mesurer_sur_graines(
    instance: Instance,
    graines: Sequence[int] = GRAINES_REFERENCE,
    nb_tentatives: int = TENTATIVES_PAR_GRAINE,
) -> list[LigneMesure]:
    return [
        mesurer_tentative_uniforme(instance, graine, nb_tentatives)
        for graine in graines
    ]


def mesurer_politique(
    instance: Instance,
    graine: int,
    politique: PolitiqueChoix,
    reglage: str,
    nb_tentatives: int = TENTATIVES_PAR_GRAINE,
) -> LigneMesure:
    rng = random.Random(graine)
    succes = sum(
        1
        for _ in range(nb_tentatives)
        if tentative(instance, rng, politique) is not None
    )
    return LigneMesure(
        instance=instance.nom,
        reglage=reglage,
        graine=graine,
        nb_tentatives=nb_tentatives,
        succes=succes,
        taux=succes / nb_tentatives if nb_tentatives else 0.0,
    )


def mesurer_politique_sur_graines(
    instance: Instance,
    politique: PolitiqueChoix,
    reglage: str,
    graines: Sequence[int] = GRAINES_REFERENCE,
    nb_tentatives: int = TENTATIVES_PAR_GRAINE,
) -> list[LigneMesure]:
    return [
        mesurer_politique(instance, graine, politique, reglage, nb_tentatives)
        for graine in graines
    ]


def ecrire_csv(lignes: Sequence[LigneMesure], chemin: str | Path) -> None:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        redacteur = csv.DictWriter(fichier, fieldnames=COLONNES_CSV)
        redacteur.writeheader()
        for ligne in lignes:
            redacteur.writerow(asdict(ligne))
