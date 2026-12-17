<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM des ports de commerce, secteur bretagne_sud (17/12/2026) -->
# Collecte des ports de commerce, secteur bretagne_sud (raz de Sein à l'estuaire de la Loire)

## État pour une reprise (17/12/2026, 21 h 35)
- Liste validée par ETDEL (17/12/2026) : **zone fine** pour l'estuaire de la Loire (Donges, Montoir, Saint-Nazaire), Nantes, Lorient et Concarneau ; rangs 4 à 11 en **décor** ; **Hennebont hors de la collecte**. La Loire jusqu'à Nantes est entrée dans le secteur (« on prendra Nantes »).
- **Fait et vérifié** (planches de recalage et vues d'ensemble regardées, ligne au registre) : 28 jeux `shom_raster_marine_*` et la Pub 143. Zone fine : estuaire (atterrissage S-N1 et approches 10 m, estuaire 5 m, plans de Saint-Nazaire, Montoir et Donges à 1 m), Loire jusqu'à Nantes (5 m, port de Nantes 2,5 m), Lorient (5 m, 1 m), Concarneau (2,5 m, 1 m) ; **fiches complètes** pour ces lieux (classement, feux relus sur le PDF de la Pub 113, amers, marée RAM, sources ouvertes présentes et manquantes). Décor : Bénodet, Loctudy, Port-Tudy, Le Palais, Port Maria, Vannes, Pornic (vues faites ; fiches dans l'annexe, non recoupées sur le PDF).
- **Reste**, par ordre d'intérêt : Loire au niveau 9 de Donges au Pellerin ; lecture des cartouches et notas (zéros, profondeurs entretenues, numéro de la carte du fleuve) ; tableaux de postes de la Pub 143 (p. 29, 45, 46) à relire sur le PDF ; Nantes en amont de Trentemoult : aucune carte détaillée servie, noté seulement.
- **Amers** (tâche `amers_ports.md`, hors dépôt, `sources_monde\releves_amers\<lieu>\RAPPORT.md`, sous-agents relus le 17/12 au soir) : estuaire de la Loire 56 listés, 7 documentés (19 vues ; Commons en 429 depuis 22 h 40 ; un téléchargement en cours dépose encore dans monument américain, raffinerie et église de Donges, Paimbœuf, église Saint-Nazaire : 1 vue déposée à 23 h 22 ; le reste passe à la session « Port : estuaire de la Loire ») ; Nantes et la Loire 49 listés, 33 vues dans 15 dossiers, tableau et registre écrits ; Concarneau 24 listés, 16 documentés (51 vues), 8 sans vue ouverte ; Lorient 37 listés, 14 documentés (60 vues), repris par la session « Port : Lorient ». Installations militaires en service notées sans vue (arsenal et Pointe de l'Espérance à Lorient, Indret, Naval Group à Saint-Nazaire) ; à trancher par ETDEL : vues de la Tour de la Découverte (dans l'arsenal) et du sémaphore de Beg Meil (statut non établi).
- Questions pour ETDEL : ordre interne de la Loire (Donges, Montoir, Saint-Nazaire, Nantes).
- Outils de travail (hors dépôt) : `ranger.py`, `controle.py`, `ligne_registre.py`, `apparier.py` et `enveloppe_page.js` (à coller dans la page) dans le dossier de notes des sessions, `side-session-notes\local_c2349bd2-fb6e-4cff-986c-5f3050a679ac\collecte_bretagne_sud_outils\`.
- Page du service : son jeton expire (observé une fois au bout d'environ 20 minutes : 403 sur les dalles) ; recharger la page, recoller l'enveloppe, faire défiler la carte d'un cran ; `echecs` doit rester à 0.

## Hors du monde livré et de l'emprise de la projection
Tous les ports de ce secteur sont **hors du monde `manche` livré** (il s'arrête vers 2,1° O et 48,9° N, Cherbourg) et **au Sud de l'emprise de la région** (`docs/30_monde.md` § 7.3.1 et `config/region_manche.toml` : 6°30' O à 2°36' E, **48°18' N** à 51°18' N). Le plus au Nord, Audierne (RAM : 48,0216 N), est à 31 km au Sud de cette limite ; Saint-Nazaire (47,2669 N) à 115 km (différences de y du Lambert Manche par `geo.geo_vers_monde`).

### Ce que l'extension demandera au socle (chiffré par `Pytheas/pytheas/commun/geo.py`)
Lambert Manche (parallèles 48°50' et 50°40' N, méridien 1°20' O) ; facteur d'échelle k = ρ·n / (a·m(φ)) (Snyder éq. 15-4) calculé avec les constantes du module (`_LM_AF`, `_LM_N`, `_lm_t`, `_lm_m`), convergence par `geo.convergence(x, y)` ; recoupé par `pyproj.Proj(geo.PROJ_LAMBERT_MANCHE).get_factors` à 10⁻⁹ près. Positions : sites RAM 2025 (`shom_ram`, RAM.csv, ligne citée).

| Point | x, y Lambert Manche (m) | k | Allongement | Convergence γ |
|---|---|---|---|---|
| Saint-Nazaire (RAM l. 144 : 47,266944 N, −2,201667) | 434 237, 224 214 | 1,000796 | +796 ppm, +0,80 m/km | −0,663° |
| Lorient, port de commerce (RAM l. 121 : 47,7375 N, −3,3545) | 348 352, 278 225 | 1,000481 | +481 ppm, +0,48 m/km | −1,543° |
| Concarneau (RAM l. 103) | 307 455, 294 593 | 1,000402 | +402 ppm | −1,964° |
| Audierne (RAM l. 105) | 260 977, 312 881 | 1,000322 | +322 ppm | −2,446° |
| 47°00' N, 2°12' O (limite Sud provisoire) | 434 020, 194 511 | 1,001003 | +1 003 ppm, +1,00 m/km | −0,662° |
| Rappel : 48°18' N sur le méridien central (limite actuelle) | 500 000, 338 749 | 1,000190 | +190 ppm | 0 |

- Déformation : à Saint-Nazaire une longueur du plan est 0,08 % plus longue que sur le terrain (80 cm par km), quatre fois l'écart actuel au bord Sud de l'emprise (0,19 m/km) ; elle atteint 1 m/km à 47°00' N. La conique reste conforme (angles justes) : effet sur les distances, les surfaces (×k², +0,16 % à Saint-Nazaire) et l'échelle des vues 3D, à corriger là où le moteur prend une distance du plan pour une distance vraie, ou à accepter et dire.
- Convergence : −0,66° à Saint-Nazaire, −1,54° à Lorient (−2,45° à Audierne) ; dans les bornes déjà vécues à l'Ouest de la Manche (Ouessant, 5°05' O, est plus à l'Ouest). Aucune limite nouvelle.
- Coordonnées : y descend à 194 500 m à 47°00' N, x à 261 000 à Audierne : toujours positives (convention du module : « positives sur toute la région »), sans changement de formule ; seule l'emprise déclarée (`region_manche.toml`, § 7.3.1) est à étendre.
- **Marée** : `copernicus_maree` (NWSHELF AMM-FOAM, VE du 16/06/2026 et ME du 24/06/2026) a été extrait sur l'emprise de la région, Sud à 48,3° N (`outils/monde_socle/maree_telecharger.py`, `config/region_manche.toml`) ; les grilles dérivées `monde_production/maree/VE.json` commencent à y0 = 337 500 m (≈ 48°18' N). **Aucun port du secteur n'est couvert** : Saint-Nazaire est à 113 km au Sud de la grille, Lorient à 59 km. Une nouvelle extraction vers le Sud (jusqu'à 47°00' N, au-delà pour l'estuaire et ses approches) serait nécessaire, avec ses deux journées VE et ME ; l'étendue Sud du produit NWSHELF n'a pas été vérifiée (manuel du produit non lu) : à vérifier avant, la Loire pouvant tomber près de sa limite ouverte.
- **Sites RAM du monde** (`monde_production/maree/ports.json`, 107 sites) : le plus au Sud est Tinduff (48,3358 N, rade de Brest) ; **aucun site du secteur**. Le RAM 2025 du SHOM (jeu `shom_ram`) porte bien les sites du secteur (Audierne, Le Guilvinec, Concarneau, Port-Tudy, Lorient, Le Palais, Port-Navalo, Vannes, Le Croisic, Saint-Nazaire…), à ajouter.
- Atlas de courants 2D du SHOM : seuls baie de Seine et Pas-de-Calais au registre ; aucun pour le secteur.

## Liste des ports du secteur
(Écrite avant les vues de la Loire et de Lorient, au premier commit, mais sous forme provisoire ; le classement ci-dessous a été complété pendant les premières prises.)
Source : la Pub 191 (`msi_nga_pub191`) **ne couvre pas ce secteur** (« English Channel » : aucune mention de Lorient, Concarneau ni Saint-Nazaire dans son texte). La côte du raz de Sein à la Loire est décrite par la **NGA Pub. 143, Sailing Directions (Enroute) West Coast of Europe and Northwest Africa**, secteur 1 « Ile d'Ouessant to Pointe du Croisic » (§ 1.14 Pointe du Raz à § 1.41) et secteur 2 « La Loire to Pointe de la Coubre » (§ 2.6 à 2.9 : La Loire, Saint Nazaire, Montoir, Donges). Téléchargée ce soir (copie Wayback du 10/10/2025, 15 556 762 octets, fin `%%EOF`, sha256 90e57d36…0056e8f) et rangée avec les autres publications NGA (`msi_nga\Pub143bk.pdf`), ligne au registre. Feux : NGA Pub. 113 List of Lights (`msi_nga`).

Classement par le navire maximal admis puis le trafic décrit (relevé par un sous-agent sur la Pub 143 et contrôlé ici ; pages PDF et paragraphes dans l'annexe). Les trois terminaux de la Loire partagent le chenal d'accès (350 m, 16,1 m, Pub 143 p. 42, § 2.6) et une seule couverture de cartes : ils sont traités ensemble comme un lieu.

| Rang | Lieu | WPI | Navire maximal admis (Pub 143) | Trafic |
|---|---|---|---|---|
| 1 | **Estuaire de la Loire : Donges, Montoir, Saint-Nazaire** (puis la Loire jusqu'à Nantes, WPI 36900, section 1 bis) | 36860, 36855, 36850 | chenal 350 m / 16,1 m ; Donges jusqu'à 336 m à quai, pétroliers 300 000 tpl partiellement chargés ; Montoir méthaniers 345 m / 13,1 m ; Saint-Nazaire bassins 180 m / 8,5 m (§ 2.6 à 2.9, p. 42 à 47) | pétrole et GPL, GNL, conteneurs, ro-ro, vrac, chantiers navals |
| 2 | **Lorient** (Kergroise) | 36680 | 250 m / 12,8 m (§ 1.26, p. 32) | ferries, ro-ro, vrac, croisière, pêche, base navale |
| 3 | **Concarneau** | 36620 | 105 m / 6,2 m en VE (§ 1.22, p. 28) | pêche, caboteurs |
| 4 | Bénodet (Odet) | — | caboteurs 3 000 tpl, chenal 4 m (§ 1.20, p. 28) | caboteurs, plaisance |
| 5 | Loctudy | — | 5 m en VE (§ 1.20, p. 27) | pêche |
| 6 | Port-Tudy (Groix) | — | 2 à 3 m (§ 1.25, p. 30) | ferries |
| 7 | Le Palais (Belle-Île) | — | 2,9 m dans le chenal (§ 1.31, p. 35) | ferries, pêche |
| 8 | Port Maria (Quiberon) | — | 3 m (§ 1.30, p. 34) | ferries, pêche |
| 9 | Vannes | — | 700 tpl, 65 m, 4 m à PM (§ 1.37, p. 38) | ferries, petits caboteurs |
| 10 | Hennebont (Blavet, amont de Lorient) | — | caboteurs 80 m, 4 m en VE (§ 1.26, p. 32) | caboteurs |
| 11 | Pornic | — | 50 m, 3,4 m (§ 2.14, p. 48) | petits ferries |

- Seuls les rangs 1 à 3 sont des ports de commerce au sens fort ; 4 à 11 sont des ports de pêche, de ferries ou de caboteurs. L'ordre interne de la Loire (Donges, Montoir, Saint-Nazaire) est une question pour ETDEL, sans effet sur les vues (une seule couverture).
- Hors liste : Audierne, Saint-Guénolé, Le Guilvinec, Lesconil, Étel, La Trinité, Port-Navalo, Le Croisic, La Turballe, Le Pouliguen, Pornichet (pêche ou plaisance d'après la Pub 143) ; terminal pétrolier de Piriac (tankers militaires 40 000 tpl, pipeline « hors service » en 1996, § 1.41). Douarnenez est au Nord du raz : secteur `bretagne`.
- Hennebont est en amont de Lorient sur le Blavet (comme la Loire en amont de Donges) : à confirmer s'il est voulu.

## Méthode des vues (17/12/2026)
- Navigateur intégré, page `…/SHOM/France_RasterMarine/MapServer?f=jsapi`, sans jeton ni connexion de notre part ; fenêtre émulée à 800 × 730, carte de 776 × 657 pixels en (12, 48) (`rect = [12, 48, 776, 657]`), comme les secteurs `normandie` et `nord`.
- Carte de la page retrouvée par une enveloppe posée sur les méthodes du prototype `esri.Map`, centrée par `centerAndZoom` sur un point Lambert-93 et un niveau ; emprise notée = `map.extent` relue après le chargement des dalles (`map.updating` faux, aucune image incomplète, 1,2 s d'attente). Pas entre vues : 706 × 598 pixels (habillage masqué par `carte_shom.py` repris des voisines).
- Chaque capture est écrite par le navigateur en JPEG 800 × 730 ; appariement capture–emprise par l'ordre des prises (chaque prise rend son chemin). Rangement par deux scripts de travail du scratchpad (non versionnés) : copie en `vues/vue_NN.jpg` avec contrôle de la taille et de la résolution de chaque emprise (à 1 % près du niveau), `source.toml` (format des relevés de la Seine), puis `python -m outils.monde_s57.carte_shom telechargements/<jeu>` (outil non modifié). Registre : ligne ajoutée en fin de fichier, nombre, octets et empreinte par la fonction `empreinte` de `outils/monde_socle/registre.py`.
- Contrôle : `controle/ensemble.png` (aperçu réduit) et `controle/recalage.png` (12 vignettes agrandies 4 fois, croix rouge à la position du feu du jeu `shom_balisage`, couche `lights`), dans le dossier du jeu. Le monde `manche` n'a aucun point dans ce secteur : le recalage se fait sur le Balisage maritime du SHOM.
- **Ce que sert le service ici** : une mosaïque de cartes par niveau. Les plans portuaires n'apparaissent souvent qu'au niveau 10 ; aux niveaux 8 et 9 la même zone peut n'être servie que par une carte à petite échelle agrandie (rade de Lorient ; bassins de Saint-Nazaire et Montoir). Il faut donc sonder les niveaux 8, 9 et 10 sur chaque port avant de choisir (fait pour tous ; à Bénodet, Port Maria et Vannes le niveau 10 n'est que le niveau 9 agrandi).

## 1. Estuaire de la Loire (Donges, Montoir, Saint-Nazaire) — vues faites
### Fiche (zone fine, ETDEL 17/12/2026)
- **Classement** (Pub 143 § 2.6 à 2.9, p. 42 à 47) : chenal d'accès 350 m et 16,1 m ; Donges (WPI 36860) pétroliers de 300 000 tpl partiellement chargés, jusqu'à 336 m à quai, chenal 7,9 m au moins ; Montoir (WPI 36855) chenal 12,8 m, méthaniers de 345 m ; Saint-Nazaire (WPI 36850) bassins à flot 180 m, 8,5 m, écluse 211 × 30 m, forme Joubert 350 × 50 m. Détail des postes : annexe (tableaux de la Pub 143 à relire sur le PDF, voir l'annexe).
- **Feux** : la table de l'annexe (fiche Saint-Nazaire, Pub 113 p. 40 et 41) a été **relue par extraction brute du PDF** pour les n° 896 à 1028 : positions, caractères, hauteurs et portées concordent ; noms précisés : n° 1008 « Arceau Oil Jetty » (Fl.R 4 s, 10 m, 9 M), n° 1024 « Jetty, head » de Donges (Fl(2)R 6 s, 9 m, 9 M), n° 982 vieux poste du bac (Fl(2)R 6 s, 5 m), n° 986 cale du chantier (Fl(2)R 6 s, 5 m), n° 1028 Paimboeuf, môle (Oc(3)WG 12 s, 9 m, W 10, G 7). Les feux portés par la carte (liste « Lu sur la carte » ci-dessous) concordent.
- **Amers** : Pub 143 (annexe, fiche Saint-Nazaire) et « Lu sur la carte » ci-dessous.
- **Marée** : RAM 2025 l. 144, Saint-Nazaire (47,266944 N −2,201667) : PHMA 6,60 ; PMVE 5,90 ; PMME 4,70 ; NM 3,61 ; BMME 2,25 ; BMVE 0,85 ; PBMA 0,06 m ; ZH à −3,16 m IGN69 ; Montoir l. 149 (section 1 bis) ; aucun site « Donges » au RAM. Voisins : Pointe de Saint-Gildas l. 153, Le Grand Charpentier l. 148, Pornichet l. 147.
- **Sources ouvertes** : RAM, Balisage maritime (193 objets à ±5 km de Saint-Nazaire), ports, épaves (26), réglementation (11), HOMONIM, fenêtres LiDAR HD et BD TOPO autour de 22 amers. **Manquent** : OSM de la Loire-Atlantique (Geofabrik Pays de la Loire absent du registre), LiDAR HD en dalles, RGE ALTI, BD TOPO et BD ORTHO, Litto3D, bathymétrie fine, courants 2D, copernicus_maree (hors grille).

### Vues de la carte
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_loire_approches_10m` | 7 (10 m/px) | 16 (4 × 4) | 272 120 à 301 060 × 6 672 715 à 6 697 235 | 399 400 à 429 700, 196 800 à 223 000 | 3 030 × 2 620 px | 89,1 % |
| `shom_raster_marine_saint_nazaire_5m` | 8 (5 m/px) | 22 (3 + 7 + 7 + 5) | 297 060 à 322 120 × 6 690 657 à 6 702 913 | 424 200 à 449 700, 216 100 à 229 900 | 5 100 × 2 760 px | 69,0 % (coins sans vue, sur la terre) |
| `shom_raster_marine_saint_nazaire_1m` | 10 (1 m/px) | 14 | 306 212 à 309 106 × 6 698 371 à 6 701 546 | 433 300 à 436 300, 224 400 à 227 800 | 3 000 × 3 400 px | 61,4 % |
| `shom_raster_marine_montoir_1m` | 10 (1 m/px) | 12 (bande de 2 rangs) | 309 036 à 313 342 × 6 700 405 à 6 702 125 | 436 100 à 440 500, 226 500 à 228 600 | 4 400 × 2 100 px | 57,9 % |
| `shom_raster_marine_donges_1m` | 10 (1 m/px) | 16 (bande de 2 rangs) | 313 272 à 318 990 × 6 700 905 à 6 702 327 | 440 300 à 446 100, 227 300 à 229 100 | 5 800 × 1 800 px | 68,2 % |
- 10 m : chenal d'approche depuis la bouée S-N2, chenal du Sud et passe des Charpentiers, Grande Rade, zone d'attente, chenal du Nord, Banc de Guérande avec le **parc éolien en mer** (éoliennes, sous-station et bouées jaunes portées), plateaux de la Banche et de la Lambarde, Le Grand Charpentier, jusqu'à la Pointe de Chémoulin. Limite de la carte 6797 (INT 1841) visible. La bouée SN1 (47°00,1' N 2°39,8' W) est hors des vues, au Sud-Ouest.
- 5 m : de la Pointe de Chémoulin et du chenal de Bonne-Anse (« Profondeur entretenue 12,8 m ») par le pont de Saint-Nazaire jusqu'à Donges et Paimboeuf ; limite de la carte 7396 (INT 1842) visible. Aux niveaux 7, 8 et 9, les bassins de Saint-Nazaire et les terminaux de Montoir ne sont servis que par une carte à petite échelle agrandie, sans quais.
- 1 m : **le plan du port n'est servi qu'au niveau 10** (sondé après coup, sur avis) : Saint-Nazaire (Petite Rade, avant-port, Vieux Môle Q(3)10s18m11M, entrée Est Fl(3)R.12s9m7M, bassin de Saint-Nazaire 8,7 m, forme Joubert, écluse Joubert, bassin de Penhoët, formes des Chantiers de l'Atlantique) ; Montoir (centre roulier RoRo2 Fl.R.2,5s, terminal à marchandises diverses et à conteneurs, terminal méthanier postes aval Fl(3)R.12s8M et amont, zone d'évitage, terminal multivrac, quai de Montoir postes 1 à 4, « Profondeur entretenue 12,8 m ») ; Donges (postes à liquides, appontement pour barges, appontement charbonnier, marégraphe, terminal pétrolier postes 1 à 7 et Arceau, télémarégraphe, Donges Fl(3)R.12s, « Profondeur entretenue 12,8 m à 4,7 m »). Les bandes de Montoir et Donges ont 1,25 km de large le long de la rive Nord ; le Nord du bassin de Penhoët (au-delà de 6 700 823) n'est pas couvert.
### Contrôle (planches regardées)
- 10 m : raccords sans couture visible (isobathes, chenaux et texte continus) ; changement de carte visible dans la rangée Nord (texte plus fin, autre carte servie), normal. Recalage : Basse du Martroger (tourelle Q.WRG), Le Grand Charpentier, bouées No 1 à No 8, Lancastria : la croix tombe sur le point du symbole à 1 à 2 pixels, **10 à 20 m**.
- 1 m : raccords sans couture (vue d'ensemble de Montoir regardée en entier, Saint-Nazaire et Donges en réduction) ; recalage : 8 feux de l'avant-port et des écluses de Saint-Nazaire, 8 feux et bouées de Donges (No 27 à No 33), 3 feux de Montoir : croix au centre de l'étoile ou au pied à 1 pixel, **1 m**. Petites encoches noires aux jonctions des bandes (vues décalées en y), hors des quais.
- 5 m : raccords sans couture ; coins noirs hors des vues (rangées incomplètes). Recalage : mât de 125 m (R Lts) et feu d'entrée du port : croix sur le pied du symbole à 1 pixel, **5 m** ; bouées du chenal (No 6, No 8, No 10) : de 0 à 10 pixels (jusqu'à 50 m), écart propre aux bouées (déplacées) non élucidé ; une vignette (feu « Iso » près du pont, 47,28484 N −2,17337) tombe à 40 pixels d'une étoile voisine : feu non identifié sur la carte, non élucidé.
### Lu sur la carte (amers et feux, hauteurs entre parenthèses telles que portées)
Mâts (125) et (120) R Lts au Nord de Saint-Nazaire ; château d'eau (83) ; (62) ; ancien phare de Kerlédé (43) ; feu de Portcé Q.36m24M ; Pointe d'Aiguillon Oc(3)WR.12s27m et Q.6m22M ; Pointe de Chémoulin, station CG (74) ; pylônes du pont « PILIER (127) (R Lts) » ; Les Morées Fl(3)WR.12s ; Le Pointeau Fl.WG.4s4m ; Saint-Brévin (51) ; écluse Joubert, mât (32) ; Paimboeuf Oc(3)WG.12s ; Le Grand Charpentier Q.WRG.22m ; Basse du Martroger Q.WRG ; La Couronnée Fl(2)G.6s, racon et AIS ; zone d'attente, zone maritime et fluviale de régulation, pilotage obligatoire. Cartes du SHOM vues : 7396 (INT 1842), 6797 (INT 1841) ; échelles non trouvées (cartouches hors des vues).
### Reste
- Fait ensuite (21 h 30) : **atterrissage**, jeu `shom_raster_marine_loire_atterrissage_10m` (niveau 7, 4 vues, boîte Lambert Manche 392 500 à 415 200, 190 900 à 204 000, 2 270 × 1 310 px, 63,0 %), jointif au jeu des approches : bouée S-N1 (LFl.10s, racon Z, AIS), début du chenal d'approche, zone de dragage. Recalage : la croix du Balisage (47,00126 N −2,66386) tombe sur le pied du symbole de S-N1 à 1 pixel, **10 m**. Au Sud de 47°00' N le service passe à une carte à plus petite échelle (chiffres agrandis).
- Nord du bassin de Penhoët : sondé à 21 h 40, la limite Nord du plan servi au niveau 10 passe vers 6 700 880 Lambert-93 ; au-delà, seule la carte à petite échelle (rien de plus fin à prendre). Lecture des cartouches et des notas de profondeur entretenue.

## 1 bis. La Loire de Donges à Nantes — vues faites (ETDEL, 17/12/2026 : « on prendra Nantes »)
### Fiche
- **Pub 143** (§ 2.10 et 2.11, p. 47) : Nantes, « important commercial port » des deux rives, à environ 30 milles en amont de Saint-Nazaire (WPI 36900) ; le fleuve s'y divise en bras de la Madeleine et bras de Pirmil autour de l'Île Sainte-Anne. Chenal de Donges à Nantes dragué de 4,6 à 7,9 m, sujet à l'envasement (§ 2.9). Quais privés du Carnet (2,5 milles en amont de Donges, rive Sud), de Couëron, Basse-Indre et Haute-Indre (15, 17 et 19 milles, rive Nord) : jusqu'à 7 m de tirant d'eau selon la marée ; poste de la centrale de Cordemais (7,5 milles en amont de Donges) : 30 000 tpl et 9 m ; quai d'Indret, 140 m, navires militaires de 5 m ; quai de Paimboeuf : chimiquier de 160 m et 7,1 m (§ 2.10). Courants de flot jusqu'à 2,5 nœuds à fleuve bas, jusant de 2 à 4 nœuds selon la hauteur du fleuve (§ 2.9). Pilotage : § 2.6 (voir Saint-Nazaire).
- **Ports de marée de référence le long du fleuve** (RAM 2025, `shom_ram`, niveaux au-dessus du ZH, ZH à −3,159 m IGN69 pour les quatre) :
  | Site (ligne de RAM.csv) | Position | ET | PHMA | PMVE | PMME | NM | BMME | BMVE | PBMA |
  |---|---|---|---|---|---|---|---|---|---|
  | Montoir de Bretagne (l. 149) | 47,305556 N −2,108361 | 3,71 | 6,82 | 6,10 | 4,80 | 3,69 | 2,25 | 0,75 | −0,08 |
  | Cordemais (l. 150) | 47,277222 N −1,889806 | 4,02 | 7,03 | 6,35 | 5,00 | 3,78 | 2,05 | 1,00 | 0,42 |
  | Le Pellerin (l. 151) | 47,205389 N −1,765139 | 4,41 | 7,20 | 6,45 | 5,15 | 3,97 | 2,15 | 1,35 | 0,76 |
  | Nantes (Chantenay) (l. 152) | 47,193444 N −1,633667 | 4,76 | 7,31 | 6,55 | 5,25 | 4,10 | 2,25 | 1,55 | 0,74 |
  Le marnage croît vers l'amont et la basse mer s'y relève (BMVE 0,85 m à Saint-Nazaire, 1,55 m à Nantes) : la marée du fleuve dépend aussi du débit (Pub 143 § 2.9), ce qu'aucune donnée du registre ne porte (pas de débit de la Loire au registre ; `hubeau_debit_vernon` est la Seine).
- **Socle** (`geo.py`, recoupé par pyproj) : Nantes (Chantenay), x 477 221, y 215 701 ; k = 1,000851 (+0,85 m/km) ; convergence −0,23°.
- **Limite amont de la carte** : la carte du fleuve à grande échelle s'arrête juste en amont de la zone d'évitage de Trentemoult et du quai Saint-Louis, vers 353 750 / 6 688 700 Lambert-93, soit **47°12,5' N 1°34,6' W** (lu sur la limite magenta des vues, à 100 m près) ; en amont (Île de Nantes, bras de la Madeleine et de Pirmil, quais du centre), le service ne sert qu'une carte à petite échelle agrandie, sans sondes. Numéro de la carte du fleuve non lu (cartouche hors des vues) ; la limite de la 7396 (INT 1842) est vue en aval de Paimboeuf.
- **Sources ouvertes** : RAM (4 sites), Balisage maritime (feux et bouées du chenal, recalage ci-dessous) ; OSM de la Loire-Atlantique absent du registre (Geofabrik Bretagne ne la couvre pas) ; aucun LiDAR, RGE ALTI, BD TOPO ni Litto3D.
### Vues de la carte
| Jeu | Niveau | Vues | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|
| `shom_raster_marine_loire_donges_cordemais_5m` | 8 (5 m/px) | 6 | 445 800 à 457 300, 222 000 à 230 100 | 2 300 × 1 620 px | 73,7 % |
| `shom_raster_marine_loire_cordemais_5m` | 8 | 4 | 456 600 à 464 600, 218 400 à 227 200 | 1 600 × 1 760 px | 66,5 % |
| `shom_raster_marine_loire_pellerin_indre_5m` | 8 | 6 | 463 900 à 475 400, 214 100 à 222 000 | 2 300 × 1 580 px | 75,5 % |
| `shom_raster_marine_loire_nantes_5m` | 8 | 6 | 474 600 à 486 000, 214 300 à 221 100 | 2 280 × 1 360 px | 87,8 % |
| `shom_raster_marine_nantes_2_5m` | 9 (2,5 m/px) | 3 | 476 000 à 481 600, 215 200 à 217 200 | 2 240 × 800 px | 78,7 % |
- Bande de 2 rangs (6,5 km de large) le long du fleuve, découpée en 4 jeux pour que chaque boîte reste couverte à plus de moitié. Au niveau 8 la carte du fleuve est servie réduite (texte fin mais lisible) ; le niveau 9 est sa meilleure échelle (pris pour le port de Nantes seulement, de Port-Lavigne à Trentemoult) ; au niveau 10, rien de plus fin hors des postes de Cordemais.
- Lu sur la carte : « Profondeur entretenue 4,7 m » de Donges à Nantes ; Paimboeuf Oc(3)WG.12s ; Le Carnet, anciens feux ; Cordemais : poste charbonnier, centrale, télémarégraphe, Fl.R.2,5s ; bouées No 27 à No 63 environ ; Le Pellerin Fl(3)G.12s ; marégraphe de La Martinière ; Couëron VQ.R, Tour de la Fonderie (75) ; Indret, Basse-Indre Fl(3)R.12s, Mindine Q.G ; Haute-Indre Fl(2)R.6s ; terminal pétrolier (quai E. Cormerais), pont de Cheviré, échelle de marée ; quais de Roche-Maurice, Gobin, Blanzy, EDF, du Cordon Bleu, Saint-Louis ; zone d'évitage de Trentemoult (Fl.Y.2,5s), alignement 2 Lts 063,4°.
### Contrôle (planches regardées)
- Raccords sans couture visible à la réduction ; le fleuve est continu d'un jeu à l'autre. Recalage sur 6 feux et bouées par jeu (Le Carnet, La Ramée, EDF Belle Île, No 37, Moutons, Q(9) de Cordemais, Haut-Bois, Sardine, Anglo No 43, Couëron, Paradis No 52, Grand Pont, Pellerin, Basse-Indre, Port-Lavigne, Cheviré, Trentemoult) : croix sur l'étoile ou le pied à 1 pixel, **5 m** au niveau 8, **2,5 m** au niveau 9 ; un feu situé en amont de la limite (carte agrandie) n'est pas porté.
### Reste
- Nantes en amont de Trentemoult (Île de Nantes, bras de la Madeleine et de Pirmil) : **aucune carte détaillée n'est servie** par le service ; noté seulement, aucune autre source cherchée (consigne du 17/12/2026).
- Le fleuve au niveau 9 de Donges au Pellerin (seul le port de Nantes l'est).

## 2. Lorient — vues faites
### Fiche (zone fine, ETDEL 17/12/2026)
- **Classement** (Pub 143 § 1.26, p. 31 à 33 ; WPI 36680) : navires « généralement » jusqu'à 250 m et 12,8 m selon la marée et la houle (réduction de 0,5 à 1,5 m par houle) ; Passe de l'Ouest, principale, 8,5 m au moins ; Passe du Sud 3,6 m. Ferries, ro-ro, croisière, vrac, colis lourds, port de pêche de Kéroman, base navale (zone interdite). Pilotage obligatoire dès 60 m (40 m en amont du Rohu) ; vitesse 13 nœuds au plus sous la Citadelle, 10 au-dessus ; navires de plus de 500 m³ d'hydrocarbures : entrée de PM − 2 h à PM + 1 h, vent < 33 nœuds, visibilité > 700 m.
- **Feux** (NGA Pub 113, p. 36 et 37, relus par extraction brute du PDF, une entrée par numéro ; hauteur en mètres, portée en milles) :
  | N° | Feu | Position | Caractère | Haut. | Portée |
  |---|---|---|---|---|---|
  | 556 | Les Trois Pierres | 47°41,5' N 3°22,5' W | Q.RG | 11 | 6 |
  | 560 | Île aux Souris | 47°42,2' N 3°21,5' W | Q.WG | 6 | W 3, G 2 |
  | 565 / 565.1 | Alignement des Sœurs (avant) / Port-Louis (arrière, 740 m au 057°) | 47°42,1' N 3°21,8' W / 47°42,3' N 3°21,3' W | Q.W / Q.W | 11 / 22 | 13 / 18 |
  | 576 / 580 | Alignement de la Passe de la Citadelle (avant / arrière, 306 m au 016°30') | 47°43,5' N 3°21,6' W / 47°43,6' N 3°21,6' W | Q.G / Dir.Q.G | 8 / 14 | 13 / 13 |
  | 582 | Sainte-Catherine | 47°43,5' N 3°21,1' W | Q.G | 5 | 2 |
  | 584 | Port-Louis, jetée NE | 47°42,7' N 3°21,4' W | Fl.G 2,5 s | 7 | 4 |
  | 588 | Citadelle de Port-Louis, chenal côté E | 47°42,6' N 3°21,9' W | Oc.G 4 s | 6 | 6 |
  | 592 | La Petite Jument, chenal côté W | 47°42,6' N 3°22,1' W | Oc.R 4 s | 5 | 6 |
  | 596 | Le Cochon | 47°42,8' N 3°22,0' W | Fl.R 4 s | 5 | 5 |
  | 598 | Port de plaisance, brise-lames E | 47°43,1' N 3°22,0' W | Q(6)+LFl.W 15 s | 4 | 2 |
  | 600 / 604 | Alignement de Kéroman (avant / arrière, 91 m au 350°) | 47°43,6' N 3°22,0' W | Oc(2)R 6 s | 25 / — | 15 |
  | 608 | Kéroman, port de pêche, môle SE | 47°43,6' N 3°21,9' W | Fl.RG 4 s | 7 | 6 |
  | 612 / 616 | Alignement de Kernével (avant / arrière, 290 m au 217°) | 47°43,0' N 3°22,3' W / 47°42,9' N 3°22,5' W | Q.R | 10 / 18 | 15 |
  | 618 | Pengarne | 47°43,9' N 3°21,2' W | Fl.G 2,5 s | 3 | 3 |
  | 620 | Appontement ro-ro | 47°44,4' N 3°21,0' W | Q.R | 7 | 2 |
  | 624 | Pointe de l'Espérance | 47°44,5' N 3°20,7' W | Dir.Q.WRG | 8 | W 10, R 8, G 8 |
  | 629 | Citadelle de Port-Louis (directionnel) | 47°42,7' N 3°21,8' W | Dir.Q.WRG | 14 | W 7, R 5, G 5 |
  Ces lignes remplacent celles de l'annexe pour Lorient (580 à 592 y étaient décalées). Les caractères concordent avec la carte servie à 1 m (Oc.G.4s6m, Oc.R.4s5m, Fl.R.4s5m, Q.R.10m15M, Dir.Q.WRG.14m7/5M). Atterrissage : Pen Men (Groix) n° 532, voir l'annexe.
- **Amers** (Pub 143 p. 31 à 34) : église de Larmor-Plage ; flèche de l'église et Citadelle de Port-Louis ; grand silo au Nord du poste pétrolier ; tour d'observation « qui ressemble à un phare » 0,5 mille au Nord du quai de commerce (Tour de la Découverte, (62) sur la carte) ; base de sous-marins de Kéroman ; deux mâts radio de 106 m près de Plouhinec. Lus sur la carte : voir plus bas.
- **Marée** : RAM 2025 l. 121, Lorient (port de commerce), 47,7375 N −3,3545 : PHMA 5,85 ; PMVE 5,20 ; PMME 4,10 ; NM 3,16 ; BMME 2,05 ; BMVE 0,90 ; PBMA 0,20 m au-dessus du ZH ; ZH à −2,63 m IGN69 ; voisins Port-Louis (Locmalo) l. 120, Port-Tudy l. 119. Pub 143 p. 32 : HAT 5,7 ; MHWS 5,0 ; LAT 0,2 m. Courants jusqu'à 3,8 nœuds à l'entrée en vives-eaux (p. 31) ; « anomalie magnétique locale » portée sur la carte dans la passe (15 à 20° d'après la Pub 143 p. 33).
- **Sources ouvertes** : au registre et sur place, RAM, Balisage maritime (374 objets à ±5 km), ports du SHOM (postes, quais), épaves et obstructions (159), réglementation (62), OSM Bretagne (Morbihan couvert), HOMONIM Atlantique (100 m), fenêtres LiDAR HD et BD TOPO autour de 49 amers. **Manquent** : LiDAR HD en dalles, RGE ALTI, BD TOPO et BD ORTHO du port, Litto3D, MNT bathymétrique plus fin que 100 m, atlas de courants 2D (Bretagne Sud absent), copernicus_maree (hors grille).

### Vues de la carte
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_lorient_5m` | 8 (5 m/px) | 12 (3 × 4) | 216 560 à 227 500 × 6 747 357 à 6 759 613 | 340 500 à 352 100, 268 500 à 281 500 | 2 320 × 2 600 px | 88,5 % |
| `shom_raster_marine_lorient_1m` | 10 (1 m/px) | 25 | 222 512 à 225 406 × 6 752 072 à 6 758 111 | 346 600 à 349 500, 273 600 à 279 800 | 2 900 × 6 200 px | 61,8 % (boîte rectangulaire autour d'un couloir) |
- 5 m : Coureaux de Groix (zone d'attente), Passe de l'Ouest et Passe du Sud, Les Trois Pierres, Port-Louis, Gâvres, entrée du Scorff et du Blavet. À ce niveau la rade (Port-Louis à Kergroise) n'est servie que par une carte à petite échelle agrandie : le plan (carte 7140, cartouche A) n'apparaît qu'au niveau 10.
- 1 m : entrée entre La Jument et la Citadelle, Kernével, rade de Port-Louis, Pointe de Kéroman, Île Saint-Michel, Pengarne, rade de Pen-Mané, **quai de Kergroise** (capitainerie du port de commerce, marégraphe, silos, appontement pétrolier), avant-port, gare maritime et RoRo, port militaire jusqu'au pont Gueydon (Scorff). Les marges Ouest (Larmor) et Est (Locmiquélic, Blavet) ne sont pas prises à 1 m.
### Contrôle (planches regardées)
- 5 m : raccords sans couture ; recalage : silo (R Lts), château d'eau de Kervaugam, mât de Keradehuen, bouées A4, A6, A7, DZ : croix sur le symbole à 1 pixel, **5 m**. Les feux du Blavet n'ont pas de symbole sur la carte agrandie.
- 1 m : raccords sans couture sur les 25 vues ; recalage sur 12 feux (silos 60 et 74, Île aux Souris, Dir Q.WRG de l'Espérance, J, No 1, No 5, No 7, No 8, Banc du Turc…) : croix au centre de l'étoile ou du pied à 1 pixel près, **1 à 2 m**.
### Lu sur la carte
Silos (60) et (74) R Lts ; château d'eau de Kervaugam (71) R Lts ; mât de Keradehuen (117) R Lts ; Beg-er-Lann (113) ; Tour de la Découverte (62) ; mât (78) R Lts ; église Saint-Louis (62) ; Locmiquélic Tr (50) ; Port-Louis Dir Q.22m18M ; Citadelle Dir Q.WRG.14m7/5M et Oc.G.4s6m ; La Jument Oc.R.4s5m ; Kernével Q.R.10m15M ; Les Trois Pierres Q.RG.11m6M ; Kéroman Fl.RG.4s7m ; Pointe de l'Espérance Dir Q.WRG.8m ; marégraphe de Kergroise ; « anomalie magnétique locale ». Carte du SHOM vue : 7140 (cartouche A) ; échelle non trouvée.
### Reste
- Fait ensuite (21 h 55) : **approches par l'Ouest**, jeu `shom_raster_marine_lorient_groix_10m` (niveau 7, 2 vues, boîte Lambert Manche 332 300 à 347 600, 264 900 à 272 400, 1 530 × 750 px, 82,9 %), Île de Groix (Pen Men Fl(4)W 25 s, Port-Tudy) et Coureaux, jointif au jeu à 5 m. Recalage : Pen Men, môles de Port-Tudy, Pointe de la Croix, feux de la passe : croix sur le symbole à 1 ou 2 pixels, **10 à 20 m**. Première prise écartée : jeton de la page expiré (dalles en échec comptées), page rechargée.
- Vues à 1 m de Larmor, de Locmiquélic et du Blavet jusqu'à Hennebont (hors du port de commerce) : non prises.

## 3. Concarneau — vues faites
### Fiche (zone fine, ETDEL 17/12/2026)
- **Classement** (Pub 143 § 1.22, p. 28 ; WPI 36620) : « grand port de pêche », caboteurs, marina ; navires jusqu'à 105 m et 6,2 m en vives-eaux (5 m en mortes-eaux) ; passe de 50 m sur une barre de 5 m, chenal intérieur dragué à 3 m ; pilotage obligatoire dès 50 m.
- **Feux** (NGA Pub 113, p. 34 et 35, relus par extraction brute du PDF) :
  | N° | Feu | Position | Caractère | Haut. | Portée |
  |---|---|---|---|---|---|
  | 436 | Île aux Moutons | 47°46,5' N 4°01,7' W | Iso.WRG 2 s | 18 | W 15, R 11, G 11 |
  | 442 | La Pie | 47°43,7' N 3°59,8' W | Fl(2)W 6 s | 4 | 3 |
  | 460 / 464 | Cap Coz, môle et prolongement | 47°53,5' N 3°58,3' W / 47°53,6' N 3°58,4' W | Fl(2)WRG 6 s / Fl.G 4 s | 5 / 8 | W 7, R 5, G 5 / 1 |
  | 468 | Le Cochon | 47°51,4' N 3°55,5' W | Fl(3)WRG 12 s | 5 | W 9, R 6, G 6 |
  | 472 / 476 | Alignement de La Croix (avant) / Beuzec (arrière, clocher, 2 490 m au 028°30') | 47°52,1' N 3°55,1' W / 47°53,3' N 3°54,1' W | Q.W / Q.W | 14 / 87 | 13 / 23 |
  | 484 | Passage de Lanriec, côté W | 47°52,3' N 3°54,8' W | Q.WR | 4 | W 9, R 6 |
  | 486 | Port de plaisance | 47°52,3' N 3°54,7' W | Fl(4)R 15 s | 3 | 1 |
  | 488 | La Médée | 47°52,0' N 3°54,8' W | Fl(3)R 12 s | 9 | 4 |
  | 492 | Lanriec | 47°52,0' N 3°54,6' W | Q.G | 13 | 8 |
  | 496 | Baie de Pouldohan | 47°51,0' N 3°53,7' W | Fl.G 4 s | 6 | 8 |
  | 500 / 504 | Trévignon, brise-lames et môle | 47°47,6' N 3°51,3' W / 47°47,7' N 3°51,3' W | Fl(2)WRG 6 s / Fl.G 4 s | 11 / 5 | W 10, R 7, G 7 / 6 |
  Concordent avec la carte servie (La Croix Q.17m, Lanriec Q.G.13m, La Médée Fl(3)R.12s9m4M, Le Cochon Fl(3)WRG.12s, Pouldohan Fl.G.4s6m). Ile de Penfret (n° 444) : voir l'annexe. L'annexe appelait le n° 468 « Concarneau, entrée » : c'est Le Cochon.
- **Amers** (Pub 143 p. 27 et 28) : immeuble-tour à l'Ouest de la rivière ((85) sur la carte) ; château d'eau et cheminée d'usine à 2,5 milles NNE de la Pointe de Cabellou ; clocher de Beuzec (arrière de l'alignement, 87 m) ; Beg Meil (sémaphore) ; Île de Penfret, Île aux Moutons. Lus sur la carte : voir plus bas.
- **Marée** : RAM 2025 l. 103, Concarneau, 47,873333 N −3,906667 : PHMA 5,74 ; PMVE 5,10 ; PMME 4,00 ; NM 3,06 ; BMME 2,00 ; BMVE 0,90 ; PBMA 0,23 m ; ZH à −2,534 m IGN69. Pub 143 p. 28 : HAT 5,7 ; MHWS 5,1 ; LAT 0,3 m.
- **Sources ouvertes** : RAM, Balisage maritime (122 objets à ±5 km), ports, épaves (32), réglementation (24), OSM Bretagne (Finistère couvert), HOMONIM, fenêtres LiDAR HD et BD TOPO autour de 17 amers. **Manquent** : LiDAR HD en dalles, RGE ALTI, BD TOPO et BD ORTHO, Litto3D, bathymétrie fine, courants 2D, copernicus_maree (hors grille).

### Vues de la carte
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_concarneau_2_5m` | 9 (2,5 m/px) | 12 (3 × 4) | 181 030 à 186 500 × 6 770 381 à 6 776 506 | 304 000 à 309 900, 289 600 à 296 100 | 2 360 × 2 600 px | 86,9 % |
| `shom_raster_marine_concarneau_1m` | 10 (1 m/px) | 9 (3 × 3) | 183 312 à 185 500 × 6 774 072 à 6 775 926 | 306 300 à 308 700, 293 400 à 295 500 | 2 400 × 2 100 px | 79,9 % |
- 2,5 m : de la Roche de la Vierge et de la zone de pilotage obligatoire (baie de la Forêt) par Le Cochon, Basse du Chenal, Men Fall et La Médée jusqu'à la Ville Close, l'anse de Kersoz et la baie de Pouldohan ; limite de la carte 7249 visible ; à l'Est, une carte plus petite agrandie (terre seulement). Le niveau 10 n'apporte rien hors du port (même carte agrandie) ; le niveau 9 est la meilleure échelle des approches.
- 1 m : plan du port (La Médée, Lanriec, Ville Close, avant-port, arrière-port, quais Carnot, du Lin et Est, bassin du Moros, anse de Roudouic) ; la colonne Est (3 vues) est à terre.
### Contrôle (planches regardées)
- 2,5 m : raccords sans couture ; recalage sur 8 feux (Lanriec Q.G, Q.WR de la Ville Close, Fl(4)G, La Médée, Lué Vras Q.R, Basse du Chenal Fl.R.4s, Pouldohan Fl.G.4s) : croix sur l'étoile ou le pied à 1 pixel, **2,5 m** ; un feu de jetée (47,87289 N −3,91048) n'est pas porté sur la carte servie à ce niveau (il l'est à 1 m).
- 1 m : raccords sans couture ; recalage sur 8 feux du port : croix au centre de l'étoile à 1 pixel, **1 m** (un feu Fl(4)R : 5 pixels, au pied de l'étoile portée sur la jetée, écart de dessin).
### Lu sur la carte
Immeuble (85) ; (50) au Nord ; La Croix Q.17m ; Lanriec Q.G.13m ; Ville Close Q.WR ; La Médée Fl(3)R.12s9m4M ; Le Cochon Fl(3)WRG.12s ; Men Fall Fl(2)G.6s ; Basse du Chenal Fl.R.4s ; Lué Vras Q.R ; Pouldohan Fl.G.4s6m ; Maison (10) au Cabellou ; pilotage obligatoire, vitesse limitée. Carte du SHOM vue : 7249 ; échelle non trouvée.
### Reste
- Fait ensuite (21 h 55) : **approches**, jeu `shom_raster_marine_concarneau_approches_10m` (niveau 7, 5 vues, boîte Lambert Manche 293 700 à 309 600, 275 400 à 294 500, 1 590 × 1 910 px, 75,8 %) : archipel des Glénan (Saint-Nicolas, Brunec, Le Loch), Île de Penfret, Île aux Moutons, Pointe et Roches de Mousterlin. À ce niveau la carte à plus grande échelle est servie réduite (texte très fin) : bonne pour l'emprise, à relire au niveau 8 si besoin. Recalage sur 6 feux et balises : 1 ou 2 pixels, **10 à 20 m**.
- Rien d'autre pour la collecte des cartes.

## 4. Bénodet — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_benodet_2_5m` | 9 (2,5 m/px) | 8 (2 × 4) | 166 930 à 170 635 × 6 772 181 à 6 778 306 | 289 800 à 294 000, 290 700 à 297 100 | 1 680 × 2 560 px | 83,9 % |
- Anse de Bénodet (zone d'attente « Odet », pilotage obligatoire), Basse de Bénodet, Les Verrès, entrée de l'Odet entre Sainte-Marine et la Pointe du Coq, port jusqu'à l'anse de Penfoul et au pont ; cartouches A et B du plan visibles. Le niveau 9 est un plan ; le niveau 10 n'a pas été sondé ici.
- Contrôle : raccords sans couture ; recalage sur 4 feux (alignement de la Pointe du Coq, feu du Tougoët, Oc(2)WR de Sainte-Marine, Oc(3) de Bénodet) : croix sur l'étoile à 1 pixel, **2,5 m**.
- Niveau 10 sondé : la même carte agrandie, sans gain.
- Reste (décor) : rien ; fiche dans l'annexe, non recoupée sur le PDF.

## 5. Loctudy — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_loctudy_2_5m` | 9 (2,5 m/px) | 6 (2 × 3) | 162 730 à 166 436 × 6 771 581 à 6 776 211 | 285 800 à 289 800, 289 900 à 294 800 | 1 600 × 1 960 px | 86,8 % |
| `shom_raster_marine_loctudy_1m` | 10 (1 m/px) | 4 (2 × 2) | 163 512 à 164 994 × 6 772 322 à 6 773 577 | 286 700 à 288 300, 290 600 à 292 100 | 1 600 × 1 500 px | 76,5 % |
- 1 m (plan servi au niveau 10, sondé après coup) : quai Rémy Le Lay, quai de la Criée, quai du Blaz, port de plaisance, chenal (No 1, No 3, Perdrix), Île-Tudy ; recalage à 1 pixel. 2,5 m : approche par la Pointe de Langoz et Karek Saoz, chenal (No 1, No 3, Le Blaz, Perdrix), port de Loctudy, rivière de Pont-l'Abbé et Île-Tudy.
- Contrôle : raccords sans couture ; recalage sur 8 feux (No 1, No 3, Le Blaz Fl(4)G, Q du port, Karek Croisic, Karek Saoz, Langoz Fl(4)WRG) : croix sur le pied ou l'étoile à 1 pixel, **2,5 m** ; un feu de ponton du port de plaisance n'est pas porté sur la carte servie.
- **Incident** : pendant ces prises, le jeton de la page a expiré (dalles refusées, 403) : 6 vues blanches prises à ce moment ont été écartées ; la page a été rechargée (nouveau jeton de la page elle-même, ni lu ni écrit), et le contrôle de chaque prise compte désormais les dalles en échec (`naturalWidth` nul). Les jeux précédents ont été regardés vue par vue : aucune vue blanche.
- Reste (décor) : rien ; fiche dans l'annexe, non recoupée sur le PDF.

## 6. Port-Tudy (Groix) — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_port_tudy_2_5m` | 9 (2,5 m/px) | 4 (2 × 2) | 214 699 à 218 404 × 6 745 311 à 6 748 448 | 339 200 à 343 200, 266 400 à 269 800 | 1 600 × 1 360 px | 84,4 % |
| `shom_raster_marine_port_tudy_1m` | 10 (1 m/px) | 1 | 216 112 à 216 888 × 6 746 621 à 6 747 279 | 340 700 à 341 600, 267 800 à 268 600 | 900 × 800 px | 68,6 % |
- 2,5 m : de la Pointe Stanverec à la Pointe du Spernec, Speerbrecker, Basse Mélite ; 1 m : plan du port (cartouche A : môles Nord et Nord-Est, avant-port, bassin de l'Est, bassin à flot).
- Contrôle : raccords sans couture ; recalage sur les feux des môles (Fl(2)R 6 s, Fl(2)G 6 s) : 1 pixel à 2,5 m, 1 à 2 m à 1 m. Vue unique à 1 m : les deux coins d'habillage (boutons en haut à gauche, logo en bas à droite) restent vides, hors du port.
- Reste (décor) : rien ; fiche dans l'annexe, non recoupée sur le PDF.

## 7. Le Palais (Belle-Île) — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_le_palais_2_5m` | 9 (2,5 m/px) | 4 (2 × 2) | 234 145 à 237 850 × 6 710 665 à 6 713 802 | 360 500 à 364 500, 232 800 à 236 200 | 1 600 × 1 360 px | 84,5 % |
| `shom_raster_marine_le_palais_1m` | 10 (1 m/px) | 1 | 235 562 à 236 338 × 6 711 921 à 6 712 579 | 362 000 à 362 900, 234 100 à 234 900 | 900 × 800 px | 68,6 % |
- 2,5 m : rade du Palais (mouillages « Navires de charge » et « Navires à passagers »), Pointe de Ramonette, La Citadelle ; 1 m : plan (cartouche B : jetée Bourdelle, avant-port, chenal No 1 et No 4).
- Contrôle : recalage sur le mât (80 m, R Lt), les feux des jetées et les bouées No 1, No 2, No 4 : 1 pixel à 2,5 m ; 1 à 3 m à 1 m (feux de jetée, au pied de l'étoile). Vue unique à 1 m : coins d'habillage vides ; le coin du logo tombe au Sud-Est sur l'eau du chenal d'approche (No 2).
- Reste (décor) : rien ; fiche dans l'annexe, non recoupée sur le PDF.

## 8. Port Maria (Quiberon) — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_port_maria_2_5m` | 9 (2,5 m/px) | 6 (2 × 3) | 236 734 à 240 439 × 6 723 285 à 6 727 222 | 362 400 à 366 400, 245 500 à 249 800 | 1 600 × 1 720 px | 84,1 % |
- Chenal d'accès depuis le Sud (Basse An Tréac'h, Le Four, Le Pouilloux, Les Deux Frères, Basse Plate) jusqu'au port et au phare (Q.WRG 28 m). Deux vues prises au Nord (terre seulement) écartées. Niveau 10 sondé : la carte du niveau 9 agrandie.
- Contrôle : raccords sans couture ; recalage sur 6 feux : croix sur l'étoile à 1 pixel (**2,5 m**) pour le phare, Dir Q.G, Oc(2) et Q.G.5m ; 5 pixels (12 m) pour Fl.R.2,5 s des Deux Frères, non élucidé.
- Reste (décor) : écart de 12 m de Fl.R.2,5 s non élucidé ; fiche dans l'annexe, non recoupée sur le PDF.

## 9. Vannes — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_vannes_2_5m` | 9 (2,5 m/px) | 4 (2 × 2) | 265 960 à 269 662 × 6 740 645 à 6 743 780 | 390 700 à 394 700, 264 500 à 267 900 | 1 600 × 1 360 px | 84,3 % |
- Chenal de la Marle (balises No 2 à No 13) depuis l'Île de Conleau et la Pointe de Bararac'h, pont tournant de Kerino, bassin à flot (« profondeur maintenue 2,2 m »). L'accès par le golfe du Morbihan (Port-Navalo, Grand Chenal) n'est pas pris. Niveau 10 sondé : la carte du niveau 9 agrandie.
- Contrôle : aucun feu du Balisage dans l'emprise couverte ; recalage sur 8 balises latérales (couche `bcnlat`) : croix au pied de la balise, à 1 pixel, **2,5 m**.
- Reste (décor) : accès par le golfe du Morbihan non pris ; fiche dans l'annexe, non recoupée sur le PDF.

## 10. Pornic — vues faites
| Jeu | Niveau | Vues | Emprise Lambert-93 | Boîte Lambert Manche | carte.tif | Couverture |
|---|---|---|---|---|---|---|
| `shom_raster_marine_pornic_2_5m` | 9 (2,5 m/px) | 4 (2 × 2) | 310 636 à 314 338 × 6 678 641 à 6 681 776 | 438 700 à 442 700, 204 900 à 208 300 | 1 600 × 1 360 px | 84,4 % |
| `shom_raster_marine_pornic_1m` | 10 (1 m/px) | 3 | 311 912 à 313 338 × 6 679 971 à 6 681 079 | 440 100 à 441 600, 206 300 à 207 600 | 1 500 × 1 300 px | 64,7 % |
- Au niveau 9 le service ne sert que la carte 7394 à plus petite échelle agrandie (feux des jetées non portés) ; le plan (cartouche A) est au niveau 10 : port de la Noëveillard, chenal du vieux port entre les digues de calibrage, Pointe de Gourmalon.
- Contrôle : 2,5 m, Oc(4)WRG 12 s 22 m et bouée Fl.Y à 1 pixel ; 1 m, 6 feux du port et du chenal à 1 pixel, **1 m**.
- Reste (décor) : rien ; fiche dans l'annexe, non recoupée sur le PDF.

## 11. Hennebont — hors de la collecte (ETDEL, 17/12/2026)
- 4 vues prises au niveau 9 autour du site RAM (47,8 N −3,2833, RAM.csv l. 122) : carte à petite échelle très agrandie (traits flous, aucune sonde ni quai) ; vues **non rangées**. Le niveau 10, sondé ensuite, sert une carte plus fine autour du site (courbes, « Gare ») : le plan du Blavet à Hennebont existe sans doute à ce niveau ; **vues non prises** (reste).

## Annexe : fiches de collecte (relevé de la Pub 143, de la Pub 113, du RAM et des jeux SHOM, 17/12/2026)
Relevé par un sous-agent, lecture seule des sources ; **non recoupé valeur par valeur** ici. Écart déjà vu : à Lorient, la carte à 1 m porte Oc.G.4s6m (Citadelle) et Oc.R.4s5m (La Jument), que les lignes 580 à 592 du tableau ne rendent pas telles quelles (extraction à deux colonnes) ; les tableaux de postes de la Pub 143 (p. 29, 45 et 46) et de feux de la Pub 113 (p. 36, 37, 40, 41) sont à relire sur le PDF. La table de couverture (§ 3 de l'annexe) date d'avant les vues de ce soir : les cartes raster de la Loire et de Lorient sont désormais au registre, et `copernicus_maree` est établi hors du secteur (voir plus haut).

Limite Nord : Pointe du Raz (48°02' N). Limite Sud : 47°00' N. Rien en amont de Donges.
### Conventions de citation

- **Pub 143** = NGA Pub. 143, Sailing Directions (Enroute) West Coast of Europe and Northwest Africa, `msi_nga\Pub143bk.pdf`. Citée « Pub143 p.N » = page PDF N (comptée aux sauts de page de l'extraction ; le numéro imprimé « Sector » vaut p.N + 90 au secteur 1 et p.N + 190 au secteur 2). Paragraphe = n° imprimé (ex. § 2.7).
- **Pub 113** = NGA Pub. 113 List of Lights, `msi_nga\NGA_LoL_Pub113.pdf` (extraction `NGA_LoL_Pub113.txt`). Citée « Pub113 p.N » = page PDF N ; « n° » = numéro d'ordre de la liste, « D » = numéro de la liste britannique donné par la Pub 113. Hauteur et portée : hauteur au-dessus du niveau moyen de la mer en mètres (la Pub 113 donne aussi les pieds), portée nominale en milles. Les noms d'entrées sur deux lignes sont parfois décalés par l'extraction à deux colonnes ; les entrées marquées « (nom à vérifier) » sont dans ce cas (voir le PDF).
- **RAM** = SHOM, Références Altimétriques Maritimes, édition juillet 2025, `shom_ram\extrait\RAM_PACK\CSV\RAM.csv` (« RAM.csv L.N » = ligne N du fichier, en-tête = ligne 1). Colonnes : ET = établissement (heure décimale) ; PHMA, PMVE, PMME, NM, BMME, BMVE, PBMA = niveaux en m au-dessus du ZH ; ZH/IGN69 = cote du ZH dans le système IGN69 (négative : ZH sous le zéro IGN69) ; ZH/Elli = colonne ZH_Elli (cote du repère fondamental par rapport au ZH, d'après `Descriptif...RAM.pdf`, vide pour beaucoup de sites). Source du sens des colonnes : `DescriptifDeContenuDeProduitExterne_RAM.pdf` p.4-5.
- **Comptages SHOM ±5 km** : script pur Python (lecture des .shp/.dbf, pas de geopandas/fiona/pyogrio dans le venv ; shapely et pyproj seuls). Un objet est compté si sa boîte englobante coupe le carré de ±5 km autour du point de référence : pour les lignes et polygones, c'est un majorant. Jeux : `shom_balisage` (révision du 17/06/2026), `shom_ports` (données du 16/06/2021), `shom_epaves` (révision du 17/02/2026), `shom_reglementation` (2021). Détail par couche dans `compte.json` (brouillon, même dossier de travail).
- **Fenêtres amers** : comptage des fenêtres de `ign_lidar_hd_amers` (MNT + MNS à 0,5 m autour d'amers) et `ign_bdtopo_amers` (bâtiments, constructions, réservoirs) dont le centre est à moins de 5 km, d'après les `index.json` de chaque jeu.

### 1. Liste classée des ports de commerce du secteur (Pub 143)

Classement par navire maximal admis, puis trafic. Les trois ports de la Loire partagent le même chenal d'accès (350 m / 16,1 m, Pub143 p.42, § 2.6) ; ils sont classés entre eux par navire maximal à quai.

| Rang | Port | n° WPI | § et page PDF Pub 143 | Navire maximal admis | Trafic décrit | Pilotage |
|---|---|---|---|---|---|---|
| 1 | **Donges** (47°18' N, 2°04' W) | 36860 | § 2.9 p.47 ; tableau p.46 | Chenal jusqu'à Donges : 350 m LOA et 16,1 m de tirant d'eau (§ 2.6 p.42). Six postes, pétroliers pleine charge jusqu'à 120 000 tpl et partiellement chargés jusqu'à 300 000 tpl ; en général jusqu'à 350 m à quai ; poste le plus grand du tableau : 336 m LOA, 60 m de bau, profondeur 15,6 m (p.46) ; chenal dragué à 7,9 m minimum (§ 2.9) | Port pétrolier et GPL, raffinerie (pétrole brut, produits sales et propres, GPL, carburéacteur) | Obligatoire (voir Saint-Nazaire) |
| 2 | **Montoir** (47°18' N, 2°08' W) | 36855 | § 2.8 p.46 ; tableaux p.45-46 | Chenal dragué à 12,8 m ; navires à fort tirant d'eau à quai seulement aux vives-eaux (§ 2.8). Terminal méthanier : 345 m LOA, profondeur 13,1 m, capacité gaz 265 000 m³ (le bau est imprimé « 12,5 m » : valeur suspecte, voir plus bas) ; charbon 280 m ; TGO 267-293 m ; TMDC1 264 m (p.45-46) | Terminal méthanier (GNL), conteneurs et marchandises diverses (TMDC, TGO), ro-ro et fret ferroviaire (Montoir Logistics), charbon, produits forestiers, engrais, vrac, céréales, aliments du bétail, ciment, vrac liquide (MLQ) | Obligatoire (voir Saint-Nazaire) |
| 3 | **Saint-Nazaire** (47°16' N, 2°12' W) | 36850 | § 2.7 p.44 ; tableaux p.45-46 | Chenal : 350 m / 16,1 m (§ 2.6). Bassins à flot : jusqu'à 180 m LOA, 28,5 m de bau, 8,5 m de tirant d'eau ; écluse 211 × 30 m (utile 206 × 28 m) ; bassin de Saint-Nazaire et bassin de Penhoët profondeur 8,7 m ; forme Joubert 350 × 50 m, jusqu'à 240 000 tpl (p.44) | Pêche, marchandises générales, pétroliers, vrac, frigorifiques, ro-ro (p.44) ; chantiers navals ; terminal DCNS (navires militaires, 89 m) ; terminal croisière n° 1 fermé en 2025 (p.45) | Obligatoire au-delà de 75 m ; au-delà de 500 tonneaux de jauge nette chargés de produits pétroliers, de gaz ou de marchandises dangereuses ; ETA par Saint-Nazaire (FFO) 18 h avant ; pilote VHF 12 ; bateau-pilote « La Couronnée » vers 47°07,4' N 2°21,1' W (p.43-44, § 2.6) |
| 4 | **Lorient** (47°44' N, 3°22' W) | 36680 | § 1.26 p.31-33 ; tableau p.29 | « Généralement » jusqu'à 250 m de long et 12,8 m de tirant d'eau (p.32) ; le tableau donne des maxima de 243 m et 288 m (poste des granulats : 288 m, 10,0 m, bau 45,0 m, attribution des lignes à vérifier, voir fiche) ; passe de l'Ouest 8,5 m de sonde minimale | Ferries rapides, ferries et ro-ro/lo-lo (Kergroise, Port-Tudy, quai du Rohu), croisière, vrac (granulats, aliments du bétail, produits sidérurgiques), colis lourds, frigorifiques, pêche (port de pêche de Keroman), produits liquides ; arsenal et base de sous-marins (zone militaire interdite) | Obligatoire à partir de 60 m, à partir de 40 m en amont du Rohu, et tout navire d'hydrocarbures ou marchandises dangereuses ; pilotes VHF 12 ; ETA par Brest-Le Conquet (FFU) 18 h avant (p.33) |
| 5 | **Concarneau** (47°52' N, 3°55' W) | 36620 | § 1.22 p.28 | Navires jusqu'à 105 m de long, 6,2 m de tirant d'eau aux vives-eaux (5 m aux mortes-eaux) (p.28) | « Grand port de pêche », port intérieur pour pêche et caboteurs, marina (p.28) | Obligatoire à partir de 50 m, hydrocarbures/gaz/marchandises dangereuses, plus de 6 000 UMS (p.28) |
| 6 | **Bénodet** (47°52' N, 4°07' W) | non cité | § 1.20 p.27-28 | Quai petit et à sec, bouées : caboteurs jusqu'à 3 000 tpl ; chenal et alignements de 4 m (p.28) | Plaisance, petit trafic côtier | Obligatoire à partir de 50 m ; pilote de Concarneau ; ETA 18 h ; embarquement 47°43,1' N 3°48,0' W (plus de 6 000 t) ou 47°50,6' N 4°06,0' W (moins de 6 000 t) (p.28) |
| 7 | **Loctudy** (47°50' N, 4°10' W) | non cité | § 1.20 p.27 | Tirant d'eau jusqu'à 5 m aux vives-eaux, 3,8 m aux mortes-eaux ; 2 à 4 m à quai (p.27) | Pêche et plaisance | Pilotes de Concarneau (p.27) |
| 8 | **Port-Tudy (Ile de Groix)** (47°39' N, 3°27' W) | non cité | § 1.25 p.30 | Profondeur de 2 à 3 m (p.30) | Ferries, plaisance, pêche | Non trouvé (non décrit pour ce port) |
| 9 | **Le Palais (Belle-Ile)** (47°21' N, 3°09' W) | non cité | § 1.31 p.35 | 2 m dans le port, 2,9 m dans le chenal d'entrée, avant-port de 40 m d'ouverture (p.35) | Pêche, ferries, plaisance | Non trouvé |
| 10 | **Port Maria (Quiberon)** (47°29' N, 3°08' W) | non cité | § 1.30 p.34 | Partie sud jusqu'à 3 m ; partie nord à sec (p.34) | Pêche et ferries | Non trouvé |
| 11 | **Vannes** (47°39' N, 2°45' W) | non cité | § 1.37 p.38 | 700 tpl, 65 m, 4 m à pleine mer (p.38) | Ferries et petits caboteurs | Non trouvé |
| 12 | **Hennebont** (sur le Blavet, en amont de Lorient) | non cité | § 1.26 p.32 | Caboteurs jusqu'à 80 m, 4 m aux vives-eaux de pleine mer, 3 m aux mortes-eaux | Caboteurs | Pilotage Lorient (40 m ou plus en amont du Rohu) |
| 13 | **Pornic** (47°07' N, 2°06' W) | non cité | § 2.14 p.48 | 50 m de long ; 3,4 m (vives-eaux de pleine mer), 2,1 m (mortes-eaux) (p.48) | Petits ferries, plaisance, pêche | Non trouvé |

Remarques sur le classement :
- Ordre 1 à 3 : à navire maximal comparable (350 m / 16,1 m de chenal), Donges l'emporte par le port en lourd admis (300 000 tpl lège-charge partielle) ; Montoir par la longueur à quai (345 m méthanier) et par la variété du trafic ; Saint-Nazaire par ses bassins à flot de 180 m mais sa forme Joubert de 240 000 tpl. Le classement entre ces trois rangs relève d'un choix à confirmer par ETDEL.
- Du rang 5 au rang 13, ce sont surtout des ports de pêche et de plaisance avec un trafic de caboteurs ou de ferries ; seuls les rangs 1 à 4 sont des ports de commerce au sens fort.

#### Lieux de pêche ou de plaisance seulement (hors liste)

Audierne (1 m de fond, Pub143 p.26 § 1.16 ; RAM « Audierne (Quai Pelletan) » L.105), Porz Poulhan, Saint-Guénolé (2 à 3 m, p.26 § 1.17), Le Guilvinec (2,5 à 5 m, pêche, p.26 § 1.18), Lesconil (à sec, p.27), Ile de Penfret et Iles de Glénan (voile, p.26-27), Port-Manech, Brigneau, Merrien, Doëlan (à sec, p.29-30), Locmaria (Groix), Sauzon (Belle-Ile), Etel (barre de 0,3 m, tirant d'eau 4 m, p.34 § 1.28), Port-Haliguen (1,4 à 3,4 m, p.37), La Trinité-sur-Mer (jusqu'à 50 m, 3 m, p.37 § 1.36), Port Navalo, Crouesty, Piriac, Le Croisic et La Turballe (p.39), Le Pouliguen et Pornichet (marina, p.41 § 2.1), L'Herbaudière et Noirmoutier-en-l'Ile (p.48, à la limite Sud de 47°00' N). Port-Joinville (Ile d'Yeu, 46°48' N, p.49) et Les Sables d'Olonne sont au Sud de la limite : hors secteur.

#### Terminal pétrolier ou militaire éventuel

- **Piriac Tanker Terminal** (47°21' N, 2°34' W) : poste de mouillage multipoint au bout d'un pipeline sous-marin de 1,2 mille SW de Pointe du Castelli ; tankers militaires jusqu'à 40 000 tpl ; pipeline « signalé hors service (1996) » ; pilote de Saint-Nazaire sur rendez-vous ; chenal d'accès obligatoire NW de Plateau du Four (Pub143 p.39, § 1.41). Non classé dans la liste (usage militaire, hors service déclaré).
- **Lorient, Port Militaire** : arsenal et base navale au Nord de la rade, zone interdite ; ancienne base de sous-marins de Keroman (service de voiliers de course) ; navires de guerre de plus de 130 m soumis à autorisation de nuit (Pub143 p.31-33, § 1.26).
- **Saint-Nazaire, terminal DCNS** : poste aval 75 m, 89 m LOA, navires militaires (Pub143 p.45).
- **Ile Longue** (base de sous-marins, Rade de Brest) est au Nord du raz de Sein : hors secteur.
- **Douarnenez** (48°06' N, 4°20' W) : petit port de pêche au Nord du raz (secteur voisin) ; fonds jusqu'à 5 m ; pilotage obligatoire à partir de 50 m ou de plus de 6 000 UMS (Pub143 p.23, § 1.12) ; hors liste, mentionné seulement.

### 2. Positions de référence pour calcul ultérieur (site RAM)

| Port | Site RAM | Latitude (° décimaux N) | Longitude (° décimaux) | Ligne RAM.csv |
|---|---|---|---|---|
| Saint-Nazaire | Saint-Nazaire | 47,266944 | -2,201667 | L.144 |
| Lorient | Lorient (Port de commerce) | 47,7375 | -3,3545 | L.121 |

Les autres sites RAM les plus proches sont donnés dans chaque fiche.

### Fiche : Donges (rang 1)

- **WPI** 36860 (Pub143 p.47, § 2.9). **Position Pub 143** 47°18' N, 2°04' W.
- **Navire maximal** : chenal 350 m / 16,1 m ; pétroliers 120 000 tpl pleine charge, 300 000 tpl partiellement chargés ; en général 350 m à quai (Pub143 p.47 § 2.9 ; p.42 § 2.6). Postes du « Donges Oil Terminal » (Pub143 p.46, tableau « Saint Nazaire--Berth Information », lignes de sortie d'extraction en bas de tableau) : profondeur/LOA/bau imprimés 7,1 m 144 m 23,0 m (GPL et produits) ; 9,0 m 205 m 32,2 m (propres et GPL) ; 11,6 m 249 m 44,0 m (brut, propres, sales) ; 15,1 m 279 m 50,0 m (sales et brut) ; 15,6 m 336 m 60,0 m (sales et brut) ; un poste 95 m / 17,0 m de bau (GNL, sales, propres) ; SFDM Donges : 8,3 m 188 m 32,2 m (propres, bruts, carburéacteur). L'attribution des lignes aux noms de postes dépend de la mise en page du tableau (voir Pub143 p.46).
- **Marée** (Pub143 p.47, tableau « Tidal Ranges for Donges », hauteurs au-dessus du zéro de la carte) : HAT 6,6 m, MHWS 5,9 m, MHWN 4,7 m, MSL 3,58 m, MLWN 2,1 m, MLWS 0,6 m, LAT -0,1 m.
- **Amers** (Pub143) : grande raffinerie devant le port (p.47, § 2.9) ; pont suspendu à 54 m de tirant d'air juste en amont de Saint-Nazaire (p.43 ; 55 m dans la mise en garde p.44 : les deux valeurs figurent dans le texte) ; lignes électriques à 47 m minimum (p.44).
- **Feux** (Pub113 p.41, entrées du Nord de la rade de Donges ; attribution par lecture de mise en page, à vérifier) :

| n° (D) | Nom | Position | Caractère | Haut. (m) | Portée (M) | Réf. |
|---|---|---|---|---|---|---|
| 996 (D 1131) | Le Village n° 1 | 47°17,9' N 2°08,7' W | Q.R | 7 | 8 | Pub113 p.41 |
| 1008 (D 1137) | (nom à vérifier : jetée de Donges) | 47°18,4' N 2°05,5' W | Fl.R 4 s | 10 | 9 | Pub113 p.41 |
| 1015 (D 1138) | Duc d'Albe SW | 47°18,1' N 2°05,0' W | Fl(2)G 6 s | 7 | 2 | Pub113 p.41 |
| 1016 (D 1139) | Duc d'Albe NE | 47°18,1' N 2°04,8' W | Fl(2)G 6 s | 7 | 2 | Pub113 p.41 |
| 1024 (D 1140) | Tête de jetée (nom à vérifier) | 47°18,3' N 2°04,2' W | Fl(2)R 6 s | 9 | 9 | Pub113 p.41 |

  Alignements : non trouvé pour Donges seul ; alignements de la rade de Saint-Nazaire dans la fiche suivante.
- **Port de marée RAM le plus proche** : Montoir de Bretagne (47,305556 N, -2,108361 ; à environ 3 km), RAM.csv L.149 : ET 3,71 ; PHMA 6,82 ; PMVE 6,1 ; PMME 4,8 ; NM 3,69 ; BMME 2,25 ; BMVE 0,75 ; PBMA -0,08 ; ZH/IGN69 -3,159 m (date des constantes 2018). Pas de site « Donges » dans le RAM (non trouvé).
- **Comptage SHOM ±5 km** (autour de 47,30 N, -2,0667 W) : balisage 86 (dont 20 feux), ports 19 (11 postes, 6 grues), épaves et obstructions 9, réglementation 5.
- **Jeux du registre qui couvrent** : voir tableau de couverture (fin de document). Fenêtres amers à 5 km : 18 (LiDAR HD) et 18 (BD TOPO).

### Fiche : Montoir (rang 2)

- **WPI** 36855 (Pub143 p.46, § 2.8). **Position Pub 143** 47°18' N, 2°08' W.
- **Navire maximal** : chenal à 12,8 m (§ 2.8). Tableau Pub143 p.45-46 : terminal méthanier 345 m LOA, 13,1 m de profondeur, capacité 265 000 m³ (deux postes, bau imprimé 12,5 m : valeur suspecte pour un méthanier de 345 m, à vérifier sur le PDF) ; Montoir Logistics Terminal : Ro-Ro 2 aval 195 m / 27,0 m de bau / 9,0 m (ro-ro/lo-lo et conteneurs), Ro-Ro 2 amont 180 m / 26,5 m (ro-ro passagers, véhicules, fret ferroviaire), Ro-Ro 3 195 m / 28,0 m (fret ro-ro) ; TMDC1 264 m / 36,5 m ; TGO 2-4 267-293 m / 32,2-37,3 m ; terminal charbonnier 280 m / 45,0 m ; terminal produits forestiers aval 189-196 m / 10,0 m ; amont 147-181 m / 7,6 m ; Quai Penhoët 331 m / 43,0 m ; MLQ (acides, ammoniac, mélasse, huiles végétales) 188 m / 11,1 m ; terminal multivrac 229-235 m / 12,6-13,5 m ; terminal céréalier 199 m / 6,4-11,1 m.
- **Trafic** : marchandises diverses et conteneurs, ro-ro, GNL, vrac sec et liquide (Pub143 p.45-46).
- **Pilotage et trafic** : voir Saint-Nazaire (Pub143 p.46, § 2.8).
- **Amers** : voir Saint-Nazaire et Donges ; raffinerie de Donges 3 milles en amont.
- **Feux** : pas d'entrée Pub 113 propre ; voir Donges (996 Le Village n° 1 devant le poste « Arceau », Pub113 p.41).
- **Port de marée RAM** : Montoir de Bretagne, RAM.csv L.149 (valeurs ci-dessus) ; autre site proche : Saint-Nazaire L.144.
- **Comptage SHOM ±5 km** (47,3056 N, -2,1084 W) : balisage 104 (22 feux), ports 27, épaves 9, réglementation 4. **Fenêtres amers** à 5 km : 19 + 19.

### Fiche : Saint-Nazaire (rang 3)

- **WPI** 36850 (Pub143 p.44, § 2.7). Position 47°16' N, 2°12' W.
- **Estuaire** (Pub143 p.41-44, § 2.1 à 2.6) : chenal du Sud (accès principal), passe des Charpentiers 300 m de large, 4 milles, 13,2 m de profondeur entretenue (p.42) ; chenal de Bonne-Anse 13,2 m puis 12,4 m (p.42) ; chenal du Nord réservé aux petits navires avec connaissance locale, sondes minimales 4,2 à 6,6 m (p.42). Bouée SN1 (47°00' N 2°40' W) à 13 milles WSW d'Ile du Pilier, avec racon (p.43). Chenal d'accès obligatoire dans le chenal du Sud, zone d'attente 6 milles à l'Ouest de Pointe de Saint-Gildas ; VTS « Loire Ports Control » VHF 14 (rapport 48 h avant), Chemoulin Signal Station « Vigie Chemoulin » VHF 16 pour les navires de produits dangereux ; mouillages d'attente 11 à 13 m à l'Est de Plateau de la Lambarde et 19 à 28 m dans la zone d'attente (p.43-44). Courants jusqu'à 4 n aux vives-eaux devant Saint-Nazaire (p.42). Marée : montée d'environ 5,3 m aux vives-eaux et 3,9 m aux mortes-eaux à l'entrée du fleuve (p.42).
- **Marée** (Pub143 p.44, tableau « Tidal Ranges for Saint Nazaire ») : HAT 6,5 ; MHWS 5,8 ; MHWN 4,6 ; MSL 3,57 ; MLWN 2,2 ; MLWS 0,8 ; LAT 0,0 m.
- **Port** : ancien port d'attache de sous-marins allemands ; avant-port à marée (entrée de 124 m, dragué à 4,6 m), puis écluse 211 × 30 m (utile 206 × 28 m) vers le bassin de Saint-Nazaire (1 744 m de quai, 8,7 m) et le bassin de Penhoët (2 262 m de quai, 8,7 m, entrée de 34 m sous un pont basculant) ; petite écluse 53 × 13 m pour plaisance ; navires jusqu'à 180 m, 28,5 m de bau, 8,5 m de tirant d'eau dans les bassins ; forme Joubert 350 × 50 m, seuil 8 m (BM de VE) à 13,5 m (PM de VE), jusqu'à 240 000 tpl (Pub143 p.44). Quai de 210 m à l'intérieur de la jetée Est (4,5 m). Mouillage : Grande Rade 11 à 14,6 m, sable et vase ; Petite Rade 7 à 9 m (p.46). Entrée du bassin extérieur : courants traversiers ; meilleure heure d'entrée à l'étale de pleine mer ou de basse mer (p.46).
- **Postes** (Pub143 p.45-46) : voir tableaux ; DCNS Terminal, Montoir Logistics, terminaux Nantes-Saint-Nazaire (céréalier, fruitier, colis lourds, Penhoët, Prise d'Eau), terminal charbonnier, terminal croisière n° 1 (fermé 2025), TMDC, TGO.
- **Amers** (Pub143 p.41-44) : station de garde-côtes de Pointe de Chemoulin ; mât de télévision de 80 m à 2 milles NE de la pointe ; château d'eau de 44 m ; Le Grand Charpentier (tour de 27 m avec plateforme d'hélicoptère) ; feu de Pointe de l'Aigillon (tour de 19 m) ; Tour du Commerce (tour blanche) ; ancien feu dans les arbres ; pont suspendu au-dessus de Saint-Nazaire (tirant d'air 54 m, 55 m dans la mise en garde) ; bases sous-marines (« toujours bien visibles ») ; église de Batz-sur-Mer et château d'eau de Kermoisan ; Ile du Pilier (tour pyramidale grise de 34 m) ; Plateau de la Banche (tour noire et blanche de 30 m) ; Pointe de Saint-Gildas (tour à ossature de 17 m).
- **Feux principaux et alignements** (Pub113 p.40-41 ; AIS = numéro MMSI de balise indiqué par la Pub 113) :

| n° (D) | Nom | Position | Caractère | Haut. (m) | Portée (M) | Réf. |
|---|---|---|---|---|---|---|
| 924 (D 1152) | Ile du Pilier | 47°02,6' N 2°21,6' W | Fl(3)W 20 s | 33 | 29 | Pub113 p.40 |
| 928 | Bouée SN1 (eaux saines) | 47°00,1' N 2°39,8' W | L.Fl.W 10 s, racon Z | 7 | 4 | Pub113 p.40 (AIS 992271002) |
| 896 (D 1096) | La Banche | 47°10,6' N 2°28,1' W | Fl(2)WR 6 s | 22 | W 15, R 11 | Pub113 p.40 (AIS 992271020) |
| 912 (D 1150) | Pointe de Saint-Gildas | 47°08,0' N 2°14,8' W | Q.WRG | 20 | W 14, R 10, G 10 | Pub113 p.40 (AIS 992271017) |
| 944 (D 1104) | Le Grand Charpentier | 47°12,8' N 2°19,1' W | Q.WRG | 22 | W 14, R 10, G 10 | Pub113 p.40 (AIS 992271026) |
| 946 | Bouée lumineuse La Couronnée | 47°07,6' N 2°20,1' W | Fl(2)G 6 s | 7 | 2 | Pub113 p.40 (AIS 992271001) |
| 948 / 952 (D 1106 et 1106.1) | Alignement Portce, antérieur / postérieur à 1 350 m, 025°30' | 47°14,6' N 2°15,4' W / 47°15,2' N 2°15,0' W | Q.W / Q.W | 6 / 36 | 22 / 24 | Pub113 p.40 (AIS 992271021, 992271023) |
| 956 (D 1114) | Pointe d'Aiguillon | 47°14,5' N 2°15,8' W | Oc(3)WR 12 s | 27 | W 13, R 10 | Pub113 p.40 (AIS 992271018) |
| 960 (D 1104.4) | Le Pointeau, tête de digue Sud | 47°14,0' N 2°11,0' W | Fl.WG 4 s | 4 | W 10, G 7 | Pub113 p.40 |
| 962 (D 1104.2) | Pointe de Mindin | 47°16,2' N 2°10,2' W | Fl.G 2,5 s | 6 | 3 | Pub113 p.40 |
| 964 (D 1116) | Jetée de Villès-Martin (tête) | 47°15,3' N 2°13,7' W | Fl(2)W 6 s | 10 | 10 | Pub113 p.41 |
| 968 (D 1118) | Les Morées, NE du banc | 47°15,0' N 2°13,0' W | Fl(3)WR 12 s | 12 | W 6, R 4 | Pub113 p.41 |
| 972 (D 1122) | Jetée Ouest du port (tête) | 47°16,0' N 2°12,2' W | Oc(4)R 12 s | 11 | 8 | Pub113 p.41 |
| 976 (D 1124) | Jetée Est du port | 47°16,0' N 2°12,1' W | Oc(4)G 12 s | 11 | 11 | Pub113 p.41 |
| 980 (D 1126) | Vieux môle (tête) | 47°16,3' N 2°11,8' W | Q(3)W 10 s | 18 | 11 | Pub113 p.41 |
| 984 (D 1128) | Entrée de l'ancien bassin | 47°16,5' N 2°11,9' W | Fl(3)R 12 s | 9 | 9 | Pub113 p.41 |
| 985 / 985.1 (D 1128.7 et 1128.8) | Alignement du bassin de Penhoët, antérieur / postérieur à 160 m, 344° | 47°17,1' N 2°12,0' W / 2°12,1' W | F.R (occasionnel) | 20 | 17 | Pub113 p.41 |
| 988 (D 1130) | Pont (milieu du chenal) | 47°17,1' N 2°10,2' W | Iso.W 4 s | 55 | non lu | Pub113 p.41 |

  Alignements d'entrée de la Loire : alignement Portce (948/952, 025°30') sur la passe des Charpentiers (le texte Pub143 p.43 cite « un alignement lumineux » dans la passe, sans nom). Les feux du Pouliguen (884) et de Pornichet (892 Iso.WRG 4 s, 11 m, Pub113 p.40) sont des feux de port de plaisance au Nord.
- **Port de marée RAM le plus proche** : Saint-Nazaire, RAM.csv L.144 : 47,266944 N, -2,201667 ; ET 3,59 ; année des constantes 2018 ; PHMA 6,6 ; PMVE 5,9 ; PMME 4,7 ; NM 3,61 ; BMME 2,25 ; BMVE 0,85 ; PBMA 0,06 ; repère fondamental O.KS - 69 (IGN, 2018) ; ZH/IGN69 = -3,16 m ; cote ellipsoïdale du ZH 44,634 m (colonne ZH_Elli). Sites voisins dans le RAM : Pointe de Saint-Gildas L.153, Le Grand Charpentier L.148, Pornichet L.147, Montoir L.149.
- **Comptage SHOM ±5 km** (47,2669 N, -2,2017 W) : balisage 193 (dont 61 feux, 20 bouées latérales, 20 balises latérales), ports 11, épaves et obstructions 26 (21 épaves), réglementation 11. **Fenêtres amers** 5 km : 22 + 22.

### Fiche : Lorient (rang 4)

- **WPI** 36680 (Pub143 p.31, § 1.26). Position Pub 143 47°44' N, 3°22' W.
- **Accès** (Pub143 p.32, § 1.26) : par Coureau de Groix (par l'Est de Ile de Groix) ; entrée entre Pointe du Talut et Pointe de Gavres (3,8 milles) encombrée de récifs ; passe de l'Ouest (principale, 8,5 m minimum) ; passe du Sud (3,6 m, pêche et petits caboteurs) ; navires jusqu'à 250 m et 12,8 m selon marée et houle ; Hennebont accessible aux caboteurs de 80 m (4 m à pleine mer de VE). Courants jusqu'à 3,8 n à l'entrée aux vives-eaux (p.31). Visibilité inférieure à 700 m : navires de 100 m environ déconseillés dans le chenal (p.34). Dérive magnétique locale 15 à 20° dans le haut du chenal (p.33). Vitesse maximale 13 n sous la Citadelle de Port-Louis, 10 n au-dessus (p.33). Navires à plus de 500 m³ d'hydrocarbures : entrée de 2 h avant à 1 h après la pleine mer, vent < 33 n, visibilité > 700 m (p.33). Réduction de tirant d'eau de 0,5 à 1,5 m en cas de houle (p.33).
- **Marée** (Pub143 p.32, tableau « Tidal Ranges for Lorient ») : HAT 5,7 ; MHWS 5,0 ; MHWN 3,9 ; MSL 3,09 ; MLWN 2,0 ; MLWS 0,8 ; LAT 0,2 m.
- **Postes** (tableau « Lorient--Berth Information », Pub143 p.29 ; la mise en page à deux colonnes de l'extraction mêle les lignes, l'attribution des chiffres aux postes est à vérifier sur le PDF) : longueurs de quai 450, 233, 255, 280, 166 m (port de pêche : quai Central E, quai Central W, bassin S, bassin E, bassin W) ; Kergroise Quay : postes Sud, Milieu, Nord de 217 m (maxima 225-229 m, 12,0 m, bau 32,2-38,0 m) ; terminal des granulats (288 m, 10,0 m, bau 45,0 m) ; terminal de ferries de Lorient (42 m), de Port-Tudy (40 m), terminal du Rohu (102 m) ; poste liquide Kergroise (225 m, 9,4 m, 32,2 m). Maximum LOA du port de pêche : 243 m, bau 42,0 m. Remarques : ferries rapides, ro-ro/lo-lo, colis lourds, pêche, vrac, croisière, frigorifiques.
- **Amers** (Pub143 p.31-34) : maison et église de Larmor-Plage (1,5 mille NW de Pointe de Gavres) ; flèche de l'église de Port-Louis et Citadelle de Port-Louis (station de signaux sur le contrefort NW) ; Ile Saint-Michel ; grand silo juste au Nord du poste pétrolier ; tour d'observation « qui ressemble à un phare » à 0,5 mille au Nord du quai commercial ; base de sous-marins de Keroman (très visible) ; feu de Trois Pierres (tour de 18 m) ; Pointe de Gavres (bâtiments dans les bois) ; clocher de Plouhinec et deux mâts radio de 106 m (p.34) ; Pen Men (tour carrée blanche à sommet noir, 28 m) ; station de signaux et mât radio de Pointe Beg Melen ; château d'eau de Groix (0,7 mille au Nord de Pointe de l'Enfer) ; fort de Pointe de la Croix.
- **Feux principaux et alignements** (Pub113 p.36-37 ; attribution des noms et des positions par lecture de mise en page, à vérifier sur les entrées 556 à 632) :

| n° (D) | Nom | Position | Caractère | Haut. (m) | Portée (M) | Réf. |
|---|---|---|---|---|---|---|
| 532 | Ile de Groix (Pen Men d'après Pub143 p.30) | 47°38,8' N 3°30,6' W | Fl(4)W 25 s | 60 | 29 | Pub113 p.35 |
| 536 / 540 | Port-Tudy, môle Est / môle Nord (têtes) | 47°38,7' N 3°26,8' W / 3°26,7' W | Fl(2)R 6 s / Fl(2)G 6 s | 11 / 12 | 7 / 7 | Pub113 p.36 |
| 544 | Pointe de la Croix | 47°38,1' N 3°25,0' W | Oc.WR 4 s | 16 | W 12, R 9 | Pub113 p.36 |
| 548 | Pointe des Chats | 47°37,2' N 3°25,3' W | Fl.R 5 s | 16 | 13 | Pub113 p.36 |
| 556 (D 0974) | Les Trois Pierres (nom à vérifier) | 47°41,5' N 3°22,5' W | Q.RG | 11 | 6 | Pub113 p.36 |
| 560 (D 0975) | Ile aux Souris (nom à vérifier) | 47°42,2' N 3°21,5' W | Q.WG | 6 | W 3, G 2 | Pub113 p.36 |
| 565 / 565.1 (D 0971, 0971.1) | Alignement des Soeurs, antérieur / postérieur à Port-Louis à 740 m, 057° | 47°42,1' N 3°21,8' W / 47°42,3' N 3°21,3' W | Q.W / Q.W | 11 / 22 | 13 / 18 | Pub113 p.36 |
| 576 / (D 0978) | Alignement de la passe de la Citadelle, antérieur / postérieur à 306 m, 016°30' | 47°43,5' N 3°21,6' W / 47°43,5' N 3°21,1' W | Q.G / Q.G | 8 / 14 | 13 / 13 | Pub113 p.36 |
| 580 / 582 / 584 | Sainte-Catherine / Port-Louis jetée NE / feu rouge | 47°42,7' N 3°21,4' W / 47°42,6' N 3°21,9' W / 3°22,1' W | Fl.G 2,5 s / Oc.G 4 s / Oc.R 4 s | 5 / 7 / non lu | 2 / 4 / non lu | Pub113 p.36 |
| 588 | Citadelle de Port-Louis, côté E du chenal | 47°42,8' N 3°22,0' W | Fl.R 4 s | 6 | 6 | Pub113 p.36 |
| 592 | La Petite Jument | 47°43,1' N 3°22,0' W | Q(6)+LFl.W 15 s | 5 | 6 | Pub113 p.36 |
| 600 / 604 (D 0990, 0990.1) | Alignement de Keroman, antérieur / postérieur à 91 m, 350° | 47°43,6' N 3°22,0' W / 47°43,7' N 3°22,0' W | Oc(2)R 6 s | 25 / 31 | 15 / 15 | Pub113 p.36 |
| 608 (D 0994) | Port de pêche de Keroman, môle SE | 47°43,6' N 3°21,9' W | Fl.RG 4 s | 7 | 6 | Pub113 p.36 |
| 612 / 616 (D 0996, 0996.1) | Alignement de Kernevel, antérieur / postérieur à 290 m, 217° | 47°43,0' N 3°22,3' W / 47°42,9' N 3°22,5' W | Q.R | 10 / 18 | 15 / 15 | Pub113 p.36 |
| 620 / D 0999 | Appontement ro-ro / Pointe de l'Espérance | 47°44,4' N 3°21,0' W / 47°44,5' N 3°20,7' W | Q.R / Dir.Q.WRG | 7 / 8 | 2 / W 10, R 8, G 8 | Pub113 p.37 |
| 629 (D 1003) | Citadelle de Port-Louis (feu directionnel) | 47°42,7' N 3°21,8' W | Dir.Q.WRG | 14 | W 7, R 5, G 5 | Pub113 p.37 |
| 444 (Penfret), 436 (Ile aux Moutons) | voir fiche Concarneau (feux d'atterrissage) | | | | | Pub113 p.34 |

- **Port de marée RAM** : Lorient (Port de commerce), RAM.csv L.121 : 47,7375 N, -3,3545 ; ET 3,51 ; constantes 2021 ; PHMA 5,85 ; PMVE 5,2 ; PMME 4,1 ; NM 3,16 ; BMME 2,05 ; BMVE 0,9 ; PBMA 0,2 ; RF O.L.K3 - 9 (IGN 2021) ; ZH/IGN69 -2,63 m ; ZH_Elli 46,197. Autres sites proches : Port-Louis (Locmalo) L.120 (47,7055 N, -3,3453) ; Hennebont L.122 ; Port-Tudy L.119.
- **Comptage SHOM ±5 km** (47,7375 N, -3,3545 W) : balisage 374 (71 feux, 59 balises latérales, 38 bouées latérales), ports 46 (dont 9 SMCFAC points, 10 HRBFAC, 7 postes à quai), épaves et obstructions 159 (114 épaves, 45 obstructions), réglementation 62. **Fenêtres amers** 5 km : 49 + 49.

### Fiche : Concarneau (rang 5)

- **WPI** 36620 (Pub143 p.28, § 1.22). Position 47°52' N, 3°55' W.
- **Accès** (p.28) : entrée par une passe de 50 m sur une barre à 5 m de fond ; chenal intérieur dragué à 3 m (35 m de large mini) ; port extérieur à sec ; navires jusqu'à 105 m avec 6,2 m aux vives-eaux ; chenaux d'accès obligatoire à l'Est et à l'Ouest ; pas de mouillage d'attente désigné ; mouillage en baie de la Forêt par 13 à 16 m (sable et vase).
- **Marée** (Pub143 p.28, « Tidal Ranges for Concarneau ») : HAT 5,7 ; MHWS 5,1 ; MHWN 4,0 ; MSL 3,06 ; MLWN 2,0 ; MLWS 0,9 ; LAT 0,3 m.
- **Amers** (p.27-28) : bâtiment-tour sur un grand immeuble à l'Ouest de la rivière (très visible) ; château d'eau et cheminée d'usine à 2,5 milles NNE de Pointe de Cabellou ; clocher de Beuzec ; Beg Meil (station de signaux avec mât radio) et grand hôtel blanc ; Ile de Penfret (tour carrée blanche à sommet rouge de 24 m) ; Ile aux Moutons (tour carrée blanche, 17 m) ; Ile du Loc'h (cheminée de 21 m) ; Ile Cigogne (fort) ; Pointe de Trévignon (tour de 8 m, maisons blanches).
- **Feux** (Pub113 p.34-35) :

| n° | Nom | Position | Caractère | Haut. (m) | Portée (M) | Réf. |
|---|---|---|---|---|---|---|
| 436 | Ile aux Moutons | 47°46,5' N 4°01,7' W | Iso.WRG 2 s | 18 | W 15, R 11 | Pub113 p.34 (AIS 992271013) |
| 444 | Ile de Penfret | 47°43,3' N 3°57,2' W | Fl.R 5 s | 36 | 19 | Pub113 p.34 (AIS 992271014) |
| 468 | Concarneau, entrée | 47°51,4' N 3°55,5' W | Fl(3)WRG 12 s | 5 | W 9, R 6 | Pub113 p.34 |
| 472 | Concarneau, alignement d'entrée La Croix, antérieur | 47°52,1' N 3°55,1' W | Q.W | 14 | 13 | Pub113 p.34 |
| 476 | Beuzec (postérieur à 2 490 m, clocher) | 47°53,3' N 3°54,1' W | Q.W | 87 | 23 | Pub113 p.35 |
| 484 | Côté W de Lanriec | 47°52,3' N 3°54,8' W | Q.WR | 4 | W 9, R 6 | Pub113 p.35 |
| 488 | La Médée | 47°52,0' N 3°54,8' W | Fl(3)R 12 s | 9 | 4 | Pub113 p.35 |
| 500 | Trévignon, brise-lames | 47°47,6' N 3°51,3' W | Fl(2)WRG 6 s | 11 | G 7 | Pub113 p.35 |

- **RAM** : Concarneau, L.103 : 47,873333 N, -3,906667 ; ET 3,41 ; constantes 2011 ; PHMA 5,74 ; PMVE 5,1 ; PMME 4 ; NM 3,06 ; BMME 2 ; BMVE 0,9 ; PBMA 0,23 ; RF O.L.K 3P3 - 12 (IGN 2011) ; ZH/IGN69 -2,534 m ; ZH_Elli 46,84. Autre site : Port-la-Forêt L.114, Les trois Tourtes L.111.
- **Comptage SHOM ±5 km** (47,8733 N, -3,9067 W) : balisage 122 (26 feux), ports 16, épaves et obstructions 32, réglementation 24. **Fenêtres amers** 5 km : 17 + 17.

### Fiche : Bénodet et Loctudy (rangs 6 et 7)

- **WPI** : non cité. **Pub143 p.27-28, § 1.20** : Bénodet (47°52' N, 4°07' W) petit port à l'embouchure de l'Odet ; quai à sec, bouées ; caboteurs jusqu'à 3 000 tpl ; chenal et alignements 4 m ; courants jusqu'à 2,8 n ; pilotage obligatoire à partir de 50 m, pilote de Concarneau (embarquement 47°43,1' N 3°48,0' W pour plus de 6 000 t, 47°50,6' N 4°06,0' W pour moins de 6 000 t) ; mouillage par 13 à 15 m. Loctudy (47°50' N, 4°10' W) : 2 à 4 m à quai ; tirant d'eau jusqu'à 5 m (vives-eaux), 3,8 m (mortes-eaux) ; VHF 12 ; pilotes de Concarneau.
- **Amers** : dunes boisées et clochers de la baie de Bénodet (p.27) ; château d'eau de Pont-l'Abbé (p.27, 5 milles au Nord de Lesconil).
- **Feux** (Pub113 p.34) :

| n° | Nom | Position | Caractère | Haut. (m) | Portée (M) | Réf. |
|---|---|---|---|---|---|---|
| 420 | Bénodet | 47°51,8' N 4°06,8' W | Oc(2)WR 6 s | 19 | W 12, R 9 | Pub113 p.34 (aligné 000°30' avec 428) |
| 424 | Alignement de Pointe du Coq, antérieur | 47°52,3' N 4°06,7' W | Fl(3)G 12 s | 11 | 10 | Pub113 p.34 |
| 428 | La Pyramide, postérieur commun | 47°52,5' N 4°06,8' W | Fl.W 12 s | 48 | 14 | Pub113 p.34 |
| 400 | Rivière de Pont-l'Abbé (Loctudy) | 47°49,9' N 4°09,6' W | Fl(4)WRG 15 s | 12 | W 15, R 12 | Pub113 p.34 |

- **RAM** : Bénodet L.110 (47,881 N, -4,115833 ; ET 3,47 ; constantes 2012 ; PHMA 5,93 ; PMVE 5,3 ; PMME 4,15 ; NM 3,21 ; BMME 2,1 ; BMVE 1 ; PBMA 0,29 ; ZH/IGN69 -2,694 m ; ZH_Elli 46,793) ; Loctudy L.109 (47,833333 N, -4,166667 ; PHMA 5,59 ; NM 2,91 ; ZH/IGN69 -2,498 m).
- **Comptage SHOM ±5 km** : Bénodet (47,881 N, -4,1158 W) : balisage 111, ports 17, épaves 22, réglementation 41. Loctudy (47,8333 N, -4,1667 W) : balisage 187, ports 18, épaves 12, réglementation 31. **Fenêtres amers** : 13 et 9.

### Fiche : Autres lieux à trafic de ferries ou de caboteurs

#### Port-Tudy (Groix, rang 8)
- Pub143 p.30, § 1.25 : petit port entre deux môles, 2 à 3 m, ferries, plaisance, pêche. Feux : 536 (môle Est, Fl(2)R 6 s, 11 m, 7 M) et 540 (môle Nord, Fl(2)G 6 s, 12 m, 7 M) ; feu de Groix 532 (voir Lorient), Pub113 p.36. RAM Port-Tudy L.119 (47,644583 N, -3,446306 ; PHMA 5,86 ; NM 3,19 ; ZH/IGN69 -2,742 m). Comptage ±5 km : balisage 68, ports 5, épaves 26, réglementation 35. Fenêtres amers : 18.

#### Le Palais (Belle-Ile, rang 9)
- Pub143 p.35, § 1.31 : port avec avant-port, bassin à flot d'entrée de 10 m, marina ; Citadelle conspicuous au Nord ; mouillage Rade du Palais 9 à 18 m (§ 1.31) ; feux de Pointe des Poulains 644 (Fl.W 5 s, 34 m, 23 M, 47°23,3' N 3°15,1' W), de Goulphar 640 (Fl(2)W 10 s, 87 m, 27 M, 47°18,6' N 3°13,6' W), du Palais 660 (Q.G, 11 m, 7 M, 47°20,8' N 3°09,0' W et Q.R, 47°20,8' N 3°09,1' W) (Pub113 p.37). RAM Le Palais L.129 (47,347667 N, -3,152167 ; PHMA 5,78 ; NM 3,07 ; ZH/IGN69 -2,624 m). Comptage ±5 km : balisage 43, ports 11, épaves 7, réglementation 20. Fenêtres amers : 0 (aucune dans les 5 km).

#### Port Maria (Quiberon, rang 10)
- Pub143 p.34, § 1.30 : petit port, ferries et pêche, alignement lumineux ; tour blanche à sommet vert de 25 m, église de Quiberon. Feux Pub113 p.37 : 672 (côté sud de la presqu'île, Q.WRG, 28 m, W 14 R 10 ; nom à vérifier), 676 / 680 (alignement d'entrée, Q.G, 5 / 13 m), 684 (brise-lames Sud, Oc(2)R 6 s, 9 m), 688 (môle Est, Oc(2)G 6 s, 9 m) ; La Teignouse 692 (Fl.WR 4 s, 20 m, 47°27,4' N 3°02,8' W) (Pub113 p.38). RAM Port-Maria L.126 (47,48333 N, -3,1333 ; PHMA 5,97 ; NM 3,2 ; ZH/IGN69 -2,938 m). Comptage ±5 km : balisage 119, ports 9, épaves 9, réglementation 12. Fenêtres amers : 20.

#### Vannes (rang 11)
- Pub143 p.38, § 1.37 : ferries et petits caboteurs ; 700 tpl, 65 m, 4 m. Entrée du Morbihan : Grand Chenal 5,4 m, « connaissance locale obligatoire » (p.37 § 1.36). RAM Vannes L.136 (47,638333 N, -2,760833 ; PHMA 3,35 ; NM 1,73 ; ZH/IGN69 -1,033 m). Comptage ±5 km : balisage 98, ports 10, épaves 4, réglementation 74. Fenêtres amers : 29.

#### Hennebont (rang 12)
- Pub143 p.32 : voir Lorient. RAM Hennebont L.122 (47,8 N, -3,283333 ; sans repère). Comptage : balisage 34, ports 4, épaves 62, réglementation 9. Fenêtres amers : 2.

#### Pornic (rang 13)
- Pub143 p.48, § 2.14 : petit port de marée, ferries, plaisance ; feu Pub113 p.42 : 1032 (Oc(4)WRG 12 s, 23 m, 47°06,6' N 2°06,9' W). RAM Pornic L.154 (47,109167 N, -2,113667 ; PHMA 6,54 ; NM 3,57 ; ZH/IGN69 -3,199 m). Comptage ±5 km : balisage 74, ports 10, réglementation 1. Fenêtres amers : 16.

#### Le Guilvinec (hors liste, trafic de pêche et gros port de pêche)
- Pub143 p.26, § 1.18 ; 2,5 à 5 m ; feux : alignement 364 / 366 / 368 (Q.W 7 m ; Q.WG 12 m ; Q.W 26 m ; 053°), 372, 376, 380 Lost-Moan (Fl(3)WRG 12 s), feu d'Eckmühl 308 (Fl.W 5 s, 60 m, 23 M, 47°47,9' N 4°22,4' W) (Pub113 p.33). RAM Le Guilvinec L.107. Comptage ±5 km : balisage 107, ports 13, épaves 7, réglementation 17. Fenêtres amers : 30.

#### Audierne et Raz de Sein (repères du secteur, Pub113 p.32)
- 268 Le Chat (Raz de Sein) : Fl(2)WRG 6 s, 20 m, W 9 R 6 G 6, 48°01,5' N 4°48,9' W ; 272 La Vieille : Iso.WRG 4 s, 33 m, 10 M, 48°02,4' N 4°45,4' W ; 276 Tévennec : Q.WR, 28 m, 48°04,3' N 4°47,7' W ; 252 Ile de Sein : Fl(4)W 25 s, 49 m, 28 M, 48°02,6' N 4°52,0' W ; 256 Men-Brial : Oc(2)WRG 6 s, 16 m, 48°02,3' N 4°50,9' W ; 248 Chaussée de Sein : Fl(3)W 20 s, 29 m, 21 M, 48°03,0' N 4°59,9' W ; 288 Audierne (Kergadec) : Q.WRG, 43 m ; 300 Pointe de Lervily : Fl.WR 4 s, 20 m (Pub113 p.32). RAM Audierne (Quai Pelletan) L.105 ; Ile de Sein L.102 ; Port du Vorlen L.101 (48,053 N, -4,7125 W). Comptage ±5 km autour d'Audierne : balisage 100, ports 8, épaves 8, réglementation 21.

### 3. Couverture par les jeux du registre

Registre : `Pytheas\monde_production\sources\registre.csv` (115 lignes), sources dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde\telechargements`. « Archive non extraite » : aucune ; tous les `.7z` SHOM ont leur dossier `extrait`.

| Jeu | État | Couvre le secteur Bretagne Sud ? |
|---|---|---|
| `shom_ram` (RAM 2025) | extrait, CSV lu | Oui : plus de 50 sites entre 47,0 et 48,1 °N dont ceux des fiches (RAM.csv L.100 à L.155). |
| `shom_balisage` (rév. 17/06/2026, France entière) | extrait, shapefiles lus | Oui (comptages ci-dessus). |
| `shom_ports` (données 16/06/2021) | extrait, shapefiles lus | Oui. Descripteurs de postes, grues, pilotage, pas lus en détail ici. |
| `shom_epaves` (rév. 17/02/2026) | extrait, shapefiles lus | Oui. |
| `shom_reglementation` (2021) | extrait, shapefiles lus | Oui. |
| `shom_dst`, `shom_ltm`, `shom_zonex`, `shom_cables` | extraits | Jeux « France entière » d'après le registre ; présence dans l'emprise non vérifiée ici (non lus). |
| `shom_histolitt` (trait de côte, métropole), `shom_bathyelli` (ZH et NM ellipsoïdaux) | extraits | Emprises non vérifiées ici ; HistoLitt est annoncé pour la métropole. |
| `shom_homonim_atlantique` (PBMA) et `_nm` (NM) | extraits (grilles ASC de 1 Go chacune) | Oui : grille 100 m, lon de -6,0005 sur 11,851° et lat de 43,2495 sur 9,651° (en-tête ASC), résolution 0,001° ; mais résolution insuffisante pour un port. |
| `ign_lidar_hd_amers`, `ign_bdtopo_amers` | extraits, index lus | Partiel : fenêtres autour d'amers seulement (comptage par port ci-dessus ; 1 836 fichiers MNT/MNS et 918 fenêtres dans le rectangle 46,9-48,2 °N, -5,4 à -1,4 °W d'après `index.json` du LiDAR). Pas de dalles complètes. |
| `ign_lidar_hd` (le_havre), `ign_lidar_hd_*` (Havre, Antifer, Seine, Calais) | extraits | Non : tous au Havre / Seine / Calais. |
| `ign_rge_alti_*` | extraits | Non : bases de la Manche (Cherbourg à Dunkerque, baie de Seine, Rouen, Flandre). Aucun RGE ALTI Bretagne Sud / Loire-Atlantique. |
| `shom_litto3d_*` | extraits | Non : Normandie / Hauts-de-France / baie des Veys / PACA. Aucun Litto3D Bretagne Sud. |
| BD TOPO, BD ORTHO complets | | Non : seules les fenêtres d'amers (BD TOPO) et les zones Havre, Seine, Calais (BD ORTHO). |
| `osm_geofabrik_bretagne` (PBF, 19/11/2026) | extrait (un fichier de 330 Mo) | Oui pour le Finistère et le Morbihan (Bretagne administrative, 4 départements : 22, 29, 35, 56). **Non** pour la Loire-Atlantique (Pays de la Loire) : Saint-Nazaire, Montoir, Donges, Le Croisic, Pornic ne sont pas couverts. Aucun `osm_geofabrik_pays_de_la_loire` au registre. |
| `osm_overpass_*`, `osm_extrait_*` | | Non (Manche, Seine, Pas de Calais, Havre). |
| `emodnet_bathymetrie_*` | | Non : extrait « ouest » de 48,30 à 50,30 °N ; aucun jeu ne couvre 47 à 48,3 °N. |
| `copernicus_dem_glo30_manche` | | Non : dalles N48 W003, N49 W003/W002/W007, N51 E002 ; aucune dalle au Sud de 48 °N dans le registre. |
| `copernicus_maree` | | Emprise « de la région » (Manche) ; couverture du Sud-Bretagne non vérifiée. |
| `shom_atlas_courants_2d_*` | | Non : baie de Seine et Pas de Calais seulement. |
| `shom_refmar` | | Le marégraphe le plus proche du secteur est Brest (hors secteur au Nord) ; aucun marégraphe sud. |
| `shom_raster_marine_*` | | Non : Brest (48,32 à 48,39 °N), Roscoff, Saint-Malo, Cherbourg, Seine, Havre, etc. ; aucune carte raster Lorient, Concarneau, Saint-Nazaire ou Donges. |
| `noaa_wmm2025` | | Oui (modèle mondial). |
| `wikidata_*` | | Non (Havre, Seine). |

**Manquants pour chaque port** (sources du monde) : ni LiDAR HD en dalles, ni RGE ALTI, ni Litto3D, ni BD TOPO / BD ORTHO complets, ni carte raster SHOM, ni bathymétrie fine pour aucun des ports du secteur ; les ports de la Loire (Saint-Nazaire, Montoir, Donges) n'ont de plus pas d'OSM dans le registre.

### 4. Non trouvé et réserves

- **WPI** : non cité dans le texte de la Pub 143 pour Bénodet, Loctudy, Port-Tudy, Le Palais, Port Maria, Vannes, Hennebont, Pornic ; il n'y a pas de Pub 150 (World Port Index) dans les sources.
- **Pilotage** : non trouvé pour Port-Tudy, Le Palais, Port Maria, Vannes, Pornic.
- **Navire maximal à Lorient** : valeurs divergentes entre le texte (250 m, 12,8 m) et le tableau (maxima 243 et 288 m) ; l'attribution des lignes du tableau de postes est incertaine (mise en page à deux colonnes).
- **Montoir, terminal méthanier** : le bau imprimé 12,5 m ne correspond pas à un méthanier de 345 m ; valeur probablement tronquée à l'extraction (Pub143 p.46) ; à ouvrir dans le PDF.
- **Tirant d'air du pont de Saint-Nazaire** : 54 m (p.43) et 55 m (p.44) dans le même document.
- **Pub 113** : positions et caractères lus ligne par ligne, sans contrôle visuel du PDF ; les noms multi-lignes (Lorient, Donges) sont marqués « à vérifier ».
- **Comptages ±5 km** : boîtes englobantes (majorant pour lignes/polygones) ; pas de lecture du détail des attributs de `shom_ports` (postes, grues, pilotes) ni des polygones de réglementation.
- **Emprises non vérifiées** : `shom_dst`, `shom_ltm`, `shom_zonex`, `shom_cables`, `shom_histolitt`, `shom_bathyelli`, `copernicus_maree`.
- **Jeux Pub 143 d'autres ports** : Brest et Douarnenez sont hors secteur.



## Références
### Documents utilisés
- `docs/30_monde.md` § 7.1, 7.3.1, 7.4, 7.5.2, 7.8.1 ; `.claude/taches/collecte_ports.md` ; journaux `monde_seine_aval_carte.md`, `monde_seine_estuaire_plan_shom.md` et `collecte_ports_bretagne.md` (méthode des vues).
- `Pytheas/pytheas/commun/geo.py` ; `Pytheas/monde_production/config/region_manche.toml` ; `monde_production/maree/VE.json`, `ports.json` ; `outils/monde_socle/maree_telecharger.py`.
- NGA Pub. 143 et Pub. 113 ; SHOM RAM 2025 ; SHOM Balisage maritime (couche `lights`) ; `outils/monde_s57/carte_shom.py`, `outils/monde_socle/registre.py`.
- Service RasterMarine d'Esri France (vues du 17/12/2026, jeux `shom_raster_marine_loire_approches_10m`, `_saint_nazaire_5m`, `_lorient_5m`, `_lorient_1m`, `_concarneau_2_5m`, `_concarneau_1m`, `_benodet_2_5m`, `_loctudy_2_5m`, `_port_tudy_2_5m`, `_port_tudy_1m`, `_le_palais_2_5m`, `_le_palais_1m`, `_port_maria_2_5m`, `_vannes_2_5m`, `_pornic_2_5m`, `_pornic_1m`, `_saint_nazaire_1m`, `_montoir_1m`, `_donges_1m`, `_loctudy_1m`, `_loire_donges_cordemais_5m`, `_loire_cordemais_5m`, `_loire_pellerin_indre_5m`, `_loire_nantes_5m`, `_nantes_2_5m`).
### Documents utiles
- Snyder J. P. (1987), Map Projections — A Working Manual, USGS PP 1395, chap. 15.
- Cartes MBTiles d'ETDEL (`etdel\cartes_shom`, n° 12 à 15) et `carte_mbtiles.py`.
- NGA Pub. 150, World Port Index (numéros WPI manquants).
