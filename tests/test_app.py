"""Tests d'intégration Pygame SANS affichage de l'application (snake/app.py).

Machine à états : MENU → RÈGLES / DIFFICULTÉ → JEU (pause, défaite, victoire).
Driver vidéo « dummy » ici ; le rendu réel sur Xvfb :99 est testé en E5/E6
(tests graphiques et parcours de bout en bout).

Les fixtures d'état préparé (défaite par le mur, victoire) sont réservées aux
tests d'intégration ; les parcours E2E réels (E6) n'utilisent que les
véritables commandes de l'application.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import json
import random
import tempfile
import unittest

import pygame

from snake.app import App, Screen
from snake.config import GRID_SIZE, WINDOW_HEIGHT, WINDOW_WIDTH
from snake.logic import Direction, GameState

# Initialisation ciblée (jeu muet) : évite la sonde ALSA bruyante.
pygame.display.init()
pygame.font.init()


def keydown(touche):
    return pygame.event.Event(pygame.KEYDOWN, key=touche)


class TestAppState(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.score_path = os.path.join(self.tmp.name, "best_score.json")
        self.app = App(score_path=self.score_path, rng_seed=42)

    def tearDown(self):
        pygame.quit()
        self.tmp.cleanup()

    # ---------------------------------------------------------------- menu

    def test_ouverture_sur_le_menu(self):
        self.assertIs(self.app.screen, Screen.MENU)
        self.assertIsNone(self.app.game)
        self.assertEqual(
            (self.app.surface.get_width(), self.app.surface.get_height()),
            (WINDOW_WIDTH, WINDOW_HEIGHT),
        )

    def test_navigation_menu_haut_bas(self):
        self.assertEqual(self.app.menu_index, 0)  # Jouer
        self.app.handle_event(keydown(pygame.K_s))
        self.assertEqual(self.app.menu_index, 1)  # Règles
        self.app.handle_event(keydown(pygame.K_DOWN))
        self.assertEqual(self.app.menu_index, 2)  # Quitter
        self.app.handle_event(keydown(pygame.K_w))
        self.assertEqual(self.app.menu_index, 1)
        self.app.handle_event(keydown(pygame.K_UP))
        self.assertEqual(self.app.menu_index, 0)

    def test_menu_jouer_difficulte_puis_partie(self):
        self.app.handle_event(keydown(pygame.K_RETURN))  # Jouer
        self.assertIs(self.app.screen, Screen.DIFFICULTE)
        self.app.handle_event(keydown(pygame.K_RETURN))  # Facile (sélection par défaut)
        self.assertIs(self.app.screen, Screen.JEU)
        self.assertEqual(self.app.game.difficulty, "facile")
        self.assertIs(self.app.game.state, GameState.PLAYING)

    def test_selection_difficulte_moyen(self):
        self.app.handle_event(keydown(pygame.K_RETURN))  # Jouer
        self.app.handle_event(keydown(pygame.K_s))       # Moyen
        self.app.handle_event(keydown(pygame.K_RETURN))
        self.assertEqual(self.app.game.difficulty, "moyen")

    def test_menu_regles_aller_retour(self):
        self.app.handle_event(keydown(pygame.K_s))       # Règles
        self.app.handle_event(keydown(pygame.K_RETURN))
        self.assertIs(self.app.screen, Screen.RULES)
        self.app.handle_event(keydown(pygame.K_ESCAPE))
        self.assertIs(self.app.screen, Screen.MENU)

    def test_menu_quitter(self):
        self.app.handle_event(keydown(pygame.K_s))
        self.app.handle_event(keydown(pygame.K_s))       # Quitter
        self.assertFalse(self.app.handle_event(keydown(pygame.K_RETURN)))

    def test_fermeture_fenetre_Quit_event(self):
        self.assertFalse(self.app.handle_event(pygame.event.Event(pygame.QUIT)))

    # ---------------------------------------------------------------- jeu

    def test_touches_direction_en_jeu(self):
        demarrer_partie(self.app, "facile")
        self.app.handle_event(keydown(pygame.K_w))
        self.app.update(0.25)  # > intervalle 1/5 s : au moins un pas
        self.assertEqual(self.app.game.snake[0], (10, 9))
        self.assertIs(self.app.game.direction, Direction.UP)

    def test_pause_puis_reprise_en_jeu(self):
        demarrer_partie(self.app, "facile")
        self.app.handle_event(keydown(pygame.K_ESCAPE))
        self.assertIs(self.app.game.state, GameState.PAUSED)
        avant = list(self.app.game.snake)
        self.app.update(0.5)
        self.assertEqual(self.app.game.snake, avant)  # rien ne bouge en pause
        self.app.handle_event(keydown(pygame.K_ESCAPE))
        self.assertIs(self.app.game.state, GameState.PLAYING)
        self.app.update(0.5)
        self.assertNotEqual(self.app.game.snake, avant)

    def test_defaite_par_le_mur_transition_et_best_score(self):
        demarrer_partie(self.app, "facile")
        # Départ (10,10) direction droite : 11 pas atteignent le mur.
        aller_a_la_defaite(self.app)
        self.assertIs(self.app.screen, Screen.DEFAITE)
        self.assertIs(self.app.game.state, GameState.GAME_OVER)
        # Meilleur score conservé dans le fichier.
        with open(self.score_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"best_score": self.app.game.score})

    def test_recommencer_apres_defaite(self):
        demarrer_partie(self.app, "facile")
        aller_a_la_defaite(self.app)
        self.app.handle_event(keydown(pygame.K_r))
        self.assertIs(self.app.screen, Screen.JEU)
        self.assertEqual(self.app.game.score, 0)
        self.assertEqual(self.app.game.snake, [(10, 10), (9, 10), (8, 10)])
        self.assertIs(self.app.game.state, GameState.PLAYING)

    def test_quitter_apres_defaite(self):
        demarrer_partie(self.app, "facile")
        aller_a_la_defaite(self.app)
        self.assertFalse(self.app.handle_event(keydown(pygame.K_q)))

    def test_defaite_met_a_jour_meilleur_score_inchange_si_inferieur(self):
        # Premier record de 3, puis défaite rapide avec score 0 : le meilleur reste 3.
        with open(self.score_path, "w", encoding="utf-8") as f:
            json.dump({"best_score": 3}, f)
        app = App(score_path=self.score_path, rng_seed=7)
        try:
            demarrer_partie(app, "facile")
            aller_a_la_defaite(app)  # 0 mangée avant le mur (trajectoire droite)
            self.assertIs(app.screen, Screen.DEFAITE)
            with open(self.score_path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), {"best_score": 3})
        finally:
            pygame.quit()

    def test_victoire_grille_remplie_transition(self):
        demarrer_partie(self.app, "facile")
        jeu = self.app.game
        # Fixture d'intégration : serpent en serpentin, une case libre devant la tête.
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else reversed(range(GRID_SIZE))
            chemin.extend((x, y) for x in xs)
        jeu.snake = chemin[GRID_SIZE * GRID_SIZE - 2::-1]
        jeu.direction = Direction.LEFT
        jeu.food = chemin[-1]
        jeu.queue_direction(Direction.LEFT)
        self.app.update(1.0)
        self.assertIs(self.app.screen, Screen.VICTOIRE)
        self.assertIs(jeu.state, GameState.VICTORY)

    def test_victoire_enregistre_le_meilleur_score(self):
        demarrer_partie(self.app, "facile")
        jeu = self.app.game
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else reversed(range(GRID_SIZE))
            chemin.extend((x, y) for x in xs)
        jeu.score = 399
        jeu.snake = chemin[GRID_SIZE * GRID_SIZE - 2::-1]
        jeu.direction = Direction.LEFT
        jeu.food = chemin[-1]
        jeu.queue_direction(Direction.LEFT)
        self.app.update(1.0)
        self.assertIs(self.app.screen, Screen.VICTOIRE)
        with open(self.score_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"best_score": 400})

    # ------------------------------------------------------------- rendu

    def test_rendu_tous_les_ecrans_sans_erreur(self):
        self.app.render()  # MENU
        self.app.handle_event(keydown(pygame.K_s))
        self.app.handle_event(keydown(pygame.K_RETURN))
        self.app.render()  # RULES
        self.app.handle_event(keydown(pygame.K_ESCAPE))  # retour MENU (index 1)
        self.app.handle_event(keydown(pygame.K_w))       # remonte sur « Jouer »
        self.app.handle_event(keydown(pygame.K_RETURN))
        self.app.render()  # DIFFICULTE
        self.app.handle_event(keydown(pygame.K_RETURN))
        self.app.render()  # JEU
        self.app.handle_event(keydown(pygame.K_ESCAPE))
        self.app.render()  # JEU en pause (superposition)
        self.app.handle_event(keydown(pygame.K_ESCAPE))  # reprise
        aller_a_la_defaite(self.app)
        self.app.render()  # DEFAITE
        self.app.handle_event(keydown(pygame.K_r))
        self.app.render()  # JEU réinitialisé
        self.assertEqual(self.app.surface.get_size(), (WINDOW_WIDTH, WINDOW_HEIGHT))

    def test_aide_test_fichier_etat(self):
        """L'aide d'observation E2E (--state-file) écrit l'état réel en JSON."""
        import json as _json
        chemin_etat = os.path.join(self.tmp.name, "etat.json")
        app = App(score_path=self.score_path, rng_seed=1, state_file=chemin_etat)
        try:
            app.ecrire_etat()
            with open(chemin_etat, encoding="utf-8") as f:
                etat = _json.load(f)
            self.assertEqual(etat["screen"], "MENU")
            self.assertIsNone(etat["head"])
            self.assertIsNone(etat["score"])
            # Champs d'observation utilisés par le driver E2E.
            self.assertEqual(etat["menu_index"], 0)
            self.assertEqual(etat["difficulty_index"], 0)
            self.assertEqual(etat["best_score"], 0)  # fichier de score temporaire absent
            app.handle_event(keydown(pygame.K_RETURN))  # → DIFFICULTE
            app.handle_event(keydown(pygame.K_RETURN))  # Facile → JEU
            app.ecrire_etat()
            with open(chemin_etat, encoding="utf-8") as f:
                etat = _json.load(f)
            self.assertEqual(etat["screen"], "JEU")
            self.assertEqual(etat["difficulty"], "facile")
            self.assertEqual(etat["head"], [10, 10])
            self.assertEqual(etat["length"], 3)
            self.assertEqual(etat["speed"], 5.0)
            self.assertIsNotNone(etat["food"])
            self.assertEqual(len(etat["snake"]), 3)
            self.assertNotIn(tuple(etat["food"]), [(10, 10), (9, 10), (8, 10)])
            # Sans state_file : aucun fichier, aucun effet.
            app2 = App(score_path=self.score_path)
            app2.ecrire_etat()  # ne lève pas
        finally:
            pygame.quit()

    def test_rendu_ecran_victoire_sans_erreur(self):
        demarrer_partie(self.app, "facile")
        jeu = self.app.game
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else reversed(range(GRID_SIZE))
            chemin.extend((x, y) for x in xs)
        jeu.snake = chemin[GRID_SIZE * GRID_SIZE - 2::-1]
        jeu.direction = Direction.LEFT
        jeu.food = chemin[-1]
        jeu.queue_direction(Direction.LEFT)
        self.app.update(1.0)
        self.app.render()


