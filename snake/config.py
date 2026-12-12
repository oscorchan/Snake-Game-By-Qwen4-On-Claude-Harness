"""Constantes de configuration du jeu (aucune dépendance externe).

Règles validées par les questions interactives (voir docs/SUIVI.md) :
- grille 20×20, fenêtre fixe ~960×720, 60 i/s ;
- difficultés : départ 5/8/12 cases/s, palier +0,5/+0,6/+0,8 cases/s
  tous les 5 mangées, plafonds 10/14/20 cases/s ;
- obstacles fixes symétriques en « difficile » uniquement ;
- aucun son, aucun bonus.
"""

GRID_SIZE = 20          # grille 20 × 20 cases
CELL_SIZE = 32          # pixels par case (rendu)
WINDOW_WIDTH = 960      # fenêtre fixe
WINDOW_HEIGHT = 720
FPS = 60                # fréquence d'affichage (indépendante de la vitesse du serpent)

FOODS_PER_SPEED_STEP = 5  # un palier de vitesse toutes les 5 nourritures mangées

# Obstacles « difficile » : quatre barres symétriques par symétrie centrale.
_HARD_OBSTACLES = frozenset(
    [(5, y) for y in range(7, 13)]          # barre verticale gauche
    + [(14, y) for y in range(7, 13)]       # barre verticale droite
    + [(x, 5) for x in range(7, 13)]        # barre horizontale haute
    + [(x, 14) for x in range(7, 13)]       # barre horizontale basse
)

DIFFICULTIES = {
    "facile": {
        "label": "Facile",
        "start_speed": 5.0,
        "speed_step": 0.5,
        "max_speed": 10.0,
        "obstacles": frozenset(),
    },
    "moyen": {
        "label": "Moyen",
        "start_speed": 8.0,
        "speed_step": 0.6,
        "max_speed": 14.0,
        "obstacles": frozenset(),
    },
    "difficile": {
        "label": "Difficile",
        "start_speed": 12.0,
        "speed_step": 0.8,
        "max_speed": 20.0,
        "obstacles": _HARD_OBSTACLES,
    },
}

DIFFICULTY_ORDER = ("facile", "moyen", "difficile")

# Palette « néon arcade sombre » (rendu uniquement).
COLORS = {
    "background": (13, 19, 33),      # fond bleu-nuit
    "board": (17, 25, 44),
    "cell_alt": (21, 30, 52),
    "grid_line": (30, 41, 66),
    "snake_head": (57, 255, 136),    # vert néon
    "snake_body": (15, 169, 88),
    "snake_eye": (13, 19, 33),
    "food": (255, 77, 77),           # rouge-orangé
    "food_leaf": (57, 255, 136),
    "obstacle": (90, 102, 136),
    "text": (235, 240, 250),
    "text_dim": (140, 152, 178),
    "accent": (255, 196, 66),        # ambre (meilleur score)
    "panel": (10, 15, 27),
    "danger": (255, 90, 90),
}