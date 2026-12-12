"""Logique pure du jeu Snake — aucune dépendance pygame.

Déterministe : le générateur aléatoire est injectable (`rng`) et le temps
est piloté par pas (`step()`), ce qui permet des tests unitaires fiables.
"""

import random
from collections import deque
from enum import Enum, auto

from .config import DIFFICULTIES, FOODS_PER_SPEED_STEP, GRID_SIZE


class Direction(Enum):
    """Directions de déplacement (repère écran : y croît vers le bas)."""

    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

    @property
    def dx(self):
        return {Direction.UP: 0, Direction.DOWN: 0,
                Direction.LEFT: -1, Direction.RIGHT: 1}[self]

    @property
    def dy(self):
        return {Direction.UP: -1, Direction.DOWN: 1,
                Direction.LEFT: 0, Direction.RIGHT: 0}[self]

    @property
    def opposite(self):
        return {Direction.UP: Direction.DOWN, Direction.DOWN: Direction.UP,
                Direction.LEFT: Direction.RIGHT, Direction.RIGHT: Direction.LEFT}[self]


class GameState(Enum):
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class Game:
    """État complet d'une partie : serpent, nourriture, score, vitesse, obstacle(s)."""

    def __init__(self, difficulty="facile", rng=None):
        if difficulty not in DIFFICULTIES:
            raise ValueError(f"difficulté inconnue : {difficulty!r}")
        self.difficulty = difficulty
        self.rng = rng if rng is not None else random.Random()
        self.obstacles = DIFFICULTIES[difficulty]["obstacles"]
        self.reset()

    # ------------------------------------------------------------------ cycle

    def reset(self):
        """Réinitialisation complète : serpent au centre, direction droite."""
        config = DIFFICULTIES[self.difficulty]
        center = GRID_SIZE // 2  # 10
        self.snake = [(center, center), (center - 1, center), (center - 2, center)]
        self.direction = Direction.RIGHT
        self._queue = deque()
        self.score = 0
        self.foods_eaten = 0
        self.speed = config["start_speed"]
        self.state = GameState.PLAYING
        self.food = None
        self._spawn_food()

    @property
    def tick_interval(self):
        """Intervalle entre deux pas de logique, en secondes."""
        return 1.0 / self.speed

    @property
    def free_cell_count(self):
        """Nombre de cases jouables (grille moins obstacles) — objectif de victoire."""
        return GRID_SIZE * GRID_SIZE - len(self.obstacles)

    # ------------------------------------------------------------- nourriture

    def _free_cells(self):
        occupied = set(self.snake) | set(self.obstacles)
        return [
            (x, y)
            for y in range(GRID_SIZE)
            for x in range(GRID_SIZE)
            if (x, y) not in occupied
        ]

    def _spawn_food(self):
        free = self._free_cells()
        if not free:
            self.food = None
            return
        self.food = self.rng.choice(free)

    # --------------------------------------------------------------- commandes

    def queue_direction(self, direction):
        """Empile une direction (max 2 en file). Refuse les demi-tours.

        Retourne True si la direction a été acceptée.
        """
        if self.state != GameState.PLAYING:
            return False
        if len(self._queue) >= 2:
            return False
        reference = self._queue[-1] if self._queue else self.direction
        if direction is reference or direction is reference.opposite:
            # Identique (inutile, n'occupe pas la file) ou demi-tour : refusé.
            return False
        self._queue.append(direction)
        return True

    def toggle_pause(self):
        """Bascule pause/reprise pendant une partie en cours."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
            return True
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
            return True
        return False

    # --------------------------------------------------------------------- pas

    def step(self):
        """Avance la partie d'un pas de logique. Sans effet si pause/fin de partie."""
        if self.state != GameState.PLAYING:
            return
        if self._queue:
            self.direction = self._queue.popleft()

        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction.dx, head_y + self.direction.dy)

        # Collision avec un bord (règle retenue : mort au mur).
        if not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE):
            self.state = GameState.GAME_OVER
            return

        # Collision avec un obstacle (« difficile » uniquement).
        if new_head in self.obstacles:
            self.state = GameState.GAME_OVER
            return

        eating = new_head == self.food
        # Sans mangée, la queue va se déplacer : sa case actuelle est franchissable.
        body = self.snake if eating else self.snake[:-1]
        if new_head in body:
            self.state = GameState.GAME_OVER
            return

        self.snake.insert(0, new_head)

        if not eating:
            self.snake.pop()
            return

        self.score += 1
        self.foods_eaten += 1

        if self.foods_eaten % FOODS_PER_SPEED_STEP == 0:
            config = DIFFICULTIES[self.difficulty]
            self.speed = min(config["max_speed"], self.speed + config["speed_step"])

        if len(self.snake) >= self.free_cell_count:
            # Grille entièrement remplie : victoire.
            self.state = GameState.VICTORY
            self.food = None
            return

        self._spawn_food()