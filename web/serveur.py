"""Serveur web minimal (bibliothèque standard) pour l'interface de simulation.

Lance, depuis la racine du dépôt :

    python web/serveur.py

puis ouvre http://127.0.0.1:8000 dans un navigateur.

Le serveur n'utilise que `http.server` (aucune dépendance). Il sert les
fichiers statiques de `web/static/` et expose une petite API JSON qui appelle
la couche `web/simulation.py` (laquelle s'appuie sur le cœur `sac_a_dos`).
"""

from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

# Rend le paquet `sac_a_dos` importable quel que soit le dossier de lancement.
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from web import simulation  # noqa: E402

DOSSIER_STATIC = Path(__file__).resolve().parent / "static"

TYPES_MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".json": "application/json; charset=utf-8",
}


class Gestionnaire(BaseHTTPRequestHandler):
    """Gère les requêtes GET (fichiers statiques) et POST (API JSON)."""

    # --- Outils de réponse -------------------------------------------------

    def _envoyer_json(self, donnees: dict, code: int = 200) -> None:
        corps = json.dumps(donnees, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def _envoyer_fichier(self, chemin: Path) -> None:
        if not chemin.is_file():
            self._envoyer_json({"erreur": "introuvable"}, 404)
            return
        corps = chemin.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TYPES_MIME.get(chemin.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def _lire_corps_json(self) -> dict:
        longueur = int(self.headers.get("Content-Length", 0))
        if longueur == 0:
            return {}
        return json.loads(self.rfile.read(longueur).decode("utf-8"))

    # --- Routage -----------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 (nom imposé par http.server)
        chemin = urlparse(self.path).path

        if chemin == "/" or chemin == "/index.html":
            self._envoyer_fichier(DOSSIER_STATIC / "index.html")
            return

        if chemin == "/api/instances":
            self._envoyer_json({"instances": simulation.liste_instances()})
            return

        if chemin.startswith("/static/"):
            # On empêche toute remontée de dossier (../).
            relatif = chemin[len("/static/"):]
            cible = (DOSSIER_STATIC / relatif).resolve()
            if DOSSIER_STATIC.resolve() in cible.parents:
                self._envoyer_fichier(cible)
            else:
                self._envoyer_json({"erreur": "chemin invalide"}, 403)
            return

        self._envoyer_json({"erreur": "route inconnue"}, 404)

    def do_POST(self) -> None:  # noqa: N802
        chemin = urlparse(self.path).path
        try:
            corps = self._lire_corps_json()
            politique = corps.get("politique", "uniforme")
            temperature = float(corps.get("temperature", simulation.TEMPERATURE_DEFAUT))
            if chemin == "/api/tentative":
                resultat = simulation.tracer_tentative(
                    corps["instance"], int(corps.get("graine", 101)),
                    politique, temperature,
                )
            elif chemin == "/api/simuler":
                resultat = simulation.simuler(
                    corps["instance"], int(corps.get("graine", 101)),
                    int(corps.get("nb_tentatives", 300)), politique, temperature,
                )
            elif chemin == "/api/solveur":
                resultat = simulation.resoudre_budget(
                    corps["instance"], int(corps.get("graine", 101)),
                    int(corps.get("budget", 300)), politique, temperature,
                )
            elif chemin == "/api/mesurer":
                resultat = simulation.mesurer_graines_reference(
                    corps["instance"], int(corps.get("nb_tentatives", 300)),
                    politique, temperature,
                )
            elif chemin == "/api/courbe":
                resultat = simulation.balayer_temperatures(
                    corps["instance"], int(corps.get("nb_tentatives", 300)),
                )
            else:
                self._envoyer_json({"erreur": "route inconnue"}, 404)
                return
            self._envoyer_json(resultat)
        except (KeyError, ValueError, FileNotFoundError) as erreur:
            self._envoyer_json({"erreur": str(erreur)}, 400)

    def log_message(self, *args) -> None:  # noqa: N802
        # Journalisation discrète (on garde la sortie propre).
        pass


def demarrer(hote: str = "127.0.0.1", port: int | None = None) -> None:
    port = port or int(os.environ.get("PORT", "8000"))
    serveur = ThreadingHTTPServer((hote, port), Gestionnaire)
    print(f"Sac à Dos Lab — interface web prête sur http://{hote}:{port}")
    print("Ctrl+C pour arrêter.")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
        serveur.server_close()


if __name__ == "__main__":
    demarrer()
