<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_pieux_pylone (agent monde_s57) -->
# Seine aval : pieux du gel 3 faits ; pylône prêt mais pas posé (agent monde_s57, 27/11/2026)
Copie `chantiers\seine_aval` (1349f76) : rien commité. Seuls la fiche et le maître ont changé ; outils à HEAD. Journaux `build/journaux/seine_aval/q*` (point 1), `y*` (pylône).
**Pieux** (relevés dans `ducs`, MORFAC CATMOR 5 « post or pile »). Chacun est à la position du SHOM de sa balise (0,00 m) et marqué `ecart` par `[navigation.propositions]` ; `[navigation.sans_support]` est vidé. Cote `# ESTIME` : celle de l'ouvrage à dessus plat coté le plus proche, cales exclues. Elle reste sous le foyer et au-dessus de la PM95 ; le duc-d'Albe le plus proche (9,30 m) passerait au-dessus d'un foyer.
- RPJ-MORFAC-0037, 635 072,89 / 470 597,95 (ponton de S09) : 5,40 m, le quai RPJ-SLCONS-0017 à 33,9 m. La passerelle RPJ-SLCONS-0114 (4,45 m) est à 34,0 m. Foyer à 8,08 m.
- RPJ-MORFAC-0038, 635 157,77 / 470 512,63 (cale, sur le dernier pieu de la file à la BD ORTHO) : 4,15 m, le perré RPJ-SLCONS-0018 à 49,8 m. Foyer à 7,18 m.
- RPJ-MORFAC-0039, 634 557,65 / 471 189,86 (« Bac, 800m ») : 4,35 m, le perré RPJ-SLCONS-0016 à 45,3 m. Foyer à 9,08 m.
- En 3D (`tetes_ducs`), la tête du coffre RPJ-MORFAC-0029 passe de 9,30 à 4,35 m. Six lignes de `[gels.admis]` admettent les pieux face à `repere_3` ; elles s'en vont quand le gel 3 est commité et que `repere_3` bouge.
**Écart au commit 9e334a9** (tables de la navigation et `ids`) :
- ajoutés : MORFAC 0037 à 0039 ; modifiés : `id_support` de BCNLAT-0003, BCNLAT-0004 et BCNSPP-0001 ;
- en plus, venus de l'étape 7 : LNDMRK-0002 et 4 763 lignes `ids`. Face à HEAD, il n'y a que les 3 objets, les 3 `id_support` et les 3 lignes `ids`.
**Pylône** (SHOM FR000010179300003) : CATPYL 1, CONVIS 2. Son feu FR000010179200003 : CATLIT 6, LITVIS 2, sans couleur ni caractère au SHOM.
- **Hauteur : néant.** Aucun relevé à 0,5 m ne le couvre (`ign_lidar_hd_amers`). Les jeux à 1 m (`_seine_aval`, `_maitre`, `_bati`) ne voient pas le treillis : 7,0 à 7,3 m NM à moins de 5 m, sol à 4,75 m. La BD ORTHO montre pourtant un grand pylône rouge et blanc.
**Outils** (`build/preuve_pylone/pylone_outils.diff`) :
- `gabarit.py` (+3 −1) : table `PYLONS_P`.
- `terre.py` (+13 −8) : `pylons` entre dans AMERS ; le feu est écrit en esclave, à côté des feux de la navigation laissés tels quels ; les ids sont repris de `LIGHTS_P` ; le gel 3 admet le feu d'un amer.
- `exporteur.py` (+5 −1) : SCAMIN de PYLONS pris comme celui d'un amer (`# ESTIME`, ligne de l'UOC non relevée) ; un feu CATLIT 6 n'exige pas les attributs obligatoires.
- **Une ligne manque hors de mon périmètre** : `navigation.py` l. 648, `for table in (*NAVIGATION, "PYLONS_P")`. Sans elle, les aperçus s'arrêtent (KeyError).
  - Avec elle, en copie jetable, `terre --ecraser`, `derives`, `exporteur` et `terre` passent : PYLONS dans les deux cellules, 30 relations, XX5RADPJ 5f57efd1 et XX4RPAPP f493d235.
  - `navigation --ecraser` enlève le feu et sa ligne `ids`. `terre --ecraser` le remet en RPJ-LIGHTS-0024, FIDN 4960, seulement si rien n'est créé entre les deux.
