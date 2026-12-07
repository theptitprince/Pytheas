<!-- ETDEL © 2026 — journal de l'agent principal du chantier Antifer -->
# Antifer : journal de l'agent principal

## 15/11/2026 — préparation
- Tâche `monde_antifer_preparation` confiée à un agent `monde_s57` (Opus 5.5, effort élevé), rendue du premier coup ; compte rendu et relecture : `journal/monde_antifer_preparation.md`. Vues : `captures/monde_antifer/`.
- Rien produit, rien téléchargé, aucun commit.

## 15/11/2026 — décisions d'ETDEL et plan du SHOM
- ETDEL : contour B, zone à part `antifer` avec ses tuiles ; zéro propre au port, à condition que le relief se raccorde au reste du monde ; BD ORTHO à 20 cm et LiDAR HD accordés ; pas de Litto3D ; aides hors de B admises par la fiche à l'étape 6 ; outils modifiables dans cette copie de travail (elle est déjà une copie, git garde l'original), non-régression à prouver sur le Havre et Port 2000.
- Tâche `monde_antifer_fiche_sources` confiée à un agent `monde_s57` (étapes 1 et 2).
- **Service RasterMarine d'Esri France sur Antifer** (page de consultation, relevé du 15/11/2026, dalles de 512 pixels, origine −20 037 700 / 30 241 100, Lambert-93) :
  - niveau 10 (1 m) : aucune dalle (le Havre répond au même moment) ;
  - niveau 9 (2,5 m) : seulement à l'Est de x = 493 935 (terminal, côte), de y = 6 952 287 à 6 957 407 ;
  - niveau 8 (5 m) : trou à l'Ouest de x = 493 935 et au Nord de y = 6 954 847, soit la digue, l'appontement et le Nord du cercle d'évitage ; le reste répond ;
  - niveau 7 (10 m) : complet.
  Il n'y a donc pas de plan à 1 m d'Antifer, et la carte du service est trouée sur le port même. Aucune vue gardée.
- **Carte d'ETDEL** `etdel/cartes_shom/03-LaHeve-StValery-SHOM.mbtiles` : niveaux 12 à 14 sur le port (niveau 14 : 6,2 m par pixel), 16 dalles sur 16, même carte que le niveau 8 du service, sans trou. Lu sur la carte : « Digue Maurice Thieullent », « Zone d'évitage 24,7 m », « Bassin de Caux », 4 Fl(2)Bu (occas), isobathes 5, 10, 15 et 20 m.
- Pour piloter la page : l'objet carte est dans une fermeture ; on l'attrape en enveloppant `esri.Map.prototype.resize` puis en envoyant un `resize` ; `centerAndZoom` pose le centre, `extent` donne l'emprise ; la hauteur de la carte se règle par le style de son bloc (657 px).
- Question posée à ETDEL : relever les fonds sur sa carte MBTiles (sur le disque, complète) plutôt que sur le service troué.

