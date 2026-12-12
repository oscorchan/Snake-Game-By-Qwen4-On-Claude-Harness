"""Rendu Pygame du jeu — direction artistique « néon arcade sombre ».

Aucune ressource externe : tout est dessiné en code (licence propre,
fonctionnement hors ligne). La police par défaut de pygame est utilisée ;
les glyphes ↑ ↓ ← → et ▶ étant absents de cette police (vérifié
empiriquement), les flèches sont écrites en mots et les marqueurs de
sélection sont dessinés en polygones.

Layout : fenêtre 960×720 ; plateau 20×20 cases de 32 px (640×640) à
(40, 40) ; panneau d'information à droite.
"""

import math

import pygame

from .config import (CELL_SIZE, COLORS, DIFFICULTIES, DIFFICULTY_ORDER,
                     GRID_SIZE, WINDOW_HEIGHT, WINDOW_WIDTH)

BOARD_X = 40
BOARD_Y = 40
BOARD_SIZE = GRID_SIZE * CELL_SIZE  # 640
PANEL_X = 712
PANEL_W = WINDOW_WIDTH - PANEL_X - 40  # 208


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


class Renderer:
    def __init__(self, surface):
        self.surface = surface
        self.font_huge = pygame.font.Font(None, 88)
        self.font_title = pygame.font.Font(None, 46)
        self.font_big = pygame.font.Font(None, 34)
        self.font = pygame.font.Font(None, 26)
        self.font_small = pygame.font.Font(None, 20)

    # ---------------------------------------------------------------- utilitaires

    def cell_rect(self, x, y, inset=2):
        return pygame.Rect(
            BOARD_X + int(x * CELL_SIZE) + inset,
            BOARD_Y + int(y * CELL_SIZE) + inset,
            CELL_SIZE - 2 * inset,
            CELL_SIZE - 2 * inset,
        )

    def _text(self, text, font, color, center):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=center)
        self.surface.blit(surf, rect)
        return rect

    def _overlay(self, alpha=210):
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((5, 8, 16, alpha))
        self.surface.blit(veil, (0, 0))

    def _triangle_marker(self, x, y, color):
        pygame.draw.polygon(self.surface, color, [(x, y - 8), (x, y + 8), (x + 12, y)])

    # ------------------------------------------------------------------ plateau

    def draw_board(self, game, alpha, prev_snake, time, effects):
        self.surface.fill(COLORS["background"])

        # Damier subtil + cadre du plateau.
        pygame.draw.rect(self.surface, COLORS["board"],
                         (BOARD_X, BOARD_Y, BOARD_SIZE, BOARD_SIZE))
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if (x + y) % 2 == 1:
                    pygame.draw.rect(self.surface, COLORS["cell_alt"],
                                     self.cell_rect(x, y, inset=0))
        pygame.draw.rect(self.surface, COLORS["grid_line"],
                         (BOARD_X - 3, BOARD_Y - 3, BOARD_SIZE + 6, BOARD_SIZE + 6),
                         3, border_radius=8)

        # Obstacles (« difficile »).
        for x, y in sorted(game.obstacles):
            pygame.draw.rect(self.surface, COLORS["obstacle"],
                             self.cell_rect(x, y, inset=3), border_radius=6)
            pygame.draw.rect(self.surface, COLORS["grid_line"],
                             self.cell_rect(x, y, inset=3), 2, border_radius=6)

        # Nourriture : pomme rouge pulsée avec feuille.
        if game.food is not None:
            cx = BOARD_X + game.food[0] * CELL_SIZE + CELL_SIZE // 2
            cy = BOARD_Y + game.food[1] * CELL_SIZE + CELL_SIZE // 2
            radius = 10 + 2.5 * abs(math.sin(time * 3.0))
            pygame.draw.circle(self.surface, COLORS["food"], (cx, cy + 1), int(radius))
            pygame.draw.circle(self.surface, (255, 130, 110),
                               (cx - int(radius // 3), cy - int(radius // 3)), 3)
            pygame.draw.ellipse(self.surface, COLORS["food_leaf"],
                                pygame.Rect(cx - 2, cy - int(radius) - 7, 10, 7))

        # Serpent interpolé (glissement fluide entre deux cases).
        positions = []
        for i, cur in enumerate(game.snake):
            prev = prev_snake[i] if i < len(prev_snake) else (prev_snake[-1] if prev_snake else cur)
            positions.append(_lerp(prev, cur, alpha))
        self._draw_snake(positions, game.direction)

        # Effets « pop » de mangée : cercle qui s'étend et s'éteint.
        for effect in effects:
            ratio = effect["age"] / effect["duration"]
            cx = BOARD_X + effect["x"] * CELL_SIZE + CELL_SIZE // 2
            cy = BOARD_Y + effect["y"] * CELL_SIZE + CELL_SIZE // 2
            color = _lerp_color(COLORS["food"], COLORS["board"], ratio)
            pygame.draw.circle(self.surface, color, (cx, cy), int(6 + 22 * ratio), 3)

    def _draw_snake(self, positions, direction):
        n = len(positions)
        # Du bas vers le haut de pile : la tête est dessinée en dernier.
        for i in range(n - 1, -1, -1):
            pos = positions[i]
            px = BOARD_X + pos[0] * CELL_SIZE
            py = BOARD_Y + pos[1] * CELL_SIZE
            if i == 0:
                color = COLORS["snake_head"]
                rect = pygame.Rect(int(px) + 1, int(py) + 1, CELL_SIZE - 2, CELL_SIZE - 2)
            else:
                t = i / max(1, n - 1)
                color = _lerp_color(COLORS["snake_head"], COLORS["snake_body"], 0.35 + 0.65 * t)
                rect = pygame.Rect(int(px) + 3, int(py) + 3, CELL_SIZE - 6, CELL_SIZE - 6)
            pygame.draw.rect(self.surface, color, rect, border_radius=9 if i == 0 else 7)
        self._draw_eyes(positions[0], direction)

    def _draw_eyes(self, head_pos, direction):
        cx = BOARD_X + head_pos[0] * CELL_SIZE + CELL_SIZE // 2
        cy = BOARD_Y + head_pos[1] * CELL_SIZE + CELL_SIZE // 2
        fx, fy = direction.dx, direction.dy
        px_, py_ = -fy, fx  # vecteur perpendiculaire
        for side in (1, -1):
            ex = cx + fx * 6 + px_ * 6 * side
            ey = cy + fy * 6 + py_ * 6 * side
            pygame.draw.circle(self.surface, (240, 245, 255), (int(ex), int(ey)), 4)
            pygame.draw.circle(self.surface, COLORS["snake_eye"],
                               (int(ex + fx * 1.5), int(ey + fy * 1.5)), 2)

    # ------------------------------------------------------------------- panneau

    def draw_panel(self, game, best):
        panel = pygame.Rect(PANEL_X, BOARD_Y, PANEL_W, BOARD_SIZE)
        pygame.draw.rect(self.surface, COLORS["panel"], panel, border_radius=12)
        pygame.draw.rect(self.surface, COLORS["grid_line"], panel, 2, border_radius=12)

        config = DIFFICULTIES[game.difficulty]
        y = BOARD_Y + 24
        self._text("SNAKE", self.font_title, COLORS["snake_head"],
                   (PANEL_X + PANEL_W // 2, y))
        y += 52
        self._text("Score", self.font_small, COLORS["text_dim"], (PANEL_X + PANEL_W // 2, y))
        y += 34
        self._text(str(game.score), self.font_huge, COLORS["text"], (PANEL_X + PANEL_W // 2, y))
        y += 66
        self._text("Meilleur score", self.font_small, COLORS["text_dim"], (PANEL_X + PANEL_W // 2, y))
        y += 30
        self._text(str(best), self.font_big, COLORS["accent"], (PANEL_X + PANEL_W // 2, y))
        y += 52
        self._text("Niveau", self.font_small, COLORS["text_dim"], (PANEL_X + PANEL_W // 2, y))
        y += 28
        self._text(config["label"], self.font, COLORS["text"], (PANEL_X + PANEL_W // 2, y))
        y += 44
        self._text("Vitesse", self.font_small, COLORS["text_dim"], (PANEL_X + PANEL_W // 2, y))
        y += 28
        self._text(f"{game.speed:.1f} cases/s", self.font, COLORS["text"],
                   (PANEL_X + PANEL_W // 2, y))

        # Aide-mémoire des commandes (QWERTY).
        for i, ligne in enumerate(("Échap/P : pause", "R : rejouer", "Q : quitter")):
            self._text(ligne, self.font_small, COLORS["text_dim"],
                       (PANEL_X + PANEL_W // 2, BOARD_Y + BOARD_SIZE - 60 + i * 22))

    # ------------------------------------------------------------------- écrans

    def draw_menu(self, items, index, best):
        self.surface.fill(COLORS["background"])
        cx = WINDOW_WIDTH // 2
        # Titre avec ombre néon.
        self._text("SNAKE", self.font_huge, (6, 40, 20), (cx + 3, 143))
        self._text("SNAKE", self.font_huge, COLORS["snake_head"], (cx, 140))
        self._text("Édition arcade néon — clavier QWERTY", self.font,
                   COLORS["text_dim"], (cx, 200))

        base_y = 320
        for i, item in enumerate(items):
            y = base_y + i * 64
            selected = i == index
            color = COLORS["accent"] if selected else COLORS["text"]
            self._text(item, self.font_title, color, (cx + 10, y))
            if selected:
                self._triangle_marker(cx - 110, y, COLORS["accent"])

        self._text(f"Meilleur score : {best}", self.font, COLORS["accent"], (cx, 560))
        self._text("W/S ou flèches haut/bas : naviguer — Entrée : valider — Q : quitter",
                   self.font_small, COLORS["text_dim"], (cx, 620))

    def draw_rules(self):
        self.surface.fill(COLORS["background"])
        cx = WINDOW_WIDTH // 2
        self._text("RÈGLES ET COMMANDES", self.font_title, COLORS["snake_head"], (cx, 70))

        regles = (
            "Guidez le serpent pour manger et grandir.",
            "Chaque nourriture rapporte 1 point et agrandit le serpent.",
            "Toutes les 5 nourritures, la vitesse augmente (selon le niveau).",
            "Évitez les murs, votre propre queue",
            "et les obstacles (niveau Difficile uniquement).",
            "Remplissez toute la grille pour gagner !",
        )
        y = 150
        for ligne in regles:
            self._text(ligne, self.font, COLORS["text"], (cx, y))
            y += 36

        y += 24
        self._text("COMMANDES — clavier QWERTY", self.font_title, COLORS["accent"], (cx, y))
        y += 56
        commandes = (
            "W ou flèche haut : monter",
            "S ou flèche bas : descendre",
            "A ou flèche gauche : à gauche",
            "D ou flèche droite : à droite",
            "Échap ou P : pause / reprise",
            "R : recommencer      Q : quitter",
        )
        for ligne in commandes:
            self._text(ligne, self.font, COLORS["text"], (cx, y))
            y += 36
        self._text("Échap : retour au menu", self.font_small, COLORS["text_dim"], (cx, 668))

    def draw_difficulty(self, index, best):
        self.surface.fill(COLORS["background"])
        cx = WINDOW_WIDTH // 2
        self._text("CHOISISSEZ LA DIFFICULTÉ", self.font_title, COLORS["snake_head"], (cx, 90))
        self._text(f"Meilleur score : {best}", self.font_small, COLORS["accent"], (cx, 140))

        # Descriptions construites depuis la configuration (pas de doublon
        # codé en dur — revue E7).
        descriptions = {
            nom: f"{DIFFICULTIES[nom]['start_speed']:g} cases/s — "
                 + ("avec obstacles" if DIFFICULTIES[nom]["obstacles"]
                    else "sans obstacle")
            for nom in DIFFICULTY_ORDER
        }
        base_y = 280
        for i, nom in enumerate(DIFFICULTY_ORDER):
            y = base_y + i * 96
            selected = i == index
            label = DIFFICULTIES[nom]["label"]
            color = COLORS["accent"] if selected else COLORS["text"]
            self._text(label, self.font_title, color, (cx, y))
            self._text(descriptions[nom], self.font,
                       COLORS["text_dim"], (cx, y + 34))
            if selected:
                self._triangle_marker(cx - 170, y, COLORS["accent"])

        self._text("W/S ou flèches : choisir — Entrée : jouer — Échap : retour",
                   self.font_small, COLORS["text_dim"], (cx, 620))

    def draw_pause(self):
        self._overlay(200)
        cx = WINDOW_WIDTH // 2
        self._text("PAUSE", self.font_huge, COLORS["accent"], (cx, 300))
        self._text("Échap ou P : reprendre", self.font, COLORS["text"], (cx, 380))
        self._text("R : recommencer — Q : quitter", self.font, COLORS["text"], (cx, 420))

    def draw_end_screen(self, victory, score, best, flash=0.0):
        self._overlay(215)
        cx = WINDOW_WIDTH // 2
        if victory:
            self._text("VICTOIRE !", self.font_huge, COLORS["snake_head"], (cx, 250))
            self._text("La grille est entièrement remplie !", self.font,
                       COLORS["text"], (cx, 320))
        else:
            self._text("DÉFAITE", self.font_huge, COLORS["danger"], (cx, 250))
            self._text("Le serpent a percuté un mur, un obstacle ou sa propre queue…",
                       self.font, COLORS["text"], (cx, 320))
        self._text(f"Score : {score}", self.font_big, COLORS["text"], (cx, 390))
        if best > 0 and score >= best:
            self._text("Nouveau record !", self.font_big, COLORS["accent"], (cx, 436))
        else:
            self._text(f"Meilleur score : {best}", self.font_big, COLORS["accent"], (cx, 436))
        self._text("R : recommencer — Q : quitter", self.font, COLORS["text"], (cx, 500))
        if flash > 0.0:
            veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            veil.fill((255, 60, 60, int(120 * flash / 0.5)))
            self.surface.blit(veil, (0, 0))