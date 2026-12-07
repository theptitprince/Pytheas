# Balisage flottant de la base : part monde_s57 (26/11/2026)

Copie `chantiers\balisage_base`, branche `chantier/balisage_base` (partie de `chantier/3D` e2965bf). Chaîne complète de la base **non lancée** (accord demandé). Partie monde_3d (`donnees_moteur.calculer`, union des bases, règle Mo, banque) non faite : elle vient après.

## 1. Fichiers touchés

| Fichier | Changement |
|---|---|
| `outils/monde_s57/base_balisage.py` (neuf) | Étape du balisage flottant d'une fenêtre ; `ajouter()` pour `base_terre`, et seule : `--zone <fenêtre>` ou `--toutes`, `--compter` (rien n'est écrit) |
| `outils/monde_socle/base_terre.py` | Appel de `base_balisage.ajouter` juste avant `gabarit.creer` : une seule écriture du maître, deux passes aux mêmes octets. Fichier de monde_socle (une ligne d'appel, demandée par la tâche) |
| `outils/monde_s57/gabarit.py` | Couches `BOYISD_P`, `BOYSAW_P`, `RTPBCN_P`, `LITFLT_P`, `LITVES_P`, en fin de `COUCHES` (l'ordre des objets des cellules déjà écrites ne change pas) |
| `outils/monde_s57/exporteur.py` | `AIDES` ; `OBLIGATOIRES` (BOYISD, BOYSAW : BOYSHP, COLOUR ; LITFLT, LITVES : COLOUR ; RTPBCN : CATRTB) ; `pas_scamin` (BOYSAW, RTPBCN : 3 ; BOYISD, LITFLT, LITVES : 4) ; `manquants` : un attribut présent et vide est une valeur inconnue admise ; HEIGHT interdit aussi au feu d'un LITFLT ou LITVES |
| `outils/monde_3d/donnees_moteur.py` | `unir()` seulement : une fenêtre de la liste `base` de `config/monde.toml` perd toujours face à un maître fin. Inerte tant que les bases ne sont pas dans l'union (à monde_3d) : pour les maîtres actuels, même garde et mêmes raisons qu'avant (vérifié par lecture : la règle se réduit à l'ancienne quand aucun maître n'est une base) |
| `config/zones/` : 15 fiches | `[s57].edition` + 1, date 2026-11-26 ; `[mentions].registre` : `shom_balisage`, `osm_overpass_manche`, plus `osm_overpass_etendue` (base_flandre) et `msi_nga_pub114` (base_opale, base_large_sussex) |
| `maitres/base_large_sussex/maitre.gpkg` | Maître d'essai récrit par `base_balisage --zone` (voir § 4) |

## 2. Commits

- 6ef9327 : outil, gabarit, exporteur, `unir`, appel, fiches.
- 0481f9f : maître d'essai de `base_large_sussex` (balisage flottant au maître).
- d388b89 : attributs obligatoires lus comme dans la cellule (feu fixe LITCHR 1.0).
- f2796d8 (`base_balisage.py`, `maitre_essai.py` seuls) : règle LIGHTSHIP ; couches neuves facultatives au contrôle de schéma (§ 4, « Corrections du 26/11/2026 »).

## 3. Règles appliquées et sources lues

- **Attributs obligatoires** : App. B.1 éd. 2.0 (novembre 2000), § 3.5.2, p. 5 à 7, lue le 26/11/2026 sur la copie de la NOAA (`https://www.ocsdev.noaa.gov/RNC2.0/S57AppB%20Product%20Spec.pdf`) : BOYISD « BOYSHP COLOUR », BOYSAW « BOYSHP COLOUR », LITFLT « COLOUR », LITVES « COLOUR », RTPBCN « CATRTB ». Le lien d'iho.int (`20ApB1.pdf`) n'a pas été essayé ; `31ApB1.pdf` y rend une page HTML.
- **SCAMIN** : UOC 4.4.0 (octobre 2024), tableau 2.5, lu le 26/11/2026 sur iho.int (`S-57 Appendix B.1 Annex A_Ed 4.4.0_FINAL.pdf`) : BOYISD 4 (p. A.14), BOYSAW 3, LITFLT 4 et LITVES 4 (p. A.17), RTPBCN 3 (p. A.19). **Écart à l'étude**, qui disait 3 partout. Sens de lecture contrôlé sur BOYCAR 3 et LIGHTS 4, déjà au code.
- **Téléchargement refusé** : la copie de ces deux PDF dans `Monde\sources\telechargements\iho_s57\` a été refusée par le contrôle des permissions ; ils ont été lus par la récupération web, sans copie au disque du projet. À ranger, avec leur `source.toml`, si l'orchestrateur le veut.
- **Feu flottant sans HEIGHT** : UOC 4.4.0, § 12.8.1 (« HEIGHT - prohibited for floating lights »). Les hauteurs de feu d'OSM (Greenwich 12 m, Sandettie 15 m) ne sont pas écrites.
- **SIGGRP vide au SHOM** (Fl « » : 174 feux sur toute la France) : `(1)` pour LITCHR 2 à 8, d'après UOC 4.4.0, § 12.8.3, tableau 12.4, p. A.107. Sans cela l'exporteur s'arrêtait.
- **AIS AtoN** : pas d'objet S-57 ; UOC 4.4.0, § 12.14.1 : INFORM de la structure. Forme fixe pour monde_3d : `Automatic Identification System (AIS) aid to navigation, MMSI <9 chiffres>`.
- **Valeur inconnue** : un attribut obligatoire en texte (CATSPM, COLPAT) que les sources ne donnent pas est écrit présent et vide (S-57, partie 3, § 2.1 ; App. B.1, § 3.5.1). Un obligatoire entier (BOYSHP, CATLAM, TOPSHP) ne peut pas l'être dans le maître : l'objet est écarté et listé.
- **Mo(lettre)** : ni le maître ni l'exporteur n'exigent SIGSEQ. La règle (point 0,5 s, intervalle 0,5 s, trait 1,5 s, relus dans R0110 éd. 5.0, p. 14 au disque ; éclipse finale = reste de la période ; `# ESTIME` sur le trait au minimum) **revient donc à monde_3d** dans `donnees_moteur.sequence`. ATSO (FR000003744500001) est au SHOM en Mo(A) W 12 s, 4 M : elle rentre. LHA : son feu principal Mo(A) 12 s rentre ; son feu de secours (FR000050113200003, CATLIT 17, Mo(A) sans période ni portée) est **écarté et listé** (SIGPER obligatoire, aucune source).
- **Bateaux-feux** : NGA Pub 114, 2026 August Edition (copie du 14/09/2026, au disque), lue le 26/11/2026 : Greenwich n° 1128 (A 0839), Sandettie n° 8932 (A 0994), Varne n° 1224 (A 0897.5). Feu Fl 5 s (0,5 + 4,5), 15 M (Varne : portée non donnée), coque rouge (COLOUR 3), RACON (M) ou (T), 3 et 10 cm, corne 1 son toutes les 30 s (3 + 27 ; Varne 2 + 28), MMSI de la Pub 114. Greenwich : feu de mouillage F.W. repris sans portée. La période de 20 s du RACON de Greenwich n'a pas d'attribut S-57 : non écrite. Varne n'est dans aucune fenêtre au 26/11/2026 : il entrera avec 9/257/171 sans geste.
- **CATSPM, CATLAM, COLPAT d'OSM** : seules les valeurs rencontrées dans l'emprise (relevé du 26/11/2026), libellés du catalogue S-57 de GDAL. CATLAM : port, starboard, preferred_channel_*. Les valeurs OSM `channel_left/right` et `waterway_left/right` ne sont pas traduites (le catalogue 3.1 n'a que les valeurs 1 à 4) : un tel flottant OSM sans pendant est écarté et listé.

## 4. Essai (4 fenêtres comptées, 1 écrite et exportée)

Comptes par `dessiner` sur le maître de la copie, rien d'écrit sauf `base_large_sussex`.

| Fenêtre | SHOM dans la fenêtre (LAT, CAR, ISD, SAW, SPP) | Retenus (structures) | dont OSM | Esclaves |
|---|---|---|---|---|
| base (XX3SEINE) | 115, 26, 2, 3, 18 = 164 | LAT 72, CAR 24, ISD 2, SAW 3, SPP 19 = 120 | SPP 1 | TOPMAR 113, LIGHTS 101, RTPBCN 2, RADRFL 9 |
| base_opale (XX3OPALE) | 16, 10, 0, 1, 7 = 34 | LAT 16, CAR 12, SAW 1, SPP 9, LITFLT 1 = 39 | CAR 2, SPP 2, LITFLT 1 (Sandettie) | TOPMAR 38, LIGHTS 36, FOGSIG 2, RTPBCN 3, RADRFL 8 |
| base_flandre (XX3FLAND) | 40, 14, 0, 0, 12 = 66 | LAT 36, CAR 27, SPP 28 = 91 | LAT 1, CAR 14, SPP 16 | TOPMAR 79, LIGHTS 85, RADRFL 36 |
| base_large_sussex (XX3LSUSX) | 0 | CAR 4, SPP 3, LITVES 1 = 8 | tous (Greenwich compris) | TOPMAR 4, LIGHTS 7, FOGSIG 4, RTPBCN 2 |

Bilan face à la source : base, 119 SHOM retenus + 45 écartés = 164 ; base_opale, 34 + 0 ; base_flandre, 60 + 6 = 66.

### Objets écartés (fenêtres essayées)

- **base, à terre dans LNDARE de la base (38)** : AW, LH23, LH25, PA2, PA4, L1, L2, MCN, MCO, MCS, No3, No4, No6, No7 (FR000003879600001), No9, No10, No11, No13 à No17, No19 à No23, No25 à No29, L (BOYCAR), quatre BOYLAT sans nom (FR000003845700001, FR000014334300001, FR000016070200001, FR000016070800001) et une BOYCAR sans nom (FR000003872900001). Ce sont les 36 + 2 de l'étude : le Grand Canal et les bassins du Havre (les No3 à No29 écartés sont la série FR0000038…, vers 49,47° N 0,19 à 0,31° E, au nord du fleuve), à terre dans la base. Le chenal de la Seine (série FR0000039…, No14 à 49,433° N 0,153° E, No25, No29, No30, No34, Tancarville…) est retenu.
- **base, fermeture à 200 m (7)** : No7 (FR000004045900001), D8, et cinq BOYLAT sans nom (FR000005534300001, FR000005536600001, FR000005537100001, FR000014207600001, FR000014207800001) : Orne, Dives, Touques d'après leurs positions (planches à faire).
- **base, feu** : feu de secours de LHA (ci-dessus).
- **base, OSM à moins de 2 M d'une bouée du SHOM** : une cinquantaine de nœuds (houlographes, No 2 Dives, No 31, marques sans nom au large de Ouistreham…), listés par l'outil.
- **base_flandre** : 5 BOYLAT sans nom à terre (port Est de Dunkerque, FR000003637000001 à FR000003639000001) ; TM5 (FR000066528600003) par la fermeture ; Wk2 (OSM node/2545299846) sans forme (BOYSHP) ; 4 OSM à moins de 2 M.
- **base_opale** : 6 OSM à moins de 2 M.
- **CATSPM inconnue** (gardées, valeur vide) : base 3 (MO6, FR000017484200001, HOLLANDAIS), base_flandre 5.

### Bateaux-feux : écarts OSM ↔ Pub 114

- Greenwich : position OSM à 71 m de la Pub 114 (arrondie à 0,1') ; hauteur OSM 12 m non écrite.
- Sandettie : position OSM à **401 m** de la Pub 114 (au-delà de l'arrondi) ; portée OSM 22 M, Pub 114 15 M (retenu 15) ; MMSI OSM 992351029, Pub 114 992357029 (retenu Pub 114) ; hauteur OSM 15 m non écrite. OSM la classe `light_float` ; la Pub 114 dit « LIGHTSHIP » : retenu LITVES (f2796d8, ci-dessous).

### Écriture, deux passes, cellule

- `base_balisage --zone base_large_sussex` : maître a964265… → 009ed3f0… ; deuxième passe aux mêmes octets.
- `derives` (7 min 39 s) puis `exporteur` (30 s) de `base_large_sussex`, MNT maître pris de `chantiers\3D` (empreinte de la fiche vérifiée, fichier non versionné) : cellule XX3LSUSX.000 édition 3 du 20261126, 772 711 octets, sha256 013c01fd…f0684 ; BOYCAR 4, BOYSPP 3, LITVES 1, LIGHTS 7, TOPMAR 4, FOGSIG 4, RTPBCN 2 ; **tous les contrôles de l'exporteur passent** : GDAL et lecteur de Pytheas sans avertissement, 134 attributs relus à l'identique (CATSPM vide compris), 17 relations maître-esclave au même SCAMIN, aucun obligatoire absent ni interdit.
- Chemin officiel : `base_terre --zone base_large_sussex` (46 s) écrit le maître avec son balisage, tous les contrôles de `base_terre` passent avec les bouées, sha256 009ed3f0… : les mêmes octets que `base_balisage --zone`.
- Feu fixe du SHOM (LITCHR 1.0 en réel) : `obligatoires` lisait « 1.0 » et lui demandait SIGPER et SIGGRP ; corrigé (valeurs écrites comme dans la cellule, `exporteur._texte`), contrôlé sur un feu LITCHR 1.0 ; aucune des quatre fenêtres n'en a. Commit 2 (§ 2).
- Valeur vide : 2 des 3 BOYSPP du maître de `base_large_sussex` ont CATSPM vide ; l'exporteur les relit à l'identique par GDAL et par le lecteur de Pytheas.
- `outils.monde_3d.donnees_moteur` s'importe après la modification de `unir` ; `unir` n'a pas été exécutée (l'union des bases est à monde_3d).
- Incident corrigé : une conversion des fins de ligne passée par erreur sur le `.gpkg` l'avait abîmé ; maître restauré depuis git et refait, mêmes octets (009ed3f0…).

### Corrections du 26/11/2026 (commit f2796d8, sur l'ordre de l'orchestrateur)

- **Règle LIGHTSHIP** : un flottant que la NGA Pub 114 2026 dit « LIGHTSHIP » est un LITVES, quel que soit le `seamark:type` d'OSM ; la publication prime sur la source de position (§ 7.10). Le champ `designation` du tableau PUB114 porte cette mention pour les trois entrées : Greenwich n° 1128, Sandettie n° 8932, Varne n° 1224. L'écart est listé : « Sandettie OSM node/1431611548 : seamark:type light_float (LITFLT), Pub 114 « LIGHTSHIP » ; retenu : LITVES ». Varne n'est listé que lorsque sa tuile est dans l'emprise. `--compter` sur base_opale : LITVES 1, plus de LITFLT ; le tableau du § 4 se lit donc LITVES pour base_opale.
- **Tolérance de `controler_maitre`** (`maitre_essai.py`, liste `NOUVELLES`) : les 5 couches neuves (BOYISD_P, BOYSAW_P, RTPBCN_P, LITFLT_P, LITVES_P) peuvent manquer à un maître écrit avant elles ; elles y valent vides et le contrôle le dit (« 5 couches du balisage de la base absentes, vides »). Le point du § 5 sur les maîtres gelés est ainsi réglé côté contrôle de schéma ; les lecteurs `lire_maitre` de `donnees_moteur.py` et `generer.py` restent à monde_3d.
- **Contrôle relancé sur deux maîtres gelés**, en lecture seule, sans erreur, octets inchangés avant et après : `maitres/le_havre/maitre.gpkg` sha256 b317706f0f36591239e4093f6fd094568c12304b188b5cf94ce4505682528f56 ; `maitres/antifer/maitre.gpkg` sha256 82c7e41267e53b1eedf87f2f4e9eaa220ef0b095885fb514422d87f819e4369b.

## 5. Ce qui n'a pas été fait ou vérifié

- Chaîne complète de la base (base_terre, base_fonds, derives, exporteur de toutes les fenêtres, `monde`, `paquet`) : non lancée, accord demandé. Le comptage `--toutes --compter` (lecture seule, ≈ 25 à 45 s par fenêtre) a été refusé par le contrôle des permissions lancé en tâche de fond ; seules 4 fenêtres sont comptées.
- Éditions : les 15 fiches de la liste de l'étude sont incrémentées ; 4 sont confirmées par le comptage (SEINE, OPALE, FLAND, LSUSX). Les 11 autres et l'absence de flottant dans les cellules non touchées (PCAEN, LCAUX, MERSB, LDIEP, LCOSQ, LHAVR, LHAGU, LNEVI, LWIGH, et **LHURD**, fenêtre anglaise entrée depuis l'étude) restent à confirmer au comptage complet ; une fenêtre qui reçoit un objet sans édition + 1, ou l'inverse, est à corriger dans la fiche avant la chaîne.
- SHA avant et après de toutes les cellules, planches par secteur, contrôle du rayon de 200 m sur planches, coûts serveur, radar et 3D, lancement réel du serveur : non faits (après la chaîne et la part monde_3d).
- Maîtres gelés sans les 5 couches neuves : réglé pour `controler_maitre` (f2796d8, § 4) ; `lire_maitre` de `donnees_moteur.py:125` et `generer.py:185` lit encore toutes les couches (à monde_3d). Les cellules des zones gelées n'en dépendent pas (l'exporteur ne lit que les couches présentes).
- Jetées : lues dans les seuls extraits OSM de la fiche de la fenêtre (`shortcut` noté dans l'outil) ; une jetée d'un extrait voisin à moins de 400 m du bord n'est pas vue.
- Terre des fenêtres voisines : lue dans leur maître au moment du calcul ; une voisine récrite ensuite ne change pas le résultat tant que son trait de côte OSM ne change pas.
- STATUS d'OSM (`seamark:status=temporary`, DC1) et les feux multiples d'OSM (`seamark:light:1:…`, 2 cardinales) ne sont pas traduits (listés).
- Deux DC1 d'OSM distincts (nœuds 6337560602 et 11247820118, à 12 km l'un de l'autre, le second temporaire) sont gardés tous deux.

## 6. Questions et remarques pour l'orchestrateur

- **Genre bateau-feu côté Pytheas** : `balisage.json` ne porte que la classe S-57 (`classe` LITFLT ou LITVES) ; Monde n'écrit aucun genre (aucune occurrence de « genre » dans `generer.py` ni `donnees_moteur.py`). Rien à signaler à l'agent `bateau_feu`.
- **AIS AtoN** à monde_3d : lire le MMSI dans INFORM (forme du § 3).
- **Décisions à porter au document du domaine** (`docs/30_monde.md`, que je ne modifie pas) : règle des 2 M, fermeture à 200 m, valeur inconnue, SIGGRP (1), AIS dans INFORM, SCAMIN 4 pour BOYISD, LITFLT, LITVES.

## Références

### Documents utilisés
- `.claude\taches\monde_balisage_base.md` ; `.claude\taches\journal\monde_balisage_base_etude.md` ; `CLAUDE.md` (règles 9, 10, 12) ; `docs/30_monde.md` (§ 7.4, 7.8.1, 7.11).
- OHI, S-57 Appendix B.1, ENC Product Specification, éd. 2.0, novembre 2000 (copie de la NOAA, `https://www.ocsdev.noaa.gov/RNC2.0/S57AppB%20Product%20Spec.pdf`).
- OHI, S-57 Appendix B.1 Annex A, Use of the Object Catalogue for ENC, éd. 4.4.0, octobre 2024 (`https://iho.int/uploads/user/pubs/standards/s-57/S-57%20Appendix%20B.1%20Annex%20A_Ed%204.4.0_FINAL.pdf`) : § 2.2.7.1 (tableau 2.5), § 12.8.1, § 12.8.3 (tableau 12.4), § 12.14.1.
- Catalogue S-57 éd. 3.1 livré avec GDAL : `s57objectclasses.csv`, `s57attributes.csv`, `s57expectedinput.csv`.
- NGA, Pub 114, List of Lights, 2026 August Edition (entrées 1128, 1224, 8932).
- AISM/IALA R0110 éd. 5.0 (2021), p. 14 (`Monde\sources\telechargements\aism_r0110\R0110.pdf`).
- SHOM, Balisage maritime (révision du 17/06/2026) ; OSM et OpenSeaMap par Overpass (`osm_overpass_manche`, 20/11/2026 ; `osm_overpass_etendue/zeebrugge_overpass.json`, 07/11/2026) ; extraits Geofabrik des fiches.
- Code : `outils/monde_s57/navigation.py`, `exporteur.py`, `gabarit.py`, `maitre_essai.py` ; `outils/monde_socle/base_terre.py`, `telecharger.py`, `ecarts_balisage.py` ; `outils/monde_3d/donnees_moteur.py`, `banque_choisir.py`, `pyramide.py`.

### Documents utiles
- Wiki OSM « Seamarks » (catégories des marques) ; ODbL 1.0.
- `docs/20_instruments.md` § 6.3 (RACON, cibles radar).

# Part monde_3d (26/11/2026)

Même copie et même branche. Les fichiers de monde_s57 (`base_balisage.py`, `maitre_essai.py`) ne sont pas touchés. La chaîne complète (monde, paquet, tuiles) n'est pas lancée.

## 1. Commits

- **f0930ca** : correctif des lecteurs du maître ; `unir` ; `calculer` sans `[niveaux]` ; LITFLT et LITVES dans `balisage.json` (`generer.py`, `donnees_moteur.py`, `banque_choisir.py`).
- **00850ea** : règle Mo(lettre) (`donnees_moteur.py`).
- **1aab8f6** : modèle `bateau_feu` à la banque (`banque_balisage.py`, `banque_balisage_blender.py`, `banque/catalogue.json`, `banque/balisage/bateau_feu.glb`).
- **36dce28** : coque du `bateau_feu` aux dimensions de LV 21 (`banque_balisage.py`, catalogue, `.glb`).

## 2. Correctif bloquant (maître gelé sans les couches neuves)

- **Un seul lecteur des couches** : `generer.couches(chemin)` rend les couches du gabarit présentes au maître, comme `exporteur.couches_maitre`.
  - `generer.lire_maitre` (lu par `monde.py`, `grilles.py`, `recette.py`, `banque_bati`, `bati_enrichi`…) rend une liste vide pour une couche absente.
  - `donnees_moteur.lire_maitre` et `banque_choisir.main` (maître d'essai) ne lisent que les couches présentes.
- **`unir`** : plus aucune exception n'est attrapée, donc un maître illisible arrête la chaîne. Un maître fin sans balisage ni obstacle est signalé en remarque (`havre_bassins`, vide par nature).
- **`controler_monde`** : le même `try/except` est retiré. Avec lui, le contrôle perdait la zone des deux côtés et passait quand même.
- `generer.SANS_VOLUME` reçoit RTPBCN (« pas encore porté, RACON au maître et à la cellule seulement »). Sans cela, le bilan de `generer` s'arrêtait sur un RACON.
- **Preuve**
  - Le code d'origine (gabarit sans les cinq couches neuves) et le code corrigé font rendre à `calculer` **les mêmes octets** (balisage, obstacles, modèles, approches). Objets par maître :

    | Maître | Balisage | Obstacles |
    |---|---|---|
    | `le_havre` | 67 | 9 |
    | `port_2000` | 111 | 2 |
    | `antifer` | 72 | 3 |
    | `seine_estuaire` | 119 | 23 |
    | `havre_bassins` | 0 | 0 |

    Avant le correctif, `le_havre` levait `DataLayerError: Layer 'BOYISD_P'`.
  - Comparaison au `balisage.json` livré (`Pytheas\monde\manche`, lu en place) : les entrées LHV (61), PDM (111), ANT (72) et SES (119) sont **égales champ pour champ**. Les 6 entrées LHV absentes du livré sont des doublons qu'`unir` ôte au profit de Port 2000, pour la raison « contour » : LHV-BCNSPP-0002 et LHV-LIGHTS-0027 à 0031.
  - `unir` des cinq maîtres fins rend le `balisage.json` livré à l'identique (363 objets). Avec les fenêtres de la base, les 363 objets restent inchangés et s'y ajoutent les 19 aides de `base_large_sussex`, seule fenêtre écrite.

## 3. donnees_moteur

- **Union** : `fenetres_de_base()` (liste `base` de `config/monde.toml`) entre dans `unir` avec les maîtres, dans `monde()` comme dans `controler_monde()`.
  - Les niveaux de `monde.json` restent ceux du plus ancien maître **fin** : `base` a le rang 1 mais n'a pas de `[niveaux]`.
  - La règle « la base perd toujours » est celle que monde_s57 a écrite dans `unir`.
- **Essai de la priorité**, sans la chaîne (`calculer` remplacé par un faux) : une bouée de `base` qui double LHV-BOYLAT-0001 est ôtée avec la raison « base », que la base soit au rang 1 ou au rang 9. Une bouée de base sans pendant fin est gardée.
- **`calculer` d'une fenêtre sans `[niveaux]`** : aucun MNT ouvert, rien listé hors du terrain, dalles non lues. Arrêt clair si le maître porte un objet fixe, un obstacle ou un feu à HEIGHT.
  - Essayé sur `base_large_sussex` : 19 aides, et aucune approche en dehors des deux du § 5.
  - Greenwich (BLSU-LITVES-0001) y reçoit le modèle `bateau_feu`.
- **Contrat bateau_feu**
  - `generer.flottante()` (BOY, LITFLT, LITVES) sert à `balise()`, à `flottant`, à `cible_radar` (avec BCN) et au contrôle de `controler`.
  - Greenwich sort en `"classe": "LITVES"`, `flottant` et `cible_radar` vrais, modèle `bateau_feu`.
  - Ses deux feux (Fl 5 s, feu fixe de mouillage) ont `support` = BLSU-LITVES-0001 et `flottant` vrai.
  - Aucun champ neuf.
  - RTPBCN reste hors de `balisage.json`, comme FOGSIG et RADRFL.

## 4. Règle Mo(lettre)

- **Règle** (`sequence()`, LITCHR 12) : point de 5 pas (0,5 s), intervalle de 5 pas, trait de 15 pas ; l'éclipse finale prend le reste de la période. `# ESTIME` porte sur le seul choix du trait au minimum (3 l).
- **Lu sur le disque** (`pdftotext`), R0110 éd. 5.0, p. 14 :
  - point d'environ 0,5 s ;
  - trait d'au moins trois points ;
  - d ≥ l ;
  - exemple Mo(A) : l = 0,5, d = 0,5, l' = 1,5, d' = 4,5, p = 7 s ;
  - une seule lettre en général, deux par exception.
- **Lettres** : UIT-R M.1677-1 (10/2009), annexe 1, § 1.1.1, et § 2.1 et 2.2 (trait de trois points, intervalle d'un point). Le PDF a été lu par récupération web, sans copie au disque du projet.
- **SIGGRP** : le SHOM y écrit la lettre, sous la forme `(A)`. Le jeu compte 14 feux Mo, lettres A, U, Y, L, X, P et D.
- **Arrêts clairs**
  - SIGGRP autre qu'une seule lettre, avec la consigne de passer par SIGSEQ ;
  - période trop courte pour laisser une éclipse finale ;
  - SIGPER absent.
- **Contrôle** : `rythme_tenu` compte un éclat par signe de la lettre.
- **Test**
  - Mo(A) à 12 s donne 0,5 / 0,5 / 1,5 / 9,5 s. Ce test tourne dans `controler` (« règle Mo »).
  - Mo(P) à 30 s et Mo(Y) à 12,5 s se calculent.
  - Mo(O) à 5,5 s, Mo(AU) et Mo(A) sans période s'arrêtent.
- **Raccourci Fl(2) des dangers isolés** (`donnees_moteur.py`, l. 182) : juste, rien changé. Il ne sert que sans SIGSEQ, car la SIGSEQ du maître passe d'abord (l. 152). Les 2 BOYISD de la base, RP (FR000003809900001) et DA (FR000003783400001), ont au SHOM des feux LITCHR 2, SIGGRP (2), SIGPER 6 s, SIGSEQ « 1.00+(1.00)+1.00+(3.00) ». `du_shom` reprend cette SIGSEQ au maître : la source prime. Séquence identique avec ou sans SIGSEQ (1/1/1/3 s).

## 5. Banque

- **Modèle `bateau_feu`** : classe LITVES, COLOUR 3.
  - Coque rouge en boîte : 40,57 × 8,08 m, tirant d'eau 3,2 m, franc-bord 0,61 m.
  - Tour rouge de 1,2 m au milieu, lanterne blanche de 1 × 1 m.
  - Nœud « feu » à 12,0 m au-dessus de l'eau ; collision en boîte ; 204 triangles.
- **Sources du modèle**
  - Pub 114 : « Red hull, light tower amidships ».
  - Foyer de 12 m : lu sur OSM, nœud 1445191917 (Greenwich).
- **Dimensions**
  - **Trinity House n'en publie aucune** : pages de Greenwich et de Sandettie lues le 26/11/2026.
  - Longueur 40,57 m, largeur 8,08 m et creux 3,81 m lus sur LV 21 (Trinity House, 1963), registre National Historic Ships n° 2330 (https://nationalhistoricships.org.uk/register/2330/light-vessel-21-varne, lue le 26/11/2026), commit 36dce28. Le radar de Pytheas prend les mêmes valeurs. Seul `bateau_feu.glb` change d'octets (coque plus grande), les 37 autres non.
  - Tirant d'eau 3,2 m `# ESTIME`, sans source : ordre de grandeur pris par le radar, sous le creux de LV 21.
  - Franc-bord = ce creux moins le tirant d'eau (`# ESTIME`). Tour et lanterne : `# ESTIME` sans source.
  - **À voir par ETDEL** : un franc-bord de 0,61 m donne une coque très basse sur l'eau.
- **Production** : `banque_balisage` refait toute la banque de balisage.
  - Les **37 autres .glb sont aux mêmes octets** (SHA-256 avant et après).
  - Le catalogue ne gagne que l'entrée `bateau_feu`.
  - Deux passes donnent les mêmes octets.
- **Vue** : `captures\balisage_base\banque_bateau_feu.png`, rendue à part par `vue_coque`, avec la lumière et la mire de la planche, de trois quarts par bâbord. La planche du balisage reste sans le bateau-feu. Son aspect reste à juger par ETDEL.
- **LITFLT et LITVES de la base**, d'après le comptage de monde_s57 (4 fenêtres sur 31, commits 6ef9327 puis f2796d8) :
  - **LITFLT : 0**.
  - **LITVES : 2**. Greenwich est dans `base_large_sussex`, écrit au maître. Sandettie est dans `base_opale`, passé de LITFLT à LITVES par f2796d8, pas encore écrit.
  - Varne (LITVES) viendra avec la tuile 9/257/171.
  - Il n'y a pas de modèle LITFLT : un feu flottant recevrait `None`, et son feu resterait à la flottaison.
- **Modèle le plus proche** (`banque_choisir.proche`), sur les profils des formes à créer relevés par l'étude (§ 6) :

  | Classe, forme, couleur | Modèle retenu |
  |---|---|
  | BOYSPP sphérique, jaune ou blanche (BOYSHP 3) | bouee_marque_speciale |
  | BOYSPP espar (5), cylindrique jaune ou blanche (2), charpente blanc et noir, BOYSHP 7 | bouee_marque_speciale |
  | BOYCAR N, E, S ou O, espar (5) | bouee_cardinale_nord, _est, _sud ou _ouest |
  | BOYCAR conique ou cylindrique | la cardinale de même CATCAM (charpente) |
  | BOYLAT bâbord, conique, rouge (BOYSHP 1) | bouee_laterale_babord_charpente (à égalité avec la cylindrique ; premier identifiant retenu) |
  | LITFLT | aucun (None) |

  - Relevé réel sur la seule fenêtre écrite (`base_large_sussex`) : BLSU-BOYSPP-0002 « Rustington Waverider » (BOYSHP 3, COLOUR 6) et BLSU-BOYSPP-0003 (BOYSHP 5, COLOUR 6), tous deux en `bouee_marque_speciale`.
  - La liste complète sortira de `donnees_moteur --monde`, après la chaîne.

## 6. Non fait ou non vérifié

- **Non lancés**
  - La chaîne complète, ainsi que `donnees_moteur --monde` et `--controle`.
  - `produire` et `controler` d'une zone, qui exigent le `monde.json` de `generer`. Le contrôle Mo et le contrôle « flottant » de `controler` n'ont donc pas tourné en vrai : seuls `sequence` et `calculer` ont été essayés.
- **Coût de `unir` avec les bases** : 16 s pour 36 maîtres, dont 31 fenêtres et parmi elles 30 sans balisage. La recherche des doublons est quadratique ; son coût n'est pas mesuré à environ 1 350 objets.
- **Recette** : `monde_recette/recette.py`, l. 384, filtre encore le balisage par `BOY|BCN|TOPMAR|LIGHTS`. LITVES et LITFLT y manqueront ; c'est à faire par monde_recette.
- **`docs/30_monde.md`** n'est pas touché, car hors de mon périmètre. À y porter par l'orchestrateur :
  - la règle Mo ;
  - les fenêtres de la base dans l'union ;
  - le modèle bateau_feu et ses `# ESTIME`.
- Aucune vue dans Godot du modèle posé avec son feu.

## Références (part monde_3d)

### Documents utilisés
- `.claude\taches\monde_balisage_base.md` ; ce journal (part monde_s57) ; `journal\monde_balisage_base_etude.md` (§ 4, § 6, C2, C3) ; `journal\interface_bateau_feu.md` (contrat) ; `CLAUDE.md` (règles 9 et 10).
- AISM/IALA R0110 éd. 5.0 (2021), p. 14 (`Monde\sources\telechargements\aism_r0110\R0110.pdf`).
- UIT-R M.1677-1 (10/2009), International Morse code, annexe 1, § 1.1.1 et § 2 (https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I!!PDF-E.pdf).
- NGA Pub. 114, 2026 August Edition (description des bateaux-feux, d'après l'étude C2).
- Trinity House, pages Greenwich Lightvessel et Sandettie Lightvessel (trinityhouse.co.uk, lues le 26/11/2026 : aucune dimension).
- National Historic Ships UK, registre n° 2330, Light Vessel 21 (https://nationalhistoricships.org.uk/register/2330/light-vessel-21-varne).
- OSM, nœud 1445191917 (Greenwich Lightvessel), d'après l'étude C2.
- SHOM, Balisage maritime (`shom_balisage`), couche `lights` : SIGGRP des feux Mo.
- Code : `outils/monde_3d/donnees_moteur.py`, `generer.py`, `banque_balisage.py`, `banque_balisage_blender.py`, `banque_choisir.py` ; `outils/monde_s57/exporteur.py` (`couches_maitre`), `gabarit.py`.

### Documents utiles
- `docs/30_monde.md` § 7.8.5, § 7.9.3, § 7.9.4, § 7.12.1 ; `docs/20_instruments.md` § 6.3.


# Part monde_recette (26/11/2026)

Même copie et même branche ; seul `outils/monde_recette/recette.py` est touché. Chaîne non lancée.

- **Changé** : `controler` prend ses balises par `generer.balise` et ses flottants par `generer.flottante` (même définition que `balisage.json`) ; LITVES et LITFLT entrent donc dans la concordance maître → cellule → `balisage.json` (position, attributs, support, `flottant`) ; nouveau contrôle `cible_radar` = flottant ou BCN ; le contrôle « bouées » (fond en eau, pas sur la terre) s'étend à tous les flottants.
- **Lecteurs du maître relus** : `controler`, `preuve.py`, `recette.py` l. 1590 et 2387 filtrent par `pyogrio.list_layers` (couches présentes seulement) : tolèrent les 5 couches neuves absentes d'un maître gelé ; `lire_maitre` importé de `generer` est déjà corrigé (`generer.couches`). Rien d'autre à changer.
- **Essai** (sans chaîne) : sur `le_havre`, `port_2000` (34 couches, sans les neuves) les prédicats ancien et nouveau donnent les mêmes classes balises et flottantes, donc même recette ; sur `base_large_sussex` (39 couches), LITVES (1) et LITFLT (0) entrent, RTPBCN (2) reste hors balisage.json. `controler` complet non rejoué : il lit `build/godot` ou `build/monde`, absents de la copie.

# Chaîne complète (16 fenêtres), 26/11/2026

Copie `chantiers\balisage_base`, branche `chantier/balisage_base`. Commits : **1060fd0** (fiche `base_hastings`, édition 2, mentions ; avec le code, c'est ce qui a produit la passe 1), **29c2f17** (correction du feu, commit à part). Les 16 `maitre.gpkg` réécrits ne sont **pas commités** (consigne : fiches et code seulement) ; leurs SHA sont dans `journal\balisage_base_empreintes_passe2.json`, sauf celui de base_large_berck, réécrit après la correction.

## 1. base_hastings
- Couverture : la fenêtre (de 0 à 0,703° E, de 50,736 à 51,179° N) est dans `osm_overpass_manche` (boîtes `seamark_24` et `_25`, de 50,3 à 51,3° N). La fiche ne déclare aucune source nouvelle ; le SHOM ne couvre pas l'Angleterre.
- `--zone base_hastings --compter` : BOYLAT 2, BOYSPP 2, LIGHTS 4 (OpenSeaMap), aucun objet écarté.
- Fiche : édition 1 → 2 du 2026-11-26, avec les mentions `shom_balisage` et `osm_overpass_manche`, comme `base_beachy_head`.
- `--toutes --compter` à la tête : les 16 fenêtres attendues portent du balisage, et elles seules. Total : BOYCAR 109, BOYISD 2, BOYLAT 237, BOYSAW 8, BOYSPP 155, LITVES 2, LITFLT 0, LIGHTS 321, TOPMAR 453, FOGSIG 7, RTPBCN 9, RADRFL 63.

## 2. Entrées de la copie
- Copiés de `chantiers\fusion_seine` (lecture seule, robocopy sans /MIR) : `build\monde`, `build\derives`, `build\enc\ENC_ROOT`, et les `mnt_maitre.tif` manquants.
- Ils sont nécessaires parce que `paquet --monde` réexporte les 35 maîtres.
- Avant la copie : monde 4bf48600e5cc = manifeste, 0 écart. Après la copie : SHA égaux à ceux de la source.
- Ces fichiers portent les dates de la source (de 11 h 56 à 12 h 07), d'où les cellules « d'avant 12 h 08 » vues par l'orchestrateur ; ils ne servent jamais de sortie « après ».
- Les 3D (tuiles, grilles) sont copiées, pas refaites : `grilles` ne lit que DRGARE_A des maîtres, et `monde.py` ne lit que les maîtres fins. Aucun des deux ne lit une couche écrite par base_balisage.

## 3. Passes (`<scratchpad>\bb\chaine.sh` : base_terre en série, base_fonds et derives à 4 en parallèle, exporteur en série)

| Étage | Passe 1 (18 h 36 – 20 h 26) | Passe 2 (20 h 29 – 21 h 51) | Passe 2 = passe 1 |
|---|---|---|---|
| base_terre ×16 | 30 min (de 4 s, beachy_head, à 384 s, opale_sud) | 26 min | maîtres 16/16 mêmes octets, réécrits |
| base_fonds ×16 | 20 min (base 891 s) | 12 min | MNT 16/16 mêmes octets (et empreinte des fiches) |
| derives ×16 | 48 min (bessin 1 734 s, base 1 064 s) | 32 min | **octets différents** sur les 16 : seule la date `last_change` de `gpkg_contents` change, toutes les tables sont identiques (vu sur val_de_saire, refait une 3e fois). Défaut ancien de derives, signalé à « monde » par l'orchestrateur, non corrigé |
| exporteur ×16 | 11 min | 9 min | cellules de `build\enc\ENC_ROOT` : les 16 XX3 et CATALOG.031 aux mêmes octets |
| donnees_moteur --monde --controle | **arrêt** (BLBE-LIGHTS-0001) | — | — |

- **Arrêt de la passe 1.** `donnees_moteur.sequence` refuse le feu SHOM FR000003192900003 (Vergoyer Nord, BOYCAR de base_large_berck) : VQ W, SIGPER 1,0 s, SIGSEQ `0.30+(0.30)`. C'est la donnée brute du SHOM, relue dans `balisage.gpkg`. C'est le seul cas sur les 321 feux des 16 fenêtres.
- **Décision du général (26/11/2026).** Quand la somme de SIGSEQ ne fait pas SIGPER, le caractère prime. L'écart est listé, et aucun feu n'est écarté.
- **Branche prise.** Sans SIGSEQ, la règle RAPIDE cale la séquence sur SIGPER : 60 éclats/min, la cadence d'un Q. C'est donc SIGSEQ qui sert, et SIGPER prend sa somme.
- **Correction 29c2f17** (`base_balisage.accorder`, plages de R0110 éd. 5.0 : Q p. 10, VQ p. 12, UQ p. 13) : SIGPER 0,6 s, séquence `111000`, **100 éclats/min**.
  - Un assert sur ce cas tourne au chargement du module.
  - Remarque listée : « Vergoyer Nord SHOM FR000003192800003 BOYCAR, feu FR000003192900003 : SIGSEQ 0.30+(0.30) (0.6 s) ≠ SIGPER 1 s ; retenu : SIGPER 0.6 s, somme de SIGSEQ (100 éclats/min) ».
- **Refait ensuite (21 h 53 – 22 h 32), une seule passe.** base_large_berck : terre 89 s, fonds 106 s, derives 591 s, exporteur 67 s. Puis `donnees_moteur --monde --controle` (62 s, tous les « ok », deuxième passe interne aux mêmes octets) et `paquet --monde --controle` (1 419 s, 956 « ok »).

## 4. Monde produit
- `D:\CLAUDE_CODE\_SIMU\chantiers\balisage_base\build\monde`, **version 6d1292b3bfc1**. Disque = manifeste : 0 écart sur 1 512 fichiers. 36 cellules.
- Recette et preuve du monde non lancées (non demandées) : `paquet.json` a donc un verdict de recette nul.
- **Cellules** (`journal\balisage_base_octets.md`) : 16 cellules changent sur 36, exactement les XX3 des 16 fenêtres à balisage, chacune à édition + 1 :
  - BEACH 1→2, BESIN 4→5, BSOMM 2→3, DIEPP 2→3, FECAM 2→3, FLAND 1→2, HAGUE 2→3, HASTI 1→2 ;
  - LBARF 2→3, LBERK 2→3, LSUSX 2→3, OPALE 1→2, OPSUD 1→2, SAVAL 1→2, SEINE 10→11, VSAIR 2→3.
  - Les 20 autres (zones fines gelées, XX4, XX5 et XX3 sans balisage) et rien d'autre que CATALOG.031 gardent leurs octets.
- **XX3SEINE** est en édition 11, telle que la fiche de la branche la donnait déjà (commit antérieur). Je n'y ai pas touché ; à fixer par « monde » à la fusion.

## 5. Comptes de balisage.json
- 1 546 objets en tout.
- Fenêtres de la base (codes B…, BASE) : BOYCAR 107, BOYISD 2, BOYLAT 206, BOYSAW 8, BOYSPP 153, LITVES 2, LIGHTS 287, TOPMAR 418, soit 1 183 objets.
- **Source** (comptage des 16, hors RTPBCN, FOGSIG et RADRFL, que `balisage.json` ne porte pas) : 1 287 objets.
- **Écart de 104 objets**, tous des doublons « base » ôtés par `unir`, tous de la fenêtre `base` : 42 face à SES, 33 face à ANT, 23 face à LHV, 6 face à PDM. Par classe : BOYCAR 2, BOYLAT 31, BOYSPP 2, LIGHTS 34, TOPMAR 35.
- Les 15 autres fenêtres sont égales à la source, classe par classe. **Aucun autre écart.**
- `unir` ôte en plus 6 doublons LHV → PDM (raison « contour »), comme avant.
- Zones fines inchangées : LHV 61, PDM 111, ANT 72, SES 119. Remarque : havre_bassins sans balisage.

## 6. Non fait ou non vérifié
- **Seconde passe de XX3LBERK après la correction**, à faire demain : base_terre, base_fonds, derives, exporteur de base_large_berck, puis `donnees_moteur --monde --controle` et `paquet --monde --controle`. Attendu : mêmes octets que le maître, la cellule et le monde 6d1292b3bfc1 de ce soir.
- Preuve en deux passes de `donnees_moteur` et de `paquet` sur la chaîne entière : seule leur seconde passe interne (`--controle`) a tourné.
- Les dérivés ne sont pas aux mêmes octets d'une passe à l'autre (date `last_change`) : défaut de derives, hors de cette tâche.
- `recette --monde` et `preuve --monde` non lancés ; tuiles 3D copiées, pas refaites.
- Les 16 maîtres réécrits (`maitres\base*\maitre.gpkg`) restent hors commit, en attente d'une décision : la consigne disait fiches et code seulement, alors que le § 7.11.2 versionne les maîtres.

## Références
- Documents utilisés : `.claude\taches\monde_balisage_base.md` ; ce journal ; `journal\balisage_base_comptage.txt` ; `docs/30_monde.md` (§ 7.11.3, question 66) ; AISM R0110 éd. 5.0, p. 10, 12 et 13 (`Monde\sources\telechargements\aism_r0110\R0110.pdf`) ; SHOM, Balisage maritime (`shom_balisage`, couche `lights`) ; code `outils/monde_s57/base_balisage.py`, `paquet.py`, `derives.py`, `outils/monde_3d/donnees_moteur.py`.
- Documents utiles : `journal\balisage_base_octets.md` ; `journal\balisage_base_empreintes_passe1.json` et `_passe2.json`.

## Suite du 27/11/2026 : seconde passe de Berck, recette et preuve, règle (f)

### Seconde passe de base_large_berck
- Le 27/11/2026, de 9 h 06 à 9 h 53, branche à 0fd8603 (les 16 maîtres commités par l'orchestrateur).
- Passe A (empreintes avant) : maître 864650d5…, égal au commit ; MNT fc2022a5… ; XX3LBERK 07d05abe… dans build\enc et 652fb90c… dans le monde ; monde 6d1292b3bfc1, conforme au manifeste.
- Passe 2 (terre 99 s, fonds 115 s, derives 688 s, exporteur 70 s, donnees_moteur 98 s, paquet 1 724 s) : tout est aux mêmes octets. Seul `derives_u3.gpkg` diffère (date `last_change`).
- Monde : **6d1292b3bfc1**, inchangé.
- La preuve en deux passes couvre désormais les 16 fenêtres.

### Recette et preuve du monde 6d1292b3bfc1
- `recette --monde` : **NON CONFORME**, 11 contrôles en échec sur 483, 330 écarts (`build\recette\manche\rapport.md`, 3 703 s).
  - **Concordance maître ↔ balisage.json « en trop »** : le_havre 23, port_2000 6, seine_estuaire 42, antifer 33. S'y ajoute le contrôle du monde « Rien ne se crée deux fois » (104). La recette départage encore les doublons par le rang et le contour. Elle garde donc la bouée BASE, rang 1, alors qu'unir applique « la base perd toujours ». Ces 5 échecs viennent du code de la recette : correction confiée à part par l'orchestrateur, recette.py non touché.
  - **Bouées en eau** : des bouées de la base sont sur un fond du monde au-dessus du ZH, dans baie_somme (45), opale_sud (37), bessin (35), flandre (2), opale (2) et dieppe (1). Ce sont les estuaires et baies découvrants (Somme, Canche, Authie, baie des Veys). À trancher.
- `preuve --monde` : **FAITE**, 0 défaut non détecté sur 27 (7 314 s).

### Règle (f) (code local, non commité, en attente du choix d'ETDEL entre (g) et (f2))
- **Codée dans `base_balisage.py`** :
  - un flottant sur la LNDARE est écarté « à terre » ;
  - sinon, un flottant dans une surface `harbour=yes` des extraits de la fiche (multipolygones des PBF ; voies fermées des extraits Overpass) est écarté ;
  - sinon, un flottant dans la barrière des seuls ouvrages OSM (breakwater, pier, groyne), fermée à PORT = 1 000 m (`# ESTIME`), est écarté ;
  - FERMETURE est supprimée ; `--essai` note le classement contre `outils/monde_s57/base_balisage_essai.csv` (copie de `captures\balisage_base\planches\jeu_essai.csv`).
- **Essai (f)** :
  - 79 bien gardées, 29 bien écartées, 0 écartée à tort ;
  - gardées à tort : exactement les 8 connues (BA1, BA2, BA3, TM3, TM4, et les 3 du canal de Caen) ;
  - à trancher : 1 gardée (La Truite), 8 écartées. Les 4 marques de passe de la ligne des digues de Cherbourg sont dans la surface « Rade de Cherbourg » (rel/4098529), à plus de 1,2 km de tout ouvrage. No7, D8 et les 2 sans nom de Dives et Trouville sont dans la barrière des ouvrages, avec des épis et jetées à 50 à 126 m.
- **(f1)** (surfaces réduites de 200 m, ouvrages à 600 m) : non essayée, consigne retirée.
- **Comparaison pour ETDEL**, sur les 30 fenêtres (scripts `<scratchpad>\bb\g.py`, `compter_*.txt`). (g) = la terre seule.
  - **(g) contre (f) : +41 gardées**, détaillées ci-dessous.
  - **(g) contre (a) : +12 gardées** : canal de Caen 3 ; Dives et Trouville 4 ; AUAL1 à AUAL3 ; TM5 ; VNAV.
  - Aucune bouée n'est écartée par (g) seule.
  - Les 41 de (g) contre (f), par fenêtre :

    | Fenêtre | Bouées gardées en plus par (g) | Lieu |
    |---|---|---|
    | base | No11 à No16 et No24 (doublons de SES, ôtés par unir de toute façon) ; No7, D8 et 2 sans nom | chenal de la Seine ; Dives et Trouville |
    | base_bessin | Arromanches | |
    | base_flandre | AP3 à AP7, 1 sans nom, TM1, TM5 | avant-port Ouest de Dunkerque |
    | base_hague | 18 bouées | rade de Cherbourg |
    | base_opale_sud | RC1, RC2 et 1 sans nom | rade de Boulogne |

  - **Jeu sous (g)** : 79 bien gardées, les 37 « à écarter » toutes gardées, les 9 « à trancher » toutes gardées.
  - **À terre** : 43 sous toutes les règles, 38 dans base et 5 dans base_flandre.
- **No11 à No16 et No24** : ils ne sont pas dans Port 2000 (libellé du diagnostic à corriger). Ils sont dans seine_estuaire, même clé SHOM, à 0,0 m : SES-BOYLAT-0004, 0006, 0002, 0003, 0001 et 0011, et SES-BOYCAR-0001. unir les ôte (même classe, même clé dans SORIND, raison « base »). Ils font partie des 42 doublons BASE → SES.

### Écartés à terre : regroupement du journal (précision de « monde »)
La base ignore les ports (§ 7.5.1 et 7.5.2). Les 38 bouées « à terre » de base et les 5 de base_flandre sont des **eaux de port, hors zone fine**, et leur exclusion est conforme : Grand Canal du Havre (No3 à No29), bassins du Havre (L, L1, L2), Honfleur, bassin de Mardyck. 9 d'entre elles sont portées par Port 2000 (AW, LH23, LH25, PA2, PA4, MCN, MCO, MCS, FR000014334300001). Le rapport de base_balisage garde son libellé « à terre (LNDARE de la base) ». Second feu de LHA (FR000050113200003, Mo(A) sans période) : écarté et listé, car SIGPER est obligatoire.

### Non fait ou non vérifié (27/11)
- Chaîne de la règle retenue (deux passes des fenêtres touchées, donnees_moteur, paquet) : non lancée, en attente du choix d'ETDEL entre (g) et (f2). Le code de (f) n'est pas commité.
- Éditions selon la règle retenue : les XX3 touchées sont déjà en édition + 1 sur la branche. Rien n'est publié, elles y resteraient (§ 7.11.3 : une nouvelle édition à chaque régénération **publiée**).
- Échecs de la recette : non corrigés, hors de mon périmètre.

## Règle (g), 28/11/2026 (commit 4f94b4b, sur 323a5ca)
- **Règle (g) d'ETDEL** (§ 7.5.2), dans `base_balisage.py` : un flotteur est gardé dès qu'il est dans l'eau de la base. Il n'est écarté que dans la terre de la fenêtre ou d'une fenêtre de base voisine, listé « eaux de port, hors zone fine (LNDARE de la base) ».
- **Retirés** : l'essai (f) (surfaces harbour=yes, barrière des ouvrages, PORT), la lecture des jetées et `en_lambert`.
- **Doublons d'un maître fin** : ils restent l'affaire d'unir.
- **Diff** : 2 fichiers, 98 lignes ajoutées et 163 retirées.
- **Jeu étiqueté** (`base_balisage_essai.csv`) re-étiqueté selon (g) :
  - les 37 « ecarter » deviennent « garder », car aucune ne tombe dans la terre ;
  - les 29 « règle terre » deviennent « ecarter » (eaux de port, hors zone fine).
- **`--essai`** : 125 bien gardées (79 à garder + 37 re-étiquetées + 9 à trancher) et 29 bien écartées. Un assert l'exige.
- **`--toutes --compter`** : Total BOYCAR 110, BOYISD 2, BOYLAT 245, BOYSAW 8, BOYSPP 158, LITVES 2, LIGHTS 324, TOPMAR 460, FOGSIG 7, RTPBCN 9, RADRFL 63. Écartés par motif :
  - eaux de port, hors zone fine : 43 (base 38, flandre 5) ;
  - bouée du SHOM à moins de 2 M (OSM) : 112 ;
  - attribut obligatoire absent : 2 (feu de secours de LHA ; Wk2, sans BOYSHP).
- **Non lancé** : chaîne, build, maîtres non refaits (on recale sur la tête que donnera « monde »).

## Chaîne de nuit sur la tête de « monde », 28/11/2026 (règle (g), 17 fenêtres)
- **Référence AVANT** : monde 3b7a7c50344c, copié de `chantiers\fusion_seine\build` à 17 h 38, avant l'écriture de « monde ».
  - Conforme à son manifeste ; SHA de la copie égaux à ceux de la source.
  - Recoupé avec `manche_angl_ouest_253\build` : mêmes octets (seul `base_poole\mnt_maitre.tif` diffère, hors de ce monde).
- **Fusion 6a45da1** (chantier/3D 9896e34) : conflits sur les seuls blocs [s57] de base, base_beachy_head et base_hastings.
  - Éditions non publiées gardées (11, 2, 2), date 28/11/2026.
  - Mentions gardées ; MNT, empreintes, Newhaven et voisinage pris de chantier/3D ; aucun maître en conflit.
  - Les MNT fins suivis (le_havre, port_2000, seine_estuaire, havre_bassins), écrasés par la copie de fusion_seine (déjà en 4b3f06c), ont été remis à 9896e34. Contrôle : exporteur le_havre redonne XX5LEHAV et XX4LHAPP aux octets de 3b7a.
- **--compter** : 17 fenêtres à balisage, base_wight comprise. Commit **aa63460** : mentions de base_wight, édition 1 gardée (jamais publiée).
- **Chaîne en deux passes**, sans erreur : passe 1 de 17 h 42 à 19 h 55, passe 2 de 19 h 55 à 21 h 38.
  - Étapes : terre, fonds, derives, exporteur, donnees_moteur --monde --controle, paquet --monde --controle.
  - Passe 2 = passe 1 sur les 135 empreintes, dérivés compris.
  - Monde **5106e1b30ea4** ; maîtres commités en **55e4953**.
- **Cellules face à 3b7a** : 17 XX3 changent sur 37, plus CATALOG.031 ; les 20 autres sont aux mêmes octets. Table et comptes dans `balisage_base_octets.md`.
- **recette --monde** (de 21 h 40 à 22 h 26) : « Recette NON CONFORME : 1 contrôle(s) en échec sur 497, 1 écart(s) ».
  - L'échec : « Bouées en eau » de base_wight, BWIG-BOYLAT-0020 (OSM node/9156195000), à 50,7355° N 1,2170° O, Wootton Creek.
  - Le fond du monde y est à 1,75 m au NM, à la PM95 du lieu (1,75 m), dans un estran de la cellule.
  - 25 autres bouées sur estran sont tolérées (sous la PM95).
  - Les 5 échecs de concordance et de doublons du 27/11 ont disparu (recette corrigée par fd9af59, 3f10749 et 15c3675).
- **preuve --monde** : non lancée, faute de temps avant l'arrêt du PC (environ 2 h) ; arrêtée à son tout début.

## Source déclarée = source employée, repli de Wight (29/11/2026)
- **Règle 66810ea** (`base_balisage.dessiner`) : le SHOM n'est lu que si [mentions].registre de la fiche nomme shom_balisage, OpenSeaMap que si elle nomme osm_overpass_manche, chacune à part. Aucun cas codé.
  - Essai : une fiche factice sans mentions ne reçoit aucun flotteur (dans `--essai`).
  - Le jeu étiqueté donne 125 bien gardées et 29 bien écartées ; `--compter` est inchangé sur les 17 fenêtres déclarées.
- **Revert 7f358d3** d'aa63460 : la fiche base_wight revient sans mentions de balisage, édition 1 du 26/11/2026. Motif : BWIG-BOYLAT-0020, Wootton Creek, sur un fond à la PM95 ; chenal après la séance.
- **base_wight seule, deux passes aux mêmes octets** (terre 8 s, fonds 73 s, derives 485 s, exporteur 59 s).
  - Maître c32fe0b3…, commité en 71ada1f ; MNT 02246197… ; XX3WIGHT c87d09e0…, aux octets de 3b7a.
  - Maître face à 3b7a (5208643a…) : mêmes couches, mêmes nombres d'objets, plus les 5 couches neuves du gabarit, vides.
  - XX3WIGHT relue : aucun objet de balisage.
- **Monde a5be8f27ce7a** (donnees_moteur 71 s, paquet 1 909 s).
  - Face à 5106e1b30ea4 : seules XX3WIGHT et CATALOG.031 changent.
  - Face à 3b7a : les 16 XX3 changent ; XX3WIGHT et les 20 autres sont aux mêmes octets.
  - balisage.json : 1 568 objets, dont 1 205 pour la base. Détail dans `balisage_base_octets.md`.
- **recette --monde** : « Recette CONFORME : 0 contrôle(s) en échec sur 497, 0 écart(s) » (3 077 s).
- **Phrase à porter au § 7.5.2** : « Source déclarée = source employée (29/11/2026) : une fenêtre de base ne reçoit le balisage du SHOM que si sa fiche nomme `shom_balisage` dans `[mentions].registre`, et celui d'OpenSeaMap que si elle nomme `osm_overpass_manche` ; chaque source est testée à part, sans cas par fenêtre. base_wight n'en nomme aucune tant que le chenal de Wootton Creek n'est pas au fond (BWIG-BOYLAT-0020). »
- **preuve --monde** : « Preuve FAITE : 0 défaut(s) non détecté(s) sur 27 » (5 748 s, fin à 11 h 51).

## Essai réel du 29/11/2026
- **Versions** : monde a5be8f27ce7a, copié par robocopy /MIR dans `chantiers\bateau_feu\monde\manche` (manifeste conforme ; `manche_avant` est gardé) ; Pytheas 38d4631 et Phileas 21049af, en détaché, sans commit.
- **Import Godot** : rc 0, sans erreur.
- **Passages** : 8 passages serveur + Phileas, en 127.0.0.1 et hors écran. Scénarios de nuit au scratchpad : Greenwich à 0,5 M, cap 180 ; avant-port Ouest de Dunkerque, cap 195.
- **Pare-feu** : aucune boîte du pare-feu Windows n'est apparue, du moins aucune n'a été vue (fenêtres hors écran).
- **Captures et lecture** : `captures\balisage_base\essai_reel\LISEZMOI.md`.
- **Serveur** : tous les passages sortent en rc 0, sans erreur ni avertissement ni Traceback. Le premier passage refait le rendu S-57 des 37 cellules. Une seule remarque, au radar : « 61 jetés (file pleine) » sur 798 instantanés.
- **Godot** : toutes les fenêtres sortent en rc 0, avec un bilan `erreurs=0`. On relève :
  - **107 × « ERROR: Invalid polygon data, triangulation failed »** au poste instructeur, dans `carte_2d.gd:1294` (`_dessiner_vecteur` ← `_dessiner_marques`). Elles n'apparaissent que sur les vues de Dunkerque à 0,4 px/m. C'est la pointe du vecteur vitesse fond du navire propre, à plus de 150 km hors de la vue : sans lien avec le balisage, non corrigé ;
  - WARNING « balisage : ANT-BCNSPP-0006 sans cote ni support à modèle, non posé », et de même pour ANT-BCNSPP-0008, à chaque vue 3D ;
  - WARNING « 2 ObjectDB instances were leaked at exit », à la sortie des vues 3D.
- **Constat sur la vue 3D de nuit** : à une capture prise au hasard, les feux à éclats courts sont souvent éteints. À Dunkerque, à t = 65 s, aucun feu n'est visible. La capture a été refaite à t = 60,2 s, dans l'éclat.
- **Reprise du 29/11 (12 h 15 à 12 h 25)**
  - **Dunkerque, image « éclat » absente au premier contrôle** : le passage n'avait pas encore tourné, car il venait en file après celui de Greenwich. Il a fini en rc 0 et l'image a été écrite : on n'y voit aucun feu.
  - **Vues de nuit en jumelles** (champ de 6°), capture à un instant allumé selon `Feux.allume_sequence`, puis une prise de contrôle dans l'éclipse :
    - Greenwich : point blanc de 4 à 5 px, absent dans l'éclipse ; la coque n'est pas visible de nuit ;
    - DW17 : point vert de 4 à 5 px, absent dans l'éclipse ;
    - AP3 : rien de nuit. De jour, la bouée est bien posée.
  - **Cause, sans correction** : dans `decor_balisage._feu`, la portée n'est posée que si balisage.json en donne une. Sinon `Protocole.Feu.portee` reste à 0 et `Feux.intensite(0)` vaut 0 : le feu n'émet rien.
    - Sont touchés 111 des 333 feux flottants du monde a5be8f27ce7a, dont 4 en zone fine. Parmi eux : toutes les bouées AP, TM et BA de l'avant-port Ouest de Dunkerque (le SHOM ne donne pas de VALNMR) et le feu de mouillage F.W de Greenwich.
    - À trancher entre Monde (une portée pour chaque feu) et rendu3d (une intensité par défaut).
  - **Fin** : processus arrêtés, ports libres. Les deux copies sont remises sur `chantier/bateau_feu` (e7fa8f1 et 0b76b84), sans commit. Le monde d'essai reste dans `monde\manche`.

## Recalage sur a20a518 et fenêtres neuves (30/11/2026)
- **Fusion** : avance rapide de 71ada1f à a20a518 (chantier/3D contenait déjà 71ada1f par dd53e25). Aucun conflit, aucun commit de fusion.
- **Modification non commitée trouvée** dans la copie, hors de ma tâche, laissée telle quelle : `outils/monde_3d/banque_balisage.py` (TIRANT_COQUE 3,81 m, FRANC_BORD_COQUE 2,1 m).
- **Fenêtres neuves depuis 9896e34**, toutes dans `config/monde.toml` et sans mention de balisage. Leurs MNT, aux empreintes des fiches, sont copiés de leurs voies dans cette copie, hors git.

  | Fenêtre | Voie | Cellule |
  |---|---|---|
  | base_brighton (BBRI) | est, manche_angl_est_255 | XX3BRIGH éd. 1 |
  | base_douvres (BDOV) | est, manche_angl_est | XX3DOVER éd. 1 |
  | base_solent (BSOL) | ouest, manche_angl_ouest_171 | XX3SOLNT éd. 1 |

- **`--compter`** (sources de la fiche) : les 16 fenêtres déclarées sont inchangées ; brighton, douvres, solent et wight ne reçoivent rien.
- **Sources forcées** (lecture de travail, `<scratchpad>\bb\neuves.py`) :
  - brighton : BOYLAT 12 ;
  - douvres : 14 structures dont Varne (LITVES, Pub 114 n° 1224, à 209 m d'OSM) ; 3 écartés ;
  - solent : 225 structures ; 39 écartés, dont 6 eaux de port, hors zone fine.
  - Fonds du MNT de base : aucun flotteur au-dessus de la PM95 ; 5 à Brighton Marina et 34 dans le Solent sont sur un estran, sous la PM95.

## Estrans des fenêtres neuves, 30/11
- **Méthode** : lecture de travail (`<scratchpad>\bb\estrans.py`), sources forcées comme dans `neuves.py`.
  - Règle de `bouees()` de la recette, avec ses fonctions `altitude_monde`, `hors_du_monde`, `lire_couche` et `vers_plan`.
  - Fond du monde au centre de la maille du MNT maître ; ZH et PM95 des surfaces de maree/.
  - Cellules et mondes lus en place : XX3SOLNT dans `manche_angl_ouest_171\build\monde` (6deb1729bc29), XX3BRIGH dans `manche_angl_est\build\monde` (a15f105bb0f0).
  - MNT de base aux empreintes des fiches.
- **Résultat** : 39 flotteurs au-dessus du ZH (34 dans le Solent, 5 à Brighton Marina), tous **tolérés** : DEPARE à DRVAL1 < 0, fond sous la PM95. **Aucun échec.**
- Le fond du monde y est égal au MNT de base.

## base_solent : monde 6deb1729bc29 (D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171\build\monde)
| Flotteur | Nom | Position | Fond au NM (monde) | Fond au NM (MNT de base) | ZH | PM95 | DEPARE DRVAL1 | Verdict |
|---|---|---|---|---|---|---|---|---|
| BSOL-BOYLAT-0002 (OSM node/12616012643) | — | 50.8138 N -1.0250 E | -2.25 | -2.25 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYLAT-0015 (OSM node/3877272329) | No.10 | 50.7393 N -1.2870 E | -2.32 | -2.32 | -2.44 | 1.61 | -5.6 | toléré |
| BSOL-BOYLAT-0016 (OSM node/3877272341) | No.8 | 50.7433 N -1.2880 E | -1.89 | -1.89 | -2.47 | 1.64 | -5.6 | toléré |
| BSOL-BOYLAT-0061 (OSM node/9010712298) | — | 50.8138 N -0.8214 E | -2.65 | -2.65 | -2.70 | 2.02 | -5.6 | toléré |
| BSOL-BOYLAT-0062 (OSM node/9010712299) | — | 50.8159 N -0.8184 E | -2.53 | -2.53 | -2.71 | 2.02 | -5.6 | toléré |
| BSOL-BOYLAT-0063 (OSM node/9010712300) | — | 50.8169 N -0.8170 E | -2.55 | -2.55 | -2.71 | 2.02 | -5.6 | toléré |
| BSOL-BOYLAT-0070 (OSM node/9156122293) | — | 50.7847 N -1.3670 E | -0.81 | -0.81 | -2.22 | 1.44 | -5.6 | toléré |
| BSOL-BOYLAT-0072 (OSM node/9156302409) | 2 | 50.7374 N -1.1529 E | -1.57 | -1.57 | -2.61 | 1.78 | -5.6 | toléré |
| BSOL-BOYLAT-0073 (OSM node/9156302412) | 1 | 50.7380 N -1.1530 E | -1.75 | -1.75 | -2.61 | 1.78 | -5.6 | toléré |
| BSOL-BOYLAT-0080 (OSM node/9157379690) | — | 50.8197 N -1.0358 E | -2.52 | -2.52 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYLAT-0092 (OSM node/9157611314) | — | 50.8301 N -0.9926 E | -2.30 | -2.30 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYLAT-0109 (OSM node/9161187951) | — | 50.7882 N -1.1307 E | 0.67 | 0.67 | -2.67 | 1.82 | -5.6 | toléré |
| BSOL-BOYLAT-0111 (OSM node/9162230717) | Bridge | 50.8327 N -0.9843 E | -1.18 | -1.18 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYCAR-0017 (OSM node/9161135512) | 101 | 50.8119 N -1.1092 E | -2.68 | -2.68 | -2.73 | 1.83 | -5.6 | toléré |
| BSOL-BOYSPP-0001 (OSM node/12592749181) | — | 50.8186 N -1.0205 E | -1.74 | -1.74 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0037 (OSM node/3800904675) | Jib | 50.8827 N -1.3843 E | -1.81 | -1.81 | -2.76 | 1.77 | -5.6 | toléré |
| BSOL-BOYSPP-0044 (OSM node/9010712291) | — | 50.8155 N -0.8165 E | 0.30 | 0.30 | -2.71 | 2.03 | -5.6 | toléré |
| BSOL-BOYSPP-0045 (OSM node/9010712292) | — | 50.8191 N -0.8181 E | -1.94 | -1.94 | -2.70 | 2.01 | -5.6 | toléré |
| BSOL-BOYSPP-0046 (OSM node/9010712293) | — | 50.8148 N -0.8208 E | -2.32 | -2.32 | -2.70 | 2.01 | -5.6 | toléré |
| BSOL-BOYSPP-0047 (OSM node/9010712294) | — | 50.8132 N -0.8186 E | -2.05 | -2.05 | -2.71 | 2.03 | -5.6 | toléré |
| BSOL-BOYSPP-0048 (OSM node/9010712295) | — | 50.8219 N -0.8179 E | -1.61 | -1.61 | -2.70 | 2.00 | -5.6 | toléré |
| BSOL-BOYSPP-0049 (OSM node/9010712301) | — | 50.8240 N -0.8140 E | -1.92 | -1.92 | -2.70 | 1.99 | -5.6 | toléré |
| BSOL-BOYSPP-0061 (OSM node/9156195002) | — | 50.7366 N -1.2129 E | -1.81 | -1.81 | -2.61 | 1.75 | -5.6 | toléré |
| BSOL-BOYSPP-0068 (OSM node/9157611305) | — | 50.8185 N -1.0206 E | -1.74 | -1.74 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0069 (OSM node/9157611306) | — | 50.8200 N -1.0033 E | -2.31 | -2.31 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0070 (OSM node/9157611307) | — | 50.8158 N -1.0066 E | -2.26 | -2.26 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0072 (OSM node/9157611309) | — | 50.8034 N -1.0208 E | -1.31 | -1.31 | -2.72 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0073 (OSM node/9157611310) | — | 50.8122 N -1.0014 E | -2.46 | -2.46 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0074 (OSM node/9157611313) | — | 50.8216 N -0.9949 E | -2.35 | -2.35 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0078 (OSM node/9157660363) | — | 50.8355 N -0.9418 E | -1.79 | -1.79 | -2.70 | 1.98 | -5.6 | toléré |
| BSOL-BOYSPP-0079 (OSM node/9157660370) | — | 50.8308 N -0.9858 E | -0.92 | -0.92 | -2.74 | 1.94 | -5.6 | toléré |
| BSOL-BOYSPP-0082 (OSM node/9161162723) | — | 50.8046 N -1.1250 E | -0.00 | -0.00 | -2.71 | 1.82 | -5.6 | toléré |
| BSOL-BOYSPP-0092 (OSM node/9163396507) | — | 50.8290 N -0.8626 E | -2.24 | -2.24 | -2.70 | 1.99 | -5.6 | toléré |
| BSOL-BOYSPP-0093 (OSM node/9163396513) | — | 50.8114 N -0.8217 E | -2.14 | -2.14 | -2.70 | 2.02 | -5.6 | toléré |
## base_brighton : monde a15f105bb0f0 (D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est\build\monde)
| Flotteur | Nom | Position | Fond au NM (monde) | Fond au NM (MNT de base) | ZH | PM95 | DEPARE DRVAL1 | Verdict |
|---|---|---|---|---|---|---|---|---|
| BBRI-BOYLAT-0002 (OSM node/722554896) | — | 50.8108 N -0.1057 E | 0.86 | 0.86 | -3.44 | 2.98 | -6.6 | toléré |
| BBRI-BOYLAT-0003 (OSM node/8312843354) | — | 50.8102 N -0.1039 E | -1.29 | -1.29 | -3.44 | 2.98 | -6.6 | toléré |
| BBRI-BOYLAT-0008 (OSM node/8312843360) | — | 50.8103 N -0.1066 E | -2.14 | -2.14 | -3.44 | 2.98 | -6.6 | toléré |
| BBRI-BOYLAT-0009 (OSM node/8312843361) | — | 50.8104 N -0.1059 E | 0.03 | 0.03 | -3.44 | 2.98 | -6.6 | toléré |
| BBRI-BOYLAT-0012 (OSM node/8312843364) | — | 50.8106 N -0.1066 E | -0.53 | -0.53 | -3.44 | 2.98 | -6.6 | toléré |

## Fenêtres neuves, 01/12/2026 (douvres, brighton, solent, wight)
- **Référence AVANT** : f31e776bc272 (Pytheas\monde\manche, construit à a20a518).
- **Première chaîne** (3 fenêtres, MNT du Solent a4e30c8e) : arrêtée par décision (b) du général pendant base_fonds du Solent. Mes processus sont arrêtés, les maîtres partiels remis à la tête, rien n'est commité.
- **Fusion 61a3f5d** de 004e26f, sans conflit : chenal de Wootton Creek, mentions de base_wight. MNT wight 45f14af5 et solent 2481d5f5 copiés de manche_angl_ouest_171, aux empreintes des fiches.
- **Chaîne des 4 fenêtres** (8 h 38 – 10 h 49), un calcul à la fois. Deux passes aux mêmes octets, monde **e506a386db9a**, maîtres commités en **bad3805**.
- **Recette** (50 min) : « Recette NON CONFORME : 3 contrôle(s) en échec sur 539, 5 écart(s) ». **Arrêt** ; preuve non lancée.
  1. **Bouées en eau**, BWIG-BOYLAT-0020 (Wootton Creek) : fond à 1,75 m au NM, égal à la PM95. Les tuiles de la pyramide n'ont pas été refaites : elles portent encore l'ancien MNT de Wight et du Solent, et la recette lit le fond du monde dans ces tuiles.
  2. **Fonds du monde** : les tuiles 11/1017/688 (7 mailles, jusqu'à 1,64 m), 9/254/172 (2 mailles) et fonds_25 de 9/254/172 (11 mailles) sont hors de la règle face aux MNT neufs de Wight et du Solent. Même cause : `grilles` et `monde` sont à relancer sur ces tuiles.
  3. **Concordance**, BSOL-LITFLT-0001 Calshot Spit (OSM node/672436720) : un LITFLT sans modèle de la banque (modèle None). La banque n'a pas de modèle LITFLT.
- Les 34 flotteurs sur estran du Solent et les 5 de Brighton ne sont pas en échec : ils sont tolérés.

## 2026-12-01 — Recette e506a386db9a : cause des écarts « bouées en eau » et « fonds du monde » (lecture seule)

**Cause prouvée** : les tuiles de la pyramide (`build/monde/tuiles`, toutes du 29/11 à 16 h 32) n'ont pas été refaites après le chenal de Wootton Creek. Elles portent le MNT de base_wight d'avant le chenal (empreinte 0224619719df4329…, celui de `fusion_seine` et `manche_angl_ouest_253_171`) ; le MNT en vigueur du chantier (45f14af54ad26105…, 01/12 à 09 h 49) en diffère sur 11 mailles de 25 m, et la recette recalcule l'attendu depuis lui. Aux 4 mailles relues, la tuile égale l'ancien MNT au bit près.

MNT lus : base_wight du chantier 45f14af54ad26105cc682c391c49f76bed9d4032402593722b84e6bbb447a764 (fiche concordante) ; base_solent du chantier 2481d5f5ce7c0a8b…, base_solent neuf d29bd00e35afc57a… (lu dans `chantiers\manche_angl_ouest_171\maitres\base_solent`, commit 348701e). Le neuf diffère de 2481d5f5 sur 758 mailles, toutes à y 626100–627950 (tuile 9/254/171), donc sans effet sur les trois écarts : mêmes résultats avec l'un ou l'autre.

Attendu recalculé par la règle de la recette (fenêtres de la base à leur contour, puis fonds_25 tel quel, moyenne des mailles de 25 m au 11 et au 9), seulement sur ces tuiles :
- 9/254/172 fonds_25 : 11 mailles ; ancien (tuile) de −1,392 à +1,751 m NM, attendu −1,608 m NM partout ; écart jusqu'à 3,359 m (retrouvé) ; levé une fois la tuile refaite.
- 9/254/172 altitude (200 m) : 2 mailles ; (508300 ; 609500) tuile 0,189, attendu 0,133 ; (508300 ; 609700) tuile 4,437, attendu 4,195 ; écart max 0,242 m (retrouvé) ; levé.
- 11/1017/688 altitude (50 m) : 7 mailles ; tuile −0,574, −1,009, −1,580, 1,708, 1,505, 0,104, −1,272 ; attendu −0,978, −1,445, −1,634, 0,071, 0,072, −0,612, −1,363 ; écart max 1,636 m (retrouvé) ; levé.
- BWIG-BOYLAT-0020 (508212,4 ; 609617,2) : maille fonds_25 de 25 m (508212,5 ; 609612,5), ancienne 1,7508 m NM (= PM95 du lieu 1,7508 : plan d'eau posé à la PM95 de l'ancien MNT) ; MNT neuf −1,6078 m NM (ZH du lieu −2,6078 : chenal à ZH + 1,0 m). Fond sous la PM95 de 3,36 m : la règle n'échoue plus ; le fond découvre de 1,0 m au-dessus du ZH, donc la bouée passe en « tolérée sur un estran » (classe à part, sans échec) si elle reste dans une DEPARE de DRVAL1 < 0 de la cellule (comme dans le rapport actuel, cellule faite après le MNT).

**Non vérifié** : la recette n'a pas été relancée (consigne) ; le calcul reproduit la règle de la recette sur les seules tuiles en cause, sans la toile ni les maîtres fins (hors de ces mailles) ; la cellule S-57 et les dérivés n'ont pas été relus ; LITFLT sans modèle non examiné. À faire : refaire grilles et tuiles du monde depuis les MNT en vigueur, puis la recette.
