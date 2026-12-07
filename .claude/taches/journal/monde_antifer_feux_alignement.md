<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_feux_alignement (agent monde_s57) -->
# Antifer, feux de l'alignement (ANT-LIGHTS-0029 et -0030) : élévation aux sources, foyer estimé, correction préparée (agent monde_s57, 23/11/2026)

Lecture seule : rien écrit dans `maitres/`, `config/`, `outils/`, `build/` ; aucun commit, aucun téléchargement. Travail : scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\feux\` ; vues de la carte : `D:\CLAUDE_CODE\_SIMU\captures\monde_antifer\feux_alignement\` (`carte_avant_z14.png`, `carte_arriere_z14.png`, `carte_arriere_legende_z14.png`, `_z13`). Cotes en m au-dessus du NM ; ZH du monde −4,56, ZH réel −4,87, PM95 du monde 3,24, PMVE réelle 3,23 (fiche `[niveaux]`).

## 1. Ce que disent les sources

Pas de Livre des feux au registre (`sources/registre.csv` : Pub 113, 114, 131, 191 de la NGA, rien du SHOM en livre des feux). La carte recalée de la fiche (`carte.tif`, y ≥ 488 800) ne couvre pas les feux (y = 488 411 et 488 668) : lecture faite sur le MBTiles de la collection d'ETDEL (`03-LaHeve-StValery-SHOM`, niveau 14, 6,2 m par pixel, le plus fin qui existe à cet endroit ; aucune dalle aux niveaux 15 à 17 là).

**Feu postérieur, ANT-LIGHTS-0029 (SHOM FR000003800600001), support ANT-BCNSPP-0006, sommet de la tour : 128,61 m (modèle posé ; MNS LiDAR HD 128,58 m)**

| Source | Valeur lue | Repère | Cote NM à Antifer | Écart au sommet (128,61) | Compatible ? |
|---|---|---|---|---|---|
| Carte du SHOM d'ETDEL (niveau 14) | « Dir Oc.4s135m26M » | repère des hauteurs de la carte (non lisible sur l'image ; la fiche prend la PMVE réelle, question 18) | PMVE 3,24 : 138,23 | +9,62 | non |
| SHOM Balisage (`lights.height`) | 135,0 m (maître : 134,99 = −0,01) | non dit : la spécification (`spec_balisage_maritime.pdf`, juin 2025) ne décrit aucun champ ni repère de hauteur ; la fiche prend la PMVE réelle | PMVE : 138,23 ; ZH du monde : 130,43 ; ZH réel : 130,13 | +9,62 ; +1,82 ; +1,52 | non, quelle que soit la lecture |
| NGA Pub 114 n° 8727.1 | 443 ft / 135 m (structure 48 ft) | « charted height datum » (colonne 5) | idem | idem | non |
| Livre des feux | absent du registre | | | | |

**Feu antérieur, ANT-LIGHTS-0030 (SHOM FR000019385400003), support ANT-BCNSPP-0008, sommet de la tour : 110,32 m (modèle posé ; MNS 110,44 m)**

| Source | Valeur lue | Repère | Cote NM à Antifer | Écart au sommet (110,32) | Compatible ? |
|---|---|---|---|---|---|
| Carte du SHOM d'ETDEL (niveau 14) | « Dir Oc.4s113m26M » | idem | PMVE : 116,23 | +5,91 | non |
| SHOM Balisage (`lights.height`) | 113,0 m (maître : 112,99) | idem | PMVE : 116,23 ; ZH du monde : 108,43 ; ZH réel : 108,13 | +5,91 ; −1,89 ; −2,19 | non en PMVE ; oui en ZH (foyer sous le sommet) |
| NGA Pub 114 n° 8727 | 371 ft / 113 m (structure 28 ft) | « charted height datum » | idem | idem | idem |
| Livre des feux | absent du registre | | | | |

Les trois sources sont une seule valeur (135 et 113 m), reprise de l'une à l'autre : la carte et la Pub 114 confirment le SHOM, elles ne le recoupent pas. Pas de « 135m » indépendant : la carte porte bien « 135m » et « 113m », portée 26 M. Aucune lecture ne met le foyer postérieur sous son sommet : même au ZH réel il reste 1,5 m au-dessus. La lecture ZH ne suffit donc pas, et la valeur publiée ne peut pas servir seule (consigne : la mesure prime).

Indice, sans valeur de preuve : le SHOM écrit 138 m pour la flèche de l'église de Saint-Jouin (« Sp(138) » sur la carte, ANT-LNDMRK-0002), que le MNS voit à 132,42 m NM ; en ZH réel 138 − 4,87 = 133,13, en PMVE 141,2. Les hauteurs du SHOM de cette région se lisent plutôt au ZH, comme au Havre (question 18). Ce n'est pas vrai du phare d'Antifer (148 m au SHOM pour un sommet mesuré à 135,40).

## 2. Valeur retenue et méthode (`# ESTIME`)

