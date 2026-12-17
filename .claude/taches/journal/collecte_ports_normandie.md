<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM, secteur normandie (de l'Orne au Mont-Saint-Michel) -->
# Collecte des ports, secteur normandie (17/12/2026)

## État pour une reprise
- Les niveaux de la RAM des trois ports ont été relus sur `RAM.csv` (lignes Cherbourg, Ouistreham, Granville) : ils concordent avec les fiches.
- Cherbourg et Caen-Ouistreham sont dans le monde `manche` livré ; Granville est hors du monde livré, dans l'emprise de la région seulement (détail sous la liste).
- Les trois ports de commerce du secteur ont leurs vues assemblées et regardées, leurs fiches et leurs lignes au registre : Cherbourg, Caen-Ouistreham, Granville. Isigny-sur-Mer et Barfleur sont classés en décor (question 56) : pas de vues.
- Reprise du soir (20 h 20 à 20 h 35) : boîtes d'assemblage élargies à l'enveloppe des vues (le premier passage rognait 50 à 150 m par bord : phare du Roc et Le Loup hors de la carte de Granville) ; trou du canal de Caen comblé (vue de Blainville) ; plan à 1 m de Cherbourg étendu à tout le plan (69 vues au lieu de 15) ; rade de Caen ajoutée au niveau 9 (10 vues) ; tous les `carte.tif` rejoués et regardés.
- Reste : les numéros et échelles des cartes du SHOM, non trouvés localement ; Dives-sur-Mer et Deauville-Trouville, hors de tous les secteurs.
- Le jeton que la page porte expire au bout de 20 à 60 minutes (deux fois ce soir) (dalles refusées, carte blanche) : recharger la page, puis reprendre la main sur la carte (le crochet de la carte est posé sur le prototype de `esri/map`, puis un glisser de la carte). Ajouté le 17/12/2026 à 20 h 15 environ, à Granville.

## Liste des ports du secteur (établie avant toute capture)
Source : NGA, Pub. 191, *Sailing Directions (Enroute) English Channel* (`msi_nga_pub191` au registre, 20e éd.), secteurs 3 (§ 3.33 à 3.45), 4 (§ 4.30 à 4.34) et 5 (§ 5.2 à 5.10). Critère (`docs/30_monde.md` § 7.5.2) : au moins un poste à quai de commerce accessible à un navire de 50 m.

| Ordre | Port | Pub 191 | Classement |
|---|---|---|---|
| 1 | Cherbourg | § 4.33, World Port Index n° 35950 : « both a naval and a commercial port », escale de paquebots, grande rade en eau profonde | commerce |
| 2 | Caen-Ouistreham (avant-port, écluses, canal de Caen, port de Caen) | § 5.9, World Port Index n° 35885 et 35880 : port d'entrée des navires pour Caen, écluses et canal de 7,5 milles | commerce |
| 3 | Granville | § 3.36 : bassin à flot, cinq postes de 94 à 255 m, 3,8 à 4,5 m le long du quai à la PM de morte-eau | commerce |
| — | Isigny-sur-Mer | § 5.5 : « small coasters », navires jusqu'à 55 m | décor (question 56 de `docs/30_monde.md`) : pas de vues |
| — | Barfleur | § 5.3 : « fishing vessels, small coasters, and pleasure craft » | décor (question 56) : pas de vues |
| — | Cherbourg, bassin du Commerce | — | décor (question 56) ; le reste du port est traité au rang 1 |
| — | Port-en-Bessin | § 5.7, World Port Index n° 35900 : « used by fishing vessels and pleasure craft » | non commerce, pas de vues |
| — | Courseulles-sur-Mer | § 5.8, World Port Index n° 35890 : « small fishing vessels and pleasure craft » | non commerce, pas de vues |
| — | Carentan | § 5.5 : « fishing vessels and pleasure craft » | non commerce, pas de vues |
| — | Grandcamp-Maisy | § 5.5 : « fishing vessels and yachts » | non commerce, pas de vues |
| — | Saint-Vaast-la-Hougue | § 5.3 : « small harbor » ; aucun commerce dit | non commerce, pas de vues |
| — | Diélette | § 3.44 : « small craft and fishing vessels » | non commerce, pas de vues |
| — | Carteret | § 3.42 : « local fishing vessels and pleasure craft » | non commerce, pas de vues |

Emprise (consigne de l'orchestrateur, 17/12/2026, d'après ETDEL) : chaque port est vérifié contre le monde `manche` livré (`Pytheas/monde/manche/monde.json`, Lambert Manche x 443 600 à 792 600, y 407 800 à 667 000) et contre l'emprise de la région (`docs/30_monde.md` § 7.1 : 6°30' O à 2°36' E, 48°18' N à 51°18' N). Boîtes des vues en Lambert Manche :
- Cherbourg (x 470 400 à 485 900, y 486 600 à 500 600) : **dans le monde livré**.
- Caen-Ouistreham (x 570 100 à 582 600, y 436 900 à 458 000) : **dans le monde livré**.
- Granville (x 474 900 à 483 100, y 393 400 à 400 600) : **hors du monde livré** (au sud de y = 407 800), dans l'emprise de la région seulement ; traité après les deux autres, comme le demande le contre-ordre d'ETDEL (« on peut agrandir la carte pour aller jusqu'à Ouessant »).

Ordre : la Pub 191 ne donne aucun tonnage ; Cherbourg passe en tête sur sa description (port de commerce en eau profonde, accessible à toute heure), Caen-Ouistreham ensuite (accès par écluse et canal, à marée). Question à l'orchestrateur : un classement par trafic (source à trouver) peut inverser les rangs 1 et 2 ; défaut : l'ordre ci-dessus.

Hors de tous les secteurs, à signaler à l'orchestrateur : entre l'Orne et Honfleur, la Dives (Pub 191 § 5.10, lu : « small fishing vessels and pleasure craft », donc hors commerce) et Trouville-Deauville (Pub 191 : seulement nommés « the small ports of Trouville-Deauville », sans description de commerce trouvée dans le texte extrait) ne sont ni dans ce secteur ni dans celui de Caux.

## Méthode des vues (17/12/2026)
- Page `MapServer?f=jsapi` du service RasterMarine, dans le navigateur intégré, sans jeton ni connexion de notre part (la page porte le sien ; il n'est ni lu ni écrit). Fenêtre émulée à 800 × 730 : carte de 776 × 657 pixels en (12, 48), comme les relevés précédents (`rect = [12, 48, 776, 657]`) ; le volet de l'application était masqué, l'émulation de la taille suffit : chaque capture est contrôlée à 800 × 730 et chaque emprise à la résolution du niveau.
- Emprise de chaque vue lue sur la carte de la page (`extent`, Lambert-93, wkid 102110), après un recentrage par la page elle-même ; dalles toutes chargées vérifiées avant chaque capture. Pas des vues : 700 × 590 pixels, comme Port 2000.
- Rangement par un script de travail (copie des captures, contrôle de la taille et de la résolution, `source.toml`), assemblage par `outils/monde_s57/carte_shom.py`, contrôle par une vue d'ensemble et une planche de vignettes centrées sur les aides fixes du Balisage maritime du SHOM (`controle\ensemble.png`, `controle\recalage.png`, aux sources). Ligne du registre ajoutée en fin de fichier, empreinte calculée par la fonction de `outils/monde_socle/registre.py`.

## 1. Cherbourg — fait
### Vues de la carte du SHOM (faites, vérifiées)
| Jeu (sources\telechargements) | Niveau | Vues | carte.tif | Contrôle |
|---|---|---|---|---|
| `shom_raster_marine_cherbourg_1m` | 10, 1 m (plan du port) | 69 | 9 300 × 5 200 px, 61 % de la boîte | tout le plan : du port de Querqueville et du poste des pétroliers (limite ouest du plan vers x = 362 040 en Lambert-93) à l'île Pelée (limite est vers x = 370 300), limite nord vers y = 6 963 500 ; passes de l'Ouest, de l'Est et Cabart-Danneville ; petite rade, passe du Homet, darses Transatlantique et des Mielles, quai des Flamands, Chantereyne ; aucune couture vue ; sur 12 vignettes, 10 sur leur symbole à 1 m près, 2 sur un objet voisin (sémaphore de la vigie du Homet, balise à 4 m du feu) |
| `shom_raster_marine_cherbourg_2_5m` | 9, 2,5 m | 18 | 4 400 × 2 640 px, 67 % | grande rade entière avec Querqueville et la baie de Sainte-Anne, digues, passes, bassin du Commerce ; aucune couture vue ; 12 vignettes sur 12 à un pixel (2,5 m) près |
| `shom_raster_marine_cherbourg_10m` | 7, 10 m | 4 | 1 550 × 1 330 px, 88 % | approches jusqu'à 5 milles au nord des digues ; aucune couture vue ; 12 vignettes sur leur symbole à un pixel (10 m) près ; sondes peu lisibles (carte réduite) |

Le niveau 10 est un vrai plan : il porte d'autres sondes que le niveau 9 (à La Ténarde, par exemple) et couvre toute la grande rade ; au-delà de ses limites, la carte voisine agrandie (deux vues en débordent, gardées). Non pris au niveau 10 : la rive de la baie de Sainte-Anne à l'ouest de x = 363 300 et au sud de y = 6 961 250 (estran), et le bassin du Commerce (décor, question 56), pris au niveau 9. Au large, le niveau 8 n'est que la carte réduite (sondes illisibles) : approches au niveau 9 jusqu'à 1,5 mille au nord des digues, puis au niveau 7.

### Fiche (sources locales, dépouillées le 17/12/2026)
- **Cartes du SHOM** : numéro et échelle **non trouvés** dans les sources locales ; les MBTiles d'ETDEL (`etdel\cartes_shom\06-StVaast-Anglos-Grandville-SHOM.mbtiles`, zoom 12 à 17) couvrent le port sans numéro de carte. Le service sert un plan au niveau 10 (1:3 780 d'affichage) sur le port.
- **Classement** : Pub 191 § 4.33, port de commerce et militaire, World Port Index n° 35950.
- **Marée** (RAM du SHOM, `shom_ram\extrait\RAM_PACK\CSV\RAM.csv`, site « Cherbourg ») : PHMA 7,15 ; PMVE 6,45 ; PMME 5,10 ; NM 3,87 ; BMME 2,60 ; BMVE 1,15 ; PBMA 0,33 m au-dessus du ZH ; ZH à 3,285 m sous l'IGN69. Pub 191 § 4.33 concordante (HAT 7,1 ; MSL 3,87 ; LAT 0,4). Marégraphe REFMAR rangé : `shom_refmar\cherbourg\`.
- **Feux** (Pub 114 et Balisage maritime du SHOM ; numéros de la Pub 114 à revoir sur la page, colonnes décalées à l'extraction) : Fort de l'Ouest Fl(3)WR.15s 19 m 24/20 M ; digue de Querqueville Fl(2)G.6s 8 m ; Fort Central VQ(6)+LFl.10s 5 m ; Fort de l'Est Iso.G.4s 18 m ; île Pelée Oc(2)WR.6s 19 m ; alignement du Homet (avant Q 5 m 17 M, arrière Dir Q 35 m 17 M, gare maritime) ; feux de la jetée du Homet Q.G 10 m 6 M, jetée des Flamands Q.R, Q 22 m 19 M (terminal à conteneurs), Q 26 m 19 M (fort des Flamands) — ces trois derniers lus sur la carte.
- **Amers** : Pub 191 § 4.33 : fort du Roule sur la falaise au sud, châteaux d'eau, mât de télévision « conspicuous » à 2,5 milles ESE du fort du Roule ; Balisage du SHOM : basilique Sainte-Trinité (32 m), Notre-Dame du Vœu (60 m), ancienne vigie (50 m), vigie du Homet.
- **Épaves** (`shom_epaves`, 5 km) : 18 épaves, 158 obstructions.
- **Sources ouvertes rangées** : RGE ALTI 5 m (`ign_rge_alti\base\360000_6950000` et voisines), Copernicus GLO-30, OSM Geofabrik basse-normandie, HOMONIM, BathyElli, atlas de courants 2D de la baie de Seine, fenêtres LiDAR HD d'amers. **Manquent** : LiDAR HD en dalles, Litto3D, BD TOPO et BD ORTHO du port ; numéro de la carte du SHOM.

## 2. Caen-Ouistreham — fait
### Vues de la carte du SHOM (faites, vérifiées)
| Jeu | Niveau | Vues | carte.tif | Contrôle |
|---|---|---|---|---|
| `shom_raster_marine_caen_ouistreham_2_5m` | 9, 2,5 m | 26 | six blocs (`bloc_1` Caen, bassins Saint-Pierre, de Calix et d'Hérouville, 2 200 × 1 400 px, 60 % ; `bloc_2` canal de Colombelles à Blainville, 1 560 × 1 920 px, 62 % ; `bloc_3` canal de Bénouville, écluses, avant-port et chenal jusqu'aux bouées n° 1 et 2, 1 680 × 4 320 px, 57 % ; `bloc_4` à `bloc_6` rade de Caen jusqu'à la limite du plan, 880 × 720, 2 280 × 840 et 2 280 × 1 400 px) | aucune couture vue, canal continu d'un bloc à l'autre ; amers, balises et châteaux d'eau sur leur symbole à un pixel (2,5 m) près ; balises « pile » des écluses à quelques mètres de leur symbole ; bouées de la rade (Lion, Ouistreham, Merville) sur leur symbole |
| `shom_raster_marine_caen_ouistreham_10m` | 7, 10 m | 1 | 820 × 700 px, 86 % | rade de Caen ; 8 bouées sur leur symbole à un pixel (10 m) près |

- Le jeu à 2,5 m est assemblé en blocs : la suite de vues le long du canal, en diagonale, ne couvre que 27 % de sa boîte d'ensemble, et `carte_shom.py` exige plus de la moitié ; chaque bloc a son `source.toml` (vues dans `../vues`). Le `source.toml` du jeu entier liste toutes les vues mais ne s'assemble pas d'un coup. Une vue (Blainville) comble le coin entre le canal de Colombelles et celui de Blainville, que le premier passage avait laissé.
- Ouistreham : le niveau 9 est un plan (avant-port, écluses, chenal dragué « Profondeur entretenue 8 m ») ; le niveau 10 n'y est qu'un agrandissement (écritures deux fois plus grandes), non pris. Canal : un plan au niveau 9 de Ouistreham à Caen (points kilométriques, « Profondeur entretenue 9,8 m », quais de Blainville, appontement pétrolier, bassins) ; hors du canal, la carte à petite échelle est agrandie (lettres floues). Caen, bassin Saint-Pierre : seulement l'agrandissement d'une petite échelle au niveau 10. La rade de Caen est aussi un plan au niveau 9 (limites ouest vers x = 461 490 et nord vers y = 6 921 820 en Lambert-93) ; au niveau 8, la carte réduite.

### Fiche
- **Cartes du SHOM** : numéro et échelle non trouvés localement ; MBTiles d'ETDEL `04-LeHavre-Caen-SHOM.mbtiles` (zoom 12 à 17 aux écluses et sur le canal, 12 seul au bassin Saint-Pierre) et `05-Ouistreham-StVaast-SHOM.mbtiles` (zoom 12).
- **Classement** : Pub 191 § 5.9, World Port Index n° 35885 (Ouistreham) et 35880 (Caen).
- **Marée** (RAM, site « Ouistreham ») : PHMA 8,32 ; PMVE 7,75 ; PMME 6,50 ; NM 4,80 ; BMME 2,80 ; BMVE 1,15 ; PBMA 0,31 m ; ZH à 4,08 m sous l'IGN69. Pub 191 § 5.9 : HAT 8,2 ; MSL **4,63** (écart de 0,17 m au NM de la RAM, à noter) ; LAT 0,0. Canal à niveau constant, dragué à 2 m sous le zéro des cartes (Pub 191). Caen : absent de la RAM. Marégraphe REFMAR rangé : `shom_refmar\ouistreham\`.
- **Écluses et canal** (Pub 191 § 5.9) : écluse Ouest 225 × 28,8 m, écluse Est 181 × 18 m ; canal de 7,5 milles, quatre ponts (Bénouville, Colombelles, viaduc de Calix, Fonderie) ; navires admis jusqu'à 205 × 23,5 m et 8,4 m de tirant d'eau ; chenal d'entrée dragué à 8 m (lu aussi sur la carte : « Profondeur entretenue 8 m »).
- **Feux** : phare de Ouistreham Oc.WR.4s 37 m (Pub 114 ; la carte porte « PHARE Oc.WR.4s37m ») ; alignement d'entrée Dir Oc(3)R.12s (carte : avant 11 m 17 M, arrière 30 m 18 M ; la Pub 114 extraite écrit Oc(1+2)R.12s, à revoir sur la page) ; jetées Q.R, Q.G, Iso.4s ; Saint-Médard Q.R 7 m 5 M ; Riva Fl.G.4s 9 m 3 M, Quilbé Fl.R.4s 9 m 3 M ; bouées n° 1 Q.G, n° 2 Q.R, n° 3 Fl.G.4s, n° 4 Fl.R.4s, n° 5 Fl(2)G.6s, n° 6 Fl(2)R.6s (lus sur la carte).
- **Amers** : Pub 191 § 5.9 : clocher et grand château d'eau au SW du phare, château d'eau de Merville-Franceville, immeubles de Riva-Bella ; Balisage du SHOM : Ouistreham (47 m), La Trinité (70 m), Saint-Jean, Saint-Serge ; châteaux d'eau (46 m au Maresquier, lu sur la carte).
- **Épaves** (5 km des écluses) : 13 épaves, 2 obstructions, dont les épaves de la digue artificielle de 1944 (cuirassé Courbet).
- **Sources ouvertes rangées** : RGE ALTI 5 m (`ign_rge_alti\baie_de_seine\460000_6910000` et voisines), Litto3D (`shom_litto3d_nhdf`, dalles 0462 à 0464 × 6913 à 6914 : Ouistreham seulement), OSM, HOMONIM, BathyElli. **Manquent** : LiDAR HD en dalles, BD TOPO et BD ORTHO (le décor `ign_decor_baie_de_seine` s'arrête à 49,32° N), Copernicus (dalle N49 W001 absente), fonds du canal hors de la carte.

## 3. Granville — fait
### Vues de la carte du SHOM (faites, vérifiées)
| Jeu | Niveau | Vues | carte.tif | Contrôle |
|---|---|---|---|---|
| `shom_raster_marine_granville_1m` | 10, 1 m | 6 | 2 300 × 1 500 px, 78 % | pointe du Roc et son phare, avant-port, bassin à flot, port de Hérel, abords découvrants jusqu'au Loup ; aucune couture vue ; 9 feux et balises sur 12 au centre de leur étoile à 1 m près, 3 amers du SHOM sur un objet voisin à quelques mètres |
| `shom_raster_marine_granville_10m` | 7, 10 m | 1 | 820 × 710 px, 85 % | pointe du Roc, Le Loup, banc de Tombelaine ; feux sur leur symbole à un pixel (10 m) près ; deux amers « Hôtel » du SHOM sans symbole sur la carte |

Au niveau 10, le plan du port est agrandi (écritures plus grandes qu'à Cherbourg) ; au niveau 9, c'est la carte côtière agrandie : le niveau 10 est retenu, le plus fin que sert le service. Le plan s'arrête au nord vers le casino (au-delà, carte agrandie, vues non gardées).

### Fiche
- **Cartes du SHOM** : numéro et échelle non trouvés localement ; MBTiles d'ETDEL `07-Granville-Trebeurdin-SHOM.mbtiles` et `06-StVaast-Anglos-Grandville-SHOM.mbtiles` (zoom 12 à 17 sur le bassin).
- **Classement** : Pub 191 § 3.36 : bassin à flot de cinq postes de 94 à 255 m, 3,8 à 4,5 m le long du quai à la PM de morte-eau, 7,1 à 7,7 m en vive-eau ; passe de l'écluse de 19,8 m.
- **Marée** (RAM, site « Granville ») : PHMA 14,26 ; PMVE 12,85 ; PMME 9,80 ; NM 7,10 ; BMME 4,55 ; BMVE 1,50 ; PBMA −0,13 m ; ZH à 6,62 m sous l'IGN69. Pub 191 § 3.36 concordante (HAT 14,3 ; MSL 7,07 ; LAT 0,1). Pas de marégraphe REFMAR rangé.
- **Feux** (Pub 114, Balisage du SHOM, carte) : pointe du Roc Fl(4)15s 49 m 23 M ; Le Loup Fl(2)6s 8 m 11 M (danger isolé) ; jetée Ouest Fl.R.2,5s 12 m 4 M ; jetée Est Fl.G.2,5s 11 m 4 M ; entrée de Hérel Q.R, Q.G, Fl(2)G.6s 4 m 5 M ; Fl(2)R.6s 12 m 5 M ; balises jaunes de la digue submersible 5 Fl.Y.2,5s 2 M.
- **Amers** : Pub 191 § 3.35 et 3.36 : sémaphore de la pointe du Roc « conspicuous », château d'eau à dôme à 1,2 mille à l'est de la pointe, Le Loup ; Balisage du SHOM : Notre-Dame (78 m), Saint-Paul (66 m).
- **Épaves** (3 km) : 1 épave, 10 obstructions.
- **Sources ouvertes rangées** : OSM, HOMONIM, BathyElli, RGE ALTI à 25 m seulement, fenêtres LiDAR HD d'amers. **Manquent** : LiDAR HD en dalles, RGE ALTI à 5 m, Litto3D, Copernicus (dalle N48 W002 absente), BD TOPO, BD ORTHO, fonds de l'avant-port (le MNT de façade est à environ 110 m).

## Ports en décor ou hors commerce
Isigny-sur-Mer et Barfleur (question 56), Port-en-Bessin, Courseulles, Carentan, Grandcamp-Maisy, Saint-Vaast-la-Hougue, Diélette, Carteret : aucune vue prise, d'après la liste ci-dessus.

## Amers des trois ports (tâche `amers_ports.md`, à partir du 17/12/2026, 21 h 30)
Un sous-agent par port ; tout est rangé hors dépôt dans `_SAUVEGARDE_SOURCES_SIMU\sources_monde\releves_amers\<port>\` (`RAPPORT.md` du port, un `sources.md` par amer, vues de Wikimedia Commons seulement). État final de ce secteur (17/12/2026, 23 h 32) ; chaque `RAPPORT.md` relu (décomptes de vues conformes aux fichiers, aucun fichier vide) :
- **Cherbourg** (`cherbourg`) : 30 amers listés ; après la relance, 16 documentés (64 vues) et 20 vues générales (rade, petite rade et port de commerce, dont plusieurs depuis la mer). Commons n'a aucune photo du mât de Tourlaville, des châteaux d'eau, des vigies, de la balise du Homet, de Saint-Joseph, des cheminées, des portiques du terminal ni de la tour de Maupertus : pages publiques notées pour des vues de tiers, non prises (Google Earth en 3D exclu la nuit). Fort du Roule et château d'eau de 140 m lus sur la carte du SHOM (22 h 21). Le reste est repris par la session « Port : Cherbourg » (orchestrateur, 22 h 30).
- **Granville** (`granville`) : 12 amers listés, 5 documentés (40 vues Commons). Sans aucune vue ouverte (Commons, Panoramax) : château d'eau à dôme (candidat lu sur la carte : 48,83988 N, 1,58372 O), Le Loup, La Fourchie, têtes de jetée, balises de Hérel, digue submersible, Saint-Nicolas. Sources ouvertes terminées (22 h 52) ; le reste passe à la session de port, selon l'orchestrateur.
- **Caen-Ouistreham** (`caen_ouistreham`) : 24 lignes d'amers listées (Ouistreham, canal, Caen), 20 documentées (85 vues : Commons, et Panoramax pour les châteaux d'eau, cheminées et la tour du CHU). Sans aucune vue : château d'eau de Merville-Franceville (sans position source), immeubles de Riva-Bella, appontement pétrolier du Maresquier, pont de Colombelles ; silos de Blainville une seule vue (position ESTIME) ; aucune vue depuis la mer. Sources ouvertes terminées (23 h 32) ; le reste passe à la session de port, selon l'orchestrateur.

## Annexe : feux et amers du Balisage maritime du SHOM, positions
Source : Balisage maritime du SHOM (`shom_balisage`, BDML_BALISAGE, révision du 17/06/2026), objets fixes (balises, amers, châteaux d'eau) dans 5 km de Cherbourg et de Ouistreham-Caen, 3 km de Granville ; bouées comptées dans les fiches, non listées. Positions WGS84 en degrés décimaux, telles que la base les donne ; « haut. » : hauteur de la structure ; feu : rythme, hauteur focale et portée (milles). Extraction faite par un script de travail le 17/12/2026, non relue objet par objet sur la carte.

### Cherbourg
| Objet | Nom | Lat. | Long. | Haut. (m) | Feu |
|---|---|---|---|---|---|
| bcncar | Happetout | 49.6744 | -1.5733 | 12.0 |  |
| bcncar |  | 49.6734 | -1.6173 |  | VQ+LFl(6)(1).W.10.0s 4.7 m 4.0 M (322.0-32.0) |
| bcnlat |  | 49.6714 | -1.5987 | 22.0 | Iso(1).G.4.0s 18.0 m 7.0 M |
| bcnlat |  | 49.6534 | -1.6315 |  | Q(1).G 11.0 m 6.0 M |
| bcnlat |  | 49.6486 | -1.6180 | 10.0 | Fl(3).R.12.0s 6.0 m 5.0 M |
| bcnlat |  | 49.6526 | -1.6279 | 8.0 | LFl(1).R.10.0s 4.6 m 2.0 M |
| bcnlat |  | 49.6527 | -1.6313 |  | Q(1).R 11.0 m 6.0 M |
| bcnlat |  | 49.6494 | -1.6267 |  | Fl(2).R.6.0s 3.0 m 1.0 M |
| bcnlat |  | 49.6702 | -1.5847 | 23.0 | Oc(2).W.6.0s 19.0 m 10.0 M (55.0-120.0); Oc(2).R.6.0s 19.0 m 7.0 M (120.0-55.0) |
| bcnlat |  | 49.6465 | -1.6186 | 6.0 | Fl(4).R.15.0s 2.8 m 3.0 M (6.0-186.0) |
| bcnlat |  | 49.6581 | -1.6162 | 14.0 | Q(1).G 10.0 m 6.0 M |
| bcnlat |  | 49.6489 | -1.6166 | 4.5 | Fl(1).G.4.0s 1.9 m 5.0 M |
| bcnlat |  | 49.6513 | -1.6135 |  | Oc(1).R.4.0s 9.0 m 4.0 M |
| bcnlat |  | 49.6499 | -1.6252 | 7.0 | Fl(2).G.6.0s 1.0 M |
| bcnlat |  | 49.6457 | -1.6195 | 8.0 | Fl(4).G.15.0s 4.4 m 3.0 M |
| bcnlat |  | 49.6479 | -1.6192 | 10.0 | Fl(3).G.12.0s 7.0 m 6.0 M |
| bcnlat |  | 49.6717 | -1.6634 | 13.0 | Fl(2).G.6.0s 8.0 m 4.0 M |
| bcnlat |  | 49.6599 | -1.5706 | 6.0 | Fl(2).R.6.0s 5.0 m 4.0 M |
| bcnspp | Le Tromet | 49.6747 | -1.5827 | 12.0 |  |
| bcnspp |  | 49.6534 | -1.6429 | 32.0 | Q(1).G 26.0 m 12.0 M (189.1-195.1) |
| bcnspp |  | 49.6248 | -1.5995 |  | Q(1).W 158.0 m 20.0 M |
| bcnspp |  | 49.6521 | -1.5956 |  | Q(1).W 26.0 m 19.0 M |
| bcnspp |  | 49.6518 | -1.6400 |  | VQ(1).W.0.5s 4.0 M (253.0-261.0) |
| bcnspp |  | 49.6525 | -1.6403 | 21.0 | Q(1).W 16.0 m 11.0 M (250.0-280.0) |
| bcnspp |  | 49.6591 | -1.6409 | 13.0 | Q(1).G 11.0 m 10.0 M (190.1-194.1) |
| bcnspp |  | 49.6600 | -1.6307 | 8.0 | F.W None M (267.0-327.0) |
| bcnspp |  | 49.6597 | -1.6297 | 6.0 | F.W 4.4 m None M (267.0-327.0) |
| bcnspp |  | 49.6512 | -1.6435 |  | VQ(1).W.0.5s 4.0 M (253.0-261.0) |
| bcnspp |  | 49.6543 | -1.6016 |  | Q(1).W 22.0 m 19.0 M |
| bcnspp |  | 49.6730 | -1.6249 |  | Fl(2+1).11.10.0s 2.9 m 3.0 M |
| daymar |  | 49.6590 | -1.6329 | 9.0 | Q(1).W 4.9 m 17.0 M (137.3-143.3) |
| lndmrk | Saint-Joseph | 49.6412 | -1.6001 | 34.0 |  |
| lndmrk | Saint-Clément | 49.6388 | -1.6132 | 30.0 |  |
| lndmrk | Ancienne Vigie | 49.6581 | -1.6325 | 50.0 |  |
| lndmrk | Octeville | 49.6254 | -1.6426 | 116.0 |  |
| lndmrk | Hainneville | 49.6496 | -1.6830 | 81.0 |  |
| lndmrk | Tourlaville | 49.6376 | -1.5628 | 78.0 |  |
| lndmrk | Basilique Sainte-Trinité | 49.6421 | -1.6231 | 32.0 |  |
| lndmrk | Notre-Dame du Voeu | 49.6362 | -1.6288 | 60.0 |  |
| lndmrk | Cherbourg Fort de l'Ouest | 49.6743 | -1.6478 | 24.0 | Fl(3).W.15.0s 19.0 m 24.0 M (122.0-355.0); Fl(3).R.15.0s 19.0 m 20.0 M (355.0-122.0) |
| lndmrk |  | 49.6464 | -1.6166 | 40.0 | Q(1).W 35.0 m 17.0 M (138.8-141.8) |
| lndmrk | Vigie du Homet | 49.6597 | -1.6298 |  |  |
| siltnk | Hainneville | 49.6472 | -1.6807 | 83.0 |  |
| siltnk | Octeville | 49.6238 | -1.6232 | 140.0 |  |
| siltnk | Le Becquet | 49.6500 | -1.5565 | 44.0 |  |
| siltnk |  | 49.6174 | -1.6002 | 194.0 | Q(1).W 194.0 m 20.0 M |

### Ouistreham-Caen
| Objet | Nom | Lat. | Long. | Haut. (m) | Feu |
|---|---|---|---|---|---|
| bcncar |  | 49.3005 | -0.2478 |  | VQ(1).W 2.0 m 2.0 M |
| bcnlat |  | 49.2850 | -0.2470 | 7.0 | Q(1).R 4.7 m 4.0 M |
| bcnlat | Saint-Médard | 49.3004 | -0.2438 | 8.0 | Q(1).R 7.0 m 5.0 M |
| bcnlat | Barnabé | 49.3005 | -0.2459 | 10.0 | Q(1).G 7.0 m 5.0 M |
| bcnlat |  | 49.2926 | -0.2468 | 13.0 | Fl(2).G.6.0s 12.0 m 3.0 M |
| bcnlat | Riva | 49.2956 | -0.2465 | 13.0 | Fl(1).G.4.0s 9.0 m 3.0 M |
| bcnlat | Banc des Corbeilles | 49.2925 | -0.2447 | 12.0 | Fl(2).R.6.0s 11.0 m 3.0 M |
| bcnlat |  | 49.2877 | -0.2435 | 13.0 | Fl(1).R.4.0s 9.0 m 5.0 M (330.0-150.0) |
| bcnlat | Quilbé | 49.2955 | -0.2444 | 13.0 | Fl(1).R.4.0s 9.0 m 3.0 M |
| bcnlat |  | 49.2796 | -0.2473 | 34.0 | Oc(3).R.12.0s 30.0 m 18.0 M (183.5-186.5) |
| bcnlat |  | 49.2851 | -0.2467 | 14.0 | Oc(3).R.12.0s 11.0 m 17.0 M (183.5-186.5) |
| bcnspp |  | 49.2591 | -0.2546 |  | Q(1).R 26.0 m 9.0 M |
| bcnspp |  | 49.2792 | -0.2488 | 20.0 | Q(1).W 17.0 m 6.0 M |
| bcnspp |  | 49.2803 | -0.2474 | 20.0 | Iso(1).W.4.0s 17.0 m 7.0 M |
| bcnspp |  | 49.2803 | -0.2486 | 16.0 | Q(1).W 13.0 m 6.0 M |
| bcnspp |  | 49.2832 | -0.2468 | 16.0 | Iso(1).W.4.0s 14.0 m 7.0 M |
| daymar |  | 49.1865 | -0.3296 |  | F.G 6.0 M |
| daymar |  | 49.1859 | -0.3292 |  | F.R 6.0 M |
| daymar |  | 49.1864 | -0.3298 |  | F.G 6.0 M |
| daymar |  | 49.1863 | -0.3293 |  | Iso(1).W.4.0s 38.0 m 9.0 M |
| daymar |  | 49.1860 | -0.3290 |  | F.R 6.0 M |
| daymar |  | 49.1862 | -0.3295 |  | Iso(1).W.4.0s 38.0 m 9.0 M |
| lndmrk | La Trinité | 49.1862 | -0.3527 | 70.0 |  |
| lndmrk | Ouistreham | 49.2762 | -0.2580 | 47.0 |  |
| lndmrk | Caen | 49.2048 | -0.3576 | 145.0 |  |
| lndmrk | Saint-Jean | 49.1805 | -0.3580 |  |  |
| lndmrk | Saint-Serge | 49.1999 | -0.3091 |  |  |
| lndmrk | Phare de Ouistreham | 49.2799 | -0.2479 | 43.0 | Oc(1).W.4.0s 37.0 m 17.0 M (90.0-115.0); Oc(1).R.4.0s 37.0 m 13.0 M (115.0-151.0); Oc(1).W.4.0s 37.0 m 17.0 M (151.0-90.0) |
| siltnk | Ouistreham | 49.2708 | -0.2655 | 46.0 |  |

### Granville
| Objet | Nom | Lat. | Long. | Haut. (m) | Feu |
|---|---|---|---|---|---|
| bcncar | La Fourchie | 48.8359 | -1.6169 | 16.0 |  |
| bcnisd | Le Loup | 48.8263 | -1.6041 | 11.0 | Fl(2).W.6.0s 8.0 m 11.0 M |
| bcnlat |  | 48.8317 | -1.5984 | 19.0 | Fl(2).R.6.0s 12.0 m 5.0 M |
| bcnlat |  | 48.8325 | -1.5988 | 11.0 | Q(1).G.1.2s 4.3 m 1.5 M |
| bcnlat | Jetée Ouest | 48.8310 | -1.6039 | 19.0 | Fl(1).R.2.5s 12.0 m 4.0 M |
| bcnlat |  | 48.8323 | -1.5984 | 10.0 | Fl(2).G.6.0s 3.8 m 5.0 M |
| bcnlat | Jetée Est | 48.8323 | -1.6033 | 18.0 | Fl(1).G.2.5s 11.0 m 4.0 M |
| bcnlat |  | 48.8324 | -1.5990 | 11.0 | Q(1).R.1.2s 4.3 m 1.5 M |
| bcnspp |  | 48.8315 | -1.5953 | 10.0 | Fl(1).Y.2.5s 4.2 m 1.8 M |
| bcnspp |  | 48.8321 | -1.5973 | 10.0 | Fl(1).Y.2.5s 4.2 m 1.8 M |
| bcnspp |  | 48.8318 | -1.5963 | 10.0 | Fl(1).Y.2.5s 4.2 m 1.8 M |
| bcnspp |  | 48.8312 | -1.5943 | 10.0 | Fl(1).Y.2.5s 4.2 m 1.8 M |
| bcnspp |  | 48.8309 | -1.5933 | 10.0 | Fl(1).Y.2.5s 4.2 m 1.8 M |
| lndmrk | Saint-Paul | 48.8368 | -1.5943 | 66.0 |  |
| lndmrk | Saint-Paul | 48.8367 | -1.5938 | 66.0 |  |
| lndmrk | Notre-Dame | 48.8367 | -1.6051 | 78.0 |  |
| lndmrk | Granville | 48.8345 | -1.6130 | 57.0 | Fl(4).W.15.0s 49.0 m 23.0 M |
| siltnk | Saint-Nicolas | 48.8346 | -1.5623 |  |  |

## Références
Documents utilisés : NGA, Pub. 191, *Sailing Directions (Enroute) English Channel* ; NGA, Pub. 114, *List of Lights* ; SHOM, Références altimétriques maritimes (`shom_ram`), Balisage maritime (`shom_balisage`), Épaves (`shom_epaves`) ; carte marine raster du SHOM (service RasterMarine d'Esri France) ; MBTiles des cartes du SHOM d'ETDEL (`etdel\cartes_shom`) ; `docs/30_monde.md` § 7.4, § 7.5.2, § 7.8.1 et question 56 ; `.claude/taches/collecte_ports.md` ; journaux `monde_port_2000_plan_shom.md` et `monde_seine_aval_carte.md`.
Documents utiles : service RasterMarine d'Esri France ; `Pytheas/monde_production/outils/monde_s57/carte_shom.py`.
