"""Couche de simulation pour l'interface web.

Ce module fait le pont entre l'interface web et le cœur `sac_a_dos`.
Il n'ajoute AUCUNE logique de résolution : les statistiques (taux de succès)
et la réponse OUI/INCONNU proviennent directement des fonctions du cœur
(`tentative`, `solveur_a_budget`), afin que l'interface montre exactement le
comportement du code rendu.

Seule la fonction `tracer_tentative` reconstitue le détail étape par étape
d'une tentative, uniquement pour l'animation « remplissage du sac ». Elle
reproduit fidèlement la boucle de `sac_a_dos.tentative` et réutilise les mêmes
primitives (`choisir`, `valider`) ; la logique de référence reste celle du cœur.
"""

from __future__ import annotations

import random
from pathlib import Path

from sac_a_dos.graphique import courbe_taux_temperature
from sac_a_dos.instance import Instance, charger_instance_par_nom
from sac_a_dos.mesures import (
    GRAINES_REFERENCE,
    TENTATIVES_PAR_GRAINE,
    mesurer_politique_sur_graines,
)
from sac_a_dos.politiques import (
    politique_ponderee,
    politique_uniforme,
    scores_densite,
    scores_valeur,
)
from sac_a_dos.solveur import solveur_a_budget
from sac_a_dos.tentative import tentative
from sac_a_dos.validation import valider

# Températures balayées pour la courbe de la Partie 3.
TEMPERATURES_PARTIE3 = (0.05, 0.15, 0.30, 0.70, 2.0)

DOSSIER_INSTANCES = Path(__file__).resolve().parent.parent / "instances"

# Température par défaut pour le softmax dans l'interface.
TEMPERATURE_DEFAUT = 0.15


def construire_politique(instance: Instance, politique: str, temperature: float):
    """Construit la politique de choix demandée et son étiquette.

    `politique` ∈ {"uniforme", "glouton_valeur", "glouton_densite", "softmax"}.
    Le softmax s'appuie sur les densités normalisées (convention de l'énoncé).
    """
    if politique in ("", "uniforme"):
        return politique_uniforme(), "uniforme"
    if politique == "glouton_valeur":
        return politique_ponderee(scores_valeur(instance), 0), "glouton (valeur)"
    if politique == "glouton_densite":
        return politique_ponderee(scores_densite(instance), 0), "glouton (densité)"
    if politique == "softmax":
        return (politique_ponderee(scores_densite(instance), float(temperature)),
                f"softmax T={temperature}")
    raise ValueError(f"politique inconnue : {politique}")


def _instance_en_dict(instance: Instance) -> dict:
    """Sérialise une instance pour l'interface (le champ `optimum` est volontairement omis)."""
    return {
        "nom": instance.nom,
        "capacite": instance.capacite,
        "cible": instance.cible,
        "nombre_objets": instance.nombre_objets,
        "objets": [list(obj) for obj in instance.objets],
        "noms": list(instance.noms),
        "famille": instance.famille,
    }


def liste_instances() -> list[dict]:
    """Renvoie toutes les instances officielles, triées par taille puis par nom."""
    instances = []
    for chemin in sorted(DOSSIER_INSTANCES.glob("*.json")):
        instances.append(_instance_en_dict(charger_instance_par_nom(chemin.stem)))
    instances.sort(key=lambda i: (i["nombre_objets"], i["nom"]))
    return instances


def _temoin_en_dict(instance: Instance, temoin) -> dict | None:
    if temoin is None:
        return None
    return {
        "indices": list(temoin.indices),
        "poids": temoin.poids,
        "valeur": temoin.valeur,
        "noms": [instance.noms[i] for i in temoin.indices] if instance.noms else [],
    }


def simuler(nom: str, graine: int, nb_tentatives: int,
            politique: str = "uniforme", temperature: float = TEMPERATURE_DEFAUT) -> dict:
    """Lance `nb_tentatives` tentatives avec la politique choisie.

    Utilise directement `sac_a_dos.tentative`. Renvoie aussi le premier témoin
    rencontré, pour illustration.
    """
    instance = charger_instance_par_nom(nom)
    pol, _ = construire_politique(instance, politique, temperature)
    rng = random.Random(graine)
    succes = 0
    premier_temoin = None
    for _ in range(nb_tentatives):
        temoin = tentative(instance, rng, pol)
        if temoin is not None:
            succes += 1
            if premier_temoin is None:
                premier_temoin = temoin
    return {
        "instance": instance.nom,
        "graine": graine,
        "nb_tentatives": nb_tentatives,
        "succes": succes,
        "taux": succes / nb_tentatives if nb_tentatives else 0.0,
        "exemple_temoin": _temoin_en_dict(instance, premier_temoin),
    }


