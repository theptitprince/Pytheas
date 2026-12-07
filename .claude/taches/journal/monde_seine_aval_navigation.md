<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_navigation (agent monde_s57) -->
# Seine aval, étape 6 (navigation) : proposable au gel 3 (agent monde_s57, 27/11/2026)
Copie `chantiers\seine_aval` (0460b91), rien commité. Modifiés : `config/zones/seine_aval.toml` (`[navigation]`, 3 vues `navigation_*` à `[vues_3d]`), `maitres/seine_aval/maitre.gpkg`, `build/` (`ortho.vrt` par `projet_qgis.py`). Journaux `build/journaux/seine_aval/n4`, `n6p*`, `n7p*`, `n8`, `n10`. Scripts : scratchpad `seine_aval_navigation\`.
**Outil** : `navigation.py` **inchangé**, donc pas de preuve aux autres zones. Lancé avec `--repere 34749b3` : le gel 2 n'a pas de repère.
**Entré dans le contour** :
- 5 BOYLAT (R1, R3, R7, R9, Quillebeuf), 16 BCNLAT, 1 BCNSPP (« Bac, 800m »), 5 TOPMAR, 23 LIGHTS (3 à secteur) ;
- 36 MORFAC : 28 ducs du SHOM, 1 coffre CATMOR 7, 7 relevés ;
- 1 WRECKS : PIVOC, découvrant 3,32 m ; la carte porte « (3̲3) », d'accord avec le SHOM (−3,3).
- 2 BERTHS, 1 PONTON. Aucun alignement, aucune obstruction, aucun réflecteur radar.
- Hors du contour : rien d'admis (`hors_patch` vide).
- Non lus par l'outil, sans objet : le feu aérien du pylône de Radicatel (classe `pylons`, FR000010179200003), 3 SISTAW (pour l'étape 7), 2 PILPNT.
**Ducs relevés** :
- 5 sur la BD ORTHO à 20 cm, dévers de 1,9 m vers le Nord, mesuré sur FR000021798100003 et FR000021797600003 (tête contre pied et maximum du MNS) :
  - S06, passerelle aval : RPJ-MORFAC-0030, 0031, 0032 ;
  - S07, au bout de deux passerelles : 0033, 0034.
- 2 à PJ 40, aux nœuds OSM 11608238401 et 11608193049, têtes vues sur la BD ORTHO : 0035 et 0036.
- Liens : reliés à une passerelle, 0004, 0008, 0030, 0033 et 0034 ; à 7 à 14 m d'un appontement, 0020, 0021, 0023, 0024 et 0025 ; les autres sont isolés.
- Cotes : 11 au MNS ; `[navigation.cotes]` 7,68 m pour 0012 et 0020 (le MNS n'y voyait que l'eau : 3,68 et 3,81) ; 7,35 m pour 0030 ; 22 sans cote.
**Postes** : PJ2M (node/13743772452) et PJ 40 (milieu de la face au chenal de way/1248868066).
**Pontons** : aucun ponton flottant ni « pontoon » dans OSM (extrait Geofabrik relu). Le ponton du feu de S09 est relevé (38,8 m).
**Feux** (SHOM / Pub 114 / carte 7419). La Pub 114 n'a aucun feu en amont de Honfleur (8620, puis 8628), d'où `pub114 = []`.
- Lus sur la carte, conformes au SHOM : Radicatel Q.R, Saint-Jean de Folleville Oc.R.4s, Lillebonne Q.R, Bac F.Vi, Quillebeuf Q.G, Saint-Léonard Aval Q.G, F.R.7m (BCNLAT-0013).
- Carte muette : les 5 bouées (« G » seul) et les 13 autres feux fixes.
- Aucune portée sur la carte, aucun secteur lisible. **Aucun désaccord.**
**Feux absents du SHOM** : aucun, ni dans OSM ni sur la carte. **OpenSeaMap** : 7 ducs appariés (0 à 1,8 m), aucun désaccord.
**Hors du contour, non admis** :
- balises Tancarville, Saint-Léonard Amont, FR000005503900001, FR000003918700001, FR000003868000001, FR000005505900001 ;
- 2 balises et 1 bouée cardinales, bouée Tancarville, spéciale de l'écluse, pieu à feu FR000010173600003, 2 pylônes à feu ;
- amers FR000012470700001 et FR100012472600001.
**Contrôles du gel 3** (`n4_navigation.log`, code 0, 17 `ok`) :
- 6 bouées et pontons en eau ;
- 3 balises sans support, admises par la fiche : feu du ponton de S09, feu des pieux de la cale, « Bac, 800m » ;
- 39 objets portés à moins de 20 m ; 28 esclaves sur leur support ;
- eau sous le ZH : R1 5,14, R3 5,86, R7 5,89, R9 3,02, Quillebeuf 6,12, coffre 4,40 m ; fond sous l'épave 2,36 m ;
- 0 feu incomplet ; aucun attribut obligatoire absent dans les deux cellules ; carte jamais plus profonde que le MNT.
- Carte recalée, à l'œil : balises et bouées sur leur symbole au pixel près (5 m) ; ducs de S07 et de S10 à S14 sur les traits de la carte ; PJ 40 sans symbole. Mesure automatique : médiane 7,7 m, indicative au 1:60 000.
- Vues dans `build/apercus/seine_aval/navigation/` : `marques_sur_carte.png`, `carte_*.png`.
- Relevé de la carte et dérivés : sorties identiques au gel 2. L'isobathe 0 reste au-dessus du seuil (médiane 1,2 m, 95 % sous 6,5 m, maximum 13,0 m), comme au gel 2.
**Empreintes, deux passes identiques** : maître `d5c5d684…`, MNT `bdc77e5c…` inchangé, XX5RADPJ `462aabb5…`, XX4RPAPP `93dfe403…`, CATALOG `1c2dcab1…`.
**3D** :
- `grilles` sur la liste de 43 tuiles de l'étape 5 (35 écrites, 8 refusées) ; non relancé après l'ajout des 2 ducs de PJ 40, le MNT n'ayant pas changé.
- `monde --tuile` sur les 28 tuiles de `tuiles_du_contour`, puis `monde --controle`, code 0 : deux passes aux mêmes SHA-256 sur 259 fichiers ; 105 `id_monde` construits (68 de l'étape 5, 36 ducs, 1 ponton) ; index, terrain, 458 bords, placements et bâti passent.
- **Il ne s'arrête plus sur Honfleur.**
- Manifeste non refait. `grilles --controle` non relancé.
**Gels 1 et 2** : squelette et fonds inchangés face à 34749b3, MNT aux mêmes octets, **aucune maille touchée**.
**Vues 3D** (`build/apercus/seine_aval/navigation/navigation_{s09_ponton,s07_ducs,s14}.png`, regardées ; cylindres de rendu pour les marques) :
- S09 : le ponton flotte au pied du quai avec sa passerelle ; le feu est au bout Nord-Ouest ; les pieux de guidage manquent.
- S07 : la file des pieux devant le perré, d'aplomb ; les passerelles sont peu visibles.
- S14 : 7 pieux contre l'enrochement.
**Faux ou douteux** :
- **S14** : la BD ORTHO ne montre aucun des 7 ducs du SHOM, alors qu'elle montre clairement ceux de S10–S11 ; la carte les dessine. Ils sont gardés et construits à une cote estimée ; 2 sont sur la terre du maître.
- Le coffre sera rendu en pieu fixe (`generer.tetes_ducs`).
- « Bac, 800m » est sur une crête que le gel 1 met en eau : le trait naturel est-il juste ?
- Ni modèle 3D de l'épave, ni `obstacles.json` (pas de `donnees_moteur`).
- Pieux vus sur la BD ORTHO, non entrés :
  - 4 pieux de guidage du ponton : 635 080 / 470 594, 635 089 / 470 583, 635 092 / 470 577, 635 101 / 470 566 ;
  - 3 sous la cale de la rive gauche : 635 134 / 470 515, 635 144 / 470 514, 635 155 / 470 516 ;
  - une file de 5 environ à la cale de la rive droite, de 635 340 / 470 860 à 635 375 / 470 795 (±3 m).
- Ouvrages non entrés : la barge amarrée de S08 (sa passerelle est RPJ-SLCONS-0113) ; l'appontement des bateaux de S14 (SLCONS du squelette).
- Les vues ne montrent pas PJ 40. OpenCPN et QGIS non ouverts ; secteurs non vus en 3D.
**À trancher par ETDEL** :
- les 24 propositions `ecart` : VALNMR 2 M pour les bouées, 4 M pour les feux fixes, 6 M pour Quillebeuf ; HEIGHT de 3 feux F.R ; BCNSHP 5 ×2 et 1 ×3 ;
- les 3 balises sans support ;
- `pm_carte` 3,08 (PMVE de Honfleur sur le zéro de la carte, `ESTIME`) ;
- les ducs de S14, le coffre, les pieux non entrés ;
- les noms des postes, ceux d'OSM (« PJ2M - poste 2 amont », « Poste PJ 40 ») ou « PJ2M » et « PJ 40 » ;
- le feu aérien, les SISTAW et les PILPNT.
**Pour `docs/30_monde.md`** :
- dévers de la BD ORTHO sur la Seine aval : 1,9 m ;
- une cote MNS entre PM95 et PM95 + 1 m est de l'eau : elle se corrige par `[navigation.cotes]` ;
- la Pub 114 est muette en amont de Honfleur ;
- les ducs d'OSM (`seamark:pile`) absents du SHOM ;
- les classes non lues : `pylons` à feu, `pilpnt`, `sistaw` ; CATMOR 7 rendu en pieu.
## Références
Utilisés : tâche `monde_seine_aval_navigation.md`, `monde_voies_regles.md`, journaux `monde_seine_navigation`, `monde_antifer_navigation`, `monde_seine_aval_{fiche_sources,carte,squelette,gel2,maquette}` ; `docs/30_monde.md` § 7.4.1, 7.4.2, 7.6.3, 7.6.5, 7.8.1, 7.8.5 ; outils `navigation`, `exporteur`, `generer`, `monde` ; SHOM Balisage, Épaves, RAM 2025 ; carte 7419 recalée ; NGA Pub 114 ; IGN BD ORTHO 20 cm, LiDAR HD MNS ; OSM (02/11/2026). Utiles : SHOM, Livre des feux ; OHI S-57 App. B.1 ; HAROPA, postes de Port-Jérôme.

## Reprise : noms des postes, texte pour `docs/30_monde.md` (27/11/2026, sur 12b270a)
**Noms des postes.** La fiche porte maintenant `objnam = "PJ2M"` et `"PJ 40"`, sur les appontements RPJ-SLCONS-0115 et 0125 comme dans la table `postes`. Les postes gardent `id_monde` RPJ-BERTHS-0001 et 0002 ; le libellé d'OSM reste en commentaire et dans la source.

**Rejoué, deux passes identiques** : `squelette` (sans `--ecraser`, qui récrit les ouvrages de la fiche), `navigation --ecraser`, puis `fonds`, `derives`, `exporteur`, `apercu` et `releve_carte --cellule`.

| Fichier | Empreinte |
|---|---|
| maître | `85fbfde6…` |
| XX5RADPJ | `079ca01a…` |
| XX4RPAPP | `c69c38aa…` |
| CATALOG | `b8ad3c65…` |
| MNT, dérivés | inchangés |

**Gels.** Gel 1 : 2 écarts admis par `[gels.admis]`, les OBJNAM de RPJ-SLCONS-0115 et 0125. Gel 2 : inchangé, aucune maille touchée. 3D non rejouée : aucun OBJNAM n'est lu par `monde.py`, `generer.py` ni `grilles.py`.

**Texte pour `docs/30_monde.md`** :
- **§ 7.6.5**, après « ramenée du dévers de la tête (2 m pour une tête à 8 m…) » : « Sur la Seine aval (BD ORTHO à 20 cm de 2026), le dévers est de 1,9 m vers le Nord. Il se mesure, sur un duc-d'Albe du SHOM, de la tête au pied visible et au sommet du MNS LiDAR HD. »
- **§ 7.6.5**, à la clé `ducs`/`cotes` de `[navigation]` : « Un sommet du MNS LiDAR HD entre la PM du coefficient 95 et un mètre au-dessus est l'eau à l'heure du vol, pas une tête de duc-d'Albe. La cote se donne alors par `[navigation.cotes]` (duc du SHOM) ou `cote` (relevé), `# ESTIME`, celle du duc-d'Albe coté le plus proche. »
- **§ 7.4.2**, à la Pub 114 : « La Pub 114 ne liste aucun feu de la Seine en amont de Honfleur (n° 8620, puis 8628 au cap de la Hève). Les feux s'y contrôlent sur la carte 7419 seule. »
- **§ 7.6.5**, Règles de l'étape 6 : « `navigation` ne lit ni les feux d'obstacle aérien des pylônes (classe `pylons`), ni les signaux de marée (`sistaw`, étape 7), ni les pieux (`pilpnt`). Ils sont listés au compte rendu, sans objet au maître. Un coffre d'amarrage du SHOM (MORFAC, `CATMOR` 7) entre en MORFAC_P, et la 3D le construit en pieu fixe à la cote du duc-d'Albe le plus proche (`generer.tetes_ducs`, § 7.8.4) : écart connu. »
