"""Application Snake — machine à états et boucle Pygame.

Écrans : MENU → RÈGLES / DIFFICULTÉ → JEU (pause, défaite, victoire).
La fréquence d'affichage (60 i/s) est indépendant de la vitesse du
serpent : la logique avance par pas discrets (`Game.step`) déclenchés
par un accumulateur temporel ; le rendu interpole entre deux pas.
"""

import json
import os
import random
from enum import Enum

import pygame

from .config import DIFFICULTIES, DIFFICULTY_ORDER, FPS, WINDOW_HEIGHT, WINDOW_WIDTH
from .controls import handle_event as handle_control_event
from .logic import Game, GameState
from .render import Renderer
from .storage import HighScoreStore, default_score_path

MENU_ITEMS = ("Jouer", "Règles", "Quitter")

# Nombre maximum de pas de logique par image (prévient la spirale de la mort).
MAX_STEPS_PER_FRAME = 4


class Screen(Enum):
    MENU = "menu"
    RULES = "regles"
    DIFFICULTE = "difficulte"
    JEU = "jeu"
    DEFAITE = "defaite"
    VICTOIRE = "victoire"


class App:
    def __init__(self, score_path=None, rng_seed=None, state_file=None):
        # Initialisation ciblée : le jeu est muet (décision validée), on évite
        # ainsi la sonde ALSA bruyante sur les serveurs sans carte sonore.
        pygame.display.init()
        pygame.font.init()
        self.surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake — Édition arcade néon")
        self.renderer = Renderer(self.surface)
        self.store = HighScoreStore(score_path if score_path else default_score_path())
        self.rng_seed = rng_seed
        self.state_file = state_file
        self.clock = pygame.time.Clock()

        self.screen = Screen.MENU
        self.menu_index = 0
        self.difficulty_index = 0
        self.game = None

        self.time = 0.0            # temps total écoulé (animations)
        self.accumulator = 0.0     # temps accumulés pour les pas de logique
        self.prev_snake = []       # positions précédentes (interpolation)
        self.effects = []          # effets « pop » de mangée
        self.flash = 0.0           # flash rouge de défaite (secondes restantes)
        self.nouveau_record = False  # vrai si le dernier score bat l'ancien record

    # ------------------------------------------------------------- démarrage

    def start_game(self, difficulty):
        rng = random.Random(self.rng_seed) if self.rng_seed is not None else None
        self.game = Game(difficulty, rng=rng)
        self.prev_snake = list(self.game.snake)
        self.accumulator = 0.0
        self.effects = []
        self.flash = 0.0
        self.screen = Screen.JEU

    def _soumettre_score_en_cours(self):
        """Enregistre le score avant de quitter ou de recommencer (revue E7) :
        la fermeture ou le redémarrage en cours de partie ne perd pas le
        meilleur score."""
        if self.game is not None:
            self.store.submit(self.game.score)

    def _restart(self):
        self.game.reset()
        self.prev_snake = list(self.game.snake)
        self.accumulator = 0.0
        self.effects = []
        self.flash = 0.0
        self.screen = Screen.JEU

    # --------------------------------------------------------------- événements

    def handle_event(self, event):
        """Traite un événement pygame. Retourne False pour quitter l'application."""
        if event.type == pygame.QUIT:
            self._soumettre_score_en_cours()
            return False

        if event.type != pygame.KEYDOWN:
            return True

        # Écrans de jeu : commandes directionnelles et actions globales.
        if self.screen in (Screen.JEU, Screen.DEFAITE, Screen.VICTOIRE) and self.game:
            action = handle_control_event(event, self.game)
            if action == "quit":
                self._soumettre_score_en_cours()
                return False
            if action == "restart":
                self._soumettre_score_en_cours()
                self._restart()
            return True

        # Menus : navigation, validation, retour.
        if event.key in (pygame.K_w, pygame.K_UP):
            self._move_selection(-1)
        elif event.key in (pygame.K_s, pygame.K_DOWN):
            self._move_selection(1)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._activate()
        elif event.key == pygame.K_ESCAPE:
            if self.screen in (Screen.RULES, Screen.DIFFICULTE):
                self.screen = Screen.MENU
        elif event.key == pygame.K_q and self.screen == Screen.MENU:
            return False
        return True

    def _move_selection(self, delta):
        if self.screen == Screen.MENU:
            self.menu_index = (self.menu_index + delta) % len(MENU_ITEMS)
        elif self.screen == Screen.DIFFICULTE:
            self.difficulty_index = (self.difficulty_index + delta) % len(DIFFICULTY_ORDER)

    def _activate(self):
        """Valide l'élément sélectionné. Retourne False pour quitter."""
        if self.screen == Screen.MENU:
            choice = MENU_ITEMS[self.menu_index]
            if choice == "Jouer":
                self.screen = Screen.DIFFICULTE
            elif choice == "Règles":
                self.screen = Screen.RULES
            else:  # Quitter
                return False
        elif self.screen == Screen.RULES:
            self.screen = Screen.MENU
        elif self.screen == Screen.DIFFICULTE:
            self.start_game(DIFFICULTY_ORDER[self.difficulty_index])
        return True

    # ------------------------------------------------------------------ update

    def update(self, dt):
        """Avance le temps : effets, pas de logique, transitions d'écran."""
        self.time += dt
        self.flash = max(0.0, self.flash - dt)
        self.effects = [e for e in self.effects
                        if not self._age_effect(e, dt)]

        if self.screen != Screen.JEU or self.game is None:
            return
        if self.game.state == GameState.PAUSED:
            # L'accumulateur est conservé : à la reprise, le glissement reprend
            # exactement où il s'était arrêté (revue E7).
            return

        score_avant = self.game.score
        self.accumulator += dt
        steps = 0
        while (self.accumulator >= self.game.tick_interval
               and self.game.state == GameState.PLAYING
               and steps < MAX_STEPS_PER_FRAME):
            self.accumulator -= self.game.tick_interval
            self.prev_snake = list(self.game.snake)
            self.game.step()
            steps += 1
            if self.game.score > score_avant:
                head = self.game.snake[0]
                self.effects.append({"x": head[0], "y": head[1],
                                     "age": 0.0, "duration": 0.35})
                score_avant = self.game.score

        if self.game.state in (GameState.GAME_OVER, GameState.VICTORY):
            self.screen = (Screen.DEFAITE if self.game.state == GameState.GAME_OVER
                           else Screen.VICTOIRE)
            if self.game.state == GameState.GAME_OVER:
                self.flash = 0.5
            meilleur_avant = self.store.best_score
            self.store.submit(self.game.score)
            # « Nouveau record » uniquement si le score BAT l'ancien record
            # (l'égalité n'est pas un record — revue E7).
            self.nouveau_record = self.game.score > meilleur_avant

    def _age_effect(self, effect, dt):
        effect["age"] += dt
        return effect["age"] >= effect["duration"]

    @property
    def alpha(self):
        """Ratio d'interpolation [0, 1] entre le pas précédent et le suivant.

        En pause, l'alpha est FIGÉ sur sa dernière valeur (revue E7) : le
        serpent ne « recule » pas visuellement d'une case à la mise en pause.
        """
        if self.game is None:
            return 0.0
        if self.game.state == GameState.PAUSED:
            return min(1.0, self.accumulator / self.game.tick_interval)
        if self.game.state != GameState.PLAYING:
            return 1.0
        return min(1.0, self.accumulator / self.game.tick_interval)

    # ------------------------------------------------- aide de test (observation E2E)

    def ecrire_etat(self):
        """Écrit l'état courant en JSON dans `state_file` (aide d'observation
        pour les tests de bout en bout ; lecture seule, ne modifie jamais le jeu)."""
        if not self.state_file:
            return
        etat = {
            "screen": self.screen.name,
            "game_state": self.game.state.name if self.game else None,
            "score": self.game.score if self.game else None,
            "head": list(self.game.snake[0]) if self.game else None,
            "length": len(self.game.snake) if self.game else None,
            "speed": self.game.speed if self.game else None,
            "difficulty": self.game.difficulty if self.game else None,
            "time": round(self.time, 3),
            "record": self.nouveau_record,
            "menu_index": self.menu_index,
            "difficulty_index": self.difficulty_index,
            "best_score": self.store.best_score,
            "food": list(self.game.food) if self.game and self.game.food else None,
            "snake": [list(c) for c in self.game.snake] if self.game else None,
        }
        tmp = self.state_file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(etat, f)
        os.replace(tmp, self.state_file)

    # ----------------------------------------------------------------- rendu

    def render(self):
        best = self.store.best_score
        if self.screen == Screen.MENU:
            self.renderer.draw_menu(MENU_ITEMS, self.menu_index, best)
        elif self.screen == Screen.RULES:
            self.renderer.draw_rules()
        elif self.screen == Screen.DIFFICULTE:
            self.renderer.draw_difficulty(self.difficulty_index, best)
        elif self.screen == Screen.JEU:
            self.renderer.draw_board(self.game, self.alpha, self.prev_snake,
                                     self.time, self.effects)
            self.renderer.draw_panel(self.game, best)
            if self.game.state == GameState.PAUSED:
                self.renderer.draw_pause()
        elif self.screen == Screen.DEFAITE:
            self.renderer.draw_board(self.game, self.alpha, self.prev_snake,
                                     self.time, self.effects)
            self.renderer.draw_panel(self.game, best)
            self.renderer.draw_end_screen(False, self.game.score, best, self.flash)
        elif self.screen == Screen.VICTOIRE:
            self.renderer.draw_board(self.game, self.alpha, self.prev_snake,
                                     self.time, self.effects)
            self.renderer.draw_panel(self.game, best)
            self.renderer.draw_end_screen(True, self.game.score, best)
        pygame.display.flip()

    # ------------------------------------------------------------------ boucle

    def run(self):
        self.running = True
        try:
            while self.running:
                dt = self.clock.tick(FPS) / 1000.0
                for event in pygame.event.get():
                    if not self.handle_event(event):
                        self.running = False
                        break
                if not self.running:
                    break
                self.update(min(dt, 0.1))  # borne : évite les sauts après suspension
                self.render()
                self.ecrire_etat()  # aide d'observation E2E (sans effet si non configuré)
        finally:
            pygame.quit()  # toujours appelé, même en cas d'erreur (revue E7)