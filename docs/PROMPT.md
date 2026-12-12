# MISSION — BENCHMARK QWEN4 : SNAKE PYGAME

## 1. OBJECTIF

Conçois, développe et teste un jeu Snake en Python avec Pygame, complet, agréable à jouer et visuellement soigné.

Cette mission est un benchmark comparatif entre plusieurs harnais utilisant le même modèle Qwen4.

Je souhaite évaluer tes capacités de dialogue interactif, de planification, d'utilisation des plugins, de programmation, de débogage, de gestion Git et de tests de bout en bout.

Tu travailles actuellement sur un serveur loué, dans un dépôt Git relié à GitHub.

Privilégie la simplicité, la qualité, l'autonomie et la fiabilité.

## 2. CAHIER DES CHARGES IMPOSÉ

- Python et Pygame obligatoires.
- Application graphique de bureau compatible Linux.
- Aucune interface web.
- Interface entièrement en français.
- Clavier QWERTY obligatoire.
- Commandes directionnelles avec WASD et les flèches du clavier.
- W : haut.
- A : gauche.
- S : bas.
- D : droite.
- Ne pas utiliser ZQSD comme configuration par défaut.
- Jeu Snake classique en 2D.
- Grille de 20 × 20 cases.
- Déplacement continu du serpent.
- Nourriture apparaissant aléatoirement sur une case libre.
- Agrandissement du serpent lorsqu'il mange.
- Augmentation progressive du score et de la vitesse.
- Détection des collisions.
- Trois niveaux de difficulté.
- Menu principal avec les règles et les commandes du jeu.
- Pause et reprise.
- Affichage du score et du meilleur score.
- Conservation du meilleur score après fermeture de l'application.
- Écran de victoire lorsque la grille est remplie.
- Écran de défaite.
- Possibilité de recommencer ou de quitter.
- Animations fluides.
- Direction artistique cohérente et soignée.
- Fonctionnement sans connexion Internet une fois les dépendances installées.

Tous les textes d'aide et les instructions de jeu doivent correspondre aux commandes QWERTY.

Le jeu doit être réellement jouable et ne pas ressembler à une simple démonstration technique.

Hors périmètre : multijoueur, comptes utilisateurs, serveur applicatif, base de données et achats intégrés.

## 3. IDENTIFICATION ET AUDIT DE L'ENVIRONNEMENT

Avant toute modification :

- Identifie ton harnais et ton modèle exact.
- Indique si le modèle fonctionne localement ou via un service distant.
- Lis intégralement AGENTS.md et CLAUDE.md s'ils existent, ainsi que les éventuelles instructions applicables. Elles priment sur ce prompt.
- Identifie le dossier de travail actuel.
- Vérifie l'état Git, la branche actuelle, le dernier commit et le dépôt distant GitHub.
- Vérifie que le dossier de travail est propre.
- Vérifie les plugins, skills, serveurs MCP et sous-agents réellement disponibles.
- Vérifie si les hooks de ton harnais s'exécutent correctement et signale ceux qui échouent.
- Indique ton mode de permission actif et si un contrôle automatique des actions est réellement disponible.
- Identifie ton mécanisme natif de questions interactives.
- Vérifie les versions disponibles de Python et Pygame.
- Vérifie les capacités graphiques du serveur.
- Vérifie la présence éventuelle d'un affichage virtuel.
- Identifie tes capacités à lancer une application graphique, envoyer des commandes clavier, effectuer des captures d'écran et analyser des images.

Ne modifie aucun fichier à ce stade.

N'invente aucun outil, aucune capacité ni aucun résultat.

Signale toute transmission externe de données. Ne divulgue aucune information sensible contenue dans la configuration du serveur ou du dépôt.

## 4. QUESTIONS INTERACTIVES OBLIGATOIRES

Le cahier des charges est volontairement incomplet.

Avant de proposer un plan ou de coder, interroge-moi pour déterminer :

- L'univers graphique et la palette de couleurs.
- L'apparence du serpent et de la nourriture.
- Le comportement du serpent lorsqu'il atteint un bord.
- La présence éventuelle d'obstacles.
- La présence éventuelle de nourritures spéciales et de bonus.
- Les différences entre les trois difficultés.
- La progression de la vitesse.
- Les effets sonores et la musique.
- Les dimensions de la fenêtre et le plein écran.
- Les animations et effets visuels.

Utilise en priorité le mécanisme natif de questions interactives de ton harnais, s'il existe.

Sinon, présente des questions fermées numérotées avec des réponses A, B, C ou D.

