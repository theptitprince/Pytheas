<!-- ETDEL © 2026 — journal : préparation des zones fines des seize ports de commerce (17 et 18/12/2026) -->
# Préparation des zones fines des seize ports de commerce (17 et 18/12/2026)

## État pour une reprise
État lu sur le disque le 18/12/2026 à 15 h 17, après la fin des seize sessions (un seul passage de mesure, par script) et dans les seize `PREPARATION.md`. Mo = 10⁶ octets, Go = 10⁹ octets.
- **Où sont les choses** (hors dépôt, jamais publiées) : un dossier par port, `_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\<port>\` (`PREPARATION.md`, `registre_propose.csv`, `scripts\`, `documents\` ou `documents_port\`, listes de tuiles) ; les jeux téléchargés dans `sources_monde\telechargements\<jeu>\` ; les amers dans `sources_monde\releves_amers\<port>\` (journal `amers_ports.md`).
- **Fait** : seize dossiers en six sections (Fécamp en a sept, avec son parc éolien), écrits le 17/12 ; le 18/12, sources fines téléchargées pour les seize ports (section 1) et vues de la carte du SHOM complétées là où elles manquaient.
- **Téléchargé** : 111 jeux créés le 18/12, 100,63 Go, dont Litto3D 85,71 Go (15 jeux, 112 archives `.7z` non extraites) ; plus 94 jeux créés le 17/12 (0,64 Go, surtout les vues de la carte de la collecte) et deux fichiers ajoutés à des dossiers plus anciens (section 1) : 101,30 Go pour les 17 et 18/12. Le dossier `telechargements` pèse en tout 150,32 Go (305 jeux).
- **Registre** (`Pytheas\monde_production\sources\registre.csv`, lu le 18/12 à 15 h 18) : 321 jeux, dont 112 des seize ports, inscrits le 18/12 (209 avant) ; les deux jeux de vues de Fécamp y sont complétés (21 et 16 vues). Les 114 lignes des seize `registre_propose.csv` (112 nouvelles et les 2 de Fécamp) y sont toutes. Les empreintes recalculées par l'outil sont identiques aux proposées, d'après l'orchestrateur. La ligne de `shom_litto3d_dunkerque_approches` était dans le fichier à 15 h 18, pas encore commitée. Les lignes des amers ne sont pas inscrites (journal `amers_ports.md`).
- **Les seize sessions ont fini** (Nantes à 14 h 04, Dunkerque à 15 h 16). Aucun chantier n'est ouvert : l'atelier du monde est dans le dépôt principal (journal `atelier_fusion_monde.md`).
- **On n'en est qu'à l'étape 2 de la procédure** (§ 7.8.1) : aucune fiche de zone, aucun contour validé par ETDEL, aucun maître. Les écarts sont en section 5.
- **Questions pour ETDEL** : 89 numérotées le 17/12 (section 4.2) et 17 ajoutées le 18/12 (section 4.3, numérotées 90 à 106) ; six cotes de ses maquettes contredites par une autre source (section 4.1, à lire en premier).
- **Installations militaires** : vues et données à trancher par ETDEL, section 8.
- **Au retour, d'abord** : la section 6 (jeux communs à étendre au Sud, marée Copernicus) et la section 7 (extension de la région).

## 1. Téléchargements des 17 et 18/12/2026 (mesurés sur le disque)
**Définition** : un jeu compte s'il a été créé le 17 ou le 18/12 (date de création du dossier), sauf `noaa_wmm2025` (modèle magnétique, pas de la préparation des ports). Deux fichiers ont été ajoutés à des dossiers plus anciens et sont comptés à part : `shom_atlas_courants_2d\ATLASCOURANTS2D_NETCDF_GOLFE_NORMAND_BRETON.7z` (16,1 Mo, 18/12, ligne proposée par Saint-Malo sous le nom `shom_atlas_courants_2d_golfe_normand_breton`, pour Granville aussi) et `msi_nga\Pub143bk.pdf` (15,6 Mo, 17/12).

**Par famille, jeux créés le 18/12**
| Famille | Jeux | Taille |
|---|---|---|
| Litto3D (`shom_litto3d_*`) | 15 | 85 708,0 Mo |
| LiDAR HD MNT et MNS (`ign_lidar_hd_*`) | 16 | 9 243,2 Mo |
| BD ORTHO 20 cm (`ign_bd_ortho_*`, `ign_ortho20_*`) | 16 | 2 657,5 Mo |
| BD TOPO (`ign_bdtopo_*`, dont le D044 entier) | 14 | 1 596,4 Mo |
| RGE ALTI 5 m (`ign_rge_alti_*`, dont le D044) | 4 | 569,6 Mo |
| OSM (Geofabrik Pays de la Loire, sept extraits Overpass) | 8 | 442,3 Mo |
| Vues de la carte du SHOM (`shom_raster_marine_*`) | 27 | 162,3 Mo |
| Copernicus DEM GLO-30 (Caen, Granville, Concarneau) | 3 | 70,9 Mo |
| Courants du SHOM (atlas Bretagne Nord et Gascogne, C3D Loire) | 3 | 96,8 Mo |
| MNT côtier PAPI de Saint-Malo | 1 | 44,7 Mo |
| Plan de BrestPort, EMODnet Concarneau, Hub'Eau (2) | 4 | 36,3 Mo |
| **Total** | **111** | **100 628,0 Mo** |

Créés le 17/12 : 92 jeux de vues de la carte (632,0 Mo, faits par la collecte ; les 90 dont le dossier n'a pas changé depuis le 17/12 sont au registre, lu par leur nom le 18/12 vers 14 h ; les deux de Fécamp, complétés le 18/12, ont des lignes de remplacement proposées), `osm_overpass_eoliennes_fecamp` et `premar_arrete_parc_fecamp` (5,2 Mo).
**Total des 17 et 18/12** : 101,30 Go avec les deux fichiers ajoutés.

**Par port** (jeux nommés par la première colonne de `registre_propose.csv` du port ; fichiers de données comptés à part de leurs `.hdr`, `.jgw` et `source.toml`)
| Port | Jeux | Total | Jeux et fichiers de données |
|---|---|---|---|
| Dunkerque | 6 | 29,14 Go | `ign_lidar_hd_dunkerque` 156 .bil (+156 .hdr, MNT et MNS), 2 496,0 Mo ; `ign_bd_ortho_dunkerque` 1 647 .jpg (+.jgw), 580,7 Mo ; `ign_bdtopo_port_dunkerque` 16 .json, 195,3 Mo ; `osm_overpass_dunkerque` 0,9 Mo ; `shom_litto3d_dunkerque` 11 .7z, 13 717,7 Mo ; `shom_litto3d_dunkerque_approches` 11 .7z, 12 151,5 Mo (pris de 14 h 23 à 15 h 16) |
| Calais | 4 | 11,07 Go | `ign_lidar_hd_calais_extension` 12 .bil, 99,8 Mo ; `ign_bd_ortho_calais` 35 .jpg, 13,3 Mo ; `shom_litto3d_calais` 3 .7z, 10 944,9 Mo ; `shom_raster_marine_calais_chenal_1m` 40 vues, 9,8 Mo |
| Boulogne-sur-Mer | 4 | 9,60 Go | `ign_lidar_hd_boulogne` 8 .bil, 320,1 Mo ; `ign_ortho20_boulogne` 42 .jpg, 107,4 Mo ; `ign_bdtopo_port_boulogne` 16 .json, 72,7 Mo ; `shom_litto3d_boulogne` 5 .7z, 9 103,8 Mo |
| Le Tréport | 6 | 3,43 Go | `ign_lidar_hd_le_treport` 60 .bil (+.hdr), 60,0 Mo ; `ign_bd_ortho_le_treport` 35 .jpg (+.jgw), 16,9 Mo ; `ign_bdtopo_le_treport` 16 .json, 51,4 Mo ; `osm_overpass_le_treport` 15,3 Mo ; `shom_litto3d_le_treport` 4 .7z, 3 289,4 Mo ; `shom_raster_marine_le_treport_canal_5m` 1 vue, 1,7 Mo |
| Dieppe | 6 | 4,15 Go | `ign_lidar_hd_dieppe` 180 .bil (+.hdr), 180,0 Mo ; `ign_bd_ortho_dieppe` 132 .jpg (+.jgw), 65,6 Mo ; `ign_bdtopo_port_dieppe` 16 .json, 52,2 Mo ; `shom_litto3d_dieppe` 4 .7z, 3 842,4 Mo ; `shom_raster_marine_dieppe_abords_1m` 8 vues, 9,3 Mo ; `shom_raster_marine_dieppe_sud_10m` 2 vues, 2,6 Mo |
| Fécamp et parc | 6 | 2,52 Go | `ign_lidar_hd_fecamp` 32 .bil (+.hdr), 512,0 Mo ; `ign_bd_ortho_fecamp` 63 .jpg (+.jgw), 32,5 Mo ; `ign_bdtopo_port_fecamp` 16 .json, 42,8 Mo ; `shom_litto3d_fecamp` 4 .7z, 1 914,7 Mo ; `shom_raster_marine_fecamp_1m` 21 vues, 10,7 Mo et `shom_raster_marine_parc_fecamp_10m` 16 vues, 6,9 Mo (jeux du 17/12 complétés le 18/12 : leurs lignes proposées **remplacent** celles du registre) |
| Caen-Ouistreham | 5 | 3,41 Go | `ign_lidar_hd_caen_ouistreham` 1 728 .bil (+.hdr), 1 728,3 Mo ; `ign_bd_ortho_caen_ouistreham` 1 360 .jpg (+.jgw), 644,8 Mo ; `ign_bdtopo_caen_ouistreham` 16 .json, 160,4 Mo ; `copernicus_dem_glo30_caen_ouistreham` 16,2 Mo ; `shom_litto3d_caen` 1 .7z, 858,7 Mo |
| Cherbourg | 4 | 6,71 Go | `ign_lidar_hd_cherbourg` 264 .bil (+.hdr), 1 056,0 Mo ; `ign_bd_ortho_cherbourg` 710 .jpg (+.jgw), 320,2 Mo, sans les 32 dalles des enceintes militaires ; `ign_bdtopo_port_cherbourg` 16 .json, 129,5 Mo ; `shom_litto3d_cherbourg` 8 .7z, 5 200,4 Mo |
| Granville | 8 | 8,35 Go | `ign_lidar_hd_granville` 144 .bil (+.hdr), 144,0 Mo ; `ign_bd_ortho_granville` 90 .jpg (+.jgw), 35,6 Mo ; `ign_rge_alti_granville_5m` 4 .bil, 64,0 Mo ; `ign_bdtopo_granville` 16 .json, 24,8 Mo ; `copernicus_dem_glo30_granville` 40,1 Mo ; `shom_litto3d_granville` 5 .7z, 8 029,2 Mo ; `shom_raster_marine_granville_1m_2` 16 vues, 10,9 Mo ; `shom_raster_marine_granville_10m_2` 5 vues, 5,7 Mo |
| Saint-Malo | 16 | 5,67 Go (sans l'atlas) | `ign_lidar_hd_saint_malo` 4 .bil, 235,8 Mo ; `ign_bd_ortho_saint_malo` 255 .jpg (+.jgw), 95,9 Mo ; `ign_rge_alti_saint_malo_5m` 6 .bil, 96,0 Mo ; `ign_bdtopo_saint_malo` 16 .json, 42,9 Mo ; `osm_overpass_saint_malo` 21,5 Mo ; `shom_mnt_papi_saint_malo` 44,7 Mo ; `shom_litto3d_saint_malo` 9 .7z, 5 105,3 Mo ; atlas du Golfe normand-breton (16,1 Mo, rangé dans `shom_atlas_courants_2d`) ; huit jeux de vues (`_rade_nord_1m` 10, `_rance_1m` 10, `_rade_dinard_1m` 2, `_jonction_1m` 5, `_rocabey_1m` 1, `_rance_5m` 7, `_est_5m` 2, `_nord_5m` 4 vues ; 25,8 Mo) |
| Roscoff-Bloscon | 7 | 0,81 Go | `ign_lidar_hd_roscoff` 72 .bil (+.hdr), 72,0 Mo ; `ign_bd_ortho_roscoff` 56 .jpg (+.jgw), 21,9 Mo ; `ign_bdtopo_roscoff` 17 .json, 18,5 Mo ; `shom_atlas_courants_2d_bretagne_nord` 12,9 Mo ; `shom_litto3d_roscoff` 2 .7z, 679,0 Mo ; `shom_raster_marine_roscoff_ouest_10m` 2 vues et `_ouest_2m5` 4 vues, 5,3 Mo |
| Brest | 8 | 3,62 Go | `brestport_plan_port` 34,0 Mo ; `ign_lidar_hd_brest` 18 .bil (+.hdr), 288,0 Mo ; `ign_bd_ortho_brest` 104 .jpg (+.jgw), 34,5 Mo ; `ign_bdtopo_port_brest` 16 .json, 95,4 Mo ; `shom_litto3d_brest` 27 .7z, 3 154,3 Mo ; `shom_raster_marine_brest_sud_5m` 14 vues, `_sud_10m` 2, `_moulin_blanc_1m` 8 (17,1 Mo) |
| Concarneau | 8 | 1,76 Go | `ign_lidar_hd_concarneau` 8 .bil, 358,8 Mo ; `ign_ortho20_concarneau` 56 .jpg, 154,0 Mo ; `ign_bdtopo_port_concarneau` 16 .json, 54,3 Mo ; `copernicus_dem_glo30_concarneau` 14,6 Mo ; `emodnet_bathymetrie_concarneau` 0,2 Mo ; `shom_litto3d_concarneau` 9 .7z, 1 154,7 Mo ; `shom_raster_marine_concarneau_bandes_2_5m` 23 vues, 13,0 Mo ; `_cap_coz_1m` 16 vues, 8,5 Mo |
| Lorient | 8 | 7,15 Go | `ign_lidar_hd_lorient` 280 .bil (+.hdr), 280,0 Mo ; `ign_bd_ortho_lorient` 230 .jpg (+.jgw), 134,0 Mo ; `ign_rge_alti_lorient_5m` 6 .bil, 96,0 Mo ; `ign_bdtopo_lorient` 15 .json, 46,3 Mo ; `osm_overpass_lorient` 0,3 Mo ; `shom_litto3d_lorient` 9 .7z, 6 562,2 Mo ; `shom_raster_marine_lorient_1m_marges` 62 vues, 31,6 Mo ; `_1m_passes` 6 vues, 3,5 Mo |
| Estuaire de la Loire | 11 | 2,36 Go | `osm_geofabrik_pays_de_la_loire` 375,1 Mo ; `osm_overpass_loire_estuaire` 29,2 Mo ; `ign_lidar_hd_loire_estuaire` 730 .bil (+.hdr), 730,1 Mo ; `ign_bd_ortho_loire_estuaire` 517 .jpg (+.jgw), 205,1 Mo ; `ign_bdtopo_d044` 610,0 Mo ; `ign_rge_alti_d044` 313,6 Mo ; `shom_courants_3d_loire` 60,9 Mo ; `shom_atlas_courants_2d_gascogne` 23,0 Mo ; `shom_raster_marine_loire_ouest_10m` 3 vues, `_loire_sud_10m` 2, `_saint_gildas_5m` 11 (11,3 Mo) |
| Nantes et la Loire | 7 | 0,89 Go | `ign_lidar_hd_nantes_loire` 682 .bil (+.hdr), 682,1 Mo ; `ign_bd_ortho_nantes_loire` 503 .jpg (+.jgw), 195,2 Mo ; `osm_overpass_loire_axe` et `osm_overpass_nantes_loire` 0,1 Mo ; `hubeau_maregraphes_nantes_loire` 2,1 Mo (seule la station du pont Anne-de-Bretagne a des données) ; `hubeau_debit_montjean` ; `shom_raster_marine_loire_1m` 140 vues, 6,3 Mo, sans `carte.tif` (question 103) |

La somme par port (100,65 Go) diffère du total par famille : elle compte les deux jeux de vues de Fécamp créés le 17/12, et pas l'atlas de Saint-Malo.

**Litto3D : listes corrigées** (convention vérifiée le 18/12 sur les en-têtes de dalles et le XML d'un bloc : le nom `XXXX_YYYY` d'un bloc donne son coin Nord-Ouest ; il couvre x de XXXX à XXXX+5 km et y de YYYY−5 à YYYY km, en Lambert-93). Toutes les archives sont des `.7z` non extraits, MD5 contrôlé contre le service par chaque dossier.
| Port | Produit | Blocs rangés | Taille | Non pris |
|---|---|---|---|---|
| Dunkerque | NHDF 2016-2018 | ports : 0635_7100, 0635_7105, 0640_7105, 0640_7110, 0640_7115, 0645_7105, 0645_7110, 0650_7105, 0650_7110, 0655_7105, 0655_7110 ; approches (`shom_litto3d_dunkerque_approches`) : 0620_7100, 0620_7105, 0625_7100, 0625_7105, 0630_7100, 0630_7105 (chenal de l'Ouest jusqu'à DKA), 0645_7115, 0650_7115, 0655_7115, 0660_7110, 0660_7115 (rade et chenal Est) | 13,72 + 12,15 Go | aucun : les 22 blocs que le service donne dans la boîte sont rangés |
| Calais | NHDF | 0610_7100, 0615_7100, 0620_7100 | 10,94 Go (3 à 4 Go estimés le 17/12) | option 0620_7105 |
| Boulogne | NHDF | 0590_7070, 0595_7070, 0595_7075, 0600_7070, 0600_7075 | 9,10 Go | option 0600_7080 |
| Le Tréport | NHDF | 0575_7000, 0580_7000, 0580_7005, 0585_7000 | 3,29 Go | options 0575_6995, 0585_7005, 0580_6995 |
| Dieppe | NHDF | 0555_6985, 0555_6990, 0560_6985, 0560_6990 | 3,84 Go | la bande N 6 979 540 à 6 980 000 n'a pas de bloc au service |
| Fécamp | NHDF | 0505_6965, 0505_6970, 0510_6965, 0510_6970 | 1,91 Go | — |
| Caen-Ouistreham | NHDF | 0460_6920 | 0,86 Go | 0450_6920, 0450_6925, 0455_6920, 0455_6925, 0460_6925, 0465_6920 (4,1 Go ; question 4.3) |
| Cherbourg | NHDF | 0355_6965, 0355_6970, 0360_6960, 0360_6965, 0365_6960, 0365_6965, 0370_6960, 0370_6965 | 5,20 Go | — |
| Granville | NHDF | 0350_6870, 0355_6870, 0360_6870, 0360_6875, 0365_6870 | 8,03 Go | options 0350_6875, 0355_6875 |
| Saint-Malo | Bretagne 2018-2021 | 0320_6850, 0320_6855, 0320_6860, 0325_6850, 0325_6855, 0325_6860, 0330_6850, 0330_6855, 0330_6860 (liste du 17/12, 16 blocs, corrigée) | 5,11 Go | 0315_* (option Ouest de la Grande Porte, environ 2,8 Go) |
| Roscoff | Finistère 2014 | 0185_6870, 0185_6875 | 0,68 Go | six autres blocs du niveau 13 (≈ 0,92 Go, question 59) |
| Brest | Finistère 2014 | 27 blocs, x 0120 à 0150, y 6825 à 6840, sans 0120_6825 (absent du service) ; la liste du 17/12 prenait le coin Sud-Ouest | 3,15 Go | — |
| Concarneau | Finistère 2014 | 0175, 0180, 0185 × 6770, 6775, 6780 (9 blocs) | 1,15 Go | — |
| Lorient | Bretagne 2018-2021 | 0215, 0220, 0225 × 6750, 6755, 6760 (9 blocs) | 6,56 Go | — |
| Estuaire et Nantes | aucun | aucun produit Litto3D en Loire-Atlantique (catalogue du SHOM et data.gouv.fr, lus par les deux dossiers) | — | — |

L'état de reprise du dossier de l'estuaire dit encore « convention de nom attendue de l'orchestrateur » ; son § 4 dit qu'aucun produit n'existe : c'est le § 4 qui vaut.

**Non téléchargés** : la marée Copernicus vers le Sud (section 6) ; les options Litto3D ci-dessus ; le MNT TANDEM du Pas-de-Calais (déjà au registre d'après Calais et Le Tréport) ; les Copernicus GLO-30 de contrôle de Roscoff.

## 2. Tableau des seize ports
| Port | Monde | Emprise proposée (WGS84) | Postes de commerce relevés (source) | Manœuvre | État du dossier au 18/12 |
|---|---|---|---|---|---|
| Dunkerque | livré, en base (`base_opale`, `base_flandre`) | 50°59,0′–51°05,5′ N, 1°56′–2°25′ E | 43 postes ou quais (Pub 191 § 6.22, A675 n° 1) + 4 écluses et l'écluse des Dunes | Port Ouest à marée ; Port Est à flot derrière quatre écluses ; canal des Dunes | complet ; tuiles `tuiles_niveau_13.txt` (60) et `tuiles_niveau_15.txt` (765), qui touchent le rectangle ; carte sans manque sauf le nota de la 7057 ; restent l'appariement du tableau des postes de la Pub 191 et 8 amers sans vue |
| Calais | livré, en base (`base_opale`) | niveau 13 : 50,931–51,014° N, 1,714–1,934° E | 22 (Pub 191 § 6.17, site du port) | port à marée ; bassin Carnot derrière écluse ; fort courant traversier | complet ; vues du chenal au niveau 10 prises ; restent la nota et le cartouche A de la 7258, le règlement d'exploitation scanné, le RPP introuvable |
| Boulogne-sur-Mer | livré, en base (`base_opale` et `base_opale_sud`) | 50,700–50,775° N, 1,430–1,630° E | non compté (quai de l'Europe, poste vracs, Hub-Port, terminal rouliers à trois postes, bassin Loubet) | port à marée ; bassin Loubet à flot derrière écluse ; digues submersibles ; courant 4,8 nd | complet ; carte : rien ne manque (vérifié le 18/12) ; 25 tuiles de 15 proposées ; RPP non en ligne, nota 7247 non lus, longueurs à mesurer |
| Dieppe | livré, en base (`base_dieppe`) | 49,900–49,975° N, 0,995–1,115° E | 8 quais, 8 fiches de postes (régie, livret 2024) | port à marée ; bassins à flot par pertuis sans sas ; pont tournant Colbert | complet ; tuiles calculées par `pyramide.zone_fine` (17 de 15, 12 de 13, 4 de 11, borne haute) ; carte couverte à 100 % au moins au 10 m ; notas 2 et 3 de la 7317 non lus |
| Fécamp (+ parc éolien) | livré, en base (`base_fecamp`) ; parc en base sans éoliennes | port 49,757–49,774° N, 0,317–0,388° E ; parc + 500 m 49,838–49,963° N, 0,160–0,306° E | 5 (ShipNext, Charte SMPSM ; à confirmer) | port d'échouage pour l'accès ; bassins à flot à porte ; barre ; chenal de 70 m | complet pour les sources ouvertes ; carte : eau de toutes les tuiles proposées couverte, recalage contrôlé en 9 points ; RPP introuvable, étude BEI non lue |
| Le Tréport | livré, en base (`base_dieppe`, `base_mers`, `base_baie_somme`) | anneau de 13 : 50,036–50,092° N, 1,318–1,450° E | quais Nord et Sud sans longueur | chenal et avant-port qui assèchent ; port de commerce à flot entre deux portes ; canal maritime | complet ; vue du canal jusqu'à Eu prise ; longueurs de quai à relever sur la BD ORTHO ; RPP, règlement de pilotage, remorquage non trouvés |
| Caen-Ouistreham | livré, en base (`base_caen`, `base`, `base_bessin`) | 49,175–49,360° N, 0,375–0,215° W | 21 (règlement d'exploitation du 24/06/2026) | deux écluses, canal de 7,5 milles à niveau tenu, trois ponts mobiles | complet ; tuiles de 15 calculées (`scripts\tuiles15.py`) ; positions des 21 postes à lire ; carte : rien ne manque au niveau le plus fin |
| Cherbourg | livré, en base (`base_cherbourg`) | A : 49°36,9′–49°42,3′ N, 1°44,1′–1°32,5′ W (B jusqu'à 49°45,0′ N) | 10 (Pub 191 § 4.33) + 5 au Homet et le bassin du Commerce à part | eau profonde, sans écluse (sauf bassin du Commerce) ; port militaire au milieu | complet pour la lecture ; tuiles de 15 provisoires (`# ESTIME`) ; postes du plan à rattacher, RPP scanné à lire |
| Granville | hors du monde livré, dans la région | niveau 13 : 48,807–48,865° N, 1,714–1,538° W | 5 numérotés (2 à 6) + poste 1 (RPP 2026) | marnage de 13 m ; avant-port qui assèche ; bassin à flot à porte | préparation finie ; 9 tuiles de 15 ; vues complémentaires de la carte (`_2`, 57 % de la boîte au 1 m) ; longueurs poste par poste et numéro de carte non trouvés |
| Saint-Malo | hors du monde livré, dans la région, sans base | niveau 13 : 48,604–48,720° N, 2,153–1,978° W | 49 positions `shom_ports` sans longueur (BDML 2021) | bassins à flot derrière l'écluse du Naye ; PMVE 12,2 m ; travaux au Naye | complet ; carte : 0,1 % des niveaux 15 et 13 sans vue ; 20 tuiles de 15 ; cinq PDF de `bretagne.bzh` derrière un anti-robot |
| Roscoff-Bloscon | hors du monde livré, dans la région, sans base | niveau 13 : 48°42,5′–48°45,6′ N, 4°06,0′–3°55,8′ W | 5 (RPP du 20/02/2020) | port à marée en eau profonde, sans écluse ; chenal d'approche obligatoire au 22° | complet ; toute la boîte du niveau 13 a une vue de la carte |
| Brest | hors du monde ; bande au Sud de 48°18′ N | 48°16′–48°24′ N, 4°49′–4°25,5′ W | 25 lignes (Pub 143, BrestPort, DIOL) ; `shom_ports` en compte 45 avec la base navale | goulet non dragué, courant 4,7 nd ; Rade Abri partagée avec le port militaire | complet pour la lecture ; tuiles « emprise seule » ; « 5-Tanker » non appariés ; carte non prise au Sud de la rade (section 8) ; RPP, zones réglementées 2024, remorquage non obtenus |
| Concarneau | au Sud de la région (47 km) | 47°48,2′–47°53,6′ N, 3°58,5′–3°53,0′ W | 0 officiel ; 6 quais lus sur la carte ; 8 d'un agrégateur non daté | port à marée sans écluse ; passage de Lanriec dragué à 3 m | complet ; tuiles exactes par `pyramide.zone_fine` ; rectangle couvert au niveau 9 ; règlement et plan derrière un anti-robot |
| Lorient | au Sud de la région (59 km) | 47,636–47,760° N, 3,462–3,312° W | 14 au tableau de la Pub 143 (3 de commerce positionnés par le SHOM) | port à marée ; goulet à 3,8 nd ; anomalie magnétique 15 à 20° | complet ; tuiles de 15 provisoires ; passes Ouest et Sud au niveau 10 au-delà des 6 vues ; positions de l'appontement pétrolier, de la gare maritime et de la passerelle ro-ro manquent |
| Estuaire de la Loire | au Sud de la région (115 à 143 km) | polygone de 10 sommets, 46°59′–47°20,5′ N, 2°41′–2°01′ W | 29 de lieu établi + 3 non établis (Pub 143, plan du port 2020) | chenal dragué de 25 milles ; bassins à flot à écluses ; forme-écluse Joubert ; jusant jusqu'à 6 nd | complet ; liste des tuiles de 15 ; hors des vues : terre ou liserés de moins de 1 km² ; RPP non trouvé |
| Nantes et la Loire | au Sud de la région (124 km) | x LM 448 200 à 481 600, environ 47°10,7′–47°19,3′ N, 2°01,0′–1°34,6′ W | 25 (S-WiNG) | fleuve à marée de 35 km, crème de vase, débit variable | complet ; 58 tuiles de 15 proposées (demi-largeur du fleuve `# ESTIME`) ; aucun bloc Litto3D sur la bande (28 noms sondés au service, 404) ; carte d'ETDEL `15-Rhuys-Noirmoutier` vérifiée sur toute la bande ; postes de Haute-Indre et de Chantenay non situés ; RPP 2019 scanné non lu |

