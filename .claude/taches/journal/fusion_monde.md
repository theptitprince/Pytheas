<!-- ETDEL © 2026 — journal de la tâche fusion_monde (orchestrateur du monde), 07/12/2026 -->
# fusion_monde : rapport (tenu à jour à chaque étape)

Chantier `chantiers\fusion_monde`, branche `chantier/fusion_monde`, départ f3079be (monde 0fc43c5735c4).
Commandes depuis `Pytheas\monde_production` avec `.venv\Scripts\python.exe -m …`, et à chaque commande :
`SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` et
`PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`.

**Quel `pytheas` est importé** : l'environnement commun (`.venv`, jonction vers `_SIMU\Pytheas\monde_production\.venv`)
installe `pytheas` en éditable depuis `_SIMU\Pytheas` (dossier principal). Sans rien, `import pytheas` donne
`D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\__init__.py` (0.29.0). Avec le `PYTHONPATH` ci-dessus, il donne
`D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas\pytheas\__init__.py` (vérifié) : toute la chaîne tourne ainsi,
sans toucher l'environnement commun.

## État pour une reprise
- **10/12, 16 h 50. Recette CONFORME** (monde 618882b42f09 inchangé ; `fusion_monde_chaine.md`, étapes 6b, 6c, 5b, 7, 8) :
  deux contrôles de la recette mis d'accord avec la règle écrite (6f79608, `test_fenetres_cuves` 7 essais) ; recette
  574 OK, 0 échec, 8 non contrôlés ; `paquet` rejoué après elle, `paquet.json` aux mêmes octets (325be1b3…7aa26), version
  inchangée ; table des octets : 40 hors classe sans classe dans l'outil (38 `altitude.*` de 19 tuiles de 15 listées et
  non écrites avant, 2 remarquables copiés d'une banque inchangée), voir l'étape 7. **Preuve FAITE** (27 défauts sur
  27, 18 h 38). **Copie figée** : `build\sauvegardes\618882b42f09\` (`monde`, `derives`, `enc`, 1 850 fichiers aux
  octets de `build`). **Table des octets passée** (étape 7b, code 0, 257 écarts tous classés) après deux classes
  ajoutées à `octets.py` (tuile de 15 déjà listée écrite par une zone nommée ; remarquable neuf posé par une zone
  nommée). Rien ne tourne, tout est commité. Reste à la session principale : reporter le texte ci-dessous dans
  `docs\30_monde.md` (et les deux classes de la table des octets), fusion.
- **Texte proposé pour `docs\30_monde.md`** (à reprendre par l'agent principal) :
  - l. 564 (contrôle par fenêtre de la base) : « Au niveau 15, le contrôle d'une fenêtre de la base juge chaque maille
    de 25 m de son contour par une seule voie : dans le contour d'un maître fin, par le contrôle de ce maître (son MNT
    au bit près) ; ailleurs, égale au MNT de la fenêtre au bit près, sauf une maille différente en mer de la base (sous
    la PM95 du lieu), que la toile change : elle est jugée par le contrôle « Fonds du monde », qui recalcule toute la
    règle des grilles à 1 mm. Le rapport donne le décompte de chaque voie. »
  - cuves mitoyennes : « Le plus haut point construit d'une cuve inscrite ne compte pas une face au-dessus de son faîtage
    que porte un voisin mitoyen (bâtiment à moins de 0,5 m du centre de la face, au faîtage pas plus bas qu'elle, 5 cm
    près) : même règle que pour le bâti ordinaire ; tolérance inchangée (5 cm). »
- **10/12, 15 h 20. Chaîne finie, recette NON CONFORME** (`fusion_monde_chaine.md`, passe du 10/12) : monde 618882b42f09,
  `paquet.json` SHA-256 325be1b30daeaa46491b0a5d03353d42d9f41848886437600f6018e7af07aa26. 2 échecs sur 582 : (a) fonds de
  base_seine_aval au niveau 15 (tuiles neuves de seine_aval) ; (b) cuve RPJ-SILTNK-0244 de seine_aval, 10 cm trop haute.
  Aucune des anomalies attendues (questions 3, 4, 5) n'est vue par la recette. Ni preuve ni copie figée. Rien ne tourne.
  Arrêt sur la consigne : rien n'est corrigé, en attente du choix de la session principale.
  Recette : 572 OK, 2 échecs, 8 non contrôlés (cellule et carte de base_auge, base_risle, base_saint_lo, base_douve,
  sans `[s57]`). Les questions 3 (la Test), 4 (seine_aval, gel 4) et 5 (3 faces de base) ne sont pas contrôlées par la
  recette : elles ne sont pas levées. Les 4 flotteurs de la PM95 ne sortent plus (bouées en eau : OK partout).
  Options :
  - (a) base_seine_aval, « grilles égales au MNT maître » : seule fenêtre de la base qui ait des mailles au niveau 15
    (15 639, tuiles neuves de seine_aval ; toutes les autres : 0). Le contrôle « Fonds du monde » (règle des grilles,
    MNT de maître au bit près dans les contours, base ailleurs) et `grilles --controle` passent : l'échec vient
    probablement du contrôle par maître (`recette.fonds_monde`), qui compare au MNT de 25 m de la fenêtre là où la
    règle donne le MNT fin de seine_aval ou la base lue au 5 m. Non vérifié maille par maille. Remède : changer ce
    contrôle pour une fenêtre de la base (la juger par la règle du monde, hors des contours des maîtres fins) ; c'est un
    choix hors procédure (contrôle modifié), à décider. Coût : environ 30 min de code et d'essai (agent monde_recette),
    puis recette 53 min.
  - (b) seine_aval, cuve RPJ-SILTNK-0244 : sommet inscrit 15,91 m, construit 16,01 m (tolérance 5 cm). Cause non
    établie (bâti de `bati.py`, ou cote au maître). Coût : diagnostic monde_3d 30 min au plus, puis `monde` 47 min,
    `donnees_moteur` 1 min, `paquet` 27 min, recette 53 min : environ 2 h 40 en tout, une seule recette si (a) et (b)
    sont traitées ensemble. Si le remède touche le maître de seine_aval : gel 4 d'ETDEL à revoir.
- La liste « Reprise, dans l'ordre » du 09/12 ci-dessous est faite (étapes 1 à 7) ; reste l'étape 8 si la recette passe.
- **10/12, 13 h.** Passe des éditions faite (d9c87e5 ; `fusion_monde_editions_passe.md`) : 20 fiches à l'édition
  suivante, datées du 10/12 ; `build\enc` réexporté pour les 41 maîtres, deux passes aux mêmes octets ; 24 cellules à
  EDTN E + 1, 16 aux octets de E, 4 neuves en 1. Chaîne relancée (`fusion_monde_chaine.md`, passe du 10/12) :
  `grilles --controle` arrêté sur `fonds_25 change` (tuiles neuves 253/171 et 253/172, MNT d'avant les bouées, voulu),
  relancé, puis `monde` entier ; suivent `donnees_moteur`, `paquet`, `recette`, `octets`. `maree_cours_eau` sauté
  (acquis le 08/12, entrées inchangées). `derives_09_12_antifer_essai` retiré ; `diag_09_12` introuvable (ni build ni
  scratchpad), rien à retirer.
- **09/12, 22 h 25. Arrêt propre** (PC éteint à 23 h) : rien ne tourne, aucun verrou, tout commité (tête : `git log`).
  Acquis le 09/12 :
  - XX3SEINE, cause établie (`fusion_monde_editions.md`) : `build\enc` est resté celui de E alors que 24 cellules ont
    changé de contenu à la même édition. Le contrôle s'arrête à la première, XX3SEINE (rang 1). Deux causes voulues :
    `suivre_mnt` (fba3ec9, 70e9a11 ; XX3SEINE : 695,6 m² passent de 2–5 m à 0–2 m en 578 885 / 448 350) et le remède
    M_COVR (01542ac, déplacements de 5,7 à 11,1 mm). Seul défaut : la bande d'Antifer. XX3SOLNT diffère de E à la même
    édition 2, mais passait le contrôle parce que `build\enc` avait été réexporté le 08/12.
  - Bouées (d568b9b, `fusion_monde_bouees.md`) : faites. MNT de Poole e92a00a1, de Southampton aeca9e7b.
  - Antifer (ef8e446 à 23617ff, `fusion_monde_antifer.md`) : fait. 7 faces dans 5 cellules, toutes vers l'estran.
    `build\derives` des 39 zones est écrit, deux passes aux mêmes octets. Le contrôle des faces sans centre de maille
    a été retiré : il arrête base sur 3 faces d'avant le remède (question 5).
- **Reprise, dans l'ordre** (depuis `Pytheas\monde_production`, environnement ci-dessus) :
  1. **Passe des éditions** (agent monde_s57). Pour chaque maître : `outils.monde_s57.exporteur --zone <maître>` à
     l'édition actuelle, puis comparaison à `build\sauvegardes\E_0fc43c5735c4\enc\ENC_ROOT`. Attendu : les 24 cellules
     du diagnostic plus XX3SOUTH. Chaque cellule publiée dans E qui diffère passe à `[s57] edition` + 1 dans sa fiche,
     avec la date du jour. Les cellules neuves (XX3POOLE, XX3SOUTH, XX5RADPJ, XX4RPAPP) restent en édition 1. Puis
     réexport dans `build\enc`, deux passes aux mêmes octets. XX5LEHAV et XX5P2000, déjà relues par ETDEL, sont à
     lister à part.
  2. `outils.monde_3d.grilles --controle` : les MNT de Poole et Southampton ont changé.
  3. `outils.monde_3d.monde --tuile …` sur les tuiles que touchent Poole et Southampton, ou `monde` entier (47 min).
  4. `outils.monde_3d.donnees_moteur --monde --controle`.
  5. `outils.monde_s57.paquet --monde --controle` (26 min).
  6. `outils.monde_recette.recette --monde` (environ 55 min).
  7. `outils.monde_recette.octets --build-avant build\sauvegardes\E_0fc43c5735c4 --build-apres build --toml-avant f3079be --zones seine_aval,base_poole,base_southampton,base_solent`.
  8. Si la recette est CONFORME : `outils.monde_recette.preuve --monde`, puis copie figée de `build\monde`.
- `build\sauvegardes\derives_09_12_avant` est l'instantané d'avant le remède d'Antifer.
- **08/12, 18 h 35.** Chaîne : étapes 1 (grilles) et 2 (maree_cours_eau) acquises (`fusion_monde_chaine.md`) ;
  étape 3 (`monde`) arrêtée à 17 h 35 sur le chemin de Blender pris dans le chantier, corrigé (f067749), relancée à
  18 h 31 avec 4 à 7 ensuite. `maree/plans_eau.json` réécrit par l'étape 2 commité (1248e5d). `base_couture` corrigé
  (16031fa, § 2.6). Rien d'autre ne tourne.
- **08/12, 17 h 40.** Arrêt propre prévu à 21 h 30 (PC éteint vers 22 h, consigne d'ETDEL). Tous les remèdes de l'étape 2
  sont commités (tête : voir `git log`) ; lots de la coupure du 07/12 tous repris (7cf6d4b, fba3ec9, 564be9e, 2fe97dc).
- Étape en cours : **4, passe de mesure de la chaîne** (grilles, maree_cours_eau, monde, donnees_moteur, paquet,
  recette ; agent monde_recette, journal `fusion_monde_chaine.md` qui dit l'étape exacte et les empreintes de chaque
  étape finie). **Pas de CONFORME attendu ce soir** : 4 flotteurs à la PM95 et la bande d'Antifer (§ 2.5) restent ;
  preuve et copie figée à demain. En parallèle : agent monde_socle sur `base_couture.py` (journal `fusion_monde_couture.md`).
- Reprise : lire `fusion_monde_chaine.md` ; ne refaire que les étapes non finies (une étape finie a son empreinte) ;
  `derives` de toutes les zones sont ceux de la tête (agents B, C et seine_aval) : ne pas les refaire sauf remède neuf.
- Commandes : depuis `Pytheas\monde_production`, `SIMU_SOURCES=… PYTHONPATH=… .venv\Scripts\python.exe -m <module>`
  (ci-dessus) ; ordre : `outils.monde_3d.grilles --controle`, `outils.monde_socle.maree_cours_eau --controle`,
  `outils.monde_3d.monde`, `outils.monde_3d.donnees_moteur --monde --controle`, `outils.monde_s57.paquet --monde --controle`,
  `outils.monde_recette.recette --monde`, `outils.monde_recette.preuve --monde`, puis table des octets
  (`outils.monde_recette.octets --build-avant build\sauvegardes\E_0fc43c5735c4 …`).

## 1. Fusions
| Branche | Tête | Fusion | Conflits | Remarque |
|---|---|---|---|---|
| quai_c | 5540bc0 | 41caa4f | aucun | contenu déjà dans `main` (essai et 4 MNT aux mêmes blobs ; `fonds.py` de `main` le contient et va au-delà) : fusion d'ascendance, aucun fichier changé |
| covr | 9180afe | 01542ac | aucun | `exporteur.py` (+110), `test_covr.py` créé ; `test_covr` : 3 essais passés (bord commun, ordre d'export sans effet) |
| seine_aval | 9e6f517 | a6be92d | `terre.py` (commentaire de `NOMMES` : celui de `main` gardé, le feu d'obstacle aérien étant posé depuis la question 80), `registre.csv` (union, 5 lignes ajoutées : `ign_bd_ortho_seine_aval_pj`, `ign_lidar_hd_seine_aval_{maitre,bati,pylone}`, `shom_raster_marine_seine_aval_5m`) | maître au rang 102 (unique), tuiles 15/16429/11184, 15/16431/11185, 13/4107/2795 |
| manche_angl_ouest_253 | 2bf512f | 14f396f | `monde.toml`, `telecharger.py`, `registre.csv` (les deux côtés ; `emodnet_bathymetrie_poole` inscrit, origine : `telecharger.py` TABLE) ; MNT de `le_havre`, `port_2000`, `seine_estuaire` en conflit **et `havre_bassins` pris sans conflit par git** : les quatre remis à `HEAD` (diff vide vérifié) | de 2bf512f, seule l'empreinte de `base_poole.toml` (périmée ensuite, refaite) |
| manche_angl_ouest_253_171 | cbf786e | e9dadb4 | `monde.toml` (après 253 ; les deux côtés) | rang 64 ; rangs 60 à 64 uniques ; tuiles de 11 sans doublon |

Référence « avant » figée : `Pytheas\monde_production\build\sauvegardes\E_0fc43c5735c4\` (`monde`, `derives`, `enc` du monde E, 1 691 fichiers).

## 2. Remèdes et reprises
### 2.1 base_poole et base_southampton (agent monde_socle, commit 10009ff)
- MNT refaits sur la tête (comblé sur les pixels) : Poole 7bf96e0d → **1abf1688** (6 504 mailles changées), Southampton 3dd9aaa7 → **7d8840e1** (1 071) ; deux passes aux mêmes octets ; les 36 MNT présents aux octets de leur fiche.
- `base_terre.py:431-433` : « chaque eau rejoint le bord » à `TOLERANCE_LIMITE` près ; sur les 36 maîtres de base, seule Southampton change de verdict.
- Coutures : Wight/Poole 21 → 5 mailles (Colwell, 3,65 cm, classe I) ; Large Hurd/Poole égale au bit ; Poole/Southampton : bouts de côte 11 contre 13 (voie OSM 680981913, morceau de 0,26 m² sous `squelette.AIRE_MIN`) **hors classe** ; Southampton/Solent : la Test, carte côté sûr hors classe (dérivés moins profonds que le MNT le long de la Test).
- Balisage : les deux fiches ne déclarent pas les sources de balisage, contre la règle (g) (« toute fenêtre de la base ») : à reprendre.
- Maître de `base_solent` : ne se refait pas aux octets sur la tête (`x3d_modele` du seul LITFLT) ; fichier versionné gardé.

### 2.3 Maître seine_aval (agent monde_s57, 2fe97dc ; détail : `fusion_monde_seine_aval.md`)
- Ce que la coupure avait laissé était sain et complet (rejeu depuis `HEAD` : même GeoPackage à l'octet, e7383306) :
  pylône de Radicatel au modèle (cap 68,8) et son feu d'obstacle RPJ-LIGHTS-0024, clocher de Quillebeuf
  (RPJ-BUISGL-3579, CONVIS 2), église RPJ-BUISGL-2728 HEIGHT 11,65 → 21,65.
- MNT 173449b6 : 3 mailles devant la face RPJ-SLCONS-0017 (635 080 / 470 515) de +5,5 à −5,2 m NM, cause prouvée :
  `fonds.devant_quais` (lecture étroite de la face de quai, arrivée de `main`), règle appliquée à la lettre. **Le MNT
  n'est plus celui du gel 2** (tables gelées inchangées) : à dire à ETDEL.
- Deux passes (fonds, terre --ecraser, derives, exporteur, releve_carte --cellule) aux mêmes octets, contrôles passés.
  `navigation --ecraser` écarté : il choisit `bouee_tonneau` pour le coffre RPJ-MORFAC-0029, que `generer.placements`
  refuse (MORFAC hors des classes de balisage de `generer.balise`) ; navigation du gel 3 gardée. Même piège pour
  PDM-MORFAC-0012 au prochain `navigation --ecraser` de port_2000.
- Question 79 : tout fait sauf la bouée-tonneau du coffre (ci-dessus) et `SISTAW_P` (question 74, attend ETDEL).
- Gel 4 non posé (à ETDEL).

### 2.4 AIRE_MIN, base_poole, base_southampton, base_solent (agent monde_socle, bc1ede8, d849ec1 ; `fusion_monde_base.md`)
- Effet d'AIRE_MIN (564be9e), mesuré sans réécrire de maître (ancienne sortie = nouvelle filtrée, prouvé `equals_exact`) :
  sur les 36 fenêtres et `base`, seul le maître de base_poole change (terre de 0,260 m², voie OSM 680981913) ; aucune
  zone fine gelée ne change (seine_estuaire : 0,062 m² hors patch, aucune maille).
- Maîtres refaits, deux passes aux mêmes octets, MNT inchangés : base_poole 01c7cde9 → 3f53d73e, base_southampton
  c7644071 → a73a9195, base_solent 3efe822f → 20edf41a (cause : `x3d_modele` du LITFLT, `flottant_feu` arrivé au
  catalogue ; remède : `base_terre` rejoué, sans code). Cellules XX3POOLE 1b08f323, XX3SOUTH abad4ebb, XX3SOLNT 4b956e64.
- Règle (g) : `shom_balisage` et `osm_overpass_manche` déclarés dans base_poole et base_southampton (Poole 68 BOYLAT…,
  Southampton 20 BOYLAT… ; `base_balisage --essai` passé). **4 flotteurs sur un fond à la PM95 exactement**
  (`base_fonds.py` rabaisse l'eau à la PM95 ; la recette exige `cote < PM95`) : BPOO-BOYLAT-0022 « 36 », -0030 « 34 »,
  -0045 « SHM » (1,2788 contre 1,2785 m : PM95 évaluée différemment par base_fonds et la recette), BSOT-BOYLAT-0005 « SG 8 »
  (la retenue du 01/12 de Southampton venait de lui). Question à ETDEL (ci-dessous).
- Coutures : Wight/Poole passée (MNT 5 mailles, 3,65 cm, classe I ; carte classe B) ; Large Hurd/Poole passée ; bouts
  de côte Poole/Southampton réglés (13 contre 13, à 10 mm) mais **`base_couture` s'arrête** (« terre face à de l'eau »
  à 28 238 m : sa sonde est à `DECALAGE` = 0,5 m du bord, le morceau de Poole n'a que 0,32 m de profondeur ; outil, pas
  maître) ; deux tronçons terre/estran hors classe à la lettre (5 m, même morceau ; 6 m à 30 353, côte oblique).
  Southampton/Solent : passe, MNT égal au bit, la Test hors classe (§ 2.5).

### 2.5 Règle 64 partout, Tancarville, la Test (agent monde_s57, 70e9a11 à 03bc96b ; `fusion_monde_derives.md`)
- `suivre_mnt` seul en cause (sans lui, `derives` de la tête redonne E aux mêmes octets sur antifer, le_havre,
  base_bessin, base_solent). Contrôle au demi-pas passé sur 39 zones, sait s'arrêter (défaut de base_solent du 02/12
  retrouvé). Sondes identiques partout. 21 zones aux mêmes octets ; changent, côté sûr (vers moins profond) :
  XX5LEHAV/XX4LHAPP (0 m, 5,5 m), XX3SEINE, XX3BESIN, XX3BRIGH, XX3DOVER, XX3HAGUE (jusqu'à 52 m), XX3OPALE, XX3OPSUD,
  XX3SAVAL (jusqu'à 60 m), XX3WIGHT ; sommets seuls : P2000, SESTU, FLAND. Vers plus profond : **XX3SOLNT** 1,68 ha
  d'estran → 0–2 m (retour à r64, conforme maille par maille, 32 centres entre 0,24 et 1,44 m sous le ZH) et
  **XX5ANTIF/XX4ANAPP : bande de 67,8 m² au pied de la cale ANT-SLCONS-0106**, anneau de 1,6 m sans centre de maille né
  de `suivre_mnt`, joint à 5–10 m (voisine la plus longée) sur un fond de 0,36 m : **côté non sûr, aucun contrôle ne le
  voit** (jugés aux centres de mailles). Pas de remède ce soir ; question à ETDEL.
- Tancarville (630 150 / 470 795) : pas de défaut du monde ; MNT de `base` 6,83 m sous le ZH, la carte 0–2 m vient du
  recul sûr de `derives` (moins profonde des 9 mailles, lissage) sur la berge raide ; le « 3,92 m » est la distance du
  transducteur avant de l'E-Flexer (+50,6 m) au fond (4,14 m calculés), relevé G2 non reproduit sur ses autres points.
- La Test : cause dans `derives` (mailles de terre de la fenêtre voisine, hors patch, prises pour de l'eau à −4,53 m) ;
  remède prouvé hors build (terre voisine en `terres_voisines` : couture 186 → 44 m, la Test 157 → 19 m ; 19 m
  inexpliqués) ; même défaut sur 25 fenêtres (548 mailles). Non appliqué : dépendance entre maîtres (choix d'architecture).

### 2.6 base_couture (agent monde_socle, 16031fa, 7ae44cf ; `fusion_monde_couture.md`)
- Cause : la sonde à `DECALAGE` = 0,5 m manquait le morceau de Poole (0,32 m de profondeur, à 1,7–2,7 mm du bord).
  Remède : la terre de chaque maître se lit sur le bord, à `TOLERANCE_LIMITE` (`terre_sur_bord`) ; les tranches restent
  lues à 0,5 m (les DEPARE sont coupées à la limite). Essai `test_base_couture` (4 cas) ; aucun seuil changé.
- 134 coutures (36 fenêtres, deux ordres) avant/après : Poole/Southampton arrêt → passée (dans les deux ordres) ; aucune
  passée → arrêt ; 25 coutures voient des tronçons de carte raccourcis (aucun tronçon nouveau) ; 109 identiques ligne à
  ligne. Plus aucun tronçon terre/eau au-delà de 3 m ; ceux de Poole/Southampton passent de 5 et 6 m à 1–3 m, de la
  nature des « tronçons obliques de 1 à 3 m » de la classe B (rangés en B par l'orchestrateur, à la lettre du § 7.10.5).
  Reste listé : 48 m d'estran contre 0–2 m (29 930–29 978 m), déjà vu avant.

## 2bis. Remèdes
## 3. Dettes du déménagement
- 7cf6d4b : `chemins.py` (`PRINCIPAL` : un chantier, dont `.git` est un fichier, trouve `_SIMU` et la sauvegarde sans
  `SIMU_SOURCES` ; vérifié) ; comparaison à l'ancien découpage retirée de `donnees_moteur.controler_monde` et
  `paquet._controler_racine` ; registre : `aism_r0110`, `caterpillar_mak_vm43c_guide`, `ign_rge_alti_rouen_25m`
  inscrits (les 8 dossiers hors registre du déménagement le sont tous ; les 4 dossiers de Méditerranée sont « hors
  région ») ; `octets.py` : classes balisage, banque, `maree/*`, ouvrages et flottants, révisions du dépôt unique.
- `ign_rge_alti_rouen_25m` : aucune trace de son téléchargement (ni script, ni fiche, ni journal ; les journaux
  `monde_base_253_172`, `monde_seine_aval_carte`, `monde_seine_aval_squelette` ne font que le voir hors registre) :
  inscrit avec origine `ESTIME` (format des en-têtes identique à `ign_rge_alti_manche_25m`).
## 4. Chaîne, recette, preuve
## 5. Monde produit
## Non vérifié
## Questions pour ETDEL (avec leur défaut)
Tranchées le 09/12/2026 (ETDEL) :
- **Question 1, bouées** : fond descendu juste sous la PM95 par la fiche, fait (d568b9b). Texte proposé pour `docs\30_monde.md` : voir `fusion_monde_bouees.md`.
- **Question 2, Antifer** : remède appliqué dans `derives`, fait (ef8e446). Texte proposé pour le § 7.8.2 : voir `fusion_monde_antifer.md`.
- Questions 3 et 4 : restent non appliquées.

Nouvelles, du 09/12 :
5. **Contrôle des faces sans centre de maille** : il arrête base sur 3 faces de 2 à 5 m, 503 m² en tout, sur des
   mailles en eau du maître à 7–8 m au-dessus du ZH (629 598 / 470 741 et vers 577 560 / 444 952). Défaut : pas de
   contrôle, l'écart est listé ; la suite serait de corriger le maître de base (options dans `fusion_monde_antifer.md`).
6. **Remède M_COVR et question 82** : le remède joue à chaque export et change 5 cellules qui n'ont pas d'autre cause
   (XX3DIEPP, XX3PCAEN, XX3VSAIR, XX3MERSB, XX3LDIEP). Défaut : nouvelle édition pour elles, suivant le § 7.11.3, et
   la question 82 récrite (« dès la prochaine édition du monde »).
   Appliqué le 10/12 (décision de la session principale) : les 5 cellules ont pris l'édition suivante (d9c87e5).
   Texte proposé pour la dernière puce de la question 82 (`docs\30_monde.md`) : « Défaut retenu : DOVER/OPALE corrigées
   après la chaîne du 01/12/2026 ; le remède joue à chaque export, donc dès la prochaine édition du monde : les cellules
   dont il change le bord prennent l'édition suivante, même sans autre cause (§ 7.11.3 ; fait le 10/12/2026 pour XX3DIEPP,
   XX3PCAEN, XX3VSAIR, XX3MERSB et XX3LDIEP). »
7. **`_comparer_a_l_edition`** compare à `build\enc` et non à l'édition publiée : un réexport à édition égale le rend
   aveugle. Défaut : comparer à l'édition publiée et vérifier EDTN + 1 (`fusion_monde_editions.md`). Non codé.

1. **4 flotteurs à la PM95** (base_poole « 36 », « 34 », « SHM » ; base_southampton « SG 8 ») : chenal dans la fiche
   d'après une source de profondeur, retenue du balisage, ou règle de `base_fonds` ? Défaut : aucun changement ; la
   recette les porte en anomalie, le monde n'est pas livrable tant qu'ils restent.
2. **Bande d'Antifer (67,8 m², côté non sûr)** née de `suivre_mnt` : remède dans `derives` (face sans centre de maille
   jointe à sa voisine la moins profonde, comme les faces de moins de 10 cm du § 7.8.2 ; 7 faces dans 5 cellules
   changent) ? Défaut proposé : oui, à appliquer à la reprise.
3. **La Test et 24 autres coutures** : `derives` lit la terre et les ouvrages des fenêtres voisines ? Défaut : non ;
   la Test listée hors classe, côté sûr.
4. Seine aval, gel 4 : à relire (liste dans `fusion_monde_seine_aval.md`), MNT changé de 3 mailles par `devant_quais` ;
   coffre RPJ-MORFAC-0029 (bouée-tonneau refusée par `generer`) et `SISTAW_P` en attente.
## Références
