<!-- ETDEL © 2026 — tâche : un seul scénario livré avec le simulateur, l'entrée du port du Havre (17/12/2026) -->
# Un seul scénario livré : entrée du port du Havre

Chantier `scenario_livre`, branche `chantier/scenario_livre`. Rapport : `.claude/taches/journal/scenario_livre.md`.

## Décision d'ETDEL (17/12/2026)
« Simulateur livré sans aucun scénario, juste un seul scénario "entrée du port du Havre avec E-Flexer", avec un E-Flexer dans le chenal avant la bifurcation, et un peu de trafic déjà programmé (un porte-conteneurs sortant de Port 2000, quelques navires à quai et un peu de petit trafic type pêche). »

## Faits (lus dans le dépôt)
- La construction livre aujourd'hui tous les scénarios du banc : `Pytheas/installation/construire.ps1` l. 185-189 copie `pytheas\banc_essais\scenarios\*.toml` dans `bibliotheque\scenarios` du dossier d'essai, sans rien effacer de ce qu'ETDEL y a posé (l. 41, l. 414).
- Navires nommés par leur type et leur longueur, aucun nom de navire réel dans un nom, un titre ou un identifiant (règle 10 de `CLAUDE.md`) : le ferry est `ferry_215`, « Ferry 215 m » ; le scénario s'intitule « Entrée du port du Havre — Ferry 215 m ».
- Un scénario est une situation de départ, pas une mission (`docs/00_cadre.md` § 2, principe 9 ; `docs/50_postes.md` § 10.1).

## À faire
1. **Le scénario** (agent `scenarios`) : monde `manche`, ferry de 215 m joué, en route d'entrée dans le chenal d'accès du Havre, avant la bifurcation entre le port du Havre et Port 2000 ; un porte-conteneurs qui sort de Port 2000 sur une route programmée ; quelques navires à quai (statut à quai, au Havre et à Port 2000) ; un peu de petit trafic de pêche (chalutiers) sur des routes programmées. Positions, caps et routes pris sur le monde livré (cellules, maîtres, faces de quai), jamais de mémoire ; chaque navire à flot et hors des ouvrages au départ ; le porte-conteneurs et le ferry se croisent dans le chenal sans que le scénario impose une issue. Partir de ce qui existe (`manche_ferry_215_maquette.toml`, scénarios `manche_*` du banc) plutôt que de rien.
2. **La livraison** : le simulateur compilé ne reçoit plus que ce scénario dans `bibliotheque\scenarios`. Les scénarios du banc restent dans le dépôt pour le banc et les tests, mais ne sont plus copiés. À la reconstruction, les dix scénarios livrés jusqu'ici sont retirés de `bibliotheque\scenarios` du dossier d'essai par leur nom exact (liste écrite dans le script) ; tout autre fichier, posé par ETDEL, est gardé. Ne jamais lancer la construction vers `D:\CLAUDE_CODE\_SIMU_ESSAI` : l'essayer vers un dossier de sortie du chantier (`dist\`), avec un faux scénario « posé par ETDEL » pour prouver qu'il est gardé.
3. **Ce qui citait les anciens scénarios livrés** : commandes de `CLAUDE.md` et des README, notices, tests et contrôles qui lisent `bibliotheque\scenarios\manche_ferry_215_maquette.toml` dans le simulateur compilé ; les accorder (le banc et les tests gardent leurs chemins du dépôt). `CLAUDE.md` et les consignes de `docs/` : proposer les lignes au rapport, l'orchestrateur les pose.
4. **Vérifications** : le scénario se charge et tourne 10 minutes de temps simulé hors écran sans échouage, sans contact ni anomalie (`python -m pytheas.serveur --scenario … --duree …`, ports TCP 47450 / UDP 47451) ; les navires à quai y restent ; essais ciblés des scénarios et de la construction. Pas de suite complète.

## Ce qui reste à ETDEL
Le réalisme nautique de la situation (positions, vitesses, routes, heure et marée de départ) : il l'essaie et le corrige. Dire au rapport les choix faits et leurs sources.

## Règles
- Aucune prise de contrôle de l'écran, de la souris ni du clavier d'ETDEL ; contrôles Godot par script, hors écran.
- Fichiers d'autres chantiers en cours, à ne pas toucher : `salle.py`, `bibliotheque.py`, `instructeur.gd`, le protocole, `cabines.py`, `poste.gd`, l'ECDIS, `monde/essai`.
- Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Règle d'ETDEL : aucun travail entre 23 h et 9 h. Le 17/12, tout commité, « État pour une reprise » en tête du rapport et tour fini à 22 h 45 au plus tard.

## Références
Documents utilisés : `CLAUDE.md` (règles 9 et 10, dossier d'essai) ; `docs/00_cadre.md` § 2 ; `docs/50_postes.md` § 10.1 et § 10.2 ; `docs/40_navires.md` ; `Pytheas/installation/construire.ps1` ; `Pytheas/pytheas/banc_essais/scenarios/` ; agent `.claude/agents/scenarios.md`.
Documents utiles : `docs/30_monde.md` § 7.12 ; `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`, section « En cours ».
