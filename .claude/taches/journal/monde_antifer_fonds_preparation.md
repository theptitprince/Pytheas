<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_fonds_preparation (agent monde_s57) -->
# Antifer, préparation de l'étape 4 (fonds) (agent monde_s57, 15/11/2026)
Rien produit : dépôt propre (HEAD 2d970b0, `antifer-gel-1`), aucun commit. Les essais tournent sur une copie du maître. Scripts : `scratchpad\antifer_fonds_prep\`. Extraits de la carte : `Monde\sources\etdel\carte_shom_antifer\controle\fonds_prep\00` à `07`. Positions à ±30 m (recentrées sur les chiffres) ; profondeurs sous le ZH réel, sauf mention « monde » (ZH réel + 0,31 m).

**1. Ce que dit la carte** (lu sur les extraits ; pas de cartouche dans la boîte, MBTiles « Updated on 2025-11-11 »).
- Teintes : vert = estran ; bleu (199,222,241) = **0–10 m** ; bleu pâle (240,246,252) = **10–20 m** ; blanc = plus de 20 m. Isobathes en trait bleu : 0, 2, 5 et 10 m (les 2, 5 et 10 sont cotées vers 607 000 / 490 500), 15 m (hors de B au Nord ; dans B, probablement le trait vers 606 100 / 489 300, entre 16,6 et 14,4), et 20 m.
- Large et chenal coupé : 13 sondes, de 19,2 à 24,5. Chenal entre deux limites noires en longs tirets, mention « Profondeur entretenue de 24,0 à 25,0 m (voir nota) ». La nota n'est pas dans la boîte. Deux « # » (fonds malsains), dont un à 602 739 / 491 546. Natures de fond (S G, G bkSh) et épaves (24,5 et 25,5) : toutes hors de B.
- Zone d'évitage : un cercle en longs tirets, mention « Zone d'évitage 24,7 m », aucune sonde. Une épave hydrographiée à 22 m (dans un cercle pointillé, accolade) vers 605 900 / 489 990. L'isobathe 20 longe le bord Sud du cercle.
- Abri et appontement : en blanc, un trapèze en longs tirets autour de l'appontement, ouvert sur l'évitage, **sans mention**. L'isobathe 20 longe le pied intérieur de la digue. Plateau de 10 à 20 m au Nord-Est, avec 4 sondes (16,8, 13,9, 13,6, 6,4).
- Digue et jetées : bande de cubes environ deux fois plus large que le maître, avec un fond vert entre les cubes. Au-delà, un halo bleu borné par un pointillé, puis l'isobathe 20.
- Bassin de Caux Sud et plage : 6 sondes (16,7, 16,6, 14,4, 6,9, 6,8, 1,3) et les isobathes 10, 5, 2 et 0. Plage en vert, avec deux roches qui couvrent et découvrent, dont une cotée « (4₁) » : hauteur de la roche, pas une sonde.
- Port de service : bleu uni, sans sonde, sans isobathe, sans mention.
- Estran au pied de la falaise Nord : une découvrante soulignée de 4,4 (607 672 / 491 942). Dehors de la digue au Nord : 13,6 dans B, le reste au-delà du bord Nord. Un anneau isobathe 20 (vers 604 930 / 492 640) passe à 20 m du bord, hors de B.
- **Douteux** : le 15 m dans l'abri (non distingué) ; les 24,5 (602 582 / 492 497) et 23 (602 351 / 491 956) sont-ils dedans ou dehors du chenal (sur ses tirets) ; le nombre de sondes à ±1 ; le tracé du 2 m au pied Nord (trait de 2 à 3 pixels).

**2. `releve_carte` tel qu'il est** (essai à blanc sur la copie). Il couvre 1 679,0 ha, soit 100 % de l'eau. **Arrêt l. 366** : « fonds de 0 à 5 m sans sonde ni voisin » vers 606 730 / 489 588, 607 088 / 490 122, 606 882 / 490 250 et 607 368 / 492 008.
- Ce qui marche : les teintes sont reconnues à 6 près (l. 73), la règle du trait bleu (l. 312) prend le cœur des traits (70,120,187), le domaine est bon et l'image n'a aucun trou.
- **Ce qui casse, en changeant l'outil :**
  - Bornes et teintes : l. 72–74, avec le rang des teintes aux l. 303–307, 371–373, 389 et 471. Le bleu y est lu « 0–5 » au lieu de 0–10, le bleu pâle « 5–10 » au lieu de 10–20, le blanc « plus de 10 » au lieu de plus de 20.
  - Découpe par les traits : l. 309–383. Elle suppose un seul trait (le 2 m) dans une seule teinte, alors qu'ici le bleu porte les traits 2 et 5 et le bleu pâle le trait 15. La règle des sondes (l. 331, `< 5 et ≠ 2`) suit la même hypothèse.
  - Seuils pensés pour 1 m par pixel (l. 75–102) :
    - en pixels : TRAIT 400 et SYMBOLE 150. Un trait de 2,3 pixels tient 870 m dans 400 pixels : l'anneau 20 et les traits courts passeraient pour des cotes. SYMBOLE vaut 0,37 ha à cette échelle ;
    - JOINT 4 (20 m) et COTE 10 (50 m) effacent les bandes 2–5 m du pied de falaise, larges de 20 à 50 m ;
    - en mètres : LISSAGE 2, FINESSE 0,5, BORD 3 et COULOIR 6 m (moins d'un pixel) ;
    - ENROCHE 35 m (ici 60 à 100 m) ;
    - PLEIN 0,5 pixel par mètre : des tirets de 2 pixels en donnent environ 0,25, donc `ajuster` ne recale jamais un côté ;
    - au l. 484, `sieve` 200 pixels vaut 0,5 ha.
  - SORIND (l. 422) nomme le service d'Esri ; le titre (l. 515) dit « 1 m par pixel ».
- **Ce que la fiche règle seule** : `[fonds] fermetures = []` (lu par `Milieux` l. 254), `secours` (même dossier), sondes, chenaux, cercles, retouches, surfaces et `traits_vus`.
- **Erreur de position**, mesurée de la limite de teinte relevée et lissée comme l'outil jusqu'à l'axe du trait qui la double (points tous les 5 m) :
  - isobathe 10 : médiane 3,9 m, 95 % 12,6 m, sur 1 142 points ;
  - isobathe 20 : médiane 5,1 m, 95 % 11,6 m, sur 2 484 points ;
  - le trait fait 11,6 m de large en moyenne, et il faut ajouter le recalage (médiane 1,9 m, au plus 4,0 m).
- **Objectif tenable** : l'objectif de la recette (médiane sous 2 m, 95 % sous 6 m) l'est seulement entre la cellule et le relevé, une mesure limitée par le MNT à 5 m. Entre le relevé et la carte, je propose une médiane sous 5 m et 95 % sous 13 m.

**3. Fonds au-delà de 10 m.**
- La carte donne les isobathes 15 (douteuse dans B) et 20, 23 sondes dans B, et les mentions 24,0–25,0 (chenal) et 24,7 (évitage).
- HOMONIM, comparé sonde par sonde (fichier `sondes.json`), est plus profond que la carte de **+0,47 m en médiane** :
  - large : +0,15 à +2,24 ;
  - abri : +0,12 à +1,61 ;
  - Sud : 0,00 à +0,55, sauf **−5,44** à la sonde 6,8 contre la jetée, où HOMONIM (maille de 100 m) mêle la terre.
- Sur l'axe du chenal, HOMONIM donne 20,6 à 22,7 m de 0 à 750 m, sous la profondeur entretenue de 24,0, puis 24 à 28 m. Il donne 26,8 m au centre de l'évitage mais 20,1 m à son entrée Ouest, et **27,4 à 30,1 m aux postes**.
- Règle de la consigne : la carte prime, et le fond mesuré ne donne que le relief entre les isobathes.
  - Or `fonds.caler` (l. 345–367) n'emploie aucun fond mesuré sous le relevé : la tranche « plus de 20 » serait triangulée entre l'isobathe 20, les sondes et les dragages.
  - Les postes, sans sonde, recevraient de 20 à 25 m au lieu des 27 à 30 m mesurés, et la Pub 191 donne « jusqu'à 28 m ».
  - Changement court : dans la tranche ouverte seulement, prendre HOMONIM ramené dans la tranche, là où aucune sonde de la carte n'est à moins de R (ESTIME : 300 m), fondu sur 100 m.
- Dragages : le chenal et l'évitage sont dessinés **en longs tirets avec mention**, comme les fonds dragués du Havre. Cela donnerait 24,0 + 0,31, arrondi au décimètre vers le haut-fond, soit **24,3** monde, et 24,7 + 0,31, soit **25,0** monde. Le trapèze de l'appontement a des tirets mais pas de mention. Je ne tranche pas.

**4. `fonds` tel qu'il est.**
- Changements d'outil :
  - (a) l. 209–215 : pas de clé `fonds`, ou aucune dalle, doit donner `litto` vide (nan). Trois lignes ; ensuite `fondre`, `origine` et `vrai` passent avec du nan.
  - (b) Aperçus, l. 488 et 495 : `ylim` (−25, 10) et le fond (−25) coupent les fonds (jusqu'à −30 m NM) et la falaise (+110). Prendre les bornes dans les données. Au l. 451, ajouter 25 et 30.
  - (c) l. 345–367 : le fond mesuré dans la tranche ouverte (point 3).
- Sans changement :
  - `fonds_teintes_port` (l. 449) cadre 604 350–608 300 par hasard ;
  - la passerelle Sud (CATSLC 4, `SLCONS_L`) compte comme « quai » au l. 239 ; sans effet, la carte recouvre le pied ;
  - les terres jumelles de l'appontement font un **bloc plein à 13 m jusqu'au fond** sous les plates-formes, comme sous les passerelles du Havre ;
  - aucune fermeture, aucun port fermé, rien de propre aux deux ports existants ; `ecarts_au_gel` et le contrôle du site passent.
- **Relief hors du patch** :
  - Voie A : une boîte LiDAR HD [604 633, 489 000, 609 000, 494 000], soit 4 367 × 5 000 m à 1 m. Une bande (5 000 pixels sur 5 010 permis), 175 Mo pour le MNT et le MNS, 54,6 % du rectangle, et 100 % des terres du rectangle (730 ha, dont 276 ha hors de la boîte actuelle : 143 ha au Nord, 49 au Sud, 84 à l'Est). **Plus rien au RGE ALTI.**
    - Pour ne pas toucher au gel 1, l'extrait va dans un **nouveau dossier, posé en `relief_large`**, et `relief` reste tel quel.
    - Le téléchargement se fait par `telecharger_lidar` sur une fiche temporaire, non versionnée.
    - Il faudra contrôler les −999,9 en mer, que `mosaique` laisse passer.
  - Voie B : le RGE ALTI à 5 m de la base (raccord 0,11 m), mais `mosaique` ne lit pas ses dalles en Lambert-93, donc il faut changer l'outil.
  - **Je prendrais A.**

**5. Bords du patch** (fond hors du patch dans le rectangle : HOMONIM).
- Coupe du chenal : HOMONIM est à 23,5–25,5, soit 23,8–25,8 monde.
  - Le chenal dragué à 24,3 monde y fait une **marche de 0,5 à 1,5 m**, le patch étant moins profond.
  - Le long des autres bords en mer, la marche attendue est d'environ +0,5 m, jusqu'à 2 m (écarts HOMONIM moins carte). Au Sud, HOMONIM va de 9,4 à 19,9.
- Plage Sud : 22,5 m de terre OSM au-delà du trait du maître. Hors du patch, ce sol garde le LiDAR (pas de PM95 imposée), d'où une marche à la limite en 3D.
- Passage Nord : 1,2 m seulement entre le maître et OSM, mais au-delà de y = 492 650 le RGE ALTI du décor met un aplat à +93,5 m au pied de la falaise. La voie A règle les deux passages.
- La fiche : `[derives] sans_voisines_hors_patch = true`, qui empêche l'estran de la cellule de naître des mailles hors du patch (la règle du 15/11). La marche du MNT ne peut que se lister.

**6. Contrôles et vues du gel 2.**
- Tels quels : la couverture et les tranches, les sondes dans leur tranche, les étendues sans chevauchement, `fonds` (MNT, site, dragages à plat, paliers à 5 %, sondes témoins, trait de côte, gel 1), `derives` (carte jamais plus profonde) et l'estran hors du plan.
- Ce qui change :
  - l'objectif des isobathes (point 2) ;
  - les bornes de `--cellule` : 0, 2, 5, 10 et 20 (le 15 n'est pas une isobathe UOC de la cellule) ;
  - seulement 23 sondes, donc 5 témoins ;
  - à ajouter, la teinte sous chaque dragage (pas de teinte de moins de 20 m sous le chenal ni sous l'évitage) et les **14,5 ha de vert à moins de 70 m des ouvrages en talus** (le symbole des cubes), qui ne sont pas un estran.
- Vues proposées (voir la vue sans carte) :
  - `[fonds.carte.vues]` et secteurs : chenal_coupe, evitage, appontement, abri_est, port_service, plage_sud, cote_nord ;
  - `[profils]` : l'axe du chenal de la coupe à l'évitage, l'appontement de la digue au Sud de l'évitage, le port de service de l'entrée à la cale, l'abri Nord-Est, la plage en travers.

**7. Plan de l'étape 4.**

| Ordre | Tâche | Fichiers | Vérification | Difficulté |
| --- | --- | --- | --- | --- |
| T1 | Outil `fonds` : points 4 (a), (b) et (c) | `fonds.py` | `fonds` du Havre et de Port 2000 sans `--ecraser` : MNT, maîtres et cellules aux mêmes empreintes | faible |
| T2 | Outil `releve_carte` : teintes, bornes et un trait par teinte depuis la fiche (valeurs actuelles par défaut) ; seuils ramenés au pas de l'image ; ENROCHE dans la fiche ; SORIND | `releve_carte.py` | relevés du Havre et de Port 2000 rejoués sur des copies : tables identiques | forte |
| T3 | Relief hors du patch par la voie A | `sources/` et `[sources].relief_large` | les deux passages : écart au LiDAR et aucune valeur sous −15 m à terre | faible |
| T4 | Fiche | `antifer.toml` | voir ci-dessous | moyenne à forte |
| T5 | Chaîne | relevé, `fonds --ecraser`, `derives`, `exporteur`, `apercu`, `--cellule` (deux passes) | mêmes empreintes, puis relecture de l'agent principal | forte |

Contenu de la fiche (T4) :
- `[fonds]` et `[fonds.carte]` : les 23 sondes, le cercle de l'épave à 22 m, le chenal, l'évitage, la bande de 0 à 2 m en retouche (le trait 2 m seul ne se découpe pas), les surfaces du halo des ouvrages ;
- les vues, les secteurs et les profils ;
- `[derives]`.

Ce qui ne peut pas être laissé de côté pour un pétrolier au poste : l'isobathe 20, le chenal et l'évitage, le fond des postes, le plateau de 10 à 20 m au Nord-Est, le pied intérieur de la digue, l'épave à 22 m et la marche de la coupe. Ce qui peut l'être : les isobathes 2, 5 et 15, le détail de l'estran (falaise, plage) et le port de service.

**Questions à ETDEL** (chaque fois, ma réponse par défaut) :
1. Chenal (24,3 monde) et évitage (25,0) en fonds dragués à leurs tirets ; le trapèze sans mention n'est pas un dragage, il reçoit le fond mesuré dans la tranche ? **Oui.**
2. Objectif des isobathes : médiane 5 m et 95 % sous 13 m entre le relevé et la carte, 2 m et 6 m entre la cellule et le relevé ? **Oui.**
3. Halo des ouvrages (bande de cubes et bleu jusqu'au pointillé) : pas d'estran, tranche de 0 à 10 m, à plat à 10 m par la règle du plan d'eau sans lecture ? **Oui.**
4. Port de service, sans lecture : la sonde la plus proche, 6,8 m (7,1 monde, `# ESTIME`) ? Le pied de la cale au LiDAR (−3,2 m NM, 1,3 m au-dessus du ZH du monde) est sans doute la nappe d'eau du vol ; la cale finirait 8 m au-dessus du fond. **Oui, avec la cale à revoir.**
5. Relief hors du patch par la voie A (LiDAR HD, 175 Mo, accord permanent) ? **Oui.**

