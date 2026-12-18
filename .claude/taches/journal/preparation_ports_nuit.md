<!-- ETDEL © 2026 — journal : préparation des ports, lot de la nuit du 18 au 19/12/2026 -->
# Préparation des ports, nuit du 18 au 19/12/2026

Tâche : `.claude/taches/preparation_ports_nuit.md`. Chantier `chantiers\preparation_ports`, branche `chantier/preparation_ports`. Mo = 10⁶ octets.

**État pour une reprise (18/12/2026, 22 h 30).** Lot 1 fait : onze jeux nouveaux au registre du chantier (cinq jeux communs au Sud, six jeux des ports du soir), 332 lignes, outil du registre en code 0. Lot 2 : seize brouillons de fiche de zone hors dépôt, conformes en forme, contours à valider par ETDEL ; rien dans `config/zones`. Lot 3 : contenu des archives Litto3D lu ; amers et bâtiments remarquables relevés hors dépôt pour les seize ports (dossiers de vues incomplets, voir le lot 3). Branche non fusionnée. Ce qui revient à ETDEL : section « À trancher par ETDEL ».

## Lot 1 — jeux communs étendus au Sud (18/12/2026, 17 h 05 à 17 h 50)

### Fait
- **Table de `Pytheas/monde_production/outils/monde_socle/telecharger.py`** : un bloc nouveau à la fin de la table, cinq jeux sous des noms et des dossiers nouveaux. Aucune boîte de jeu existant ni `config/region_manche.toml` changée. Bande commune : 47,0° N (limite Sud provisoire, `docs/30_monde.md` § 7.1) à 48,3° N (Sud de `[emprise]` de `region_manche.toml`) ; Est 1°27′ O, bord Est de la boîte (c) du journal `preparation_ports.md` § 6, qui prend Nantes (le § 7.1 ne chiffre pas cette borne). Ouest du RGE ALTI à 5,0° O, vérifié après coup : les deux colonnes de dalles les plus à l'Ouest (x = 90 000 et 100 000) sont toutes en mer, la terre commence à x = 110 000 ; la colonne Est (x = 370 000) a de la terre dans ses 17 dalles, la boîte coupant la terre à l'Est de Nantes, à dessein.
- **Défaut `noaa_wmm2025` corrigé** : la ligne rangeait sous `noaa_wmm/` ; elle range sous `noaa_wmm2025/`, et la table nomme les quatre fichiers du jeu au registre (motif `noaa_wmm2025/*`) ; adresses prises dans `variation_wmm.md` (références), essayées par requête d'en-tête le 18/12/2026 : quatre réponses 200, tailles égales à celles du disque (l'adresse du rapport s'écrit « WWM_Report_2025.pdf », le fichier rangé « WMM_Report_2025.pdf »). Corriger le dossier seul ne suffisait pas : le contrôle compare les fichiers de la table à ceux du motif du registre (4 contre 1).
- Lecteurs de ce chemin cherchés (`git grep noaa_wmm`, `git grep WMM2025COF`) : aucun code ne lit `noaa_wmm/` ni `noaa_wmm2025/` ; `pytheas/commun/wmm2025.py` porte le WMM.COF copié et ne cite le jeu qu'en commentaire, `tests/capteurs/test_variation_wmm.py` aussi ; le reste est dans des journaux. La ligne du registre (script « curl sans compte ») n'est pas changée.
- **Téléchargés, rangés dans `telechargements\`, inscrits au registre** (`python -m outils.monde_socle.registre`, 17 h 38–17 h 42) :

| Jeu | Contenu | Fichiers | Octets |
|---|---|---|---|
| `osm_overpass_bretagne_sud` | `seamark:type`, 47,0–48,3° N, 6,5–1,45° O, quatre boîtes (colonnes de `osm_overpass_manche`) ; 6 024 objets balisés, base OSM du 18/12/2026 16 h 31–16 h 34 UTC | 4 | 3 273 929 |
| `ign_rge_alti_bretagne_sud_25m` | RGE ALTI à 25 m, dalles de 10 km de la boîte 47,0–48,3° N, 5,0–1,45° O, même grille que `ign_rge_alti_manche_25m` ; 308 avec terre, 185 toutes en mer, 10 déjà dans `ign_rge_alti_manche_25m` (rangée de 48,3° N et Sud de Brest) | 493 | 315 520 000 |
| `copernicus_dem_glo30_bretagne` | GLO-30, dalles N48 W004, W005, W006 et N47 W005, W003, W002 (journal § 6, point 4) ; aucune absente du service | 6 | 139 067 866 |
| `emodnet_bathymetrie_bretagne` | WCS `emodnet__mean`, 47,00–49,00° N, 5,25–1,40° O | 1 | 33 555 072 |
| `shom_atlas_courants_2d_finistere` | atlas du SHOM Finistère 500 m, Iroise 250 m, rade de Brest 100 m, port de Brest 30 m, pas de 5 min ; boîte du XML 5,56–4,22° O, 47,63–48,89° N ; seul le XML est extrait (motif `*.xml`), les quatre `.nc` (1,36 Go décompressés) restent dans l'archive | 1 | 776 319 186 |

Total : 1,27 Go. Atlas : la liste du jeu de données du SHOM sur data.gouv.fr (lue le 18/12/2026) en compte sept : Pas de Calais, Manche, Baie de Seine, Golfe normand-breton, Bretagne Nord, Finistère, Gascogne. Finistère était le seul qui manquait à l'Ouest ; Manche (43,8 Mo, maille non lue) n'est pas pris, la zone ayant des atlas plus fins. L'Iroise et Brest ont désormais un atlas fin. Au Sud de 47,63° N (Lorient, la Loire), seul Gascogne couvre, à 2 km de maille (journal § 6) : aucun atlas fin pour Lorient ni pour la Loire. Gascogne, Bretagne Nord et Golfe normand-breton, téléchargés le 18/12 par les sessions de port, restent hors de la table : les y mettre changerait la colonne `script` de trois des 321 lignes.

### Vérifications
- Essais de l'outil : `telecharger.py` n'a pas d'essai dans `Pytheas/tests` ; ses contrôles sont dans `main()`. Le **contrôle sans argument passe** (« contrôles passés », code 0), ce qu'il ne faisait plus avant le lot (arrêt sur `noaa_wmm2025`). Les jeux « à télécharger » qu'il liste (`shom_natures_de_fond`, `ign_bdtopo`, `copernicus_dem`…) sont des lignes anciennes jamais téléchargées, inchangées.
- `python -m outils.monde_socle.registre` : **fini en code 1**. Le registre est écrit (326 jeux, 28 389 fichiers, 140,18 Go), puis le contrôle final s'arrête sur `osm_overpass_nantes_loire_contour` (voir les écarts).
- Registre, comparé par script au commit `0a7b91d` : les 321 lignes anciennes sont identiques (après restauration d'une ligne, voir les écarts), 5 lignes nouvelles, toutes les lignes à onze colonnes, ordre alphabétique tenu.

### Écarts et défauts trouvés (non corrigés, hors du lot)
- **`shom_raster_marine_fecamp_1m`** : à 17 h 38 le dossier avait 22 vues (une ajoutée à 17 h 26 par la session de Fécamp) ; la ligne a été remise telle qu'au commit `0a7b91d`. Réglé à la passe de 21 h 12 (ci-dessous) : la session a mis cette 22e vue à part dans `preparation\fecamp\vue_en_attente\` (`vue_22.jpg`, `source_vue_22.toml`) ; le dossier a de nouveau 21 vues et la ligne de `main` (21 fichiers, 1 341 509 octets) dit le disque, inchangée.
- **`osm_overpass_nantes_loire_contour`** (66,5 Mo, 17 h 24, session de Nantes) arrêtait le contrôle final de `registre.py` à 17 h 42 (code 1) ; inscrit à la passe de 21 h 12.
- EMODnet s'arrête à 5°15′ O et Overpass va à 6°30′ O : si la région s'étend avec l'Ouest inchangé, la bande 6,5–6,0° O au Sud de 48,3° N reste sans fonds (HOMONIM s'arrête à 6,0° O, `emodnet_bathymetrie_ouest` à 48,3° N).
- Le fichier de tâche `.claude/taches/preparation_ports_nuit.md` n'a pas d'en-tête ETDEL ; il est à l'orchestrateur, laissé tel quel.
- Le registre a été passé à 17 h 38 et non à 22 h 20 : tous les téléchargements étaient finis à 17 h 37.
- Overpass était saturé à 17 h 20 (502, « at capacity ») ; le premier lancement attendait sans réponse et a été arrêté, puis relancé seul, sans faute à 17 h 32–17 h 36.
- Fichier d'essai par adresse : les quatre services (Overpass, WMS de la Géoplateforme, S3 Copernicus, WCS EMODnet) sont déjà dans la table et servaient en novembre ; le premier fichier de chaque jeu a servi d'essai, l'outil s'arrêtant au premier refus. Pour l'atlas, une requête d'en-tête par nom avant le téléchargement.
- Lecture des archives Litto3D : faite par un sous-agent de l'orchestrateur (lot 3 ci-dessous).

### Non fait
- Marée Copernicus au Sud de 48,3° N : compte Copernicus Marine à ouvrir par ETDEL (journal `preparation_ports.md` § 6, point 1).
- LiDAR HD des amers de Loire-Atlantique.
- Extension de `region_manche.toml` : décision d'ETDEL.
- Fonds de la Loire du Pellerin à Nantes (aucune source ouverte lue) ; `.nc` de l'atlas Finistère non extraits.

### Commandes de reprise (depuis `Pytheas\monde_production` du chantier)
```
.venv\Scripts\python.exe -m outils.monde_socle.telecharger                       # état et contrôles, ne télécharge rien
.venv\Scripts\python.exe -m outils.monde_socle.telecharger osm_overpass_bretagne_sud ign_rge_alti_bretagne_sud_25m copernicus_dem_glo30_bretagne emodnet_bathymetrie_bretagne shom_atlas_courants_2d_finistere   # ce qui manque des cinq jeux
.venv\Scripts\python.exe -m outils.monde_socle.registre                          # empreintes ; code 0 le 18/12/2026 à 21 h 16 (passe de registre ci-dessous)
"C:\Program Files\7-Zip\7z.exe" x -o<dossier>\extrait <dossier>\ATLASCOURANTS2D_NETCDF_FINISTERE.7z "*.nc" -r   # .nc de l'atlas, quand la marée de Brest se produira
```

## Passe de registre du lot de nuit (18/12/2026, 21 h 11 à 21 h 18)
Les seize `sources_monde\preparation\<port>\registre_propose.csv` sont lus (onze colonnes chacun) et comparés au registre du chantier. Six jeux posés ce soir par les sessions de port y manquaient ; ils sont inscrits selon la convention des 111 jeux de ports du commit `d8d742b` (colonne `script` « hors dépôt : preparation/<port>/scripts/… », aucune entrée dans `telecharger.py`, comme pour les jeux de port équivalents) :

| Jeu | Port | Fichiers | Octets |
|---|---|---|---|
| `osm_overpass_brest_remarquables` | Brest | 1 | 107 920 |
| `osm_overpass_lorient_remarquables` | Lorient (ligne ajoutée à la main par la session à son CSV) | 1 | 268 245 |
| `osm_overpass_nantes_loire_contour` | Nantes | 1 | 66 542 726 |
| `osm_overpass_nantes_loire_remarquables` | Nantes | 1 | 812 766 |
| `ign_bdtopo_wfs_nantes_loire_contour` | Nantes | 471 | 104 889 059 |
| `osm_overpass_roscoff` | Roscoff | 1 | 8 518 110 |

Deux lignes proposées sont reprises avec un motif corrigé, le reste tel que proposé : Brest proposait le motif `brest_remarquables.json` (sans dossier, il ne prend aucun fichier) et une source réduite à « OpenStreetMap (Overpass API) » : motif `osm_overpass_brest_remarquables/*.json`, source décrite d'après `requete.overpassql` rangée avec le jeu (objets et boîte 48,370–48,412 N, 4,495–4,415 O). Roscoff proposait deux motifs séparés par « ; », que l'outil ne lit pas : motif `osm_overpass_roscoff/*.osm`, la requête Overpass restant dans le dossier, citée dans la source. Aucune ligne proposée n'a été écartée.
- `shom_raster_marine_fecamp_1m` : 21 vues sur le disque, la 22e étant dans `preparation\fecamp\vue_en_attente\` ; la ligne de `main` dit le disque, non modifiée.
- `python -m outils.monde_socle.registre` : code 0 ; « 332 jeux, 28864 fichiers, 140.36 Go ; 4 dossiers hors région ; lignes changées : » les six jeux ci-dessus (nouveau). Aucun dossier nouveau apparu pendant la passe.
- `python -m outils.monde_socle.telecharger` sans argument : code 0, « contrôles passés ».
- Registre du chantier comparé par script à `git show main:Pytheas/monde_production/sources/registre.csv` : 321 lignes dans `main`, 332 dans le chantier, onze colonnes partout ; les 321 lignes de `main` identiques ; onze nouvelles : `copernicus_dem_glo30_bretagne`, `emodnet_bathymetrie_bretagne`, `ign_bdtopo_wfs_nantes_loire_contour`, `ign_rge_alti_bretagne_sud_25m`, `osm_overpass_brest_remarquables`, `osm_overpass_bretagne_sud`, `osm_overpass_lorient_remarquables`, `osm_overpass_nantes_loire_contour`, `osm_overpass_nantes_loire_remarquables`, `osm_overpass_roscoff`, `shom_atlas_courants_2d_finistere`.

## Lot 2 — fiches de zone en brouillon (hors dépôt)
Seize `sources_monde\preparation\<port>\fiche_zone_proposee.toml`, chacune avec `contour_propose.geojson`, `contour_propose.png` et `PREPARATION.md` (questions du contour et défauts retenus), plus `preparation\fecamp\fiche_zone_parc_proposee.toml` pour le parc éolien de Fécamp. Aucune dans `config/zones` (50 fichiers, inchangé) : un contour non validé n'entre dans aucune production.

Codes et cellules attribués par l'orchestrateur (ESTIME, à valider par ETDEL) :

| Dossier | Code | Cellule port | Cellule approche |
|---|---|---|---|
| dunkerque | DKQ | DKQPT | DKAPP |
| calais | CAL | CALPT | CAAPP |
| boulogne | BLG | BLGPT | BLAPP |
| le_treport | TRP | TRPPT | TRAPP |
| dieppe | DPE | DPEPT | DPAPP |
| fecamp (port) | FEC | FECPT | FEAPP |
| fecamp (parc éolien) | PEF | PEFEC | — |
| caen_ouistreham | CAE | CAEPT | COAPP |
| cherbourg | CHB | CHBPT | CHAPP |
| granville | GRV | GRVPT | GRAPP |
| saint_malo | SML | SMLPT | SMAPP |
| roscoff | RSC | RSCPT | ROAPP |
| brest | BRS | BRSPT | BRAPP |
| concarneau | CCN | CCNPT | CCAPP |
| lorient | LRT | LRTPT | LOAPP |
| loire_estuaire | SNZ | SNZPT | SNAPP |
| nantes_loire | NTE | NTEPT | NTAPP |

Contrôle de forme rejoué par l'orchestrateur à 21 h 09 (tables, en-tête de brouillon, codes, rectangle calé au kilomètre, sommets dans le rectangle, polygone simple, sens horaire, GeoJSON et image lisibles) : seize conformes. Ce contrôle prouve la forme, pas la justesse : chaque contour attend la validation d'ETDEL.

| Port | Sommets | Surface (ha) | Tuiles de 1 km du rectangle |
|---|---|---|---|
| dunkerque | 142 | 23 964,5 | 420 |
| calais | 177 | 1 822,4 | 35 |
| boulogne | 122 | 3 016,7 | 63 |
| le_treport | 769 | 381,2 | 15 |
| dieppe | 222 | 3 751,2 | 63 |
| fecamp | 1 423 | 307,0 | 8 |
| caen_ouistreham | 859 | 3 203,1 | 200 |
| cherbourg | 1 392 | 4 986,9 | 77 |
| granville | 67 | 245,1 | 6 |
| saint_malo | 64 | 562,4 | 12 |
| roscoff | 18 | 6 753,8 | 120 |
| brest | 225 | 9 974,0 | 351 |
| concarneau | 293 | 3 280,7 | 63 |
| lorient | 1 262 | 1 131,5 | 48 |
| loire_estuaire | 116 | 123 345,5 | 2 132 |
| nantes_loire | 2 894 | 5 670,6 | 612 |

**Règle du contour** (ETDEL, 18/12/2026, `docs/30_monde.md` § 7.5.2 règle 1, commit `8036e59` de `main`) : la limite à terre ne coupe ni bâtiment ni rue autant que possible. Les seize contours sont repris en ce sens ; d'après les sessions :
- bâtiments coupés ramenés à 0 partout (Dunkerque 70 → 0, Le Tréport 48 → 0, Brest 135 → 0, Concarneau 101 → 0, Lorient 225 → 0, estuaire de la Loire 150 → 0, Caen-Ouistreham 44 coupes → 0) ;
- rues longées restantes : Cherbourg 2 passages de 11 m, Le Tréport 3 passages, Lorient 14 passages (209 m) ;
- traversées de rue en travers restantes partout où les rues descendent aux quais (Caen 173 en travers et 22 en biais, estuaire 206) ;
- seuil « en long » choisi par chaque session (ESTIME) ; Nantes : voir la limite commune ci-dessous.

Limite commune estuaire / Nantes : `preparation\loire_estuaire\limite_commune.json`, 27 sommets, 0 bâtiment et 0 rue en long, reprise à l'identique par les deux fiches (contrôlé par l'orchestrateur : écart nul, sommets consécutifs dans les deux contours) ; la rive Sud est atteinte 397 m à l'Est du dernier appontement de Paimbœuf. Contrôle de Nantes sur la BD TOPO (rendu à 22 h 24, d'après la session) : 90 → 0 bâtiment coupé (cuves, silos et châteaux d'eau compris), 119 → 1 rue longée (chemin empierré vers 448 481 / 224 457, 19,7 m dans une chaussée de 5 m, sur la limite commune elle-même : au-dessus du seuil de Nantes, 2,5 fois la largeur, au-dessous de celui de l'estuaire ; les deux seuils sont à accorder), 361 traversées en travers ; 115 tuiles de 1 km touchées sur 612 ; Indret non contrôlé (site militaire). Fiche recontrôlée en forme par l'orchestrateur à 22 h 24 (2 894 sommets, 5 670,6 ha). Les trois jeux de Nantes n'ont pas changé depuis la passe de registre (derniers fichiers à 19 h 58).

## Lot 3 — Litto3D et amers
**Litto3D** (rapport `sources_monde\preparation\litto3d_contenu.md`, listes lues par `7z l`, rien extrait) :
- 166 archives lues, et non 112 : 112 aux ports (15 dossiers pour 14 ports), 54 d'autres jeux (`shom_litto3d_nhdf`, `_paca`, `_veys`) ; aucune tronquée (taille du disque égale à l'en-tête) ;
- aucun Litto3D pour l'estuaire de la Loire ni pour Nantes (aucun diffusé en Pays de la Loire) ;
- bloc `0620_7100` en double entre `shom_litto3d_calais` et `shom_litto3d_dunkerque_approches` (4,3 Go, mêmes 59 fichiers), non effacé : à extraire une seule fois ;
- deux dalles incomplètes : Dunkerque 0649_7104 (MNT 5 m seul), Le Tréport 0587_6997 (sans semis de points) ;
- intégrité du contenu (`7z t`, 85 Go à relire) non lancée ; MD5 du téléchargement non refaits.

**Amers et bâtiments remarquables** (ordres d'ETDEL du soir) : chaque `sources_monde\releves_amers\<port>\RAPPORT.md` a reçu une section « Bâtiments remarquables hors carte » et des dossiers `google_earth\` sous plusieurs angles, chaque vue décrite dans un `sources.md` ; vues de tiers, jamais dans le dépôt. Bâtiments ajoutés / objets vus sous au moins quatre angles, d'après les sessions (non recomptés par l'orchestrateur) :

| Port | Bâtiments ajoutés | Objets à quatre angles ou plus |
|---|---|---|
| dunkerque | 20 | 15 |
| calais | 14 | 41 |
| boulogne | 15 | 8 |
| le_treport | 20 | 21 |
| dieppe | 20 | 5 dossiers couvrant 15 objets |
| fecamp | 17 | 13 dossiers |
| caen_ouistreham | 20 | 9 |
| cherbourg | 18 | 5 (Google Earth sans bâti 3D à Cherbourg) |
| granville | 16 | 17 |
| saint_malo | 21 | 49 (dont 5 sur imagerie plate) |
| roscoff | 21 | 10 |
| brest | 21 | 13 |
| concarneau | 18 | 24 |
| lorient | 17 | 5 |
| loire_estuaire | 19 | 5 |
| nantes_loire | 17 | 10 (18 amers de la carte sans vue, une dizaine de bâtiments sans dossier) |

Limites communes : objets fins (mâts, pylônes, phares) non modelés en relief ; Street View presque partout à faire ; base Mérimée non consultée (références reprises d'OSM) ; rien des installations militaires en service (sémaphores de Dunkerque, Dieppe, Fécamp, Granville ; abords des bases de Brest, Lorient, Cherbourg) : règle posée par l'orchestrateur, à valider par ETDEL.

## À trancher par ETDEL
1. Contours et questions de chaque `PREPARATION.md`.
2. Lecture de « ne pas couper une rue » : rue longée, rue traversée ; seuil « en long » à accorder entre les sessions (Nantes et l'estuaire diffèrent sur la limite commune).
3. Codes et cellules du lot 2.
4. Découpage des très grandes zones : estuaire de la Loire (123 000 ha), Brest, Dunkerque.
5. Amers probablement disparus ou douteux : château d'eau de Montoir, château d'eau du Becquet, cheminées de Mardyck, mât de Dinard, cheminée de la Pub 191 à Fécamp, Walde et Risban à Calais.
6. Hauteurs contradictoires : silo du Tréport (53 m sur la carte, 28,8 m au LiDAR, 17,5 m à la BD TOPO) ; silos R12 de Dunkerque (67,9 m à la BD TOPO, 44,1 m au LiDAR).
7. Sémaphore de Beg-Meil et « CG » de la Tour d'Odre : militaires ou non.
8. Doublon Litto3D `0620_7100`.
9. Règle des installations militaires (aucune vue cherchée ni rangée).
10. Fusion de la branche `chantier/preparation_ports` (demandera la suite complète).

## Références
Documents utilisés : `.claude/taches/preparation_ports_nuit.md` ; `docs/30_monde.md` (§ 7.1, § 7.3.1, § 7.8.1, § 7.13.3) ; `.claude/taches/journal/preparation_ports.md` (§ 6) ; `.claude/taches/journal/variation_wmm.md` (adresses du WMM2025) ; `Pytheas/monde_production/outils/monde_socle/telecharger.py` et `registre.py` ; `Pytheas/monde_production/sources/registre.csv` ; SHOM, « Atlas de courants de marée 2D au format netcdf », data.gouv.fr (https://www.data.gouv.fr/datasets/atlas-de-courants-de-maree-2d-au-format-netcdf), et le XML de l'archive Finistère ; les seize `sources_monde\preparation\<port>\registre_propose.csv` et `preparation\fecamp\PREPARATION.md` (hors dépôt) ; `sources_monde\preparation\litto3d_contenu.md` (hors dépôt) ; comptes rendus des sessions de port du 18/12/2026, transmis et en partie contrôlés par l'orchestrateur ; `docs/30_monde.md` § 7.5.2 (règle 1 du contour).
Documents utiles : les `PREPARATION.md`, `fiche_zone_proposee.toml` et `contour_propose.*` de chaque `preparation\<port>\` ; `releves_amers\<port>\RAPPORT.md` et `sources.md` (hors dépôt) ; `Pytheas/monde_production/config/zones/antifer.toml` (modèle de fiche) ; `docs/90_organisation.md` (§ 14.6, § 15) ; `.claude/taches/journal/amers_ports.md` ; `_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md`.
