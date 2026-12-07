Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.4.1 et § 7.4.2, § 7.6 en entier, § 7.8.1 étape 6, § 7.3.7, § 7.10). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/maitre.gpkg` (couches de navigation seulement), la table que tu ajoutes à `config/zones/le_havre.toml`, un outil nouveau `outils/monde_s57/navigation.py`, `outils/monde_s57/gabarit.py` (ajout de classes ou de champs seulement) et `build/apercus/le_havre/`. D'autres tâches tournent peut-être en même temps sur `outils/monde_s57/derives.py` et sur `outils/monde_3d/` : n'y touche pas, et relis la fiche juste avant de la modifier.

## But
Étape 6 de la recette du Havre : la **navigation**, jusqu'à une proposition qu'ETDEL relira avant le gel 3. Le squelette (gel 1) et les fonds (gel 2, repère git `le_havre-gel-2`) du maître sont figés : tu n'en déplaces rien, tu n'y changes aucun attribut. Tu ajoutes au maître, dans le contour du patch : le balisage et les feux, les alignements, les postes, les ducs-d'Albe, les obstacles, les objets flottants.

## Sources (lecture seule, `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\`, inscrites dans `sources/registre.csv`)
- **Positions du balisage** : SHOM, « Balisage maritime » (`shom_balisage\BALISAGE.7z`), comme l'a décidé ETDEL (§ 7.4.1) ; l'outil `outils/monde_socle/ecarts_balisage.py` le lit déjà.
- **Attributs** (forme, couleur, voyant, rythme, nom) : OpenSeaMap, dans les extraits OSM (`osm_overpass\baie_de_seine_overpass.json`, `osm_geofabrik\haute-normandie-261102.osm.pbf`), comparés au SHOM ; tout désaccord est listé.
- **Caractéristiques des feux** (rythme, période, hauteur, portée, secteurs) : contrôlées sur la NGA Pub 114 (`msi_nga\NGA_LoL_Pub114.pdf`) ; écart listé, jamais de position tirée du livre des feux.
- **Épaves et obstructions** : SHOM (`shom_epaves\EPAVES_PACK.7z`, licence notée au registre : respecte ce qu'il en dit) et OpenSeaMap.
- **Ducs-d'Albe, pontons, postes** : BD ORTHO à 20 cm (`ign_bd_ortho\le_havre\`, `build/apercus/le_havre/ortho.vrt`) et OSM.
- Carte SHOM (`Monde\sources\etdel\cartes_shom\04-LeHavre-Caen-SHOM.mbtiles`) : contrôle à l'œil seulement, sauf ce que le § 7.4.2 permet d'y lire. `docs/recherches/le_havre_fonds_carte_shom.md` note déjà une épave à 9,7 m au pied extérieur du musoir Sud.

## À livrer
1. Un outil `python -m outils.monde_s57.navigation le_havre [--ecraser]` qui pose le premier jet dans le maître et relance ses contrôles ; sans `--ecraser`, il garde ce qui est au maître (ETDEL le retouchera dans QGIS), comme `squelette` et `fonds`.
2. Dans le maître, avec `id_monde`, `SORIND`, `SORDAT` et les attributs S-57 de chaque classe :
   - bouées et balises (`BOYLAT`, `BOYCAR`, `BOYSPP`, `BCNLAT`…), voyants (`TOPMAR`), feux (`LIGHTS`, secteurs compris), signaux de brume et réflecteurs s'il y en a, chacun rattaché à son support (`id_support`) ; un feu de digue ou de musoir est porté par un ouvrage du squelette ou par un support à créer, à la cote lue (hauteur du feu rapportée à la PM du coefficient 95, convertie par la fiche) ;
   - alignements et secteurs utiles à l'entrée (`NAVLNE`, `RECTRC`) ;
   - postes (`BERTHS`) du terminal transmanche et des quais du patch, nommés d'après une source ouverte citée ;
   - ducs-d'Albe (`MORFAC`) du poste transmanche et des pilotes, relevés sur la BD ORTHO, avec leur cote si le LiDAR HD la donne ;
   - épaves, obstructions (`WRECKS`, `OBSTRN`) avec leur profondeur ramenée au zéro hydrographique du monde ;
   - pontons flottants du port de plaisance et celui du parc à bouées retiré du trait de quai au gel 1 (`PONTON`, § 7.6.6).
   Le champ `x3d_modele` de chaque marque par `outils/monde_3d/banque_choisir.py` (lecture seule) ; liste les marques sans modèle.
3. Les contrôles : champs du gabarit ; `id_monde` uniques, aucun réattribué ; aucune marque flottante à terre ni fixe en pleine eau sans support ; chaque bouée dans un fond d'au moins son tirant d'eau à basse mer ; chaque feu a rythme, couleur, hauteur, portée ; secteurs fermés ; écart de position SHOM ↔ OpenSeaMap de chaque marque ; squelette et fonds inchangés depuis `le_havre-gel-2` ; `squelette le_havre` et `fonds le_havre` passent toujours.
4. Des aperçus pour la relecture d'ETDEL dans `build/apercus/le_havre/` : carte du balisage sur les fonds (symboles et noms, secteurs des feux, alignements), vues rapprochées de la passe, du poste transmanche et du port de plaisance sur l'orthophoto. Regarde-les toi-même. Refais le projet QGIS de relecture (`"C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" outils\monde_recette\projet_qgis.py le_havre D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_bd_ortho\le_havre`) et dis si les nouvelles couches y sont.
5. Trois listes : désaccords entre sources (objet, valeur de chacune, valeur retenue) ; objets vus sur la carte ou l'orthophoto et absents des sources ouvertes ; ce qui te paraît douteux, avec sa position.

## Hors champ
La cellule S-57 et les dérivés, la 3D, `balisage.json`, la phase des feux, le sas Quinette et son plan d'eau, les enrochements en talus, le bâti et les amers (étape 7). Aucun téléchargement ; ce qui manque : liste (source, adresse, licence, taille).

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode ; un écart volontaire porte `ecart` et son motif. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. N'ouvre aucune fenêtre ; QGIS est peut-être ouvert sur le maître chez ETDEL.

## Compte rendu, 40 lignes au plus
Le nombre d'objets par classe et leurs sources ; les feux (nom, caractère, hauteur, portée, support) ; les trois listes ; la sortie réelle des contrôles ; les chemins des aperçus et ce que tu y vois ; ce qui est douteux ou non vérifié.