## Changements d'outil à demander (ce chantier ne modifie pas `outils/monde_s57/` ni `monde_socle/` sans accord ; accord d'ETDEL du 15/11/2026 pour les lignes 2 et 3)
| Étape | Fichier | Quoi |
| --- | --- | --- |
| 2 | `outils/monde_socle/telecharger.py` l. 46–54, 83 | dalles de la BD ORTHO à 20 cm lues dans la fiche de toute zone qui porte `sources.ortho_20cm_dalles`, non de `port_2000` seule |
| 3 | `outils/monde_s57/squelette.py` | digue sans étiquette OSM (celle d'Antifer est dans le trait de côte, way/223580024) : la fiche déclare qu'une terre est une digue (`SLCONS_A` et `LNDARE_A`, cote au quantile 90 %) ; garde quand aucun ouvrage n'est coté |
| 4 | `outils/monde_s57/fonds.py` l. 211–214 | zone sans dalle Litto3D : `merge([])` plante ; rendre une grille vide |
| 6 | `outils/monde_s57/navigation.py` l. 406 | feux d'alignement cherchés aussi dans `bcnspp` ; orientation prise à la route recommandée du SHOM quand la fiche le dit |

## À porter dans `docs/30_monde.md`
- Zone `antifer`, code ANT ; port à son propre zéro (site RAM « Le Havre-Antifer »), à 0,23 m de celui du Havre.
- Une digue peut n'exister dans OSM que comme trait de côte.
- Litto3D absent au Nord de y L93 = 6 940 km : le thème « fonds, estran » s'en passe (carte du SHOM, HOMONIM).
- Chenal plus long que le patch : coupé en travers, le reste à la base (§ 7.5.1), ici 16,5 km avec le contour B.

## Références
Documents utilisés : `.claude/taches/monde_antifer.md`, `monde_antifer_preparation.md` et son journal ; `docs/30_monde.md` § 7.4.1, 7.5.1, 7.8.1 ; `outils/monde_s57/squelette.py`, `fonds.py`, `navigation.py` ; `outils/monde_socle/telecharger.py`.
Documents utiles : journaux `monde_port_2000_*` ; plan du SHOM au niveau 10 sur Antifer (à prendre).

## 15/11/2026 — gel 1
- Squelette rendu par l'agent `monde_s57` (`journal/monde_antifer_squelette.md`), proposé à ETDEL avec 13 vues (`captures/monde_antifer/gel1/`), **validé par lui** avec les choix proposés ; cale du port de service entrée par la fiche (`journal/monde_antifer_cale.md`).
- Commit `2d970b0`, repère `antifer-gel-1`. Aucun push.
- Règle d'ETDEL du 15/11/2026 (§ 14.6) : tout le travail par des agents en Opus 5.5 à effort élevé ; `carte_mbtiles.py` et la liste `amers_3d/antifer.md`, faits par moi avant la règle : l'outil a été relu et rejoué par l'agent de la cale, la liste reste à relire à l'étape 7.
- **Pour l'étape 4** : garde de `fonds` sans Litto3D (l. 211–214) ; boîte du LiDAR HD à étendre à toutes les terres du rectangle (le RGE ALTI du décor est faux au pied des falaises) ; relevé de la carte à 6,2 m par pixel, fonds de 20 à 28 m ; bande d'estran à la limite Sud (22,5 m entre le trait du maître et celui d'OSM) ; fond du bassin du port de service à −3 m NM au pied de la cale, à confronter à la carte ; refaire `controle/squelette_port_service.png`.
- **Pour l'étape 6** : aides hors du contour à admettre par la fiche (A19 à A22, feux d'alignement, phare) ; feux d'alignement en `bcnspp` (changement de `navigation.py`) ; ducs-d'Albe de l'appontement (4 au SHOM, 6 visibles sur la BD ORTHO).

## 15/11/2026 — étape 4 lancée
- Préparation rendue (`journal/monde_antifer_fonds_preparation.md` et son complément), détaillée à ETDEL, qui retient tous les choix proposés : relevé de la carte donné par la fiche (voie B) ; chenal et zone d'évitage en fonds dragués à leur mention (24,0 et 24,7 m sur la carte), trapèze de l'appontement au fond mesuré ; objectif des isobathes entre relevé et carte : médiane sous 5 m, 95 % sous 13 m ; pied des ouvrages sans estran, tranche de 0 à 10 m ; port de service à 6,8 m par estime ; cale reprise ; relief hors du patch par le LiDAR HD étendu aux terres du rectangle.
- Deux tâches en parallèle, fichiers disjoints : `monde_antifer_fonds_outil` (`fonds.py`, LiDAR étendu, `relief_large` de la fiche, registre) et `monde_antifer_releve_outil` (`releve_carte.py` seul, par l'agent de la préparation). Ensuite : fiche (isobathes tracées, sondes, dragages, cale), chaîne complète, proposition du gel 2.

## 15/11/2026 — étape 4, première remise et corrections
- Outils rendus et relus : `fonds.py` (+28 / −8 : Litto3D facultatif, clé `[fonds].mesure_tranche_ouverte`, aperçus), `releve_carte.py` (+83 / −14 sans les espaces : relevé donné par la fiche, puis 5 lignes pour la clé `cales_hors_estran`) ; LiDAR HD du rectangle (167 Mo, `ign_lidar_hd_antifer_rectangle`, `relief_large`).
- Étape 4 rendue (`journal/monde_antifer_fonds.md`) : cellule de port conforme, cellule d'approche arrêtée dans `exporteur`. MNT mesuré par moi.
- **Décisions d'ETDEL sur la première remise** : isobathe 15 m abandonnée ; zone d'évitage gardée à sa mention ; sonde 13,6 employée et non témoin ; correctif de 2 lignes de `exporteur.py` accordé ; copies de contrôle de `controle\nonreg\` (66 Mo) supprimées par moi sur son accord (contenu regardé avant : copies seulement, aucun lien ; `etdel\cartes_shom` intact, 23 fichiers).
- Passe de corrections lancée (`monde_antifer_fonds_corrections.md`) : entonnoir du chenal sur ses tirets, sonde 13,6, `exporteur`, chaîne rejouée.

## 15/11/2026 — gel 2
- Passe de corrections rendue et relue (`journal/monde_antifer_fonds.md`), proposée à ETDEL avec six vues (`captures/monde_antifer/gel2/`), **gel 2 validé par lui**. Commit `1686b69`, repère `antifer-gel-2`. Aucun push.
- Outils partagés modifiés sur `chantier/antifer` depuis 7149c69 : `squelette.py`, `fonds.py`, `releve_carte.py`, `exporteur.py`, `telecharger.py` ; nouvel outil `carte_mbtiles.py`. Conflits possibles à la fusion avec `chantier/3D` et `chantier/seine`.
- **Limites dites à ETDEL au gel 2** : isobathes 10 et 20 de la cellule à 4,7 et 3,5 m en médiane du relevé (objectif 2 m), au pied de la digue ; fermeture de 352 m de l'entonnoir du chenal sans tirets ; côté Sud de l'entonnoir à 13,6 m des tirets ; marche de l'évitage (25,0 m) face aux postes (28 m) ; isobathe de 30 m tirée du fond mesuré ; miette de 5 m à la cale ; bord Sud à 3,75 m au plus du fond de la base.
- **À porter dans `docs/30_monde.md`** (en plus des listes plus haut) : relevé donné par la fiche (`bornes`, `isobathes`, `etiquettes`, `teintes`, `sorind`, contrôles bloquants) pour une carte trop grossière ; clé `cales_hors_estran` ; clé `[fonds].mesure_tranche_ouverte` et sa règle (300 m, 100 m) ; Litto3D facultatif ; `relief_large` par un LiDAR HD de toutes les terres du rectangle ; objectif des isobathes d'Antifer ; bande sans sonde à l'export ; tirage des témoins par l'ordre des sondes ; ne jamais poser de jonction vers `Monde\sources`.
- **Suite** : étape 5, maquette grise (`generer`, `donnees_moteur`, copie dans le `monde\antifer\` de Pytheas, scénario d'essai) : à détailler à ETDEL avant tout lancement.

## 15/11/2026 — étape 5, maquette grise
- Tâche `monde_antifer_maquette` confiée à un agent `monde_3d` ; rendue : contrôles du générateur tous passés, monde `cd91f2eb52b6`, 17 tuiles, copie dans `chantiers\geo_monde\monde\antifer\`, scénario `antifer_eflexer_maquette.toml`, serveur éprouvé 10 s. ETDEL a choisi le ferry E-Flexer.
- **Erreur de ma tâche, corrigée par l'agent à ma demande** : « l'entrée entre le musoir et A26 » est hors du chenal (A26 est la rouge du bord Nord) ; cap du scénario remis sur l'alignement à 127,5° vrai, deux vues recadrées.
- Reçu de la session de Port 2000 (demande d'ETDEL) : scénarios d'essai à ciel dégagé et visibilité maximale (déjà au scénario) ; cabine avec `--navire propre` ; poste instructeur lancé à la main depuis `chantiers\geo_monde` (serveur avec `--cle-fichier <chemin entier>`, puis `godot --path ..\monde_phileas res://instructeur/instructeur.tscn -- --serveur 127.0.0.1 --port-tcp 47300 --port-udp 47301 --cle-fichier <même chemin>`) : le Phileas à employer est `chantiers\monde_phileas`.
- **Pour l'étape 7** : un petit bâtiment de la BD TOPO sans hauteur prend au MNS celle d'une grue, d'un mât ou d'un arbre et sort en tour étroite ; la règle qui l'écarte s'écrit dans `outils/monde_s57/bati.py` sur `chantier/3D` : attendre qu'elle arrive ou la reprendre.

## 15/11/2026 — maquette validée en gris, échouage au quai
- **ETDEL valide la maquette grise** d'Antifer et demande de vérifier qu'Antifer n'a pas le souci des profondeurs le long du quai trouvé à Port 2000.
- Ce souci est décrit dans `.claude/taches/echouage_quai.md` (session principale de Pytheas) : la grille des fonds à 5 m est juste, mais `BathymetrieGrille.cotes` interpole entre la maille de quai et sa voisine en eau ; un navire à moins de 5 m d'un mur lit un fond qui remonte et se fige en « échouage ». Correction décidée par ETDEL côté Pytheas ; **je ne la trouve codée dans aucune copie de Pytheas** (`cote_terre` absent de `bathymetrie.py` dans `Pytheas`, `geo_monde`, `charge_manoeuvre`, `socle`, `ecdis`, `radar`, vu le 15/11/2026).
- Le défaut est dans le moteur, pas dans le monde : Antifer l'a donc a priori, et d'abord aux postes de l'appontement (blocs pleins à 13 m NM contre 32 m d'eau). Autre point : la correction du contact prévoit les faces de quai des `SLCONS` de catégorie 6, qu'Antifer n'a pas (appontement en catégorie 4).
- Tâche de mesure `monde_antifer_echouage_quai` confiée à un agent, en lecture seule.
- Reste à commiter sur ordre d'ETDEL : la table `[vues_3d]` de la fiche.

## 15/11/2026, soir — arrêt demandé par ETDEL (« on se stoppe dès qu'on peut »)
- **Commité** : gel 1 (`2d970b0`, `antifer-gel-1`), gel 2 (`1686b69`, `antifer-gel-2`), maquette grise validée (`aceb8f2`). Aucun push. Règle d'ETDEL : on commite quand il valide.
- **En vol à l'arrêt** : étape 6, tâche `monde_antifer_navigation` (agent `monde_s57`), qui modifie la fiche, le maître, `outils/monde_s57/navigation.py` et, en dernier, `chantiers\geo_monde\monde\antifer\`. Rien de cela n'est commité ni validé. On la laisse finir, on ne lance rien d'autre.
- **À reprendre** : relire le compte rendu de l'étape 6 (`journal/monde_antifer_navigation.md`), rejouer `navigation antifer` sans `--ecraser`, regarder les vues, proposer le gel 3 à ETDEL (aides admises hors du contour, postes en propositions, feux F.Vi listés) ; puis étape 7 (terre : amers d'après `amers_3d/antifer.md` à relire, bâti avec la règle des tours étroites de `chantier/3D`, port), étapes 8 à 12.
- **Ouvert côté Pytheas** : échouage au quai (demande déposée dans la note partagée `antifer.md`) ; la carte marine ne s'affiche pas sur un monde de Monde (`carte_monde.md`).
- **À porter dans `docs/30_monde.md`** : les listes de ce journal (sections du 15/11/2026).