## Références
**Documents utilisés** :
- `.claude/taches/monde_antifer_fonds_preparation.md` ; `.claude/agents/monde_s57.md` ; `docs/30_monde.md` § 7.3.4, 7.4.2, 7.6.4, 7.8.1, 7.8.2, 0.29.0 (Port 2000) ;
- `outils/monde_s57/releve_carte.py`, `fonds.py`, `derives.py`, `squelette.py`, `telecharger_lidar.py` (2d970b0) ;
- `config/zones/antifer.toml`, `port_2000.toml`, `le_havre.toml` ([gels.admis]) ;
- journaux `monde_antifer*`, `monde_port_2000_fonds.md` ;
- sources : carte du SHOM d'ETDEL recalée (`etdel/carte_shom_antifer`), SHOM HOMONIM 2015, IGN LiDAR HD 1 m, RGE ALTI du décor, OSM du 02/11/2026.

**Documents utiles** : SHOM INT 1 (I, K : sondes, roches, épaves hydrographiées, limites de dragage) ; NGA Pub 191 § 5.19 ; nota du chenal sur la carte du SHOM (hors de la boîte).

## Complément : relevé donné par la fiche
Rien produit ; essais à blanc sur la copie du maître (`scratchpad\antifer_fonds_prep\essai_retouches.py`), dépôt propre.
1. **Le mécanisme existant ne suffit pas.** Cinq retouches grossières sur toute l'eau : pas d'arrêt l. 366 (les retouches entrent dans `coupe`, l. 326, d'où 0 morceau), tables écrites, contrôles ok. **Avec les 23 sondes, plantage l. 331** (`STRtree` vide, `morceaux[None]` sans `distance`). Surtout, `BORNES` = (0, 2, 5, 10) (l. 74) et le rang des retouches (0, 1, 1, 2, 3) (l. 305) font de tout ce qui dépasse 10 m une seule tranche « 10 m à plus » (1 521 ha dans l'essai) : les isobathes 15 et 20 ne peuvent pas entrer, et `--cellule` ne compare que ces quatre bornes (l. 471, 507).
2. **Changement le plus court**, deux clés de `[fonds.carte]` :
   - `bornes` (0, 2, 5, 10, 15, 20), lues en local dans `relever` et `poser` (l. 303, 389–418, 429, 471, 507 ; environ 12 lignes et 6 couleurs) ;
   - `isobathes` (polylignes et leur valeur) avec des `etiquettes` (x, y, profondeur) pour les faces sans sonde. Une branche remplace alors les l. 297–393 (des teintes aux étendues) : `polygonize` coupe le domaine par les lignes, chaque face prend la tranche de son étiquette ou de ses sondes, un contrôle exige une seule tranche par face, cohérente avec ses voisines ; tirets, surfaces et tables restent inchangés (environ +25 lignes) ;
   - SORIND (l. 422) lu dans la fiche. Total environ 40 lignes. Le Havre et Port 2000, sans ces clés, gardent le même chemin ; à prouver en rejouant leurs relevés sur des copies (tables identiques).
