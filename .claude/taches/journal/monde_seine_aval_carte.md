<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_carte (agent monde_s57) -->
# Seine aval : carte 7419 du SHOM assemblée et relevée (25/11/2026)

## Jeu et assemblage
- `rastermarine_8` déplacé (non copié) en `Monde\sources\telechargements\shom_raster_marine_seine_aval_5m\` (le dossier cible n'existait pas). `source.toml` inchangé : même format que celui de l'estuaire (scr, pas, boîte, [[vues]]), rien ne manquait.
- `carte_shom` : `carte.tif` de 1 520 x 1 300 pixels de 5 m, boîte 630 800 à 638 400 / 468 000 à 474 500 ; 91,5 % de la boîte couverte par les 4 vues (coins noirs = rotation Lambert-93 vers Lambert Manche).
- Contour de `seine_aval.toml` (529,5 ha) : 100,0 % couvert ; eau 387,8 ha (surface OSM relation/4107891, égale à la fiche) 100,0 % ; terre 141,7 ha 100,0 %.

## Recalage (`controle\recalage.png`, `controle\ensemble.png`)
- Ensemble sans couture visible entre les 4 vues.
- Balisage vectoriel SHOM : 25 objets distincts dans le contour (5 bouées R1, R3, R7, R9, Quillebeuf ; 17 balises latérales, la balise spéciale du bac, 1 amer, 2 pieux), une vignette chacun, croix sur la position SHOM. À l'oeil la croix tombe sur le centre du symbole (rond central de l'étoile, pied de la bouée) à 1 pixel (5 m) près, sans décalage d'ensemble. Mesure automatique indicative (centroïde du noir de l'étoile, 18 objets, 4 m de rayon) : moyen dE -0,7 m, dN +2,6 m, médiane 4,0 m, maximum 8,3 m (balise Lillebonne) ; biaisée par la forme de l'étoile et la ligne de balise voisine, donc majorante. Bouées et 1 amer, 1 pieu : à l'oeil seulement.
- Rives OSM : eau OSM contre eau de la carte (couleur non beige), 85,7 % d'accord dans le contour élargi de 150 m ; meilleur décalage ±12 pixels : 1 pixel (5 m) vers le sud-ouest du masque OSM, gain de 0,1 point, soit aucun décalage net. Bord OSM à la carte : médiane 11 m, 90 % sous 28 m (secteurs de 1,5 km : 10 à 14 m en médiane), ce qui est le trait de rive épais de la carte et l'estran vert, non un recalage.

## Registre
- Ligne `shom_raster_marine_seine_aval_5m` ajoutée en fin de `sources/registre.csv` (vues/*.jpg, 4 fichiers, 258 654 octets, vues prises le 2026-11-25, niveau 8, boîte). Les autres lignes sont intactes (l'outil les trie : j'ai remis le fichier d'avant + ma seule ligne).
- `python -m outils.monde_socle.registre` écrit ma ligne puis échoue sur des dossiers qui ne sont pas à moi : `emodnet_bathymetrie_angleterre_est`, `ign_lidar_hd_seine_estuaire_bati`, `ign_rge_alti_rouen_25m`, `osm_geofabrik_east_sussex`, `osm_geofabrik_west_sussex` (ni inscrits ni écartés). Non corrigé.

## Relevé des fonds dans le contour (rien écrit à la fiche ni au maître)
Extraits : `scratchpad\seine_aval_carte\extraits\S06.png` à `S15.png` (planche `planche.png`, 90 pixels de côté agrandis 6 fois, rond magenta = position du site de l'inventaire) ; chiffres : `chiffres.png`.
- Sondes lisibles dans l'eau : aucune. Cotes à terre seulement : 3, 4, 4 (Radicatel, Quillebeuf, Port-Jérôme) et 108 (plateau au nord).
- Bandes de couleur : bleu clair le long des rives, blanc au milieu (chenal), vert (estran découvrant) en rive gauche de Radicatel à Quillebeuf et devant Quillebeuf. Aucune isobathe cotée ; limites en tirets noirs (limites de chenal), sans valeur lue. Valeur de la limite bleu/blanc non lue (cartouche absent de la vue).
- Mentions : « Maintained depth 6,3 m » (deux fois), « Zone d'évitage / Turning area » (S15), « Bac de Quillebeuf-Port Jérôme », « Appontements granulat », « Quai de Radicatel », câbles aériens 50 (près de Radicatel) et 49 (vers S11-S12) d'après le symbole magenta, « (3̲3) » souligné entre balises vers 633 800 / 471 975 (hauteur découvrante, sens douteux), signaux de marée SS, km 335 à km 330.
- S06 (631 754 / 472 300) : quai Roll au bord de la rive ; bande bleue étroite puis chenal blanc ; aucune sonde ; « Quai de Radicatel », « Pyl(Lt) ».
- S07 (633 210 / 472 427) : ducs-d'Albe devant la rive, bande bleue d'environ 30 m puis chenal ; aucune sonde ; zone d'appontements granulat (cercle magenta) à côté.
- S08 (634 996 / 471 314) : rive bordée d'une bande bleue étroite, balise Quillebeuf ; aucune sonde ; ligne du bac proche.
- S09 (635 255 / 470 675, bac) : bac magenta, rive gauche ; aucune sonde ; estran vert côté Quillebeuf.
- S10 (635 640 / 470 520) : poste PJ2M, bande bleue de 30 à 40 m puis blanc ; aucune sonde ; « 6,3 m ».
- S11 (635 772 / 470 341) : appontement dessiné (rectangle noir) et ducs-d'Albe, bande bleue étroite ; aucune sonde ; câble 49 en amont.
- S12 (635 999 / 470 063) : appontement dessiné, bande bleue étroite ; aucune sonde.
- S13 (636 194 / 469 838) : poste PJ 40, bande bleue de 40 m ; aucune sonde ; « F.R.7m » plus loin.
- S14 (636 469 / 469 493) : sept ducs-d'Albe et appontements, traits de poste ; aucune sonde ; signal SS(marée), km 330.
- S15 (636 455 / 469 220) : zone d'évitage, large étendue blanche cernée de tirets ; aucune sonde ; « Zone d'évitage / Turning area ».
- Ce qui manque à l'étape 4 : toute valeur de fond (la carte n'en donne aucune dans le contour), la limite bleu/blanc, le zéro du plan de la 7419 et la référence de la profondeur entretenue de 6,3 m (cartouche non lu), la cote des bancs découvrants. À fournir par EMODnet, le LiDAR, les mesures d'ETDEL ou `# ESTIME` dite.

## Douteux, non vérifié
- Écarts par objet mesurés au centroïde du noir, pas au centre du symbole ; bouées, amer, pieux jugés à l'oeil.
- Sens du « (3̲3) », des câbles 50 et 49 et des tirets noirs : lecture du symbole, sans la légende.
- Positions des postes S06 à S15 prises à l'inventaire du 17/11/2026 (minutes décimales), converties par le module géo ; non recoupées avec la fiche.

## Références
### Documents utilisés
- `docs/30_monde.md`, § 7.3, 7.4.2 ; `journal/monde_port_2000_plan_shom.md`, `journal/monde_seine_estuaire_plan_shom.md` ; `journal/monde_seine_quais_inventaire.md` ; `config/zones/seine_aval.toml` ; `sources/registre.csv`.
### Documents utiles
- `outils/monde_s57/carte_shom.py` ; `Monde/sources/telechargements/shom_raster_marine_seine_estuaire_5m/source.toml` ; SHOM, carte 7419 (cartouche et nota).
