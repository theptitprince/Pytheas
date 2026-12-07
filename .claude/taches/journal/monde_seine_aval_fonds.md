<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_fonds (agent monde_s57) -->
# Seine aval, étape 4 : fonds (26/11/2026) — MNT et fonds dragués faits ; dérivés et cellule seulement en copie jetable
Rien de commité ni de repère posé. Modifiés : `outils/monde_s57/squelette.py` (+14/−8), `outils/monde_s57/fonds.py` (+3/−3, dont 2 lignes de docstring), `config/zones/seine_aval.toml`, `maitres/seine_aval/maitre.gpkg` ; créé `maitres/seine_aval/mnt_maitre.tif`. Journaux : `build/journaux/seine_aval/` (1 à 8).

**Deux écarts aux consignes, à trancher.** (a) INFORM des cales du bac RPJ-SLCONS-0131/0132 : « bas +2.40 » → « bas +2.40 m » (et +2.30), dans `quoi` de la fiche : `fonds.pente` exige ce format et s'arrête sinon ; valeur et trait inchangés, mais c'est un écart au gel 1 (attribut). Revenir : retirer « m » ; `fonds` s'arrête. (b) `[fonds].sondes_dans_dragues = false` au lieu de true : `fonds.caler` (l. 477) s'arrête sur true sans aucune sonde ; ici sans sonde, même fond et même DRVAL1. Revenir : true dès que l'outil garde ce cas.
**Point 0, `OBJNAM`.** Aucune fiche n'a d'`objnam` dans `[[squelette.ouvrages]]` (antifer, le_havre, seine_estuaire : aucune ; seine_estuaire porte `watlev`). `squelette.ajouter` : `| ({"OBJNAM": o["objnam"]} if "objnam" in o else {})` à côté de `watlev`, + docstring. Fiche : 0115 « PJ2M - poste 2 amont » (OSM node/13743772452), 0125 « Poste PJ 40 » (OSM way/1248868066). Trait inchangé.
**Point 1, fleuve.** `squelette.fleuve_de(fiche, emprise)` (le bloc retiré de `dessiner`, 9 lignes), appelée par `dessiner` et `fonds.Milieux` (`terre_mer(..., squelette.fleuve_de(fiche, boite))`). Boîte du MNT : la relation 4107891 est rendue entière ; 12043191, à plus de 1 500 m, n'est pas lue (sans effet).
**Preuves.** Copie jetable `build/preuve_points01/` (outils de HEAD puis modifiés ; une zone à la fois : `squelette`, `fonds`, `derives`, `exporteur` ; `resultats.json`) : les 5 zones à étape 4 identiques avant/après, maître, MNT, dérivés (contenu ; le fichier change d'horodatage), cellules. SHA-256 (12) : antifer 82c7e41267e5 / MNT 260b224d7308 ; le_havre b317706f0f36 / 0fd543e951ce ; havre_bassins ab06f6986ef2 / e96ba19c6b21 ; port_2000 d46529348d04 / 4f19a9d31daa ; seine_estuaire 3bac9314131d / 1b167defc7f6 ; cellules XX4ANAPP f01fdd5e, XX4HBAPP b2708249, XX4LHAPP 8a19f47d, XX4P2APP d2a1d95e, XX4SEAPP f84716c5, XX5ANTIF 3481dc3a, XX5LEHAV 4da8d7a8, XX5LHBAF 0b24812f, XX5P2000 d7ccf364, XX5SESTU b487e34f. Bases : `derives` et `exporteur` rejoués pour base_mers et base_large_neville : XX3MERSB 7d14aec19fd1, XX3LNEVI 722b6a56aeff, identiques avant/après et à `build/enc` (l'exporteur finit sur le raccord des bandes, la copie n'ayant pas toutes les cellules de bande 3) ; les 26 autres bases non rejouées (n'appellent ni `Milieux` ni `ajouter`). Refactor exécuté : `squelette --ecraser seine_aval` (copie jetable) redonne le gel 1, mêmes 4 écarts à fd77306.

