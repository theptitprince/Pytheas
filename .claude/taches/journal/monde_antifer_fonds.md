<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_fonds (agent monde_s57) -->
# Antifer, étape 4 (fonds) : relevé donné par la fiche, chaîne passée jusqu'à la cellule U5 (agent monde_s57, 15/11/2026)
Aucun commit. Modifiés : `config/zones/antifer.toml`, `maitres/antifer/` (tables `carte_*`, `DRGARE_A`, `ids`, `mnt_maitre.tif`), `build/`, `outils/monde_s57/releve_carte.py` (+5 lignes, sous clé de fiche). Travail : `scratchpad\antifer_fonds\` (`trace.py`, `interieures.py`, `build.py`, `emboiter.py`, `dragages.py`, `etendues.py`, `mesures_gel2.py`, journaux `p*_*.log`).

**Tracé** (12 lignes, 1 656 sommets ; écart à l'axe du trait tous les 5 m, coupe de ±15 m ; objectif : médiane sous 5 m, 95 % sous 13 m) :
| isobathe | lignes, longueur | coupes sans trait | médiane | 95 % | source |
|---|---|---|---|---|---|
| 0 m | 2 ; 2,07 km | 29 % | 1,5 m | 4,8 m | coupes horizontales tous les 10 m (côte Nord, plage) |
| 2 m | 3 ; 3,10 km | 23 % | 1,5 m | 8,0 m | idem (côte Nord, front du terminal, Sud du port de service) |
| 5 m | 3 ; 3,29 km | 19 % | 1,0 m | 10,0 m | idem |
| 10 m | 1 ; 10,69 km | 56 % | 1,5 m | 11,5 m | limite de teinte bleu / bleu pâle, ramenée au trait sur les bandes côtières |
| 20 m | 1 ; 10,69 km | 23 % | 0,5 m | 2,5 m | limite de teinte bleu pâle / blanc, ramenée au trait |

- **Sans trait**, la limite de teinte est lissée sur 50 m :
  - le pointillé autour de la digue et des jetées (10 m) ;
  - la poche de la sonde 6,4 (10 m) ;
  - le front du terminal sous les cotes « 10 », « 5 », « 2 » (4 sommets lus pour chaque ligne) ;
  - le 2 m au Sud du port de service, sous « Fl.G.4s5M » ;
  - les crochets vers la jetée Sud, lus à l'œil.
- **Lignes emboîtées** : chaque isobathe est tenue à au moins 3 m de la suivante. Le 10 et le 20 sont confondus au pied intérieur de la digue (6 m d'écart), et les lignes ne longent ni ne traversent un ouvrage (marge de 12 m).
- **Isobathe 15 m non relevée** (`bornes` = 0, 2, 5, 10, 20), **écart à la décision d'ETDEL**. La carte ne la dessine que par morceaux : Sud du port de service, poche de la sonde 16,8, Nord de la digue. Ailleurs elle se confond avec le 20 m ou manque entre le 10 et le 20 (anneau de la digue, front du terminal). Une face entre le 10 et le 20 n'aurait alors aucune tranche.

**Entré à la fiche**
- Sondes : 23, plus la découvrante 4,4 soulignée. Écartée : le 23 posé sur la limite Sud-Ouest du chenal.
- Étiquettes : 6.
- Cercle de l'épave hydrographiée à 22 m : 605 887 / 489 995, rayon 47 m.
- Fonds dragués :
  - `ANT-DRGARE-0001`, chenal : 24,0 m sur la carte, soit **24,3 m** au ZH du monde, 215,1 ha. Ses limites sont parallèles à la route recommandée, à +272 m et −282 m de l'axe, médianes des tirets. L'entonnoir va jusqu'au cercle, de A26 et de A25 vers A27.
  - `ANT-DRGARE-0002`, zone d'évitage : 24,7 m sur la carte, soit **25,0 m**. Cercle ajusté sur 910 pixels : rayon 724,7 m, écart type 2,6 m ; Ø du SHOM : 1 450 m.
  - `ANT-DRGARE-0003`, port de service : 6,8 m `# ESTIME`, soit **7,1 m**, étendue « tranche » de 7,0 ha.
- Le dessous des tirets est blanc à 100 % pour les deux premiers. Le trapèze de l'appontement est au fond mesuré.
- Pied des ouvrages : tranche de 5 à 10 m (seule tranche voisine du 10 m), à plat à 10 m par la règle du plan d'eau sans lecture.
- Autres tables : `[fonds.carte.vues]`, secteurs, `[profils]` (5), `[apercus]` (+4), `[derives] sans_voisines_hors_patch`, `[gels.admis]` vide.
- **Cale** : gardée telle qu'au gel 1 (emprise, `INFORM` bas −3,20). C'est le moins intrusif : la changer rouvre le gel 1. Changer le seul pied rendrait la pente fausse sur la même emprise, et l'allonger jusqu'au fond (−11,66 m NM) la ferait traverser le bassin. **Aucun écart au gel 1.**

