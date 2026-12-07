<!-- ETDEL © 2026 — étude : largeurs B publiées de la Côte d'Opale, du Barfleur et du Pride of Kent -->
# Largeurs B publiées : étude (étape 1, lecture seule, 30/11/2026)

Copie : `chantiers\largeurs_publiees` (main 8dad577), non modifiée. Calcul à blanc : `estimer_navire.estimer(nom)` (fonction pure, n'écrit rien) appelée avec `chemins.RACINE_NAVIRES` pointé sur une copie de `navires\` du scratchpad (`...\scratchpad\largeurs\run.py`, `maj.py` ; sorties `sortie_navires_av_<nom>.toml` avant, `sortie_navires_<nom>.toml` après). Contrôle : l'estimation de la fiche actuelle redonne la fiche à l'identique (diff vide pour les trois).

## 1. Origine du B actuel
| navire | B actuel | origine | [estimation] |
|---|---|---|---|
| ferry_cote_d_opale | 25,55 | « ESTIME : largeur du modèle reçu à son échelle » (Knossos Palace) ; C_b 0,653 « CALCULÉ » = 21 617,3 / (Lpp·B·d) | `famille = "copie"`, `copie_de = "ferry_eflexer"`, aucune entrée numérique |
| ferry_barfleur | 22,63 | ESTIME : largeur du modèle à son échelle (commentaire : réel 23,3) ; C_b 0,6 ESTIME ; volume 10 730,6 = C_b·Lpp·B·d | `bi`, 19,5 nd, 5995 kW, D_P 3,9, GM 1,8, propulseurs 2 × 800 kW |
| ferry_pride_of_kent | 28,88 | idem (commentaire : réel 28,3) ; C_b 0,58 ; volume 17 854,3 = C_b·Lpp·B·d | `bi`, 21 nd, 10 300 kW, D_P 4,5, GM 2,0, propulseurs 2 × 1 200 kW |

Le B de la fiche a servi de cible d'échelle à l'import du modèle (manifeste Barfleur : « largeur de coque au milieu 22.63 m pour B = 22.63 m, mode uniforme »).

## 2. Ce que l'outil recalcule à partir de B
`estimer_navire` ne réécrit jamais `[dimensions]` : B, C_b et deplacement_volume se changent à la main d'abord.
- Famille `bi` (Barfleur, Pride) : `[masse]` z_G (via KM de Murray, BM ∝ B²) ; `[coque]` m_x′, m_y′, J_z′, Y_v′, Y_r′ (Söding, Clarke, Kijima × rapports d'Okuda) ; `[coque.resistance]` R′(U) et calage ΔC_A (Holtrop & Mennen) ; `[coque.basse_vitesse]` C_D (Hoerner en B/2d) et C_rY (L/B) ; `[[helices]]` A_E/A_0 (Keller), P_D_max, y_P = 0,18·B ; `[vent]` A_F ; `[roulis]` KM.
- Famille `copie` (Côte d'Opale) : toute la physique est celle de `ferry_eflexer` (B 27,8), reprise telle quelle ; seul `[vent]` est remesuré sur le modèle (A_F). B ne pilote donc aucun coefficient de sa fiche.
- Ne bougent pas : N_v′, N_r′ (au 7e chiffre), termes non linéaires et X′ (Okuda, repris tels quels), safrans, propulseurs, machine, transmetteur, sondeur, loch, compas, puissance, GM, D_P, Lpp, d, L_OA, `[postes_de_vue]`, `[silhouette]`, `[modele_3d]`, `[pilote]` (réécrit seulement par la passe de réglage, voir 4).

## 3. Valeurs qui changeraient (ancien → nouveau)
Hypothèse sur [dimensions] (à valider, voir 5) : Côte d'Opale volume fixe de l'E-Flexer, donc C_b 0,653 → 0,600 ; Barfleur et Pride C_b ESTIME conservé, volume = C_b·Lpp·B·d.

**ferry_cote_d_opale** : B 25,55 → 27,8 ; C_b 0,653 → 0,6 ; [vent] A_F 716,5305 → 716,3538. Rien d'autre.

**ferry_barfleur** : B 22,63 → 23,3 ; volume 10 730,6 → 11 048,3 ; z_G −3,37 → −3,82 ; m_x′ 0,005240711 → 0,005501857 ; m_y′ 0,1123615 → 0,1127638 ; J_z′ 0,007820034 → 0,007794484 ; Y_v′ −0,348308 → −0,3537572 ; Y_r′ 0,05232534 → 0,0539805 ; ΔC_A 0,000999 → 0,000911 (facteur 1,353 → 1,320) ; R′(U) des 23 vitesses (à 19,5 nd 0,01559534 → 0,01551329) ; C_D 0,661 → 0,644 ; C_rY 2,301 → 2,204 ; A_E/A_0 0,46 → 0,469 ; P_D_max 1,1401 → 1,1403 ; y_P ±4,07 → ±4,19 ; A_F 599,9552 → 599,936 ; KM 10,57 → 11,02.

**ferry_pride_of_kent** : B 28,88 → 28,3 ; volume 17 854,3 → 17 495,7 ; z_G −5,86 → −5,44 ; m_x′ 0,005791926 → 0,005599345 ; m_y′ 0,1123044 → 0,1120648 ; J_z′ 0,007570607 → 0,007592874 ; Y_v′ −0,3596542 → −0,3557286 ; Y_r′ 0,0557968 → 0,05459996 ; ΔC_A 0,000984 → 0,001044 (facteur 1,360 → 1,383) ; R′(U) des 25 vitesses ; C_D 0,604 → 0,617 ; C_rY 1,999 → 2,062 ; A_E/A_0 0,41 → 0,403 ; P_D_max 1,14 → 1,1399 ; y_P ±5,2 → ±5,09 ; A_F 1030,406 → 1030,029 ; KM 14,13 → 13,71.

Ligne à ligne : `diff` des deux sorties du scratchpad.

## 4. Dépendances de B hors de la fiche
- Serveur (lecture de `[dimensions]` B à l'exécution) : contour de contact (`contact.py`, tableau à ±0,30·B : Côte d'Opale 7,67 → 8,34 ; Barfleur 6,79 → 6,99 ; Pride 8,66 → 8,49) ; inertie de roulis I_xx = m·(k_xx·B)² (`roulis.py` ; Côte d'Opale +18 %, volume inchangé) ; berges et petits fonds (B, C_b ; Côte d'Opale C_b 0,653 → 0,6).
- Modèle 3D : `modele_importe.glb` reste tel quel. ATTENTION : `importer_modele --fiches` remet le modèle à l'échelle sur le B de la fiche (`kB = B / B_modele`, mode « LB » si l'écart dépasse ECART_LARGEUR) : ne pas le relancer. Manifestes, vues de la fiche (`vue_*.png`, `vues.json`), plages `x/y_borde_plage_*`, feux de côté, passerelle : mesurés sur le modèle actuel, inchangés ; écart modèle − fiche à noter : Côte d'Opale −2,25 m, Barfleur −0,67 m, Pride +0,58 m (le modèle déborde de 0,29 m par bord).
- Pilote `[pilote]` (Côte d'Opale 1,41 / 0,71 ; Barfleur et Pride 2,0 / 0,71) : la physique de Barfleur et Pride change, à refaire ; `estimer_navire` règle lui-même le pilote en fin de passe pour les navires écrits (`essais_pilote.regler`, comme `--regler-pilote`).
- Empreintes de banc (`tests\banc\empreintes_reference.json`, entrées des trois navires ; Côte d'Opale peut rester identique si ni roulis ni contact ne sont dans l'empreinte) : changeront ; hors de mon périmètre, à régénérer par l'agent de la validation. Autres tests citant ces navires : `test_estimation.py` (reste vrai), `test_feux.py`, `test_charge_mak.py`, `test_enveloppe_depart.py` (Pride), `test_propulseurs_lateraux.py` (Côte d'Opale).
- Documents : `docs\40_navires.md` § 8, tableau des navires (largeurs « du modèle » à corriger en largeurs publiées avec l'écart) : agent principal.

## 5. Plan de l'étape 2
Dans la copie, depuis sa racine, avec `.venv\Scripts\python.exe -m`.
1. À la main, `[dimensions]` des trois fiches : B (27,8 ; 23,3 ; 28,3), commentaire de source (DFDS, classe E-Flexer ; Deltamarin et Wikipédia ; Wikipédia), écart au modèle noté (25,55 ; 22,63 ; 28,88), C_b et volume (voir 3). Rien d'autre.
2. `python -m pytheas.outils.estimer_navire ferry_cote_d_opale ferry_barfleur ferry_pride_of_kent` (réécrit la physique puis règle le pilote ; plusieurs minutes). Contrôler au diff que seules les lignes du 3 changent.
3. `python -m pytheas.banc_essais --navire <nom> --rapport --sortie ...` pour les trois ; comparer à l'ancien rapport.
4. `python -m pytheas.banc_essais --fiches --navire ferry_barfleur ferry_pride_of_kent ferry_cote_d_opale` (fiche PDF). Aucun import de modèle.
5. Empreintes et `docs\40_navires.md` : à l'agent de la validation et à l'agent principal.

Risques : (a) choix à valider par l'orchestrateur : Barfleur et Pride avec C_b fixe (volume suit B, règle écrite dans les fiches) ou volume fixe (C_b suit) ; (b) la Côte d'Opale copie l'E-Flexer : le B publié ne change aucun coefficient de la fiche, seuls roulis, contact et berges le lisent ; (c) Barfleur et Pride ont un gain de pilote de 2,0, peut-être en butée de grille : le réglage peut sortir des critères du § 6.9 (l'outil le signale) ; (d) R′(U) bouge de 0,3 à 0,5 % à la vitesse de service (calage ΔC_A recalé) ; (e) ne jamais lancer `importer_modele --fiches`.

## 6. Étape 2 faite (30/11/2026, branche chantier/largeurs_publiees)
- Fiches éditées : B, C_b/volume, source en commentaire, ancienne valeur notée comme mesure du modèle ; commentaire de tête « ne pas relancer importer_modele --fiches sans figer l'échelle du modèle » ; `[modele_3d] echelle = "uniforme"`. `estimer_navire` lancé sur les trois : seules les lignes de la section 3 ont changé, plus `[pilote]`. Aucun banc ni test lancé.
- Pilote (réglé par l'outil, tous dans les critères du § 6.9) : Côte d'Opale gain 1,41 / contre-barre 0,71 (inchangé) ; Barfleur 2,0 / 0,71 → 1,41 / 1,41 (dépassement 0,18° / 1,64°, tenue 5 s / 118 s) ; Pride of Kent 2,0 / 0,71 (inchangé, mesures 0,87° / 1,75°). Gain de 2,0 de la Pride : valeur de grille (pas de signal de butée dans la sortie de l'outil).
- Clé d'échelle : l'import par fiche lit `[modele_3d] echelle` (défaut « uniforme » : échelle sur L_OA seule, B non lu ; « LB » ou « auto » seulement si demandé). Les manifestes des trois navires disent « mode uniforme ». La clé est posée explicitement à « uniforme » ; B de la fiche n'a donc aucun effet sur l'échelle calculée (lecture de `mettre_a_l_echelle` et de `recette_import`, vérifiée par la relecture des fiches ; aucun import lancé).
- Ligne proposée pour `docs\40_navires.md` § 8 (tableau) : « `ferry_barfleur` … 157,65 × 23,3 m (largeur publiée, Deltamarin ; modèle 22,63 m) » ; « `ferry_cote_d_opale` … 214,5 × 27,8 m (largeur publiée, DFDS, classe E-Flexer ; modèle Knossos 25,55 m) » ; « `ferry_pride_of_kent` … 179,7 × 28,3 m (largeur publiée, Wikipédia ; modèle 28,88 m) ».

## Références
Documents utilisés : `.claude\taches\journal\recherches_r3.md` ; `chantiers\largeurs_publiees\pytheas\outils\estimer_navire.py`, `pytheas\serveur\physique\contact.py`, `roulis.py`, `pytheas\outils\importer_modele.py` ; `navires\<id>\navire.toml` et `manifeste.json` ; `tests\navires\test_estimation.py`, `tests\banc\empreintes_reference.json`.
Documents utiles : `docs\40_navires.md`, `docs\10_physique.md`, `.claude\taches\journal\contour_contact_eflexer.md`.