**Carte 7419 dans le contour** (5 m) : aucune sonde ni isobathe cotée. Bande blanche entre tirets fins = chenal « Maintained depth 6,3 m » ; ses tirets suivent FAIRWY FR000050120100003 (SHOM Réglementation, DRVAL1 6,3). Évitage : tirets arrondis = RESARE FR000017491500001, sans cote ; blanc dans le chenal, **bleu dans ses deux renflements** (2,83 et 2,70 ha, 73 et 99 % bleu). Bande bleue jusqu'aux rives, valeur non lue. Estran vert en rive gauche de la coupe aval à 634 030 (46 ha), bordé d'un trait en longs tirets épais (non employé) ; vert aussi, non relevé : un filet de 400 m² jusqu'à 634 300 et la darse de la Rivière du Commerce (~0,5 ha, décor). « (3̲3) » vers 633 640 / 471 975 : entre parenthèses, contre une balise, hauteur découvrante d'un objet, douteux : `hors_position`, non employé.
**Fiche.** `[fonds]` : `fermetures = []`, `raccord_dragues = 0.1`. `[fonds.carte]` : source `telechargements/shom_raster_marine_seine_aval_5m`, `secours = []`, relevé donné par la fiche, `bornes = [0.0]`, isobathe 0 = limite mesurée de la teinte verte (± 5 m), 6 étiquettes, `cales_hors_estran`, 11 étendues, vues, secteurs. `[derives].sans_voisines_hors_patch`. `[profils]` : axe (milieu des bords FAIRWY), deux travers. `[niveaux].pbma_nm = −4.40` ESTIME (PBMA de Honfleur sur le zéro de la carte, hors du contour seulement). `[sources].relief_large` → `ign_decor_baie_de_seine` (l'ancien jeu n'a pas de `source.toml`). `zh_carte` gardé, hypothèse.
**Relevé** : 390,3 ha (100,1 % de l'eau), estran 46,3 ha, isobathe 0 3,37 km, 11 étendues 138,1 ha sans chevauchement. Aucun côté ajusté (au pas de 5 m, moins de 0,5 pixel noir par mètre) : limites = polygones du SHOM, vus sur la carte.
**Fonds dragués**, 6,3 m → DRVAL1 **6,2 m** au ZH du monde : 0001 chenal 100,24 ha (mention) ; 0002 évitage 22,42 ha (RESARE dans le chenal ; renflements bleus laissés à la bande bleue) ; 0003 chenal amont 3,50 ha (FAIRWY 0600003 sans DRVAL1). **Souilles** `estime` (front porté à 1 m côté chenal, à 1 m des terres, jusqu'au bord du chenal) : S06 0004 2,46 ha, front 697 m (quai Roll, plate-forme roulière, appontement 0101), 35 m de large ; S07 0005 2,38 ha, 426 m (8 MORFAC), 56 m ; S08 0006 0,24 ha, 88 m (2 MORFAC), 27 m ; S10 0007 1,40 ha, 199 m (3 MORFAC), 70 m ; S11 0008 2,28 ha, 313 m (0116, 5 MORFAC), 73 m ; S12 0009 1,10 ha, 147 m (0121), 75 m ; S13 0010 0,19 ha, 31 m (face de PJ 40), 61 m ; S14 0011 1,93 ha, 438 m (0126, 0128, 5 MORFAC), 44 m. Toutes sur le bleu, par la décision. **S09 sans souille** : écart à la lettre de la décision (cales de bac, pas un poste à quai).
**Contrôles.** Axe (6 245 m, S06 au milieu de l'évitage) : 6,20 m partout, 0 point au-dessus de DRVAL1. Marches au raccord : 9 428 paires, aucune au-delà de 0,5 m ; raccord : 0 maille creusée. Gel 1 / fd77306 : 4 écarts (OBJNAM ×2, INFORM ×2). `fonds` : ZH, PM95, dragués, MNT (−13,07 à 54,55 m NM) passés ; **arrêt aux paliers** (29,9 % de la tranche « plus de 0 m » à 6,20 m : bande bleue plate). Copie jetable (dérivés corrigés, ci-dessous), deux passes aux mêmes octets : XX5RADPJ 5372036bb6c5, XX4RPAPP 1574fff82395 ; carte jamais plus profonde que le MNT (156 042 points) ; isobathe 0 cellule → carte médiane 1,2 m, 95 % 6,5 m ; carte → cellule 1,2 / 6,3 m (le 95 % dépasse 6 m) ; **estran de la cellule hors de la carte, 5 morceaux** : darse (634 363 / 472 149, vert de la carte non relevé), deux au pied de la rive gauche plate à 6,2 m (635 573 / 469 914, 636 105 / 469 292), un près de la cale 0131 (635 142 / 470 504), un au ponton à feu du bac (634 595 / 471 150, 1 090 m², cause non établie).
**Outils (arrêt sur ces points).** (1) Pente de la bande bleue jusqu'à la rive : `fonds.caler` l. 434-439 ne sème la rive que pour l'estran (`n = eau if k else len(points)`) ; sous une clé, semer la rive de toutes les tranches et la garder pour k ≥ 1 (le `clip` la met à 0), ~4 lignes. Aujourd'hui la bande hors estran reste à 6,2 m jusqu'à la rive (centiles 5/50/95 : 0,67 / 5,85 / 6,20 m). (2) Estran au LiDAR HD : non lu dans l'eau (`composer`), l'estran est triangulé de l'isobathe 0 à la PM95 ; ~6 lignes sous une clé. (3) `caler` l. 477 avec zéro sonde, une ligne. (4) `derives.py` l. 385 : l'`assert` des poches d'eau sans maille (gel 1 : 3 et 0,5 m², 634 228 / 471 478) ; le bloc de 5 lignes de `chantiers\seine` les met à l'estran ; sans lui, pas de dérivés : `build/enc` de la copie de travail n'a pas de cellule seine_aval, elle est dans `build/essai_derives_poches/`.
**Contredit au gel 1 (rien modifié du trait)** : trait épais en tirets le long de l'estran rive gauche (digue submersible probable), absent ; les deux poches d'eau.
**Douteux** : valeur de la teinte bleue ; zéro de la carte ; isobathe 0 à ± 5 m ; pixels blancs dans le renflement Nord-Est (0,37 ha) ; front de S13 ; souilles ESTIME. Aucune tuile de 15 de plus (contour inchangé). Aucun téléchargement.
**Vues** (`D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\`) : `etendue_RPJ-DRGARE-0001.png` à `-0011.png`, `profil_chenal.png`, `fonds_teintes.png` (ensemble), `fonds_profils.png`, `fonds_ombrage.png`, `fonds_origine.png`, `releve\` ; cellule : `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\essai_derives_poches\build\apercus\seine_aval\plan_shom_cellule_*.png`. Rien dans `captures\`.
**Pour `docs/30_monde.md`** : `squelette.fleuve_de`, lue par `fonds` ; `objnam` des ouvrages de fiche ; carte sans sonde : relevé donné par la fiche, borne 0, limites aux polygones FAIRWY/RESARE du SHOM vus sur la carte ; aucune étendue sur le bleu (renflements de l'évitage) ; méthode des souilles (question 71) ; INFORM des cales « bas +x.xx m » ; les quatre manques d'outil.

## Reprise 1 (26/11/2026, décision sur l'accord général d'ETDEL ; gel 1 validé par ETDEL, repère `seine_aval-gel-1` sur 06192a6)
- **`fonds.caler`**, trois changements, chacun sous une clé de fiche ; sans la clé, le code d'avant :
  - `[fonds].rive_zero` : la rive du maître est semée au zéro hors de l'estran, et chaque tranche est triangulée sur tous les points. Ajout `RIVE_POSTE` = 60 m (ESTIME) : à moins de 60 m d'un appontement porté ([[squelette.ouvrages]] à `terre`), pas de rive au zéro, et l'eau hors des étendues prend au moins leur cote (côté profond, classe G). Sans cela, l'eau étroite derrière PJ2M finissait en pointe de 0,75 m, que `derives` ne borne pas (DEPARE 2 m sur 0,75 m, arrêt).
  - `[fonds].estran_lidar = 2.3` : là où le LiDAR HD dépasse +2,3 m NM, il donne le fond de l'estran. Sous cette cote, le MNT du vol porte l'eau du jour : 98 % des 18 506 mailles de l'estran sont entre +2,0 et +2,5 (médiane +2,11). Il ne prend donc que 702 mailles (3,8 %). Le reste est triangulé de l'isobathe 0 à la PM95.
  - Cas sans sonde, dans `caler` (`tous` vide) et dans `controler` (lot vide sauté). `sondes_dans_dragues = true` est remis.
- **Preuve aux mêmes octets** (`build/preuve_points01/`, `resultats.json`), pour antifer, le_havre, havre_bassins, port_2000 et seine_estuaire : maître, MNT, dérivés (comparés par contenu) et les 10 cellules. Deux passes, toutes identiques à « avant » :
  - `apres2` : les trois changements ;
  - `apres3` : `fonds.py` final. Les 5 zones sont identiques, maître, MNT, dérivés et 10 cellules ; les journaux apres3/*.log sont tous en code 0.
- **Les 26 bases** n'ont ni `fonds.caler`, ni `fonds.Milieux`, ni `squelette.fleuve_de` sur leur chemin :
  - `outils/monde_socle/base_fonds.py:60` : `from outils.monde_s57.fonds import TEMOIN, Grille, combler, epaisseur, lire, profil` ;
  - `base_fonds.py:271, 305` ne lisent de `releve_carte` que `TEINTES` et `TOLERANCE` ;
  - `base_terre.py:278` appelle `squelette.terre_mer(…, eaux, emprise)` sans `fleuve`.
- **Poches** :
  - Deux poches d'eau de la courbe PM95, trous de RPJ-LNDARE-0002 en rive gauche :
    - 634 226 / 471 480 : 0,5 m², 0,3 m de large ;
    - 634 228 / 471 478 : 3,0 m², 0,6 m de large.
    - Aucune n'a de centre de maille.
  - Elles sont fermées à la terre dans le maître. LNDARE-0002 est marqué `ecart` avec son motif ; RPJ-COALNE-0010 et 0011 sont retirées, leurs identifiants gardés dans `ids`. Les entrées `[gels.admis]` sont gardées : l'outil ne s'en plaint pas.
  - Vues : `relecture\poches_avant.png`, `poches_apres.png`, `poches.png` (vue de fiche neuve) ; tous les aperçus de `relecture\` sont refaits.
- **Gel** : `fonds` contrôle maintenant contre `seine_aval-gel-1` sans erreur. Résultat : « squelette inchangé », aucun écart listé.
- **6,3 → 6,2 m** (écrit dans la fiche) :
  - 6,3 m sous le ZH de la carte (−4,97 m NM) font −11,27 m NM, soit 6,28 m sous le ZH du monde (−4,99 m NM, 2 cm plus bas).
  - Arrondi au décimètre vers le haut-fond (§ 7.6.4) : DRVAL1 6,2 m.
  - Fond du MNT : −11,19 m NM, soit 6,22 m sous le zéro de la carte, 8 cm moins profond que le publié.
- **S09**, chemin qui maximise la moindre profondeur sous le ZH du monde (BM du coefficient 120), du pied de la cale au chenal :
  - rive gauche (0131, pied +2,40 m NM) : relié avec 0,97 m d'eau au moins ;
  - rive droite (0132, pied +2,30 m NM) : relié avec 2,91 m d'eau au moins.
  - Les deux sont reliés : la règle du port fermé (§ 7.10.5) n'est pas en cause.
- **Chaîne dans la copie de travail**, journaux `build/journaux/seine_aval/r1_*.log` : `squelette`, `releve_carte`, `fonds` (code 0, tous les contrôles passés), `derives`, `exporteur`, `apercu`, puis `--cellule`.
  - Paliers : 2,3 % au plus.
  - Axe du chenal : 6,20 m partout, 0 point au-dessus de DRVAL1.
  - Bande hors des étendues, centiles 5/50/95 : 0,36 / 3,61 / 6,18 m.
  - Raccord : 252 mailles creusées. Marches de plus de 0,5 m : 20 paires, de 0,50 à 0,71 m, toutes plus profondes dans l'étendue (pente de 1/10 en diagonale) :
    - 631 600 / 472 100 ; 632 000 / 472 300 ; 632 300 / 472 400 ; 633 500 / 472 400 ;
    - 636 300 à 636 500 / 469 400 à 469 700 (S14).
  - Deux passes aux mêmes octets : XX5RADPJ 0f3b409b12b2, XX4RPAPP 4c712e606f57.
  - Carte jamais plus profonde que le MNT : 156 026 points.
  - Isobathe 0 : cellule → carte, médiane 1,2 m, 95 % sous 7,1 m ; carte → cellule, 1,2 / 6,3 m. Le critère des 95 % sous 6 m n'est pas tenu.
- **`--cellule` s'arrête**, au contrôle « estran de la cellule hors de l'estran du plan » : 5 morceaux, dont 0,25 ha à Port-Jérôme, d'où l'écart médian de 2 248 m de l'isobathe 0 dans ce secteur.
  - Ils étaient déjà là avant `rive_zero` et `estran_lidar`, aux mêmes endroits : ces clés n'en sont pas la cause.
  - Sous chacun, le MNT est en eau, de 0,01 à 2,3 m sous le ZH. Aucune maille d'eau du maître n'est au-dessus du ZH (0 sur 155 988). La cellule y porte pourtant une DEPARE de −9,8 à 0 m.
  - Deux des cinq tiennent aux cales du bac (635 128 / 470 499 et 635 392 / 470 865), au-delà des 5 m de `cales_hors_estran`.
  - Cause probable : `derives` donne à une face la bande lue au point intérieur, par interpolation des nœuds. Près de la rive, ces nœuds mêlent la terre (jusqu'à +4,8 m NM, d'où −9,8).
  - C'est hors de mon périmètre (`derives.py`), et non corrigé. La carte y est moins profonde que le fond : côté sûr.
- **Vues**, dans `D:\CLAUDE_CODE\_SIMU\chantiers\seine_aval\build\apercus\seine_aval\` :
  - `fonds_teintes.png` (bande bleue désormais en pente, isobathes 2 et 5 dedans) ;
  - `profil_chenal.png` ;
  - `etendue_*.png` ;
  - `plan_shom_cellule_*.png` (refaits par `--cellule`) ;
  - `relecture\` (poches comprises).
- **Ce qui reste** :
  - le contrôle des estrans de `--cellule` (`derives`, à la session « monde ») ;
  - le critère des 95 % de l'isobathe 0 ;
  - rien d'autre à relancer.
  - `RIVE_POSTE` (60 m) et le seuil de 2,3 m sont ESTIME.
  - Les cellules sont dans `build/enc` de la copie de travail.

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_fonds.md`, `monde_voies_regles.md` ; journaux `monde_seine_aval_carte.md`, `monde_seine_aval_squelette.md`, `monde_seine_reprise_fonds.md` ; `docs/30_monde.md` § 7.3.4, 7.4.2, 7.6.4, 7.8.1 à 7.8.3, 7.10.5, question 71 ; `config/zones/seine_estuaire.toml`, `antifer.toml` ; `outils/monde_s57/releve_carte.py`, `fonds.py`, `derives.py` ; SHOM carte 7419 (vues du 25/11/2026), Réglementation (FAIRWY, RESARE), Balisage (MORFAC), RAM 2025 ; OSM (02/11/2026).
**Documents utiles** : `config/zones/port_2000.toml` ; `chantiers\seine\outils\monde_s57\derives.py` (bloc des poches) ; cartouche de la 7419 ; HAROPA, cotes des postes.