Foyer sous le sommet, au milieu de la lanterne du modèle. Hauteur de la lanterne lue sur le modèle (`banque/remarquables/feu_alignement_antifer_{arriere,avant}.glb` ; pas de `.json` : la fiche est l'entrée de `banque/catalogue.json`, `noeuds` vides donc pas de nœud « feu ») : le matériau `vitre_lampe_balise` occupe y = 13,5 à 14,5 m au postérieur et 7,5 à 8,5 m à l'antérieur, soit 1,0 m de haut, au-dessus du garde-corps (jusqu'à 14,4 et 8,4) ; le centre est donc à 0,5 m sous le sommet. Pied posé du modèle (`build/monde/tuiles/index.json`, `cote`) : 114,115 et 101,820 m NM.

| | Postérieur ANT-LIGHTS-0029 | Antérieur ANT-LIGHTS-0030 |
|---|---|---|
| Pied posé | 114,115 | 101,820 |
| Sommet du modèle posé / MNS LiDAR HD | 128,615 / 128,58 | 110,320 / 110,44 |
| Foyer retenu (pied + centre de la vitre : 14,0 / 8,0) | **128,12 m NM** | **109,82 m NM** |
| `HEIGHT` de la cellule (foyer − PM95 3,24) | **124,88** | **106,58** |
| Sous le sommet du modèle / du MNS | 0,50 / 0,46 | 0,50 / 0,62 |
| Maintenant (HEIGHT du SHOM − 0,01 + 3,24) | 138,23 | 116,23 |
| Changement | −10,11 m | −6,41 m |

Mesures LiDAR HD de contrôle (`terre.mesurer`, fenêtres à 0,5 m `antifer_alignement_{ar,av}`, rayon 2 à 8 m, tous égaux) : sommet 128,58 et 110,44 ; sol (médiane du MNT, couronne 3-12 m) 114,20 et 101,98 ; structure 14,38 et 8,46 contre VERLEN 14,5 et 8,5 (SHOM, Pub 114 : 48 et 28 ft). Les 128,4 et 110,3 de la tâche et de la question 63 sont à 0,2 m de ces mesures et du sommet posé ; le foyer est sous les deux.

## 3. Alignement

- Foyers aux positions du SHOM, inchangées : antérieur 607 262,98 / 488 667,66, postérieur 607 611,50 / 488 410,95 (49,638557° N 0,151932° E ; 49,636186° N 0,156687° E) ; les positions lues dans `balisage.gpkg` du SHOM, converties en Lambert Manche, sont aux mêmes mètres à 3 mm près. La correction ne touche que `HEIGHT`.
- Relèvement du feu antérieur au feu postérieur : 126,374° en grille + convergence 1,134° = **127,508° vrai** (géodésique WGS84 : 127,508°, par `pyproj.Geod`), à 432,86 m (Pub 114 : 430 m). Alignement de la carte et de la fiche : 127,5° ; écart 0,008°. Le relèvement est horizontal : indépendant des hauteurs.
- Sens vertical : le postérieur est plus haut que l'antérieur, de 18,30 m (128,12 − 109,82), contre 22,0 m aux sources et à la cellule actuelle (138,23 − 116,23) ; angle de site de l'un au-dessus de l'autre vu de l'antérieur : 2,4°. Bon signe pour un alignement, la différence diminue de 3,7 m.

## 4. Correction préparée, non faite

**Où.** `outils/monde_s57/navigation.py` lit la hauteur d'un feu dans `du_shom()` (l. 328-329) : `HEIGHT` du SHOM + (`[navigation].pm_carte` − `[niveaux].pm95`) = 3,23 − 3,24 ; aucune clé de fiche ne la remplace aujourd'hui pour ces deux feux. Deux voies sont déjà dans l'outil :
- **retenue :** `[navigation.propositions."ANT-LIGHTS-0029"]` et `."ANT-LIGHTS-0030"` (l. 492-498 : attributs écrits après coup, `ecart` vrai, `ecart_motif`), même voie que `LHV-LIGHTS-0032` au Havre et que les propositions déjà présentes dans la fiche d'Antifer (l. 1236 s.) : `HEIGHT = 124.88` et `106.58`, motif « ESTIME » citant ce journal (sommet posé du modèle moins 0,5 m, centre de la vitre de lampe) ;
- possible : `[navigation.sommets."FR000003800600001"]` et `."FR000019385400003"` (l. 330-333 : `cote` en m NM, `source` ajoutée à SORIND), clé = identifiant SHOM du feu, à `cote = 128.12` et `109.82`. Ces clés sont faites pour des amers (« sommet ») : non essayée sur un feu, `m['inspireid']` du feu devrait suffire.

**À mettre à jour dans la fiche en même temps** (commentaire et cible de vue) : `navigation_alignement` (l. 1099, cible à 116,2 m → 109,8) et son commentaire (l. 1095-1097, « foyer 112,99 + 3,24 = 116,2 m NM »). Aucune autre occurrence des hauteurs dans `config/` et `outils/`.

**Ordre de rejeu** (depuis `chantiers\antifer`, `PYTHONPATH=.`) : `navigation antifer --ecraser` (réécrit toutes les tables de navigation, ids gardés, MNT actuel obligatoire : la limite du gel 3 sur `ANT-OBSTRN-0002`) ; `terre antifer --ecraser` (nécessaire : la navigation réécrit les BCNSPP sans leur modèle et leur cap, que `terre` repose : `feu_alignement_antifer_*`) ; `fonds` ; `derives` ; `exporteur` (deux passes, mêmes octets) ; `releve_carte --cellule` et `apercu` ; puis le monde (`generer`, `donnees_moteur`).

**Ce qui change :**
- maître : deux lignes de `LIGHTS_P` (`HEIGHT`, `ecart`, `ecart_motif`) ; son empreinte change (aujourd'hui `1dac17fb…` au gel 4) ; MNT, squelette, fonds, autres objets inchangés ;
- XX5ANTIF : `HEIGHT` des deux LIGHTS (les deux feux sont dans cette cellule, alignement relu au gel 3) ; son empreinte et celle de `CATALOG` changent ; XX4ANAPP (feux des ducs-d'Albe) et XX3 inchangées ;
- dérivés (`build/derives`) : à comparer par empreinte, rien de cartographique ne dépend de `HEIGHT` d'un feu ;
- `build/monde/balisage.json` : `cote_foyer` 138,23 → 128,12 et 116,23 → 109,82 (`donnees_moteur.py` l. 259 : `HEIGHT` + PM95) ; l'identifiant du monde (manifeste) change avec ; aucune tuile 3D (terrain, ouvrages, placements des deux tours) ne change ;
- recette : le contrôle « foyers sous le sommet du modèle qui les porte » (recette.py l. 1134-1142) passe pour les deux ; l'alignement reste à 127,51° (contrôle de `navigation`, ECART_ALIGNEMENT) ; aucune admission `FOYERS_ADMIS` à ajouter ;
- à reporter : `docs/30_monde.md` (question 63 à clore, gel 3 point 6 « sans correction » rouvert par décision de l'orchestrateur général, règle du § 7.6.5 sur les feux de tour BCNSPP) ; la copie `geo_monde` ; l'entrée d'Antifer dans le monde `manche` de la pyramide, où `balisage.json` se refait.

**Limites.** Le foyer est une estimation (centre de la lanterne du modèle d'ETDEL, 1 m de haut), pas la hauteur réelle du plan focal, que seule la valeur du SHOM donne et qui ne tient pas sur la tour. Le sommet LiDAR est à 0,2 m près (MNS à 1 m, 0,5 m en fenêtre). Je n'ai pas lancé la chaîne : les empreintes futures sont attendues, non mesurées. La carte du SHOM n'a été lue qu'au niveau 14 (6 m par pixel).

## Références
Documents utilisés : la tâche `monde_antifer_feux_alignement.md` ; journaux `monde_antifer_recette_ecarts.md`, `monde_antifer_gel3.md`, `monde_antifer_navigation.md`, `monde_antifer_terre.md` ; `docs/30_monde.md` (§ 7.3.4, 7.4, 7.6.5, 7.8.1, l. 315, questions 18 et 63) ; `config/zones/antifer.toml` ; `outils/monde_s57/navigation.py`, `outils/monde_3d/donnees_moteur.py`, `outils/monde_recette/recette.py` ; `banque/catalogue.json` et les deux `.glb` ; `maitres/antifer/maitre.gpkg` ; `build/monde/balisage.json`, `build/monde/tuiles/index.json`, `build/rapports/antifer_amers.md` ; SHOM Balisage maritime du 17/06/2026 (`balisage.gpkg`) ; carte du SHOM de la collection d'ETDEL (`03-LaHeve-StValery-SHOM.mbtiles`) ; NGA Pub 114 n° 8727 et 8727.1 ; IGN LiDAR HD (fenêtres `antifer_alignement_*`).
Documents utiles : SHOM, Références Altimétriques Maritimes 2025 (Le Havre-Antifer) ; SHOM, Livre des feux (non au registre) ; OHI S-57 éd. 3.1 (LIGHTS, HEIGHT) ; NGA Pub 191.
