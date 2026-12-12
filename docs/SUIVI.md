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
| E1 | Squelette : venv, requirements, .gitignore, README minimal, docs | fait (pushé) | `2a8896fe72dc43a152f7820faaf200b9deafbebe` |
| E2 | Logique pure + tests unittest (TDD rouge→vert) | fait (pushé) | `6cb68e55aa9f044c780bf19b762f3b8bbf9ead03` |
| E3 | Persistance meilleur score + tests (TDD) | fait (pushé) | `17cec0faac2d653fe3af60b0b3ad9edbfdf43990` |
| E4 | Contrôles clavier + tests intégration sans affichage (TDD) | fait (pushé) | `5efe8daf17ce7a26029c412e3bce47d0accbf902` |
| E5 | Rendu + application (écrans complets) + tests graphiques Xvfb | fait, push en cours | SHA consigné à l'étape suivante (convention) |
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

### E2 — Tests unitaires de la logique pure (réalisés, TDD)

- Commande : `.venv/bin/python -m unittest discover -s tests -v`
- **ROUGE** (avant implémentation) : `ModuleNotFoundError: No module named 'snake'`, `Ran 1 test`, `FAILED (errors=1)`, exit=1 → échec pour la bonne raison (fonctionnalité absente).
- **VERT après implémentation** : première passe 31/33 (`Ran 33 tests`, `FAILED (failures=2)`, exit=1) — les 2 échecs étaient des bogues de *tests* (pas de logique) :
  1. `test_collision_mur_haut` : off-by-one (il faut 11 pas, pas 10, pour sortir de la grille depuis y=10) ;
  2. `test_nourriture_jamais_sur_obstacle` : la fixture forçait la nourriture sur une case d'obstacle ; test réécrit pour vérifier `_spawn_food` directement.
- **VERT final** : `Ran 33 tests in 0.013s`, `OK`, exit=0. Sortie brute : `evidence/test-logs/e2_unit_tests.log`.

### E3 — Persistance du meilleur score (réalisée, TDD)

- Commande : `.venv/bin/python -m unittest tests.test_storage -v` puis suite complète `.venv/bin/python -m unittest discover -s tests -v`.
- **ROUGE** : `ModuleNotFoundError: No module named 'snake.storage'`, `FAILED (errors=1)`, exit=1.
- **VERT** : `Ran 11 tests in 0.015s`, `OK`, exit=0.
- **Suite complète** : `Ran 44 tests in 0.024s`, `OK`, exit=0. Sortie brute : `evidence/test-logs/e3_unit_tests.log`.
- Refactor : coquille de docstring corrigée (mélange FR/EN), suite relancée au vert.

### E4 — Commandes clavier, intégration sans affichage (réalisée, TDD)

- Commande : `.venv/bin/python -m unittest tests.test_controls -v` puis suite complète.
- **ROUGE** : `ImportError: cannot import name 'controls' from 'snake'`, `FAILED (errors=1)`, exit=1.
- **VERT** : `Ran 14 tests in 0.001s`, `OK`, exit=0.
- **Suite complète** : `Ran 58 tests in 0.027s`, `OK`, exit=0. Sortie brute : `evidence/test-logs/e4_unit_tests.log`.
- Couverture : WASD exact, flèches exactes, équivalence des deux systèmes, constantes pygame re-vérifiées en runtime (119/97/115/100 et 1073741903–1073741906), pipeline d'événements réel (`event.post` → `handle_event` → `Game`), demi-tour refusé via touches, pause Échap/P, recommencer R, quitter Q, événements non clavier ignorés.
- Note : Context7 (MCP) n'a pas pu être chargé dans cette session (ToolSearch : « No matching deferred tools found ») → comportement pygame vérifié **empiriquement** à l'exécution, pas via la doc externe.

### E5 — Rendu Pygame + application + tests graphiques Xvfb (réalisée)