def mesurer_graines_reference(nom: str, nb_tentatives: int = TENTATIVES_PAR_GRAINE,
                              politique: str = "uniforme",
                              temperature: float = TEMPERATURE_DEFAUT) -> dict:
    """Mesure la politique choisie sur les 3 graines de référence (101, 202, 303)."""
    instance = charger_instance_par_nom(nom)
    _, etiquette = construire_politique(instance, politique, temperature)
    lignes = [simuler(nom, graine, nb_tentatives, politique, temperature)
              for graine in GRAINES_REFERENCE]
    total_succes = sum(l["succes"] for l in lignes)
    total_tentatives = sum(l["nb_tentatives"] for l in lignes)
    return {
        "instance": nom,
        "reglage": etiquette,
        "graines": list(GRAINES_REFERENCE),
        "lignes": lignes,
        "total_succes": total_succes,
        "total_tentatives": total_tentatives,
        "taux_global": total_succes / total_tentatives if total_tentatives else 0.0,
    }


def resoudre_budget(nom: str, graine: int, budget: int,
                    politique: str = "uniforme",
                    temperature: float = TEMPERATURE_DEFAUT) -> dict:
    """Exécute le solveur à budget (cœur) et renvoie sa réponse OUI/INCONNU."""
    instance = charger_instance_par_nom(nom)
    pol, etiquette = construire_politique(instance, politique, temperature)
    rng = random.Random(graine)
    resultat = solveur_a_budget(instance, budget, rng, pol)
    return {
        "instance": instance.nom,
        "graine": graine,
        "reglage": etiquette,
        "budget": resultat.budget,
        "reponse": resultat.reponse,
        "tentatives_faites": resultat.tentatives_faites,
        "temoin": _temoin_en_dict(instance, resultat.temoin),
    }


def balayer_temperatures(nom: str, nb_tentatives: int = TENTATIVES_PAR_GRAINE) -> dict:
    """Balaye les réglages de la Partie 3 et renvoie la courbe (SVG) + le tableau.

    Mesure, sur les 3 graines de référence : l'uniforme, le glouton par densité
    (T = 0) et le softmax aux températures de la Partie 3, sur densités
    normalisées. Renvoie un SVG de la courbe taux = f(T) prêt à afficher.
    """
    instance = charger_instance_par_nom(nom)
    scores = scores_densite(instance)

    reglages = [("uniforme", politique_uniforme(), None),
                ("glouton densité", politique_ponderee(scores, 0.0), 0.0)]
    for temperature in TEMPERATURES_PARTIE3:
        reglages.append((f"softmax T={temperature:g}",
                         politique_ponderee(scores, temperature), temperature))

    tableau = []
    points = []
    taux_uniforme = None
    for etiquette, politique, temperature in reglages:
        lignes = mesurer_politique_sur_graines(instance, politique, etiquette)
        total_succes = sum(l.succes for l in lignes)
        total_tentatives = sum(l.nb_tentatives for l in lignes)
        taux = total_succes / total_tentatives if total_tentatives else 0.0
        tableau.append({"reglage": etiquette, "temperature": temperature,
                        "succes": total_succes, "tentatives": total_tentatives, "taux": taux})
        if temperature is not None:
            points.append((temperature, taux))
        if etiquette == "uniforme":
            taux_uniforme = taux

    points.sort(key=lambda p: p[0])
    meilleur = max(tableau, key=lambda r: r["taux"])["reglage"]
    svg = courbe_taux_temperature(points, taux_uniforme)
    return {"instance": instance.nom, "tableau": tableau,
            "taux_uniforme": taux_uniforme, "meilleur": meilleur, "svg": svg}


def tracer_tentative(nom: str, graine: int,
                     politique: str = "uniforme",
                     temperature: float = TEMPERATURE_DEFAUT) -> dict:
    """Reconstitue une tentative étape par étape, pour l'animation du sac.

    Reproduit la boucle de `sac_a_dos.tentative` en enregistrant, à chaque
    étape, les candidats admissibles, l'objet tiré et l'état du sac. La règle
    de choix (uniforme, glouton ou softmax) est celle demandée.
    """
    instance = charger_instance_par_nom(nom)
    pol, etiquette = construire_politique(instance, politique, temperature)
    rng = random.Random(graine)

    pris: list[int] = []
    poids_courant = 0
    valeur_courante = 0
    etapes: list[dict] = []

    while True:
        # La cible est-elle atteinte ? -> témoin.
        if valeur_courante >= instance.cible:
            indices = tuple(sorted(pris))
            temoin = {
                "indices": list(indices),
                "poids": poids_courant,
                "valeur": valeur_courante,
                "noms": [instance.noms[i] for i in indices] if instance.noms else [],
                "valide": valider(instance, indices),
            }
            return {"instance": instance.nom, "graine": graine, "reglage": etiquette,
                    "etapes": etapes, "resultat": "temoin", "temoin": temoin}

        candidats = [
            j
            for j in range(instance.nombre_objets)
            if j not in pris and instance.poids(j) + poids_courant <= instance.capacite
        ]

        if not candidats:
            # Impasse : plus aucun objet n'entre dans le sac.
            return {"instance": instance.nom, "graine": graine, "reglage": etiquette,
                    "etapes": etapes, "resultat": "impasse", "temoin": None}

        j = pol(candidats, rng)
        poids_courant += instance.poids(j)
        valeur_courante += instance.valeur(j)
        pris.append(j)
        etapes.append({
            "candidats": candidats,
            "choisi": j,
            "poids_courant": poids_courant,
            "valeur_courante": valeur_courante,
        })
