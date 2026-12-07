<!-- ETDEL © 2026 — journal de la tâche radar_fenetre_fine (agent capteurs, 22-23/11/2026) -->
# Radar : fenêtre fine au pas de 5 m sur le monde en tuiles (`chantier/pyramide`, 55fa1cc → 7e664f0 → d699027)
**À trancher par l'orchestrateur de la marée : dans la Seine, la consigne 4 (lot d'environ 30 ms) n'est pas tenue.**
- Commité : niveau au centre de la case fine (consigne 2), donc le modèle complet une fois par case fine (`maree.py` `valeurs`, `bilineaire`). Rapport au témoin « grossière seule » de la même série : Seine ×1,5 / 1,9 / 2,8 / 3,0 à 0,75 / 1,5 / 3 / 6 M (1,5 M : 72 ms en moyenne, 242 au plus, contre 38) ; Port 2000 ×1,9 à 3 M ; chenal ×1,4 à 1,9.
- Variante mesurée, non commitée : niveau des plans d'eau et cours d'eau pris au centre de la case grossière (`fine.au_niveau(grossiere.niveau)`). Lots ×1,06 à 1,2 du témoin partout, fenêtre sans repères construite en 4,3 à 4,9 s, identique au bit avec et sans repères. Prix : le niveau des bassins et de la Seine n'est résolu qu'à 36 m.
- Ni la Seine ni Port 2000 n'ont tourné dans la vraie boucle (mesures hors processus, machine partagée).
## Solution
- `grille.py` : `Superposee` (l.101-121), fenêtre là où elle couvre (même test de case qu'`echantillonner`), grossière ailleurs ; `construire_grille(monde, pas=None)` (l.163).
- `processus.py` : `MAILLES_FENETRE = 8` (l.96) ; `cote_fenetre`, `fenetre_voulue`, `construire_fenetre` (l.610-647) ; `grille_au_pas` (l.556), nœuds de la mer calculés une fois, même calcul par grille avec ses repères. `calculer_lot` note la position de l'antenne, veille comprise (d699027), et ne lance rien.
- `boucle_radar` (l.682-765) : un thread « radar-fenetre » à la fois ; résultat jeté si l'exercice change ; aucune construction après un lot en retard ; bilan avec fenêtres, durées et sautés.
- Zones déjà à 5 m (`essai`, `le_havre`, `port_2000`) : aucune fenêtre, chemin inchangé.
## Taille de la fenêtre
- Réseau de maille c = côté/8, origine 0, valeurs entières. Reconstruction quand l'antenne s'écarte de plus de c du centre, vers le nœud le plus proche.
- Un disque de côté/2 − 3c/2 est toujours couvert ; la dernière demi-maille (1,1 km, soit 87 s à 25 nœuds) sert à la route faite pendant la construction.
- Côté 17 800 m (3 560², 38 Mo) : la plus grande portée dont ce disque tient dans `CASES_MAX` à 5 m est 3 M (6 M demanderait 50 M de cases). C'est aussi la portée qu'un PPI décentré demande à 1,5 M (doc 20, Q29).
- Limite : au-delà de 3 M, la vidéo dépend de l'instant de la bascule.
## Mesures
- Construction (grille et repères), hors de la boucle vidéo : chenal 20 s, Port 2000 17,5 s, Seine 36 s ; grille seule 4,3 à 4,9 s ; vraie boucle au chenal 21 à 23 s. Repères 62, 62 et 123 Mo (Seine : 681 M points × sommets), fonction de la position seule.
- Au bit près :
  - `essai` et `le_havre` (16 balayages chacun, 0,75 à 6 M, avec et sans fouillis) et `manche` sans fenêtre : identiques à 55fa1cc, contrôle refait après d699027 ;
  - avec et sans repères, fenêtre et grossière, vrais fichiers (chenal, Port 2000, Seine) : 12 sur 12 ;
  - deux fenêtres voisines : grilles et repères égaux sur le recouvrement (1,23 M de cases) ; vidéo de l'une contre l'autre jusqu'à 3 M : 6 sur 6.
- Vrai `boucle_radar` (processus « spawn », 20 nœuds vers l'ouest, deux fenêtres, témoin sans fenêtre) :
  - au changement de fenêtre, **0 sauté** ; lots 19 ms (74 au plus) à 1,5 M et 42 ms (94) à 6 M, contre 13-15 et 30-37 ms hors construction : la construction ralentit le lot (verrou de Python) sans retarder la vidéo ;
  - en régime : 14,7 ms contre 12,5 au témoin à 1,5 M, 37 contre 25 à 6 M ;
  - au départ : 134 sautés contre 115 au témoin à 1,5 M, 125 contre 130 à 6 M ;
  - arrêt pendant une construction : bilan rendu, code de sortie 0.
- Séries écartées (machine chargée) : un témoin emballé, non reproduit ; une première série sur le vrai serveur (lot de 34 s, 721 sautés, grossière en 124 s au lieu de 15), antérieure à la règle « après un lot en retard ».
- Mémoire du processus radar : avant, pic 591 Mo et 337 Mo en fin (journal `pytheas_monde_tuiles`) ; une fenêtre, 636 et 432 Mo ; deux fenêtres (série chargée), 904 Mo. Rejeu au bit près pour les deux sessions réelles (426 s et 92 s).
## Captures
`D:\CLAUDE_CODE\_SIMU\captures\radar_monde\planche_le_havre_manche_{0_75,1_5}M.png` : `le_havre` à 5 m, `manche` à 36 m, `manche` avec la fenêtre, au même point (marée 4,80 m contre 4,79). La fenêtre retrouve quais, digues et bâti.
## Non vérifié et limites
- Départ : la fenêtre n'entre en service que 7 à 8 s après le premier lot (troisième voie) ; jusque-là, la vidéo est à 36 m.
- Retard durable : le navire peut sortir de sa fenêtre et retomber à 36 m, sans signal.
- Aucun essai radar automatique dans la copie : contrôle par empreintes ; `port_2000` non rejoué. Aucune cabine Phileas Radar branchée ; banc non lancé. La recopie de `le_havre` est retirée.
- Pour le § 6.3 (agent principal) : « monde en tuiles : fenêtre de 17,8 km au pas de 5 m autour de l'antenne, réseau de 2 225 m, construite dans le processus radar ».
## Seine, troisième voie (16148ac → 28cf681, 23/11/2026)
- **Profil avant** (Seine, 1,5 M, fenêtre) : le modèle complet aux cases fines prend l'essentiel du lot ; 27 000 cases distinctes par lot, toutes dans le fleuve, aucune dans un plan d'eau. Ce temps se partage entre `Fleuve.valeurs` (hauteur et courant, environ 55 %) et la bilinéaire des amplitudes de la mer à ces cases (environ 40 %). La mer aux points (10 ms) et les repères en cache (2 ms) pèsent peu. Le profil chiffre en outre `propagation4` (10 ms par lot) ; le reste de l'écho n'a pas été chiffré.
- **Masques** : déjà absents du radar depuis 5b62681 (`objets_maree` part de `replace(modele, masques=())`, de même que le modèle `eau` du niveau). Aucun autre usage dans `processus.py` ; rien à changer.
- **Fait** (`processus.py`, +104 −8, seul fichier ; la grossière et son cache sont inchangés) :
  - `appartenance_fenetre` (l.537) : par case fine, booléens sur la boîte de chaque objet. Plans d'eau par balayage des lignes (`_remplir_anneaux`, numpy ; shapely n'est pas une dépendance du serveur). Seine par `Fleuve.reperer`, seulement dans les blocs de 8 × 8 cases (`BLOC_COULOIR`, l.102) qu'une capsule de segment peut toucher.
  - `grille_au_pas` (l.651-703, `niveau_fenetre`) : mer au point ; plan d'eau à son niveau, calculé une fois par plan et par lot (porte de l'écluse comme `MareeMonde.evaluer`) ; Seine à sa loi au centre de la case de 36 m qui contient le centre de la case fine. Sans cache, appartenance par `MareeMonde.reperes`.
  - `construire_fenetre` (l.734), en-tête (l.30-36), import de `_remplir_anneaux` (l.73).
