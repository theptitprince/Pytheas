Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Tâche : carte marine et radar sur une zone du monde (étapes E1 et E3 du plan `.claude/taches/monde_compose_plan.md`). Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` (§ 4.7, § 4.8), `docs/30_monde.md` (§ 7.12, § 7.16), `docs/20_instruments.md` (§ 6.3, radar), le plan ci-dessus, `.claude/taches/carte_monde.md` et les rapports `.claude/taches/journal/socle_fusion.md` et `socle_renumerotation.md`.

## Constat
Sur une zone livrée par le projet Monde (Le Havre, Port 2000), la carte du poste instructeur est vide (remarque d'ETDEL du 15/11/2026 : « je n'ai jamais la carte affichée ») et le radar ne voit que les balises : `_charger_monde` (`pytheas/commun/zone.py`) ne publie aucune carte et rend terres, ouvrages, bâti et amers vides.

## Copies de travail
- `D:\CLAUDE_CODE\_SIMU\chantiers\socle` (Pytheas, branche `chantier/socle`, égale à main 7735535) et `D:\CLAUDE_CODE\_SIMU\chantiers\socle_phileas` (Phileas, `chantier/socle`, égale à main f1c5693). Tout ton travail s'y fait.
- Données d'essai à **copier** (jamais lier) dans `chantiers\socle\monde\<zone>\`, à la disposition finale : le contenu de `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\paquet\<zone>\monde\` à la racine, plus `ecdis\ENC_ROOT\`, `paquet.json` et `mentions.md` du même paquet, pour `le_havre` et `port_2000` (le paquet de `port_2000` est en cours de clôture chez Monde : prends-le tel qu'il est, note sa version). `chantiers\3D` et `chantiers\geo_monde` sont en lecture seule.
- Tests hors git : copie de `D:\CLAUDE_CODE\_SIMU\Pytheas\tests` dans `chantiers\socle\tests` (voir le rapport de l'étape 2 pour les deux chemins à repointer) ; vérifie par `pytheas.__file__` que le code testé est celui du chantier.

## Partie 1 — carte S-57 d'une zone du monde (E1)
1. `_charger_monde` publie, au rôle `carte_s57`, le rendu de chaque cellule de `ecdis/ENC_ROOT/` de la zone ; rendus écrits dans `monde\<zone>\carte\rendu_s57\` (dérivé de Pytheas, comme pour `essai`), refaits quand ils manquent ou sont périmés (clé : SHA-256 de la cellule et empreinte du code de `rendu_s57.py`, `lecteur_s57.py`, `catalogue_s57.py`). Aucun fichier livré par Monde n'est retouché. Une zone sans `ecdis/` se charge comme aujourd'hui, sans carte.
2. `pytheas/outils/rendu_s57.py` : ce qu'il faut pour rendre les cellules d'un monde (sans `empreinte.toml`), dans le plan de la zone (`zone.plan`, Lambert Manche). **Ne touche pas à `ATTRIBUTS_UTILES` ni à `FORMAT_RENDU`** : la branche ECDIS les modifie, garde ton changement petit et à part pour que sa fusion reste simple.
3. Côté Phileas : la carte du poste instructeur (`instructeur/carte_marine/`) et la carte de la cabine doivent afficher ces rendus sans changement si possible ; l'étape 1 a vu sur Port 2000 ni latitudes ni longitudes ni barre Teintes, Sondes, Balisage : dis d'où cela vient ; ne corrige que ce qui tient à la carte absente (les latitudes et longitudes fausses sur un monde relèvent du retrait de la transverse de Mercator, étape suivante : ne l'entreprends pas).
4. Aucun changement de protocole (le rôle `carte_s57` existe). L'empreinte de zone change (fichiers publiés en plus) : c'est admis (§ 4.8), le rejeu le signale.

## Partie 2 — radar de niveau 1 (E3)
1. Relief : `monde_radar` (`pytheas/serveur/capteurs/radar/grille.py`) reçoit la grille des fonds de la zone (`zone.bathymetrie`, identique au MNT des tuiles) ; `construire_grille` pose le relief (classe terre, hauteur au-dessus de l'eau = −cote − marée, bornée à 0), par blocs, sans boucle par case.
2. Bâti et amers : `_charger_monde` remplit `decor.batiments` (BUISGL, SILTNK) et `decor.amers` (LNDMRK) depuis les cellules de la zone, avec leur hauteur. **Convention verticale du HEIGHT** : lis l'exporteur de Monde (`D:\CLAUDE_CODE\_SIMU\chantiers\3D\outils\monde_s57\exporteur.py`, lecture seule) pour savoir si HEIGHT est compté du sol ou d'un niveau de référence, applique-la, et dis-le dans le rapport ; toute hauteur estimée porte `# ESTIME` avec sa méthode.
3. **`Zone.terres` et `Zone.ouvrages` restent vides** sur un monde : `a_terre` et les contacts ne changent pas, la physique n'est pas touchée (règle 1). Les quais des cellules (SLCONS) ne deviennent pas des obstacles de contact.
4. Le message `zone` reste léger : le bâti reste côté serveur si le paquet le permet (`allege`) ; dis ce que tu as retenu et la taille du message.

