"""Tests unitaires de la logique pure du Snake (aucun pygame).

Ces tests couvrent la liste minimale de la mission §10 :
initialisation, déplacements, demi-tours, changements rapides de direction,
nourriture sur case libre, agrandissement, score, vitesse, difficultés,
collisions (bords, corps, obstacles), pause, victoire, défaite, réinitialisation.
"""

import random
import unittest

from snake.config import DIFFICULTIES, FOODS_PER_SPEED_STEP, GRID_SIZE
from snake.logic import Direction, Game, GameState


def eat_n_times(game, n):
    """Mange n nourritures en plaçant la nourriture devant la tête (fixture de test)."""
    for _ in range(n):
        head = game.snake[0]
        d = game.direction
        game.food = (head[0] + d.dx, head[1] + d.dy)
        game.step()


class TestInitialisation(unittest.TestCase):
    def test_etat_initial_partie(self):
        game = Game("facile", rng=random.Random(1))
        self.assertEqual(game.snake, [(10, 10), (9, 10), (8, 10)])
        self.assertEqual(game.direction, Direction.RIGHT)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.state, GameState.PLAYING)
        self.assertEqual(len(game.snake), 3)

    def test_nourriture_initiale_sur_case_libre(self):
        game = Game("facile", rng=random.Random(1))
        self.assertIn(game.food, game._free_cells())
        self.assertNotIn(game.food, game.snake)

    def test_vitesse_initiale_selon_difficulte(self):
        for nom, cfg in DIFFICULTIES.items():
            game = Game(nom, rng=random.Random(1))
            self.assertEqual(game.speed, cfg["start_speed"])


class TestDeplacements(unittest.TestCase):
    def test_deplacement_droite(self):
        game = Game("facile", rng=random.Random(1))
        game.step()
        self.assertEqual(game.snake[0], (11, 10))
        self.assertEqual(len(game.snake), 3)
        self.assertNotIn((8, 10), game.snake)

    def test_deplacement_haut(self):
        game = Game("facile", rng=random.Random(1))
        self.assertTrue(game.queue_direction(Direction.UP))
        game.step()
        self.assertEqual(game.snake[0], (10, 9))

    def test_deplacement_bas(self):
        game = Game("facile", rng=random.Random(1))
        self.assertTrue(game.queue_direction(Direction.DOWN))
        game.step()
        self.assertEqual(game.snake[0], (10, 11))

    def test_deplacement_gauche_impossible_depart_droite(self):
        # La tête part vers la droite : la gauche est un demi-tour, interdit.
        game = Game("facile", rng=random.Random(1))
        self.assertFalse(game.queue_direction(Direction.LEFT))
        game.step()
        self.assertEqual(game.snake[0], (11, 10))


class TestDemiTourEtFileDirection(unittest.TestCase):
    def test_interdiction_demi_tour(self):
        game = Game("facile", rng=random.Random(1))
        self.assertFalse(game.queue_direction(Direction.LEFT))
        self.assertEqual(game.direction, Direction.RIGHT)

    def test_interdiction_demi_tour_apres_rotation(self):
        game = Game("facile", rng=random.Random(1))
        game.queue_direction(Direction.UP)
        game.step()
        # Maintenant direction = UP ; LEFT est autorisé, DOWN est un demi-tour.
        self.assertFalse(game.queue_direction(Direction.DOWN))
        self.assertTrue(game.queue_direction(Direction.LEFT))

    def test_changements_rapides_de_direction(self):
        game = Game("facile", rng=random.Random(1))
        # File de 2 directions : UP puis LEFT, appliquées une par tick.
        self.assertTrue(game.queue_direction(Direction.UP))
        self.assertTrue(game.queue_direction(Direction.LEFT))
        game.step()
        self.assertEqual(game.direction, Direction.UP)
        self.assertEqual(game.snake[0], (10, 9))
        game.step()
        self.assertEqual(game.direction, Direction.LEFT)
        self.assertEqual(game.snake[0], (9, 9))

    def test_file_saturee_refusée(self):
        game = Game("facile", rng=random.Random(1))
        game.queue_direction(Direction.UP)
        game.queue_direction(Direction.LEFT)
        # File pleine (2) : la suivante est refusée.
        self.assertFalse(game.queue_direction(Direction.DOWN))

    def test_direction_identique_refusee_sans_occuper_la_file(self):
        # Revue E7 : une direction identique à la référence est refusée et
        # n'occupe pas un emplacement — un virage ultérieur reste possible.
        game = Game("facile", rng=random.Random(1))
        self.assertTrue(game.queue_direction(Direction.UP))
        self.assertFalse(game.queue_direction(Direction.UP))
        self.assertTrue(game.queue_direction(Direction.LEFT))