## 3. Ce qui manque partout ou souvent
**Règlements particuliers de police introuvables ou non lus**
- Introuvables en ligne : Calais et Boulogne (RPP commun, arrêté des 19-20/12/2018), Fécamp (SMPSM), Le Tréport, Lorient, Brest, estuaire de la Loire (arrêté du 07/02/2019).
- Scannés, sans texte, non lus ou lus en partie : Cherbourg, Nantes (le même RPP 2019 que l'estuaire), Calais et Boulogne (règlement d'exploitation de 34 pages). Lus en image : Dunkerque, Caen, Roscoff. Lu au texte : Dieppe, Granville (RPP 2026).

**Sites qui bloquent les robots (non contournés)** : `bretagne.bzh` et `ports.bretagne.bzh` (Saint-Malo, Concarneau, Brest, Lorient) ; `patrimoine.bzh` (Saint-Malo, Concarneau). Pour Concarneau, le dossier propose qu'ETDEL dépose les PDF lui-même (question 69).

**Notas et cartouches des cartes non lus** : 7057 (Dunkerque), 7258 et son cartouche A (Calais), 7247 (Boulogne), 7317 notas 2 et 3 (Dieppe : point clé de la question 20), 7249 (Concarneau), nota 3 de la 7399 (Brest), nota de la « profondeur entretenue 4,7 m » (Nantes), nota 2 du bassin de Granville. Numéros ou échelles de cartes non établis : Granville, Roscoff, carte du fleuve à Nantes.