**Outil** (`releve_carte.py`, `poser`) : une cale découvre et n'est pas un estran hors du plan, sous la clé `[fonds.carte].cales_hors_estran`. Sans elle, `--cellule` s'arrêtait sur la cale (607 229 / 489 972).
- Non-régression de `--cellule`, ancien outil (HEAD) contre le nouveau, sur des copies des maîtres et des cellules du chantier 3D : sorties identiques. Port 2000 `3b007332…` (passe) ; Le Havre `d820c7de…` (s'arrête sur ses 7 estrans, comme avant).
- `relever` est inchangé depuis la tâche précédente. `fonds.py` n'a pas été touché.

**Contrôles du gel 2, sortie réelle**
- Relevé : 11 faces, une tranche chacune, voisines cohérentes. Teinte contraire listée sur 3 faces, toutes au pied des ouvrages : le vert des cubes, qui n'est pas un estran par décision. Tranches, en ha : estran 40,5 ; 0–2 m 25,9 ; 2–5 m 23,6 ; 5–10 m 118,8 ; 10–20 m 298,3 ; plus de 20 m 1 172,0.
- `fonds` : MNT 1 600 × 1 000, sans trou, de −37,0 à +135,8 m NM. Eau : 23,1 % dragué, 76,9 % carte, aucune maille sans mesure dans le patch. Paliers ok. **Gel 1 inchangé.**
- Sondes témoins (5) : 23,5 → −0,2 ; 23,0 → +1,0 (sur la limite du chenal, dans le dragage) ; 20,6 → −0,2 ; 6,8 → −0,2 ; **13,6 → −3,9 m**. 18 employées : au plus 1,2 m (13,9).
- `derives` : carte jamais plus profonde que le MNT, en 671 399 mailles.
- `exporteur` : **XX5ANTIF passe** (écart maître ↔ cellule 6,4 mm). **XX4ANAPP s'arrête** au contrôle « GDAL … géométries valides » :
  - à 1:45 000 aucun carré de sonde de 900 m n'est entièrement en eau, donc `derives_u4` a 0 sonde ;
  - `exporteur.py` l. 337 écrit alors un SOUNDG vide ;
  - changement le plus court, 2 lignes, non fait : `if sondes:` à la l. 337, et SOUNDG compté seulement s'il en a, l. 623.
- `releve_carte --cellule`, isobathes de la cellule face au relevé (objectif : 2 m et 6 m) :
  - 0 m : 0,6 / 5,4 m ; 2 m : 1,0 / 5,5 ; 5 m : 0,4 / 5,0 ;
  - **10 m : 5,0 / 9,0 ; 20 m : 3,5 / 8,0, objectif manqué** (10 et 20 à 3–6 m l'un de l'autre sur environ 2 km, limite connue du § 7.6.4) ;
  - estran : relevé 23,45 et 16,66 ha, cellule 23,52 et 16,60 ha ; aucun estran de la cellule hors du plan ;
  - la teinte verte « plan » (0,69 et 0,59 ha) ne mesure rien à 5 m par pixel.
- **Fond aux postes** (fond mesuré HOMONIM, au moins 20 m) : poste Ouest 27,9 m, poste Est 28,4 m, 100 m au Sud 27,8 m sous le ZH du monde.
- **Marches au bord du patch** (profondeur dedans − dehors, à ±7,5 m) :
  - coupe du chenal : médiane 0,0 m, 95 % 1,2 m, max 1,3 m (24,3 dragué contre 25,0 dehors) ;
  - bord Nord en mer : −0,55 m, max 1,35 m ;
  - bord Sud-Ouest : max 0,10 m ;
  - **bord Sud : −2,2 m en médiane, max 3,75 m** (carte 15,2 m contre HOMONIM 17,7 m) ;
  - plage : −0,7 m, max 1,8 m.
- **Pied du 20 m** : 1 014 mailles avec une marche de plus de 2 m entre voisines en eau, au plus 12,5 m (palier de 10 m au pied de la digue, puis fond mesuré de 25 à 30 m). Bords des dragages : jusqu'à 6,9 m, l'évitage à 25,0 étant **moins profond** que le fond mesuré des postes (28 m).
- **Relief hors du patch** : MNT − LiDAR HD médiane 0,000 m, 99 % sous 0,06 m, max 3,66 m. Passages Nord et Sud : de +3,2 à +112,6 m, **plus d'aplat faux**.
- **Deux relances** (`fonds --ecraser`), mêmes empreintes : `mnt_maitre.tif` `9524dd8a664d`, `XX5ANTIF` `d70502be32b9`, `XX4ANAPP` `2fe763e36053`, `carte_tranches` `86de66136588`, `carte_isobathes` `d95e08237386`, `carte_chenaux` `71cf8dbdd535`, `carte_sondes` `3ef1ea65fcde`, `DRGARE_A` `d3b46c80b807`.

**Vues regardées**
- `build\apercus\antifer\` (sans carte, montrables) : `fonds_teintes.png`, `fonds_teintes_port.png`, `fonds_ombrage.png`, `fonds_origine.png`, `fonds_profils.png`, `cellule_*.png`, `cellule_u4_*.png`, `cellule_plan_*.png`. Le profil de l'appontement montre le bloc plein du tablier jusqu'au fond ; celui du port de service, la marche de 8,5 m au pied de la cale.
- Avec la carte : `Monde\sources\etdel\carte_shom_antifer\controle\releve\releve_*.png` (7) et `...\controle\cellule\plan_shom_cellule_*.png` (7). L'outil écrit ces superpositions dans `build\` ; je les ai déplacées.
- Vu : 0, 2 et 5 m sur leurs traits ; cercle sur ses tirets ; 20 m sur son trait.

**Faux ou douteux**
- Entonnoir A26 → cercle tracé droit, alors que les tirets réels sont courbes, jusqu'à environ 80 m plus au Nord. Côté A25–A27, 90 m fermés sans tirets.
- Isobathes de 30 m dans la cellule, tirées du fond mesuré, absentes de la carte.
- Une miette de 5 m au pied de la cale dans la cellule.
- Le témoin 13,6 est le seul point de cote entre le 10 et le 20 m au Nord de la digue.
- Le titre des superpositions dit encore « 1 m par pixel ».
- Copies des maîtres et des cellules du Havre et de Port 2000 restées sous `controle\nonreg\` : leur suppression a été refusée par une garde de sécurité, à faire à la main.

**À trancher par ETDEL**
- Isobathe 15 m.
- Entonnoir du chenal.
- Palier à 10 m au pied de la digue (marches jusqu'à 12,5 m).
- Évitage à 25,0 m contre fond mesuré à 28 m.
- Cale gardée.
- Correctif de l'`exporteur` pour la cellule U4.

**Pour `docs/30_monde.md`**
- § 7.4.2 : relevé donné par la fiche (tracé sur l'axe du trait, emboîtement, clé `cales_hors_estran`) ; objectif d'Antifer.
- § 7.8.1 : la cellule U4 sans sonde arrête l'`exporteur` ; `--cellule` écrit des vues de la carte dans `build\`.

## Références
**Documents utilisés** : `.claude/taches/monde_antifer_fonds.md`, `monde_antifer.md` ; journaux `monde_antifer_fonds_preparation.md`, `monde_antifer_releve_outil.md`, `monde_antifer_fonds_outil.md`, `monde_port_2000_fonds.md` ; `docs/30_monde.md` § 7.4.2, 7.6.4, 7.8.1, 7.8.2 ; `outils/monde_s57/releve_carte.py`, `fonds.py`, `derives.py`, `exporteur.py` ; carte du SHOM d'ETDEL recalée ; SHOM Réglementation de la navigation (RECTRC, FAIRWY, RESARE) ; HOMONIM 2015 ; IGN LiDAR HD.
**Documents utiles** : `config/zones/port_2000.toml` ; SHOM INT 1 (limites de dragage, épaves hydrographiées) ; NGA Pub 191 § 5.19.

## Relecture de l'agent principal (15/11/2026)
- **État du dépôt** : fiche, maître (`maitre.gpkg`, `mnt_maitre.tif` nouveau), `fonds.py`, `releve_carte.py`, registre modifiés, non commités ; rien d'autre.
- **Mesuré par moi sur `mnt_maitre.tif`** (1 600 × 1 000 mailles de 5 m, aucune sans donnée, minimum −37,0 m NM : aucun pixel à −999,9) : centre de l'évitage 25,00 m sous le ZH du monde, axe du chenal 24,30, postes 27,90 et 28,52, entre l'appontement et l'évitage 28,22, port de service 7,10, pied intérieur de la digue 9,99. Marches entre mailles voisines en eau : 12,5 m au plus, cinq au-delà de 10 m, toutes au pied de la digue (musoir et face intérieure). Un premier compte de ma main (48 m) était faux (masque mal décalé), refait.
- **Vues regardées** : fonds du port, profils, superposition de la cellule sur la carte à l'appontement (isobathes 10 et 20 sur les limites de teinte, à 3 à 6 m l'une de l'autre au pied de la digue).
- **Non revérifié par moi** : le tracé ligne par ligne et ses écarts à l'axe du trait, les sondes témoins, les écarts cellule ↔ relevé, les marches aux bords du patch, les deux relances, la non-régression de la clé `cales_hors_estran`.
- **Copies laissées** sous `sources\etdel\carte_shom_antifer\controle\nonreg\` (66 Mo, maîtres et cellules du Havre et de Port 2000) : leur suppression a été refusée à l'agent par une garde ; je ne la fais pas à sa place, c'est dit à ETDEL.
- **À reprendre avant de proposer le gel 2** : l'entonnoir du chenal sur ses tirets réels (courbes, jusqu'à 80 m) ; puis selon ETDEL : isobathe 15 m, sonde 13,6 employée ou témoin, évitage face au fond mesuré, correctif de l'`exporteur` pour XX4ANAPP.

## Passe de corrections (15/11/2026)
Aucun commit. Modifiés depuis la remise précédente :
- `config/zones/antifer.toml` (contours du chenal et de l'évitage, ordre des sondes, 15 m) ;
- `outils/monde_s57/exporteur.py` (+3 / −2 lignes, l. 337–338 et 624) ;
- `maitres/antifer/`, `build/`.

`releve_carte.py` et `fonds.py` ne sont pas touchés. Copies de non-régression : `scratchpad\antifer_fonds\nonreg_exp\` seulement, rien sous `Monde\sources` hors des vues.

**Décisions d'ETDEL appliquées**
- **15 m** : abandonné, la raison est écrite à la fiche près de `bornes`.
- **Évitage** : gardé à 25,0 m ; la marche à son bord reste, jusqu'à 6,9 m face aux postes à 28 m.
- **Sonde 13,6** : employée, rangée en dernier dans la liste ; les témoins sont les rangs multiples de 5, et la découvrante 4,4 prend son rang. La raison est écrite à la fiche ; le tirage des autres zones ne change pas.
  - La 13,6 tombe maintenant à 13,7 m dans le MNT (écart +0,1).
  - Témoins : 23,5 → −0,2 ; 23,0 → +1,0 (sur la limite du chenal) ; 20,6 → −0,2 ; 6,8 → −0,2 ; −4,4 → +0,4. Écart maximal **3,90 → 0,99 m**.
  - 18 sondes employées, au plus 1,21 m.
- **`exporteur`** : la bande sans sonde n'écrit plus d'objet de sondes et le contrôle ne l'attend plus.
  - Non-régression : cellules du Havre et de Port 2000 exportées par HEAD puis par le nouvel outil, dérivés refaits dans le dossier de travail. **Mêmes octets** : XX5LEHAV `bb14287062f292de`, XX4LHAPP `7aa9d7363bfa9f7a`, XX5P2000 `f5fa01a12f6b0138`, XX4P2APP `14ce9742cc41c629`, CATALOG `397acd9a…` et `7145c201…`.

**Repris sans décision**
- **Entonnoir Nord-Est** : la limite suit maintenant les tirets réels de A26 sous le musoir (12 points de tirets moyennés par tronçons de 40 m). Écart médian aux tirets **2,1 m** (17,5 m pour la droite d'avant).
  - Elle s'arrête où les tirets remontent vers le trapèze de l'appontement (605 041 / 491 254), puis rejoint le cercle par 352 m sans tirets.
  - Côté A25–A27 inchangé (écart médian 13,6 m, mesure brouillée par le texte « Iso.G.4s A27 »).
  - `ANT-DRGARE-0001` passe de **215,13 à 219,12 ha**, toujours à 24,3 m ; recouvrement avec l'évitage : 0.
- **Miette de 5 m au pied de la cale : laissée.** C'est l'isobathe de la cellule autour du pied découvrant de la cale (−3,2 m NM, gel 1) face au bassin à 7,1 m. L'ôter demande de changer la cale, donc de rouvrir le gel 1.

**Contrôles du gel 2, sortie réelle** (deux relances `--ecraser`, mêmes empreintes)
- Relevé inchangé : 11 faces, isobathes face à la carte identiques. Empreintes `carte_tranches` `86de66136588`, `carte_isobathes` `d95e08237386`.
- Isobathes de la cellule face au relevé :
  - 0, 2 et 5 m inchangés (95 % entre 5,0 et 5,5 m) ;
  - **10 m : médiane 5,0 → 4,7 m, 95 % 9,0 m** ; 20 m : 3,5 / 8,0 m, inchangé. **Toujours hors objectif.**
- Carte jamais plus profonde que le fond : 671 398 mailles (671 399 avant).
- Fonds dragués à leur cote, aucune maille au-dessus.
- Sondes de la cellule : 115 (117 avant).
- Gel 1 inchangé, aucun écart admis.
- Aucun estran de la cellule hors de celui du plan.
- Valeurs inchangées :
  - fond aux postes 27,9 et 28,4 m ;
  - marches à la coupe 1,3 m au plus, bord Sud 3,75 m au plus ;
  - pied du 20 m : 1 014 mailles, jusqu'à 12,5 m ;
  - relief hors du patch identique.
- Nouvelles empreintes : MNT `ed2d18e006dc` (avant `9524dd8a664d`), `DRGARE_A` `39ead7fd0992`, `carte_chenaux` `e7653dd15483`, `carte_sondes` `c2eebfe74ff2`.

**Cellules**
- XX5ANTIF `bbbe3f4168ab` : passe, 92 objets.
- XX4ANAPP `a32832e9e7dd` : **passe maintenant**, 91 objets de 8 classes, sans sonde, relue par GDAL et par le lecteur de Pytheas. Le catalogue est écrit.

**Vues regardées**
- Sans carte : `D:\CLAUDE_CODE\_SIMU\chantiers\antifer\build\apercus\antifer\` (`fonds_*.png`, `cellule_*.png`, `cellule_u4_*.png`, `cellule_plan_*.png`).
- Avec carte : `D:\CLAUDE_CODE\_SIMU\Monde\sources\etdel\carte_shom_antifer\controle\cellule\plan_shom_cellule_*.png` et `...\controle\releve\releve_*.png`.
- Ce que j'y vois :
  - l'entonnoir longe les tirets sous le musoir ;
  - le cercle est sur ses tirets ;
  - la cellule d'approche reprend la cellule de port sans sondes.

**Reste faux ou douteux**
- La fermeture de 352 m sans tirets entre l'entonnoir et le cercle (où s'arrête le dragué face au trapèze : lecture de ma part).
- Les isobathes de 10 et 20 m de la cellule restent hors objectif.
- L'anneau de 30 m près de A26 et les 30 m des postes, tirés du fond mesuré, absents de la carte.
- La miette de 5 m à la cale.
- Le titre des vues dit encore « 1 m par pixel ».

**Références de la passe** : `.claude/taches/monde_antifer_fonds_corrections.md` ; ce journal et sa relecture ; `docs/30_monde.md` § 7.4.2, 7.6.4, 7.8.1, 7.8.2 ; `outils/monde_s57/exporteur.py`, `derives.py` ; `config/zones/port_2000.toml`, `le_havre.toml` (non-régression).

## Relecture de l'agent principal, passe de corrections (15/11/2026)
- **Diff de `exporteur.py` lu** : +3 / −2, l'objet de sondes n'est écrit et attendu que s'il y a des sondes ; rien d'autre.
- **Remesuré par moi sur `mnt_maitre.tif`** : centre de l'évitage 25,00 m, axe du chenal 24,30, postes 27,90 et 28,52, port de service 7,10, pied intérieur de la digue 9,99 ; minimum −37,0 m NM, aucune maille sans donnée ; cinq marches de plus de 10 m entre mailles voisines en eau, 12,5 m au plus, comme avant. Fiche : 23 sondes, la 13,6 en dernier.
- **Vue regardée** : cellule sur la carte à l'évitage : le cercle dragué est sur ses tirets, la limite Nord-Est du chenal suit les tirets sous le musoir puis rejoint le cercle en ligne droite (352 m sans tirets).
- `controle\` ne porte plus de copies ; les deux cellules et le catalogue sont dans `build\enc\ENC_ROOT`.
- **Non revérifié par moi** : les écarts des témoins, les écarts cellule ↔ relevé, la non-régression de l'`exporteur` (mêmes octets), les deux relances.
- **Gel 2 proposé à ETDEL** le 15/11/2026 avec ce qui reste hors objectif ou douteux : isobathes 10 et 20 de la cellule (4,7 et 3,5 m en médiane pour 2 m), fermeture de 352 m de l'entonnoir, marche de l'évitage face aux postes, isobathe de 30 m absente de la carte, miette de 5 m à la cale, bord Sud (3,75 m au plus).