## 15/11/2026, fin de séance
- Étape 6 rendue et relue (`journal/monde_antifer_navigation.md`), **gel 3 proposé, non validé** : ETDEL dit « on voit ça plus tard ». **Rien de l'étape 6 n'est commité** : `config/zones/antifer.toml`, `maitres/antifer/maitre.gpkg` et `outils/monde_s57/navigation.py` sont modifiés dans la copie de travail (HEAD `aceb8f2`). Ne rien jeter.
- Vues du gel 3 : `captures\monde_antifer\gel3\`. Monde avec balisage recopié dans `chantiers\geo_monde\monde\antifer\` (version `0bf391f841fe`).
- **À la reprise** : (1) faire trancher par ETDEL les six points du gel 3 (postes, tête des ducs-d'Albe, feu de secours, feux F.Vi, sommet du phare, hauteur des feux de l'alignement) ; (2) corriger le palier de 10 m sous l'obstruction `ANT-OBSTRN-0002` (fond à la cote de l'obstruction, § 7.6.4), ce qui touche le fond du gel 2 comme l'étape 6 en a le droit ; (3) porter le correctif de 3 lignes de l'`exporteur` (6d2ed72) pour la cellule d'approche ; (4) sur sa validation : commit et repère `antifer-gel-3` ; (5) étape 7.