class TestNourriture(unittest.TestCase):
    def test_nourriture_toujours_sur_case_libre(self):
        for seed in range(30):
            game = Game("difficile", rng=random.Random(seed))
            self.assertIn(game.food, game._free_cells())
            self.assertNotIn(game.food, game.snake)
            self.assertNotIn(game.food, game.obstacles)

    def test_nourritureDeterminisme_meme_graine(self):
        séquences = []
        for _ in range(2):
            game = Game("facile", rng=random.Random(7))
            seq = [game.food]
            eat_n_times(game, 4)
            seq.append(game.food)
            séquences.append(seq)
        self.assertEqual(séquences[0], séquences[1])

    def test_agrandissement_en_mangeant(self):
        game = Game("facile", rng=random.Random(1))
        longueur_avant = len(game.snake)
        eat_n_times(game, 1)
        self.assertEqual(len(game.snake), longueur_avant + 1)

    def test_score_calcul(self):
        game = Game("facile", rng=random.Random(1))
        eat_n_times(game, 3)
        self.assertEqual(game.score, 3)
        self.assertEqual(game.foods_eaten, 3)


class TestVitesse(unittest.TestCase):
    def test_aucun_palier_avant_5_mangees(self):
        game = Game("facile", rng=random.Random(1))
        eat_n_times(game, FOODS_PER_SPEED_STEP - 1)
        self.assertEqual(game.speed, DIFFICULTIES["facile"]["start_speed"])

    def test_palier_toutes_les_5_mangees(self):
        game = Game("facile", rng=random.Random(1))
        eat_n_times(game, FOODS_PER_SPEED_STEP)
        self.assertAlmostEqual(game.speed, 5.0 + 0.5, places=6)

    def test_plafond_vitesse(self):
        game = Game("facile", rng=random.Random(1))
        game.speed = 9.8
        eat_n_times(game, FOODS_PER_SPEED_STEP)
        self.assertEqual(game.speed, DIFFICULTIES["facile"]["max_speed"])

    def test_intervalle_temps_inverse_de_vitesse(self):
        game = Game("moyen", rng=random.Random(1))
        self.assertAlmostEqual(game.tick_interval, 1.0 / 8.0, places=6)


class TestCollisions(unittest.TestCase):
    def test_collision_mur_droit(self):
        game = Game("facile", rng=random.Random(1))
        # La tête part de x=10 vers la droite : 10 pas pour atteindre le mur.
        for _ in range(9):
            game.step()
        self.assertEqual(game.state, GameState.PLAYING)
        self.assertEqual(game.snake[0], (19, 10))
        game.step()
        self.assertEqual(game.state, GameState.GAME_OVER)

    def test_collision_mur_haut(self):
        game = Game("facile", rng=random.Random(1))
        game.queue_direction(Direction.UP)
        # 10 pas pour atteindre y=0 (jouable), le 11ᵉ sort de la grille.
        for _ in range(11):
            game.step()
        self.assertEqual(game.state, GameState.GAME_OVER)
        for x, y in game.snake:
            self.assertGreaterEqual(y, 0)

    def test_collision_corps_du_serpent(self):
        game = Game("facile", rng=random.Random(1))
        # Fixture : serpent en U, la tête (5,5) va vers (5,6) qui est le corps.
        game.snake = [(5, 5), (6, 5), (6, 6), (5, 6), (4, 6)]
        game.direction = Direction.RIGHT
        game.food = (0, 0)
        game.queue_direction(Direction.DOWN)
        game.step()
        self.assertEqual(game.state, GameState.GAME_OVER)

    def test_case_de_la_queue_vacante_autorisee(self):
        game = Game("facile", rng=random.Random(1))
        # Fixture : la tête (5,5) vise la queue (5,6) qui va se déplacer.
        game.snake = [(5, 5), (6, 5), (6, 6), (5, 6)]
        game.direction = Direction.RIGHT
        game.food = (0, 0)
        game.queue_direction(Direction.DOWN)
        game.step()
        self.assertEqual(game.state, GameState.PLAYING)
        self.assertEqual(game.snake[0], (5, 6))

    def test_steps_ignores_apres_game_over(self):
        game = Game("facile", rng=random.Random(1))
        game.state = GameState.GAME_OVER
        avant = list(game.snake)
        game.step()
        self.assertEqual(game.snake, avant)


