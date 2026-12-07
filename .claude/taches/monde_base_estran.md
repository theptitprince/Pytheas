# Monde, base de la baie de Seine — vérification de l'estran (Seine et baie de Seine)

Tâche de vérification confiée par la session principale du chantier `base` (règle du § 14.6 de `docs/90_organisation.md` : mesures et vues par un agent). Agent du domaine : `monde_s57`, avec le regard de `monde_recette`. **Rien n'est modifié dans le dépôt** : mesures, vues et rapport seulement.

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, commit `6a57054`, propre). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` (geopandas absent : lire les GeoPackage par `outils.monde_s57.derives.lire` ou `pyogrio.raw`).

ETDEL, officier de la marine marchande qui connaît ces eaux, a regardé la cellule de base `build/enc/ENC_ROOT/XX3SEINE.000` (1:180 000) et dit, le 15/11/2026 : « vérifie l'estran dans la seine et baie de seine, je suis surpris... ». Il n'a pas dit ce qui le surprend : trop d'estran, mal placé, ou les deux. À toi de mesurer et de montrer.

À lire : `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.6.4, § 7.7, § 7.8.2 et la question ouverte 4 (le modèle de marée impose 10 m de fond au moins, sans bancs découvrants) ; les journaux `.claude\taches\journal\monde_base_baie_de_seine.md`, `monde_base_mnt.md`, `monde_base_cellule.md`, `monde_base_bancs.md` ; `outils/monde_socle/base_fonds.py` et `outils/monde_s57/derives.py`.

Comment l'estran de la cellule est fait (chaîne à vérifier maillon par maillon) :
1. **Fond** : `maitres/base/mnt_maitre.tif` (25 m, m au-dessus du niveau moyen). En mer : MNT de façade du SHOM à 0,001° (projet HOMONIM, 2015), version rapportée au niveau moyen, rééchantillonnée en bilinéaire ; l'eau est rabaissée à la PM du coefficient 95 du lieu. Mer et terre : trait de côte OSM (`maitres/base/maitre.gpkg`).
2. **Zéro des sondes** : le ZH **du monde**, surface `maree/ZH.f32` (basse mer du coefficient 120 des scénarios de marée tirés de Copernicus, grille de 1 500 m ; −4,99 à −3,95 m dans la fenêtre), lue par `maree.evaluation.surface`. Ce n'est pas le ZH réel du SHOM (au Havre : monde −4,79, réel −4,96).
3. **Estran de la carte** : fond au-dessus du ZH du lieu, en mer. Les dérivés prennent le moins profond à 4 mailles près (`[derives].rang = 4`, 100 m) et lissent : 112 km² d'estran dans la cellule pour 69 km² dans le MNT.

Sources de comparaison, toutes sur le disque (`D:\CLAUDE_CODE\_SIMU\Monde\sources`, `outils/chemins.py` : `SOURCES`) :
- Litto3D du SHOM et de l'IGN, 5 m, levés 2016-2018, IGN69 (`telechargements/shom_litto3d_nhdf/extrait/…/MNT5m/*.asc`, 11 blocs de 5 km : Le Havre et estuaire ; lecture : `outils/monde_s57/fonds.py`, `sources`) : fond mesuré, indépendant du MNT de façade.
- MNT de façade rapporté aux PBMA (`[sources].large_pbma` de la fiche) et BathyElli (`telechargements/shom_bathyelli/extrait`, surfaces du ZH et du NM réels) et RAM (`[sources].ram`) : le ZH réel du SHOM.
- Cartes marines du SHOM d'ETDEL en MBTiles (`etdel/cartes_shom`) : **consultation et contrôle visuel permis** (§ 7.4.2), pour superposer le contour de notre estran à la teinte d'estran de la carte ; rien de ce qui en vient ne sort du dépôt Monde, de `sources/` et de `build/`, et aucune valeur n'en est recopiée dans un fichier versionné.
- Les patchs : `maitres/le_havre/mnt_maitre.tif`, `maitres/port_2000/mnt_maitre.tif` et leurs fiches (`[niveaux]`), dont l'estran vient du plan du SHOM et a été validé par ETDEL.
- Trait de côte HISTOLITT (`telechargements/shom_histolitt/extrait`), si utile.

