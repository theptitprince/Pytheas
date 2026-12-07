<!-- ETDEL © 2026 — étude : contour de contact de l'E-Flexer -->
# Contour de contact de l'E-Flexer (étude, rien de codé)

Origine : recette F2, remarque 2. Scripts : scratchpad `contour\t.py` (contour du serveur, tous navires) et `contour\m.py` (port Python de `Phileas/navires3d/coque.gd` et du gabarit `ferry_eflexer`).

## 1. D'où vient le contour
- `contact.py` l. 58-63 : `CONTOUR_COQUE`, 13 sommets en fractions de Loa (x) et de B (y), **identique à `FORME_COQUE` de `Phileas/poste/carte_2d.gd` l. 155-160** (forme générique de la carte, commentaire l. 56-57). Aucune source ni `# ESTIME` avec méthode sur ces fractions : c'est un choix de conception de J6a (en-tête du module), commun à tous les navires.
- Échelle (`dimensions_contour`, l. 123-129) : Loa = `[silhouette] L_OA` (214,5), sinon `[vent] L_OA`, sinon Lpp ; B = `[dimensions] B` (27,8) ; milieu = `[vent] x_milieu_L_OA` (0). Tout le reste (tableau, hanches) est dans les fractions fixes : le tableau est à x = −0,50·Loa, y = ±0,30·B ; hanche arrière (−0,46·Loa ; ±0,43·B) ; flanc plein de −0,38 à +0,30·Loa ; épaule avant (0,38 ; 0,46), (0,45 ; 0,28), étrave (0,50 ; 0).
- Sources des paramètres de la fiche : Lpp 202,5, B 27,8 (28,43 hors tout), Loa 214,5 : « S » (NIF, DFDS), fiche `ferry_eflexer_estime.md` ; `[silhouette]` ESTIME (photographies). Aucun paramètre de largeur au tableau n'existe dans la fiche.
- Tous les navires, même rapport : demi-largeur au tableau = 0,30·B = 0,60 × B/2.

| navire | Loa | B | tableau (demi) | B/2 | rapport |
|---|---|---|---|---|---|
| blandine_delmas | 176,3 | 30,0 | 9,00 | 15,00 | 0,60 |
| cma_cgm_marco_polo | 396,0 | 54,8 | 16,45 | 27,42 | 0,60 |
| elance | 294,0 | 26,9 | 8,07 | 13,45 | 0,60 |
| barfleur | 157,7 | 22,6 | 6,79 | 11,31 | 0,60 |
| cote_d_opale | 214,5 | 25,6 | 7,67 | 12,78 | 0,60 |
| **eflexer** | 214,5 | 27,8 | **8,34** | 13,90 | 0,60 |
| hiroshima | 108,0 | 18,0 | 5,40 | 9,00 | 0,60 |
| pride_of_kent | 179,7 | 28,9 | 8,66 | 14,44 | 0,60 |
| kvlcc2 | 333,0 | 58,0 | 17,40 | 29,00 | 0,60 |
| petrolier_panamax | 260,0 | 32,3 | 9,69 | 16,15 | 0,60 |
| petrolier_vlcc | 320,0 | 57,2 | 17,16 | 28,61 | 0,60 |
| roulier_coraggio | 199,0 | 26,6 | 7,98 | 13,30 | 0,60 |
| transporteur_voitures_k | 200,0 | 37,9 | 11,37 | 18,95 | 0,60 |
| chalutiers, maquettes | — | — | — | — | 0,60 |

(Le 8,3 m de la recette est donc 0,30 × 27,8 ; la remarque vaut pour toute la flotte : rouliers et porte-voitures ont un tableau large.)

## 2. Ce que donne le modèle 3D de l'E-Flexer
- **Il n'y a pas de modèle reçu** : `navires\ferry_eflexer\` ne contient que `navire.toml` et les vues ; pas de `.glb`, aucun dossier dans `modeles_tiers\navires_recus`. Le modèle est **généré** (`Phileas/navires3d/gabarits.gd` gabarit `ferry_eflexer`, coque `coque.gd`), lui-même ESTIME d'après photographies P1-P9 (`docs/recherches/j8_navires_3d.md` § 3.2). Ce n'est donc pas une source indépendante, seulement une estimation plus détaillée que le contour générique.
- Paramètres du tableau : `tableau_haut` 0,93, `tableau_bas` 0,30, `h_tableau` 5,8 m au-dessus de la quille, `p_ar` 2,2, épaule arrière −0,17·Lpp. Largeur calculée (port de `demi_largeur_quille`) à x = −106,9 m : **12,93 m** (soit 25,9 m de large) à la flottaison, à 2 m au-dessus et au pont (la variation en hauteur est nulle près du tableau : 12,93 / 12,93 / 12,94) ; 13,00 à x = −104 ; 13,11 à −100 ; 13,23 à −95 ; 13,35 à −90 ; 13,54 à −80. Demi-largeur maximale : 13,90 m (B/2) au corps parallèle, de −34 à +36 m ; 13,52 m à x = −81,5 en raison de la décroissance arrière (p_ar), dès −34 m. Cohérent avec `y_borde_plage_arriere = 12,64` (mesure du modèle généré, 0,3 m en dedans du bord, `navire.toml`).
- Source publiée : aucune pour la largeur au tableau (plan de forme non ouvert, `ferry_eflexer_estime.md`). Seule indication : « tableau plat et large » (P5) ; la recherche j8 parle de « 13,5 m du tableau réel » mais c'est une **hauteur** de pont, pas une largeur. Le contour n'est donc ni confirmé ni infirmé par une donnée publiée ; 25,9 m de large au tableau pour B = 27,8 est vraisemblable pour un roulier à lignes d'arbres sur chaises, 16,7 m ne l'est pas.