Règles :

- Présente les questions par groupes cohérents.
- Propose des choix concrets et compréhensibles.
- Recommande une option lorsque cela est pertinent.
- Explique brièvement les conséquences des choix importants.
- Adapte les questions suivantes à mes réponses.
- Ne repose jamais une question déjà résolue.
- Ne demande pas de décision sur un élément déjà imposé.
- Ne me sollicite pas pour des détails techniques sans conséquence importante.
- Ne remets pas en question le choix du clavier QWERTY.

La qualité de tes questions fait partie du benchmark.

## 5. PLANIFICATION

Après avoir recueilli mes réponses, présente :

1. Le cahier des charges définitif.
2. Les règles détaillées du jeu.
3. La direction artistique retenue.
4. L'architecture technique et sa justification.
5. La liste fermée des fichiers autorisés.
6. Les étapes de développement.
7. Les plugins et outils prévus pour chaque étape.
8. Les commandes exactes d'installation, de lancement et de test.
9. La stratégie de tests graphiques sur le serveur loué.
10. Les critères de réussite.
11. Les risques et limites éventuels.

Choisis une architecture simple et proportionnée à un Snake.

Sépare la logique du jeu, le rendu Pygame et les interactions utilisateur.

Prévois un commit et un push après chaque étape vérifiée.

Attends impérativement ma validation explicite du plan avant de commencer l'implémentation.

## 6. UTILISATION MAXIMALE DES PLUGINS

Découvre et utilise au maximum les capacités pertinentes réellement disponibles dans ton harnais, notamment pour :

- Les questions interactives.
- La conception et la planification.
- La documentation Python et Pygame.
- La création graphique et sonore.
- Le développement.
- Les tests automatisés.
- L'automatisation des interactions avec l'application.
- Les captures d'écran.
- L'analyse visuelle.
- Le débogage.
- La revue du code.
- La vérification finale.
- La gestion Git et GitHub.

Utilise des sous-agents pour les tâches indépendantes si cela apporte un bénéfice réel.

Ne permets pas à plusieurs sous-agents de modifier simultanément les mêmes fichiers.

Ne te contente pas de mentionner les outils : utilise-les réellement.

N'utilise pas artificiellement un plugin sans utilité pour la mission.

N'installe aucun nouveau plugin et ne modifie pas la configuration globale sans mon accord.

Conserve un journal des outils utilisés, de leur objectif et de leur résultat.

## 7. GIT ET GITHUB — OBLIGATOIRE

Travaille dans le dépôt GitHub dédié à cette session, déjà cloné :

- Dossier : `/root/test/Snake-Game-By-Qwen4-On-Claude-Harness`
- Dépôt distant : `git@github-claude:oscorchan/Snake-Game-By-Qwen4-On-Claude-Harness.git`
- Branche : `main`
- Le dépôt est vide au départ : il n'y a pas de SHA de départ.

L'adresse distante utilise un alias SSH (`github-claude`) voulu : ne la modifie pas, et ne modifie ni `~/.ssh` ni les identifiants GitHub.

Ne crée pas un nouveau dépôt Git, ne crée pas de worktree et ne crée pas de branche dédiée : travaille directement sur `main` de ce dépôt dédié, et pousse sur `origin main`.

Cette autorisation de pousser sur `main` ne vaut que pour ce dépôt. Elle ne vaut pour aucun autre dépôt.

Avant toute modification, vérifie le dépôt distant, la branche actuelle et l'état du dossier de travail. Annonce le chemin absolu du dossier et la branche utilisée.

### Après CHAQUE étape vérifiée

1. Exécute les tests correspondant à l'étape.
2. Conserve leur sortie brute et leur code de sortie.
3. Mets à jour le fichier de suivi.
4. Vérifie les modifications avec `git status --short`.
5. Indexe uniquement les fichiers explicitement autorisés.
6. Relis les modifications indexées avec `git diff --cached`.
7. Crée un commit descriptif contenant la mention :

`Co-Authored-By: <agent> (<modèle>)`

8. Effectue immédiatement un push avec `git push -u origin main`.
9. Actualise les références distantes et vérifie que le SHA local correspond exactement au SHA distant.
10. Consigne le SHA du commit et le résultat des tests.

N'attends pas la fin de la mission pour effectuer tous les commits et pushes.

Ne présente jamais une étape comme terminée si son push a échoué.

Si un push échoue, recherche la cause sans modifier l'historique ni les paramètres d'authentification, et signale-le-moi.

Ne fusionne aucune branche.

