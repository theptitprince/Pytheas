<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM, secteur normandie (de l'Orne au Mont-Saint-Michel) -->
# Collecte des ports, secteur normandie (17/12/2026)

## État pour une reprise
- Liste des ports établie (ci-dessous). Cherbourg fait (vues aux niveaux 10, 9 et 7, fiche). Port en cours : Caen-Ouistreham.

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
| `shom_raster_marine_cherbourg_1m` | 10, 1 m (plan du port) | 15 | 2 700 × 2 400 px, 93,6 % de la boîte | petite rade, passe du Homet, darses Transatlantique et des Mielles, quai des Flamands, Chantereyne ; aucune couture vue ; 10 vignettes sur 12 tombent sur leur symbole à 1 m près, 2 sur un objet voisin (sémaphore de la vigie du Homet, balise à 4 m du feu) |
| `shom_raster_marine_cherbourg_2_5m` | 9, 2,5 m | 18 | 4 240 × 2 480 px, 73,4 % | grande rade entière, digues, passes de l'Ouest et de l'Est, bassin du Commerce ; aucune couture vue ; 12 vignettes sur 12 à un pixel (2,5 m) près |
| `shom_raster_marine_cherbourg_10m` | 7, 10 m | 4 | 1 450 × 1 310 px, 93,7 % | approches jusqu'à 5 milles au nord des digues ; aucune couture vue ; sondes peu lisibles à ce niveau (carte réduite) |

Le niveau 10 est un vrai plan (écritures de même taille qu'au niveau 9, sondes au décimètre). Le niveau 8 n'a pas été pris (entre les niveaux 9 et 7). Le bassin du Commerce (décor, question 56) n'est pris qu'au niveau 9.

### Fiche (sources locales, dépouillées le 17/12/2026)
- **Cartes du SHOM** : numéro et échelle **non trouvés** dans les sources locales ; les MBTiles d'ETDEL (`etdel\cartes_shom\06-StVaast-Anglos-Grandville-SHOM.mbtiles`, zoom 12 à 17) couvrent le port sans numéro de carte. Le service sert un plan au niveau 10 (1:3 780 d'affichage) sur le port.
- **Classement** : Pub 191 § 4.33, port de commerce et militaire, World Port Index n° 35950.
- **Marée** (RAM du SHOM, `shom_ram\extrait\RAM_PACK\CSV\RAM.csv`, site « Cherbourg ») : PHMA 7,15 ; PMVE 6,45 ; PMME 5,10 ; NM 3,87 ; BMME 2,60 ; BMVE 1,15 ; PBMA 0,33 m au-dessus du ZH ; ZH à 3,285 m sous l'IGN69. Pub 191 § 4.33 concordante (HAT 7,1 ; MSL 3,87 ; LAT 0,4). Marégraphe REFMAR rangé : `shom_refmar\cherbourg\`.
- **Feux** (Pub 114 et Balisage maritime du SHOM ; numéros de la Pub 114 à revoir sur la page, colonnes décalées à l'extraction) : Fort de l'Ouest Fl(3)WR.15s 19 m 24/20 M ; digue de Querqueville Fl(2)G.6s 8 m ; Fort Central VQ(6)+LFl.10s 5 m ; Fort de l'Est Iso.G.4s 18 m ; île Pelée Oc(2)WR.6s 19 m ; alignement du Homet (avant Q 5 m 17 M, arrière Dir Q 35 m 17 M, gare maritime) ; feux de la jetée du Homet Q.G 10 m 6 M, jetée des Flamands Q.R, Q 22 m 19 M (terminal à conteneurs), Q 26 m 19 M (fort des Flamands) — ces trois derniers lus sur la carte.
- **Amers** : Pub 191 § 4.33 : fort du Roule sur la falaise au sud, châteaux d'eau, mât de télévision « conspicuous » à 2,5 milles ESE du fort du Roule ; Balisage du SHOM : basilique Sainte-Trinité (32 m), Notre-Dame du Vœu (60 m), ancienne vigie (50 m), vigie du Homet.
- **Épaves** (`shom_epaves`, 5 km) : 18 épaves, 158 obstructions.
- **Sources ouvertes rangées** : RGE ALTI 5 m (`ign_rge_alti\base\360000_6950000` et voisines), Copernicus GLO-30, OSM Geofabrik basse-normandie, HOMONIM, BathyElli, atlas de courants 2D de la baie de Seine, fenêtres LiDAR HD d'amers. **Manquent** : LiDAR HD en dalles, Litto3D, BD TOPO et BD ORTHO du port ; numéro de la carte du SHOM.

## Références
Documents utilisés : NGA, Pub. 191, *Sailing Directions (Enroute) English Channel* ; `docs/30_monde.md` § 7.4, § 7.5.2, § 7.8.1 et question 56 ; `.claude/taches/collecte_ports.md` ; journaux `monde_port_2000_plan_shom.md` et `monde_seine_aval_carte.md`.
Documents utiles : service RasterMarine d'Esri France ; `Pytheas/monde_production/outils/monde_s57/carte_shom.py`.