## 3. Écart contour / modèle (demi-largeur, m, aux points qui touchent un quai)

| point | x (m) | contour | modèle flottaison | modèle pont | écart (contour − modèle) |
|---|---|---|---|---|---|
| tableau | −107,2 | 8,34 | 12,93 | 12,93 | **−4,6** |
| hanche arrière | −98,7 | 11,95 | 13,14 | 13,16 | **−1,2** |
| fin du flanc | −81,5 | 13,90 | 13,52 | 13,53 | +0,4 |
| début de l'épaule | +64,3 | 13,90 | 11,59 | 13,88 | +2,3 à flottaison, 0 au pont |
| épaule avant | +81,5 | 12,79 | 7,49 | 13,30 | +5,3 à flottaison, −0,5 au pont |
| (0,45 ; 0,28) | +96,5 | 7,78 | 2,07 | 9,44 | +5,7 à flottaison, −1,7 au pont |

Lecture : à l'arrière le contour est **trop étroit de 4,6 m au tableau** (coin arrière 4,6 m trop en dedans ; en longueur le coin est à la même abscisse −107,25 contre un tableau à x = −106,4 à la flottaison), ce qui est la remarque 2. À l'avant le modèle s'évase fortement vers le pont (étrave à fort dévers) : le contour est entre la flottaison et le pont, écart d'au plus 1,7 m par rapport au pont (la défense, au-dessus de la flottaison, touche la coque à hauteur de pont garage). L'avant est donc acceptable ; seul l'arrière est faux.

## 4. Plus petite correction (non codée)
- **Description.** Faire lire à `contour_coque` une demi-largeur de tableau optionnelle de la fiche, p. ex. `[contact] demi_largeur_tableau = 12.93  # m, ESTIME : modèle 3D généré (coque.gd, tableau_haut 0,93 B/2 à x = −106,9 m), aucun plan de forme publié`, et, si elle est donnée, remplacer les sommets (−0,50 ; ±0,30) par (−0,50 ; ±w/B) et (−0,46 ; ±0,43) par (−0,46 ; ±min(0,5 ; w/B + 0,5·(0,5 − w/B)·0,5)) : avec w/B = 0,465, tableau (−0,50 ; 0,465), hanche (−0,46 ; ≈ 0,48). Le contour reste convexe (exigé par les axes séparateurs). Sans le paramètre : contour inchangé, donc aucun autre navire ne bouge (bit à bit).
- **Fichiers et lignes.** `Pytheas/pytheas/serveur/physique/contact.py` : `dimensions_contour` (l. 123-129, lire `donnees.get("contact", {})`) et `contour_coque` (l. 132-135, substituer les deux sommets arrière) ; `Pytheas/navires/ferry_eflexer/navire.toml` : nouvelle section `[contact]` (ajouter après `[silhouette]`, l. 688-697) ; `docs/40_navires.md` (section fiche) pour le paramètre. Aucun changement de `CONTOUR_COQUE`.
- **Effets à prévoir.** (a) Contacts : seul l'E-Flexer change, au coin arrière et à la hanche ; décollages pivotant sur l'arrière appuyé : recalcul de la recette F2 (le coin passe de 8,34 à 12,93 m, soit environ ce que donnait le rectangle B moins 1 m : l'écart de 4,5 à 4,9 m derrière la face tombe à environ 0,3 m). (b) Banc : `tests/hydro/test_contact.py`, `tests/scenarios/test_trafic_a_quai.py`, `tests/noyau/test_monde_pyramide.py`, `exercice.py` et `contacts.py` utilisent le contour : à rejouer ; essais d'accostage de l'E-Flexer (énergie absorbée, empreinte du navire sur les cartes de contact) à relire. (c) Rejeu : les sessions journalisées avec l'E-Flexer en contact par le coin arrière ne se rejouent plus au bit près (le contour fait partie du calcul) ; sans contact par l'arrière, identiques. À noter à la version. (d) Carte de Phileas : `FORME_COQUE` reste générique ; la silhouette dessinée sur la carte différera du contour du serveur d'une largeur de tableau (sans effet physique) ; pour la garder identique il faudrait envoyer le contour dans le protocole (changement d'interface : agent principal).
- **Ce qui demande l'accord d'ETDEL (règle 9).** La valeur 12,93 m est **ESTIME** (modèle généré d'après photos, lui-même ESTIME), non publiée ; aucune source ne la confirme. À lui de la fixer s'il connaît la largeur réelle du tableau (plan, DFDS, photo de l'arrière) ; à défaut, 12,93 m (défaut proposé), marquée `# ESTIME` avec cette méthode. Même question pour les autres rouliers (Coraggio, Pride of Kent, transporteur de voitures K) dont le tableau est aussi à 0,60·B/2 : à traiter par la même section `[contact]` seulement si ETDEL le demande.
- **Option plus large (non retenue).** Tirer tout le contour du modèle 3D (lancers sur la coque, par navire) : change l'interface (le serveur n'importe pas Godot ; il faudrait un export dans la fiche) ; trop lourd pour la remarque.

## Références
Documents utilisés : `Pytheas/pytheas/serveur/physique/contact.py` ; `Pytheas/navires/ferry_eflexer/navire.toml` ; `Phileas/navires3d/gabarits.gd`, `coque.gd` ; `Phileas/poste/carte_2d.gd` (FORME_COQUE) ; `docs/recherches/j8_navires_3d.md` § 3.2 ; `docs/recherches/ferry_eflexer_estime.md` ; `.claude/taches/journal/recette_f2.md` remarque 2.
Documents utiles : `docs/40_navires.md`, `docs/recherches/j6a_contacts_accostage.md`, `docs/90_organisation.md`.
