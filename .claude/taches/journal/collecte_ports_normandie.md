<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM, secteur normandie (de l'Orne au Mont-Saint-Michel) -->
# Collecte des ports, secteur normandie (17/12/2026)

## État pour une reprise
- Les trois ports de commerce du secteur ont leurs vues assemblées et regardées, leurs fiches et leurs lignes au registre : Cherbourg, Caen-Ouistreham, Granville. Isigny-sur-Mer et Barfleur sont classés en décor (question 56) : pas de vues.
- Reprise du soir (20 h 20 à 20 h 35) : boîtes d'assemblage élargies à l'enveloppe des vues (le premier passage rognait 50 à 150 m par bord : phare du Roc et Le Loup hors de la carte de Granville) ; trou du canal de Caen comblé (vue de Blainville) ; plan à 1 m de Cherbourg étendu à tout le plan (69 vues au lieu de 15) ; rade de Caen ajoutée au niveau 9 (10 vues) ; tous les `carte.tif` rejoués et regardés.
- Reste : les positions des feux et amers dans les fiches ; les numéros et échelles des cartes du SHOM, non trouvés localement ; Dives-sur-Mer et Deauville-Trouville, hors de tous les secteurs.
- Le jeton que la page porte expire au bout d'environ une heure (dalles refusées, carte blanche) : recharger la page, puis reprendre la main sur la carte (le crochet de la carte est posé sur le prototype de `esri/map`, puis un glisser de la carte). Ajouté le 17/12/2026 à 20 h 15 environ, à Granville.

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

Ordre : la Pub 191 ne donne aucun tonnage ; Cherbourg passe en tête sur sa description (port de commerce en eau profonde, accessible à toute heure), Caen-Ouistreham ensuite (accès par écluse et canal, à marée). Question à l'orchestrateur : un classement par trafic (source à trouver) peut inverser les rangs 1 et 2 ; défaut : l'ordre ci-dessus.

Hors de tous les secteurs, à signaler à l'orchestrateur : entre l'Orne et Honfleur, Dives-sur-Mer et Deauville-Trouville (Pub 191 § 5.10) ne sont ni dans ce secteur ni dans celui de Caux.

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

## Références
Documents utilisés : NGA, Pub. 191, *Sailing Directions (Enroute) English Channel* ; NGA, Pub. 114, *List of Lights* ; SHOM, Références altimétriques maritimes (`shom_ram`), Balisage maritime (`shom_balisage`), Épaves (`shom_epaves`) ; carte marine raster du SHOM (service RasterMarine d'Esri France) ; MBTiles des cartes du SHOM d'ETDEL (`etdel\cartes_shom`) ; `docs/30_monde.md` § 7.4, § 7.5.2, § 7.8.1 et question 56 ; `.claude/taches/collecte_ports.md` ; journaux `monde_port_2000_plan_shom.md` et `monde_seine_aval_carte.md`.
Documents utiles : service RasterMarine d'Esri France ; `Pytheas/monde_production/outils/monde_s57/carte_shom.py`.
