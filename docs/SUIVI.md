# Fichier de suivi — Snake Pygame (benchmark Qwen4 / Claude Code)

> Convention : chaque commit consigne l'étape en cours ; le SHA du commit précédent est
> reporté ici à l'étape suivante (pas de réécriture d'historique autorisée).

## Identification

- **Harnais** : Claude Code 2.1.346
- **Modèle** : qwen4 (alias du serveur llama-server local, GGUF Qwen4-35B-A3B-UD-IQ4_XS, contexte 393216)
- **Dépôt** : `/root/test/Snake-Game-By-Qwen4-On-Claude-Harness`, branche `main`, dépôt distant vide au départ (aucun SHA de départ)
- **Serveur** : Linux 6.8.0-138-generic, Python 3.12.3, Xvfb `:99` (1024×900×24), pas de carte son

## Décisions (questions interactives — AskUserQuestion, 3 séries, 10 questions)

| Sujet | Décision |
|---|---|
| Palette | Néon arcade sombre (fond bleu-nuit, serpent vert néon, nourriture rouge-orangée) |
| Apparence | Pixels arrondis, tête avec yeux orientés, pomme avec feuille |
| Fenêtre | Grande fenêtre fixe ~960×720 (plateau 20×20 cases de 32 px + panneau latéral) |
| Son | Aucun (pas de carte sonore sur le serveur, ALSA absent — vérifié) |
| Bords | Mort au mur (classique) |
| Obstacles | Aucun en Facile/Moyen ; murs fixes symétriques en Difficile |
| Bonus | Aucun — nourriture classique seule |
| Difficultés | Départ 5/8/12 cases/s ; palier +0,5/+0,6/+0,8 c/s tous les 5 mangées ; plafonds 10/14/20 c/s |
| Vitesse | Palier tous les 5 mangées (accélération différentielle par niveau) |
| Animations | Glissement interpolé 60 i/s + effets discrets (pop mangée, flash mort, pulsation nourriture) |

## Étapes

| Étape | Description | Statut | SHA commit |
|---|---|---|---|
| E1 | Squelette : venv, requirements, .gitignore, README minimal, docs | en cours | — |
| E2 | Logique pure + tests unittest | à venir | — |
| E3 | Persistance meilleur score + tests | à venir | — |
| E4 | Contrôles clavier + tests intégration sans affichage | à venir | — |
| E5 | Rendu + application (écrans complets) + tests graphiques Xvfb | à venir | — |
| E6 | Parcours de bout en bout A–H (xdotool/scrot) | à venir | — |
| E7 | Perf, revue finale, README + identité benchmark | à venir | — |

## Journal des tests

### E1 — Vérifications d'environnement (réalisées)

- `claude --version` → `2.1.346 (Claude Code)`, code de sortie 0.
- `git ls-remote origin` → aucune référence, code de sortie 0 (dépôt distant joignable et vide).
- `python3 -m venv .venv` → OK ; `.venv/bin/pip install pygame` → pygame 2.6.1 (SDL 2.28.4), code de sortie 0.
- Test de rendu `DISPLAY=:99` (fenêtre 960×720, police avec accents français, capture PNG) → `video OK: 960 x 720`, `font OK`, `capture OK`, code de sortie 0.
- Constantes clavier vérifiées réellement : `K_w=119 K_a=97 K_s=115 K_d=100`, `K_UP=1073741906 K_DOWN=1073741905 K_LEFT=1073741904 K_RIGHT=1073741903`, `K_p=112 K_ESCAPE=27 K_r=114 K_q=113`.
- ALSA : « cannot find card '0' » → absence de carte son confirmée (décision « aucun son » cohérente).

## Difficultés rencontrées

- Plugin MCP `github` en échec de connexion (« Authorization header is badly formatted ») → gestion Git via CLI `git` (suffisant).
- Hook « Fact-Forcing Gate » (PreToolUse) : bloque la première commande Bash et chaque création de fichier tant que les faits ne sont pas présentés → fonctionnel, contournement légitime par présentation des faits.
- Identité git absente (local et global) → identité **locale au dépôt** fixée (`Claude Code <noreply@anthropic.com>`), configuration globale non touchée.

## Journal des outils

| Outil | Objectif | Résultat |
|---|---|---|
| AskUserQuestion | 10 décisions de conception (3 séries) | 10 décisions obtenues |
| Bash (git) | audit dépôt, commit, push | dépôt vide vérifié, distant joignable |
| Bash (python/venv/pip) | environnement + pygame 2.6.1 | installé dans .venv |
| Bash + Xvfb/scrot/xdotool | vérification capacité graphique réelle | rendu 960×720 OK sur :99 |
| Write | fichiers de documentation | README.md, requirements.txt, .gitignore, docs/ |

## Prochaine action

E1 : commit initial + push `origin main`, puis consigner le SHA ici à l'étape E2.