- **Contrôles** :
  - appartenance contre `MareeMonde.reperes` sur des boîtes entières : 0 écart (Seine 11,2 M cases, chenal 6,0 M, écluse 0,1 M, plan à niveau fixe 3,0 M) ;
  - plans contre l'évaluation case par case, trois instants : identiques au bit (écluse 27 185 cases, niveau fixe 57 851) ;
  - avec et sans cache : 16 sur 16 identiques (4 lieux, 1,5 et 6 M, avec et sans fouillis) ;
  - `essai`, `le_havre`, `port_2000` et `manche` sans fenêtre (chenal et Port 2000) : 40 empreintes identiques à 16148ac ;
  - rejeu identique au bit près.
- **Écart de la Seine** (case grossière contre case fine, trois instants) : chenal et Port 2000, 2,4 mm au plus ; Seine, 0,4 mm en moyenne mais **22 mm au plus**. C'est centimétrique au pire, pas millimétrique ; je n'ai pas cherché où.
- **Durées** :
  - construction de la fenêtre : 8,9 s dans la Seine (dont 3,1 s d'appartenance, contre 36 s) ; 6,5 à 6,9 s au chenal et à Port 2000 ; 4,1 s au plan à niveau fixe ;
  - cache : 11 Mo au plus, contre 123 ;
  - lots Seine, fenêtre contre grossière seule : 27 / 26 / 28 / 25 ms contre 26 / 30 / 25 / 22 à 0,75 / 1,5 / 3 / 6 M, 42,5 ms au plus ; chenal et Port 2000 de 13 à 32 ms.
- **Vraie boucle** :
  - fenêtre en service 7,4 à 7,9 s après le premier lot (avant : 22 à 24 s) ;
  - changement de fenêtre : 0 sauté, 50 ms au plus à 1,5 M et 66 à 6 M ;
  - en régime : 14,5 ms à 1,5 M et 23,6 ms à 6 M (témoin 12,5 et 24,6) ;
  - vrai serveur : processus radar 596 Mo de pic, 392 en fin.
- **Non vérifié** : la Seine n'a pas tourné dans la vraie boucle ; un second cours d'eau qui recouvrirait la Seine remplacerait sa valeur au lieu de s'y mêler (`shortcut:` dans le code).
## Fenêtre de 20 m (0c1aea1 → bea7d65, 24/11/2026)
- **Diff** : `processus.py` +122 −100 (dont ~50 lignes ré-indentées), `grille.py` +6 −4. `FENETRES = ((5, None), (20, 6 M))` ; `cote_fenetre(antennes, pas, portee_max)` (20 m borné à 6 M, sinon 12 M, voie (b') écartée) ; `_Exercice.cotes`/`fenetres` par fenêtre ; `fenetre_voulue` rend (rang, centre), la plus fine d'abord ; `construire_fenetre(..., pas)` ; `grille_au_pas` : `fenetre_au_niveau(g, cache)` (même corps que la voie de 5 m) appliquée à chaque fenêtre, `Superposee` emboîtées (classe inchangée, annotation seule) ; panne : seule sa fenêtre tombe. Essai hors git : `tests\capteurs\test_radar_fenetres.py` (3 essais).
- **Taille** : côté 35 680 m, maille 4 460 m, 1 784² cases, grille 9,5 Mo + appartenance 0,5 Mo (chenal) ; disque de 6 M garanti (côté/2 − 3c/2 = 11 150 m).
- **Preuve 1** (couronne 3-6 M) : fenêtre de 20 m contre un carré de 71,4 km au pas de 20 m sur le même réseau (« grille unique », lue par la même voie de marée : cours d'eau au centre de la case grossière ; l'écart de la Seine à 20 m contre 40,8 m n'est pas mesuré) : hauteur, classe et appartenance identiques sur la fenêtre ; vidéo à 6 M identique au bit, 40 sur 40 (chenal, Seine ; antenne au nœud et décalée d'une maille dans les 4 coins ; impulsion auto et 0,07 µs ; avec et sans fouillis ; 20 m seule et 5 m + 20 m).
- **Preuve 2** : `essai`, `le_havre`, `port_2000` (lus en lecture seule dans `Pytheas\monde`, absents de la copie) à 0,75-6 M, `manche` sans fenêtre et avec fenêtres à 0,75/1,5/3 M (chenal, Port 2000, Seine) : 51 empreintes identiques au bit à 0c1aea1 ; seules les 6 à 6 M avec fenêtres changent. Vrai serveur (92 s, radar en émission, 2 fenêtres construites) : rejeu de la session `2026-11-24_033441_manche_eflexer_maquette` identique au bit près.
- **Preuve 3, lots à 6 M** : hors boucle (20 lots) chenal 35,3 → 35,1 ms et 36,9 → 37,9 (fouillis) ; Seine 31,1 → 32,0 et 34,2 → 32,4. Vraie `boucle_radar` (spawn, chenal immobile 75 s puis 20 nœuds à l'ouest, 360 s) : en régime 25,1 ms contre 25,0 (avant), pendant les constructions 38,4 contre 41,2 (426 ms au plus contre 306) ; 0 sauté aux changements de fenêtre ; 5 m reconstruite à 205 s, 20 m à 288 s. Seine immobile 90 s : 34,6 contre 32,9 ms.
- **Preuve 4** : construction de la 20 m 2,3 à 2,5 s hors boucle ; en service 2,0 s (chenal) et 2,1 s (Seine) après celle de 5 m, soit 12 à 14 s après le premier lot. Pic du processus radar : 707 à 724 Mo contre 685 à 744 avant (boucles), vrai serveur 666 Mo (392 en fin au journal précédent, 459 ici) : la différence (+10 Mo attendus) se perd dans le bruit de la machine partagée.
- **Preuve 5** : `D:\CLAUDE_CODE\_SIMU\captures\radar_fenetre_20m\` (planche en tête) : antenne en rade (n 470 500, e 595 800, cap 090, mi-marée 4,50 m), 6 M (pas de 4 M parmi les portées), 0,07 µs, fenêtre de 5 m encore centrée 1 725 m à l'ouest (route à l'est, avant sa reconstruction à 2 225 m) : cibles hors de la 5 m (test de case), dans la 20 m après. Passe : entrée du port de plaisance du Havre, digue Nord / digue Augustin Normand, ~90 m, à 4,1 M ; « jetée » : digue Port 2000 (SLCONS ~22 m ; aucun SLCONS nommé de 15 m dans XX5LEHAV et XX5P2000, le relief lui-même non parcouru), à 4,8 M. Après : digue Port 2000 continue, trait de côte plus net. **La passe n'est montrée ni avant ni après** : ouverte au 108°, visée au 080°, elle est surtout en distance (10,5 m), mais ses digues sont des crêtes de 3 à 6 m au relief, lues au centre de case : le long de la digue Nord, 50 % de la ligne au-dessus de l'eau à 20 m comme à 40,8 m (42 % à 5 m, ligne approchée), digue Augustin Normand 68 % à 20 m contre 47 % (97 % à 5 m) ; ombre de l'une sur l'autre non vérifiée. Seuil d'affichage au 99,5 % du bruit, indiqué sur les images.
- **Non vérifié et limites** : machine chargée par d'autres sessions ; deux boucles (une avant, une après) ont décroché en route (lots de 6 à 9 s, ~2 000 sautés) (lots lents de 164 à 2 048 rayons) ; un lot d'un tour entier coûte 0,9 s hors boucle avec la 5 m seule comme avec 5 m + 20 m : vu une fois dans chaque version, cause non établie (machine), séries écartées. Seine hors du chenal non jouée en route ; aucune cabine Phileas Radar ; banc non lancé ; tests `capteurs` et `noyau` : 820 passés, 8 sautés ; bea7d65 non poussé.
- Docs : § 6.3 (puce « Seconde fenêtre au pas de 20 m », limite de la puce précédente retouchée) ; voie (c) dans l'« À faire » 0.39.0 Radar.
## Références
Utilisés : tâche et consignes de l'orchestrateur de la marée ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.8 ; `docs/20_instruments.md` § 6.3 ; journaux `pytheas_monde_tuiles.md` et `pytheas_maree_radar_cache.md` ; `radar/grille.py`, `processus.py`, `echos.py`, `antenne.py` ; essais du scratchpad `radar_fenetre\`. Utiles : `chantiers\maree_monde\essais_maree\radar_nonregression.py` ; `docs/30_monde.md` § 7.9.4.