def aller_a_la_defaite(app):
    """Joue réellement jusqu'à la collision avec le mur (sans tricher sur l'état).

    L'application limite les pas de logique par image (MAX_STEPS_PER_FRAME) ;
    on enchaîne donc plusieurs mises à jour de 0,5 s. Départ (10,10) direction
    droite : la collision survient au 11ᵉ pas, soit au plus 6 images.
    """
    for _ in range(10):
        if app.screen is not Screen.JEU:
            break
        app.update(0.5)
    assert app.screen is Screen.DEFAITE, "la défaite par le mur n'est pas survenue"


def demarrer_partie(app, difficulte):
    """Aide : atteint l'écran JEU via les véritables commandes du menu."""
    app.handle_event(keydown(pygame.K_RETURN))  # Jouer
    index = {"facile": 0, "moyen": 1, "difficile": 2}[difficulte]
    for _ in range(index):
        app.handle_event(keydown(pygame.K_s))
    app.handle_event(keydown(pygame.K_RETURN))
    assert app.screen is Screen.JEU


def manger_n_fois(app, n):
    """Fixture : mange n nourritures en les plaçant devant la tête."""
    for _ in range(n):
        tete = app.game.snake[0]
        d = app.game.direction
        app.game.food = (tete[0] + d.dx, tete[1] + d.dy)
        app.update(0.25)


