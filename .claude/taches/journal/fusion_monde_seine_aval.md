<!-- ETDEL © 2026 — journal de la sous-tâche fusion_monde / seine_aval (agent monde_s57), 08/12/2026 -->
# fusion_monde : maître seine_aval après la coupure du 07/12, corrections de la question 79, rejeu

## État pour une reprise
- Étape : **3, rejeu depuis `HEAD`** (deux passes A et B). Une passe d'essai avec `navigation --ecraser` est faite et
  écartée (§ 3).
- Copie de la coupure : scratchpad de la session (`coupure\maitre.gpkg`, `mnt_maitre.tif`, `seine_aval.toml`) ;
  SHA-256 ci-dessous, de quoi la reconnaître si elle est perdue.
- Relancer, depuis `Pytheas\monde_production`, avec `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`
  et `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas` :
  `git checkout HEAD -- maitres/seine_aval/maitre.gpkg maitres/seine_aval/mnt_maitre.tif`, puis
  `.venv\Scripts\python.exe -m outils.monde_s57.<outil>` : `fonds seine_aval`, `terre seine_aval --ecraser`,
  `derives --zone seine_aval`, `exporteur --zone seine_aval`, `releve_carte seine_aval --cellule`,
  `apercu --zone seine_aval` ; deux passes. **Pas `navigation --ecraser`** : il donne au coffre RPJ-MORFAC-0029 le
  modèle `bouee_tonneau`, que `outils/monde_3d/generer.placements` refuse (§ 3) ; `terre` s'arrête alors au gel 3, c'est
  voulu.

## 1. Ce que la coupure a laissé (07/12, 22 h 05)
SHA-256 : `maitre.gpkg` e7383306… (HEAD df5edd4d…), `mnt_maitre.tif` 173449b6… (HEAD bdc77e5c…, MNT du gel 2),
fiche 92fc0ac9….
- **GeoPackage** : `PRAGMA integrity_check` ok (coupure et HEAD). Écart à HEAD, table par table : c'est un `terre --ecraser`
  complet avec la fiche modifiée, rien d'autre :
  - `LNDMRK_P` RPJ-LNDMRK-0003 (pylône de Radicatel) : `x3d_modele` `pylone_radicatel`, `x3d_cap` 68,8 ;
  - `LIGHTS_P` +1 : RPJ-LIGHTS-0024, feu d'obstacle aérien FR000010179200003 sur le pylône (COLOUR 3, LITCHR 2, SIGPER 3,0,
    VALNMR 2,0, HEIGHT 130,5, `id_support` LNDMRK-0003 ; question 80) ;
  - `BUISGL_P` +1 : RPJ-BUISGL-3579, clocher de Quillebeuf (`clocher_quillebeuf`, cap 1,9, CONVIS 2, HEIGHT 31,3,
    « sommet à 34,46 m au-dessus du NM » au MNS à 1 m) ;
  - `BUISGL_A` RPJ-BUISGL-2728 (église) : HEIGHT 11,65 → 21,65, motif de `[terre.bati.hauteurs]` (le rejeu « à faire »
    de 9e6f517) ;
  - `ids` +2 (4960, 4961) ; 5 tables vides ajoutées par `mettre_au_gabarit` (`BOYISD_P`, `BOYSAW_P`, `LITFLT_P`,
    `LITVES_P`, `RTPBCN_P` : gabarit de `main`).
  Sain : l'écriture du GeoPackage est allée au bout. Il n'est pas gardé : il est refait depuis HEAD (étape 3).
- **MNT** : même profil, mêmes étiquettes, même transformation ; **3 mailles** différentes (cause en cours, étape 3) :
  (635 077,5 / 470 517,5) 5,49 → −5,27 ; (635 077,5 / 470 512,5) 5,52 → −5,15 ; (635 082,5 / 470 512,5) 5,40 → −5,25 m NM.
  Suspect : `fonds.devant_quais` (lecture étroite de la face de quai, apportée par `main`, absente de 9e6f517).
- **Fiche** : se lit (`tomllib`) ; `cap` 68,8 et 1,9 = `x3d_cap_vrai_deg` des fiches des modèles. Sommet du clocher :
  34,46 m NM mesuré par `terre` au point du modèle, 33,94 m NM à la question 79, 26,82 m de haut au modèle : à dire à
  ETDEL, non arbitré.

## 2. Question 79, état de chaque correction
(à compléter)

## 3. Rejeu
- **Cause des 3 mailles du MNT** (gel 2) : `fonds.devant_quais`, lecture étroite de la face de quai (côté eau pris comme
  le serveur), arrivée par `main` et absente de 9e6f517. Journal de `fonds` : « 3 nœuds devant les faces passés au
  pied », face RPJ-SLCONS-0017 (quai, CATSLC 6, coté 5,40 m NM, près du pieu RPJ-MORFAC-0037) ; « 37 segments sur 59 au
  côté eau indécis, ignorés ». Règle générale, appliquée à la lettre ; écart au MNT du gel 2 à dire à ETDEL.
- **Passe d'essai `p1` avec `navigation --ecraser`** (journaux `build/journaux/seine_aval/p1_*`) : toutes les étapes en
  code 0 une fois `[gels.admis]` complété, mais `navigation` donne au coffre RPJ-MORFAC-0029 (CATMOR 7, BOYSHP 6) le
  modèle `bouee_tonneau` (catalogue : `s57` MORFAC CATMOR 7, catégorie balisage), et
  `generer.placements` s'arrête dessus (« modèle bouee_tonneau absent des remarquables de la banque » ; essayé sur le
  maître de `p1`) : MORFAC n'est pas une classe de balisage pour `generer.balise`. Écartée : la ligne `[gels.admis]`
  est retirée, la navigation du maître (gel 3) est gardée, `generer` rend le coffre en cylindre flottant sans modèle.
  Identifiants : aucun perdu ni renuméroté (FIDN de HEAD gardés, 4960 LIGHTS-0024, 4961 BUISGL-3579).

## Non vérifié

## Références
