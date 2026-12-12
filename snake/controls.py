"""Commandes clavier — mappage QWERTY et flèches vers la logique du jeu.

Utilise les constantes clavier de pygame (K_w, K_UP, …) dont les valeurs
ont été vérifiées réellement sur ce serveur (test de rendu E1 et
tests/test_controls.py) : K_w=119, K_a=97, K_s=115, K_d=100,
K_UP=1073741906, K_DOWN=1073741905, K_LEFT=1073741904, K_RIGHT=1073741903.

Configuration QWERTY imposée : WASD et flèches produisent les mêmes
déplacements. Pas de ZQSD.
"""

import pygame

from .logic import Direction

# WASD (QWERTY) + flèches : même direction pour les deux systèmes.
DIRECTION_KEYS = {
    pygame.K_w: Direction.UP,
    pygame.K_UP: Direction.UP,
    pygame.K_a: Direction.LEFT,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_s: Direction.DOWN,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_d: Direction.RIGHT,
    pygame.K_RIGHT: Direction.RIGHT,
}

# Actions globales : pause/reprise, recommencer, quitter.
ACTION_KEYS = {
    pygame.K_ESCAPE: "pause",
    pygame.K_p: "pause",
    pygame.K_r: "restart",
    pygame.K_q: "quit",
}


def direction_from_key(key):
    """Retourne la Direction associée à une touche, ou None."""
    return DIRECTION_KEYS.get(key)


def action_from_key(key):
    """Retourne l'action associée à une touche ('pause'/'restart'/'quit'), ou None."""
    return ACTION_KEYS.get(key)


def handle_event(event, game):
    """Applique un événement pygame à une partie.

    Retourne l'action appliquée ('direction', 'pause', 'restart', 'quit')
    ou None si l'événement est sans effet. La sortie 'quit' est une
    demande : l'application décide de fermer ou non.
    """
    if event.type != pygame.KEYDOWN:
        return None

    direction = direction_from_key(event.key)
    if direction is not None:
        game.queue_direction(direction)
        return "direction"

    action = action_from_key(event.key)
    if action == "pause":
        game.toggle_pause()
        return "pause"
    if action == "restart":
        # La réinitialisation est pilotée par l'application (App._restart) :
        # la faire ici consommerait deux fois le générateur aléatoire.
        return "restart"
    if action == "quit":
        return "quit"
    return None