## 8. RÈGLES PROPRES AU SERVEUR LOUÉ

- Utilise un environnement virtuel Python propre au projet.
- Déclare les dépendances nécessaires.
- Ne modifie pas les paquets Python du système.
- N'utilise pas sudo sans mon autorisation.
- Ne modifie pas les services système, le pare-feu, SSH ou la configuration réseau.
- N'ouvre aucun port public.
- N'expose aucun service graphique sur Internet.
- Ne modifie pas les autres projets présents sur le serveur.
- Évite les processus inutiles et les consommations excessives de ressources.
- Arrête les processus de test que tu as démarrés lorsque les vérifications sont terminées.
- Ne consulte pas les secrets ou les identifiants d'autres applications.
- Ne lis, n'affiche, ne copie et ne transmets jamais `~/.claude/.credentials.json`, `~/.claude.json`, `~/.ssh` ni les clés de déploiement GitHub.
- Ne touche pas au serveur de modèle ni au routeur (`/workspace/claude-router`) qui t'alimentent : un autre harnais utilise le même serveur en même temps, et il ne dispose que d'un seul emplacement. Une requête de ta part peut donc attendre la fin de sienne.

Si un affichage graphique classique n'est pas disponible, recherche parmi les capacités existantes une solution d'affichage virtuel adaptée, comme Xvfb si celui-ci est déjà installé.

Si une dépendance système supplémentaire est indispensable, demande mon accord avant son installation.

Ne confonds pas un affichage virtuel permettant un véritable rendu graphique avec le mode SDL sans affichage.

## 9. DÉVELOPPEMENT

Développe le jeu par étapes après validation du plan.

Écris d'abord les tests des comportements attendus. Vérifie qu'ils échouent pour la bonne raison, puis implémente les fonctionnalités.

Prévois une logique déterministe pour les tests, notamment pour le temps et l'apparition de nourriture.

La boucle Pygame doit gérer correctement les événements clavier, le rafraîchissement graphique et la fermeture de la fenêtre.

La fréquence d'affichage doit être indépendante de la vitesse de déplacement du serpent.

Les commandes QWERTY WASD et les flèches directionnelles doivent être opérationnelles et produire les mêmes déplacements.

Utilise les constantes clavier appropriées de Pygame. Vérifie leur comportement réel.

Aucun bouton décoratif non fonctionnel, aucun écran simulé, aucune fonctionnalité fictive.

Utilise uniquement des ressources graphiques et sonores originales ou dont la licence autorise l'utilisation.

Maintiens un fichier de suivi contenant les décisions, les étapes réalisées, les tests, les difficultés et la prochaine action.

Effectue un commit et un push après chaque étape vérifiée.

## 10. TESTS AUTOMATISÉS OBLIGATOIRES

Utilise de préférence unittest pour limiter les dépendances supplémentaires.

Teste au minimum :

- L'initialisation de la partie.
- Les déplacements dans les quatre directions.
- La correspondance exacte des commandes QWERTY WASD.
- Les commandes avec les flèches directionnelles.
- L'interdiction de faire demi-tour sur soi-même.
- Les changements rapides de direction.
- L'apparition de nourriture sur une case libre.
- L'agrandissement du serpent.
- Le calcul du score.
- L'augmentation de la vitesse.
- Les trois niveaux de difficulté.
- Les collisions avec les bords selon les règles retenues.
- Les collisions avec le corps du serpent.
- Les obstacles et bonus éventuels.
- La pause et la reprise.
- La conservation du meilleur score.
- Le comportement en cas de fichier de sauvegarde absent ou invalide.
- La victoire lorsque la grille est remplie.
- La défaite.
- La réinitialisation complète lors d'une nouvelle partie.

Pour chaque commande de test, conserve :

- La commande exacte exécutée.
- La sortie BRUTE.
- Les dernières lignes contenant `Ran N`, `OK` ou `FAILED`.
- Le code de sortie réel.

Un test sans sortie brute et code de sortie est considéré comme NON VÉRIFIÉ.

Ne déclare jamais un test réussi sans l'avoir réellement exécuté.

## 11. TESTS DE BOUT EN BOUT OBLIGATOIRES

Lance réellement l'application Pygame, sur un affichage physique ou virtuel, et utilise les outils disponibles pour interagir avec sa fenêtre.

### Parcours A — Première utilisation

- Lancer l'application.
- Consulter les règles.
- Vérifier que les commandes affichées correspondent à un clavier QWERTY.
- Choisir une difficulté.
- Commencer une partie.

### Parcours B — Partie réelle

