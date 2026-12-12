"""Persistance du meilleur score dans un fichier JSON — aucune dépendance pygame.

Format du fichier : {"best_score": <entier positif>}
Comportement défini par les tests : fichier absent/invalide/corrompu → 0,
jamais de régression du meilleur score, répertoire parent créé au besoin.
"""

import json
import os

BEST_SCORE_KEY = "best_score"


class HighScoreStore:
    """Charge, conserve et met à jour le meilleur score."""

    def __init__(self, path):
        self.path = path
        self._best = self._load()

    def _load(self):
        try:
            with open(self.path, encoding="utf-8") as fichier:
                donnees = json.load(fichier)
        except (OSError, ValueError, RecursionError):
            # Fichier absent, illisible, JSON invalide ou trop profond : 0.
            return 0
        if not isinstance(donnees, dict):
            return 0
        valeur = donnees.get(BEST_SCORE_KEY)
        # bool est un sous-type d'int en Python : rejet explicite.
        if isinstance(valeur, bool) or not isinstance(valeur, int) or valeur < 0:
            return 0
        return valeur

    @property
    def best_score(self):
        return self._best

    def submit(self, score):
        """Enregistre un score de partie ; retourne le meilleur (jamais décroissant).

        Le fichier est toujours réécrit (même sans record) : la sauvegarde
        existe alors dès la première partie, y compris avec un score nul.
        """
        if isinstance(score, int) and not isinstance(score, bool) and score > self._best:
            self._best = score
        self._save()
        return self._best

    def _save(self):
        # Écriture atomique (tmp + replace) et non bloquante : un disque en
        # lecture seule ou un chemin invalide ne doit jamais faire planter
        # le jeu — le meilleur score reste alors en mémoire.
        try:
            parent = os.path.dirname(self.path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fichier:
                json.dump({BEST_SCORE_KEY: self._best}, fichier)
            os.replace(tmp, self.path)
        except OSError:
            pass


def default_score_path():
    """Chemin par défaut : $XDG_CONFIG_HOME/snake-qwen4/best_score.json."""
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config"
    )
    return os.path.join(base, "snake-qwen4", "best_score.json")