"""Point d'entrée du jeu Snake.

Usage :
    .venv/bin/python main.py [--seed N] [--score-path CHEMIN]

--seed        : graine aléatoire déterministe (tests reproductibles).
--score-path  : chemin alternatif du fichier du meilleur score.
"""

import argparse

from snake.app import App


def main():
    parser = argparse.ArgumentParser(description="Snake — édition arcade néon")
    parser.add_argument("--seed", type=int, default=None,
                        help="graine aléatoire pour un placement déterministe de la nourriture")
    parser.add_argument("--score-path", default=None,
                        help="chemin du fichier de sauvegarde du meilleur score")
    parser.add_argument("--state-file", default=None,
                        help="aide de test : écrit l'état du jeu en JSON (observation seule)")
    args = parser.parse_args()
    App(score_path=args.score_path, rng_seed=args.seed,
        state_file=args.state_file).run()


if __name__ == "__main__":
    main()