- Diriger le serpent avec les commandes normales.
- Collecter au moins dix nourritures.
- Vérifier l'agrandissement du serpent.
- Vérifier le score et l'évolution de la vitesse.

### Parcours C — Commandes QWERTY

- Tester individuellement W, A, S et D.
- Vérifier que chaque touche produit la direction attendue.
- Tester les quatre flèches directionnelles.
- Vérifier que les deux systèmes de commandes sont équivalents.
- Vérifier l'interdiction des demi-tours.
- Mettre la partie en pause.
- Vérifier que le serpent ne bouge plus.
- Reprendre la partie.
- Tester le plein écran si retenu.

### Parcours D — Défaite

- Provoquer une collision réelle.
- Vérifier l'écran de défaite et le score final.
- Recommencer.
- Vérifier la réinitialisation complète.

### Parcours E — Persistance

- Réaliser un meilleur score en jouant réellement.
- Fermer complètement l'application.
- Relancer l'application.
- Vérifier que le meilleur score est conservé.
- Réaliser un score inférieur et vérifier que le meilleur score reste inchangé.

### Parcours F — Difficultés

- Lancer une partie dans chacun des trois niveaux.
- Vérifier les différences prévues.

### Parcours G — Fermeture

- Quitter depuis le menu.
- Fermer la fenêtre pendant une partie.
- Vérifier que le processus se termine correctement, sans erreur.

### Parcours H — Victoire

- Vérifier que la grille peut être entièrement remplie et que la victoire est correctement détectée.
- Tester l'affichage de l'écran de victoire et la possibilité de recommencer.
- Distinguer une partie complète réellement jouée d'un scénario d'intégration utilisant un état initial préparé.

Les interactions doivent passer par les véritables commandes de l'application.

Il est interdit de modifier directement le score, la taille du serpent ou l'état de la partie pour faire réussir artificiellement un parcours de bout en bout.

Une accélération déterministe du temps est autorisée si elle ne modifie pas les règles du jeu.

Distingue clairement :

- Les tests unitaires.
- Les tests d'intégration Pygame sans affichage.
- Les tests graphiques sur affichage virtuel.
- Les véritables tests de bout en bout.

Si tu ne peux pas automatiser les interactions avec la fenêtre, signale explicitement cette limite.

## 12. CONTRÔLE VISUEL ET PERFORMANCES

Réalise des captures d'écran de l'application réellement exécutée :

- Menu principal.
- Écran des règles et des commandes QWERTY.
- Sélection de difficulté.
- Début de partie.
- Partie après plusieurs nourritures collectées.
- Partie en pause.
- Écran de défaite.
- Écran de victoire.

Examine réellement les captures si tes capacités le permettent.

Contrôle :

- La qualité graphique.
- La cohérence des couleurs.
- La lisibilité.
- Les contrastes.
- Les alignements.
- La visibilité du serpent et de la nourriture.
- La compréhension des commandes.
- Les débordements.
- La fluidité des animations.

Vise un affichage à 60 images par seconde sur la machine de test.

Mesure les performances réelles lorsque cela est possible, sans inventer de résultats.

Surveille également la consommation de mémoire et de processeur du jeu si les outils le permettent.

Distingue les performances du jeu de celles du modèle Qwen4.

Corrige les défauts constatés, relance les vérifications, puis effectue un commit et un push.

Conserve les captures et rapports utiles dans un dossier de preuves dédié au benchmark, sans y inclure de données sensibles.

## 13. REVUE FINALE

Avant de déclarer la mission terminée :

- Relis l'intégralité du code.
- Utilise un outil ou un sous-agent de revue indépendant si disponible.
- Recherche les bugs, incohérences et régressions.
- Vérifie le respect du cahier des charges.
- Vérifie que toutes les instructions de jeu correspondent au clavier QWERTY.
- Relance tous les tests sur la version finale.
- Vérifie que le jeu peut être installé et lancé depuis une copie propre du dépôt.
- Rédige un README contenant les instructions exactes d'installation, de lancement et de test.
- Documente les commandes WASD et les flèches directionnelles dans le README.
- Complète le README avec la section d'identité du benchmark décrite à la section 14.
- Vérifie que les environnements virtuels, caches Python, fichiers de sauvegarde personnels et secrets ne sont pas suivis par Git.
- Mets à jour le fichier de suivi.
- Effectue le dernier commit et le dernier push.
- Vérifie que le SHA local et le SHA distant sont identiques.
- Vérifie que le dossier de travail est propre.

Si une CI existe, consulte son résultat sur le dernier commit poussé.