3. **Commun à T2 et à la voie B** : les bornes lues dans la fiche (`releve_carte`), le fond mesuré dans la tranche ouverte et l'échelle des aperçus (`fonds`, points 3 et 4). `fonds.caler` prend ses bornes dans `carte_isobathes` et passe tel quel avec 10–15, 15–20 et plus de 20. Rien pour `derives` : le 15 m n'est pas une isobathe UOC, et l'ajouter changerait les cellules de Port 2000 (dragages à 15,1). Rien de propre à la voie B hors de `releve_carte`.
4. **Tracé** : environ 15 à 20 polylignes, environ 36 km, environ 500 sommets. Par isobathe : 20 m environ 14 km (dont 7 autour des ouvrages), 10 m environ 12 km (dont le pointillé du halo, sans trait bleu), 0, 2 et 5 m environ 3 km chacune, 15 m environ 1 km.
   - Fait par moi, sans fenêtre : sommets lus à l'œil sur les extraits agrandis (±30 m), ramenés par script à l'axe du trait (barycentre en travers, une coupe tous les 20 m), simplifiés à 2 m. Précision attendue environ 1 à 2 m de l'axe, **mieux** que les 3,9 à 5,1 m du relevé automatique. Sans trait dessiné (halo, textes) : la limite de teinte à l'œil, à 5 à 10 m près.
