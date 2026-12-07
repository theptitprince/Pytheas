Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.6, § 7.8.1, § 7.9.2 et l'« À faire 0.28.0 »). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `maitres/le_havre/`, `config/zones/le_havre.toml`, `outils/monde_s57/squelette.py`, `outils/monde_s57/gabarit.py` (ajout de classes seulement) et `build/apercus/le_havre/`. D'autres fichiers de la copie de travail sont en cours de modification par une autre tâche (`outils/monde_3d/`, `outils/monde_recette/recette.py`, `outils/monde_s57/maitre_essai.py`) : n'y touche pas.

## But
ETDEL a relu dans QGIS le premier jet du squelette terre/mer du Havre (`maitres/le_havre/maitre.gpkg`, produit par `python -m outils.monde_s57.squelette le_havre`). Reprends ses remarques dans le maître, sans le refaire depuis les sources : ce qui est corrigé porte `ecart` et `ecart_motif` (§ 7.11.4).

## Remarques d'ETDEL
1. **Un ponton pris pour un quai.** Vers (604 915 ; 471 408) en Lambert Manche, devant le parc à bouées : OSM fait passer le trait de côte par un ponton flottant et sa passerelle. Constat relevé dans le maître :
   - `LHV-SLCONS-0024` (cote 4,50) finit par les sommets (604884,05 ; 471398,43), (604898,85 ; 471400,44) puis (604898,43 ; 471407,37) : les deux premiers sont sur l'arête du quai, le dernier est sur le ponton ;
   - `LHV-SLCONS-0025` (cote 2,85, celle du ponton) va de (604898,43 ; 471407,37) à (604932,34 ; 471413,03), sur le ponton, puis revient sur le quai en (604939,99 ; 471406,15).
   Le quai réel file droit de (604898,85 ; 471400,44) à (604939,99 ; 471406,15), dans l'alignement du tronçon précédent. Redresse-le, avec la cote du quai et non celle du ponton, en gardant les limites communes à sommets partagés avec les terres (`LNDARE_A`) et la concordance des cotes avec la fiche. Le ponton lui-même est un objet flottant (§ 7.6.6) : il viendra à l'étape navigation, ne le dessine pas.
2. **D'autres cas du même genre.** Cherche le long de tous les quais les becs et décrochements qui suivent un ponton, une passerelle ou un appontement au lieu de l'arête du quai, en les regardant un par un sur l'orthophoto à 20 cm (`D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_bd_ortho\le_havre\*.jpg`, Lambert-93, calées par leur `.jgw` ; assemblage `build/apercus/le_havre/ortho.vrt`). Corrige ceux qui sont nets ; liste les douteux avec leur position.
3. **Des rampes de mise à l'eau.** ETDEL en voit sur l'orthophoto. Plusieurs ouvrages sortent plus bas que la pleine mer (`LHV-SLCONS-0001`, `0002`, `0007`, `0018`, `0034`…) : ce sont probablement des cales. Repère les cales et rampes sur l'orthophoto et le LiDAR HD (`Monde\sources\telechargements\ign_lidar_hd_le_havre\`), et donne-leur dans le maître la catégorie S-57 qui convient (`CATSLC`), avec la cote du haut et celle du bas de la pente si le relief les donne ; dis quels champs il manque au gabarit pour une pente.
4. **Catégories et noms.** Tous les quais sont sans `CATSLC` ni `OBJNAM`. Renseigne `CATSLC` là où la nature de l'ouvrage se lit sans ambiguïté sur l'orthophoto (quai, digue, enrochement, cale). Ne mets aucun nom qui ne vienne d'une source ouverte citée dans `SORIND`.

## Hors champ, déjà prévu pour d'autres tâches
L'emprise réelle des enrochements (pied et crête) et leur profil en talus ; le sas Quinette de Rochemont et son plan d'eau ; les fonds et le MNT ; le balisage. N'étends pas l'emprise.

## Contrôles et aperçus
- `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_s57.squelette le_havre` depuis la racine : il garde le maître et relance les contrôles, qui doivent tous passer.
- Refais les aperçus sur l'orthophoto à 20 cm, avec une vue rapprochée avant et après pour chaque correction, dans `build/apercus/le_havre/` ; regarde-les toi-même. Refais aussi le projet QGIS de relecture : `"C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" outils\monde_recette\projet_qgis.py le_havre D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ign_bd_ortho\le_havre` (lecture seule, ne modifie pas cet outil).
- Pour écrire dans le GeoPackage sans casser son index spatial : `pyogrio` (réécriture d'une couche) ou le Python de QGIS (`osgeo.ogr`, mise à jour d'un objet). QGIS est peut-être ouvert sur le maître chez ETDEL : n'ouvre aucune fenêtre.

## Règles
Rien n'est inventé : chaque objet garde sa source (`SORIND`, `SORDAT`) ; un écart volontaire porte `ecart` et son motif. Identifiants `id_monde` jamais réattribués. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. Aucun téléchargement.

## Compte rendu, 40 lignes au plus
Chaque correction faite (objet, avant, après) ; la liste des cas douteux et des cales avec leur position ; la sortie réelle des contrôles ; les chemins des aperçus ; ce que tu n'as pas vérifié.