Ne prétends pas disposer d'une CI verte si elle n'existe pas ou si elle concerne un autre commit.

Après deux échecs successifs sur le même point, arrête-toi, conserve ton travail et explique le blocage.

## 14. README — IDENTITÉ DU BENCHMARK

Le README du projet doit contenir une section « Identité du benchmark » qui permet de comparer ce travail à celui des autres harnais. Elle contient :

1. **Le prompt** : le texte intégral de la présente mission, tel que tu l'as reçu, reproduit sans modification dans un bloc repliable (`<details>`), et enregistré aussi dans `docs/PROMPT.md`.
2. **Le modèle** : son nom exact tel que ton harnais et le serveur le rapportent (alias, identifiant de modèle), sa quantification et sa taille de contexte si tu peux les vérifier, et s'il tourne localement ou à distance.
3. **Le harnais** : son nom, sa version exacte (par exemple celle donnée par `claude --version`), les réglages utiles à la comparaison (modèle par défaut, taille de la fenêtre de contexte, seuil de compaction, mode de permission), le routeur éventuel entre le harnais et le modèle, et la liste des plugins, skills, serveurs MCP et sous-agents réellement activés.

Règles :

- N'écris que ce que tu as vérifié dans l'environnement. Pour chaque information non vérifiable, écris « non vérifié ».
- N'invente ni modèle, ni version, ni réglage.
- N'y mets aucun secret, jeton, clé, adresse privée ni chemin personnel inutile.
- Commite et pousse cette section comme les autres étapes.

## 15. INTERDICTIONS ABSOLUES

- Fusion de branches.
- Création de PR sans autorisation.
- Push sur main ou master d'un autre dépôt que le dépôt dédié de la section 7.
- Force push.
- Rebase ou réécriture d'historique.
- Git reset, clean, stash, restore ou checkout --.
- Suppression du travail d'un autre agent.
- Modification de la configuration système, de `~/.ssh`, du routeur ou de l'adresse distante du dépôt sans autorisation.
- Lecture, affichage ou publication des identifiants Claude ou GitHub.
- Modification des paramètres clavier du serveur.
- Déploiement.
- Publication de secrets.
- Modification des identifiants GitHub.
- Falsification de résultats de tests.

## 16. RAPPORT FINAL OBLIGATOIRE

Présente un rapport factuel contenant :

1. Harnais, modèle exact et environnement.
2. Questions posées et décisions obtenues.
3. Architecture technique retenue.
4. Fonctionnalités réalisées et non réalisées.
5. Dépôt GitHub utilisé, sans identifiants sensibles.
6. Dossier absolu, branche utilisée et SHA de départ (aucun : dépôt vide).
7. Liste des commits avec leur SHA et leur message.
8. SHA final local et SHA distant.
9. Confirmation de leur correspondance.
10. Liste exhaustive des fichiers créés ou modifiés.
11. Plugins, skills, MCP et sous-agents disponibles.
12. Outils réellement utilisés, nombre d'appels si mesurable, utilité et résultats.
13. Outils absents ou inutilisables, dont les hooks en échec.
14. Commandes exactes de test.
15. Sorties BRUTES des tests et codes de sortie.
16. Résultats des huit parcours de bout en bout.
17. Confirmation du fonctionnement des commandes QWERTY et des flèches, avec les preuves correspondantes.
18. Chemins des captures d'écran et des preuves.
19. Défauts visuels détectés et corrigés.
20. Bugs détectés, corrigés et restants.
21. Performances réellement mesurées.
22. Temps de travail et consommation de tokens, si réellement mesurables.
23. Résultat de la CI si elle existe.
24. Instructions exactes pour installer et lancer le jeu.
25. Contenu de la section « Identité du benchmark » du README (prompt, modèle, harnais).
26. Limites et blocages.

Distingue systématiquement ce qui est réalisé, vérifié, non vérifié ou non réalisé.

Un résultat sans preuve brute est considéré comme non vérifié.

Le jeu devra faire l'objet d'une vérification indépendante par un autre harnais ou par la CI sur le commit livré avant d'être considéré comme validé.

## 17. PREMIÈRE RÉPONSE ATTENDUE

Commence uniquement par :

- Ton identification exacte.
- L'état vérifié du dépôt GitHub.
- Ton environnement d'exécution.
- L'inventaire vérifié de tes outils et capacités.
- Les capacités graphiques du serveur.
- Tes premières questions fermées à choix multiples.

Utilise ton mécanisme natif de questions interactives s'il est disponible.