## À faire
1. **Où est l'estran, combien** : surface d'estran de la cellule (`build/derives/base/derives_u3.gpkg`, `DEPARE_A` à `DRVAL1` < 0) par secteur : chenal de la Seine en amont du pont de Normandie, embouchure (bancs de part et d'autre du chenal), côte du Havre à Antifer, pays de Caux, côte Fleurie (Honfleur à Dives), côte de Nacre (Ouistreham à l'Ouest) ; largeur médiane et maximale de la bande d'estran depuis le trait de côte, par secteur. Secteurs à borner toi-même, bornes dites.
2. **D'où il vient, maillon par maillon**, sur les mêmes secteurs, en km² :
   - estran du MNT avec le ZH du monde (rang 1, sans généralisation) ;
   - le même avec le **ZH réel** (BathyElli ou RAM) à la place du ZH du monde : part due au zéro. Donne aussi la carte de l'écart ZH du monde − ZH réel sur la fenêtre, et sa valeur dans le chenal de la Seine et l'estuaire, là où le modèle de marée est le moins sûr ;
   - effet de la généralisation : rang 1 (un fond pris au moins profond des neuf voisines, lissé d'une passe) contre rang 4, recalculé en mémoire avec les fonctions de `derives.py` (sans réécrire les dérivés) ou encadré par une dilatation du masque ;
   - effet du rééchantillonnage du MNT de façade à 100 m près du trait de côte (mailles en eau rabaissées à la PM95, pied des falaises) : part de l'estran à moins de 150 m du trait de côte.
3. **Contre le fond mesuré** : sur les blocs Litto3D, estran du Litto3D (ramené au niveau moyen comme dans `fonds.py`, mêmes ZH) contre estran du MNT de base, mailles en eau de la base seulement : surfaces, écart du fond (médiane, quantiles), carte des désaccords. Dire ce que le Litto3D ne couvre pas.
4. **Contre la carte du SHOM** : pour l'embouchure et le chenal de la Seine, et deux ou trois secteurs de la baie (Ouistreham, Deauville–Villers, Le Havre–Antifer), une superposition du contour de l'estran de la cellule (et de l'isobathe 0 du MNT au ZH réel, d'une autre couleur) sur la carte du SHOM la plus détaillée disponible en MBTiles, recalée en Lambert Manche. Regarde chaque image (lecture d'image) et dis, secteur par secteur, si notre estran dépasse, manque ou tombe juste, et de combien à vue.
5. **Contre les patchs** : dans les contours du Havre et de Port 2000, estran de la base contre estran du patch (leur MNT, leur ZH de fiche).
6. **Conclusion** : ce qui, dans l'estran de la cellule, est faux ou exagéré, par ordre d'importance, avec sa cause (zéro du monde, MNT de façade, généralisation, trait de côte OSM, autre) et son chiffre ; ce qui est juste. Puis, pour chaque cause, le remède le plus simple, où il irait et ce qu'il coûterait. **Ne code rien.**
7. **Vues** dans `build/apercus/base/estran_*.png` (matplotlib `Agg`, aucune fenêtre), peu nombreuses et lisibles par ETDEL à distance : une vue d'ensemble de l'estran par cause, les superpositions du point 4, la carte de l'écart des deux ZH.
8. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_estran.md`, terminé par une liste de références.

## Règles
- Aucun fichier du dépôt n'est créé ni modifié (code, fiche, maître, dérivés, cellule) ; seuls s'écrivent les vues dans `build/apercus/base/`, le rapport, et tes scripts de mesure hors du dépôt (dossier temporaire du système). Ne relance ni `derives` ni `exporteur` en ligne de commande (ils réécrivent des sorties validées).
- Aucun téléchargement, aucun commit, aucune fenêtre à l'écran.
- Rien n'est inventé : chaque chiffre vient d'une mesure dite ; chaque seuil est `# ESTIME` avec sa méthode. Si une source ne se lit pas ou ne couvre pas un secteur, dis-le au lieu de la remplacer.
- Les commandes longues en arrière-plan.

## Terminé quand
Le rapport dit, chiffres et vues à l'appui, où l'estran de la cellule s'écarte de la réalité connue, pourquoi, et ce qu'il faudrait pour le corriger ; `git status --short` est resté vide.

## Références
Documents utilisés : `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.6.4, § 7.7, § 7.8.2, question ouverte 4 ; `docs/90_organisation.md` § 14.6 ; journaux `monde_base_*.md`.
Documents utiles : `outils/monde_s57/fonds.py`, `outils/monde_s57/derives.py`, `outils/monde_s57/carte_shom.py`, `outils/monde_socle/base_fonds.py`, `maree/evaluation.py`.
