Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Tâche : socle 0.28.0, étape 2 — préparer l'entrée du socle du monde dans `main` : numéros de version, journal des versions, contrôles. Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (Jalon en cours), `docs/90_organisation.md` § 15 (feuille de route) et le rapport de l'étape 1 : `.claude/taches/journal/socle_fusion.md`.

## État (session principale, 15/11/2026, soir)
- `chantiers\socle` (Pytheas, `chantier/socle`, tête 1b2c648) et `chantiers\socle_phileas` (Phileas, `chantier/socle`, tête 6bbefdc) contiennent le socle du monde fusionné avec `main`, dont le radar à la demande entré dans `main` ce soir (Pytheas 295bd95, Phileas 8047c1f), fusion sans conflit, non revérifiée.
- `chantiers\geo_monde` et `chantiers\monde_phileas` : lecture seule, aucun lien vers eux (d'autres sessions s'en servent).

## Travail
1. **Renumérotation.** La feuille de route a été décalée d'un cran après l'écriture des branches du monde : ce qu'elles appellent 0.27.0 (module géo Lambert Manche) est la **0.28.0** (socle) et ce qu'elles appellent 0.28.0 (zone du monde chargée, fichiers du monde publiés, tuiles, balisage, banque, remarquables) est la **0.29.0** (Le Havre pilote : Phileas lit le contrat du monde). Renumérote **seulement ce que les branches du monde ont apporté** (`git diff main chantier/socle` dans chaque dépôt : environ 21 lignes ajoutées dans Pytheas, 30 dans Phileas ; plus l'historique de `PROTOCOLE_RESEAU.md`, où deux lignes « 0.27.0 » coexistent). Ne touche à aucune mention 0.27.0 ou 0.28.0 qui vient de `main` (0.27.0 Appareils livrée). Vérifie chaque ligne à la main, pas de remplacement en masse aveugle ; `pytheas/__init__.py` et `project.godot` restent à 0.27.0.
2. **Journal des versions** : `CHANGELOG.md` de `chantiers\socle`, section « En cours » : entrées du socle du monde (module géo Lambert Manche ; zone du monde chargée à côté du format actuel ; fichiers du monde, banque et remarquables publiés aux postes ; scénarios de Port 2000 ; côté Phileas : tuiles, balisage, remarquables dans la vue 3D), dans le style des entrées voisines, sans historique de travail.
3. **Commits** dans les deux branches `chantier/socle` seulement, identité par variables d'environnement à chaque commande (`GIT_AUTHOR_NAME=theptitprince GIT_COMMITTER_NAME=theptitprince GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com GIT_COMMITTER_EMAIL=36377563+theptitprince@users.noreply.github.com`), sans mention de l'outil de développement ni « Co-Authored-By ». Aucun push. Rien dans `main`.

## Vérifications (sortie réelle dans le rapport)
- Recopie d'abord `D:\CLAUDE_CODE\_SIMU\Pytheas\tests` dans `chantiers\socle\tests` (les essais ont changé ce soir) en refaisant les deux chemins repointés de l'étape 1 ; suite rapide sur le code du chantier (`pytheas.__file__` vérifié) : les seuls échecs admis sont les deux de `tests/propulsion/test_machine.py` (essais écrits en avance sur le code d'un autre chantier) ; tout autre échec est à expliquer.
- Essais du protocole et contrôle croisé GDScript (le Phileas comparé doit être `chantiers\socle_phileas`).
- Godot : import sans erreur ; `outils/verifier_protocole.gd`, `verifier_geo.gd`, `verifier_tuiles_monde.gd`, `verifier_monde_reseau.gd` (l'échec connu des feux de `port_2000` est une affaire de données, à redire tel quel).
- Banc KVLCC2 du chantier comparé à celui de `main` : identique.
- Rejeu au bit près sur `essai` et sur `port_2000`.
- Lancements réels hors écran, serveur du chantier sur ports libres, **exercice en marche** (pas en pause) pendant 60 s : (1) zone `essai`, (2) `port_2000`. Contre chacun : conning, vue 3D, poste instructeur, et une fenêtre radar passée en émission (`--radar-essai emission=1`) qui doit recevoir des rayons (ligne « rayons reçus » du bilan) ; 0 « SCRIPT ERROR ». Fenêtres hors écran (`--position -6000,-6000`), qui se ferment seules, `APPDATA` redirigé ; serveurs arrêtés par leur PID seulement.
- Dis si le radar voit quelque chose sur `port_2000` (l'étape 1 dit : ni terre ni ouvrages sur un monde) et d'où cela vient (obstacles, trait de côte, échos de terre), sans rien coder.

## Interdits
Ni `main`, ni les autres chantiers, ni `Monde\`, ni `_SIMU_ESSAI`, ni `docs\`, ni `CLAUDE.md`. Ne ferme aucun programme d'ETDEL. Ne supprime rien à travers un lien.

## Rapport
Court, dans `.claude/taches/journal/socle_renumerotation.md`, rendu aussi en réponse : commits, lignes renumérotées (décompte par fichier), vérifications avec leur sortie réelle, ce qui échoue ou n'est pas vérifié. Termine par la liste des références.
