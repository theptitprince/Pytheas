<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_gel3_feux (agent monde_s57) -->
# Antifer, gel 3 rouvert pour les feux de l'alignement (ANT-LIGHTS-0029 et -0030) : fiche, maître, cellules, gels, recette, vue (agent monde_s57, 23/11/2026)

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer`, branche `chantier/antifer`, tête `010b77c`. Aucun commit, aucun repère. Scripts et journaux de sortie : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\gel3\` (`nav.log`, `terre.log`, `fonds.log`, `derives.log`, `exp1.log`, `exp2.log`, `releve.log`, `apercu.log`, `foyers_orig.py`, `foyers.py`, `foyers_apres.log`, `lidar.py`, `lidar.json`, `vues.py`, `cmp.py`, `cell.py`, `gp.py`, `avant\` : maître, MNT, cellules et dérivés d'avant). Cotes en m au-dessus du NM ; PM95 3,24 m.

## 1. Diff de la fiche `config/zones/antifer.toml` (+20 −3, hors fins de ligne)

- `[navigation.propositions."ANT-LIGHTS-0029"]` : `HEIGHT = 124.88`, motif : valeur publiée 135 m (SHOM, carte et Balisage maritime ; NGA Pub 114 n° 8727.1) au-dessus du sommet de la tour (128,61 m NM au modèle posé, 128,58 au MNS du LiDAR HD, qui prime) ; `ESTIME` : foyer au centre de la vitre de lampe du modèle, 0,5 m sous son sommet, soit 128,12 m NM, `HEIGHT` = foyer − PM95 ; écart 10,1 m ; portée géographique à l'œil de 15 m 32,2 M à 31,3 M, au-dessus des 26 M nominaux, donc portée visible inchangée.
- `[navigation.propositions."ANT-LIGHTS-0030"]` : `HEIGHT = 106.58`, même motif (publié 113 m, Pub 114 n° 8727 ; sommet 110,32 modèle, 110,44 MNS ; foyer 109,82 m NM ; écart 6,4 m ; 30,2 M à 29,5 M).
- Cible de vue `navigation_alignement` : cote d'arrivée 116.2 → 109.8 ; son commentaire : foyer « 106,58 + 3,24 = 109,8 m NM, ESTIME ».
- **Ajout non prévu par la tâche (choix, voir § 3)** : sept clés dans `[gels.admis]` (`"ANT-LIGHTS-0029 | HEIGHT"`, `| ecart`, `| ecart_motif`, idem 0030, et `"ANT-OBSTRN-0002 | VALSOU"`), plus la fin du commentaire de la table (« Aucun. » ôté). C'est la voie que l'outil prévoit pour un écart au gel fait sur ordre ; sans elle `terre` refuse.

## 2. Outil changé : `outils/monde_s57/navigation.py` (+4 −1, fonction `apparies`)

Le rejeu `navigation --ecraser` avec l'outil de `chantier/3D` ne rendait pas le maître du gel 3 : l'appariement SHOM ↔ OpenSeaMap, étendu aux abords du contour depuis le gel 3 (correctif du Havre, `LHV-RADRFL-0002`), appariait aussi les aides admises hors du patch. Effets sur Antifer : un 7e réflecteur radar `ANT-RADRFL-0007` (nœud OSM 671277998, A21, hors du contour) que le contrôle du maître refuse (« géométries valides, dans l'emprise », échec de `navigation`), et `VALNMR` 4 et deux mentions d'OSM dans `SORIND` du feu `ANT-LIGHTS-0007` (A21). Correction : `gardes` ne compte que les marques dans le contour (comme avant le correctif pour ces aides). Contrôlé : `dessiner` avant/après sur `le_havre` et `port_2000` rend 0 écart (les deux fiches rejouées en lecture seule, sans écriture) ; sur Antifer, 4 écarts (ces deux objets). Le maître d'Antifer n'avait donc jamais été produit par cet outil, il l'était par celui du gel 3.

## 3. Rejeu et gels

Ordre : `navigation antifer --ecraser`, `terre antifer --ecraser`, `fonds antifer`, `derives --zone antifer`, `exporteur --zone antifer` ×2, `releve_carte antifer --cellule`, `apercu --zone antifer`. Tous à code 0 (chaîne rejouée en entier une seconde fois après l'ajout de l'effet marin au motif : mêmes cellules aux mêmes octets).

**Empreintes (16 premiers hex de SHA-256)**

| Fichier | Avant (gel 4, tête 010b77c) | Après |
|---|---|---|
| `maitres/antifer/maitre.gpkg` | fd7ce98349afdb44 | 82c7e41267e53b1e |
| `maitres/antifer/mnt_maitre.tif` | 260b224d73084699 | 260b224d73084699 |
| `XX5ANTIF.000` (229 252 o) | ec4b3cf5d9762b65 | fa44c7f9e33017f4 |
| `XX4ANAPP.000` (173 864 o) | ae8d8b6b567fc56c | 2b77feb6a983e78f |
| `CATALOG.031` | cd86ed24f9a8a8d3 | f72562b7ccae7f1d |
| `XX3*` (15 cellules) | | toutes aux mêmes octets |
| `build/derives/antifer/derives.gpkg` et `derives_u4.gpkg` | 9d04d9dc…, cd62ee76… | 656f8070…, 98e68dd1… ; contenu (3 couches chacun, géométries et attributs) égal ; seul l'horodatage GPKG diffère |
| `build/monde/balisage.json` | 9682e58c0738621a | non refait (voir § 5) |

Deux passes de l'exporteur : mêmes octets. **Correction du journal préparé : `XX4ANAPP` change aussi** (la cellule d'approche porte les 35 `LIGHTS`, dont les deux feux de l'alignement, `HEIGHT` 134,99 → 124,88 et 112,99 → 106,58) ; la lecture du journal `monde_antifer_feux_alignement.md` (« XX4ANAPP inchangée ») était fausse. Dans les deux cellules, la seule différence (comparaison objet par objet, `cell.py`) est `HEIGHT` de ces deux `LIGHTS`.

**Le maître seul change de deux lignes de `LIGHTS_P`** : `HEIGHT`, `ecart` (faux → vrai), `ecart_motif` (vide → motif) de `ANT-LIGHTS-0029` et `-0030`. Une 7e différence sans effet : `ANT-OBSTRN-0002.VALSOU` 16,23 → 16,2299995 (colonne écrite en 32 bits par `ecrire` ; même sonde, identique à l'export). Aucune autre table, aucun identifiant, aucun FIDN ne bouge (comparaison complète, `cmp.py`, 7 écarts au total).

**Gels 1 et 2 inchangés** (sorties réelles) :
- `navigation.py` : « squelette et fonds face à antifer-gel-2 (SLCONS_L, SLCONS_A, LNDARE_A, COALNE_L, DRGARE_A, plans_eau) : inchangés, hors les écarts admis listés ci-dessus » ;
- `fonds` : « squelette inchangé depuis antifer-gel-1, hors les écarts admis listés ci-dessus : objets, géométries, cotes et attributs de 5 couches (…), et identifiants » ;
- MNT maître aux mêmes octets qu'avant (`260b224d…`).

**Gel 3 : comment l'outil le juge.** `terre.py` compare la navigation au repère `antifer-gel-3` par `fonds.ecarts_au_gel`, champ par champ, et rend en échec tout écart qui n'est ni un amer de l'étape 7 ni la pose (modèle, cap) des tours, ni admis par `[gels.admis]`. Sans entrée, il listait et refusait ces écarts : `ANT-LIGHTS-0029 | HEIGHT | 134.99 → 124.88`, `| ecart | False → True`, `| ecart_motif | None → …`, idem 0030, et `ANT-OBSTRN-0002 | VALSOU | 16.23 → 16.229999542236328` (arrêt de `terre` sur « navigation inchangée depuis antifer-gel-3 »). Il sait donc admettre un écart, mais par champ et sur ordre de la fiche (`[gels.admis]`, clé `« id_monde | champ »`), pas par la seule existence d'une `[navigation.propositions]` ; ce qui lui manque : une admission par proposition (il faut ici sept clés pour deux valeurs), et une comparaison des flottants à leur précision de stockage (le `VALSOU` n'est un écart que par la largeur de la colonne). Choix : je n'ai pas touché l'outil sur ce point, j'ai posé les sept clés. Après : « ok : navigation inchangée depuis antifer-gel-3 (18 tables et identifiants), hors les amers de l'étape 7 et le modèle et le cap des amers porteurs de feu et des tours de feu que la fiche nomme » ; les écarts admis listés sont ceux du gel 4 (les 4 poses de tour, le phare, 4 amers entrés) plus les 7 clés ci-dessus.

**Terre inchangée depuis `antifer-gel-4`, hors ce qui découle des deux feux** : le maître reconstruit par `terre --ecraser` ne diffère de celui du gel 4 que par les lignes ci-dessus (modèles, caps, amers, bâti : identiques). Contrôles de `terre` tous « ok », dont « 1 feux portés par un amer, chacun sous son sommet : ANT-LIGHTS-0031 127.99 m sous ANT-LNDMRK-0001 132.16 m ».

Autres contrôles de `navigation` après rejeu : 17 « ok », dont « alignement ANT-NAVLNE-0001 par ses deux marques (ANT-BCNSPP-0006, ANT-BCNSPP-0008) : feu postérieur relevé du feu antérieur au 127.51° vrai, à 433 m, pour ORIENT 127.5° » ; `releve_carte --cellule` : « aucun estran de la cellule hors de l'estran du plan » ; `apercu` : 7 cadres de plan et aperçus de cellule écrits.

## 4. Recette sur la zone, sans assouplissement

`recette --zone antifer` lit `build/godot/` (ancien découpage, absent pour Antifer) ; `recette --monde` refait toute la pyramide. Jugé donc par la fonction `controler("antifer", …)` de `outils/monde_recette/recette.py` (celle que `--monde` appelle pour chaque maître) sur `build/monde` (lecture seule), avec `FOYERS_ADMIS` intact (aucune entrée pour `ANT-LIGHTS-*`) :
- **Avant** (monde actuel, foyers à 138,23 et 116,23) : « [ECHEC] Cotes … ANT-LIGHTS-0029 : foyer à 138.23 m, au-dessus de ANT-BCNSPP-0006 (128.61 m) ; ANT-LIGHTS-0030 : foyer à 116.23 m, au-dessus de ANT-BCNSPP-0008 (110.32 m) » (et « cote du foyer : 138.23 m pour 128.12 m attendus »).
- **Après** (copie de `build/monde` en dehors du dépôt, avec `cote_foyer` des deux feux recalculé comme `donnees_moteur.py` l. 259, HEIGHT du maître + PM95 ; le monde du dépôt n'est pas touché) : « [OK] Cotes : 42 dessus d'ouvrages, 1 marques posées comme un remarquable, 24 foyers, 13 nœuds « feu » des balises, 7 foyers sous le sommet du modèle qui les porte, … ; feu sous le plus haut de son support …, admis : aucun ; foyer au-dessus du sommet de son modèle, admis : aucun ». Les 7 foyers comptent les deux feux de l'alignement.
- Les trois autres échecs de ce jugement sont des constats sur un monde non refait : « Concordance maître ↔ balisage.json » et « Concordance maître ↔ cellule S-57 » (le `HEIGHT` 134,99 / 112,99 du monde actuel face aux 124,88 / 106,58 du maître : disparaissent au `generer` et `donnees_moteur` de l'orchestrateur), et « Fonds : profondeur de la carte ≤ profondeur du fond » (6 points d'isobathe plus profonds que le fond, jusqu'à 9,33 m en x = 607 215,5, y = 489 980,5, port de service ; **identique avant la correction**, donc sans rapport avec les feux ; les dérivés sont égaux d'avant en après ; à examiner par l'orchestrateur).

## 5. Preuve de la mesure LiDAR HD (ajout du 23/11/2026)

**Le LiDAR HD voit-il la structure entière ?** Oui, au critère de l'étape 7 (`ENTIER` = 0,9 de la structure de la source) ; la hauteur n'est donc pas « estimée » au sens de l'étape 7 pour le sommet. MNS à 0,5 m (fenêtres `antifer_alignement_ar` et `_av`, 100 × 100 mailles, sans maille vide ; sol : médiane du MNT dans la couronne 3-12 m), nm_ign69 = 0,46 :

| | Postérieur ANT-LIGHTS-0029 | Antérieur ANT-LIGHTS-0030 |
|---|---|---|
| Plus haute maille du MNS (rayon 8 m) | 129,04 IGN69 = **128,58 m NM** | 110,90 IGN69 = **110,44 m NM** |
| Sol (MNT) | 114,20 m NM | 101,98 m NM |
| Structure vue (sommet − sol) | 14,38 m | 8,46 m |
| Structure de la source (SHOM VERLEN, Pub 114 : 48 et 28 ft) | 14,5 m | 8,5 m |
| Part vue | **99,2 %** | **99,6 %** (seuil : 90 %) |
| Mailles de 0,25 m² à plus de 5 m du sol / à moins d'1 m du sommet | 131 / 15 | 24 / 14 |
| Écart de la plus haute maille à la position SHOM du feu | 0,42 m | 0,73 m |
| Sommet du modèle posé | 128,61 m (écart au MNS : +0,03) | 110,32 m (−0,12) |

Le profil de la vue montre un fût plat jusqu'au sommet, sans mât ni flèche au-dessus de la lanterne ; la structure publiée (48 et 28 ft) est celle que le LiDAR mesure à 1 à 2 % près : il n'y a pas de partie fine manquante qui porterait le foyer à 135 et 113 m. (Réserve : le MNS perd les objets fins ; la preuve est la concordance avec la hauteur de structure publiée, pas l'absence de tout mât.)

**Les deux bonnes tours.** Positions : les plus hautes mailles sont à 0,42 et 0,73 m des positions du SHOM des feux (convertie en Lambert Manche), à moins de 2 m (consigne de l'étape 7). Relèvement du pic antérieur au pic postérieur : 126,41° en grille + convergence 1,134° = **127,54° vrai**, à 433,14 m ; relèvement du maître 127,508° (écart 0,03°), alignement de la carte et de la Pub 114 : 127,5° (n° 8736/8727 : 430 m).

**Nuage de points, classe, date du vol.** Le nuage lui-même n'est pas sur disque (seules les fenêtres MNS et MNT le sont) et rien n'y lit un `.copc.laz` (ni `laspy` ni `lazrs`, pas installés ; je n'ai rien installé). Le nombre de points sur la tour et la classe du plus haut retour ne sont donc **pas** donnés. Donné, par les métadonnées de l'IGN (WFS `IGNF_LIDAR-HD_METADONNEE:metadata`, consulté ce jour, une seule dalle couvre les deux tours) : dalle `LHD_FXX_0494_6953`, mission `24LHDHC`, vol du **18/02/2025 au 28/04/2025**, capteur RIEGL VQ-780 II-S, classement `IGN_AUTO_V5` sans reprise manuelle (`NR`), 24 527 872 points dans la dalle, édition du 29/10/2025. (La date « 2026-11-07 » des fenêtres de l'index est celle de notre téléchargement.)

## 6. Journal des écarts (§ 7.11.4 : champs `ecart` et `ecart_motif` du maître)

Pour Antifer comme pour le Havre (`LHV-LIGHTS-0032` à `-0035`), le journal est ce filtre sur le maître (`ecart` vrai) ; la proposition de la fiche porte le motif, que `navigation --ecraser` écrit au maître. Aucun fichier de journal n'est tenu à part ; `build/recette/journal_ecarts.csv` est écrit par la recette du monde, non lancée ici. Entrées, `ecart` vrai au maître, lisibles avec le filtre `ecart = vrai` :

| Feu | Valeur publiée (3 sources concordantes, une même valeur) | Valeur de la cellule (`HEIGHT`, foyer NM) | Écart | Mesures | Méthode |
|---|---|---|---|---|---|
| ANT-LIGHTS-0029 postérieur | 135 m (carte SHOM « Dir Oc.4s135m26M » ; SHOM Balisage ; Pub 114 n° 8727.1, 443 ft) ; maître : 134,99 ; foyer 138,23 m NM | **124,88** ; 128,12 m NM | **−10,11 m** | sommet MNS 128,58, modèle 128,61 ; structure 14,38 / 14,5 | `ESTIME` : foyer au centre de la vitre de lampe (y = 13,5 à 14,5 m du modèle, pied 114,115), 0,5 m sous le sommet |
| ANT-LIGHTS-0030 antérieur | 113 m (carte, SHOM, Pub 114 n° 8727, 371 ft) ; maître 112,99 ; foyer 116,23 | **106,58** ; 109,82 | **−6,41 m** | sommet MNS 110,44, modèle 110,32 ; structure 8,46 / 8,5 | idem (y = 7,5 à 8,5 m, pied 101,820) |

**Effet pour le marin** (portée géographique D = 2,08 (√h + √H) en milles, h = œil, H = hauteur du foyer au-dessus de la PM95 comme `HEIGHT`, **œil à 15 m** : hauteur supposée d'une passerelle haute, à refaire pour une autre) :

| Feu | `HEIGHT` publié → retenu | Portée géographique, œil à 15 m | Portée nominale | Œil minimal pour le voir à 26 M |
|---|---|---|---|---|
| Postérieur | 134,99 → 124,88 | 32,2 → 31,3 M (−0,9 M) | 26 M | 0,8 → 1,8 m |
| Antérieur | 112,99 → 106,58 | 30,2 → 29,5 M (−0,6 M) | 26 M | 3,5 → 4,7 m |

La portée géographique reste au-dessus de la portée nominale de 26 M : par temps clair, la portée visible est celle du feu (26 M), inchangée ; le feu reste vu de plus loin que ce que le feu éclaire. Ce qui change : le feu postérieur paraît 18,3 m au-dessus de l'antérieur et non plus 22,0 m (angle de site vu de l'antérieur à 433 m : 2,4° au lieu de 2,9°), l'alignement garde son relèvement de 127,51° (le relèvement est horizontal). Au niveau de la mer à l'approche (œil bas), l'horizon du feu antérieur est de 21,5 M au lieu de 22,1 M.

## 7. Vue

`D:\CLAUDE_CODE\_SIMU\captures\antifer\gel3\antifer_alignement_foyers_avant_apres.png` : à gauche, le MNS LiDAR HD à 0,5 m de chaque tour avec la position SHOM du feu, la plus haute maille et les isohypses (sol + 3, sol + 6, sommet − 1 m) ; à droite, le profil du MNS le long de l'alignement avec le sol, le sommet, le foyer avant (138,23 et 116,23, rouge) et après (128,12 et 109,82, bleu). La BD ORTHO n'est pas sur ces tours (le VRT de l'ortho de la zone est noir à cet endroit) : une vue sur l'ortho n'a pas pu être faite, remplacée par le MNS (tâche : « sur le profil du LiDAR HD »).

## Reste à faire par l'orchestrateur
Le monde : `generer` et `donnees_moteur` (`balisage.json` : `cote_foyer` 138,23 → 128,12 et 116,23 → 109,82 ; la copie de la cellule dans `build/monde/ecdis` ; l'identifiant du monde), la recette complète du monde, la copie `geo_monde`, l'entrée dans la pyramide, les commits, le repère `antifer-gel-3` reposé (l'ancien gardé sous `antifer-gel-3-<motif>`), le report dans `docs/30_monde.md` (question 63 à clore, gel 3 point 6 rouvert, règle du § 7.6.5 sur les feux de tour ; la phrase sur `[gels.admis]` : « Aucun » n'est plus vrai pour Antifer).

## Non fait, non vérifié
- Nombre de points, classe et plus haut retour du nuage de points : non lus (aucun lecteur LAZ installé, aucun fichier du nuage sur disque, rien installé) ; remplacés par le MNS, la concordance de structure et les métadonnées de la dalle.
- Vue sur la BD ORTHO : non faite (pas d'ortho sur les tours).
- Monde, `balisage.json`, cellule du monde, recette complète : non refaits ; la recette des foyers a été jugée sur une copie hors dépôt, supprimée ensuite.
- L'échec « Fonds : profondeur de la carte ≤ profondeur du fond » (6 points d'isobathe à 9,33 m au port de service) est antérieur à ce changement ; non examiné.
- `outils/monde_s57/navigation.py` : le correctif d'appariement est vérifié sur Antifer, Le Havre et Port 2000 par comparaison de `dessiner` (0 écart sur les deux derniers) ; les maîtres du Havre et de Port 2000 n'ont pas été rejoués ni écrits.
- OpenCPN et QGIS : non ouverts ; aucun contrôle visuel d'ETDEL.
- La portée géographique suppose la formule 2,08 (√h + √H) sans réfraction locale et H au-dessus de la PM95 ; à l'œil de 15 m.
- Recopie du motif dans INFORM (option du § 7.11.4) : non traitée.

## Références
Documents utilisés : tâche `monde_antifer_gel3_feux.md` ; journal `monde_antifer_feux_alignement.md` (valeurs, sources, correction préparée) ; journaux `monde_antifer_gel3.md` et `monde_antifer_terre.md` ; `docs/30_monde.md` (§ 7.3.4, 7.6.5, 7.8.1 étapes 6 et 7 et « Gels », 7.11.4, question 63) ; `config/zones/antifer.toml`, `config/zones/le_havre.toml` (propositions `LHV-LIGHTS-0032`) ; `outils/monde_s57/navigation.py`, `terre.py`, `fonds.py` (`ecarts_au_gel`), `maitre_essai.py` ; `outils/monde_recette/recette.py` (contrôle des foyers sous le sommet, `FOYERS_ADMIS`) ; `outils/monde_3d/donnees_moteur.py` (l. 259) ; maîtres `antifer-gel-3` et `antifer-gel-4` (git) ; fenêtres IGN LiDAR HD `antifer_alignement_ar` et `_av` (`Monde\sources\telechargements\ign_lidar_hd_amers`) ; IGN, métadonnées LiDAR HD (WFS `IGNF_LIDAR-HD_METADONNEE`, données.geopf.fr) ; NGA Pub 114 n° 8727 et 8727.1 ; SHOM Balisage maritime ; carte SHOM de la collection d'ETDEL.
Documents utiles : SHOM, Livre des feux (absent du registre) ; OHI S-57 éd. 3.1 (LIGHTS, HEIGHT) ; NGA Pub 191 et Pub 117 (portée géographique) ; SHOM, Références altimétriques maritimes 2025.
