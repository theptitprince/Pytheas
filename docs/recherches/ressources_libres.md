<!-- ETDEL © 2026 — note de recherche : ressources libres ou gratuites réutilisables pour la feuille de route J9 à J25 -->
# Ressources libres et gratuites pour Pytheas (recherche du 29/10/2026)

Demande d'ETDEL : « gagner en codage en prenant des trucs qui existent déjà » (ciel et météo, navires, bâtiments,
ports, sons, instruments, cartes, radar, physique, joysticks). La mer est déjà faite (GodotOceanWaves, MIT, 0.15.1) :
hors champ. **Recherche seulement : rien n'a été téléchargé ni installé.** Chaque téléchargement sera autorisé par
ETDEL, modèle par modèle.

Licences relues sur la page ou le fichier `LICENSE` le 29/10/2026 (API GitHub, API Sketchfab, API de la 3D Warehouse,
pages des sites). Ce qui n'a pas pu être relu est marqué **à vérifier**.

## 0. Cadre de lecture (décisions d'ETDEL du 29/10/2026)

1. **Le dépôt redevient privé** : Pytheas sert à ETDEL et à son cercle proche (copie à quelques proches). Conséquences,
   à lire avec honnêteté :
   - **MIT, BSD, zlib, Apache-2.0, CC0, CC-BY, ODbL, Licence Ouverte** : sans difficulté (attribution à tenir dans un
     fichier `CREDITS` et à l'écran « À propos »).
   - **GPL / LGPL / AGPL** : acceptables tant que les sources accompagnent les binaires remis aux proches (et que ces
     proches peuvent les redistribuer à leur tour sous la même licence : la GPL ne permet pas d'interdire cela). Un code
     GPL recopié ou traduit dans Pytheas rend l'ensemble GPL au moment où on le partage. Préférer une
     **réimplémentation propre** à partir de l'algorithme (les idées ne sont pas protégées, le code l'est).
   - **CC-BY-NC** : acceptable pour un usage privé et gratuit. Ne plus jamais vendre ni faire payer une formation qui
     utilise ces ressources sans revoir la question.
   - **CC-BY-ND** : on n'a pas le droit de diffuser une version modifiée ; or tout modèle importé est au minimum
     réorienté, allégé, retexturé. À réserver à un usage strictement personnel non partagé.
   - **« Royalty free » des boutiques (CGTrader, TurboSquid, Sketchfab « Free Standard »), Sonniss, 3D Warehouse** :
     usage dans un projet autorisé, mais **pas de redistribution des fichiers bruts** (les fichiers doivent rester
     dans le programme, pas dans un dossier qu'on copie à part). Pour un cercle privé, risque faible si les modèles
     sont dans un paquet de ressources compilé (`.pck`) et pas en vrac.
   - **Licences « éditoriales »** (TurboSquid *Editorial*, Sketchfab *Editorial*) : réservées à l'illustration
     d'actualité ; ne couvrent pas un simulateur, même privé. Écartées.
2. **Règle 10 allégée pour les navires et le décor** (déjà reportée dans `CLAUDE.md`) : noms, logos et livrées réels
   admis, modèles tiers admis selon leur licence pour l'usage privé, source et licence notées pour chacun. La règle
   reste entière pour les données de carte (rien qui vienne d'une ENC dans le dépôt).
3. **Où ranger** : colonne « Rangement » des tableaux. *Dépôt* = peut être versionné dans le dépôt privé
   (`phileas/addons/` pour une extension, `phileas/ressources/` pour un modèle ou un son libre). *Paquet* = paquet de
   ressources hors dépôt (dossier `bibliotheque/ressources/`, comme les paquets de zone), téléchargé par ETDEL, chargé
   à l'exécution (§ 12.2, étape 10). Les licences « royalty free » et 3D Warehouse vont toujours en *Paquet*.

Échelle d'effort : **F** faible (moins d'une demi-journée), **M** moyen (1 à 3 jours), **É** élevé (une semaine ou
plus). Qualité estimée pour des marins professionnels : ★ jeu stylisé, ★★ crédible de loin, ★★★ crédible depuis la
passerelle.

## 1. Synthèse par jalon (premier choix / alternative)

| Jalon | Besoin | Premier choix | Alternative |
|---|---|---|---|
| J9 Cabine multi-écran | Instruments du conning et des écrans d'appoint | **OpenBridge Web Components** v1.0.1 (Apache-2.0 depuis le 14/10/2026) : redessiner en Godot leurs cadrans (compas, giration, barre, propulseurs, azimutaux, vitesse, sondeur) | KIP (MIT) pour l'allure des cadrans |
| J9 | Meubler les timoneries jouées | 3D Warehouse : *SHIPS DRIVING SYSTEMS 2* et *CENTRAL CONSOLE FOR NAUTICAL BRIDGE* (John Tsapakis), allégés | Pupitres modélisés par nous d'après les références visuelles |
| J8 suite | E-Flexer réaliste | Devis à Reality Modelling (*Stena Embla / Estrid*, 32,5 k triangles, texture 4K, prix et licence sur demande) | Notre modèle amélioré par textures tirées des photos et détails cuits (§ 3.6) |
| J10 PNJ | Navires PNJ réalistes | 3D Warehouse, série de **@SeaArchitecture** (*CMA CGM Marco Polo*, *Borgsten Oil Tanker*, *Esso Normandie*, *Hawaiian Highway* ro-ro, *Fjord 1 Ferry*, *Barfleur ferry*) et *container ship* de RBI ; Sketchfab CC-BY : *Tanker Ship* Suezmax (Art Blender), *Rastar 3200 tugboat* (Brout), ferries de FHA_studios, *Pride of Kent* (iPierre) ; tous allégés | Sketchfab CC-BY *Container Ship* (RM02), chalutiers de gogiart ; 3D Warehouse *Spirit of France*, *P&O Car ferry*, *Trawler – Fishing Vessel*, *Pilot Boat* |
| J10 | Pilote automatique des PNJ | PythonVehicleSimulator (Fossen, MIT) : guidage LOS et régulateurs, à relire et réécrire dans Pytheas | Algorithmes du *Handbook* de Fossen |
| J11 Calais schématique | Bâtiments génériques | OSM2World (MIT) ou extrusion maison de la BD TOPO (Licence Ouverte) avec shapely + trimesh | Kenney *City Kit* (CC0), de loin seulement |
| J12 Environnement | Ciel, nuages, jour/nuit | **Sky3D** (MIT ; Forward+, Mobile et Compatibility) en remplacement ou en complément de `socle/ciel.gd` | Ciel actuel + cartes HDRI de Poly Haven (CC0) |
| J12 | Nuages volumétriques (niveau élevé) | Sunshine Clouds 2 (MIT, calcul : Forward+ seulement) | Nuages 2D de Sky3D à tous les niveaux |
| J12 | Courants et marée | Copernicus Marine (gratuit, attribution) ou MARS2D/3D d'Ifremer (Licence Ouverte selon les fiches) + pyTMD (MIT) | Atlas saisi par l'instructeur |
| J13 Houle | Coefficients hydrodynamiques | Capytaine (Apache-2.0), calcul hors ligne | Nemoh (Apache-2.0) |
| J14 Mouillage | Chaînette, tenue | MoorPy (BSD-3, quasi-statique) | Réimplémentation de la chaînette élastique (Faltinsen) |
| J15 Amarrage | Amarres dynamiques | MoorDyn (BSD-3) en référence ; amarres simples réécrites | MoorPy quasi-statique |
| J16 Capteurs | NMEA, AIS | pynmea2 (MIT), pyais (MIT) | Écriture directe des phrases (IEC 61162-1) |
| J18 ECDIS | Lire S-57, symboliser | GDAL/OGR S-57 par pyogrio (MIT) dans l'atelier ; symboles et règles S-52 d'OpenCPN `data/s57data` (GPL-2) ou du catalogue S-101 de l'OHI ; Njord (Apache-2.0) comme modèle de chaîne | OpenCPN externe alimenté en NMEA par Pytheas (aucune reprise de code) |
| J19 Vue 3D de Calais | Terrain | Terrain3D (MIT, GDExtension ; Compatibility depuis 1.0) | Maillage du relief calculé par l'atelier (Python) |
| J19 | Amers de Calais | 3D Warehouse : *Phare de Calais* (gielce, 5 282 polygones), *Hotel de Ville Calais* (Adrian H., beffroi compris), *Notre Dame Du Calais* (Adrian H.) ou *Eglise Notre Dame de CALAIS* (cosmic92) | Modélisation par nous d'après photos (Wikimedia Commons) |
| J19 | Végétation, dispersion | ProtonScatter (MIT) + arbres CC0 de Poly Haven | Spatial Gardener (MIT) |
| J19 | Textures (béton, enrobé, rouille, peinture) | ambientCG et Poly Haven (CC0) | — |
| J20 Radar (provisoire) | « Faux magnétron » vers un afficheur existant | Le processus radar de Pytheas **se fait passer pour une antenne Navico** (rayons UDP en multidiffusion, § 9.4) ; affichage par **Mayara** (Apache-2.0 : PPI, ARPA IMM-Kalman, CPA/TCPA) ou par radar_pi d'OpenCPN (GPL-2) | Flux protobuf direct vers Mayara (WebSocket) |
| J20 Radar (définitif) | Échos, fouillis, client radar ARPA de passerelle | Échos en numpy d'après l'algorithme de Bridge Command (GPL-2, `RadarCalculation.cpp`, relu et réécrit) et le fouillis de mer du NRL ; client radar Phileas aux fonctions IEC 62388 ; pistage d'après l'ARPA de Mayara (Apache-2.0, IMM à 3 modèles) avec filterpy ou Stone Soup (MIT) comme référence | Bridge Command comme banc de comparaison |
| J7/J16 Sons | Sifflet, machine, propulseurs, vent, pluie, mer | Freesound filtré CC0 ; sifflets et alarmes **synthétisés** (fréquences de l'annexe III du RIPAM, sons du code des alertes de l'OMI) ; moteur synthétisé (enginesound, MIT) | Sonniss GDC (gratuit, sans redistribution brute) |
| J25 Joysticks | Manettes HID | Rien à reprendre : pilote SDL3 intégré à Godot depuis 4.5 ; base SDL_GameControllerDB (zlib) déjà incluse | — |

## 2. Ciel, nuages, météo, jour et nuit, pluie, brouillard (J12)

| Ressource | Auteur | Lien | Licence (vérifiée) | Godot / Compatibility | Taille | Qualité | Effort | Rangement |
|---|---|---|---|---|---|---|---|---|
| **Sky3D** (soleil, lune et phases, étoiles, nuages 2D, brouillard, heure) | Cory Petkovsek (TokisanGames), d'après TimeOfDay de J. Cuéllar | <https://github.com/TokisanGames/Sky3D> | MIT (`LICENSE.txt`, © 2023-2025 C. Petkovsek ; shaders MIT © 2020 J. Cuéllar). **Ressources tierces** : voie lactée `Milkyway.jpg` et `StarField.jpg` = « The Milky Way panorama by ESO/S. Brunier », **CC BY 4.0** (crédit visible exigé, écran de démarrage conseillé par l'ESO) ; carte de la Lune `MoonMap.png` déclarée MIT « © 2019 GPoSM » mais tirée d'un site de modèles gratuits (provenance douteuse) | Godot 4.3+ ; Forward, Mobile **et Compatibility** (réglages conseillés en Compatibility : *Sky Contribution* 0,75, *Fog Density* 0,01) | ≈ 14 Mo (dépôt) | ★★ (★★★ la nuit) | M : brancher l'heure et la position de Pytheas (soleil publié) au lieu de son horloge | Dépôt (`phileas/addons/sky_3d/`), en remplaçant la Lune par la NASA CGI Moon Kit |
| NASA CGI Moon Kit (textures de la Lune, LRO) | NASA SVS | <https://svs.gsfc.nasa.gov/4720> | Œuvre de la NASA, réutilisation libre selon les directives médias de la NASA (**à vérifier** sur la page) | texture | quelques Mo | ★★★ | F | Dépôt |
| Sunshine Clouds 2 (nuages volumétriques en lancer de rayons) | Bonkahe | <https://github.com/Bonkahe/SunshineClouds2> | MIT | Godot 4.4+ ; shader de calcul et *Compositor* : **Forward+ seulement** | ≈ 166 Mo (dépôt avec démo) | ★★★ | M | Dépôt (niveau `eleve`) |
| Volumetric clouds demo | Clay John | <https://github.com/clayjohn/godot-volumetric-cloud-demo> | MIT | ciel en lancer de rayons, Vulkan seulement | 9 Mo | ★★ | M (idées) | Lecture seulement |
| Celestial Shader 2 (ciel simple, nuages animés) | ProfesorShader | <https://godotshaders.com/shader/celestial-shader-2/> | CC0 (code) | `shader_type sky`, tous moteurs | < 50 Ko | ★ | F | Non retenu (le ciel actuel de Pytheas fait mieux) |
| TCA Weather System (presets météo, pluie, brouillard, transitions) | kS222138 | <https://github.com/kS222138/TCA_Weather_System> | MIT | Godot 4.6 ; moteur non précisé | petit | ? (37 étoiles, projet de mars 2026) | — | Idées seulement |
| Cartes HDRI de ciel (ciels couverts, crépuscules, nuit) | Poly Haven | <https://polyhaven.com/hdris> | CC0 (<https://polyhaven.com/license>) | panorama de ciel, tous moteurs | 1 à 100 Mo selon résolution | ★★★ (ciel figé) | F | Paquet (lourd) ou dépôt en 2K |
| Brouillard volumétrique de Godot | Godot | documentation *Volumetric fog* | MIT | **Forward+ seulement** ; en Compatibility : brouillard de profondeur et de hauteur de l'`Environment` | — | ★★★ | F | — |
| Pluie | — | déjà faite en 0.15.1 (`vue3d/pluie.gd`) | — | — | — | — | — | — |

Recommandation J12 : **Sky3D** pour les astres et la nuit (étoiles, phases de la Lune, ce que la passerelle voit
vraiment), en gardant la couverture nuageuse et le voile de la 0.15.1 ; Sunshine Clouds 2 en option au niveau
`eleve`. Le brouillard de visibilité reste celui de l'`Environment` (seul commun aux trois niveaux), calé sur la
visibilité publiée par le serveur.

## 3. Navires PNJ, bouées (J8 suite, J10, J21)

Sources passées en revue : Sketchfab (API, filtres CC0, CC-BY, CC-BY-SA, CC-BY-NC), 3D Warehouse (API), OpenGameArt,
Poly Pizza, Kenney, Quaternius, Bridge Command, CGTrader et TurboSquid gratuits. Les modèles Sketchfab se
téléchargent après connexion, au format d'origine plus un glTF converti par Sketchfab. Les modèles de la 3D Warehouse
se téléchargent en `.skp` (versions 2017 à 2025), **en `.glb` pour la plupart**, en `.kmz` (Collada `.dae` dedans)
ou en `.zip` (Collada) : pas besoin de SketchUp.

Les nombres de faces Sketchfab sont des triangles ; ceux de la 3D Warehouse sont des polygones SketchUp. **Aucun
modèle n'a l'intérieur de la passerelle**, sauf mention.

### 3.1 Sketchfab (licences CC vérifiées par l'API, 29/10/2026)

| Type | Modèle | Auteur | Lien | Licence | Faces | Qualité | Livrée réelle | Remarques |
|---|---|---|---|---|---|---|---|---|
| Porte-conteneurs | Container Ship | RM02 | <https://sketchfab.com/3d-models/aaa41cca946b4a08bc08cf692b7757be> | CC-BY 4.0 | 189 k | ★★ | non | conteneurs de 40 pieds, « use it for whatever you want » |
| Porte-conteneurs | Container Ship (low poly) | LavaWave | <https://sketchfab.com/3d-models/4f7cf10593824061bfe2e36ffd823cde> | CC-BY 4.0 | 20 k | ★ | non | lointain seulement |
| Porte-conteneurs | Container Ship 03 | gogiart (agt14032013) | <https://sketchfab.com/3d-models/931fb30ec63a40c6a1ebfe51a454263c> | CC-BY 4.0 | 1,3 M | ★★★ | à vérifier | très lourd, OBJ/DAE |
| Cargo | Cargo ship | hungry_drifter | <https://sketchfab.com/3d-models/b7c97df584824ca682d26daabf401f87> | CC-BY 4.0 | 73 k | ★★ | non | |
| Cargo | Small Cargo Ship | Styx (588276) | <https://sketchfab.com/3d-models/6362d3e9b11e4396aaafa854c3aa6f06> | CC-BY 4.0 | 51 k | ★★ | non | textures 4K, projet d'école |
| Cargo | Cargo Ship 02 | gogiart | <https://sketchfab.com/3d-models/22135f8937194b6aba964b05e3608620> | CC-BY 4.0 | 565 k | ★★★ | à vérifier | |
| Vraquier | Bulk Carrier – TFCC HERITAGE | Gwenaël Hervé | <https://sketchfab.com/3d-models/e78b4f1fdc094a63bb7d6c24d8e7e7dd> | CC-BY 4.0 | 18 k (14 794 triangles annoncés, 18 objets) | ★★ | compagnie inventée | parties séparées |
| Vraquier | Alassia M/V Cymona Eagle (2024) | FHA_studios | <https://sketchfab.com/3d-models/ed358cd364ea4b5380d00b6957d12718> | CC-BY 4.0 | 21 k | ★★ | **oui** (Alassia) | léger |
| Vraquier | Bulk Carrier | medialog | <https://sketchfab.com/3d-models/93c076900f004102b78dfac989efae1d> | CC-BY 4.0 | 1,6 M | ★★★ | à vérifier | très lourd |
| Pétrolier | **Tanker Ship** (Suezmax, 322 × 47 m) | Art Blender | <https://sketchfab.com/3d-models/96ebf61af42b4062ae98a6ad848e1a25> | CC-BY 4.0 | 193 k | ★★★ | non | le même auteur annonce un méthanier |
| Pétrolier | Oil tanker | factorydottcat | <https://sketchfab.com/3d-models/63339c2e2f274672a9bdcf924864ae62> | CC-BY 4.0 | 711 k | ★★★ (à voir) | à vérifier | lourd |
| Pétrolier | Tanker | gogiart | <https://sketchfab.com/3d-models/31bb4e748801479ea5eab0b297d68622> | CC-BY 4.0 | 1 M | ★★★ | à vérifier | OBJ/DAE |
| Remorqueur | **Rastar 3200 tugboat** | Brout (davidbroutian) | <https://sketchfab.com/3d-models/1bbadbe4ab0a4b2599cd3f450942e6fe> | CC-BY 4.0 | 47 k | ★★★ | non (type Robert Allan RAstar) | « prêt pour moteurs de jeu » |
| Remorqueur | Tug Boat / Tug Boat 02 | gogiart | <https://sketchfab.com/3d-models/2260a148c83c41c0b9ffc491f8ee7863> | CC-BY 4.0 | 0,7 à 1,2 M | ★★★ | à vérifier | lourds |
| Remorqueur | Tug Boat | Ratsmith6 | <https://sketchfab.com/3d-models/f139f10ec0a54d07a24700fb96e0809a> | **CC-BY-NC-SA 4.0** | 78 k | ★★ | à vérifier | NC : privé seulement |
| Ro-pax | **PRIDE OF KENT (P&O Ferries)** | iPierre | <https://sketchfab.com/3d-models/f7c269fbb81e4072b72e28b085e52c7e> | CC-BY 4.0 | 464 k | ★★★ | **oui** (P&O, Douvres–Calais) | ferry de la ligne de Calais |
| Ro-pax | MS Côte d'Opale – DFDS – Stena E-Flexer | iPierre | <https://sketchfab.com/3d-models/824ceeba9b0e40e0857a4e0e22f4f176> | **aucune : non téléchargeable** | 2,8 M | ★★★ | oui (DFDS) | **le seul E-Flexer réaliste trouvé** ; demander l'autorisation à l'auteur (voir § 3.4) |
| Ro-pax | Côtes des Dunes (DFDS Seaways) | iPierre | <https://sketchfab.com/3d-models/dc9a4356ba7d43de8f4c8d500b6969c2> | non téléchargeable | 294 k | ★★★ | oui | idem |
| Ro-pax | Viking Line Mariella, Amorella, Gabriella, Viking Grace, Viking Glory, Silja Europa, Silja Symphony… | FHA_studios (FHA_ships) | <https://sketchfab.com/FHA_ships/models> (ex. Mariella <https://sketchfab.com/3d-models/79d501a62ebc4a8283c20eeccdfcec98>) | CC-BY 4.0 | 20 à 100 k | ★★ à ★★★ | **oui** (Viking Line, Silja) | très bon rapport finesse/poids pour des PNJ |
| Ro-pax | Scandlines Hybrid Ferry ; Red Funnel Ferry | Gman The Cruise Dude | <https://sketchfab.com/3d-models/e73c8075916b4e9784299a0a806704f7> | CC-BY 4.0 | 370 k ; 553 k | ★★ | oui | origine des modèles à vérifier (auteur prolifique, pas de description) ; certains de ses modèles sont **CC-BY-ND** (écartés) |
| Ro-pax | Ferry Vehicle Carrier | gogiart | <https://sketchfab.com/3d-models/67659321a0184551a6e247cfdb0d21e3> | CC-BY 4.0 | 2,6 M | ★★★ | non (« pure invention ») | très lourd |
| Ro-pax | Hailuoto car ferry L/A Meriluoto | snowsoup | <https://sketchfab.com/3d-models/44eaf2dd56b74e76a310d2e532957dbe> | CC-BY 4.0 | 83 k | ★★ | oui (bac finlandais) | petit bac |
| Pêche | Fishing Trawler 44.2m ; Fishing Vessel 02, 03, IV | gogiart | <https://sketchfab.com/3d-models/856589e1b5ec4099a0d3f4ca95da1901> | CC-BY 4.0 | 0,2 à 2 M | ★★★ | à vérifier | |
| Pêche | Fishing boat (bois) | Pabooklas | <https://sketchfab.com/3d-models/f4b38ccf5ffb46018aa7931c0e106654> | CC-BY 4.0 | 7 k | ★★ | non | une matière 4K |
| Pêche | Trawler (low poly) | JasperTobias | <https://sketchfab.com/3d-models/421f3239115c44539686fcb62835f115> | CC-BY 4.0 | 5 k | ★ | non | couleurs plates |
| Pilotine | Pilot III ; Pilot II | gogiart | <https://sketchfab.com/3d-models/2463ee0e968d455dbc829a5e2c4f545d> | CC-BY 4.0 | 383 k ; 101 k | ★★★ | à vérifier | |
| Servitude | Buoy-laying-Vessel II (baliseur) | gogiart | <https://sketchfab.com/3d-models/8a62cbaec8384e799a7df8d21148015a> | CC-BY 4.0 | 729 k | ★★★ | à vérifier | crédite aussi « Ocean Buoy v.1 » de TSB3DMODELS |
| Plaisance | Yacht | Sergei (sergeif) | <https://sketchfab.com/3d-models/0dd451f295d049cea20c17d3ffa87ee3> | CC-BY 4.0 | 8,5 k | ★★ | non | léger |
| Plaisance | Sailboat | sergeif | <https://sketchfab.com/3d-models/76d0b1e24be14d2f9a524bfce3001aeb> | CC-BY 4.0 | 2,5 k | ★ | non | |
| Patrimoine | MV Spartan (puffer), SY Carola, RNLB Jane Anne… | Scottish Maritime Museum | <https://sketchfab.com/ScottishMaritimeMuseum> | **CC0** | 50 à 500 k (numérisations) | ★★★ | — | navires de musée, peu utiles en PNJ |
| Bouée | Harbor Navigation Buoy | MisterH (TGVMisterH) | <https://sketchfab.com/3d-models/62f7c151f4c048508b8cf5526f8588f9> | CC-BY 4.0 | 15 k | ★★ | — | à repeindre selon l'AISM |
| Bouée | Red / Green Marine Navigation Buoy | Muyaya Concept | <https://sketchfab.com/3d-models/519c88ea6d464e29988515af989a96e6> | CC-BY 4.0 | 1,3 k | ★ | — | |
| Bouée | Starboard Bifurcation Buoy | Replik8 Studios | <https://sketchfab.com/3d-models/6e13985b5dc949adaaf1a678a921d5b1> | CC-BY 4.0 | 1,7 k | ★★ | — | |

### 3.2 3D Warehouse (Trimble ; licence générale des modèles, voir § 0 et § 14)

Polygones et formats relevés par l'API. Les modèles « géoréférencés » viennent de l'ancien programme Google Earth :
peu de polygones, textures photographiques, crédibles de loin.

| Type | Modèle | Auteur | Lien | Polygones | Formats | Qualité | Livrée réelle |
|---|---|---|---|---|---|---|---|
| Ro-pax | **Port of Dover – Spirit of France** (P&O, ligne Douvres–Calais) | Martin Feledziak | <https://3dwarehouse.sketchup.com/model/e695c60b3ebfe79c27bbf62ee1ce9059> | 569 | glb 1,3 Mo, kmz, skp | ★★ (texture photo) | oui |
| Ro-pax | P&O Car ferry (classe Pride of Burgundy/Canterbury, « Google Earth ready », © Liam Smyth 2007) | Liam Smyth | <https://3dwarehouse.sketchup.com/model/ad6e136b9924ab9cd6752432b291556b> | 3 426 | glb 0,7 Mo, kmz, skp | ★★ | oui |
| Ro-pax | Pride of Burgundy | Martin Feledziak | <https://3dwarehouse.sketchup.com/model/u4f92d3c6-e83c-4a8e-9323-8d7804ddf25a> | 1 855 | glb 0,8 Mo, kmz, skp | ★★ | oui |
| Ro-pax | Ro Ro vessel Coraggio (199 m, Grimaldi) | PM3D | <https://3dwarehouse.sketchup.com/model/4fbc7c634bd4488798b8c800ae001b66> | 13 071 | glb 1,3 Mo, dae (zip), skp | ★★ | oui |
| Ro-pax | TT-Line Ferry « Peter Pan » | LIGHTHOUSE Design | <https://3dwarehouse.sketchup.com/model/c8bf6214bb103e734780accc80487d73> | 45 912 | glb 2,4 Mo, dae, skp | ★★★ | oui |
| Pêche | Trawler – Fishing Vessel (chalutier arrière 55 m, « feel free to download/use ») | Finnbogi B. | <https://3dwarehouse.sketchup.com/model/d7fe3d95cde66115874f0e42f84eb4f5> | 2 935 | glb 0,6 Mo, dae, skp | ★★ (inachevé) | non |
| Pêche | UK fishing trawler (« Our Star », fictif) | Trawlerman | <https://3dwarehouse.sketchup.com/model/9e9c17cbf2703f2d4991401e3ad13723> | 38 493 | glb 4,7 Mo, dae, skp | ★★★ | non |
| Pêche | Chalutier (breton, d'après maquette) | guenobzh | <https://3dwarehouse.sketchup.com/model/c9aa34ebf75dc5403985045ebbb0e3c1> | 1 214 | glb 0,3 Mo, dae, skp | ★ | non |
| Pétrolier | TI Africa (ULCC 380 m) | Adonis Limes | <https://3dwarehouse.sketchup.com/model/6a43eb690d0157bddeadc9ca0263db5a> | 24 675 | glb 3,1 Mo, dae, skp | ★★ | oui |
| Pétrolier | ULCC class Tanker (sans safran ni hélice) | thom V. | <https://3dwarehouse.sketchup.com/model/12e012fc28fc8d784de203ef6842ee61> | 7 751 | glb 1,7 Mo, dae, skp | ★★ | non |
| Pétrolier | Oil Tanker | treras93 | <https://3dwarehouse.sketchup.com/model/2ca06dc9165d4cdf5fbe3e7e4d41e98c> | 1 004 | glb 0,2 Mo | ★ | non |
| Pilotine | Pilot Boat | Jan V. | <https://3dwarehouse.sketchup.com/model/54a3ffda-d9ad-4669-89e5-66dae3a0c53b> | 5 786 | glb 1,1 Mo, dae, skp | ★★ | non |
| Pilotine | PILOT L321 (pilotine d'Helsinki) | maalle heitetty kippari | <https://3dwarehouse.sketchup.com/model/d6a7ec6e21e58835f650f4803ec7962d> | 3 726 | glb 0,7 Mo, dae, skp | ★★ | oui |
| Remorqueur | 20m Pusher Tug | Savlich | <https://3dwarehouse.sketchup.com/model/a7771dfc-4971-4229-b361-4defeae07d79> | 32 069 | glb 5 Mo, dae, skp | ★★★ | non |
| Porte-conteneurs | **container ship** (signalé par ETDEL ; coque détaillée, passerelle peu détaillée, hélice de disastermanx ; 2008 ; 8 618 téléchargements) | RBI | <https://3dwarehouse.sketchup.com/model/3b7552b496c52868c1aef9f756f99e0b> | 10 920 (30 matières) | glb 1,0 Mo, dae (zip 0,5 Mo), kmz, skp | ★★ | à vérifier (30 matières, pas de texture photo) |
| Porte-conteneurs | **CMA CGM Marco Polo Container Ship** | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/2ae13568-262e-4ba6-8e57-1d35eb14b484> | 47 328 | glb 4,6 Mo, dae (zip 2,6 Mo), skp | ★★★ | **oui** (CMA CGM) |
| Porte-conteneurs | CMA CGM Cendrillon | najih | <https://3dwarehouse.sketchup.com/model/d789a811-33ca-4eba-9ade-8da446da5332> | 7 193 | glb 4,7 Mo, dae, skp | ★★ | oui |
| Porte-conteneurs (feeder 158 × 24 m) | Containerships VII full | maalle heitetty kippari | <https://3dwarehouse.sketchup.com/model/235cd7e045497118642f9e27aaf0c47a> | 10 395 | glb 3,2 Mo, dae, skp | ★★ | oui (Containerships) |
| Porte-conteneurs | Containerschiff « Majestic » (Trans Atlantic, avec plate-forme hélicoptère) | Nikolas Ebner | <https://3dwarehouse.sketchup.com/model/u95305957-6a5e-463f-ab8e-d78cb75f42e0> | 57 329 | glb 6,3 Mo, dae, skp | ★★ | oui |
| Porte-conteneurs | Navio porta-conteiner | Marcos S. | <https://3dwarehouse.sketchup.com/model/4adb08a459076889574b6f4c9eeb8eea> | 7 279 | glb 1,3 Mo, dae, kmz, skp | ★★ | à vérifier |
| Porte-conteneurs (lointain) | Hapag Lloyd St. Louis Express ; CMA CGM Cassiopeia ; Container Vessel Eurokai | elhakimi | <https://3dwarehouse.sketchup.com/model/910a39a134724c92f844908ba1f92aa1> | 600 à 1 300 (texture photo) | glb 2 à 7 Mo, kmz | ★★ de loin | oui |
| Pétrolier | **Borgsten Oil Tanker** | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/36990234-aa43-4612-95e4-4daf87c3b68b> | 33 319 | glb 3,3 Mo, dae, skp | ★★★ | oui |
| Pétrolier | Esso Normandie (inspiré) | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/c9a04a9f-5ea4-45e2-b9fc-f525134ba55a> | 103 214 | glb 5,7 Mo, dae, skp | ★★★ | oui (Esso) |
| Ro-ro | Hawaiian Highway RO/RO ship (transporteur de voitures) | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/de3a8f99-917b-44df-b022-ef4748abc46c> | 24 113 | glb 3,5 Mo, dae, skp | ★★★ | oui |
| Ro-pax | **Barfleur ferry** (Brittany Ferries, IMO 9007130 ; signalé par ETDEL) | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/d2384793-3efb-42da-aa9c-1d2fdae31f80> | 100 058 (**180 matières**, 3 calques, unités en mètres) | glb 12,0 Mo, dae (zip 7,1 Mo), skp 7,5 à 17 Mo, usdz | ★★★ | oui (Brittany Ferries) |
| Ro-pax | Fjord 1 Ferry | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/ee8a178e-29a0-45b5-98db-2c644717207c> | 44 365 | glb 5,4 Mo, dae, skp | ★★★ | oui (Fjord1) |
| Remorqueur | Tow boat Atlas (« inspiré du jeu *Ship Simulator* ») | @SeaArchitecture | <https://3dwarehouse.sketchup.com/model/d0d7ef89-daa4-4ad6-9374-16f92accab52> | 18 056 | glb 2,9 Mo, dae, skp | ★★ | non ; **origine à vérifier** (inspiré d'un jeu commercial) |

Autres collections utiles du même type : **@SeaArchitecture** (39 modèles : paquebots, rouliers, pétroliers,
bétaillères, porte-conteneurs, ferries ; modélisation soignée et homogène, 20 à 100 k polygones), Martin Feledziak
(ferries P&O, DFDS, ports de Douvres, Hull, Newcastle), Finnbogi B. (chalutiers de 50 à 79 m), elhakimi (navires et
portiques des ports de Hambourg, Brême, Le Havre, en texture photo).

**Le *Barfleur* de @SeaArchitecture (« peut-être un peu trop modélisé ») est utilisable après allègement.**
100 058 polygones pour 158 m, c'est raisonnable pour un navire vu de près ; le vrai coût est dans les **180
matières** (180 appels de dessin par instance, rédhibitoire en Compatibility). Allègement proposé : fusion des
matières dans un atlas unique (cuisson de la couleur et de l'occlusion), suppression des pièces invisibles depuis
l'extérieur (intérieurs, dessous des ponts), décimation vers 30 à 40 k triangles pour la vue rapprochée, deux niveaux
de détail générés à l'import (≈ 8 k et ≈ 1,5 k) et un imposteur au-delà de 3 à 4 milles ; les batayoles et mains
courantes passent en texture alpha. Résultat attendu : 1 à 2 appels de dessin, quelques Mo de textures. La boîte
englobante annoncée (593 × 150 × 729 m) dépasse de loin le navire : la scène contient sans doute d'autres objets
(repères, plan) à supprimer à l'ouverture.

### 3.3 Autres sources

| Ressource | Auteur | Lien | Licence | Qualité | Remarque |
|---|---|---|---|---|---|
| Container ship full / empty (`.blend`, 6,5 et 1,2 Mo) | Sketlux | <https://opengameart.org/content/container-ship-full> | CC0 | ★ | fait pour Freeciv |
| Ships Pack (6 navires simples, sans texture) | Quaternius | <https://quaternius.com/packs/ships.html> | CC0 | ★ | stylisé |
| Watercraft Kit | Kenney | <https://kenney.nl/assets/watercraft-kit> | CC0 | ★ | stylisé |
| Modèles de Bridge Command (bouées AISM complètes : cardinales, latérales, eaux saines, danger isolé, spéciales ; Othership : Alkmini, CSL Wattle, cargos, ferry, chalutier, remorqueurs, yachts, radeau, homme à la mer) | J. Packer, Ragnar, J. Simpson, et autres | <https://github.com/bridgecommand/bc/tree/master/bin/Models> | **GPL-2** pour les modèles de Ragnar, J. Simpson et J. Packer ; **les autres seulement avec Bridge Command** (permission de l'auteur requise) ; auteur de chaque modèle dans la documentation | ★ à ★★ (format `.x` DirectX, anciens) | vérifier l'auteur modèle par modèle ; les bouées sont un bon point de départ en GPL |
| CGTrader gratuit : *Oil tanker covered with rust* (≈ 1 500 polygones, 3ds Max et USD, fait pour Train Simulator) | — | <https://www.cgtrader.com/free-3d-models/industrial/other/oil-tanker-covered-with-rust> | Royalty Free, « no AI » | ★ | redistribution brute interdite |
| TurboSquid : *Stena Edda* (E-Flexer, 89 $) | — | <https://www.turbosquid.com/3d-models/stena-edda-2466738> | **Editorial** | ★★★ | payant et éditorial : écarté (décision d'achat à ETDEL) |

### 3.4 Le Stena E-Flexer

Aucun modèle libre ni gratuit d'E-Flexer n'a été trouvé (Sketchfab, 3D Warehouse, CGTrader, TurboSquid, Free3D,
recherche générale). Repères de la classe (niferry.co.uk, d'après Stena RoRo) : 214,5 m hors tout, 202 m entre
perpendiculaires, 27,8 m de largeur, 6,4 m de tirant d'eau, 10 ponts dont 3 à passagers, 3 100 mètres linéaires sur
3 ponts ; série allongée (n° 7 et 8) : 237,9 à 239,7 m.

| Source | Ce que c'est | Téléchargeable | Prix, format, licence | Exploitable |
|---|---|---|---|---|
| **Reality Modelling** (Royaume-Uni), *Stena Embla (IMO 9807322) and Stena Estrid (9807293)* <https://www.realitymodelling.uk.com/product/stena-embla-imo-9807322-and-stena-estrid-9807293/> | modèle 3D professionnel de contenu de simulation (catalogue de 259 modèles maritimes, ports compris) : **32 585 triangles au LOD 1**, texture principale **4 096 × 2 048** + alpha 512 × 256 ; 6 images d'aperçu | **non** (pas de boutique) | **prix, formats et licence non indiqués : sur demande** (page « Contact us ») ; seule mention légale : politique de confidentialité | **le meilleur candidat réaliste** ; budget et texture adaptés à un simulateur ; achat = décision d'ETDEL ; demander : prix, formats (FBX/OBJ ?), licence d'usage dans un simulateur privé, LOD fournis, passerelle intérieure ou non |
| **niferry.co.uk**, *Stena E-Flexer – Stena's new class of Ro-Pax ferries* <https://www.niferry.co.uk/stena-e-flexer-new-stena-ropax-ferries/> | page d'amateur très documentée : caractéristiques, photos de construction (AVIC Weihai), rendus Stena RoRo, Deltamarin, Brittany Ferries, DFDS | aucun modèle, **aucun plan d'ensemble ni plan de pont** ; un seul profil latéral, **non officiel** (S. Tarbox) | « Unauthorised reproduction or distribution is strictly prohibited » ; photos créditées à Stena Line, AVIC, TTS, etc. | **références visuelles seulement** (proportions, livrées, poupe du *Galicia*) ; ne pas en tirer de textures copiées |
| Sketchfab, *MS Côte d'Opale* (iPierre) | modèle très détaillé (2,8 M faces) | **non** | aucune licence | demander l'autorisation à l'auteur |
| TurboSquid, *Stena Edda* (89 $) | modèle E-Flexer | oui | **Editorial** | écarté (ne couvre pas un simulateur) |

Pistes, par ordre : (1) demander un devis à Reality Modelling ; (2) écrire à iPierre (Sketchfab) ; (3) améliorer le
modèle maison (§ 3.6) ; (4) adapter un roulier à passagers proche (§ 3.6). C'est ETDEL qui écrit et qui décide d'un
achat.

### 3.5 Modèles signalés par ETDEL le 29/10/2026 (3D Warehouse, licence 3D Warehouse)

Aperçus regardés sur la page publique (images de prévisualisation, aucun modèle téléchargé).

| Lien | Ce que c'est | Auteur | Polygones / matières | Dimensions | Formats | Livrée | Intérieur | Avis |
|---|---|---|---|---|---|---|---|---|
| <https://3dwarehouse.sketchup.com/model/f4aaf2ab50ced18798b8c800ae001b66> | ***Blandine Delmas***, porte-conteneurs et vraquier à grues (1986, 23 275 GT, 176,4 × 30 m) ; grues articulées, panneaux de cale, château arrière | PM3D (2010 ; 4 360 téléchargements) | 28 826 / 61 | 167,7 × 44,7 × 32,1 m (boîte englobante ; grues comprises) | glb 1,8 Mo, dae (zip 0,8 Mo), skp | **oui** (Delmas, cheminée bleue) | non | ★★ ; bon cargo polyvalent PNJ, couleurs plates à retexturer |
| <https://3dwarehouse.sketchup.com/model/bd4617b9bab17ebd7fe612cf6dda940> | **scène** *Rostock Port with Ferry « Prins Joachim »* (Scandlines) : terminal, rampes, grue, remorques, et le ferry | LIGHTHOUSE Design (2009 ; 3 840 téléchargements) | 61 125 / 189 | 492 × 42 × 267 m (scène entière) | glb 5,2 Mo, dae (zip 1,8 Mo), kmz, skp | **oui** (Scandlines) | non | ★★ ; utile pour **extraire le ferry** et des éléments de terminal (rampe, passerelle piétons, parc à remorques) |
| <https://3dwarehouse.sketchup.com/model/uf42a98bd-8c9e-42a6-8dca-6084aa36f7e1> (identifiant **avec** le « u » : sans lui, 404) | ***Knossos Palace*** (Minoan Lines), ferry rapide de 2000 (réel : 214 × 26,4 m) | phaxmodels (2015 ; 1 628 téléchargements) | 20 544 / 50 | 216,2 m de long (boîte de 43,4 m de large : ailerons et embarcations ?) | glb 3,4 Mo, dae (zip 2,3 Mo), skp | **oui** (Minoan Lines) | non | ★★ ; **même longueur que l'E-Flexer** (voir § 3.6) |
| <https://3dwarehouse.sketchup.com/model/6ed87718-e311-498a-a4ac-5ebb6ce53c54> | **collection** « BSC, TT LINE, RORO SPEED, SILJA, ANEK, STENA, TIRRENIA » : plusieurs rouliers posés côte à côte sur un disque d'eau de 4 km | gladioverto W. (2018 ; 630 téléchargements) | 409 554 / 301 | 4 138 m (disque d'eau) ; 61,9 m de haut | glb 25 Mo, dae (zip 11,7 Mo), skp 15 à 37 Mo | **oui** (TT-Line, Silja, Anek, Stena, Tirrenia…) | non | à ouvrir pour voir quels navires ; chaque navire à extraire ; le même auteur a des ferries indonésiens (*kmp*) |
| <https://3dwarehouse.sketchup.com/model/84251447-b95b-432e-9213-8068ba91847f> | ***BC Ferries SuperCruiseferry Concept*** : navire **imaginaire** « directement inspiré des *Stena Britannica* et *Stena Hollandica* » (Superferry de 240 m, pas E-Flexer) ; l'auteur l'avoue « bien trop long et bien trop haut » ; arrière revenu à une poupe classique | Donato T. (2016 ; 279 téléchargements) ; « libre d'usage, me citer si vous republiez sur la Warehouse » | 7 445 / 18 | 296 × 38 × 32 m | glb 0,8 Mo, dae, skp, **stl** | BC Ferries (fictive) | ponts garages schématiques | ★ ; **à écarter pour l'E-Flexer** (§ 3.6) |

### 3.6 E-Flexer : adapter un modèle proche ou améliorer le nôtre ?

**Évaluation du *BC Ferries SuperCruiseferry Concept* (proposé par ETDEL).** Comparé à l'E-Flexer
(`docs/references_visuelles/eflexer_*`) :

| Critère | E-Flexer | BC Ferries Concept | Écart |
|---|---|---|---|
| Longueur hors tout | 214,5 m | ≈ 296 m (boîte englobante) | +38 % : réduction de 0,72 qui écrase les hauteurs de pont si on la fait uniformément |
| Largeur | 27,8 m | ≈ 38 m (boîte ; coque ≈ 32 à 35 m ?) | trop large |
| Rapport L/B | 7,7 | ≈ 7,8 à 8,5 | voisin, c'est le seul point commun |
| Hauteur | 10 ponts, superstructure haute à l'avant | « bien trop haut » (auteur), long bloc plat | à reprendre |
| Passerelle | très en avant (≈ 15 % de L), façade verticale vitrée sur deux niveaux, ailerons couverts | passerelle à l'extrême avant au niveau du pont supérieur, sans façade | à refaire entièrement |
| Superstructure | de la passerelle jusqu'à ≈ 70 % de L, puis pont garage supérieur ouvert | bloc continu bas sur toute la longueur, dôme vitré à l'avant | à refaire |
| Cheminée | à l'arrière de la superstructure, large, carénée | au milieu, carénée haute | à déplacer et redessiner |
| Niche des embarcations | latérale, au milieu, sur deux ponts | **absente** | à creuser |
| Arrière | pont garage ouvert, gradins, poupe à tableau | poupe classique (l'arrière carré initial a été retiré) | à refaire |
| Étrave | évasée, haute, bulbe | étrave fine de navire rapide | à refaire |
| Détail | — | 7 445 polygones, 18 matières, surfaces planes, hublots en simples rectangles | faible |

Verdict : **il n'en resterait que la coque en plan, et encore**. Tout ce qui fait reconnaître un E-Flexer (façade de
passerelle, niche des embarcations, cheminée arrière, arrière en gradins) est à refaire : c'est plus long que de
partir de notre modèle, dont les proportions ont déjà été calées sur les remarques d'ETDEL en 0.15.1.

**Candidats plus proches (rouliers à passagers, 3D Warehouse).**

| Candidat | Dimensions réelles | Silhouette | Ce qu'il faudrait faire | Effort | Résultat attendu |
|---|---|---|---|---|---|
| ***Knossos Palace*** (phaxmodels, 20 544 polygones) | 214 × 26,4 m (L presque égale ; B à porter à 27,8 m, +5 %) | passerelle à l'avant, superstructure longue, **embarcations dans une niche latérale au milieu**, cheminée à l'arrière, hélisurface arrière : la disposition générale la plus voisine | élargir de 5 % ; abaisser et raccourcir l'arrière de la superstructure pour ouvrir le pont garage supérieur en gradins ; redessiner la cheminée (large, basse, carénée) et la façade de passerelle (verticale, deux niveaux de vitrage, ailerons couverts) ; épaissir l'étrave ; retexturer entièrement (hublots, baies, livrée) d'après les photos | É (4 à 6 jours de Blender) | ★★ à ★★★ au-delà d'un demi-mille ; de près, des formes de navire rapide (étrave fine) trahissent le modèle |
| ***Ro Ro vessel Coraggio*** (GNV, PM3D, 13 071 polygones) | 199,1 × 26,6 m (L +8 %, B +5 %) | roulier à passagers à logements avant et pont garage arrière ouvert, cheminée à la poupe | allonger de 8 % ; prolonger la superstructure vers l'arrière jusqu'à ≈ 70 % de L, déplacer la cheminée à sa fin ; creuser la niche des embarcations ; nouvelle façade de passerelle ; retexturer | É (5 à 7 jours) | ★★ ; silhouette générale crédible, mais superstructure à reconstruire pour moitié |
| ***Pride of Kent*** (Sketchfab, CC-BY, 464 k faces) | 179,7 × 28,3 m (B juste ; L +19 %) | ferry transmanche, passerelle avant, superstructure continue, cheminées doubles à l'arrière | allonger de 19 % (déforme hublots et baies : à reprendre), cheminée unique, niche, arrière ; puis allègement massif (464 k → 40 k) | É (une semaine et plus) | ★★ ; très détaillé mais pas de la bonne famille |

**Améliorer notre propre modèle** (`phileas/navires3d/gabarits.gd`, procédural, proportions et organes déjà validés
par ETDEL : passerelle, ailerons couverts, niche sur deux ponts, cheminée, arrière) :
- **textures tirées des photos** d'E-Flexer (rangées de hublots et de baies, portes, mâts, livrée de la classe) :
  projetées sur les faces existantes, sans toucher à la géométrie ; photos des références d'ETDEL ou de Wikimedia
  Commons (CC-BY-SA, auteur par photo), **jamais copiées dans le dépôt** si leur licence ne le permet pas ;
- **détails cuits** dans des cartes de normales et d'occlusion (bordé, joints de tôles, grilles, batayoles en alpha) ;
- quelques volumes ajoutés là où la silhouette se joue (étrave évasée, ailerons, mât radar, embarcations
  détaillées) ;
- effort **M** (2 à 4 jours), résultat ★★★ de loin, ★★ à ★★★ de près, **aucune question de licence**, et le même
  travail sert ensuite au pétrolier et au ferry de 100 m.

**Recommandation.** (1) Demander un **devis à Reality Modelling** : un modèle professionnel de l'*Estrid* ou de l'*Embla*
(32,5 k triangles, texture 4K) est exactement ce qu'il faut, si le prix et la licence conviennent (décision d'ETDEL).
(2) En attendant, ou à défaut : **améliorer notre modèle par les textures et les détails cuits** ; c'est le meilleur
rapport effort/résultat, sans dépendance de licence. (3) Adapter un autre navire seulement pour un E-Flexer **PNJ**
lointain : alors *Knossos Palace* est le moins mauvais point de départ. Le *BC Ferries Concept* est à écarter.

## 4. Calais : amers, port, bâtiments repérés (J11, J19)

Recherche sur la 3D Warehouse (API) et Sketchfab. Rien de récent ni de détaillé pour le port lui-même (Calais
Port 2015, terminal transmanche, jetées, passerelles d'embarquement) : à construire par l'atelier (OSM, BD TOPO,
LiDAR HD) et à compléter par des éléments génériques.

| Amer | Modèle | Auteur | Lien | Polygones | Formats | Qualité | Remarque |
|---|---|---|---|---|---|---|---|
| Phare de Calais (51 m) | **Phare de Calais** | gielce | <https://3dwarehouse.sketchup.com/model/4ede3bc1194c82c750f739116d8e6b1d> | 5 282 | glb 1,5 Mo, kmz, skp | ★★ | géoréférencé, 157 téléchargements, description détaillée |
| Phare de Calais | Phare de Calais | Jan Hendrik Fennema | <https://3dwarehouse.sketchup.com/model/159ed30c-a565-4c9a-a585-142a46037371> | 13 408 | glb 3 Mo, kmz, skp | ★★★ (le plus détaillé) | géoréférencé, récent ; même auteur : phares de Berck et de la Canche |
| Phare de Calais | Calais Lighthouse (« from photographs taken in 2010 ») | Adrian H. | <https://3dwarehouse.sketchup.com/model/ea19c76c4ae270f7c309a6991a9ba5de> | 414 | glb 0,7 Mo, kmz, skp | ★★ (texture photo) | léger, idéal de loin |
| Hôtel de ville et **beffroi** (75 m) | **Hotel de Ville Calais** | Adrian H. | <https://3dwarehouse.sketchup.com/model/4ab0e123b4d3f213c309a6991a9ba5de> | 3 280 | glb 2,2 Mo, kmz, skp | ★★ (texture photo) | le beffroi est la tour de l'hôtel de ville ; aucun modèle « beffroi de Calais » séparé |
| Église Notre-Dame | Notre Dame Du Calais | Adrian H. | <https://3dwarehouse.sketchup.com/model/b4b820b60f4ec5f6c309a6991a9ba5de> | 592 | glb 0,9 Mo, kmz, skp | ★★ | géoréférencé |
| Église Notre-Dame | Eglise Notre Dame de CALAIS | cosmic92 | <https://3dwarehouse.sketchup.com/model/e804f0a6d44db1a8ba82da30dcded00> | 1 675 | glb 0,5 Mo, kmz, skp | ★★ | géoréférencé |
| Théâtre | theatre de calais b, c, d, f | sebro | <https://3dwarehouse.sketchup.com/model/886491941001832260406606908cc771> | ≈ 1 000 | glb 4,4 Mo, kmz | ★★ | |
| Centre administratif | Centre administratif municipal de Calais | Thomas B. (Volumenscène) | <https://3dwarehouse.sketchup.com/model/f8e172e8c39ebe96795b4f448ebdc205> | 1 712 | glb, kmz, skp | ★★ | |
| Front de mer | Calais digue aménagement (projet digue Gaston Berthe) | Jonathan Coquelet | <https://3dwarehouse.sketchup.com/model/58f21686-30f8-4d33-9e0e-25a2bf87b1d8> | 252 043 | skp (29 Mo), zip (47 Mo) | ★★ | **projet**, pas forcément l'état construit ; à recaler |
| Autres | Calais Appartments, Royal Cistern, garages, rue de la Paix | Adrian H. | (recherche « Calais » sur la 3D Warehouse) | 50 à 700 | glb, kmz | ★★ | tissu urbain près de Notre-Dame |
| Aérodrome | aéroport de calais-dunkerque | loukeus66 | <https://3dwarehouse.sketchup.com/model/a0c2a3eddc509e78aac92bbdfb57a9fc> | 500 | glb 0,2 Mo | ★ | peu visible de la mer |
| Douvres (option J26) | Port of Dover (série) | Martin Feledziak | 3D Warehouse | — | glb, kmz | ★★ | |

Non trouvés : Fort Risban, tour du Guet, terminal transmanche, Calais Port 2015, jetées, passerelles. Les dimensions
annoncées par l'API pour les modèles géoréférencés englobent parfois le carré de terrain : à mesurer à l'import.
Photos de référence (pour modéliser ou vérifier) : Wikimedia Commons, catégories *Phare de Calais*, *Port of Calais*,
*Hôtel de ville de Calais* (CC-BY-SA le plus souvent, auteur par photo).

## 5. Intérieurs de passerelle (meubler les timoneries des navires joués, J9 et suite)

| Élément | Modèle | Auteur | Lien | Polygones / faces | Formats | Licence | Qualité |
|---|---|---|---|---|---|---|---|
| Console centrale (exemple d'ETDEL) | **SHIPS DRIVING SYSTEMS 2** (« center panel for a ship's bridge ») | John Tsapakis | <https://3dwarehouse.sketchup.com/model/93de9a12865ed5359c789db9c98cd244> | 29 849 | glb 5,6 Mo, dae (zip 3,4 Mo), skp | 3D Warehouse | ★★ (1 972 téléchargements) |
| Console centrale (petits navires) | CENTRAL CONSOLE FOR NAUTICAL BRIDGE | John Tsapakis | <https://3dwarehouse.sketchup.com/model/ed00300222ceacc795696f73b672b1e8> | 18 322 | glb 3,6 Mo, dae, skp | 3D Warehouse | ★★ |
| Commandes | AZIPOD CONTROLLER ; BOW THRUSTER CONTROLLER | John Tsapakis | <https://3dwarehouse.sketchup.com/model/8b38a4e419ad600419b57f99e21f2763> ; <https://3dwarehouse.sketchup.com/model/e4202dfd00b97b9419b57f99e21f2763> | à relever | glb, skp | 3D Warehouse | ★★ |
| Passerelle intégrée (exemple d'ETDEL) | **Integrated bridge navigation system** (« full and complete equipment », 2013, 1 777 téléchargements, 4 matières) | Laurentiu | <https://3dwarehouse.sketchup.com/model/c6e2ce5a64d02fff7533b2c050c86695> | 29 676 | **skp (3,3 Mo) et dae (zip 4,5 Mo) seulement, pas de glb** | 3D Warehouse | ★★ ; même auteur que le radar du *Pusher Tug* de Savlich |
| Passerelle complète | ship bridge and command center (2 radars, sondeur, carte, GPS) | Phil Andrawis | <https://3dwarehouse.sketchup.com/model/b6ac74d8-85d2-4445-89aa-98a89c26f5d7> | 164 793 | **skp et kmz seulement** (≈ 20 Mo) | 3D Warehouse | ★★ |
| Pupitre radar et ECDIS | Radar and ECDIS table | Michal M. | <https://3dwarehouse.sketchup.com/model/6dedd82f-acea-4a5a-b5de-b9baf8d9591d> | 97 094 | skp, dae (zip 10,9 Mo) | 3D Warehouse | ★★★ (à voir) |
| Commande de machine | Wichmann Engine Controller (régulateur, pas, embrayage, années 1950-70) | Håkon G. | <https://3dwarehouse.sketchup.com/model/7146fd832c5f16005902b9cfdb36bfa6> | 16 703 | glb 4 Mo, dae | 3D Warehouse | ★★★ (ancien) |
| Transmetteur d'ordres | Engine order Telegraph (J.W. Ray) | Seeadler | <https://3dwarehouse.sketchup.com/model/33fe37fa2426bd745193f7170d60c3cc> | 44 569 | glb 7,1 Mo, dae | 3D Warehouse | ★★★ (ancien style) |
| Transmetteur d'ordres | Engine order telegraph | blueyerobotics | <https://sketchfab.com/3d-models/dcfcbf4f5e414c679f29cb4dd1569e6e> | 50 k | glb | CC-BY 4.0 | ★★ |
| Fauteuil de veille | Brugstoel, Bridge chair | jurgen B. | <https://3dwarehouse.sketchup.com/model/c86978c6-1044-49db-b31f-cc359984ed34> | 8 556 | glb 1,5 Mo, dae | 3D Warehouse | ★★ |
| Table à cartes | Chart Table for Navigation (timonerie) | Vaishakh C. | <https://3dwarehouse.sketchup.com/model/c932d99f8fc70367c25cfdac7cd67ea3> | 9 291 | glb 0,4 Mo, dae | 3D Warehouse | ★★ |
| Écrans | Furuno radar ; Furuno NX-900, FR-10, FA-170… | TristanSkipperSketchUp ; ALson G. | <https://3dwarehouse.sketchup.com/model/328a6127-c5c2-4a31-973a-e01e56279e10> | 8 683 ; ≈ 200 | glb, dae | 3D Warehouse | ★★ ; ★ |
| Écrans | Low Poly Ship Radar And Sonar Screen Collection | Fevzi_Beydili | <https://sketchfab.com/3d-models/020a2948b7ad4a11a35fed7b411ecf4c> | 76 k | glb | CC-BY 4.0 | ★★ |
| Manettes | Ship Throttle (bi-hélice, très simple) | goodrob | <https://3dwarehouse.sketchup.com/model/67b793f18c36526fe6c15cc3354aa92a> | 90 | glb, dae | 3D Warehouse | ★ |
| Timonerie de remorqueur | Charleston Tug wheelhouse (numérisation) | scubatech | <https://sketchfab.com/3d-models/8e90ec5c448c42c889b9e69c07456467> | 200 k | glb | **CC-BY-SA 4.0** | ★★ |

Recommandation : la passerelle des trois navires joués est **modélisée par nous** (dimensions et emplacements
réels, organes qui bougent avec l'état publié) ; ces modèles servent de **mobilier** (sièges, table à cartes, consoles
latérales, écrans éteints ou affichant nos rendus en texture) et de références d'allure. Les écrans d'une timonerie
peuvent afficher en direct les vues 2D de Phileas (radar, ECDIS, conning) par une `SubViewport` projetée sur l'écran
modélisé.

## 6. Bâtiments, grues, quais, conteneurs, éléments de port ; végétation, terrain, dispersion (J11, J19)

| Ressource | Auteur | Lien | Licence (vérifiée) | Godot / Compatibility | Qualité | Effort | Jalon | Rangement |
|---|---|---|---|---|---|---|---|---|
| **Terrain3D** (relief jusqu'à 65 km, import de cartes de hauteurs, peinture de textures) | Cory Petkovsek, Roope Palmroos (TokisanGames) | <https://github.com/TokisanGames/Terrain3D> | MIT | GDExtension C++ ; v1.0.2 pour Godot 4.4 à 4.7 ; Windows, Linux ; Android expérimental ; **Compatibility entièrement prise en charge depuis 1.0** ; Forward+ D3D12 depuis 4.6 | ★★★ | M | J19 | Dépôt (binaires de l'extension, 42 Mo l'archive) |
| HTerrain | Marc Gilleron (Zylann) | <https://github.com/Zylann/godot_heightmap_plugin> | MIT (`LICENSE.md`) | GDScript, Godot 4 | ★★ | M | J19 (alternative) | Dépôt |
| MTerrain | mohsenph69 | <https://github.com/mohsenph69/Godot-MTerrain-plugin> | MIT | GDExtension | ★★ | M | — | — |
| **ProtonScatter** (dispersion d'objets : arbres, rochers, conteneurs, lampadaires le long d'un chemin) | HungryProton | <https://github.com/HungryProton/scatter> (miroir ; dépôt principal sur Codeberg) | MIT (les textures de la démo ne sont pas redistribuables seules) | Godot 4 (version 4.0, entretenu en 2026) | ★★★ | F | J19 | Dépôt |
| Spatial Gardener (peinture de végétation) | dreadpon | <https://github.com/dreadpon/godot_spatial_gardener> | MIT | Godot 4.2+ | ★★ | F | J19 | Dépôt |
| Godot Road Generator (routes, quais linéaires) | TheDuckCow | <https://github.com/TheDuckCow/godot-road-generator> | MIT | Godot 4 | ★★ | F | J19 | Dépôt |
| func_godot (bâtiments en blocs à la TrenchBroom) | func-godot | <https://github.com/func-godot/func_godot_plugin> | MIT | Godot 4 | ★★ | M | — | Option |
| **OSM2World** (bâtiments et objets 3D depuis OSM, toits, export glTF) | OSM2World contributors (T. Knerr) | <https://github.com/tordanik/OSM2World> | MIT (code) ; **sorties dérivées d'OSM sous ODbL** (« œuvre produite » : attribution « © les contributeurs d'OpenStreetMap ») | Java, hors Godot ; glTF importé | ★★ | M | J11, J19 | Outil hors dépôt ; sorties dans le paquet de zone |
| Extrusion maison de la BD TOPO (hauteurs) | — | BD TOPO de l'IGN | Licence Ouverte 2.0 | Python : shapely (BSD-3), trimesh (MIT), pyogrio (MIT), écriture glTF | ★★ | M | J11, J19 | Paquet de zone |
| Textures PBR (béton, enrobé, rouille, tôle peinte, bois, sable, galets) | ambientCG (Lennart Demes) | <https://ambientcg.com> | CC0 (<https://docs.ambientcg.com/license/>) | tous moteurs | ★★★ | F | J19 | Dépôt (1K-2K) ou paquet |
| Textures, HDRI, modèles (rochers et falaises côtières, arbres, barrières béton, barils) | Poly Haven | <https://polyhaven.com> | CC0 | tous moteurs | ★★★ | F | J19 | Paquet |
| Ortho-images (texture du terrain) | IGN BD ORTHO | data.geopf.fr | Licence Ouverte 2.0 | texture | ★★★ | F | J19 | Paquet de zone |
| City Kit (Industrial, Roads), Factory Kit | Kenney | <https://kenney.nl/assets/city-kit-industrial> | CC0 | tous moteurs | ★ | F | J11 provisoire | Dépôt |
| Shipping containers (48 faces, à instancier) | jeandiz | <https://sketchfab.com/3d-models/cc3f7136710f4905905eae1d10ac50b7> | CC-BY 4.0 | glb | ★★ | F | J19 | Dépôt |
| Classic Shipping Container | Sebastian Webster | <https://sketchfab.com/3d-models/772f4be391a245f699c54e6cf157c58d> | CC-BY 4.0 | 17 k | ★★★ | F | J19 | Dépôt |
| Ship To Shore Crane (portique à conteneurs) | JakeBradley | <https://sketchfab.com/3d-models/401069fccf814da7a4f9ce5a51487548> | CC-BY 4.0 | 9,8 k | ★★ | F | J19 | Dépôt |
| Harbor crane (grue portuaire, d'après Konecranes) | MisterH | <https://sketchfab.com/3d-models/d4d582ebd707426f93f1f5a9cdd0ce03> | CC-BY 4.0 | 255 k | ★★★ | M (allègement) | J19 | Dépôt |
| Post Panamax Container Crane (portée 50 m, voie 30,48 m, chariot et spreader mobiles ; 13 248 téléchargements) | PM3D | <https://3dwarehouse.sketchup.com/model/eb47dab6415e7c398b8c800ae001b66> | 3D Warehouse | glb 3,2 Mo, dae | ★★★ (32 743 polygones) | F | J19 | Paquet |
| Container Crane, TNMSC (Le Havre, texture photo) | elhakimi | <https://3dwarehouse.sketchup.com/model/b70eb37558bca4ebe115a104af5b3a3> | 3D Warehouse | glb 1,2 Mo, kmz | ★★ de loin (485 polygones) | F | J19 | Paquet |
| Reach Stacker | JakeBradley | <https://sketchfab.com/3d-models/dc941fb9354b4e1f83db307d0fca352a> | CC-BY 4.0 | 6 k | ★★ | F | J19 | Dépôt |
| Bollards | Rusty ship bollard (orphanrtg) ; T-Bollard (S. Webster) | <https://sketchfab.com/3d-models/4bb0c24f0454468d9731600223801e3b> | CC-BY 4.0 | 29 k ; 0,4 k | ★★ | F | J15, J19 | Dépôt |
| Phares génériques | The Lighthouse (cotman_sam) ; Phare de Ouistreham low poly | <https://sketchfab.com/3d-models/1a85945dd2a840f594bf6cb003176a54> | CC-BY 4.0 | 13 k ; 0,8 k | ★★ | F | J11 | Dépôt |

Recommandation : défenses, bollards, ducs-d'Albe, bouées et conteneurs restent **générés par Pytheas** (formes
simples, dimensions de catalogue, instanciés par `MultiMesh`) avec textures ambientCG ; on ne prend des modèles tout
faits que pour ce qui est compliqué (grues, portiques, amers).

## 7. Sons (J7 suite, J16)

| Besoin | Ressource | Lien | Licence | Remarque |
|---|---|---|---|---|
| Cornes, sifflets | Freesound, filtre CC0 : *Ship horns* (vas_mous, 15 s), *Ship Horn* (Grotelue, 83 s), *Fog Horn – Grand Princess* (coalcon), *Ship horn very close* (tierrafilm), *P&O Arcadia horn* (T David Pattison) | <https://freesound.org/people/vas_mous/sounds/704196/> ; <https://freesound.org/people/coalcon/sounds/636075/> ; <https://freesound.org/people/tierrafilm@gmail.com/sounds/420716/> | CC0 | la hauteur doit suivre l'annexe III du RIPAM selon la longueur : **synthèse préférable** (fondamental 70-200 Hz pour L ≥ 200 m, 130-350 Hz de 75 à 200 m, 250-700 Hz sous 75 m), les enregistrements servent de timbre |
| Machine, salle des machines | *ferry engine room 1 et 2* (mrmayo), *MediumFerry BelowDeck* (blaukreuz) | <https://freesound.org/people/mrmayo/sounds/74914/> ; <https://freesound.org/people/blaukreuz/sounds/398851/> | CC0 | boucles courtes |
| Machine synthétisée selon le régime | **enginesound** (DasEtwas) | <https://github.com/DasEtwas/enginesound> | MIT | générateur procédural (cylindres, régime) : boucles pré-calculées par régime, fondues en Godot |
| Propulseurs d'étrave | rien de propre en CC0 (recherche « bow thruster » : ambiances de marina seulement) | — | — | synthèse (bruit filtré modulé par la poussée publiée) |
| Mouillage | *anchor raising* (mycompasstv) | <https://freesound.org/people/mycompasstv/sounds/477129/> | CC0 | guindeau pour J14 |
| Cloche, gong (signaux au mouillage) | *Ship Bell Single Ring*, *Two Chimes* (Sojan) ; *6 Bell Ring* (gsparrysound) | <https://freesound.org/people/Sojan/sounds/353233/> | CC0 | |
| Vent, mer, tempête | *Storm at Sea* (Codeine, 93 s) ; *strong wind on coastal path* (bruno.auzet) | <https://freesound.org/people/Codeine/sounds/331435/> | CC0 | |
| Pluie | Freesound, à chercher par « rain » + CC0 (rien pour « rain on window ») | <https://freesound.org> | CC0 | |
| Alarmes de passerelle | **synthèse** d'après le code des alertes et indicateurs de l'OMI (résolution A.1021(26)) et l'IEC 62923 (BAM) | — | — | rien à télécharger ; sons distincts alarme / avertissement / mise en garde |
| Banque complète | Sonniss *GDC Game Audio Bundle* (plusieurs dizaines de Go par an) | <https://sonniss.com/gdc-bundle-license/> | gratuit, usage commercial permis sans attribution ; **pas de redistribution des sons comme sons** (même modifiés), partage permis avec l'équipe ; entraînement d'IA interdit | Paquet hors dépôt |
| Banque BBC | BBC Sound Effects (RemArc) | <https://sound-effects.bbcrewind.co.uk> | usage personnel, éducatif ou de recherche (**à vérifier**, page inaccessible le 29/10/2026) | Paquet, privé seulement |
| Sons de Bridge Command | `bin/Sounds` : Engine, horn, Bwave, Alarm | <https://github.com/bridgecommand/bc/tree/master/bin/Sounds> | GPL-2 (**auteur à vérifier**) | qualité modeste |

Attribution à reproduire pour un son CC-BY : « titre » par auteur, freesound.org/s/ID, CC BY 4.0.

## 8. Instruments et interfaces (J9, J16)

| Ressource | Auteur | Lien | Licence (vérifiée) | Ce qu'on reprend | Effort |
|---|---|---|---|---|---|
| **OpenBridge Web Components** (≈ 260 composants : compas, cap, giration, barre, propulseurs tunnel et azimutaux, vitesse, sondeur, tirants d'eau, roulis/tangage, moteurs, alertes) | OpenBridge Components AS (Ocean Industries Concept Lab, AHO) | <https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents> | **AGPL-3.0 pendant 180 jours, puis Apache-2.0** pour chaque version (`LICENSE.txt`). v1.0.0 (16/04/2026) et v1.0.1 (17/04/2026) sont déjà en Apache-2.0 ; v2.0.0 (29/09/2026) le sera le 28/03/2027 | dessin des cadrans (géométrie SVG, palettes jour/crépuscule/nuit, typographie) redessiné en `Control` Godot ; c'est le style de passerelle intégrée norvégien, proche de Kongsberg | M |
| KIP (tableau d'instruments Signal K) | mxtommy | <https://github.com/mxtommy/Kip> | MIT | idées de cadrans et de mise en page | F |
| Freeboard-SK (traceur de cartes Signal K) | Signal K | <https://github.com/SignalK/freeboard-sk> | Apache-2.0 | idées ; affichage externe possible | — |
| Shaders de cadrans | godotshaders.com | <https://godotshaders.com> | selon la page (CC0 ou MIT) | aiguilles et graduations ; peu utile, le conning existe | — |

## 9. Cartographie, ECDIS, radar, AIS, NMEA, et simulateurs existants (J16, J18, J20, J21, J26)

### 9.1 Simulateurs complets dont on peut s'inspirer

| Logiciel | Auteur | Lien | Licence | Ce qu'on peut reprendre |
|---|---|---|---|---|
| **Bridge Command** (simulateur de passerelle libre : navire propre, radar ARPA, AIS, NMEA, marée, feux, bouées, multi-écran, poste instructeur) | James Packer | <https://github.com/bridgecommand/bc> | **GPL-2** (code) ; modèles : GPL-2 pour Ragnar, J. Simpson et J. Packer, les autres **seulement avec Bridge Command** ; « ne pas utiliser pour la navigation » | **Algorithme radar** (`src/RadarCalculation.cpp`, 2 286 lignes) : balayage polaire (secteurs × cellules de distance), relief échantillonné le long de chaque relèvement avec masquage, contacts navires et bouées, fouillis de mer et de pluie avec réglages gain / anti-fouillis, bruit, SART, MARPA et ARPA ; `NMEA.cpp`, `AIS.cpp`, `Tide.cpp`, `NavLight.cpp`, `Rain.cpp`. À relire et **réécrire** en numpy côté serveur (règle 2) ; le traduire ligne à ligne rendrait Pytheas GPL au partage. Bridge Command sert aussi de **banc de comparaison** (même scène, même portée) |
| **OpenCPN** (traceur de cartes : S-57/S-52, AIS, routes, greffons) | OpenCPN | <https://github.com/OpenCPN/OpenCPN> | GPL-2 | (a) **utilisé tel quel**, alimenté en NMEA 0183 et AIS par Pytheas (UDP) : ECDIS « de démonstration » sans reprise de code (pas un ECDIS homologué) ; (b) bibliothèque de présentation S-52 dans `data/s57data` : `chartsymbols.xml` (2,2 Mo), `rastersymbols-day/dusk/dark.png`, `S52RAZDS.RLE`, `s57objectclasses.csv`, `s57attributes.csv` |
| radar_pi (greffon radar d'OpenCPN : Navico, Garmin, Raymarine, Furuno ; MARPA) | opencpn-radar-pi | <https://github.com/opencpn-radar-pi/radar_pi> | GPL-2 | traitement d'affichage de la vidéo brute et **ARPA par filtre de Kalman** (`RadarMarpa`, `Kalman`) : référence pour le client radar (règle 2 : ARPA côté poste) |
| Njord (serveur de cartes S-57 → tuiles vectorielles MVT, démo openenc.com) | Will Kamp (manimaul) | <https://github.com/manimaul/njord> | Apache-2.0 | **modèle de chaîne** S-57 → géométries + style proche S-52 (« ne suit pas strictement S-52 ») ; Kotlin, PostGIS : idées seulement |
| quantenschaum/mapping (cartes marines faites depuis OSM et bathymétrie libres) | quantenschaum | <https://github.com/quantenschaum/mapping> | GPL-3 (code) ; cartes produites CC0 | méthode pour fabriquer une carte « ENC-like » de Calais à partir de données ouvertes |
| Signal K server | Signal K | <https://github.com/SignalK/signalk-server> | Apache-2.0 | passerelle NMEA ↔ JSON pour brancher des afficheurs du commerce (J26) |

### 9.2 Bibliothèques

| Besoin | Bibliothèque | Lien | Licence | Usage |
|---|---|---|---|---|
| Lire S-57 (ENC `.000`) | GDAL/OGR, pilote S57, par **pyogrio** | <https://github.com/geopandas/pyogrio> | MIT (pyogrio et GDAL) | atelier de zones (J18) ; vérifier `pyogrio.list_drivers()` pour S57 dans la roue Windows |
| Symboles S-52 | OpenCPN `data/s57data` | voir 9.1 | GPL-2 (dérivé de la S-52 de l'OHI) | rendu ECDIS dans Godot (règles de symbolisation réécrites) |
| Symboles S-101 | Catalogue de présentation S-101 de l'OHI (SVG, règles Lua, palettes) | <https://github.com/iho-ohi/S-101_Portrayal-Catalogue> | **pas de licence dans le dépôt** ; droits de l'OHI : à vérifier | alternative moderne aux symboles S-52 |
| NMEA 0183 | pynmea2 | <https://github.com/Knio/pynmea2> | MIT | émission de phrases (J16, sortie NMEA J26) |
| AIS | pyais | <https://github.com/M0r13n/pyais> | MIT | codage et décodage AIVDM/AIVDO (J16, J21) |
| Fouillis de mer | NRL sea clutter model (Gregers-Hansen et Mital 2012) | <https://github.com/scivision/nrl-radar-sea-clutter> | MIT (MATLAB) | formule publiée à recoder en numpy (J20) |

### 9.3 Données de carte

| Données | Lien | Licence | Usage |
|---|---|---|---|
| ENC de la NOAA (S-57) | <https://www.charts.noaa.gov/ENCs/ENCs.shtml> | gratuites ; conditions à accepter ; « NOAA ENC » est une marque déposée | essais de la chaîne S-57 (zones américaines) |
| ENC du SHOM (Calais) | via Primar ou o-charts (pour OpenCPN) | **payantes** | décision d'achat d'ETDEL ; jamais dans le dépôt |
| Carte « ENC-like » de Calais | SHOM TANDEM, RAM, OSM `seamark:*`, IGN | Licence Ouverte 2.0, ODbL | déjà prévu par l'atelier (doc 30) ; GDAL sait **écrire** du S-57 : l'atelier pourrait produire un `.000` lu par la même chaîne que les vraies ENC |

### 9.4 « Faux magnétron » : alimenter un afficheur radar existant (radar provisoire)

**Non retenu** (ETDEL, 14/11/2026) : aucun afficheur HTML ni externe ; le radar s'affiche dans Phileas Radar (Godot).
Ce paragraphe reste pour les valeurs du protocole Navico et l'ARPA de Mayara, référence du pistage.

Idée d'ETDEL : le processus radar de Pytheas émet sur le réseau ce qu'émettrait l'antenne d'un radar du commerce ; un
afficheur libre existant le reçoit sans savoir qu'il n'y a pas de magnétron. Conforme à la règle 2 (échos calculés
par Python depuis l'antenne ; le poste ne fait que l'affichage et l'ARPA). Protocole le mieux documenté : **Navico**
(BR24, 3G, 4G, HALO), rétro-documenté dans radar_pi et dans Mayara.

| Afficheur | Auteur | Lien | Licence | Langage | Ce qu'il affiche | Allure |
|---|---|---|---|---|---|---|
| **Mayara** (*Marine Yacht Radar server* + interface web) | Kees Verruijt (auteur principal de radar_pi) et contributeurs | <https://github.com/MarineYachtRadar/mayara-server> ; interface <https://github.com/MarineYachtRadar> (`mayara-gui`, MIT) | **Apache-2.0** (serveur), MIT (interface, greffons) | Rust ; Windows, Linux, macOS ; navigateur | PPI, réglages (portée, gain, mer, pluie, filtres, modes), double portée, Doppler, **ARPA logiciel** (détection de taches, acquisition par zone de garde, MARPA au clic, Doppler ; **filtre IMM à 3 modèles** : vitesse constante, accélération constante, giration coordonnée ; cibles perdues après 3 tours), **CPA/TCPA**, AIS, sortie Signal K ; **émulateur intégré** (`--emulator` : monde, côte, cibles) ; enregistrement et relecture (`.mrr`) | radar de plaisance moderne (style traceur), pas une console IEC 62388 ; très bonne base technique |
| radar_pi (greffon d'OpenCPN) | opencpn-radar-pi (K. Verruijt, D. Fokkema et al.) | <https://github.com/opencpn-radar-pi/radar_pi> | GPL-2 | C++ (wxWidgets, OpenGL) | PPI et surimpression sur la carte, EBL/VRM, zones de garde, **traînées** vraies et relatives, nord-haut / cap-haut / route-haut, MARPA (Kalman), Doppler ; mode « émulateur » interne (motif de test, ne reçoit rien du réseau) | traceur de plaisance ; fonctions proches d'un radar de passerelle, présentation non conforme |
| mayara_pi | opencpn-radar-pi | <https://github.com/opencpn-radar-pi/mayara_pi> | GPL-3 | C++ | radar de Mayara dans OpenCPN | idem |
| Freeboard-SK ; Binnacle ; qtVlm | Signal K ; NearlCrews ; Meltemus | voir README de Mayara | Apache-2.0 ; ? ; propriétaire | web | surimpression radar sur la carte via Mayara | traceurs |
| pyOpenBR24 | juancamilog | <https://github.com/juancamilog/pyOpenBR24> | BSD-3 | Python | **pilote de réception** BR24 (lecture des trames) | utile pour **tester notre émetteur** |

**Ce que Pytheas devrait émettre pour passer pour une antenne Navico** (valeurs relevées dans radar_pi
`include/navico/` et Mayara `src/lib/brand/navico/protocol.rs`) :
- **découverte** : réponse aux requêtes sur `236.6.7.5:6878` (Gen3 et suivants) ou `236.6.7.4:6768`, annonçant les
  adresses de données, de rapports et de commandes ;
- **rayons (« spokes »)** en multidiffusion UDP, par exemple `236.6.7.8:6678` (BR24) : trames de 32 rayons, chacun
  avec un en-tête de 24 octets (numéro de balayage, angle sur 4 096, cap vrai ou magnétique avec drapeau, portée)
  et **1 024 échantillons sur 4 bits** (512 octets) ; **2 048 rayons par tour** ; à 24 tr/min, ≈ 820 rayons/s,
  ≈ 26 trames/s de ≈ 17 Ko, soit **≈ 0,45 Mo/s (≈ 3,6 Mbit/s)** par antenne : supportable sur le réseau local ;
- **rapports** sur `236.6.7.9:6679` (état émission/veille, portée, gain, anti-fouillis, vitesse de rotation) ;
- **commandes** reçues sur `236.6.7.10:6680` (émission, portée, gain, mer, pluie…) : à appliquer côté serveur
  (portée et réglages changent le calcul des échos) ;
- **cap et position** : HALO attend aussi des paquets de cap et de navigation ; sinon l'afficheur prend le cap en
  NMEA (HDT) et la position en NMEA (GGA/RMC) envoyés par Pytheas.

Effort : **M** (une semaine avec les essais) ; le plus délicat est la séquence de découverte et de rapports, à copier
sur des captures réelles (Mayara fournit des fichiers pcap dans ses tests). Alternative plus simple pour Mayara seul :
écrire un « type de radar Pytheas » dans Mayara (Rust, Apache-2.0) recevant notre flux, ou lui envoyer directement
son format protobuf (`RadarMessage.Spoke` : angle depuis l'étrave, relèvement vrai, portée du dernier pixel, heure,
position, octets d'échos).

### 9.5 Simulateurs radar complets, ARPA et pistage (radar définitif)

Cible d'ETDEL : un vrai radar simulé « avec ARPA et tout le reste », dans l'esprit de l'IEC 62388 (acquisition et
suivi, vecteurs vrais et relatifs, CPA/TCPA, traînées, EBL/VRM, index parallèles, nord-haut / cap-haut / route-haut,
mouvement vrai et relatif, gain / mer / pluie, alarmes). **Aucun projet libre trouvé n'offre une console radar de
passerelle conforme** ; les briques existent.

| Projet | Lien | Licence | Langage | Réutilisable | Ressemblance pro |
|---|---|---|---|---|---|
| Bridge Command, radar | <https://github.com/bridgecommand/bc> (`src/RadarCalculation.cpp`, `RadarScreen.cpp`) | GPL-2 | C++ (Irrlicht) | **calcul des échos** (relief, masquage, contacts, racons, SART, longueur d'impulsion, STC, fouillis mer et pluie, bruit) ; écran : cap-haut / nord-haut / route-haut, stabilisé, EBL, VRM, index parallèles, ARPA et MARPA avec CPA/TCPA et vecteurs | le plus proche d'un radar de simulateur de formation ; graphisme simple |
| Mayara | § 9.4 | Apache-2.0 | Rust | **pistage ARPA** (détection de taches, association, IMM, cycle de vie, CPA/TCPA) : peut être traduit en Python/GDScript avec mention de la licence (fichier `NOTICE`) | radar de plaisance |
| radar_pi | § 9.4 | GPL-2 | C++ | traînées (`TrailBuffer`), zones de garde, Kalman, dessin des rayons par shaders | traceur |
| filterpy | <https://github.com/rlabbe/filterpy> | MIT | Python | filtres de Kalman, α-β, IMM, prêts à l'emploi | — |
| Stone Soup (DSTL, ministère britannique de la Défense) | <https://github.com/dstl/Stone-Soup> | MIT | Python | cadre complet de pistage multi-cibles (association, initiation, suppression des pistes, IMM) | — |
| echoflow (Seaward Science) | <https://github.com/SeawardScience/echoflow> | Apache-2.0 | C++ (ROS) | pistage par filtre particulaire pour radar marin | — |
| rqt_marine_radar ; unh_marine_radar (UNH, Roland Arsenault) | <https://github.com/rolker/rqt_marine_radar> | BSD-2 ; licence non déclarée | C++ (ROS) | affichage et pilotage d'un HALO sous ROS | — |
| Calculs CPA/TCPA | <https://github.com/jaffadog/marine-cpa-tcpa> | licence non déclarée | JavaScript | formules (simples, à réécrire) | — |
| marine-radar (mayko64) ; RADAR-SIM (pygame) ; virtual-ppi | GitHub | Apache-2.0 ; aucune ; MIT | JS ; Python ; C | jouets (0 étoile) | non |

Recommandation (radar provisoire non retenu, § 9.4) : radar = client radar Phileas (une fenêtre par écran radar, règle 2) recevant les mêmes rayons, avec la
présentation et les fonctions IEC 62388 écrites par nous, l'ARPA porté depuis Mayara (Apache-2.0) ou construit sur
filterpy, et le calcul des échos côté serveur réécrit d'après Bridge Command et le modèle du NRL.

## 10. Physique et environnement côté Python (J12 à J15, J23)

| Besoin | Bibliothèque | Lien | Licence (vérifiée) | Usage proposé |
|---|---|---|---|---|
| Manœuvrabilité MMG | shipmmg | <https://github.com/ShipMMG/shipmmg> | MIT | contre-vérification du modèle MMG de Pytheas (rien à remplacer) |
| Navires, autopilote, guidage | PythonVehicleSimulator (T. I. Fossen) | <https://github.com/cybergalactic/PythonVehicleSimulator> | MIT | guidage LOS, régulateurs de cap et de vitesse pour les PNJ (J10) |
| Tenue à la mer (masses ajoutées, amortissement, RAO) | **Capytaine** | <https://github.com/capytaine/capytaine> | Apache-2.0 (`LICENSE`) | calcul hors ligne des coefficients du 6DDL (J13), stockés dans `navire.toml` ; dépendance « outils » |
| idem | Nemoh (École centrale de Nantes) | <https://github.com/LHEEA/Nemoh> | Apache-2.0 | alternative |
| Mouillage (chaînette, tenue) | **MoorPy** (NREL) | <https://github.com/NREL/MoorPy> | BSD-3 | chaîne quasi-statique (J14), évitage |
| Amarres dynamiques | MoorDyn | <https://github.com/FloatingArrayDesign/MoorDyn> | BSD-3 | référence pour J15 ; bibliothèque C avec liaison Python |
| Spectres de houle | wavespectra | <https://github.com/wavespectra/wavespectra> | MIT | J13 (outils) |
| Marée (modèles et harmoniques) | pyTMD ; UTide | <https://github.com/tsutterley/pyTMD> ; <https://github.com/wesleybowman/UTide> | MIT ; MIT | J12 : prédiction et analyse harmonique |
| Courants et niveaux (Manche) | Copernicus Marine (modèle du plateau nord-ouest) | <https://marine.copernicus.eu> | gratuit ; mention « Generated using E.U. Copernicus Marine Service Information » | atlas de courants par heure de marée (J12), paquet de zone |
| Courants (Manche, haute résolution) | Ifremer MARC, MARS2D / MARS3D | <https://marc.ifremer.fr> | Licence Ouverte selon les fiches de métadonnées (**couverture du Pas-de-Calais à vérifier**) | idem |
| Météo réelle | Météo-France (AROME, observations) | <https://meteo.data.gouv.fr> | Licence Ouverte 2.0 (**à vérifier**) | scénarios « météo du jour » (J12, option) |

## 11. Joysticks (J25)

Rien à intégrer : depuis Godot 4.5, l'entrée des manettes passe par un pilote **SDL3** intégré (Windows, Linux, macOS),
qui voit tout périphérique HID (manettes de jeu, palonniers, leviers de gaz, Gnomon). La base de correspondances
SDL_GameControllerDB (<https://github.com/mdqinc/SDL_GameControllerDB>, zlib) est déjà dans Godot. Pour Gnomon,
la bibliothèque ArduinoJoystickLibrary (<https://github.com/MHeironimus/ArduinoJoystickLibrary>) est **LGPL-3.0** :
compatible avec un micrologiciel privé (fournir les sources avec la carte).

## 12. Chaîne d'import vers Godot 4

### 12.1 Formats

| Format reçu | Lecture par Godot 4.7 | Conseil |
|---|---|---|
| glTF 2.0 (`.glb`, `.gltf`) | natif, le meilleur (matériaux PBR, hiérarchie, mètres, Y vers le haut) | **format pivot** : tout finit en `.glb` |
| Collada (`.dae`, aussi dans les `.kmz`) | natif | passer par Blender pour vérifier normales et matériaux |
| FBX | natif (ufbx) depuis 4.3 | correct ; vérifier l'échelle (souvent en cm) |
| OBJ | natif, maillage seul | matériaux à refaire |
| `.blend` | import par Blender installé | pratique en atelier, pas pour les cabines |
| `.skp` (SketchUp) | **non** | la 3D Warehouse fournit presque toujours un `.glb` ou un `.kmz` : les prendre ; sinon SketchUp (payant pour l'export) ou un greffon d'import Blender ; pas de SketchUp nécessaire dans la chaîne |
| `.x` (DirectX, Bridge Command) | non | Blender (greffon d'import DirectX) puis `.glb` |

### 12.2 Étapes (un atelier « navires » sous Blender, outil hors dépôt)

1. **Échelle** : mesurer la longueur hors tout et la largeur du modèle, les comparer à `navire.toml` (L_hors_tout,
   B) ; mettre à l'échelle en mètres (les modèles SketchUp sont souvent en pouces, les FBX en centimètres).
2. **Repère Pytheas** : origine au milieu de Lpp, dans le plan diamétral, à la flottaison au repos (§ 4.7) ; étrave
   vers −Z de Godot (cap 000 = Nord = −Z, `rotation.y = −ψ_g` dans `repere.gd`) ; Y vers le haut. Tirant d'eau
   vérifié sur la ligne de flottaison du modèle.
3. **Nettoyage** : retirer l'intérieur caché, les pièces sous la flottaison sans intérêt (sauf safran, hélices et
   propulseurs, utiles au port), les petits détails (batayoles, mains courantes, échelles, câbles, petites
   tuyauteries, antennes fines) **remplacés par des textures** (cartes alpha pour les batayoles et passavants
   vus de loin).
4. **Simplification** : décimation (modificateur *Decimate* de Blender) vers un budget par navire, par exemple
   20 à 60 k triangles pour un PNJ vu de près, 2 à 5 k pour le lointain.
5. **Textures cuites** : cuisson du modèle détaillé vers le modèle allégé (normales, occlusion ambiante, couleur)
   dans un atlas par navire (2K ou 4K), matériau unique ORM : moins d'appels de dessin, adapté à Compatibility.
6. **Livrées** : feuille de livrée (coque, superstructure, cheminée, nom) séparée en texture, pour les « feuilles de
   style » de J10 (plusieurs habillages par modèle).
7. **Feux et marques** : ne pas reprendre les feux du modèle ; points d'accroche nommés (`feu_tete_de_mat`,
   `feu_babord`…) placés dans le modèle, feux dessinés par Phileas d'après l'état publié (J7).
8. **Niveaux de détail** : LOD automatiques de Godot à l'import (*Generate LODs*), plus `visibility_range` pour
   passer à un imposteur (silhouette plate) au-delà de quelques milles ; instanciation par `MultiMesh` pour
   conteneurs, bollards, défenses.
9. **Export** : `.glb` avec un fichier `.import` réglé (LOD, compression des textures VRAM : S3TC/BPTC sur PC,
   ETC2/ASTC pour Android).
10. **Chargement hors dépôt** : les modèles sous licence « royalty free » ou 3D Warehouse restent dans un **paquet de
    ressources** (dossier `bibliotheque/ressources/` ou `.pck` monté par `ProjectSettings.load_resource_pack`), ou
    sont lus à l'exécution par `GLTFDocument.append_from_file()` puis `generate_scene()` ; un fichier `CREDITS`
    par paquet donne auteur, lien, licence et modifications (exigé par CC-BY).

### 12.3 Stratégie d'ETDEL (29/10/2026)

- **Presque tous les navires** : modèles importés et allégés (textures plutôt que géométrie, détails inutiles comme
  les batayoles retirés) ; un PNJ et un navire joué du même type partagent le même modèle extérieur.
- **Seuls les navires pilotables en cabine** (E-Flexer, pétrolier KVLCC2, petit ferry d'Hiroshima) ont une
  **passerelle modélisée par nous à l'intérieur**, meublée avec les modèles du § 5.
- Aucune vue extérieure n'est prévue en cabine (vision 3D, J12) : l'extérieur du navire propre ne se voit que depuis
  les ailerons et la passerelle ; c'est l'extérieur des **autres** navires qui compte.

## 13. Livrées et marques réelles présentes sur les modèles repérés

Admises depuis le 29/10/2026 pour les navires et le décor (règle 10 allégée par ETDEL). Relevé pour mémoire :
Brittany Ferries (*Barfleur*), CMA CGM (*Marco Polo*, *Cendrillon*, *Cassiopeia*), Esso (*Esso Normandie*),
Borgsten, Hapag-Lloyd, Fjord1, Containerships,
P&O Ferries (*Pride of Kent*, *Spirit of France*, *P&O Car ferry*, *Pride of Burgundy*), DFDS (*Côte d'Opale*,
*Côtes des Dunes*, non téléchargeables), Viking Line et Silja Line (FHA_studios), Scandlines et Red Funnel (Gman),
Alassia (*Cymona Eagle*), Grimaldi (*Coraggio*), TT-Line (*Peter Pan*), Konecranes (grue de MisterH, d'après le
modèle), Furuno (écrans d'ALson G.). Les modèles de gogiart et de RM02 sont à vérifier à l'ouverture.

## 14. Points de licence à faire trancher par ETDEL

1. **Cercle de diffusion** : qui reçoit Pytheas (liste de proches) et sous quelle forme (binaires seuls ou sources) ;
   cela fixe ce que la GPL et les licences « royalty free » permettent.
2. **GPL** : accepte-t-il que Pytheas devienne GPL s'il reprend du code GPL (Bridge Command, OpenCPN, radar_pi) ? Ma
   recommandation : non, réimplémenter et ne prendre que les algorithmes ; garder OpenCPN comme programme externe.
3. **CC-BY-NC** : accepte-t-il des ressources non commerciales (ex. remorqueur de Ratsmith6) sachant qu'elles
   interdiront tout usage payant futur ?
4. **3D Warehouse** : la licence générale permet l'usage dans une « œuvre combinée » et la diffusion à des tiers,
   mais interdit de **rassembler des modèles pour les redistribuer** ; acceptable pour un cercle privé si les modèles
   sont dans un paquet compilé et jamais publiés en vrac. À valider.
5. **Sketchfab CC-BY** : écran « À propos » avec la liste des crédits (auteur, lien, licence, modifications).
6. **Voie lactée de Sky3D (ESO, CC BY 4.0)** : crédit visible exigé (« The Milky Way panorama by ESO/S. Brunier,
   licensed under CC BY 4.0, used in original and modified forms ») ; et la carte de la Lune à remplacer (provenance
   douteuse) par la NASA.
7. **E-Flexer** : demander un devis à Reality Modelling (*Stena Embla / Estrid*, prix et licence sur demande) ?
   Écrire à iPierre (Sketchfab) pour une autorisation d'usage privé de son *Côte d'Opale* ? Sinon, améliorer notre
   modèle (§ 3.6).
8. **Symboles de carte** : S-52 d'OpenCPN (GPL-2) ou S-101 de l'OHI (droits à vérifier) pour l'ECDIS de J18.
9. **Achats possibles** (décision d'ETDEL seulement) : ENC du SHOM pour OpenCPN (o-charts), modèles payants.
10. **Sons** : Sonniss (gratuit, non redistribuable brut) et BBC RemArc (personnel et éducatif) en paquet privé ?
11. **AGPL d'OpenBridge** : ne prendre que des versions de plus de 180 jours (Apache-2.0), aujourd'hui la v1.0.1.
12. **Radar provisoire** : faux magnétron Navico vers Mayara (Apache-2.0, aucune contrainte) plutôt que vers radar_pi
    (GPL-2, programme externe : pas de contrainte non plus tant qu'on ne reprend pas son code). Imiter le protocole
    d'un constructeur (Navico) pour un usage privé de formation : à valider par ETDEL.
13. **Modèles « inspirés d'un jeu »** (*Tow boat Atlas*, d'après *Ship Simulator*) : à écarter s'il s'agit d'une
    extraction de fichiers du jeu.

## 15. Écartés

- Licences éditoriales (TurboSquid *Stena Edda*, *Trawler Fishing Vessels Collection*) : ne couvrent pas un simulateur.
- CC-BY-ND (*Pride Of America*, *Queen Elizabeth*, *Poseidon* de Gman) : modification interdite.
- Free3D : site inaccessible à la vérification (403) ; licence « usage personnel » à relire au cas par cas.
- Modèles stylisés (Kenney, Quaternius, Poly Pizza) pour les navires : insuffisants pour des marins, sauf
  provisoire ou lointain.
- Nuages volumétriques et brouillard volumétrique au niveau `compatibilite` : impossibles (pas de calcul GPU).
- Simulateurs radar généralistes (ANTARES, Rust, MIT ; RadarSim, MIT ; OCEANSAR) : radar militaire ou SAR, pas
  la navigation.

## 16. Simulateurs professionnels de référence (recherche du 02/11/2026)

Demande d'ETDEL : « pour voir ce qu'il se fait ». Lecture seulement : rien n'a été téléchargé dans le dépôt ni installé ;
les pages officielles et les brochures publiques ont été relues le 02/11/2026. Ce qui n'a pu être lu (pages en erreur,
manuels fermés) est signalé ; **l'organisation interne des NTPRO 5000 (Transas) n'est décrite par aucune page publique
détaillée** : les manuels de la version 5.00 circulent sur Scribd et pdfcoffee, hébergés sans autorisation de Transas et
marqués « propriétaires » ; ils n'ont **pas** été exploités. Pour les appareils réels de passerelle, voir
`docs/recherches/appareils_reels_references.md`.

### 16.1 Wärtsilä (ex-Transas) : NTPRO 5000 / NTPRO 7, Navi-Sailor, Navi-Radar, TechSim

- **Pages officielles** (les anciennes pages `…/voyage/simulation-and-training/…` renvoient 404) :
  simulateurs de navigation <https://www.wartsila.com/marine/products/simulation-and-training/navigational-simulators> ;
  NTPRO 7 <https://www.wartsila.com/marine/products/simulation-and-training/navigational-simulators/ntpro-7> (brochure :
  <https://go.wartsila.com/l/251562/2023-02-20/2vq8n6r?MP_Content_Center=MB-Brochure-Wärtsilä-NTPRO-7>, non téléchargée) ;
  simulateur ECDIS <https://www.wartsila.com/marine/products/simulation-and-training/navigational-simulators/electronic-navigation-simulators> ;
  Model Wizard <https://www.wartsila.com/marine/products/simulation-and-training/navigational-simulators/model-wizard> ;
  Virtual Shipyard <https://www.wartsila.com/marine/products/simulation-and-training/navigational-simulators/virtual-shipyard> ;
  simulateurs technologiques (TechSim) <https://www.wartsila.com/marine/products/simulation-and-training/technological-simulators> ;
  salle des machines <https://www.wartsila.com/marine/products/simulation-and-training/technological-simulators/engine-room-simulator>.
- **Organisation** : une plateforme logicielle unique (la « cinquième génération NTPRO 5000 ») déclinée en cours en classe,
  mission complète, réalité virtuelle, formation répartie et nuage ; spécialités : GMDSS, ECDIS, offshore et DP, glace,
  pêche, recherche et sauvetage, embarcations de survie, pollution, VTS, militaire, fluvial, recherche (navires
  autonomes), petite embarcation, remorqueur. Installations relevées : trois passerelles dans deux salles (université de Rijeka,
  document de programme), un poste de 3 à 4 élèves avec **trois écrans de 65 pouces (120°)** et écrans tactiles
  (université polytechnique de Hong Kong, NTPRO 5000 version 5.35, <https://www.polyu.edu.hk/largeequipment/large-research-equipment/info/lms0001/>).
- **Poste instructeur** (pages publiques, sobres) : outils pour « créer, modifier, gérer et évaluer » les exercices ;
  configuration selon les besoins de suivi depuis le poste instructeur. Les manuels de version 5.00 décrivent le poste
  instructeur comme un local séparé servant à préparer zones de navigation, modèles mathématiques et exercices, à
  conduire l'exercice et à faire le débriefing (information de seconde main, manuel non exploité). **Model Wizard** et
  **Virtual Shipyard** : outils de construction des modèles de navire (mouvement, machine, propulsion), donc l'atelier du
  navire est un outil à part.
- **NTPRO 7** (moteur **Unreal Engine 5**, certifié DNV, prêt pour S-100) : rendu photoréaliste, sons d'ambiance (vent,
  houle) et sons de machine modelés, vagues et effets sous-marins, **Navi-Sailor intégré**, affichages de conning et
  « overhead » qui reproduisent ceux d'un vrai navire, module de **propulsion vélique assistée**, **Virtual Watchkeeper**
  (assistant vocal pour les ordres de passerelle : environ 95 % de reconnaissance, jusqu'à trois ordres à la suite, avec
  journal), **Virtual Binoculars** (prototype), nombreux scénarios de pannes. Pas de nouveau matériel pour les installations
  récentes.
- **Instruments** : **Navi-Sailor 4000 ECDIS MFD** (affichage ECDIS conforme, planificateur de route Navi-Planner 4000
  intégré, serveur émulé de livraison de cartes, incrustation radar, zone fictive, folios de cartes d'entraînement,
  prévisions météo, interface d'ECDIS tiers, poste de secours) ; **Navi-Radar** (radar/ARPA ; la page ECDIS ne parle que
  d'incrustation radar ; une application « NaviRadar » existe pour relier des antennes tierces) ; **Pilot PRO** (iPad). Notice
  de l'ECDIS Navi-Sailor 4000 (v. 3.02.350, 02/2021, © Wärtsilä Voyage) hébergée par un revendeur :
  <https://www.alphatronmarine.com/files/secured/docuware_documents/100-MFD+Alphatron+AlphaBridge-T+User+Manual+MNS35+ECDIS+11-2-2021.pdf>.
- **TechSim (ERS)** : simulateur de salle des machines (propulsion diesel, réseau électrique, auxiliaires, alarmes) ; en
  classe en réseau, en mission complète (salle de contrôle et compartiment réels), nuage, VR ; **éditeur d'exercices**,
  suivi et débriefing en ligne, **évaluation automatique par un « e-Tutor »**, rapports ; pannes et alarmes avec sons.
- **À retenir** : la plateforme est une, le matériel varie ; le poste instructeur est un atelier à part (exercices,
  modèles) ; l'évaluation est automatisée en partie ; les affichages de conning reproduisent des appareils réels.

### 16.2 Kongsberg K-Sim Navigation

- **Pages** : <https://kongsbergmaritime.com/products/simulation/k-sim-navigation/> ; système d'instructeur
  <https://kongsbergmaritime.com/products/systems-and-solutions/solutions/instructor-system/> ; brochure 2026
  <https://www.kongsberg.com/globalassets/kongsberg-maritime/documents/msim-brochures/k-sim-navigation_brochure_2026.pdf>
  (liste de la page ; non lue, le serveur a répondu 500) ; fiches 2025 : binoculaires, aile de passerelle, pupitre de bureau.
- **Organisation** : quatre classes de configuration : **Class A** plein pupitre, champ visuel jusqu'à 360° ; **Class B**
  passerelle partielle, 120° à 240° ; **Class C** poste de bureau, 1 à 25 postes élèves et 1 à 2 instructeurs ; **Class D**
  en nuage (portail K-Sim Connect, ECDIS et planification de route). Couplage avec K-Sim Engine, Offshore, DP, Cargo, Crane pour
  l'entraînement d'équipe entre services.
- **Visuel** : système **SeaView** ; la génération R7 « sans couture » est annoncée sous Unreal Engine 5 ; moteur physique et
  hydrodynamique pour les interactions navires/objets.
- **Poste instructeur** (page dédiée) : préparation par **glisser-déposer** de toutes les variables d'exercice, menus
  personnalisables, **choix de l'information que chaque poste élève peut afficher**, préparation et validation de route
  (carte ECDIS modifiée comme base de la zone), **Seagen GIS** (importe courants, marées, vagues, vent tiers), variables et
  **défaillances déclenchées tout de suite ou programmées**, **déclencheurs et messages « e-coach »** qui guident l'élève,
  **pause, reprise et retour en arrière** (« resume ») pour rejouer une manœuvre critique, **vue sous-marine** (coque et fond,
  chaînes, câbles, ancres), **enregistrement complet** de l'exercice pour évaluation et débriefing (segments choisis ou
  exercice entier), système d'évaluation par objectifs d'apprentissage.
- **Instruments** : pupitres sur mesure, ECDIS, radar/ARPA, communications (VHF, MF/HF, ASN), alignés sur les cours
  types de l'OMI.
- **À retenir** : le **retour en arrière** pour reprendre, les **déclencheurs automatiques**, le choix de l'information par
  poste. Proche de l'orientation du projet (CLAUDE.md : « inspiré des simulateurs professionnels (K-Sim) »).

### 16.3 VSTEP NAUTIS

- **Pages** : simulateur <https://vstepsimulation.com/nautis-simulator/> ; passerelle <https://vstepsimulation.com/bridge-simulation/> ;
  mission complète <https://vstepsimulation.com/full-mission-bridge-simulator/> ; radar <https://vstepsimulation.com/radar-simulator/> ;
  **catalogue de vente 2024-2025** (le document le plus détaillé, public) :
  <https://vstepsimulation.com/wp-content/uploads/2024/12/VSTEP-Sales-Catalogue-2024.pdf>.
- **Organisation** (catalogue, § 2) : classes C (poste de bureau), B, **A** (mission complète) ; trois niveaux de Class A
  (Standard : 7 écrans de vue extérieure, jumelles, module d'interface radar, **panneau de conning**, **instruments** et
  **panneau multi-onglets**, **panneau « overhead »**, GMDSS, radar/ARPA, ECDIS ; Pro : radars et ECDIS doubles ; Premium :
  10 vues extérieures, redondance). **Station élève** et **station instructeur** séparées, plus **serveur** NAUTIS et un
  **outil de débriefing** ; éditeur de scénarios (*Scenario Editor*) sur un poste dédié ; bibliothèque de 5 ou 10
  environnements et 5 ou 10 navires manœuvrables selon la configuration ; certification **DNV-ST-0033 classe A** ; fluvial
  conforme CESNI. Accès aux données de simulation et aux composants par protocoles maritimes standard et API.
- **Poste instructeur** (§ 2.9) : vue 3D et carte 2D ; création de scénario et modification en direct ; pannes ; enregistrement.
  L'instructeur et l'évaluateur peuvent : démarrer, arrêter, **remettre à zéro dans le temps et dans l'espace** et relancer ;
  modifier les conditions d'environnement en cours d'exercice ; suivre l'exercice ; **tracer** les routes, cibles et
  côtes ; déclencher des pannes sur tous les appareils ; **rejouer** un exercice en entier à une autre cadence (ralenti,
  accéléré) ; **placer l'exercice à n'importe quel point du rejeu et faire reprendre l'élève à cet instant**. Le poste
  instructeur relié à des projecteurs sert d'outil de débriefing.
- **Autres produits** : simulateur portable (radar, ECDIS, vue extérieure, conning, commandes azimutales, retour haptique), bureau
  à domicile (« home »), naval, pêche, remorquage. Préparation des instructeurs par formation dédiée.
- **À retenir** : le **catalogue** liste ce qu'une classe A contient ; la liste des fonctions de l'instructeur (début,
  arrêt, remise, rejeu, reprise) est un cahier des charges reprenable tel quel.

### 16.4 PC Maritime

- Page : <https://www.pcmaritime.com/simulators/>. L'entreprise (Royaume-Uni) est surtout connue pour ses simulateurs de
  **salle des machines** (VER6, ERC6, LER3D, MER3D, etc.), de GMDSS, de barre pour timonier (SSH), de petite embarcation
  (SCS) et d'embarcation de survie (SRV) ; « tous les simulateurs fournissent un logiciel instructeur ». Rien de public sur un
  simulateur de passerelle complet ; l'instructeur du simulateur GMDSS sert de **serveur** pour jusqu'à 8 postes élèves
  sur réseau local, un second poste instructeur étant fourni au-delà. **Peu utile pour la passerelle** ; retenu pour la
  structure « un poste instructeur serveur, N postes élèves ».

### 16.5 Bridge Command (libre)

- Site <https://www.bridgecommand.co.uk/>, documentation <https://www.bridgecommand.co.uk/Documentation>, code
  <https://github.com/bridgecommand/bc> (GPL-2, voir § 9.1). Programmes : **Bridge Command** (poste de conduite : vue 3D,
  radar, traceur), **Map Controller** (poste instructeur, 2D, relié par un protocole réseau documenté :
  <https://www.bridgecommand.co.uk/Doc/Current/networkprotocol.html>), **Multiplayer**, **Scenario writer**
  (<https://www.bridgecommand.co.uk/Doc/Current/writer.html>) ; plusieurs ordinateurs et écrans pour le panorama
  (tutoriel 5 : <https://www.bridgecommand.co.uk/Doc/Current/Tutorial.html#multi>) ; commandes réelles de manette et de
  barre (<https://www.bridgecommand.co.uk/Doc/Current/joystick.html>) ; formats de fichiers ouverts (modèles de navire,
  mondes, scénarios en `.ini`).
- **À retenir** : exemple de séparation poste de conduite / poste instructeur / scénarios en fichiers texte ; le tutoriel 4
  « exercices interactifs » est l'exercice de base. Rendu 3D simple (Irrlicht) : pas une référence visuelle.

### 16.6 Cinq idées à retenir pour Pytheas

1. **Un seul logiciel, des configurations qui changent d'échelle** (K-Sim Class A à D ; NAUTIS Class A, B, C ; NTPRO du
   nuage à la mission complète). Pytheas est déjà là (serveur + cabines à écrans configurables, J9b) : garder une seule
   base de code et des rôles regroupables.
2. **Un poste instructeur qui combine une vue 3D et une carte 2D, des modifications en direct, et des pannes immédiates ou
   programmées** (NAUTIS § 2.9, K-Sim). Y ajouter les **déclencheurs automatiques** (K-Sim « e-coach ») et le **choix de
   l'information vue par chaque poste** (K-Sim).
3. **Enregistrement total, rejeu à cadence variable et reprise à un instant donné** (NAUTIS, K-Sim « resume »). Pytheas
   journalise déjà au bit près (rejeu) ; il manque la **reprise de l'élève à l'instant choisi**, qui ne contredit pas
   « le serveur est le monde réel en direct » (c'est le journal qui est relu, pas un prédicteur).
4. **Des instruments en panneaux configurables, à l'image des vrais appareils** (NAUTIS : conning, instruments à onglets,
   « overhead » ; NTPRO 7 : conning et « overhead » qui reproduisent les affichages de bord ; K-Sim : pupitres sur
   mesure). Va dans le sens de J11b (appareils réels de `appareils_reels_references.md`).
5. **Un référentiel de certification comme liste de contrôle** : DNV-ST-0033 (classes A à D), cours types OMI (1.07, 1.08,
   1.22, 1.32, 7.03 dans le catalogue NAUTIS), STCW I/12. Les fonctions de l'instructeur de NAUTIS (démarrer, arrêter,
   remettre à zéro, tracer, pannes, rejeu) forment une liste de contrôle prête à vérifier sur le poste instructeur de
   Pytheas. Corollaire : une bibliothèque modeste suffit (NAUTIS en vend 5 ou 10 navires et environnements).

À éviter : le tout-photoréalisme (Unreal Engine 5 chez NTPRO 7 et K-Sim R7) ; l'assistant vocal (NTPRO 7) est une curiosité,
pas un besoin d'ETDEL.

### 16.7 Références de cette section
- Wärtsilä, pages citées au § 16.1 ; Wärtsilä, *NTPRO 7* (brochure) ; Alphatron Marine, *Navi-Sailor 4000 ECDIS User Manual*
  (v. 3.02.350, 02/2021) ; université polytechnique de Hong Kong, fiche LMS0001.
- Kongsberg Maritime, *K-Sim Navigation* et *K-Sim Instructor System* (pages citées au § 16.2).
- VSTEP, *Sales Catalogue 2024-2025*, § 2.1 à 2.9 ; pages NAUTIS citées au § 16.3.
- PC Maritime, page *Simulators* ; Bridge Command, pages de documentation citées au § 16.5.
- Voir aussi `docs/recherches/appareils_reels_references.md` (notices et interfaces des appareils réels de J11b).

## Références

### Documents et pages utilisés
- `CLAUDE.md` (règles 9, 10, 11) ; `docs/90_ORGANISATION_ET_FEUILLE_DE_ROUTE.md` § 15 « Feuille de route à suivre » ;
  `docs/30_ZONES.md` (sources ouvertes) ; `docs/recherches/0151_eau_meteo.md` ; `docs/recherches/j8_navires_3d.md`.
- Sky3D, `LICENSE.txt`, `addons/sky_3d/ThirdParty.md`, licences des textures. https://github.com/TokisanGames/Sky3D
- Terrain3D, documentation *Supported Platforms* et notes de version 1.0.2. https://github.com/TokisanGames/Terrain3D
- ProtonScatter. https://github.com/HungryProton/scatter
- Sunshine Clouds 2. https://github.com/Bonkahe/SunshineClouds2
- Bridge Command, `LICENSE` et `src/RadarCalculation.cpp`. https://github.com/bridgecommand/bc
- OpenCPN, `data/s57data`. https://github.com/OpenCPN/OpenCPN
- radar_pi, `include/navico/`, `src/navico/NavicoReceive.cpp`, `src/emulator/`. https://github.com/opencpn-radar-pi/radar_pi
- Mayara, `README.md`, `DEVELOPER.md`, `docs/internals/arpa.md`, `src/lib/brand/navico/protocol.rs`,
  `src/lib/brand/emulator/`, `src/lib/protos/RadarMessage.proto`. https://github.com/MarineYachtRadar/mayara-server
- filterpy. https://github.com/rlabbe/filterpy ; Stone Soup. https://github.com/dstl/Stone-Soup
- OpenBridge Web Components, `LICENSE.txt`, `README.md`, versions publiées. https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents
- Njord. https://github.com/manimaul/njord
- Catalogue de présentation S-101 de l'OHI. https://github.com/iho-ohi/S-101_Portrayal-Catalogue
- OSM2World, `LICENSE`. https://github.com/tordanik/OSM2World
- API Sketchfab (recherche par licence, fiches des modèles). https://api.sketchfab.com/v3/
- API de la 3D Warehouse (recherche, fiches : polygones, formats, tailles). https://3dwarehouse.sketchup.com
- Poly Haven, licence. https://polyhaven.com/license
- ambientCG, licence. https://docs.ambientcg.com/license/
- OpenGameArt, *Container ship full*. https://opengameart.org/content/container-ship-full
- Quaternius, *Ships Pack*. https://quaternius.com/packs/ships.html
- Kenney, *Watercraft Kit*. https://kenney.nl/assets/watercraft-kit
- Freesound (recherches filtrées CC0). https://freesound.org
- Sonniss, licence du GDC Bundle. https://sonniss.com/gdc-bundle-license/
- Godot, notes de la 4.5 bêta 2 (pilote SDL3 des manettes). https://godotengine.org/article/dev-snapshot-godot-4-5-beta-2/
- NOAA, téléchargement des ENC. https://www.charts.noaa.gov/ENCs/ENCs.shtml
- Licence Copernicus et mentions du CMEMS. https://marine.copernicus.eu
- Ifremer MARC, fiches MARS2D/MARS3D. https://marc.ifremer.fr
- CGTrader, licence *Royalty Free* (forums et fiches) ; TurboSquid, fiche *Stena Edda*.
- Reality Modelling, fiche *Stena Embla and Stena Estrid* et page d'accueil. https://www.realitymodelling.uk.com/product/stena-embla-imo-9807322-and-stena-estrid-9807293/
- niferry.co.uk, *Stena E-Flexer – Stena's new class of Ro-Pax ferries* (caractéristiques de la classe). https://www.niferry.co.uk/stena-e-flexer-new-stena-ropax-ferries/
- `docs/references_visuelles/eflexer_profils_classe.webp`, `eflexer_trois_quarts_avant.webp`, `eflexer_vue_dessus.webp` ;
  `docs/recherches/j8_navires_3d.md` § 3.2 (modèle maison de l'E-Flexer).
- 3D Warehouse, conditions d'utilisation et licence générale des modèles (résumées d'après les forums SketchUp et
  Sweet Home 3D ; texte officiel à relire). https://3dwarehouse.sketchup.com/tos/

### Documents utiles
- OMI, RIPAM 1972, annexe III (caractéristiques des appareils de signalisation sonore).
- OMI, résolution A.1021(26), *Code on Alerts and Indicators* ; IEC 62923-1 et -2 (gestion des alertes de passerelle).
- OHI, S-52 *Specifications for Chart Content and Display Aspects of ECDIS* ; S-57 ; S-101.
- IEC 62388 (radar de navigation de bord, exigences de performance et d'essai) ; OMI, résolution MSC.192(79)
  (normes de fonctionnement des radars).
- Fossen T. I. (2021). *Handbook of Marine Craft Hydrodynamics and Motion Control*, 2e éd., Wiley.
- Gregers-Hansen V., Mital R. (2012). *An Improved Empirical Model for Radar Sea Clutter Reflectivity*, IEEE TAES 48(4).
- Skolnik M. (2008). *Radar Handbook*, 3e éd., McGraw-Hill (fouillis de mer et de pluie, propagation).
- Faltinsen O. M. (1990). *Sea Loads on Ships and Offshore Structures*, Cambridge University Press (chaînette, mouillage).
- Godot, documentation *Importing 3D scenes*, *Runtime file loading and saving* (GLTFDocument), *Mesh level of detail*,
  *Visibility ranges*.