## Vérifications (sortie réelle dans le rapport)
- Suite rapide sur le code du chantier : seuls échecs admis, les deux de `tests/propulsion/test_machine.py`. Essais nouveaux, courts : deux `carte_s57` par zone avec leur SHA-256 ; part des cases terre de la grille radar égale à la part de −cote − marée > 0 ; cases bâti cohérentes avec les emprises des BUISGL.
- Banc KVLCC2 du chantier identique à celui de `main` ; essai E5-4 inchangé.
- Rejeu au bit près sur `essai` et sur `port_2000` (sessions neuves, exercice en marche).
- Godot : import sans erreur ; `outils/verifier_protocole.gd`, `verifier_monde_reseau.gd` (lance le serveur avec un début de nuit pour les feux, son en-tête le dit).
- Lancements réels hors écran (serveur du chantier, ports libres, exercice en marche, 60 s) sur `le_havre_eflexer_maquette.toml` et `port_2000_eflexer_maquette.toml` (cabine : `--navire propre`) : poste instructeur, conning, vue 3D, radar en émission (`--radar-essai emission=1`) ; 0 « SCRIPT ERROR ». Et sur `essai` : carte et radar comme avant.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\socle\` : carte du poste instructeur sur Le Havre et sur Port 2000 ; écran radar sur les deux (6 NM puis 1,5 NM). Regarde-les : la côte, les digues et les quais du radar doivent tomber sur ceux de la carte ; dis ce qui ne va pas, corrige ce qui est de ton périmètre.
- Fenêtres hors écran (`--position -6000,-6000 --resolution 1600x900`), qui se ferment seules, `APPDATA` redirigé ; serveurs arrêtés par leur PID seulement.

## Commits et interdits
Commits dans les deux branches `chantier/socle` seulement, identité par variables d'environnement à chaque commande (`GIT_AUTHOR_NAME=theptitprince GIT_COMMITTER_NAME=theptitprince GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com GIT_COMMITTER_EMAIL=36377563+theptitprince@users.noreply.github.com`), sans mention de l'outil de développement ni « Co-Authored-By » ; entrée dans `CHANGELOG.md`, section « En cours ». Aucun push, rien dans `main`. Ne touche ni les autres chantiers, ni `Monde\`, ni `_SIMU_ESSAI`, ni `D:\CLAUDE_CODE\_SIMU\Pytheas` et `Phileas` (dépôts principaux), ni `docs\`, ni `CLAUDE.md`. Ne ferme aucun programme d'ETDEL, n'arrête aucun processus que tu n'as pas lancé. Aucun téléchargement.

## Rapport
Court, dans `.claude/taches/journal/monde_carte_radar.md`, rendu aussi en réponse : commits, fichiers et choix, vérifications avec leur sortie réelle, captures, ce qui échoue ou n'est pas vérifié, ce qui reste pour les étapes suivantes. Termine par la liste des références.