class TestRevueFinale(unittest.TestCase):
    """Correctifs issus de la revue de code indépendante (E7, mission §13)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.score_path = os.path.join(self.tmp.name, "best_score.json")
        self.app = App(score_path=self.score_path, rng_seed=42)

    def tearDown(self):
        pygame.quit()
        self.tmp.cleanup()

    def test_quitter_enregistre_le_meilleur_score(self):
        demarrer_partie(self.app, "facile")
        manger_n_fois(self.app, 2)
        self.assertFalse(self.app.handle_event(keydown(pygame.K_q)))
        with open(self.score_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"best_score": 2})

    def test_reprendre_enregistre_le_meilleur_score(self):
        demarrer_partie(self.app, "facile")
        manger_n_fois(self.app, 2)
        self.assertTrue(self.app.handle_event(keydown(pygame.K_r)))
        with open(self.score_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"best_score": 2})
        self.assertEqual(self.app.game.score, 0)  # partie réinitialisée

    def test_fermeture_fenetre_enregistre_le_meilleur_score(self):
        demarrer_partie(self.app, "facile")
        manger_n_fois(self.app, 3)
        self.assertFalse(self.app.handle_event(pygame.event.Event(pygame.QUIT)))
        with open(self.score_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"best_score": 3})

    def test_alpha_fige_en_pause(self):
        demarrer_partie(self.app, "facile")
        self.app.update(0.1)  # mi-chemin d'un pas (intervalle 0,2 s)
        alpha_avant = self.app.alpha
        self.assertAlmostEqual(alpha_avant, 0.5, places=2)
        self.app.handle_event(keydown(pygame.K_ESCAPE))  # pause
        self.assertAlmostEqual(self.app.alpha, alpha_avant, places=2)
        tete_pause = self.app.game.snake[0]
        self.app.update(0.3)  # rien n'avance en pause
        self.assertAlmostEqual(self.app.alpha, alpha_avant, places=2)
        self.assertEqual(self.app.game.snake[0], tete_pause)

    def test_egalite_au_record_pas_de_nouveau_record(self):
        with open(self.score_path, "w", encoding="utf-8") as f:
            json.dump({"best_score": 5}, f)
        app = App(score_path=self.score_path, rng_seed=7)
        try:
            demarrer_partie(app, "facile")
            manger_n_fois(app, 5)      # score 5, tête en (15,10)
            aller_a_la_defaite(app)    # mur : score final 5, égalité
            self.assertEqual(app.game.score, 5)
            self.assertFalse(app.nouveau_record)
        finally:
            pygame.quit()

    def test_record_superieur_est_nouveau_record(self):
        with open(self.score_path, "w", encoding="utf-8") as f:
            json.dump({"best_score": 5}, f)
        app = App(score_path=self.score_path, rng_seed=7)
        try:
            demarrer_partie(app, "facile")
            manger_n_fois(app, 6)      # score 6 > record 5
            aller_a_la_defaite(app)
            self.assertEqual(app.game.score, 6)
            self.assertTrue(app.nouveau_record)
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main()