**Longueurs de quai et positions de postes** : sans longueur publiée à Boulogne (hors Pub 191), au Tréport, à Granville (postes 2 à 6), à Saint-Malo, à Concarneau ; positions absentes d'OSM à Caen ; S-WiNG laisse profondeur et position vides à Nantes ; Lorient : appontement pétrolier, gare maritime, passerelle ro-ro. À mesurer sur la carte assemblée ou la BD ORTHO. Zones d'évitage non chiffrées : Dunkerque (Port Ouest), Boulogne, Dieppe, Fécamp, Le Tréport, Saint-Malo, Brest, Lorient.

**Remorquage** : nombre et puissance non trouvés à Calais, Boulogne, Dieppe, Fécamp, Le Tréport, Cherbourg, Brest, Lorient, estuaire, Nantes ; Granville et Roscoff : rien dans les sources.

**Tuiles** : toutes les listes sont à refaire sur le contour du maître, une fois validé par ETDEL. Brest reste « emprise seule » ; Cherbourg et Lorient ont une liste provisoire ; Nantes propose 58 tuiles de 15 (`# ESTIME`) ; Dunkerque liste les tuiles qui touchent son rectangle ; Calais : non vérifié ici.

**Vues de la carte du SHOM encore dues** (navigateur, pas des téléchargements) : Brest (Sud de la rade à l'Est de 142 000 Lambert-93, section 8 ; Nord-Ouest du Conquet au niveau 8 seulement), Lorient (passes de l'Ouest et du Sud au niveau 10), Fécamp (bande de 2 M autour du parc, si ETDEL la retient), Saint-Malo (Ouest de 318 734 Lambert-93, si l'option de la Grande Porte est prise), Concarneau (niveau 8 jusqu'aux Glénan pour la base, question 68), Calais (niveau 10 au Nord et à l'Ouest du chenal, question 4.3). Les jeux de vues du 17/12 sont au registre (section 1).

**Lectures restées à faire faute d'outil** (rendu de PDF en image, reconnaissance de caractères) : MBTiles d'ETDEL non ouvertes partout ; étude BEI de Fécamp ; RPP scannés de Cherbourg et de Nantes ; plans annexés au RPP de Dieppe.

## 4. Questions pour ETDEL
### 4.1 Cotes de ses maquettes contredites par une autre source (à lire en premier)
| Port | Valeur d'ETDEL (maquette) | Autre source | Écart | Défaut proposé par le dossier |
|---|---|---|---|---|
| Dieppe, bassins de Paris et du Canada | fond −12,45 m IGN69, « 8 m sous le ZH » (pied de porte au même niveau) | souilles de la régie 0,00 à −2,00 m CM, soit −4,45 à −6,45 m IGN69, confirmées par les tables de tirant d'eau et l'Avis aux capitaines de juin 2024 ; radier du pertuis −2,60 m CM (−7,05 m IGN69) | environ 7 m | sa cote gardée jusqu'à sa réponse ; si la carte 7317 montre que les « 8 m » sont pris sous le plan d'eau, souilles de la régie (q. 20) |
| Dieppe, avant-port | postes à 6 m (carte 2025) | régie : souilles −7,00 m (Lalitte) et −7,50 m (Avenir) | 1 à 1,5 m | sa cote, écart signalé (q. 24) |
| Granville, bassin à flot | fond −4,95 m IGN69 = 1,67 m au-dessus du ZH, **déduit** (Findaport + 1 m), non mesuré ; plan d'eau +3,55 m | Pub 191 : fond à quai vers 5,2 à 5,9 m au-dessus du ZH ; carte : 4,7 à 5,5 m dans le bassin | 3,5 à 4 m | sondes de la carte, la maquette pour les murs, arases et portes ; plan d'eau +3,55 m `# ESTIME` (q. 46) ; portes : maquette PM ± 1 h 30 (RPP 2016), RPP 2026 PM ± 1 h 45, retenu |
| Boulogne, poste roulier du Hub-Port | 7 m (non distingué de la darse) | carte 7247 : 9,0 m | 2 m | 9,0 m d'après la carte, maquette inchangée pour le reste (q. 18) |
| Le Tréport, port de commerce et chenal | 4,5 m et 1,5 m sous le ZH (−9,03 et −6,03 m IGN69) | dossier de dragage 2025 : cotes d'objectif 0,5 et 0,8 m CM, sans signe, plutôt au-dessus du ZH ; Pub 191 : l'approche assèche de 2 m ; seuil de porte à +2 m CM (Pub 191, SeaRates), absent de la maquette | environ 5 m et 2,3 m si les cotes sont au-dessus du ZH | sa cote, écart au journal des écarts (q. 35) ; seuil à +2,0 m CM = −2,53 m IGN69 (q. 33) |
| Caen-Ouistreham, bief et fond | bief +3,65 m IGN69 (LiDAR) ; fond −5,85 m IGN69 | règlement d'exploitation 2026 : 7,80 m CM = +3,72 m IGN69 ; carte et Pub 191 : fond −6,08 m IGN69 | 7 cm ; 23 cm | bief : **7,80 m CM, pas sa cote** (q. 36) ; fond : sa cote, écart noté (q. 37) |

Écarts de même nature, moindres ou déjà tranchés par la règle : Calais, bassin Henri-Ravisse à 9,0 m partout dans la maquette contre quai dragué à −12 m (CPDP 2009) et 12,5 m (Pub 191) (q. 8) ; Dunkerque, fonds « estimé » de la maquette (Freycinet 10,0 m, darse 6 12,0 m) et avant-port Ouest à fond unique de 15 m (q. 6), niveau des bassins « 5,30 m CM » sans référence dite (q. 4) ; Cherbourg, fonds de la maquette faits sans carte (EMODnet, estimés) : « à ne pas reprendre » ; digues de l'Est, du Homet, des Flamands restituées à +5,55 m (médiane, non mesurée) (q. 45) ; Fécamp, avant-port à 1,5 m sous le ZH (maquette) contre 3 m entretenus pour les CTV (Maritime Journal 2020), à trancher sur la carte.

### 4.2 Questions du 17/12, par port (défaut entre parenthèses)
**Dunkerque**
1. Bords Ouest DKA ou Dyck, Est 2°25′ E ou E12 et Zuydcoote ? (DKA et 2°25′ E ; Dyck, E12 et Zuydcoote en base.)
2. Écluses : sas navigables ou bassins à niveau fixe ? (Sas CdG, Watier et Trystram navigables ; Mardyck et écluse des Dunes en décor.)
3. Port d'échouage, plaisance, canal des Dunes, canaux intérieurs ? (Décor.)
4. Niveau des bassins du Port Est, « 5,30 m » sans référence ? (5,30 m au-dessus du ZH, 2,61 m IGN69, à confirmer.)
5. Un maître ou deux ? (Deux jointifs, limite vers 2°14′ E.)
6. Fonds « estimé » de la maquette ? (Fonds de la 7057, maquette en contrôle ; sa cote de dragage prime s'il la connaît.)

**Calais**
7. Maquette v6.1 comme source des cotes ? (Fonds « documentés » = cote d'ETDEL ; ouvrages en contrôle, LiDAR HD faisant foi ; fonds « estimés » écartés.)
8. Quai en eau profonde du bassin Henri-Ravisse ? (Souille au pied du quai Nord à la cote de la carte, sinon −12 m de la CPDP ; reste du bassin à 9,0 m.)
9. Bord Sud sur le canal de Saint-Omer ? (Traversée admise.)
10. Tuiles de 15 toutes à terre ? (Gardées au 15 si l'urbanisme visible les porte, sinon au 13.)
11. Ancien terminal d'aéroglisseurs et digue TAAF ? (Base seulement.)
12. Bassin Carnot à régime propre ? (Commerce, simulé ; d'ici aux plans d'eau, portes fermées.)

**Boulogne-sur-Mer**
13. Limite Nord jusqu'à la bouée Bassure de Baas ? (Non, 50,775° N.)
14. Bassin Napoléon ? (Décor.)
15. Maquette v1.2 pour les quais, digues et portes ? (Oui ; fonds de la carte 7247.)
16. Écarts Pub 191 / carte (chenal, Loubet, quai de l'Europe) ? (Carte 7247 pour les fonds ; longueurs mesurées sur la carte.)
17. Litto3D, environ 9 Go ? (Les 5 blocs, pris le 18/12 ; 0600_7080 seulement si la q. 13 est oui.)
18. Poste roulier du Hub-Port, 7 m ou 9 m ? (9,0 m d'après la carte.)

**Dieppe**
19. Emprise jusqu'à DI ou jusqu'au pilote vers 49,95° N ? (Jusqu'à DI, 11/1029/694 monté au 11.)
20. Fonds des bassins à flot (voir 4.1) ? (Sa cote tant qu'il n'a pas répondu ; souilles de la régie si la carte montre une autre référence.)
21. Régime du bassin à flot ? (« Écluse » : marée portes ouvertes, tenu au niveau atteint à PM + 1 h ; +2,75 m du LiDAR en contrôle.)
22. Pont Colbert ? (Ouvert pour le navire joué, heure prise dans un créneau ; pont mobile à la feuille de route.)
23. Navire maximal des essais ? (Celui de la régie : 160 × 24 m, 9,00 m, accostage cap au Nord au-delà de 140 m.)
24. Avant-port, souilles de la régie ou 6 m ? (Sa cote, écart signalé.)

**Fécamp et parc**
25. Parc : + 500 m ou bande de 2 M ? (+ 500 m, 24 tuiles de 13.)
26. Éoliennes au 15 ? (Non ; fondation en objet de contact sur le 13.)
27. Route du port au parc en base ? (Oui.)
28. Bassin Bérigny en décor ? (Oui.)
29. Porte du Freycinet : PM − 2 h 30 à PM + 0 h 45 ou PM − 2 h à PM ? (EIB, à confirmer.)
30. Avant-port navigable pour le navire de service, par dérogation ? (Oui, entre le chenal et les pontons de la base ; le reste en décor.)

**Le Tréport**
31. Poste de commerce sur le canal maritime ? (Non, décor derrière la porte Est.)
32. Canal jusqu'à Eu au 13 ou au 15 ? (Au 13, comme Tancarville ; 6 tuiles de 15 et 5 de 13.)
33. Seuil de la porte du port de commerce ? (+2,0 m CM, −2,53 m IGN69.)
34. Zone d'attente à 3 milles NW ? (Base.)
35. Fonds du port de commerce et du chenal (voir 4.1) ? (Cote de la maquette, écart au journal.)

**Caen-Ouistreham**
36. Niveau du bief ? (7,80 m CM = +3,72 m IGN69 ; relèvement à 8,00 m non joué.)
37. Fond du canal et des bassins ? (Sa cote, −5,85 m IGN69.)
38. Emprise au Nord ? (49,36° N, sans le chenal d'approche contrôlé ni la zone d'attente des pétroliers.)
39. Ponts mobiles ? (Ouverts en permanence ; Colombelles actuel, passe de 30 m.)
40. Écluses ? (Portes figurées, sas joué à niveau de la mer ou du canal selon les portes.)

**Cherbourg**
41. Bassin du Commerce, accessible à 110 m ? (Décor, réversible, barrière à la porte.)
42. Cinq postes au Sud de la digue du Homet ? (Décor avec le port militaire.)
43. Emprise A ou B ? (A.)
44. Poste pétrolier de Querqueville au 15 ? (Oui.)
45. Couronnements de digues de la maquette ? (Seulement ceux relevés au LiDAR : Querqueville +5,50, Centrale +5,95 m IGN69.)

**Granville**
46. Fond du bassin à flot (voir 4.1) ? (Sondes de la carte ; maquette pour murs, arases, portes ; plan d'eau +3,55 m `# ESTIME`.)
47. Approches jusqu'au Videcoq ? (Oui.)
48. Port de Hérel au 15 ? (Oui.)
49. Extension de la base ? (Bande côtière de Carteret à la baie du Mont-Saint-Michel, en lien avec Saint-Malo.)

**Saint-Malo**
50. Grande Porte, deux tuiles de 13 de plus ? (Oui ; coût : blocs Litto3D `0315_*`, environ 2,8 Go, et vues de la carte à l'Ouest de 318 734 Lambert-93, non pris au 18/12.)
51. État du port : carte ou projet du Naye ? (La carte ; poste 1 tel que dessiné.)
52. Niveau tenu des bassins ? (Cote d'ETDEL, sinon `# ESTIME` d'après le LiDAR HD.)
53. Écluse du Naye : dimensions de la Pub 191 ? (Oui, 154 × 24 m, seuil 1,7 m, contrôlées sur le plan.)
54. Rance et barrage ? (Décor, sans effet sur le courant ; lâchers de l'usine notés.)
55. Anse des Bas-Sablons et Dinard ? (Décor.)

**Roscoff-Bloscon**
56. Base de la Bretagne d'abord ? (Oui, Roscoff après l'extension de la base vers l'Ouest.)
57. Chenal d'approche obligatoire ? (Coupé à 48°45,6′ N ; sinon prolongé à 48°52′ N.)
58. Ferry 215 m au-delà des 150 m publiés ? (Port construit tel que décrit ; l'essai est à sa décision.)
59. Litto3D ? (Deux blocs, 679 Mo, pris le 18/12 ; les six autres sur demande.)

**Brest**
60. Bord Sud ? (48°16′ N, région étendue au Sud.)
61. Bord Ouest ? (4°49′ W ; chenal du Four et Iroise en base.)
62. Goulet et Avant Goulet ? (Au 13 en entier ; Petit et Grand Leac'h, Toulinguet en base.)
63. Bassins 1 à 4 ? (Bassin 3 de commerce ; 1, 2 et 4 en décor, à revoir sur le plan.)
64. Port militaire, Château, Moulin Blanc, Sud de la rade ? (Décor, barrière invisible.)
65. Formes de radoub ? (Décor, porte fermée.)
66. Elorn et Aulne ? (Décor, hors du rectangle.)

**Concarneau**
67. Rectangle suffisant ? (Oui ; chenaux obligatoires et embarquements des plus de 6 000 UMS en base.)
68. Vues de la carte au niveau 8 jusqu'aux Glénan ? (Oui, par la session du secteur ; les bandes au niveau 9 sont faites depuis le 18/12.)
69. Règlement ou plan du port fournis par ETDEL ? (Postes tirés de la carte, l'agrégateur en repère.)

**Lorient**
70. Le Rohu dans la zone fine ? (Oui, au 15.)
71. Kéroman ? (Grand Bassin de commerce au 15, le reste en décor.)
72. Port-Tudy et côte Nord de Groix ? (Au 13, en décor.)
73. Litto3D, environ 9 Go ? (Réglée : 9 blocs pris le 18/12, 6,56 Go.)
74. Anomalie magnétique de la passe ? (Ignorée, notée à la fiche.)

**Estuaire de la Loire**
75. Jonction avec Nantes à 2°01,0′ W ? (Convenue entre sessions, à valider.)
76. Chenal du Nord ? (Hors zone sauf son raccord à la passe des Charpentiers.)
77. Bords qui coupent la côte (P6 à P10) ? (Gardés s'ils ne tombent sur aucune digue, sinon déplacés en pleine eau.)
78. Extension de la région au Sud ? (46°55′ N, Ouest inchangé ; voir 4.3 pour la limite de 47°00′ N.)
79. Forme-écluse Joubert ? (Navigable comme écluse ; formes A, B, C en décor.)
80. Porte amont de Joubert en travaux ? (État normal, sans pont provisoire.)
81. Ordre interne ? (Un maître ou des maîtres jointifs Saint-Nazaire, Montoir, Donges.)
82. Parc éolien du Banc de Guérande ? (Obstacles et amers d'après le SHOM s'ils y sont, sinon hors zone.)
83. Débit de la Loire ? (Scénarios Copernicus tels quels, limite dite.)

**Nantes et la Loire**
84. Extension de la région jusqu'à 47°10′ N ? (Le dossier de Nantes la note tranchée : limite Sud de la région à 47°00′ N, d'après un message de l'orchestrateur du 18/12/2026.)
85. Limite aval à x 448 200 ? (Oui.)
86. Limite amont à x 481 600 ? (Oui ; Aiguillon et quais du centre en décor.)
87. Régime du fleuve ? (Débit moyen à Montjean, `# ESTIME`.)
88. Profondeur du chenal ? (La carte, 4,7 m.)
89. Pont de Cheviré ? (Pont fixe, hauteur libre de la carte.)

Doublons : 75 et 85 sont la même question.

### 4.3 Questions ajoutées le 18/12 (défaut entre parenthèses)
90. **Calais** : pousser les vues de la carte au niveau 10 au Nord et à l'Ouest du chenal ? (Non, le niveau 7 des approches suffit pour l'anneau de 13.)
91. **Caen-Ouistreham** (question 6 du dossier) : Litto3D, le seul bloc `0460_6920` ? (Oui, pris ; `0460_6925` et `0465_6920` seulement si le chenal dragué jusqu'aux bouées 1 et 2 sort du bloc rangé, à lire sur la carte assemblée.)
92. **Cherbourg** (6) : le trou de la BD ORTHO sur les enceintes militaires convient-il ? (Oui, l'arsenal reste un décor générique.)
93. **Cherbourg** (7) : les six vues Commons du fort de Querqueville, que la BD TOPO classe en enceinte militaire, sont-elles à garder ? (Gardées, signalées, non employées avant la réponse.)
94. **Cherbourg** (8) : la liste provisoire des tuiles de niveau 15 ? (À valider avec l'emprise.)
95. **Brest** (8) : les « 5-Tanker 1, 2, 3 » de la Pub 143 (430 m continus) : poste Sud de QR5 ou appontement des liquides du môle des 5e et 6e bassins ? (QR5 Sud.)
96. **Brest** (9) : à 4°25,5′ W, le bord Est coupe le chenal de l'Elorn au Sud du Moulin Blanc ; le laisser ainsi ou le pousser à l'Est ? (Le laisser, l'Elorn n'ayant aucun port de commerce dans les sources lues ; avec l'anse du Moulin Blanc au niveau 15, deux colonnes de tuiles de plus.)
97. **Brest** : prendre ou non la carte publique du SHOM au Sud de la rade à l'Est de 142 000 Lambert-93 (île Longue, Lanvéoc) ? (Non prise ; section 8.)
98. **Brest** : la frange Est du château de Brest (préfecture maritime) dans les dalles LiDAR HD et BD ORTHO, qui commencent à x 146 000 Lambert-93 ? (Rien effacé ; section 8.)
99. **Lorient** : garder les vues de la carte qui montrent le port militaire (`shom_raster_marine_lorient_1m_marges`, vues 22, 24, 34, 44, 45) ? (À trancher avant l'inscription au registre ; section 8.)
100. **Estuaire** (6.10) : limite Sud de 47°00′ N ; l'emprise proposée descend à 46°59,0′ N pour prendre la bouée S-N1 (47°00,1′ N) avec 1,1′ de marge. (Emprise laissée telle quelle ; ramenée à 47°00′ N si ETDEL tient sa limite, S-N1 étant alors à 0,1′ du bord.)
101. **Dieppe, Fécamp, Granville** : sort des dossiers de sémaphores rangés (section 8).
102. **Lorient** : `tour_de_la_decouverte`, tour dans l'arsenal vue depuis un parc public (section 8).
103. **Nantes** (8) : carte de la Loire tirée de la carte d'ETDEL `15-Rhuys-Noirmoutier` (niveau 17, toute la bande) plutôt que des vues RasterMarine (`shom_raster_marine_loire_1m`, couloir de 1 km qui n'atteint pas toujours la rive Nord ; `carte_shom` n'assemble pas un couloir en diagonale) ? (La carte d'ETDEL par `carte_mbtiles`, les vues en contrôle.)
104. **Nantes** (9) : les 58 tuiles de niveau 15 proposées (Haute-Indre et Chantenay non situés) ? (Oui, complétées quand le maître situera les deux postes.)
105. **Nantes** (10) : marée du fleuve, Hub'Eau n'ayant de données qu'au pont Anne-de-Bretagne ? (Caler `fleuves.json` sur la RAM du SHOM : Cordemais, Le Pellerin, Chantenay ; contrôle à Nantes.)
106. **Nantes** (7, à savoir, pas une question) : par la règle du § 7.5.2, tout le fleuve de Donges à Trentemoult est simulé ; rien n'est coupé sans décision d'ETDEL.

## 5. Écarts à la procédure (§ 7.8.1)
- **Étape 2 seulement.** L'étape 1 (fiche de zone `config/zones/<zone>.toml`, contour du maître validé par ETDEL) n'existe pour aucun port. Les téléchargements ont été faits sur les boîtes des tuiles listées à la préparation ; si le contour validé déborde, un complément sera à prendre.
- **Téléchargement hors des outils du dépôt.** Les outils du dépôt exigent une fiche de zone (ou une table écrite dans leur code), et rien ne devait s'écrire dans le dépôt : les jeux ont été tirés par des scripts hors dépôt rangés dans `preparation\<port>\scripts\` (plusieurs réemploient `obtenir`, `georeferencer` et `pieces` de `outils/monde_socle/telecharger.py` sans les modifier). Colonne `script` des seize `registre_propose.csv` : `hors dépôt : preparation/<port>/scripts/<fichier>`, vide pour les vues de la carte prises au navigateur. Chaque jeu est **à repasser par l'outil du dépôt quand la fiche de zone existera**. Commandes et boîtes exactes : § 4 de chaque dossier.
- **Noms de jeux non homogènes** d'un port à l'autre, notés, non renommés : `ign_ortho20_<port>` (Boulogne, Concarneau, et l'ancien `ign_ortho20_calais`) et `ign_bd_ortho_<port>` (les autres) ; `ign_bdtopo_port_<port>` (Dunkerque, Boulogne, Dieppe, Fécamp, Cherbourg, Brest, Concarneau) et `ign_bdtopo_<port>` (Le Tréport, Caen, Granville, Saint-Malo, Roscoff, Lorient) ; `shom_litto3d_caen` pour Caen-Ouistreham ; `ign_lidar_hd_calais_extension` ; `shom_atlas_courants_2d_golfe_normand_breton` est un nom de ligne dont le fichier est rangé dans le dossier `shom_atlas_courants_2d`.
- **Grilles et fichiers d'appui différents** : LiDAR sans `.hdr` à Boulogne, à Calais (extension), à Concarneau et à Saint-Malo ; orthophoto sans `.jgw` à Boulogne, à Calais et à Concarneau. L'orthophoto de Boulogne est en dalles de 1 km comptées en degrés depuis le coin Sud-Ouest : l'outil du dépôt (grille fixe Lambert-93) ne la reprendra pas telle quelle. Grille de Concarneau : non vérifiée. Caen, Lorient et Nantes disent suivre la grille et les noms de l'outil.
- **Boîtes plus larges que prévu** : LiDAR et BD ORTHO pris mer comprise à Dieppe, Roscoff, Saint-Malo (255 dalles contre ≈ 100) et Cherbourg (75 km²) ; Caen 1,7 Go de LiDAR contre 0,4 à 0,5 Go estimés. LiDAR au pas de 1 m et non 0,5 m à Concarneau (volume).
- **Archives Litto3D non extraites** : contenu terre/mer non vu. Archives très petites, à regarder en premier : Boulogne `0590_7070` (1,2 Mo), Fécamp `0510_6965` (1,8 Mo), Cherbourg `0355_6970` (1,9 Mo), Brest `0135_6840` (2,3 Mo), Dieppe `0555_6990` (2,8 Mo), Cherbourg `0360_6960` (13,9 Mo, Petite Rade).
- **Vues de la carte du SHOM du 18/12 : assemblage et recalage pas faits partout.**
  - Assemblées par `carte_shom` (`carte.tif`) : Calais `_chenal_1m` (vue d'ensemble regardée, pas de recalage dit) ; Dieppe `_abords_1m` et `_sud_10m` (raccord regardé ; recalage sur les feux non refait, fait le 17/12 sur les vues voisines à 2 m près) ; Fécamp `_1m` et `_parc_10m` (recalage contrôlé en 9 points du Balisage, chacun à un pixel près) ; Granville `_1m_2` et `_10m_2` (joint contrôlé ; recalage non refait) ; Le Tréport `_canal_5m` (dossier `controle\` présent, contenu non vérifié ici) ; Saint-Malo, huit jeux (planches de `_rade_nord_1m` et `_rade_dinard_1m` sur les feux d'OSM, à 10 à 20 m : à refaire sur `shom_balisage` ; les autres sans planche) ; Roscoff `_ouest_10m` et `_ouest_2m5` (planche : feu du Houlographe et phare de Batz sur leur symbole) ; Brest, trois jeux (planches `controle\planche.png`) ; Concarneau `_bandes_2_5m` et `_cap_coz_1m` (raccord contrôlé à pleine résolution, tient lieu de recalage : pas de vignettes sur les feux) ; Lorient `_1m_marges` (vue d'ensemble) et `_1m_passes` (sans image de contrôle) ; estuaire, trois jeux (vignettes sur les feux et balises d'OSM, à 1 ou 2 pixels).
  - **Non assemblé** : Nantes `shom_raster_marine_loire_1m` (140 vues au niveau 10, sans `carte.tif`) : `carte_shom` refuse une boîte couverte à moins de moitié, ce qui est le cas d'un couloir en diagonale. Le dossier propose la carte d'ETDEL à sa place (question 103).
  - Le `carte.tif` de `shom_raster_marine_dieppe_abords_1m` lit les vues d'un autre jeu par des chemins `../` : si `shom_raster_marine_dieppe_1m` est déplacé, il ne se refait plus.
- **Marée Copernicus du Sud non téléchargée** (aucun port ; section 6, action 1).
- **Pas de `source.toml`** dans plusieurs dossiers téléchargés (Caen, Brest, Lorient, Nantes, Dieppe, Granville… : la source et la boîte sont dans `registre_propose.csv` et au § 4 du dossier).

## 6. Couverture des jeux communs et actions au retour
Contrôle en lecture seule fait le 18/12/2026 pour l'extension Granville–Ouessant–Loire, sur les jeux communs du registre, par lecture des fichiers.

**Boîtes de contrôle** (WGS84) : (a) 48°18′–49°00′ N, 5°15′–1°24′ O ; (b) 47°33′–48°18′ N, 5°15′–3°00′ O ; (c) 47°00′–47°33′ N, 3°00′–1°27′ O. Brest (48°23′ N) et Ouessant sont dans (a) ; la coupure se fait à 48°18′ N, limite Sud de la région.

| Jeu | Emprise lue dans les fichiers | a | b | c |
|---|---|---|---|---|
| `shom_balisage` (GPKG) | France et outre-mer, révision du 17/06/2026 ; feux : 645 en a, 382 en b, 497 en c | couvert | couvert | couvert |
| `shom_epaves` (CSV) | France et outre-mer ; épaves 380 / 486 / 119, obstructions 1 061 / 368 / 70 | couvert | couvert | couvert |
| `shom_ram` (CSV) | 446 sites, dont 49 / 29 / 18 dans les zones (39 / 25 / 16 rattachés à l'IGN69) ; en c : Saint-Nazaire, Montoir, Cordemais, Le Pellerin, Nantes (Chantenay) | couvert | couvert | couvert |
| `shom_homonim_atlantique(_nm)` | 6,0° O–5,85° E, 43,25–52,9° N, maille 0,001° ; données vues en rade de Brest, à Concarneau, en rade de Lorient, à Saint-Nazaire, à Paimbœuf et à Cordemais ; aucune au Pellerin ni à Nantes | couvert | couvert | partiel : Loire jusqu'à Cordemais |
| `msi_nga` Pub 191 | Granville 16 mentions, Saint-Malo 22, Roscoff 16, Ouessant 74 ; Lorient 0 | couvert | absent | absent |
| `msi_nga` Pub 143 | Ouessant 35, Brest 92, Concarneau 8, Lorient 19, Nantes 12, Donges 12 ; Granville, Saint-Malo et Roscoff 0 | absent | couvert | couvert |
| `msi_nga` Pub 114 | texte de la PDF codé, extraction ratée (Cherbourg 1, Roscoff 1) | non vérifié | non vérifié | non vérifié |
| `osm_overpass_manche` | 18 boîtes écrites dans le code (`_SUD` de 48,3 à 51,3) ; nœuds seamark de 48,300 à 51,300° N ; 1 445 en a, 0 en b et c | couvert jusqu'à 48°18′ | absent | absent |
| `osm_overpass_etendue` | Anglo-Normandes, Angleterre, Zeebruges ; 98 nœuds seamark en a (îles) | îles seulement | absent | absent |
| `ign_lidar_hd_amers` | 6 274 fichiers, 43,0–51,09° N, 5,15° O–5,79° E ; a 1 820 fichiers (1 449 pleins, 360 vides) ; b 862 (786 / 72) ; c 744 (504 / 240) | couvert | couvert | partiel : 32 % des fichiers sans donnée |
| `ign_bdtopo_amers` | 2 762 fenêtres, même emprise ; objets : a 12 473 (140 fenêtres vides) ; b 6 011 (106) ; c 5 672 (50) | couvert | couvert | couvert |
| `ign_rge_alti_manche_25m` | 213 dalles, centres de 48,28 à 50,86° N et de 5,19° O à 2,79° E ; 114 en a, 3 en b (au Sud de Brest), 0 en c ; `_base` et `_baie_de_seine` sont à l'Est de 1,93° O | couvert | partiel : Brest seul | absent |
| `copernicus_dem_glo30_manche` | 5 dalles : N48 W003, N49 W002, N49 W003, N49 W007, N51 E002 ; manquent N48 W002, W004, W005, W006 | partiel : 3° O–2° O | absent | absent |
| `emodnet_bathymetrie_*` | ouest : 6,5–5,99° O, 48,3–50,3° N (à l'Ouest d'Ouessant) ; les autres extraits sont en Angleterre, en Flandre et au Pas-de-Calais | absent | absent | absent |
| `copernicus_maree` | les `.nc` ne sont pas ouverts (pas de lecteur NetCDF dans le `.venv`) ; la grille dérivée `maree/ZH.json` s'arrête à 48,17–48,22° N ; l'extraction a pris `[emprise]` de `region_manche.toml` (Sud 48,3) ; port le plus au Sud de `ports.json` : Tinduff, 48,34° N | couvert | frange Nord seulement | absent |
| `shom_atlas_courants_2d` (au registre : baie de Seine, Pas-de-Calais) | aucun dans les zones | absent | absent | absent |
| `noaa_wmm2025` | modèle mondial, 2025.0–2030.0 | couvert | couvert | couvert |

Atlas de courants présents sur le disque (boîtes lues dans le XML des archives, sans extraction) : Golfe normand-breton, 3,50–1,44° O, 48,47–50,10° N, maille de 500 m ; Bretagne Nord, 4,22–3,50° O, 48,60–50,10° N ; Gascogne, 7,76–0,99° O, 43,25–48,50° N, maille de 2 km. Aucun atlas lu ne couvre l'Iroise, ni Brest à une maille fine ; l'existence d'un produit du SHOM pour elles n'est pas vérifiée.

**Actions au retour, par ordre d'utilité**
1. **Marée Copernicus, décision d'ETDEL.** Elle ne s'obtient pas sans compte : l'en-tête de `outils/monde_socle/maree_telecharger.py` demande un compte Copernicus Marine gratuit, et c'est ETDEL qui se connecte lui-même (`uvx --python 3.13 copernicusmarine==2.5.1 login`), comme pour le jeu du 10/11/2026. S'il accepte : descendre `[emprise].sud` de `config/region_manche.toml` à 47,0 ; relancer l'outil, qui garde les journées VE et ME de `maree/journees.toml` (`--overwrite` refait les quatre `.nc`, donc toute la grille `maree/*.f32` et `*.json` est à refaire ensuite) ; refaire `ports.json` par `maree_reelle.py`.
2. **OSM Overpass au Sud.** `_SUD` et `_OUEST` sont écrits dans `telecharger.py` (lignes 147–148 et 157). Ajouter des lignes sous un nouveau nom de jeu (par exemple `osm_overpass_bretagne_sud`, 47,0–48,3° N, 6,5–1,4° O) plutôt que modifier `osm_overpass_manche`, sinon son empreinte et le contrôle table/registre cassent.
3. **RGE ALTI 25 m au Sud de 48,28° N.** Étendre `dalles_25m` de `config/dalles_rge_alti_manche.toml`, ou créer un jeu nouveau pour garder l'empreinte de `ign_rge_alti_manche_25m`.
4. **Copernicus DEM GLO-30.** Manquent N48 W004, W005 et W006, et N47 W002, W003 et W005 (N47 W004 est pris pour Concarneau, N48 W002 pour Granville, le 18/12). Il suffit d'ajouter des lignes `copernicus_dem_glo30_*` sur le modèle de la ligne 154 de `telecharger.py`.
5. **Fonds au-delà de HOMONIM.** La Loire du Pellerin à Nantes n'a aucun fond ouvert lu : il faudra la carte du SHOM, le C3D Loire ou une cote d'ETDEL. EMODnet est à demander côte française en a, b et c, seulement si les franges sans MNT de façade le demandent (WCS, une ligne par extrait comme ligne 156).
6. **Atlas de courants.** Ajouter Golfe normand-breton, Bretagne Nord et Gascogne à la table de `telecharger.py` (les trois archives sont sur le disque depuis le 18/12). L'Iroise reste sans atlas fin.
7. **Pub 114.** Vérifier à l'œil sa limite Sud. La Pub 113, sur le disque mais hors registre (son `source.toml` la dit « Mediterranean »), nomme Brest, Concarneau, Penmarc'h et Donges : c'est une inscription à faire, pas un téléchargement.
8. **LiDAR HD des amers en Loire-Atlantique.** 240 fichiers sur 744 sont vides en c : vérifier la couverture LiDAR HD du 44 avant d'y mesurer les amers (les jeux des ports de la Loire du 18/12 n'ont, d'après le dossier de Nantes, aucune dalle vide sur son couloir). L'outil qui a produit `ign_lidar_hd_amers` n'est pas dans le dépôt (colonne `script` vide ; seul un commentaire de `telecharger.py` le cite).
9. **Registre à corriger.** « 510 fichiers sur 6 274 hors région » (LiDAR) et « 136 sur 2 762 » (BD TOPO) comptent en fait les fenêtres au Sud de 46° N ; hors de la région actuelle, il y en a 2 632 et 1 197. WMM : la table de `telecharger.py` (ligne 142) vise `noaa_wmm/`, le disque et le registre `noaa_wmm2025/` ; défaut ancien, de ce fait le contrôle `python -m outils.monde_socle.telecharger` sans argument s'arrête sur `noaa_wmm2025`. Non corrigé le 18/12 (aucun code modifié ce jour-là).

Non vérifié par ce contrôle : l'emprise propre des `.nc` Copernicus (seulement par `ZH.json` et l'outil) ; la Pub 114 ; la couverture fine de HOMONIM entre Cordemais et Le Pellerin (quelques points seulement) ; les trous intérieurs des dalles RGE ALTI ; le contenu de l'atlas Gascogne au fond des estuaires.

## 7. Ce que l'extension du monde demande
- **Base à produire d'abord** : Granville (niveau 11 côtier et 9 au large, tuiles 11/1014–1015/704–705 ; étendre la base au Sud de y = 407 800), Saint-Malo (11/1011–1012/705–706, 9/252–253/176), Roscoff (11/1000–1001/705–706, 9/250/176), Brest (9/249/177), Concarneau (9/250/178, 11/1001/712–713), Lorient (11/1004–1005/713–714), estuaire (9/252/179, 252/180, 253/179), Nantes (sans fenêtre). Dans le monde livré, Dieppe demande en plus de monter 11/1029/694 du niveau 9 au 11 (q. 19).
- **Au Sud de 48°18′ N** : Brest (bande de 2′ pour Toulinguet et Camaret ; pilote à 370 m au Nord de la limite), Concarneau, Lorient, estuaire, Nantes. Il faut étendre `region_manche.toml`, l'extraction Copernicus NWSHELF et les sites RAM de `maree/ports.json` (section 6). Déformation du Lambert Manche : +0,40 m/km à Concarneau, +0,48 à Lorient, +0,80 à Saint-Nazaire, +0,85 à Nantes, +1,00 à 47°00′ N ; convergence jusqu'à −2° à Concarneau. Aucune marée de fleuve à Nantes (`fleuves.json` à faire ; Hub'Eau n'a de données, le 18/12, qu'au pont Anne-de-Bretagne, en amont de la zone).
- **Limite Sud** : « limite Sud provisoire 47°00′ N » (docs/90 § 15) ; le dossier de Nantes la note tranchée par ETDEL d'après un message de l'orchestrateur du 18/12. L'estuaire garde 46°59′ N pour S-N1 (question 100).
- **Limite entre dossiers voisins** : estuaire et Nantes à x 448 200 (2°01,0′ W) ; Donges et Paimbœuf à l'estuaire ; postes du tableau de la Pub 143 répartis par la note `loire_estuaire_jonction.md` (16 laissés à Nantes, dont Cordemais).
- **Ports à plans d'eau propres** (`plans_eau.json`, § 7.6.6) : Dunkerque, Calais, Boulogne, Dieppe, Fécamp, Le Tréport, Caen, Granville, Saint-Malo, estuaire ; niveaux de consigne publiés nulle part (seuls des relevés LiDAR d'un jour), sauf Dunkerque (5,30 à 6,20 m) et Caen (7,80 m CM).
- **Ponts mobiles sur une voie simulée** : Dieppe (Colbert), Caen (trois), Saint-Malo (pertuis), estuaire (Penhoët) ; le moteur n'en a pas.

## 8. Vues et données à trancher au titre des installations militaires
**Règle** (orchestrateur, 17/12/2026, à valider par ETDEL) : aucune vue n'est cherchée ni rangée pour une installation militaire en service ; ces installations restent en décor générique, à la seule position de la carte du SHOM ; les forts historiques et les ouvrages ouverts au public se documentent ; aucun dossier rangé n'est effacé. Les vues de la carte marine publique du SHOM ne sont pas visées par la règle : à confirmer par ETDEL. Rien n'a été ouvert ni effacé par ce journal.

**Signalés par un dossier de préparation ou un rapport d'amers**
- Dieppe : `releves_amers\dieppe\semaphore_dieppe`, vue du sémaphore, installation supposée militaire en service (statut non vérifié à une source) ; la vue de La Morgue est recadrée pour ne pas le montrer.
- Fécamp : `releves_amers\fecamp\semaphore_fecamp` (« Sémaphore, CG », 8 vues au tableau dont 2 depuis la mer, rangé le 17/12), non touché.
- Granville : `releves_amers\granville\semaphore_pointe_du_roc` (1 vue ; OSM `operator=Marine nationale`).
- Cherbourg :
  - `feu_jetee_du_homet\listoflights_A1486.jpg` (« PORT MILITAIRE » peint sur l'ouvrage) et `feu_avant_alignement_homet\listoflights_A1484.jpg` (fort du Homet, clôture et barbelés ; dans l'enceinte militaire, non vérifié) ;
  - `fort_de_querqueville\` : six vues Commons, alors que la BD TOPO classe le fort en enceinte militaire (question 93) ;
  - trou volontaire de la BD ORTHO : 32 dalles non demandées (base navale, Brécourt, fort de Querqueville, camping de la Marine, deux enceintes sans nom ; `preparation\cherbourg\scripts\exclusion_militaire.json`) (question 92) ;
  - vigie du Homet et ancienne vigie : aucune vue cherchée.
- Brest :
  - carte du SHOM au Sud de la rade à l'Est de 142 000 Lambert-93 (île Longue, Lanvéoc) non prise, « à trancher pour une carte publique du SHOM » (question 97) ;
  - les dalles LiDAR HD et BD ORTHO commencent à x 146 000 Lambert-93, environ 95 m à l'Est du château (préfecture maritime) : une frange peut y entrer (question 98) ;
  - île Longue et vigie de la Base Navale : aucune vue cherchée.
- Lorient :
  - vues de la carte publique `shom_raster_marine_lorient_1m_marges` vue_22, vue_24, vue_34, vue_44, vue_45, qui montrent le port militaire (question 99) ;
  - `releves_amers\lorient\tour_de_la_decouverte\` : tour dans l'arsenal, vue depuis un parc public (question 102) ;
  - LiDAR et orthophoto sans le rectangle du port militaire (47,7405–47,760° N, 3,362–3,336° O, `# ESTIME`) ; cheminée n° 27 dans l'arsenal : aucune vue gardée (une planche de recherche faite par erreur a été effacée sans être regardée, d'après le rapport).
- Concarneau : `releves_amers\concarneau\semaphore_beg_meil\` (6 fichiers, statut militaire non établi, vues non toutes regardées).
- Estuaire et Nantes : terminal DCNS / Naval Group de Saint-Nazaire, emprises de la Marine, Indret : hors liste, aucune vue cherchée ; l'ancien poste de signaux de Chémoulin (amer 4) n'est pas cherché, voisin du sémaphore en service.

**Relevés par ce journal, de même nature, sans signalement dans leur rapport** (statut militaire non vérifié)
- Roscoff : `semaphore_ile_de_batz` (sémaphore de l'île de Batz, 3 vues au tableau du rapport).
- Lorient : `semaphore_beg_melen` (sémaphore de Groix, 2 vues).
- Le Tréport : `mat_le_treport_sema_bellot` (sémaphore du quai Bellot, 2 vues de tiers ; le dossier du Tréport dit que sa liste n'a aucune installation militaire).
- Boulogne : `cg_tour_d_odre` (2 vues de tiers ; CG ou vigie, nature non établie).
- Brest : `prefecture_maritime` et la tour de signaux de `chateau_de_brest`.
- Concarneau : `maison_cabellou` (au point, OSM porte le fort du Cabellou).
- Nantes (signalé par le dossier) : les couloirs continus de la BD ORTHO, du LiDAR HD et des vues du SHOM passent sur Indret, installation militaire, comme sur tout le fleuve ; rien n'y a été cherché ni effacé, à trancher.

## 9. Incohérences entre dossiers ou avec les rapports de secteur
- Limite Sud de la région : 46°55′ N (estuaire, q. 78), 47°10′ N (Nantes, q. 84), 47°00′ N provisoire (docs/90 § 15), 48°00′ N (secteur Bretagne, provisoire) ; l'estuaire garde 46°59′ N pour S-N1.
- Litto3D : la convention est tranchée (coin Nord-Ouest, section 1) ; l'état de reprise de l'estuaire dit encore la convention « attendue ».
- MNT TANDEM du Pas-de-Calais : déjà au registre (`shom_tandem_pas_de_calais`), d'après les dossiers de Calais, du Tréport et de Dunkerque (18/12) ; non repris.
- Saint-Malo corrige la collecte Bretagne : les fenêtres LiDAR `malo_beffroi`, `malo_chateau_eau`, `malo_fleche` sont à Malo-les-Bains (Dunkerque), pas à Saint-Malo.
- Estuaire corrige la collecte Bretagne Sud : « 350 m » est la longueur hors tout admise jusqu'à Donges, pas une largeur de chenal.
- Le Tréport corrige la collecte Caux : la « bouée J » est le point de référence des courants de la carte 7416, pas une bouée.
- Fécamp complète la collecte Caux : l'atterrage des câbles d'export est dans le port (RTE 2023).
- Calais : le `source.toml` de `shom_raster_marine_calais_1m` dit qu'au large le niveau 10 n'est qu'une carte plus petite agrandie ; c'est faux à l'Ouest du port (vu le 18/12), à relire au Nord.
- Cherbourg : la carte 7120 est la carte des abords, le plan est la 7086. Le fichier des plans de Ports de Normandie place T1 et T2 du terminal transmanche de Ouistreham (262 et 217 m) : Caen les retient au règlement 2026, Cherbourg les écarte.
- Postes de la Loire : DCNS (75 m) peut-être à Indret (lieu non établi) ; Cargill quai Pereire « non établi » par l'estuaire, rangé à Montoir d'après la légende du plan.
- Doubles valeurs d'une même source : pont de Saint-Nazaire 54 ou 55 m (Pub 143) ; Pub 143 à Brest (320 m et 10,7 m contre 339 m et 11,8 m dans sa table) ; Pub 191 à Cherbourg (zones d'attente) et à Dieppe (côté des quais du Maroc et de Norvège).
- Les estimations de taille de Dunkerque et de Concarneau du 17/12 prenaient la surface du LiDAR de Calais ; les tailles réelles sont en section 1 (Calais Litto3D 10,9 Go contre 3 à 4 Go estimés ; Caen LiDAR 1,7 Go contre 0,4 à 0,5 Go).

## Références
### Documents utilisés
- Dossiers `PREPARATION.md` et `registre_propose.csv` de `_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\` : `dunkerque`, `calais`, `boulogne`, `dieppe`, `fecamp`, `le_treport`, `caen_ouistreham`, `cherbourg`, `granville`, `saint_malo`, `roscoff`, `brest`, `concarneau`, `lorient`, `loire_estuaire`, `nantes_loire` (17 et 18/12/2026, lus le 18/12 vers 13 h 50).
- Mesure du dossier `_SAUVEGARDE_SOURCES_SIMU\sources_monde\` le 18/12/2026 à 15 h 17 (nombre de fichiers, octets, dates par jeu ; un passage, par script).
- Rapports d'amers `releves_amers\<port>\RAPPORT.md` (installations militaires).
- Contrôle de couverture des jeux communs, en lecture seule, du 18/12/2026 (section 6).
- `Pytheas/monde_production/sources/registre.csv` (lu seulement, le 18/12 à 15 h 18 : nombre d'enregistrements, présence des jeux des ports).
- `docs/30_monde.md` § 7.8.1 et § 7.13.3 ; `docs/90_organisation.md` § 15, « Décisions d'ETDEL du 17/12/2026 ».
### Documents utiles
- `.claude/taches/preparation_ports.md`, `collecte_ports.md`, `amers_ports.md` ; journaux `.claude/taches/journal/amers_ports.md` et `collecte_ports_nord.md`, `collecte_ports_caux.md`, `collecte_ports_normandie.md`, `collecte_ports_bretagne.md`, `collecte_ports_bretagne_sud.md`.
- `docs/30_monde.md` § 7.1, 7.3.1, 7.4, 7.5.1, 7.5.2, 7.6.6.
- `Pytheas/monde_production/config/monde.toml`, `config/region_manche.toml`, `outils/monde_socle/telecharger.py`, `registre.py`, `maree_telecharger.py`, `outils/monde_s57/carte_shom.py`.
- `_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md` (contenu du dossier de sauvegarde).
