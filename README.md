# Sac à dos 0–1 — recherche aléatoire (ISPM, M1 algorithmique avancée)

Implémentation du hackathon en **Python**, **bibliothèque standard uniquement**
(aucune dépendance externe) :

- **Partie 1** — valider, tentative uniforme, solveur à budget.
- **Partie 2** — qualités (valeur / densité), glouton (T = 0) et softmax (T > 0).
- **Partie 3** — balayage de températures sur `compromis_10` et courbe du taux.

Une interface web facultative permet de visualiser les simulations.

> Sujet officiel : <https://github.com/AndryRAB/algo-m1-knapsack-softmax>

## Le problème (rappel)

On dispose de `n` objets, chacun avec un poids `wᵢ > 0` et une valeur `vᵢ ≥ 0`.
Une décision choisit un sous-ensemble d'objets. Étant donnés une capacité `K`
et un seuil `V`, on cherche une décision telle que :

```
Σ wᵢxᵢ ≤ K   (le sac ne déborde pas)   ET   Σ vᵢxᵢ ≥ V   (la cible est atteinte)
```

Une telle décision est un **témoin**.

## Organisation du dépôt

```
.
├── sac_a_dos/              # le cœur, bibliothèque standard uniquement
│   ├── instance.py         # lecture des instances JSON (champ `optimum` ignoré)
│   ├── validation.py       # valider(instance, indices)
│   ├── tirage.py           # choisir(candidats, rng) — tirage uniforme (Partie 1)
│   ├── tentative.py        # tentative(...) + objet Temoin
│   ├── solveur.py          # solveur_a_budget(...) → OUI / INCONNU
│   ├── qualites.py         # qualités valeur/densité + normalisation (Partie 2)
│   ├── politiques.py       # glouton (T=0) et softmax (T>0) (Partie 2)
│   ├── graphique.py        # courbe taux = f(T) en SVG (Partie 3)
│   └── mesures.py          # protocole reproductible + export CSV
├── scripts/
│   ├── mesurer_partie1.py  # reproduit le « premier contrôle » de la Partie 1
│   ├── mesurer_partie2.py  # questions 5 et 6 de la Partie 2
│   └── mesurer_partie3.py  # questions 7 et 8 de la Partie 3 (CSV + courbe)
├── tests/
│   ├── test_partie1.py     # tests unitaires Partie 1 (unittest)
│   ├── test_partie2.py     # tests unitaires Partie 2 (unittest)
│   └── test_partie3.py     # tests unitaires Partie 3 (unittest)
├── web/                    # interface web de démonstration (couche séparée)
│   ├── serveur.py          # serveur http.server (stdlib, aucune dépendance)
│   ├── simulation.py       # pont vers le cœur sac_a_dos
│   └── static/             # index.html, style.css, app.js
├── instances/              # 10 instances JSON OFFICIELLES, non modifiées
└── resultats/              # fichiers CSV de mesures (générés)
```

## Prérequis

- Python 3.10+ (testé avec Python 3.14).
- Aucune dépendance à installer. Un environnement virtuel reste conseillé :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> Sous Windows, `python` peut pointer vers l'alias du Microsoft Store ;
> utilisez `py` ou activez le `.venv`.

## Lancer le premier contrôle

```powershell
python scripts/mesurer_partie1.py
```

Ce script mesure le taux de succès de la tentative uniforme sur `cours_3`
(graines **101, 202, 303** ; **300** tentatives par graine), écrit
`resultats/partie1_cours_3.csv`, puis exécute le solveur à budget sur
`cours_3` (→ `OUI`) et sur `impossible_3` (→ `INCONNU`).

## Lancer la Partie 2

```powershell
python scripts/mesurer_partie2.py
```

- **Q5** : probabilités softmax du premier tirage de `cours_3` (densités brutes,
  T = 0,10) — on retrouve P(A) ≈ 0,535, P(B) = P(C) ≈ 0,2325, et `u = 0,60 → B`.
- **Q6** : vérification du tirage pondéré (fréquences observées ≈ attendues), puis
  mesures sur `qualite_6` (écrit `resultats/partie2_qualite_6.csv`) :
  uniforme ≈ 0,83, **glouton par valeur = 0** (bloqué sur le gros objet),
  **glouton par densité = 1** (cinq petits objets atteignent la cible).

## Lancer la Partie 3

```powershell
python scripts/mesurer_partie3.py
```

Sur `compromis_10` (K = 6, V = 10), mesure l'uniforme, le glouton par densité
(T = 0) et le softmax aux températures **0,05 / 0,15 / 0,30 / 0,70 / 2** (densités
normalisées, graines 101/202/303, 300 tentatives). Écrit
`resultats/partie3_compromis_10.csv` et la courbe
`resultats/partie3_courbe_compromis_10.svg`.

![Taux de succès en fonction de T](resultats/partie3_courbe_compromis_10.svg)

**Lecture (Q8).** Le glouton (T = 0) choisit toujours l'objet de densité maximale,
qui mène à une impasse → **0 %**. L'uniforme est noyé par les sept objets inutiles
→ **≈ 2 %**. Un softmax **modéré (T = 0,15)** culmine à **≈ 56 %** : il favorise assez
nettement les deux bons objets pour écarter les inutiles, sans être piégé par le
tout premier choix. Au-delà, la distribution s'aplatit et le taux retombe vers
celui de l'uniforme.

## Lancer les tests

```powershell
python -m unittest discover -s tests -v
```

## Interface web de démonstration (facultative)

Une interface web permet de **simuler les tentatives dans le navigateur** et de
présenter le problème comme un cas concret (préparer un sac de randonnée). Elle
n'utilise que la bibliothèque standard (`http.server`) et **ne modifie pas** le
cœur `sac_a_dos` : elle ne fait que l'appeler.

```powershell
python web/serveur.py
```

Puis ouvrez <http://127.0.0.1:8000>. On peut y choisir une **stratégie de choix**
(uniforme, glouton par valeur/densité, softmax à température T), lancer une
tentative animée, exécuter le solveur à budget (OUI / INCONNU), mesurer le taux
de succès sur les trois graines de référence, et tracer la **courbe du taux en
fonction de T** (Partie 3) directement dans le navigateur.

## Choix de conception (Partie 1)

- **Reproductibilité** : chaque expérience initialise `random.Random(graine)` ;
  un seul tirage est consommé par choix d'objet.
- **Instances non modifiées** : les fichiers de `instances/` sont lus tels quels.
  Le champ `optimum` n'est **jamais** utilisé pour résoudre une instance.
- **`INCONNU` ≠ `NON`** : la recherche est aléatoire et le budget fini ; si
  toutes les tentatives échouent, on n'a pas trouvé de témoin, mais on ne peut
  pas en conclure qu'il n'en existe aucun.
- **Extensibilité** : `tentative` et `solveur_a_budget` acceptent une
  « politique de choix » (`politique_choix`). La Partie 1 n'utilise que le
  tirage uniforme ; le glouton et le softmax s'ajouteront dans `tirage.py`
  sans toucher au reste.

## À venir (non implémenté pour l'instant)

Approfondissement facultatif (familles `independante_n` / `correlee_n`, cibles à
70/90/100 % de l'optimum) et compte rendu final à partir de `RENDU_README.md`.
