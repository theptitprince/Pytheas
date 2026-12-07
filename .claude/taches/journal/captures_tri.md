<!-- ETDEL © 2026 — journal de la tâche captures_tri, 07/12/2026 -->
# captures_tri : rapport

## Résultat
- **Sélection GitHub** : 258 images, 150,9 Mo, la plus grosse 4,6 Mo (aucune au-dessus de 5 Mo), copiées dans `D:\CLAUDE_CODE\_SIMU\docs\captures\<sujet>\` (69 sujets ; noms aplatis : sous-dossier et nom séparés par `__`). Originaux laissés en place.
- **Vues de tiers déplacées** : 329 fichiers, 49,9 Mo, vers `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\captures\<sujet>\` (arborescence conservée) : tous les dossiers `google_earth`, `google_maps`, `carte_shom`, `vues_shom`, `shom`, `rastermarine*` (avec `carte.tif`, `source.toml`, `vues\`, `essais\`), `mayara` (captures de l'application radar Mayara), `emprises.toml` de `vues_shom`, et les fichiers dont le nom contient `shom` (`plan_shom_*`, `opencpn_shom_*`, `*_carte_shom_*`) ou commence par `ge_`.
- **Proposé à la suppression** (non supprimé) : 2 146 fichiers, 1 358 Mo (voir tableau ; inclut 11 fichiers non image : `.md`, `.csv`, `.json`). `captures\` contient encore 2 404 fichiers, 1 439 Mo (le reste proposé plus les 258 originaux de la sélection).
- Aucune commande git ; rien supprimé ; rien touché dans `Pytheas\`, `Phileas\`, `.claude\` hors ce rapport.

## Méthode
Inventaire complet par script ; planches-contacts de chaque dossier majeur regardées (ecdis, radar, recette_main, trafic, navires_3d, balisage_base, monde_*, seine, tuiles, passe, notables, etc.) ; la sélection finale a aussi été revue en planches (partie monde). Sélection : les plus récents hors séries (`avant`, `ancien`…), répartis dans le dossier, quota par sujet (postes, instruments, radar, ECDIS, vue 3D, navires, monde, marée), 25 Ko minimum, 5 Mo maximum.

## Écartés volontairement de la sélection (non déplacés, non copiés)
Rendus du projet posés sur fond d'orthophoto ou de plan de tiers, par prudence : `monde_contours_bassins`, `monde_urbanisme_visible`, `monde_toits_bas`, `monde_toits_pointes`, `monde_hauteurs_mns`, `monde_raccord_ext_nord`, `monde_maitres_mns_mediane`, `monde_cuves_toits`, `seine_aval`, les images `navigation_*`, `*ortho*`, `*bati_ensemble*`, `*cellule*` (cartes de cellule), `monde_port_2000\extension_*`, `gel_1`, `sommet_5`, `antifer\habillage`, `carte_arriere_*`. Ils restent dans `captures\` et figurent dans le « reste ».

## Inventaire, sélection, déplacements, reste (par sujet)
Nature par sujet : postes et instruments (`ecdis`, `radar`, `recette_main`, `instructeur*`, `trafic*`, `configurateur`, `appareils_*`, `indicateurs`, `consoles_ecrans`, `pupitre_*`, `portes_pave`, `sans_*`, `socle`…) = rendus du simulateur ; `navires_*`, `balisage_base`, `amers`, `feux_*`, `vue3d_*`, `nord_vrai` = rendus du simulateur (vue 3D) ; `monde_*`, `antifer`, `seine_aval`, `maree_*`, `radar_monde` = planches de contrôle et sorties d'outils du monde (une partie sur fond d'orthophoto ou de plan de tiers), vues 3D du monde ; `*google_earth*`, `carte_shom`, `vues_shom`, `rastermarine*`, `mayara` = vues de référence de tiers (déplacées). Dates : du 04/11/2026 au 02/12/2026 (voir `ls` ; chaque dossier est daté dans le nom de ses fichiers ou ses sous-dossiers).
| Sujet | Fichiers | Taille Mo | Tiers dÃ©placÃ©s (n / Mo) | SÃ©lection (n / Mo) | Reste Ã  supprimer (n / Mo) |
|---|---|---|---|---|---|
| (racine) | 1 | 0.5 | 0 / 0.0 | 0 / 0.0 | 1 / 0.5 |
| abri_mer | 16 | 9.4 | 0 / 0.0 | 3 / 2.9 | 13 / 6.5 |
| amers | 31 | 6.1 | 0 / 0.0 | 3 / 0.3 | 28 / 5.8 |
| antifer | 15 | 11.5 | 0 / 0.0 | 1 / 0.9 | 14 / 10.6 |
| appareils_0_31_0 | 23 | 2.8 | 0 / 0.0 | 5 / 0.6 | 18 / 2.2 |
| balisage_base | 85 | 40.0 | 0 / 0.0 | 10 / 3.5 | 75 / 36.5 |
| capitainerie | 2 | 0.4 | 0 / 0.0 | 1 / 0.2 | 1 / 0.2 |
| capteurs_doubles | 11 | 2.6 | 0 / 0.0 | 3 / 0.7 | 8 / 1.9 |
| clic_glisse | 15 | 3.7 | 0 / 0.0 | 2 / 0.5 | 13 / 3.3 |
| commande | 5 | 1.4 | 0 / 0.0 | 2 / 0.5 | 3 / 0.9 |
| configurateur | 6 | 1.0 | 0 / 0.0 | 3 / 0.5 | 3 / 0.5 |
| consoles_ecrans | 3 | 1.2 | 0 / 0.0 | 2 / 0.7 | 1 / 0.4 |
| ecdis | 273 | 88.7 | 0 / 0.0 | 18 / 5.0 | 255 / 83.7 |
| feu_manoeuvre | 2 | 0.3 | 0 / 0.0 | 1 / 0.2 | 1 / 0.1 |
| feux_ecluse | 20 | 5.7 | 0 / 0.0 | 4 / 1.0 | 16 / 4.6 |
| fiches | 19 | 6.2 | 0 / 0.0 | 4 / 1.1 | 15 / 5.2 |
| indicateurs | 7 | 1.9 | 0 / 0.0 | 3 / 1.0 | 4 / 0.9 |
| instructeur | 12 | 5.5 | 0 / 0.0 | 6 / 2.5 | 6 / 3.0 |
| instructeur_0_30_0 | 15 | 3.6 | 0 / 0.0 | 4 / 1.0 | 11 / 2.5 |
| livraison_2026-11-15 | 7 | 2.1 | 0 / 0.0 | 3 / 0.8 | 4 / 1.3 |
| maree_angleterre | 7 | 1.0 | 0 / 0.0 | 1 / 0.1 | 6 / 0.9 |
| maree_instructeur | 7 | 4.2 | 0 / 0.0 | 2 / 1.0 | 5 / 3.2 |
| maree_portes | 9 | 3.9 | 0 / 0.0 | 2 / 1.0 | 7 / 2.9 |
| maree_radar | 10 | 10.5 | 0 / 0.0 | 2 / 2.4 | 8 / 8.1 |
| maree_radar_cache | 15 | 15.5 | 0 / 0.0 | 1 / 1.5 | 14 / 13.9 |
| maree_reglage | 4 | 1.3 | 0 / 0.0 | 1 / 0.4 | 3 / 0.9 |
| maree_seine | 5 | 0.6 | 0 / 0.0 | 1 / 0.2 | 4 / 0.4 |
| monde_antifer | 88 | 76.0 | 7 / 5.2 | 6 / 6.9 | 75 / 63.8 |
| monde_balisage | 7 | 2.3 | 0 / 0.0 | 1 / 0.4 | 6 / 1.9 |
| monde_base_253_174 | 12 | 7.1 | 7 / 4.7 | 1 / 0.2 | 4 / 2.2 |
| monde_base_254_173 | 5 | 1.9 | 0 / 0.0 | 1 / 0.1 | 4 / 1.7 |
| monde_base_254_174 | 5 | 1.8 | 0 / 0.0 | 0 / 0.0 | 5 / 1.8 |
| monde_base_254_175 | 5 | 0.7 | 0 / 0.0 | 0 / 0.0 | 5 / 0.7 |
| monde_base_255_172 | 5 | 1.9 | 1 / 0.8 | 1 / 0.2 | 3 / 0.9 |
| monde_base_255_173 | 4 | 0.9 | 0 / 0.0 | 1 / 0.1 | 3 / 0.8 |
| monde_base_255_174 | 5 | 1.5 | 0 / 0.0 | 0 / 0.0 | 5 / 1.5 |
| monde_base_255_175 | 6 | 1.6 | 0 / 0.0 | 0 / 0.0 | 6 / 1.6 |
| monde_base_256_172 | 6 | 2.3 | 0 / 0.0 | 0 / 0.0 | 6 / 2.3 |
| monde_base_256_173 | 6 | 1.3 | 0 / 0.0 | 0 / 0.0 | 6 / 1.3 |
| monde_base_256_174 | 10 | 5.1 | 0 / 0.0 | 0 / 0.0 | 10 / 5.1 |
| monde_base_256_175 | 4 | 2.1 | 0 / 0.0 | 0 / 0.0 | 4 / 2.1 |
| monde_base_257_172 | 4 | 1.6 | 0 / 0.0 | 1 / 0.5 | 3 / 1.1 |
| monde_base_257_173 | 6 | 1.5 | 0 / 0.0 | 0 / 0.0 | 6 / 1.5 |
| monde_base_258_171 | 4 | 1.5 | 0 / 0.0 | 0 / 0.0 | 4 / 1.5 |
| monde_base_258_172 | 3 | 1.1 | 0 / 0.0 | 0 / 0.0 | 3 / 1.1 |
| monde_base_258_173 | 6 | 2.1 | 0 / 0.0 | 1 / 0.1 | 5 / 2.0 |
| monde_base_259_171 | 10 | 5.1 | 7 / 4.3 | 0 / 0.0 | 3 / 0.8 |
| monde_bati_enrichi | 26 | 26.4 | 0 / 0.0 | 2 / 1.6 | 24 / 24.8 |
| monde_contours_bassins | 11 | 15.1 | 0 / 0.0 | 0 / 0.0 | 11 / 15.1 |
| monde_controles | 1 | 0.1 | 0 / 0.0 | 0 / 0.0 | 1 / 0.1 |
| monde_cours_eau | 2 | 0.3 | 0 / 0.0 | 0 / 0.0 | 2 / 0.3 |
| monde_cuves_toits | 8 | 4.0 | 5 / 0.5 | 0 / 0.0 | 3 / 3.6 |
| monde_defauts_panoramas | 15 | 11.9 | 7 / 0.7 | 2 / 2.5 | 6 / 8.7 |
| monde_fonds_calais_dunkerque | 2 | 3.7 | 0 / 0.0 | 1 / 0.7 | 1 / 2.9 |
| monde_front_de_mer | 2 | 2.0 | 0 / 0.0 | 1 / 0.8 | 1 / 1.1 |
| monde_hauteurs_mns | 20 | 5.4 | 0 / 0.0 | 0 / 0.0 | 20 / 5.4 |
| monde_havre_bassins | 55 | 14.8 | 53 / 14.7 | 1 / 0.1 | 1 / 0.1 |
| monde_le_havre | 18 | 3.8 | 2 / 0.4 | 3 / 0.7 | 13 / 2.7 |
| monde_maitres_mns_mediane | 15 | 14.5 | 0 / 0.0 | 0 / 0.0 | 15 / 14.5 |
| monde_modeles_horizon | 40 | 64.8 | 0 / 0.0 | 5 / 8.4 | 35 / 56.5 |
| monde_modeles_notables | 154 | 199.9 | 34 / 3.0 | 4 / 6.8 | 116 / 190.1 |
| monde_modeles_seine | 73 | 98.4 | 11 / 1.2 | 4 / 6.5 | 58 / 90.7 |
| monde_muma_ensm | 15 | 16.6 | 0 / 0.0 | 2 / 3.3 | 13 / 13.4 |
| monde_panoramas_4 | 60 | 42.8 | 0 / 0.0 | 4 / 3.7 | 56 / 39.1 |
| monde_passe_google_earth | 206 | 59.4 | 145 / 4.6 | 4 / 5.3 | 57 / 49.5 |
| monde_ponts_seine | 6 | 8.6 | 0 / 0.0 | 2 / 2.7 | 4 / 5.9 |
| monde_port_2000 | 76 | 84.6 | 0 / 0.0 | 3 / 4.8 | 73 / 79.8 |
| monde_pose_sol | 1 | 0.2 | 0 / 0.0 | 0 / 0.0 | 1 / 0.2 |
| monde_pyramide | 18 | 10.7 | 0 / 0.0 | 3 / 1.1 | 15 / 9.6 |
| monde_raccord_ext_nord | 11 | 4.8 | 8 / 3.9 | 0 / 0.0 | 3 / 0.8 |
| monde_reseau | 30 | 8.3 | 0 / 0.0 | 2 / 1.3 | 28 / 7.0 |
| monde_seine | 86 | 75.9 | 25 / 4.3 | 6 / 5.5 | 55 / 66.0 |
| monde_sol_lointain | 10 | 1.1 | 0 / 0.0 | 1 / 0.1 | 9 / 1.0 |
| monde_teintes_facades | 15 | 14.6 | 0 / 0.0 | 2 / 1.4 | 13 / 13.2 |
| monde_teintes_ville | 28 | 14.4 | 5 / 0.3 | 2 / 1.1 | 21 / 13.0 |
| monde_toits_bas | 18 | 16.4 | 8 / 0.8 | 0 / 0.0 | 10 / 15.7 |
| monde_toits_pointes | 3 | 1.4 | 0 / 0.0 | 0 / 0.0 | 3 / 1.4 |
| monde_tuiles | 82 | 45.8 | 0 / 0.0 | 8 / 5.3 | 74 / 40.6 |
| monde_urbanisme_panoramas | 20 | 16.4 | 0 / 0.0 | 2 / 3.7 | 18 / 12.8 |
| monde_urbanisme_panoramas_2 | 23 | 19.7 | 0 / 0.0 | 2 / 4.1 | 21 / 15.6 |
| monde_urbanisme_panoramas_3 | 24 | 21.0 | 0 / 0.0 | 2 / 4.8 | 22 / 16.2 |
| monde_urbanisme_visible | 2 | 14.5 | 0 / 0.0 | 0 / 0.0 | 2 / 14.5 |
| navires_3d | 104 | 61.4 | 0 / 0.0 | 14 / 11.4 | 90 / 50.0 |
| navires_feux | 41 | 14.9 | 0 / 0.0 | 6 / 2.9 | 35 / 12.0 |
| nord_vrai | 13 | 5.0 | 0 / 0.0 | 3 / 1.6 | 10 / 3.4 |
| pavage | 2 | 0.6 | 0 / 0.0 | 1 / 0.4 | 1 / 0.3 |
| plein_ecran | 2 | 0.5 | 0 / 0.0 | 1 / 0.2 | 1 / 0.2 |
| portes_pave | 25 | 7.4 | 0 / 0.0 | 3 / 1.2 | 22 / 6.2 |
| pupitre_clignotement | 19 | 3.5 | 0 / 0.0 | 3 / 0.6 | 16 / 2.9 |
| quai | 4 | 1.2 | 0 / 0.0 | 2 / 0.5 | 2 / 0.8 |
| radar | 117 | 35.6 | 3 / 0.1 | 12 / 2.9 | 102 / 32.6 |
| radar_fenetre_20m | 5 | 0.1 | 0 / 0.0 | 1 / 0.1 | 4 / 0.1 |
| radar_monde | 8 | 7.0 | 0 / 0.0 | 3 / 2.6 | 5 / 4.3 |
| recette_main | 166 | 46.8 | 0 / 0.0 | 14 / 4.1 | 152 / 42.6 |
| sans_cabine | 9 | 2.1 | 0 / 0.0 | 2 / 0.4 | 7 / 1.7 |
| sans_cle | 11 | 2.5 | 0 / 0.0 | 2 / 0.5 | 9 / 2.0 |
| seine_aval | 16 | 22.7 | 1 / 0.5 | 0 / 0.0 | 15 / 22.2 |
| socle | 35 | 10.0 | 0 / 0.0 | 4 / 1.3 | 31 / 8.6 |
| trafic | 130 | 36.5 | 0 / 0.0 | 10 / 2.3 | 120 / 34.2 |
| trafic_0_26_0 | 6 | 2.6 | 0 / 0.0 | 2 / 1.0 | 4 / 1.7 |
| vue3d_panorama | 8 | 1.8 | 0 / 0.0 | 4 / 1.0 | 4 / 0.9 |
| yeux_0_26_0 | 10 | 3.7 | 0 / 0.0 | 2 / 0.7 | 8 / 3.0 |
| **Total** | 2733 | 1559.2 | 329 / 49.9 | 258 / 150.9 | 2146 / 1358.4 |

Les fichiers de la colonne « Reste » sont les essais passés, séries de mise au point (`avant`/`apres`, `gelN`, `essaiN`), doublons et planches intermédiaires. Gros postes : `monde_modeles_notables`, `monde_modeles_seine`, `monde_port_2000`, `monde_antifer`, `monde_seine`, `ecdis`, `recette_main`, `monde_horizon`, `navires_3d`.

## Incertitudes
- Les rendus sur fond d'orthophoto (IGN, ouverte) sont écartés par prudence, pas déplacés : à confirmer par ETDEL (à garder, à ranger en sauvegarde, ou à supprimer).
- Les captures `opencpn_*` (OpenCPN affichant les cartes S-57 du projet) sont en sélection (`monde_le_havre`) ; celles dont le nom porte `shom` sont déplacées. Les cartes S-57 viennent peut-être pour partie de données non ouvertes : à vérifier avant publication.
- Le sujet `monde_passe_google_earth` porte ce nom mais ses sous-dossiers `bassins_port_2000`, `front_de_mer`, `sainte_adresse` sont des rendus du projet (panoramas annotés) ; seul `google_earth\` (120 images) était de Google Earth et a été déplacé. 4 rendus gardés en sélection.
- `maree_instructeur$2.png` (fichier à la racine de `captures\`) non traité ; non-images (`.md`, `.csv`, `.json`, `.toml` hors tiers) laissés en place.
- Rien n'a été commité ni publié ; la taille et le choix de la sélection sont à valider par ETDEL avant le commit de `docs\captures\` (qui, selon `CLAUDE.md`, ne part pas sur GitHub : `docs\` est exclu des dépôts ; le dossier de publication reste à désigner).

## Références
Documents utilisés : `D:\CLAUDE_CODE\_SIMU\.claude\taches\captures_tri.md`, `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (règle 10, captures).
Documents utiles : `D:\CLAUDE_CODE\_SIMU\docs\00_cadre.md`, `D:\CLAUDE_CODE\_SIMU\docs\90_organisation.md`.