5. **Recommandation : voie B.**
   - T2 : 120 à 150 lignes de `releve_carte` (teintes, découpe à plusieurs traits, seuils au pas de l'image), un risque de régression sur deux zones validées, et des retouches quand même (bande de 0 à 2 m, halo).
   - Voie B : environ 40 lignes hors du chemin des deux zones, environ 36 km de tracé assisté, une étape de travail.
   - Elle perd la lecture automatique des teintes, à compenser par un contrôle de 8 lignes : part des pixels dont la teinte contredit la tranche de la fiche, listée par face. `--cellule` reste entier (écarts, estran par secteur, aperçus, estran hors du plan).
   - Elle gagne des lignes sur l'axe du trait, relisibles dans la fiche, plus de `traits_vus` ni de seuils fragiles, et les isobathes 15 et 20 m.

## Relecture de l'agent principal (15/11/2026)
- Dépôt propre après la tâche et son complément (HEAD 2d970b0, `antifer-gel-1`).
- Vue sans carte regardée (`captures\monde_antifer\etape4\fonds_homonim_profils.png`) : HOMONIM montre le chenal et la zone d'évitage creusés, les profils et vues proposés sont lisibles ; envoyée à ETDEL avec les profils.
- Lu dans le code : l'arrêt de `releve_carte` l. 366 et l'emploi des retouches (l. 303–305, 324–336).
- **Complément demandé par moi** : la tâche T2 (adapter la lecture des teintes, 120 à 150 lignes) ne se justifie pas pour six isobathes sur une carte à 6,2 m par pixel ; voie B, relevé donné par la fiche (environ 40 lignes hors du chemin des deux autres zones, 36 km de tracé ramené à l'axe du trait), recommandée par l'agent et par moi.
- **Non revérifié par moi** : les lectures de la carte (isobathes, 23 sondes, mentions), les écarts à HOMONIM, l'essai à blanc, les longueurs à tracer.
- Étape 4 détaillée à ETDEL le 15/11/2026 ; rien ne se lance avant son ordre.