Fichiers : `snake/render.py`, `snake/app.py`, `main.py`, `tests/test_app.py` ;
modification `snake/storage.py` (`submit` persiste toujours — behavior piloté par
`test_defaite_par_le_mur_transition_et_best_score`) ; `tests/test_controls.py`
(réinit `setUpClass` car le `tearDown` d'autres tests appelle `pygame.quit()`).

- Tests intégration sans affichage (driver dummy) : `Ran 75 tests in 0.077s`, `OK`, exit=0
  → `evidence/test-logs/e5_unit_tests.log` (sortie propre, zéro bruit ALSA après
  initialisation ciblée `display`+`font`).
- Session de rendu sur Xvfb `:99` (vrai affichage X11) : 8 captures
  `evidence/screenshots/e5_0{1..8}_*.png`, session exit=0.
- Contrôle visuel **programmatique** (la vision n'est PAS disponible sur ce
  serveur d'après la reprise de mission — captures non examinées visuellement) :
  20/20 vérifications couleurs/géométrie/luminosité OK, exit=0
  → `evidence/test-logs/e5_visual_checks.log`.
- Capture « partie après plusieurs nourritures » : à produire en E6 (Parcours B,
  ≥10 nourritures réellement jouées) — la capture E5 montre ~2 déplacements.

Bogues détectés et corrigés en E5 :
1. `handle_event` retournait True sur « Quitter » du menu (contrat violé) →
   `_activate` retourne maintenant un booléen.
2. Tests d'app : défaite jamais atteinte à cause du plafond `MAX_STEPS_PER_FRAME=4`
   (conception correcte) → helper `aller_a_la_defaite` enchaînant plusieurs `update`.
3. Session de rendu : la sélection de menu persiste sur « Règles » après Échap →
   le script remontait sur « Jouer » (comportement UX acceptable, conservé).
4. Capture défaite teinte par le flash rouge → l'estompage du flash (0,5 s) est laissé avant la capture.

## Difficultés rencontrées

- Plugin MCP `github` en échec de connexion (« Authorization header is badly formatted ») → gestion Git via CLI `git` (suffisant).
- Hook « Fact-Forcing Gate » (PreToolUse) : bloque la première commande Bash et chaque création de fichier tant que les faits ne sont pas présentés → fonctionnel, contournement légitime par présentation des faits.
- Identité git absente (local et global) → identité **locale au dépôt** fixée (`Claude Code <noreply@anthropic.com>`), configuration globale non touchée.
- Reprise de mission (interruption technique du serveur) : la **vision n'est plus disponible** — le routeur remplace chaque image par « [image retirée] ». Les captures restent enregistrées comme preuves mais **n'ont pas été examinées visuellement** ; le contrôle de l'aspect est fait programmatiquement (couleurs/positions/luminosité par le code). `node v20.20.2` désormais installé ; aucun hook en échec observé depuis (le Fact-Forcing Gate PreToolUse fonctionne).
- Context7 (MCP) impossible à charger dans cette session → documentation pygame vérifiée empiriquement à l'exécution.

## Journal des outils

| Outil | Objectif | Résultat |
|---|---|---|
| AskUserQuestion | 10 décisions de conception (3 séries) | 10 décisions obtenues |
| Bash (git) | audit dépôt, commit, push | dépôt vide vérifié, distant joignable |
| Bash (python/venv/pip) | environnement + pygame 2.6.1 | installé dans .venv |
| Bash + Xvfb/scrot/xdotool | vérification capacité graphique réelle | rendu 960×720 OK sur :99 |
| Write | fichiers de documentation | README.md, requirements.txt, .gitignore, docs/ |

## Prochaine action

E5 commité et poussé (SHA à consigner ici) → démarrer E6 : parcours de bout en bout A–H sur Xvfb `:99` avec `xdotool` (vraies touches injectées dans la fenêtre) et `scrot` (captures), journal brut des codes de sortie.