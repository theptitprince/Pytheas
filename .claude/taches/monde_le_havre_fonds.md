Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.3.4, § 7.3.6, § 7.5.1, § 7.6.4, § 7.8.1 étape 4, et les questions ouvertes 11 et 12). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/`, `config/zones/le_havre.toml`, de nouveaux fichiers de `outils/monde_s57/`, `outils/monde_s57/gabarit.py` (ajout de classes ou de champs seulement) et `build/apercus/le_havre/`.

## But
Étape 4 de la recette pour Le Havre : les **fonds**. ETDEL a validé le gel 1 (repère git `le_havre-gel-1`) : le squelette terre/mer de `maitres/le_havre/maitre.gpkg` (trait de côte, quais, digues, cales, terre-pleins et leurs cotes) est figé, tu n'en déplaces rien. Produis les fonds dragués (`DRGARE_A`) et le **MNT maître** continu terre-mer, `maitres/le_havre/mnt_maitre.tif`, jusqu'à une proposition qu'ETDEL relira avant le gel 2.

## Sources (lecture seule, dans `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\`, inscrites dans `sources/registre.csv`)
- `shom_litto3d_nhdf\*.7z` : Litto3D, 11 blocs de 5 km, MNT à 5 m (et plus fin s'il y en a), altitudes IGN69, Lambert-93 ; les quatre blocs du Havre (`0485_6935`, `0490_6935`, `0485_6940`, `0490_6940`) ne sont pas encore extraits (`C:\Program Files\7-Zip\7z.exe`, extraction dans le sous-dossier `extrait\` comme les autres blocs).
- `ign_lidar_hd_le_havre\{mnt,mns}\le_havre.bil` : LiDAR HD à 1 m, terres du patch, IGN69.
- `shom_homonim_atlantique\` : MNT de façade à 100 m, référence PBMA, pour le large au-delà du Litto3D.
- `shom_ram\` : Références Altimétriques Maritimes (niveaux du port).
- Niveaux du monde simulé : `maree/ZH.f32`, `maree/PM95.f32` et leurs en-têtes (surfaces tirées des scénarios de marée, par rapport au niveau moyen ; lecture par `maree/evaluation.py` ou directement). Au site du Havre : zéro hydrographique à −4,79 m et PM du coefficient 95 à +3,15 m. Ils remplacent les niveaux provisoires de la fiche (question ouverte 12) : mets la fiche à jour et dis ce que cela change aux cotes déjà relevées.
- Contrôle seulement, sans rien en extraire : cartes SHOM d'ETDEL (`Monde\sources\etdel\cartes_shom\04-LeHavre-Caen-SHOM.mbtiles`).

## À livrer
1. Un outil `outils/monde_s57/fonds.py`, lancé par `python -m outils.monde_s57.fonds le_havre` depuis la racine, qui produit le MNT maître de la zone au pas de la fiche (5 m), en mètres par rapport au niveau moyen, float32, sans trou, calé sur l'emprise rectangulaire de la fiche :
   - relief à terre depuis le LiDAR HD, fonds depuis le Litto3D, puis le MNT de façade au large, chacun ramené au niveau moyen par une conversion explicite et citée ; raccords fondus, sans marche ;
   - raccordé au trait de côte du maître, qui fait foi et passe à la cote de la PM du coefficient 95 ;
   - terre-pleins à plat à leur cote, digues et jetées à leur crête (question ouverte 11), cales en pente de leur tête à leur pied, pied de quai à la cote du fond devant lui ;
   - hors du contour du patch, le relief et les fonds des sources tels quels : la base n'existe pas encore, dis ce qu'il faudra pour la bande de raccord du § 7.5.1.
2. Les fonds dragués dans le maître (`DRGARE_A`) : chenal d'accès, avant-port, bassin de la Manche, souilles des postes, là où le Litto3D les montre ; cote tirée des fonds mesurés (dis la règle : quantile, palier), jamais d'une carte ; limites communes à sommets partagés avec les ouvrages et les terres ; `SORIND`, `SORDAT`.
3. Les contrôles, lancés à la fin : MNT calé et sans trou ; aucune maille d'un fond dragué au-dessus de sa cote ; pied de quai ; trait de côte à la cote de la PM du coefficient 95 ; squelette inchangé depuis `le_havre-gel-1` (géométries et cotes des couches du gel 1) ; `python -m outils.monde_s57.squelette le_havre` passe toujours.
4. Des aperçus pour la relecture d'ETDEL dans `build/apercus/le_havre/` : carte des fonds en teintes et isobathes sous le zéro hydrographique, ombrage du relief, profils en travers du chenal, de l'entrée entre les digues et devant le poste transmanche ; regarde-les toi-même. Compare à l'œil avec la carte SHOM et liste ce qui diverge (position, profondeur du monde, profondeur de la carte lue), sans rien recopier dans le maître.
5. La liste de ce qui te paraît douteux, avec sa position : fonds trop récents ou trop anciens, trous du Litto3D sous les navires à quai, zones où seul le MNT à 100 m existe.

## Hors champ
Le balisage, les enrochements en talus, le sas Quinette et son plan d'eau, la 3D, la cellule S-57. Aucun téléchargement ; ce qui manque : liste (source, adresse, licence, taille).

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` (numpy, pyproj, shapely, pyogrio, rasterio, matplotlib ; `from pytheas.commun import geo`). Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. N'ouvre aucune fenêtre ; QGIS est peut-être ouvert sur le maître chez ETDEL.

## Compte rendu, 40 lignes au plus
Les sources employées et leurs conversions de niveau ; les fonds dragués (objet, cote, règle) ; les profondeurs sous le zéro hydrographique au chenal, entre les digues et au poste transmanche ; la sortie réelle des contrôles ; les chemins des aperçus et ce que tu y vois ; les écarts à la carte SHOM ; ce qui est douteux ou non vérifié.
