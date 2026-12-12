"""Tests d'intégration Pygame SANS affichage des commandes clavier (mission §10).

- correspondance exacte des commandes QWERTY WASD ;
- commandes avec les flèches directionnelles ;
- équivalence des deux systèmes de commandes ;
- vérification réelle des constantes pygame.K_* (valeurs observées en E1) ;
- pipeline d'événements pygame réel (event.post → handle_event → Game) ;
- actions : pause/reprise (Échap, P), recommencer (R), quitter (Q).

Driver vidéo « dummy » : aucun affichage, distinct des tests graphiques E5/E6.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import random
import unittest

import pygame

from snake import controls
from snake.logic import Direction, Game, GameState

# Initialisation ciblée (jeu muet) : évite la sonde ALSA bruyante.
pygame.display.init()
pygame.font.init()


class TestMappingTouches(unittest.TestCase):
    def test_correspondance_exacte_wasd(self):
        self.assertIs(controls.direction_from_key(pygame.K_w), Direction.UP)
        self.assertIs(controls.direction_from_key(pygame.K_a), Direction.LEFT)
        self.assertIs(controls.direction_from_key(pygame.K_s), Direction.DOWN)
        self.assertIs(controls.direction_from_key(pygame.K_d), Direction.RIGHT)

    def test_correspondance_exacte_fleches(self):
        self.assertIs(controls.direction_from_key(pygame.K_UP), Direction.UP)
        self.assertIs(controls.direction_from_key(pygame.K_DOWN), Direction.DOWN)
        self.assertIs(controls.direction_from_key(pygame.K_LEFT), Direction.LEFT)
        self.assertIs(controls.direction_from_key(pygame.K_RIGHT), Direction.RIGHT)

    def test_equivalence_wasd_fleches(self):
        paires = (
            (pygame.K_w, pygame.K_UP),
            (pygame.K_s, pygame.K_DOWN),
            (pygame.K_a, pygame.K_LEFT),
            (pygame.K_d, pygame.K_RIGHT),
        )
        for wasd, fleche in paires:
            self.assertIs(
                controls.direction_from_key(wasd),
                controls.direction_from_key(fleche),
                msg=f"{wasd} et {fleche} doivent produire le même déplacement",
            )

    def test_constantes_pygame_verifiees_reel(self):
        # Valeurs observées réellement sur ce serveur (test de rendu E1) :
        # si pygame changeait ces valeurs, ce test le signalerait.
        self.assertEqual(pygame.K_w, 119)
        self.assertEqual(pygame.K_a, 97)
        self.assertEqual(pygame.K_s, 115)
        self.assertEqual(pygame.K_d, 100)
        self.assertEqual(pygame.K_UP, 1073741906)
        self.assertEqual(pygame.K_DOWN, 1073741905)
        self.assertEqual(pygame.K_LEFT, 1073741904)
        self.assertEqual(pygame.K_RIGHT, 1073741903)

    def test_touches_sans_effet(self):
        self.assertIsNone(controls.direction_from_key(pygame.K_SPACE))
        self.assertIsNone(controls.direction_from_key(pygame.K_m))
        self.assertIsNone(controls.action_from_key(pygame.K_SPACE))

    def test_actions(self):
        self.assertEqual(controls.action_from_key(pygame.K_ESCAPE), "pause")
        self.assertEqual(controls.action_from_key(pygame.K_p), "pause")
        self.assertEqual(controls.action_from_key(pygame.K_r), "restart")
        self.assertEqual(controls.action_from_key(pygame.K_q), "quit")
        self.assertIsNone(controls.action_from_key(pygame.K_w))


class TestPipelineEvenements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # (Ré)initialisation : le tearDown d'autres fichiers de tests peut
        # avoir appelé pygame.quit() entre-temps.
        pygame.display.init()
        pygame.font.init()

    def setUp(self):
        self.game = Game("facile", rng=random.Random(1))

    def _envoyer(self, touche):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=touche))
        resultat = None
        for event in pygame.event.get():
            resultat = controls.handle_event(event, self.game)
        return resultat

    def test_w_produit_le_deplacement_haut(self):
        self.assertEqual(self._envoyer(pygame.K_w), "direction")
        self.game.step()
        self.assertEqual(self.game.snake[0], (10, 9))
        self.assertIs(self.game.direction, Direction.UP)

    def test_fleche_haut_equivalente_a_w(self):
        self.assertEqual(self._envoyer(pygame.K_UP), "direction")
        self.game.step()
        self.assertEqual(self.game.snake[0], (10, 9))

    def test_a_s_d_chaque_touche(self):
        # Droite (départ) → S (bas) → A (gauche) → W (haut) : chaque touche
        # produit le déplacement attendu, un tick entre chaque.
        self._envoyer(pygame.K_s)
        self.game.step()
        self.assertEqual(self.game.snake[0], (10, 11))
        self._envoyer(pygame.K_a)
        self.game.step()
        self.assertEqual(self.game.snake[0], (9, 11))
        self._envoyer(pygame.K_w)
        self.game.step()
        self.assertEqual(self.game.snake[0], (9, 10))

    def test_demi_tour_refuse_via_les_touches(self):
        # Départ direction droite : la touche A (gauche) est un demi-tour.
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
        avant = list(self.game.snake)
        for event in pygame.event.get():
            controls.handle_event(event, self.game)
        self.game.step()
        # Le serpent continue tout droit : aucun demi-tour.
        self.assertEqual(self.game.snake[0], (11, 10))
        self.assertEqual(self.game.direction, Direction.RIGHT)

    def test_pause_via_echap_puis_reprise(self):
        self.assertEqual(self._envoyer(pygame.K_ESCAPE), "pause")
        self.assertIs(self.game.state, GameState.PAUSED)
        avant = list(self.game.snake)
        self.game.step()
        self.assertEqual(self.game.snake, avant)  # le serpent ne bouge plus
        self.assertEqual(self._envoyer(pygame.K_ESCAPE), "pause")
        self.assertIs(self.game.state, GameState.PLAYING)
        self.game.step()
        self.assertNotEqual(self.game.snake, avant)

    def test_recommencer_via_r(self):
        # Revue E7 : controls ne réinitialise plus la partie lui-même (cela
        # consommait deux fois le RNG) — il retourne l'action « restart » ;
        # l'application pilote la réinitialisation (test_app).
        head = self.game.snake[0]
        self.game.food = (head[0] + 1, head[1])
        self.game.step()
        self.assertEqual(self.game.score, 1)
        self.assertEqual(self._envoyer(pygame.K_r), "restart")
        self.assertEqual(self.game.score, 1)  # pas de reset à ce niveau

    def test_q_declenche_l_action_quit(self):
        self.assertEqual(self._envoyer(pygame.K_q), "quit")

    def test_evenement_non_clavier_ignore(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        for event in pygame.event.get():
            self.assertIsNone(controls.handle_event(event, self.game))


if __name__ == "__main__":
    unittest.main()