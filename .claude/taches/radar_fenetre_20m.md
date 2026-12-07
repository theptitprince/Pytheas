ETDEL © 2026 — tâche : seconde fenêtre radar au pas de 20 m jusqu'à 6 M (24/11/2026)

**Règle (ponytail ultra, ETDEL)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui ne soit demandé ; toute part de la demande que le besoin ne justifie pas est contestée avant d'être faite ; le compte rendu finit par ce qui n'a pas été fait ou vérifié.
**Règle (ETDEL)** : une règle ou une décision d'ETDEL qui couvre le cas s'applique telle qu'elle est écrite, sans cas particulier codé ; un écart au réel se note dans le document du domaine comme écart connu et accepté. Seules une contradiction entre deux règles ou une impossibilité physique se signalent.

## Décision
ETDEL (24/11/2026) : « Pour le radar, fais le choix permettant de se rapprocher d'un vrai radar et de la précision. » D'après l'étude `.claude\taches\journal\radar_pas_grille_etude.md` : **voie (b)**, une seconde fenêtre au pas de 20 m couvrant 6 M autour de l'antenne, en plus de la fenêtre de 5 m (3 M) et de la grille grossière (40,8 m aujourd'hui, 65 à 95 m plus tard). Voie (c) (grille à pas fixe par tuile de niveau 9 chargée selon la portée) : solution de fond, à inscrire seulement dans l'« À faire » du jalon Radar de `docs/20_instruments.md`, rien à coder.

## Copie
`D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`, branche `chantier/pyramide` (8be1b08, correction du bâti). Monde `chantiers\pyramide\monde\manche` (0136c6976848). `PYTHONPATH` sur la copie, sans `-I`, vérifie `pytheas.__file__` ; n'écris jamais dans `Pytheas\`. Ports 47310/47311. Pas de banc complet. Essais serveur : `--enregistrements` vers ton scratchpad ; pour un rejeu, nomme la session, jamais `derniere`. Ne touche qu'à `pytheas/serveur/capteurs/radar/` (et aux essais hors git du radar).

## À faire
- Généraliser `Superposee` (grille.py) et la gestion de fenêtre (processus.py : `fenetre_voulue`, `construire_fenetre`, `boucle_radar`, `MAILLES_FENETRE`) à **deux fenêtres** : 5 m sur 17,8 km, 20 m sur ~6 M (dimensionnée comme la première : couverture garantie d'un disque de 6 M avec la marge de route pendant la construction, centre sur un réseau fixe propre). Lecture : la plus fine qui couvre. Sans changement d'interface.
- Repères de la marée d'un monde pour la fenêtre de 20 m, par la même voie que la fenêtre de 5 m (appartenance par le centre de chaque case, plans par régime, fleuve au centre de la case grossière). Constructions dans le thread du processus radar, une à la fois, l'ancienne en service jusqu'à la nouvelle, jamais après un lot en retard.
- Consigner la décision dans `docs/20_instruments.md` § 6.3 (une puce, à côté de celle de la fenêtre de 5 m) et la voie (c) dans l'« À faire » du jalon Radar du même document (petites retouches, d'autres sessions y écrivent).

## Preuves
1. Dans la couronne 3 à 6 M : même image qu'une grille unique au pas de 20 m (au bit, ou tolérance dite et justifiée).
2. Zone `essai`, anciennes grilles à 5 m, `manche` dans le disque de 3 M : vidéo identique au bit à 8be1b08. Rejeu au bit.
3. Lots radar mesurés avant/après : chenal du Havre à 6 M, Seine à 6 M (dans la vraie boucle radar si possible).
4. Mémoire du processus radar et temps de mise en service des fenêtres, mesurés (l'étude les extrapolait : +10 à 21 Mo, ~2 s).
5. Captures avant/après à 4 M, impulsion 0,07 µs choisie à la main : une passe de 50 à 100 m de large et une jetée d'environ 15 m (choisis-les sur `manche` et nomme-les), dans `D:\CLAUDE_CODE\_SIMU\captures\radar_fenetre_20m\`, planche en tête.

## Commit
Sur `chantier/pyramide` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — radar : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By. Pas de push.

## Rapport
Complète `.claude\taches\journal\radar_fenetre_fine.md` d'une section « Fenêtre de 20 m » (30 lignes au plus) : diff (fichiers, lignes), mesures, preuves, captures, commit, non vérifié.