- La copie de travail est remise au point 1.
**Preuve** (copies `build/preuve_pylone/{ancien,nouveau}` ; `terre --ecraser`, `derives`, `exporteur`) : **ce n'est plus « mêmes octets ».**
- Chaque maître gagne une table `PYLONS_P` vide ; ses autres tables et lignes sont identiques. La preuve repose sur cette comparaison, car les octets d'un maître réécrit changent d'un lancement à l'autre, même avec l'outil de HEAD.
- Restent aux mêmes octets : les MNT (antifer 260b224d, le_havre 0fd543e9, port_2000 4f19a9d3, seine_estuaire 1b167def), les dérivés et les cellules :
  - XX4ANAPP f01fdd5e, XX5ANTIF 3481dc3a ;
  - XX4LHAPP ddfe60b5, XX5LEHAV a031c3a2 ;
  - XX4P2APP 2ed9ac4b, XX5P2000 ff306d38 ;
  - XX4SEAPP f84716c5, XX5SESTU b487e34f.
- Les inventaires de 3 zones (pas au Havre, arrêté au bâti faute de `maitres/base` complet) sont aussi aux mêmes octets.
- **À décider** : avec la table au gabarit, tout maître qui ne l'a pas, base et fenêtres comprises, est refusé par `controler_maitre`, et `generer.lire_maitre` s'arrête (vérifié). Tous les maîtres sont à remettre au gabarit avant le moindre contrôle ou la 3D.
**Point 1, deux passes** : dérivés 4c4a5304 / 2b3fe056, XX5RADPJ 86c58d33, XX4RPAPP 56019994, CATALOG 34fc66c8, MNT bdc77e5c. Le maître (5d0a3519) a le même contenu d'une passe à l'autre, mais pas les mêmes octets ; c'est déjà le cas avec l'outil de HEAD.
- `navigation` : 17 balises, aucune sans support ; 43 objets portés à moins de 20 m.
- `terre` passe ; `releve_carte --cellule` passe ; gels 1 (06192a6) et 2 (34749b3) inchangés, aucune maille touchée.
**Planches** (regardées) : `D:\CLAUDE_CODE\_SIMU\captures\seine_aval\gels\` : `gel3_pieu_ponton_s09.png`, `gel3_pieu_cale_s09.png`, `gel3_pieu_bac_800m.png`, `gel4_pylone_radicatel.png` (proposé, pas au maître).
**Pas fait** : hauteur du pylône (il faut une fenêtre à 0,5 m, téléchargement interdit ici) ; 3D non rejouée ; signaux de marée listés, non posés ; OpenCPN non ouvert ; `build/preuve_pylone` (866 Mo) et `build/sauvegarde_pieux` sont jetables.
## Références
Utilisés : la tâche ; `monde_voies_regles.md` ; `docs/30_monde.md` § 7.6.3, 7.6.5, 7.8.1, questions 73 et 74 ; journaux `monde_seine_aval_navigation` et `monde_seine_aval_terre` ; SHOM Balisage maritime ; IGN BD ORTHO 20 cm, LiDAR HD ; OHI S-57 éd. 3.1 (tables GDAL). Utiles : UOC 4.4.0, tableau 2.5 (SCAMIN de PYLONS, à relever) ; OHI S-57 App. B.1.

**Suite (orchestrateur, 27/11/2026)** : repère seine_aval-gel-3 posé sur cfd88ce. À montrer au gel 4 : en 3D, la tête du coffre RPJ-MORFAC-0029 passe de 9,30 à 4,35 m (duc-d'Albe coté le plus proche, generer.tetes_ducs). Pylône : à entrer en amer LNDMRK, marqué ecart, sans changement du gabarit commun.
