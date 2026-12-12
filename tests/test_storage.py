"""Tests unitaires de la persistance du meilleur score (snake/storage.py).

Couvre la mission §10 : conservation du meilleur score, fichier absent,
fichier invalide/corrompu, types erronés, création du répertoire parent.
Les chemins sont injectés (répertoire temporaire) — aucun fichier personnel.
"""

import json
import os
import tempfile
import unittest

from snake.storage import HighScoreStore


class TestHighScoreStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "best_score.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_fichier_absent_retourne_zero(self):
        store = HighScoreStore(self.path)
        self.assertEqual(store.best_score, 0)

    def test_sauver_puis_recharger(self):
        HighScoreStore(self.path).submit(12)
        self.assertEqual(HighScoreStore(self.path).best_score, 12)

    def test_submit_ne_reduit_jamais_le_meilleur(self):
        store = HighScoreStore(self.path)
        store.submit(5)
        self.assertEqual(store.submit(3), 5)  # score inférieur ignoré
        self.assertEqual(store.best_score, 5)

    def test_submit_superieur_met_a_jour(self):
        store = HighScoreStore(self.path)
        store.submit(5)
        self.assertEqual(store.submit(9), 9)
        self.assertEqual(HighScoreStore(self.path).best_score, 9)

    def test_fichier_json_invalide_retourne_zero(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{pas du JSON {{{")
        self.assertEqual(HighScoreStore(self.path).best_score, 0)

    def test_cle_absente_retourne_zero(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"autre_cle": 3}, f)
        self.assertEqual(HighScoreStore(self.path).best_score, 0)

    def test_type_invalide_retourne_zero(self):
        for valeur in ("12", None, -3, 2.7, True):
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"best_score": valeur}, f)
            self.assertEqual(
                HighScoreStore(self.path).best_score, 0,
                msg=f"valeur {valeur!r} devrait être rejetée",
            )

    def test_submit_repare_un_fichier_corrompu(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("corrompu!!!")
        store = HighScoreStore(self.path)
        self.assertEqual(store.submit(4), 4)
        self.assertEqual(HighScoreStore(self.path).best_score, 4)

    def test_cree_le_repertoire_parent(self):
        imbrique = os.path.join(self.tmp.name, "sous", "dossier", "best_score.json")
        HighScoreStore(imbrique).submit(6)
        self.assertTrue(os.path.isfile(imbrique))
        self.assertEqual(HighScoreStore(imbrique).best_score, 6)

    def test_echec_d_ecriture_sans_lever(self):
        # Revue E7 : chemin non inscriptible (un dossier) — submit ne doit
        # jamais faire planter le jeu ; le meilleur reste en mémoire.
        dossier = os.path.join(self.tmp.name, "cible")
        os.makedirs(dossier)
        store = HighScoreStore(dossier)
        self.assertEqual(store.submit(3), 3)
        self.assertEqual(store.best_score, 3)

    def test_json_profond_retourne_zero(self):
        # Revue E7 : JSON récursivement profond → RecursionError toléré.
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("[" * 5000 + "]" * 5000)
        self.assertEqual(HighScoreStore(self.path).best_score, 0)

    def test_format_du_fichier(self):
        HighScoreStore(self.path).submit(8)
        with open(self.path, encoding="utf-8") as f:
            donnees = json.load(f)
        self.assertEqual(donnees, {"best_score": 8})


class TestCheminParDefaut(unittest.TestCase):
    def test_chemin_par_defaut_sous_xdg_config_home(self):
        from snake.storage import default_score_path
        tmp = tempfile.TemporaryDirectory()
        old = os.environ.get("XDG_CONFIG_HOME")
        os.environ["XDG_CONFIG_HOME"] = tmp.name
        try:
            chemin = default_score_path()
            self.assertEqual(chemin, os.path.join(tmp.name, "snake-qwen4", "best_score.json"))
        finally:
            if old is None:
                del os.environ["XDG_CONFIG_HOME"]
            else:
                os.environ["XDG_CONFIG_HOME"] = old
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()