class TestObstacles(unittest.TestCase):
    def test_obstacles_uniquement_en_difficile(self):
        self.assertEqual(len(Game("facile", rng=random.Random(1)).obstacles), 0)
        self.assertEqual(len(Game("moyen", rng=random.Random(1)).obstacles), 0)
        self.assertGreater(len(Game("difficile", rng=random.Random(1)).obstacles), 0)

    def test_obstacles_symetriques_et_dans_la_grille(self):
        obstacles = Game("difficile", rng=random.Random(1)).obstacles
        for x, y in obstacles:
            self.assertIn((19 - x, 19 - y), obstacles)  # symétrie centrale
            self.assertIn((x, 19 - y), obstacles)       # symétrie horizontale
            self.assertIn((19 - x, y), obstacles)       # symétrie verticale
            self.assertGreaterEqual(x, 0)
            self.assertLess(x, GRID_SIZE)
            self.assertGreaterEqual(y, 0)
            self.assertLess(y, GRID_SIZE)

    def test_collision_obstacle(self):
        game = Game("difficile", rng=random.Random(1))
        obstacle = sorted(game.obstacles)[0]
        # Place la tête juste au-dessus de l'obstacle et fais-la tomber dessus.
        x, y = obstacle
        game.snake = [(x, y - 1), (x, y - 2), (x, y - 3)]
        game.direction = Direction.DOWN
        game.food = (0, 0)
        game.step()
        self.assertEqual(game.state, GameState.GAME_OVER)

    def test_nourriture_jamais_sur_obstacle(self):
        # On teste la génération elle-même (_spawn_food), pas une nourriture
        # forcée par la fixture eat_n_times qui peut viser une case d'obstacle.
        for seed in range(30):
            game = Game("difficile", rng=random.Random(seed))
            for _ in range(5):
                game._spawn_food()
                self.assertNotIn(game.food, game.obstacles)
                self.assertIn(game.food, game._free_cells())


class TestPause(unittest.TestCase):
    def test_pause_et_reprise(self):
        game = Game("facile", rng=random.Random(1))
        self.assertTrue(game.toggle_pause())
        self.assertEqual(game.state, GameState.PAUSED)
        avant = list(game.snake)
        game.step()
        self.assertEqual(game.snake, avant)  # le serpent ne bouge plus
        self.assertTrue(game.toggle_pause())
        self.assertEqual(game.state, GameState.PLAYING)
        game.step()
        self.assertNotEqual(game.snake, avant)

    def test_pause_ignored_apres_game_over(self):
        game = Game("facile", rng=random.Random(1))
        game.state = GameState.GAME_OVER
        self.assertFalse(game.toggle_pause())


class TestVictoire(unittest.TestCase):
    def test_victoire_grille_remplie(self):
        game = Game("facile", rng=random.Random(1))
        # Fixture : serpent en serpentin occupant toutes les cases sauf la dernière.
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else reversed(range(GRID_SIZE))
            chemin.extend((x, y) for x in xs)
        game.snake = chemin[GRID_SIZE * GRID_SIZE - 2::-1]  # tête = avant-dernière case
        game.direction = Direction.LEFT
        game.food = chemin[-1]
        game.queue_direction(Direction.LEFT)
        game.step()
        self.assertEqual(game.state, GameState.VICTORY)
        self.assertEqual(len(game.snake), GRID_SIZE * GRID_SIZE)
        self.assertEqual(game.score, 1)


class TestReinitialisation(unittest.TestCase):
    def test_reset_complet(self):
        game = Game("moyen", rng=random.Random(1))
        eat_n_times(game, 6)
        game.queue_direction(Direction.UP)
        game.step()
        game.reset()
        self.assertEqual(game.snake, [(10, 10), (9, 10), (8, 10)])
        self.assertEqual(game.direction, Direction.RIGHT)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.foods_eaten, 0)
        self.assertEqual(game.speed, DIFFICULTIES["moyen"]["start_speed"])
        self.assertEqual(game.state, GameState.PLAYING)
        self.assertIn(game.food, game._free_cells())

    def test_difficulte_invalide_refusee(self):
        with self.assertRaises(ValueError):
            Game("impossible")


if __name__ == "__main__":
    unittest.main()