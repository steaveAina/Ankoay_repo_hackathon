"""Tracé de la courbe « taux de succès en fonction de T » (Partie 3, question 8).

Génère une image **SVG** sans aucune dépendance externe (bibliothèque standard
uniquement). Le SVG est un format d'image vectoriel : il s'affiche dans un
navigateur et dans le `README.md` du dépôt.
"""

from __future__ import annotations

from collections.abc import Sequence

# Palette alignée sur l'interface (style du projet).
_PRIMAIRE = "#4F46E5"
_ACCENT = "#EA580C"
_TEXTE = "#1E1B4B"
_GRILLE = "#C7D2FE"
_MUET = "#64748B"


def courbe_taux_temperature(
    points: Sequence[tuple[float, float]],
    taux_uniforme: float | None = None,
    titre: str = "Taux de succès en fonction de la température T",
) -> str:
    """Construit le SVG de la courbe.

    `points` : liste de couples (T, taux) triés par T croissant (T = 0 pour le
    glouton). `taux_uniforme` : si fourni, trace la référence uniforme en
    pointillés. Les taux sont dans [0, 1].
    """
    largeur, hauteur = 720, 440
    marge_g, marge_d, marge_h, marge_b = 70, 40, 54, 70
    aire_l = largeur - marge_g - marge_d
    aire_h = hauteur - marge_h - marge_b

    n = len(points)

    def x(indice: int) -> float:
        # Graduations régulières (une colonne par réglage), plus lisibles.
        if n <= 1:
            return marge_g + aire_l / 2
        return marge_g + (indice / (n - 1)) * aire_l

    def y(taux: float) -> float:
        return marge_h + (1 - taux) * aire_h

    morceaux: list[str] = []
    morceaux.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" '
        f'font-family="Segoe UI, Arial, sans-serif">'
    )
    morceaux.append(f'<rect width="{largeur}" height="{hauteur}" fill="white"/>')
    morceaux.append(
        f'<text x="{largeur/2}" y="30" text-anchor="middle" font-size="18" '
        f'font-weight="700" fill="{_TEXTE}">{titre}</text>'
    )

    # Grille horizontale + étiquettes de l'axe Y (en pourcentage).
    for k in range(5):
        taux = k / 4
        yy = y(taux)
        morceaux.append(
            f'<line x1="{marge_g}" y1="{yy:.1f}" x2="{largeur-marge_d}" y2="{yy:.1f}" '
            f'stroke="{_GRILLE}" stroke-width="1"/>'
        )
        morceaux.append(
            f'<text x="{marge_g-10}" y="{yy+4:.1f}" text-anchor="end" font-size="12" '
            f'fill="{_MUET}">{int(taux*100)} %</text>'
        )

    # Axe X : une graduation régulière par réglage (label = valeur de T).
    for indice, (t, _) in enumerate(points):
        xx = x(indice)
        etiquette = "0 (glouton)" if t == 0 else f"{t:g}"
        morceaux.append(
            f'<line x1="{xx:.1f}" y1="{marge_h}" x2="{xx:.1f}" y2="{marge_h+aire_h}" '
            f'stroke="{_GRILLE}" stroke-width="1" stroke-dasharray="2 4"/>'
        )
        morceaux.append(
            f'<text x="{xx:.1f}" y="{marge_h+aire_h+20:.1f}" text-anchor="middle" '
            f'font-size="12" fill="{_MUET}">{etiquette}</text>'
        )

    morceaux.append(
        f'<text x="{marge_g+aire_l/2:.1f}" y="{hauteur-18}" text-anchor="middle" '
        f'font-size="13" fill="{_TEXTE}">Température T</text>'
    )

    # Référence uniforme (ligne orange en pointillés), étiquette à gauche.
    if taux_uniforme is not None:
        yu = y(taux_uniforme)
        morceaux.append(
            f'<line x1="{marge_g}" y1="{yu:.1f}" x2="{largeur-marge_d}" y2="{yu:.1f}" '
            f'stroke="{_ACCENT}" stroke-width="2" stroke-dasharray="6 5"/>'
        )
        morceaux.append(
            f'<text x="{marge_g+aire_l*0.18:.1f}" y="{yu-8:.1f}" text-anchor="start" '
            f'font-size="12" font-weight="700" fill="{_ACCENT}">'
            f'référence uniforme : {taux_uniforme*100:.1f} %</text>'
        )

    # Courbe softmax / glouton (ligne indigo + points).
    chemin = " ".join(f"{x(i):.1f},{y(taux):.1f}" for i, (_, taux) in enumerate(points))
    morceaux.append(
        f'<polyline points="{chemin}" fill="none" stroke="{_PRIMAIRE}" stroke-width="3" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )
    for indice, (_, taux) in enumerate(points):
        morceaux.append(
            f'<circle cx="{x(indice):.1f}" cy="{y(taux):.1f}" r="5" fill="{_PRIMAIRE}"/>'
        )
        morceaux.append(
            f'<text x="{x(indice):.1f}" y="{y(taux)-12:.1f}" text-anchor="middle" '
            f'font-size="11" font-weight="700" fill="{_PRIMAIRE}">{taux*100:.1f}%</text>'
        )

    morceaux.append("</svg>")
    return "\n".join(morceaux)


def ecrire_courbe_svg(chemin, points, taux_uniforme=None, titre=None) -> None:
    """Écrit la courbe SVG dans un fichier."""
    from pathlib import Path

    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    svg = (courbe_taux_temperature(points, taux_uniforme, titre)
           if titre else courbe_taux_temperature(points, taux_uniforme))
    chemin.write_text(svg, encoding="utf-8")
