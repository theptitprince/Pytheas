<!-- ETDEL © 2026 — compte rendu de la tâche collecte_ports, secteur nord (frontière belge à la baie de Somme) -->
# Collecte des ports de commerce, secteur nord (17/12/2026)

## État pour une reprise
Tous les ports de la liste ont leur fiche, leurs vues, leur `carte.tif`, leur ligne au registre et leur contrôle (sections 1 à 5), commités sur `chantier/collecte_nord`.

| Port | Niveau, pas | Vues | Jeu aux sources (`telechargements\`) | Contrôle | Reste |
|---|---|---|---|---|---|
| Dunkerque | 9, 2,5 m (niveau 10 agrandi) ; approches 7, 10 m | 53 + 20 | `shom_raster_marine_dunkerque_2_5m`, `shom_raster_marine_approches_calais_dunkerque_10m` | fait | nota de la 7057 (cartouche hors des vues) ; passe de Zuydcoote à l'Est de 664 900 Lambert-93 : non servie |
| Calais | 10, 1 m (cartouche A de la 7258) ; approches 7, 10 m | 39 + approches communes | `shom_raster_marine_calais_1m`, `shom_raster_marine_approches_calais_dunkerque_10m` | fait | nota de la 7258 |
| Boulogne-sur-Mer | 10, 1 m (7247) ; approches 7, 10 m | 32 + 6 | `shom_raster_marine_boulogne_1m`, `shom_raster_marine_approches_boulogne_10m` | fait | nota de la 7247 |
| Gravelines (décor) | 9, 2,5 m | 5 | `shom_raster_marine_gravelines_2_5m` | fait | rien |
| Saint-Valery-sur-Somme, baie de Somme (décor) | 7, 10 m | 1 | `shom_raster_marine_baie_de_somme_10m` | fait | niveaux 8 à 10 refusés (404) sur la baie à 20 h 33 alors que Dunkerque servait de nouveau le niveau 9 : sans doute non servis ; un dernier essai un autre jour suffira à le confirmer |

Compléments demandés par l'orchestrateur le 17/12/2026 au soir (ETDEL : zone fine pour Dunkerque, Calais et Boulogne-sur-Mer ; Gravelines et Saint-Valery-sur-Somme en décor) : numéros des cartes, carte 7247 et approches, **faits** (section 6). Suivant : rien dans le secteur ; seuls restent les nota des cartes (cartouches hors des vues).
Scripts de séance et aides de la page copiés hors du dépôt dans le dossier de notes partagé de l'orchestrateur, sous-dossier `collecte_nord_scripts` (`grille2.py`, `decoder.py`, `ranger.py`, `controle.py`, `positions.py`, `ecarts.py`, `registre_ligne.py`, `shom_points.py`, `helpers_page.js`, en-têtes et journaux d'emprises).
À purger par l'orchestrateur : captures de la carte restées dans le dossier `tool-results` de cette session (`mcp-Claude_Browser-blob-*`) : vues d'ensemble, essais de niveaux, vues écartées 230, 231 et 402, et le PDF du répertoire de l'OHI (`webfetch-*.pdf`) ; aucune n'est au dépôt.
Méthode (pour refaire de même) : page `.../MapServer?f=jsapi` ; carte de la page récupérée en enveloppant les méthodes de `esri/kernel` `Map.prototype` ; vue à 800 × 730 (carte de 776 × 657, rectangle `[12, 48, 776, 657]` contrôlé par `getBoundingClientRect`) ; `centerAndZoom`, attente de toutes les dalles chargées puis 2,5 s, **refus si une dalle est en erreur** (le jeton de la page expire : recharger la page) ; marque binaire posée dans l'en-tête de la page, hors de la carte, lue par script pour apparier chaque capture du navigateur (`tool-results\mcp-Claude_Browser-blob-*.jpg`) à sa vue ; emprise de chaque vue donnée par la page (`map.extent`, Lambert-93). Scripts de séance (non versionnés) : grille, décodage de la marque, rangement et `source.toml`, contrôle (`controle\ensemble.png`, `controle\recalage.png` sur le Balisage maritime du SHOM, GPKG), positions lues.

## Liste des ports de commerce du secteur (source : Pub 191)
Source : NGA, *Sailing Directions (Enroute)* Pub. 191, *English Channel*, secteur 6 « France — North Coast — Dover Strait — Cap d'Antifer to the Belgian Frontier » (`msi_nga_pub191` au registre, `Pub191bk.pdf`), paragraphes cités. Ordre : du plus important au moindre, d'après la Pub 191.

| Rang | Port | Pub 191 (§, n° World Port Index) | Ce qu'en dit la Pub 191 | Classement retenu (§ 7.5.2) |
|---|---|---|---|---|
| 1 | Dunkerque (Port Est et Port Ouest) | § 6.22, WPI 35730 | « a large commercial port » ; le complexe va de Gravelines à la vieille ville, environ 10 milles | commerce |
| 2 | Calais | § 6.17, WPI 35750 | « the most important port for cross-channel ferry traffic », « extensive facilities for commercial shipping » | commerce |
| 3 | Boulogne-sur-Mer | § 6.15, WPI 35760 | rouliers jusqu'à 146 m, navires de commerce (Darse Sarraz Bournet, quai de l'Europe) | commerce |
| 4 | Gravelines | § 6.20, WPI 35740 | « small port », « fishing vessels, coasters, and pleasure craft » | décor (question 56 de `docs/30_monde.md`, 23/11/2026) : collecte seulement si le temps le permet |
| 5 | Saint-Valery-sur-Somme (et canal de la Somme jusqu'à Abbeville) | § 6.12, WPI 35790 | « small commercial vessels and recreational craft » ; canal de la Somme : 45 m, 3,4 m de tirant d'eau | décor (question 56) : idem |

Écartés par la Pub 191 (pêche et plaisance seulement) : Le Crotoy (§ 6.12), Étaples (§ 6.13). Wimereux et Ambleteuse n'y sont que des repères de côte (§ 6.15).

## 1. Dunkerque — fait le 17/12/2026

### Fiche de collecte
**Cartes du SHOM.** D'après le *Répertoire des cartes papier recommandées* du SHOM (version 1.12 du 13/08/2021, publié par l'OHI, `France_BackUp_August2021_v1.12.pdf`, lu le 17/12/2026) : **7057 « Port de Dunkerque », 1:20 000** (INT 1482) ; côtières 6735 (1:150 000, « Pas de Calais — De Boulogne-sur-Mer à Zeebrugge, estuaire de la Tamise ») et 6824 (1:152 000, « Du Cap d'Antifer au Cap Gris-Nez — De Newhaven à Dover ») ; d'approche 6651 (1:43 100), 7424 (1:73 900), 7323 (1:74 300), 7416 (1:75 000), dont les titres sont « De Calais à Dunkerque », « Pas de Calais — De Calais à Dunkerque et de Dover à North Foreland », « Pas de Calais — De Boulogne-sur-Mer à Calais et de Dungeness à Dover », « Abords Sud de Boulogne-sur-Mer — du Tréport à Boulogne-sur-Mer » : l'extraction du PDF ne permet pas d'apparier sûrement chaque titre à son numéro. Répertoire de 2021 : éditions à confirmer au catalogue actuel. Les vues du service ne portent pas le cartouche : numéro de la carte servie non lu sur la page. Collection d'ETDEL : `01-LeTreport-Belgique-SHOM.mbtiles` (mise à jour du 11/11/2025, niveaux 11 à 17), non consultée pour la fiche.
**Classement.** Pub 191, § 6.22 : « a large commercial port », complexe de Gravelines à la vieille ville. Port de commerce : Port Ouest (avant-port Ouest, darse Méthanier, bassin de l'Atlantique, darse de la Manche, terminal ferry) et Port Est (avant-port Est, écluses Charles-de-Gaulle, Watier, Trystam, bassin maritime, bassin de Mardyck, darses 1 à 6, bassin de l'évolution), d'après les vues de la carte.
**Port de marée et niveaux.** SHOM, RAM 2025 (`shom_ram`, `RAM.csv`), site « Dunkerque » (51,05° N, 2,366667° E) : PHMA 6,48 m, PMVE 6,05, PMME 5,00, NM 3,24, BMME 1,50, BMVE 0,60, PBMA −0,01 (m au-dessus du ZH) ; ZH à −2,693 m IGN69 (rattachement IGN 2013). Sites voisins sans rattachement : « Dunkerque Ouest » (51,0225° N, 2,180833° E) PMVE 6,40, NM 3,43, BMVE 0,60 ; « Gravelines » PMVE 6,50, NM 3,49, BMVE 0,65.
**Amers remarquables et feux portés par la carte** (lus sur les vues ; position pointée à l'œil sur la capture, convertie depuis l'emprise donnée par la page ; caractères et hauteurs tels qu'écrits sur la carte ; écart au feu le plus proche du Balisage maritime du SHOM : 1 à 8 m, médiane 5 m, pour les 14 feux du tableau) :

| Objet | Vue | Position lue (WGS84) |
|---|---|---|
| Feu de la jetée Ouest du Port Est, tour « TOUR TOWER (41) », Fl(2)G.6s35m10M | 23 | 51° 03,63' N, 2° 20,97' E |
| Feu de la jetée Est du Port Est, Fl(2)R.6s12m10M | 24 | 51° 03,59' N, 2° 21,21' E |
| Phare de Dunkerque, « PHARE LIGHTHOUSE Fl(2)10s59m26M » | 24 | 51° 02,93' N, 2° 21,87' E |
| Feu Fl.G.4s10m6M (Q par brume), avant-port Est | 23 | 51° 03,36' N, 2° 20,79' E |
| Feux directionnels « Dir.F.Vi.10m », avant-port Est | 23 | 51° 03,12' N, 2° 21,06' E |
| Feu de la jetée du Clipon (Port Ouest), Fl(4)R.15s25m10M, brume Fl(4)15s20M | 29 | 51° 02,64' N, 2° 09,79' E |
| Feu de la jetée du Dyck (Port Ouest), Fl(4)G.15s24m10M | 29 | 51° 02,26' N, 2° 09,80' E |
| Feu directionnel Dir Q.Y.28m10M (darse Méthanier) | 30 | 51° 02,34' N, 2° 11,71' E |
| Feu directionnel Dir Q.Y.23m3M (darse Méthanier) | 30 | 51° 02,32' N, 2° 11,58' E |
| Feu directionnel Dir Fl.4s15m20M (Port Ouest, antérieur) | 43 | 51° 01,67' N, 2° 11,93' E |
| Feu directionnel Dir Fl.4s29m20M (Port Ouest, postérieur) | 44 | 51° 01,51' N, 2° 12,37' E |
| Feu directionnel Dir Oc(2)6s12m17M (bassin de l'Atlantique) | 55 | 50° 59,80' N, 2° 11,06' E |
| Feux Iso.4s8m et Iso.4s10m (digue du Braek) | 23, 22 | 51° 03,30' N, 2° 19,69' E ; 51° 03,33' N, 2° 19,57' E |
| Radar, cote (52), Port Est | 33 | 51° 02,51' N, 2° 15,23' E |
| Beffroi « (73) BELFRY », hôtel de ville « (79) TOWN HALL », immeuble « (85) BUILDING » | 38 | 51° 02,15' N, 2° 22,58' E ; 51° 02,26' N, 2° 22,61' E ; 51° 02,30' N, 2° 22,68' E |
| Cheminées de la centrale de Gravelines, cote (63) | 49 | 51° 00,79' N, 2° 07,94' E (Ouest) ; 51° 00,97' N, 2° 08,29' E (Est) |

Aussi lus : profondeurs entretenues 19,0 m (chenal Ouest), 18,0 m (entrée du Port Ouest), 17,2 m (bassin de l'Atlantique), 15,0 m (darse Méthanier), 14,3 m (chenal Brocquaire), 12 m (bassin d'évitage Est, bassin de Mardyck), 13,5 m (écluse Charles-de-Gaulle), « voir nota » non lus (cartouche hors des vues) ; balisage du chenal DW13 à DW30, E1, E2 ; bouée de courant WB « Iso.4s&2Iso.4s(vert) ».
**Sources ouvertes déjà au registre sur place :** RGE ALTI 25 m (`ign_rge_alti_flandre_25m`), Copernicus DEM (`copernicus_dem_glo30_flandre`), EMODnet (`emodnet_bathymetrie_flandre`), HOMONIM (`shom_homonim_atlantique`), OSM Nord-Pas-de-Calais (`osm_geofabrik_nord_pas_de_calais`), Balisage maritime du SHOM (`shom_balisage` ; 137 aides flottantes dans la boîte, dans `balisage.json` du monde `manche`), épaves (`shom_epaves`), RAM (`shom_ram`), zone de base `base_dunkerque` (fiche `config/zones/base_dunkerque.toml`, RGE ALTI 5 m par dalles).
**Manquent :** LiDAR HD de l'IGN (seul Calais est au registre, `ign_lidar_hd_calais`) ; Litto3D (le jeu `shom_litto3d_nhdf` ne couvre que la Seine, Le Havre, Touques, Orne, Dives) ; BD TOPO sur Dunkerque (seuls `ign_bdtopo_amers` et `ign_bdtopo_port_calais`) ; numéro de la carte servie et ses nota ; plan de port à plus grande échelle que 1:20 000 (aucun au répertoire de 2021).

### Vues et assemblage
- 53 vues au niveau 9 (2,5 m par pixel, 1:9 449), carte de 776 × 657 pixels, emprises données par la page (Lambert-93), grille de 1 750 × 1 475 m (recouvrement de 76 × 67 pixels). Chaque capture porte une marque binaire dans l'en-tête de la page (hors de la carte), lue par script pour l'apparier à sa vue : les noms de fichier du navigateur ne suivent pas l'ordre des prises.
- **Niveau 10 = agrandissement** (lettrage environ 2,5 fois plus grand qu'au niveau 9 à l'avant-port Est) : niveau 9 retenu. Avec une carte au 1:20 000, le niveau 9 est déjà un agrandissement d'environ deux fois, net et lisible.
- **À l'Est de 2° 22' E environ** (vue 13 et bord Est des vues 12, 25, 38, 47 ; limite magenta sur la carte), la page sert une carte à plus petite échelle, agrandie : Malo-les-Bains et la passe de Zuydcoote ne sont pas au 1:20 000.
- Rangé : `_SAUVEGARDE_SOURCES_SIMU\sources_monde\telechargements\shom_raster_marine_dunkerque_2_5m\` (`vues\vue_01.jpg` à `vue_55.jpg` sans 26 ni 39, `source.toml`, `carte.tif`, `controle\`). `carte.tif` : 9 200 × 4 080 pixels de 2,5 m, boîte Lambert Manche 740 600 à 763 600, 643 800 à 654 000, 60,3 % couverts (enveloppe des vues ; le Sud de la boîte, à terre, n'est pris que sous les bassins).
- Registre : ligne `shom_raster_marine_dunkerque_2_5m` ajoutée en fin de fichier (53 fichiers, 3 645 396 octets, empreinte calculée comme `outils.monde_socle.registre`).
- Emprise couverte : du Port Ouest (x 636 830 Lambert-93) au Port Est (658 020), de la côte et des bassins jusqu'au chenal d'accès et au banc Snouw (y 7 108 996). **Non prises** : chenal d'approche au large au Nord du banc Snouw et au Nord-Ouest (Dyck), passe de Zuydcoote vers la Belgique (carte à petite échelle), canaux intérieurs au Sud des bassins.

### Contrôle (`controle\ensemble.png`, `controle\recalage.png`)
- Vue d'ensemble regardée : aucune couture visible entre les 53 vues ; aucun habillage de la page (boutons, mention) dans la carte.
- Recalage sur 36 aides du Balisage maritime du SHOM (`shom_balisage`, GPKG : 138 aides fixes et 44 flottantes dans la carte ; balises cardinales et latérales, feux de jetée et de bouée) : 31 croix au centre du symbole à 1 pixel (2,5 m) près ; SHOM-LIGHTS-00183 à environ 4 m ; trois feux de la base (SHOM-LIGHTS-00149, 00150 sur la digue du Braek, 00356) sans symbole dessiné à leur position. Un premier contrôle sur les 36 bouées lumineuses de `balisage.json` du monde `manche` avait donné 34 croix au rond du symbole à 2,5 m près, BFLA-LIGHTS-0037 à environ 15 m et BFLA-LIGHTS-0053 à environ 22 m (bouées).

## 2. Calais — fait le 17/12/2026

### Fiche de collecte
**Cartes du SHOM.** Répertoire du SHOM de 2021 (même source que Dunkerque) : **7258 « Abords de Calais », 1:15 000** (INT 1483) ; côtières 6735 et 6824 et cartes d'approche 6651, 7424, 7323, 7416 (voir Dunkerque). Sur le service, le niveau 10 sert à Calais un **plan du port** (lettrage à sa taille, cadre magenta d'un cartouche autour du port intérieur), alors que les niveaux 7 à 9 n'y montrent qu'une carte à plus petite échelle agrandie (vu le 17/12/2026) : le numéro et l'échelle de ce plan ne sont pas lus (cartouche hors des vues).
**Classement.** Pub 191, § 6.17 : « the most important port for cross-channel ferry traffic », « extensive facilities for commercial shipping ». Commerce : avant-port (profondeur entretenue 9,0 m), grand bassin Général de Gaulle (8,50 m, zone d'évitage 8,0 m, postes rouliers et poste NGV au fond), bassin Henri Ravisse (9,0 m, postes RoRo E1 à E3 et 1 à 9), arrière-port (7,2 m, quai de marée, quai de la gare maritime), bassin Carnot (« 5,8 m, hauteur d'eau indicative », derrière l'écluse Carnot) ; bassin de l'Ouest, bassin des Chasses, bassin du Paradis et canaux : plaisance, pêche ou canal, d'après la carte (classement de détail à faire à la fiche de zone).
**Port de marée et niveaux.** RAM 2025, site « Calais » (50,969333° N, 1,8675° E) : PHMA 7,90 m, PMVE 7,30, PMME 6,05, NM 4,03, BMME 2,05, BMVE 0,80, PBMA 0,19 (m au-dessus du ZH) ; ZH à −3,459 m IGN69 (rattachement IGN 2016).
**Amers remarquables et feux portés par la carte** (même méthode ; écart au feu le plus proche du Balisage maritime du SHOM : 0,3 à 2,7 m pour 12 feux, 11,5 m pour B4) :

| Objet | Vue | Position lue (WGS84) |
|---|---|---|
| Feu de la jetée Est (« Tour radar »), Q(9)15s12m10M, brume Fl(2)6s | 117 | 50° 58,39' N, 1° 50,46' E |
| Feu de la jetée Ouest, Iso.G.3s12m9M, brume Fl.5s, cloche 5s | 124 | 50° 58,24' N, 1° 50,40' E |
| Phare de Calais, Fl(4)15s59m (portée non lue sur la vue) | 135 | 50° 57,68' N, 1° 51,22' E |
| Feu de tête de la digue des Ridens (digue du Nord), Fl(4)8s(occas), brume | 118 | 50° 58,65' N, 1° 50,72' E |
| Feux du grand bassin : B1 Fl.G.4s, B2 Fl.R.4s, B3 Fl(2)G.6s, B4 Fl(3)R.12s, B5 Fl(3)G.12s, B6 Fl.R.4s | 118, 119, 112, 113 | B1 50° 58,49' N, 1° 50,80' E ; B2 50° 58,61' N, 1° 50,73' E ; B3 50° 58,61' N, 1° 51,25' E ; B4 50° 58,90' N, 1° 51,81' E ; B5 50° 58,62' N, 1° 51,67' E ; B6 50° 58,88' N, 1° 52,16' E |
| Feu directionnel Dir WRG.15m12M (racine de la digue des Ridens) ; secteurs F.R, Al.RW, F.W, Al.GW, F.G dessinés | 113 | 50° 58,92' N, 1° 52,39' E |
| Feu directionnel Dir WG.12m (jetée Est) ; secteurs F.W, Al.WG, F.G dessinés dans l'avant-port | 125 | 50° 58,25' N, 1° 51,19' E |
| Feu LFl(4)30s, corne Horn(4)30s (quai de marée) | 131 | 50° 58,05' N, 1° 50,82' E |
| Silos (56) et (38) | 126 | 50° 58,25' N, 1° 51,52' E ; 50° 58,21' N, 1° 51,54' E |
| Église Notre-Dame Sp(66) ; hôtel de ville Sp(84) | 135, 138 | 50° 57,49' N, 1° 51,19' E ; 50° 57,17' N, 1° 51,26' E |
| Tours (41) et (43) ; immeubles (51), (41), (35) | 135, 138, 133, 130, 134 | (41) 50° 57,54' N, 1° 50,97' E ; (43) 50° 57,23' N, 1° 50,82' E ; (51) 50° 57,67' N, 1° 49,94' E ; (41) 50° 57,81' N, 1° 50,64' E ; (35) non relevé |

**Sources ouvertes déjà au registre :** LiDAR HD de l'IGN, MNS et MNT à 0,5 m sur le port (`ign_lidar_hd_calais`), BD TOPO du port (`ign_bdtopo_port_calais`), RGE ALTI de la zone de base `base_calais`, OSM Nord-Pas-de-Calais, EMODnet (`emodnet_bathymetrie_pas_de_calais`), atlas de courants (`shom_atlas_courants_2d_pas_de_calais`), Balisage maritime (`shom_balisage`), épaves, RAM.
**Manquent :** Litto3D sur Calais ; numéro, échelle et nota du plan servi au niveau 10 ; vues au large de l'avant-port au-delà de 616 500 Lambert-93 (le chenal d'accès Ouest et la bouée CA6 n'y sont qu'à moitié).

### Vues et assemblage
- 39 vues au niveau 10 (1 m par pixel), grille de 700 × 590 m (recouvrement de 76 × 67 pixels), numérotées 101 à 139, même marque d'appariement. Au large (vues 101 à 107, Ouest des vues 108, 115, 122) le niveau 10 n'est qu'une carte agrandie (grands lettrages « RIDENS DE LA RADE »).
- Rangé : `telechargements\shom_raster_marine_calais_1m\` (`vues\vue_101.jpg` à `vue_139.jpg`, `source.toml`, `carte.tif`, `controle\`). `carte.tif` : 5 100 × 4 400 pixels de 1 m, boîte Lambert Manche 720 900 à 726 000, 638 300 à 642 700, 73,9 % couverts.
- Registre : ligne `shom_raster_marine_calais_1m` en fin de fichier.

### Contrôle
- Vue d'ensemble regardée : raccords sans couture ; aucun habillage de la page dans la carte ; le cadre magenta du cartouche du port intérieur passe dans la carte (c'est la carte, pas la page).
- Recalage sur 36 aides du Balisage maritime du SHOM (`shom_balisage`, GPKG, couches `lights`, `bcnlat`, `bcncar`, positions converties en Lambert Manche) : 28 croix sur le centre de l'étoile ou du rond du symbole à 1 ou 2 m près ; SHOM-LIGHTS-02770 à environ 5 m ; 6 balises latérales (`bcnlat` 00102, 00666, 00796, 00940, 03604, 03804) sans symbole à leur position, dont deux à 5 à 8 m d'un point « pieux » de la carte : objets de la base que la carte ne dessine pas à cet endroit.

## 3. Boulogne-sur-Mer — fait le 17/12/2026

### Fiche de collecte
**Cartes du SHOM.** Le répertoire du SHOM de 2021 ne cite pour Boulogne que les cartes d'approche (7416 « Abords Sud de Boulogne-sur-Mer — du Tréport à Boulogne-sur-Mer », 1:75 000, si l'appariement titre-numéro est bon ; 6735 et 6824 côtières). Une carte « 7247 Port de Boulogne-sur-Mer, 1:10 000 » n'est donnée que par un revendeur trouvé en recherche (non vérifié au catalogue du SHOM). Sur le service, comme à Calais, le niveau 10 sert un **plan du port** et les niveaux 7 à 9 une carte plus petite agrandie (vu le 17/12/2026) ; numéro du plan non lu.
**Classement.** Pub 191, § 6.15 : port de commerce et rouliers (« Ro-ro vessels up to 146m in length and 8.5m » de tirant d'eau), darse Sarraz-Bournet et quai de l'Europe. Commerce, d'après la carte : rade Carnot (profondeurs entretenues 7,0 m et 5,5 m), darse Sarraz-Bournet (7,0 m ; quai de l'Europe 10,0 m ; postes rouliers, Hub-Port 9,0 m), avant-port (postes RoRo, gare maritime), bassin Loubet (5,0 m, derrière l'écluse Loubet ; pêche) ; bassin Napoléon (3,5 m), bassin Frédéric Sauvage, port de plaisance : plaisance ; bassin de retenue de la Liane : retenue. Classement de détail à la fiche de zone.
**Port de marée et niveaux.** RAM 2025, site « Boulogne-sur-Mer » (50,72745° N, 1,5777° E) : PHMA 9,67 m, PMVE 9,00, PMME 7,30, NM 5,00, BMME 2,70, BMVE 1,15, PBMA 0,39 (m au-dessus du ZH) ; ZH à −4,382 m IGN69 (rattachement IGN 2016).
**Amers remarquables et feux portés par la carte** (même méthode ; écart au feu le plus proche du Balisage maritime du SHOM : 1,0 à 3,4 m pour 8 feux, 10 et 13 m pour RC1 et RC2) :

| Objet | Vue | Position lue (WGS84) |
|---|---|---|
| Feu du musoir de la digue Carnot, Fl(2+1)15s25m19M | 207 | 50° 44,44' N, 1° 34,06' E |
| Feu du musoir de la digue Nord, Fl(2)R.6s10m7M | 203 | 50° 44,71' N, 1° 34,19' E |
| Feux RC1 Fl.G.4s et RC2 Fl(2)R.6s (rade Carnot) | 215, 216 | 50° 43,94' N, 1° 34,45' E ; 50° 43,89' N, 1° 34,74' E |
| Feux de la jetée Ouest Iso.G.4s8m5M et de la jetée Est Oc(2)R.6s8m6M (darse Sarraz-Bournet) | 215, 222 | 50° 43,67' N, 1° 34,50' E ; 50° 43,65' N, 1° 34,67' E |
| Feux des jetées Sud-Ouest Q.G.17m5M et Nord-Est Q.R.11m7M (entrée de l'avant-port) | 216, 217 | 50° 43,90' N, 1° 35,12' E ; 50° 43,91' N, 1° 35,24' E |
| Feu F.G.4m5M (avant-port) | 217 | 50° 43,70' N, 1° 35,67' E |
| Feu de direction F.R.44m11M (quai Gambetta) | 224 | 50° 43,54' N, 1° 36,08' E |
| Tour Vigie (42) ; radar (31) ; CG (77) au fort de la Tour d'Odre | 217, 226, 218 | 50° 43,76' N, 1° 35,31' E ; 50° 43,25' N, 1° 34,07' E ; 50° 43,95' N, 1° 35,95' E |

Aussi lus : feux éteints F.R.23m13M (môle Ouest) et F.G.16m8M (épi), éolienne (111) sur le môle Ouest, cathédrale non vue dans l'emprise (Pub 191 : dôme de 142 m, hors des vues).
**Sources ouvertes déjà au registre :** zone de base `base_boulogne` (RGE ALTI, OSM, HOMONIM), EMODnet Pas de Calais, atlas de courants, Balisage maritime, épaves, RAM. **Manquent :** LiDAR HD, BD TOPO et Litto3D sur Boulogne ; numéro et nota du plan servi.

### Vues et assemblage
- 34 vues au niveau 10 (numéros 201 à 234), 32 gardées : 230 et 231, au Sud de la Liane, ne sont qu'une carte agrandie, hors du plan, écartées. Grille de 700 × 590 m.
- Rangé : `telechargements\shom_raster_marine_boulogne_1m\` (`vues\`, `source.toml`, `carte.tif`, `controle\`). `carte.tif` : 5 200 × 4 200 pixels de 1 m, boîte Lambert Manche 703 100 à 708 300, 611 000 à 615 200, 62,9 % couverts. Registre : ligne `shom_raster_marine_boulogne_1m`.
- Non pris : approches au large de la digue Carnot au-delà de 597 100 Lambert-93, rade d'Ambleteuse, côte du Portel.

### Contrôle
- Vue d'ensemble regardée : raccords sans couture, sans habillage de la page.
- Recalage sur 36 aides du Balisage maritime du SHOM (feux, balises, amers) : 33 croix au centre du symbole à 1 ou 2 m près ; SHOM-BCNLAT-00655 à environ 9 m (à côté d'un feu voisin), SHOM-LNDMRK-00583 (calvaire) à environ 6 m, SHOM-LNDMRK-04005 à environ 8 m.

## 4. Gravelines (décor) — fait le 17/12/2026

### Fiche de collecte
**Cartes.** Même carte que Dunkerque : le cadre magenta de la carte porte « 705… » à son coin Sud-Ouest (vue 304), cohérent avec la 7057 au 1:20 000 du répertoire de 2021 ; à l'Ouest de ce cadre la page sert une carte plus petite agrandie. Niveau 9 retenu comme à Dunkerque.
**Classement.** Pub 191, § 6.20 : « small port », pêche, caboteurs et plaisance ; avant-port à l'embouchure de l'Aa et bassin Vauban (à flot). Classé en décor (`docs/30_monde.md`, question 56, 23/11/2026) ; la carte ne montre au bassin Vauban qu'un port de plaisance et des pontons, et au chenal (anse des Espagnols) des balises No1 à No10.
**Marée.** RAM 2025, site « Gravelines » (51,016667° N, 2,1° E, sans rattachement) : PHMA 6,96 m, PMVE 6,50, PMME 5,35, NM 3,49, BMME 1,60, BMVE 0,65, PBMA 0,05 (m au-dessus du ZH).
**Feux et amers lus (écart au Balisage maritime : 2 à 4 m) :** feu de la jetée Ouest Fl(2)WG.6s9m (secteurs W.4M et G.4M) 51° 00,94' N, 2° 05,50' E ; feu de la jetée Est Fl(3)R.12s9m4M 51° 00,93' N, 2° 05,65' E ; cardinale Est VQ.6m1M 51° 01,00' N, 2° 05,58' E ; ancien phare (29) 51° 00,24' N, 2° 06,55' E ; flèche (46) 51° 00,25' N, 2° 06,80' E (vues 301 et 303). Sources ouvertes : celles de Dunkerque (zone de base `base_dunkerque`) ; manquent LiDAR HD et BD TOPO.

### Vues, assemblage, contrôle
- 5 vues au niveau 9 (numéros 301 à 305), `telechargements\shom_raster_marine_gravelines_2_5m\` ; `carte.tif` 1 600 × 1 880 pixels de 2,5 m, boîte Lambert Manche 739 200 à 743 200, 642 100 à 646 800, 75,1 % couverts ; ligne au registre. Elle se raccorde à l'Ouest de celle de Dunkerque (vues 40 et 48 de Dunkerque recouvrent l'Est de la 301).
- Ensemble regardé : sans couture ni habillage. Recalage sur 24 aides fixes du Balisage maritime du SHOM : 20 au centre du symbole à 1 pixel (2,5 m) près ; les quatre feux de l'anse des Espagnols (`bcnlat` 02198, 02700, `lights` 03892, 03893) à 6 à 8 m du centre de l'étoile.

## 5. Saint-Valery-sur-Somme et baie de Somme (décor) — fait le 17/12/2026, au niveau 7 seulement

### Fiche de collecte
**Cartes.** Aucune carte de port de la baie de Somme au répertoire du SHOM de 2021 (approche 7416, si l'appariement est bon). Sur le service, le 17/12/2026, seul le niveau 7 (10 m par pixel, 1:37 795) s'est affiché sur la baie ; les niveaux 8, 9 et 10 n'y ont rendu que des dalles en erreur (404). Vers 20 h 28, le niveau 9 a aussi refusé ses dalles à Dunkerque (404, alors que le niveau 7 s'affichait ; un rechargement de la page n'y a rien changé, à la différence des refus 403 d'un jeton expiré, guéris en rechargeant) ; à 20 h 33 le niveau 9 servait de nouveau à Dunkerque, tandis que la baie de Somme refusait toujours les niveaux 8 et 9 (toutes les dalles en 404, trois essais). Le service ne paraît donc rien servir de plus fin que le niveau 7 sur la baie. À l'Est de Saint-Valery (écluse et canal de la Somme), la page ne sert rien même au niveau 7 (vue 402, blanche à droite, écartée).
**Classement.** Pub 191, § 6.12 : « small commercial vessels and recreational craft » ; canal de la Somme vers Abbeville : écluse de 260 × 50 m ouverte 2 à 3 heures par marée, seuils à 5 et 5,3 m au-dessus du zéro, navires de 45 m, 8 m de large, 3,4 m de tirant d'eau. Classé en décor (`docs/30_monde.md`, question 56 ; le raccord 9/258/173 a laissé le fond de la baie à la tranche de la carte, question 61). La carte au niveau 7 montre le chenal balisé du Hourdel à Saint-Valery, le port de plaisance de Saint-Valery et Le Crotoy (plaisance, bassin des chasses).
**Marée.** RAM 2025 (`RAM.csv`), sites de la baie, seules PMVE et PMME données (m au-dessus du ZH) : « Saint-Valery-sur-Somme » (50,183333° N, 1,616667° E, sans rattachement) PMVE 10,35, PMME 8,25 ; « Le Crotoy » (50,216667° N, 1,633333° E) PMVE 10,35, PMME 8,25, rattaché (IGN 1989, RF_Ref 7,764 m) ; « Le Hourdel » PMVE 10,25, PMME 8,15. Niveau moyen et basses mers non donnés ; site complet le plus proche : « Cayeux-sur-Mer » (50,183333° N, 1,483333° E) PHMA 10,58, PMVE 9,85, PMME 8,00, NM 5,49, BMME 3,00, BMVE 1,20, PBMA 0,42 (sans rattachement).
**Feux et amers lus (vue 401, pixel de 10 m ; écart au Balisage maritime : 7,5 et 9,4 m pour Le Hourdel et Le Crotoy, 28 et 29 m pour les deux feux de Saint-Valery) :** phare du Hourdel Oc(3)WG.12s19m, corne Horn(3)30s 50° 12,90' N, 1° 34,00' E ; feu du Crotoy Oc(2)R.6s8M 50° 12,88' N, 1° 37,39' E ; tour (39) du Crotoy 50° 13,26' N, 1° 37,85' E ; feux du chenal Fl.G.2,5s, Fl(2)G.6s, Fl(3)G.12s, Fl(4)G.15s (Cap Hornu) ; Iso.G.4s9M 50° 11,40' N, 1° 37,63' E ; Fl.R.4s9M 50° 11,16' N, 1° 38,62' E ; cote (44) au Sud de Cap Hornu.
**Sources ouvertes :** zone de base de la tuile 9/258/173 (raccord `monde_raccord_258_173.md`), OSM Picardie, HOMONIM, Balisage maritime, RAM. **Manquent :** carte plus fine que le niveau 7, LiDAR HD, Litto3D, hauteurs découvrantes de la baie.

### Vue, assemblage, contrôle
- 1 vue au niveau 7 (numéro 401), `telechargements\shom_raster_marine_baie_de_somme_10m\` ; `carte.tif` 810 × 700 pixels de 10 m, boîte Lambert Manche 705 900 à 714 000, 551 000 à 558 000, 86,6 % couverts ; ligne au registre.
- Recalage sur 36 aides du Balisage maritime du SHOM : les feux dessinés (étoiles du chenal, du Crotoy, de Saint-Valery) tombent sous la croix à 1 pixel (10 m) près ; les balises latérales secondaires du chenal (« Balisé ») ne sont pas dessinées une à une à cette échelle.

## 6. Compléments du 17/12/2026 au soir : cartes servies et approches

### Numéros et échelles des cartes (fiches du catalogue du SHOM)
Source : fiches GeoNetwork du SHOM `CARTO_CARTES_PAPIER_<numéro>` (https://services.data.shom.fr/geonetwork/srv/api/records/CARTO_CARTES_PAPIER_7247.xml et suivantes), lues le 17/12/2026 ; emprises arrondies au centième de degré.

| Carte | INT | Titre | Échelle | Édition, dernière correction | Emprise (° E, ° N) |
|---|---|---|---|---|---|
| 7057 | 1482 | Port de Dunkerque | 1:20 000 | éd. 5 (2019), corr. 17, révision 15/07/2026 | 2,09 à 2,40 ; 50,98 à 51,12 |
| 7258 | 1483 | Abords de Calais ; cartouche A « Port de Calais » (échelle non donnée par la fiche) | 1:15 000 | éd. 5 (2018), corr. 19, révision 14/10/2026 | 1,68 à 1,92 ; 50,92 à 51,02 ; cartouche 1,84 à 1,87 ; 50,95 à 50,97 |
| **7247** | 1743 | Port de Boulogne-sur-Mer | **1:10 000** | éd. 4 (2022), corr. 8, révision 28/10/2026 | 1,51 à 1,62 ; 50,70 à 50,79 |
| 6651 | 1481 | De Calais à Dunkerque | 1:43 100 | éd. 9 (2022), corr. 22 | 1,74 à 2,42 ; 50,94 à 51,23 |
| 7323 | 1741 | Pas de Calais — De Boulogne-sur-Mer à Calais et de Dungeness à Dover | 1:74 300 | éd. 8 (2025), corr. 9 | 0,84 à 2,00 ; 50,69 à 51,19 |
| 7424 | 1564 | Pas de Calais — De Calais à Dunkerque et de Dover à North Foreland | 1:73 900 | éd. 5 (2024), corr. 14 | 1,29 à 2,45 ; 50,92 à 51,42 |
| 7416 | 1742 | Abords Sud de Boulogne-sur-Mer — Du Tréport à Boulogne-sur-Mer | 1:75 000 | éd. 4 (2016), corr. 41 | 0,96 à 1,75 ; 50,02 à 50,77 |
| 6735 | 1512 | Pas de Calais — De Boulogne-sur-Mer à Zeebrugge — Estuaire de la Tamise | 1:150 000 | éd. 8 (2023), corr. 37 | 0,92 à 3,27 ; 50,68 à 51,69 |
| 6824 | 1704 | La Manche — Du Cap d'Antifer au Cap Gris-Nez — De Newhaven à Dover | 1:150 000 | éd. 5 (2024), corr. 20 | 0,00 à 1,60 ; 49,67 à 51,17 |

Carte servie par le service, d'après ces emprises et ce que montrent les vues :
- **Dunkerque** et **Gravelines** : 7057 au 1:20 000 (niveaux 8 et 9 ; niveau 10 agrandi). Le cadre « 705… » vu au coin Sud-Ouest (Gravelines, vue 304) et la limite Est vers 2° 22' E concordent avec l'emprise de la 7057 (2,09 à 2,40° E) à quelques centièmes près.
- **Calais** : au niveau 10, le cartouche A « Port de Calais » de la 7258 (le cadre magenta marqué « A » des vues 125 à 137) et, hors du cartouche, la 7258 au 1:15 000 ; aux niveaux 7 à 9, une carte plus petite agrandie (6651 ou 7323 d'après les emprises, non lu).
- **Boulogne-sur-Mer** : au niveau 10, la 7247 au 1:10 000 ; son cadre est marqué « 7247 (INT 1743) » sur la vue d'approche 602. **La carte 7247 est donc vérifiée** au catalogue du SHOM (le revendeur seul la donnait avant).
- **Baie de Somme** : aucune carte de port ; la 7416 (1:75 000) couvre la baie, ce qui concorde avec un service limité au niveau 7.
Le Répertoire 2026 du SHOM (https://diffusion.shom.fr/media/R_pertoire-2026.pdf) a été lu : il recense les produits, pas les cartes une à une ; il ne tranche rien ici.

### Approches au large (niveau 7, 10 m par pixel)
Le niveau 7 (1:37 795) est proche de l'échelle des cartes d'approche (6651 au 1:43 100) ; plus fin, il ne ferait qu'agrandir ces cartes au large.
- **Calais et Dunkerque** : 20 vues (501 à 521 sans 512), `telechargements\shom_raster_marine_approches_calais_dunkerque_10m\` ; `carte.tif` 6 420 × 2 200 pixels de 10 m, boîte Lambert Manche 704 700 à 768 900, 638 500 à 660 500, 61,6 % couverts. Couvre la bouée d'atterrissage Calais Approche (VQ(9)10s, AIS), les Ridens de Calais (RCA, RCW, CA1, CA2), le Dyck (Fl.R.4s Racon(B), RCE Fl.G.4s), la bouée MPC (Fl.Y.2,5s Racon(O)), Ruytingen SW et Ouest, la bouée d'atterrissage DKA (LFl.10s) du chenal d'accès à Dunkerque, les chenaux Ouest, intermédiaire et Est (DW5 à DW30, E1 à E9), les bancs du Snouw, de Mardyck, Braek, Hills, Smal, In Ratel, et la passe de Zuydcoote jusqu'à 664 900 Lambert-93. À l'Est de cette limite (vers 2° 30' E, frontière belge), **la page ne sert rien** au niveau 7 (vues 512 et 522 blanches, écartées).
- **Boulogne-sur-Mer** : 6 vues (601 à 606), `telechargements\shom_raster_marine_approches_boulogne_10m\` ; `carte.tif` 1 580 × 1 910 pixels de 10 m, boîte Lambert Manche 692 600 à 708 400, 604 800 à 623 900, 88,6 % couverts. Couvre la bouée ZC1 (Fl(4)Y.15s) du chenal d'accès, la bouée d'atterrissage Approches Boulogne (VQ(6)+LFl.10s), Ophélie (Fl.G.4s), la Bassure de Baas (VQ), la rade d'Ambleteuse et le chenal des transbordeurs, du cap d'Alprech (Fl(3)15s62m23M) à la pointe aux Oies.
- Registre : lignes `shom_raster_marine_approches_calais_dunkerque_10m` et `shom_raster_marine_approches_boulogne_10m` en fin de fichier.
- Contrôle : vues d'ensemble regardées, sans couture ni habillage de la page (le passage de la 6651 à la 7057 réduite, à l'Est de 2° 12' E environ, se voit au changement de lettrage, sans décalage). Recalage sur les bouées du Balisage maritime du SHOM (`boylat`, `boycar`) : aux approches de Calais et Dunkerque, 36 bouées vues, les symboles dessinés tombent sous la croix à 1 pixel (10 m) près ; à Boulogne, 3 des 5 bouées sous leur symbole à 10 m près, 2 bouées latérales sans symbole à leur position.

## 7. Amers des ports (tâche `amers_ports.md`, 17/12/2026 au soir)
Fait par trois sous-agents, un par port, hors dépôt dans `_SAUVEGARDE_SOURCES_SIMU\sources_monde\releves_amers\<port>\` ; chaque dossier a son `RAPPORT.md` (état pour une reprise, liste des amers avec position et source, vues, manques, doutes, lignes de registre proposées). Relus par l'orchestrateur de secteur. Vues : Wikimedia Commons (vignettes de 1 280 px, auteur, licence et adresse dans un `sources.md` par dossier) ; la suite (vues de tiers dans le navigateur) est confiée par l'orchestrateur général aux sessions de port.

| Port | Amers listés | Vues ajoutées | Sans vue ouverte |
|---|---|---|---|
| Dunkerque (de Gravelines à Bray-Dunes) | environ 85 lignes (carte du SHOM, `lndmrk`, Pub. 191, Pub. 114), rapprochées de `LISTE_AMERS.md` | 96, 19 dossiers | Tour des Dunes, feux du Clipon et du Dyck, feux d'alignement, cheminées et torchères, cimenterie, vigie, églises de Loon-Plage, Mardyck, Grand- et Petit-Fort-Philippe, moulin d'Oye-Plage, châteaux d'eau, cheminée de Zuydcoote, mât et flèche de Bray-Dunes ; 3 lots Commons refusés en 429 à retenter |
| Calais | une quarantaine de lignes | 36 (plus une perspective d'architecte de la capitainerie, vue de tiers) | tour et tour radar de la digue des Ridens, capitainerie construite, fort Nieulay, Hemmes de Marck, pyramide des pilotes, immeubles (41), (51), (35), usine (62), tour (65), lycée Coubertin, Mont d'Hubert, feu de Sangatte, château d'eau (38) |
| Boulogne-sur-Mer (dossier neuf) | 27 lignes | 76, 16 dossiers | tour Vigie (42), feu F.R.44m, églises du Portel et d'Outreau, château d'eau de Wimereux, mât radar, mât radio d'Alprech, tour de la cimenterie, feux secondaires, immeubles |

Contraintes : la recherche Commons sature (« too busy ») et l'adresse partagée reçoit des 429 ; les sous-agents sont passés par les pages de catégorie et les vignettes. Écarts de hauteur entre le SHOM (`lndmrk`) et les listes existantes notés sans correction dans chaque rapport.

## Questions et défauts relevés
- Le niveau 10 du service est un plan à Calais et à Boulogne, un simple agrandissement à Dunkerque et à Gravelines ; les niveaux 7 à 9 sont, à Calais et à Boulogne, une carte plus petite agrandie. Le pas de chaque jeu suit ce constat.
- Numéros et échelles des cartes : établis par les fiches du catalogue du SHOM (section 6) ; les nota des cartes restent non lus (cartouches hors des vues).
- Côte anglaise : non concernée par ce secteur.

## Références
### Documents utilisés
- SHOM, catalogue GeoNetwork, fiches `CARTO_CARTES_PAPIER_7057`, `7247`, `7258`, `6651`, `7323`, `7416`, `7424`, `6735`, `6824` (https://services.data.shom.fr/geonetwork/srv/api/records/), lues le 17/12/2026.
- NGA, *Sailing Directions (Enroute)* Pub. 191, *English Channel*, secteur 6 (`msi_nga_pub191`, `Pub191bk.pdf`).
- SHOM, *Répertoire — listes des cartes papier recommandées*, version 1.12 du 13/08/2021 (OHI, https://iho.int/uploads/user/enc/enc_availability/BckupCharts/France_BackUp_August2021_v1.12.pdf, lu le 17/12/2026).
- SHOM, Références Altimétriques Maritimes 2025 (`shom_ram`, `RAM.csv`).
- SHOM, Balisage maritime (`shom_balisage`, `balisage.gpkg`) ; monde `manche`, `balisage.json`.
- SHOM, carte marine raster, service RasterMarine d'Esri France (https://services.esrifrance.fr/arcgis/rest/services/SHOM/France_RasterMarine/MapServer), vues du 17/12/2026.
- `docs/30_monde.md` § 7.4, § 7.5.2, § 7.8.1, questions 56 et 61 ; `.claude/taches/collecte_ports.md` ; `Pytheas/monde_production/outils/monde_s57/carte_shom.py` ; `outils/monde_socle/registre.py` (empreinte) ; journaux `monde_seine_aval_carte.md`, `monde_port_2000_plan_shom.md`.
### Documents utiles
- Catalogue des cartes du SHOM (numéros et éditions actuels) ; fiches de zone `config/zones/base_dunkerque.toml`, `base_calais.toml`, `base_boulogne.toml` ; collection de cartes d'ETDEL `01-LeTreport-Belgique-SHOM.mbtiles` (non consultée ici).
