<!-- ETDEL © 2026 — journal de recette monde final, G2 : portes, marée et brume, carte de l'instructeur (reprise du 02/12/2026) -->
# Recette monde final G2, reprise du 02/12/2026 (Pytheas `chantiers\recette` main 30db0fe, Phileas `chantiers\recette_phileas` ba394f4, monde E `paquet.json` version 0fc43c5735c4)

Ports 47960/47961, un serveur et une fenêtre à la fois, PC chargé (aucune cadence mesurée). Tous les serveurs lancés avec `--enregistrements <scratchpad>\g2\enreg` (sept séances, toutes dans ce dossier ; rien écrit dans `Pytheas\enregistrements`). Scripts : scratchpad `...\336006df4e0be72a\...\scratchpad\g2` (`t5.py` contacts, `t6.py` chenal, `pilote.gd`, `pi.gd`). Captures `captures\recette_main\mf_g2_*`. L'ancien journal du 29/11 est remplacé par celui-ci. Rien modifié, rien commité.

| Point | Verdict | Preuve |
|---|---|---|
| 3. Contact HBF-PORTE-0001 et PDM-PORTE-0001 forcées | passé | épaisseurs lues : 10 m et 3 m (fichier). 0,3 m/s : repoussé (u min −0,137 / −0,136), pas de figeage ; 0,5 m/s : figé « ouvrage » à d(O) = −15,0 / −11,49 m (= −(10 + e/2)), u = 0 ; levée : passe (d > 14 m, u min 0,44) |
| 3. Pavé gris, forcée / levée, `tout_en_un` et `vue3d` | passé | nœud `visible` et dans l'arbre = true forcée, false levée (deux rôles, deux portes) ; captures `p1e_tout_contact`, `p2a_vue3d`, `p2b_tout` (pavé en travers du sas), `p2c_vue3d_contact`, `p1f_vue3d_levee`, `p2d_tout_levee` |
| 3. Forçage au poste instructeur (clic réel sur la case) | passé | `ouverte=false forcee=true` puis levée ; captures `p3_instr_*` |
| 3. Tancarville Sud HBF-PORTE-0006 | passé | forcée fermée, 0,5 m/s : aucun contact, aucun figeage, passe (d > 14 m, u min 0,458, 75 s). Contrairement au 28 et 29/11, plus d'échouage devant la porte |
| 4. Marée `tout_en_un` (passerelle) = `vue3d` | passé | PM : 7,94 / 7,94 aux trois instants, serveur (`maree_monde`, ZH −4,79) 7,938 ; BM : 0,96 / 0,96, serveur 0,958 ; pavés visibles à BM, invisibles à PM dans les deux rôles |
| 4. Brume locale de l'instructeur | passé | visibilité 690 / 690 / 689 m dans `tout_en_un` et `vue3d` (hors zone 92 600 m ; 690 et non 500 m : raccord de bordure, `champs.py` 86-101) ; capture `m_brume_*` |
| 7. Carte instructeur : « triangulation failed » | **défaut** | 7 × « Invalid polygon data, triangulation failed » au stderr dans la séquence zoom molette / déplacement navire hors champ (`log\i_carte.err`) ; 0 sur la séquence vecteur (`i_vect`) |
| 7. Navire hors champ, vecteur vitesse et coque | passé (sauf défaut ci-dessus) | zoom 0,0026 à 19 px/m, centre déplacé à (−749 485 ; −921 894), navire hors champ, zoom dans cet état sans plantage ; 0 SCRIPT ERROR ; `p7_vecteur_0_6`, `p7_vecteur_2_0` (coque, vecteur), `p7_carte_hors_champ*` |
| A. Porte d'écluse à mâts cotés : cotes | passé | mâts avec z : HBF-PORTE-0002 z = 30,41 (feux à 28,91 / 27,41 / 25,91), PDM-PORTE-0001 z = 36,58 (35,08 / 33,58 / 32,08), relevés dans la vue (`PILOTE MAT`) : position Godot y = cote − (marée + zh) = cote − 3,14 à PM, soit exactement la cote du fichier au-dessus du niveau d'eau. Cote du fichier = cote sourcée du journal `portes_epaisseur.md` (PDM : sol LiDAR 4,58 + VERLEN 32 ; HBF-0002 : pic MNS) ; maître S-57 (gpkg) non relu ici |
| B. Chenal de l'avant-port Sud de Tancarville : 3D | passé | navire posé à 629 900 / 470 771 (axe du chenal), flottant, vue `vue3d` en eau (`t1_chenal_vue3d`), `tout_en_un` à 629 700 (`t2_chenal_tout`) ; plus d'échouage |
| B. Carte S-57 de l'instructeur sur le chenal | passé | `t3_carte_tancarville_0_3/0_8/2_0` : chenal en eau jusqu'à l'écluse, sondes et isobathes ; navire posé sur la bande « assèche » à 629 700 (flotte à PM) |
| B. Sondeur contre carte | à voir (écart à 1 point sur 5) | sondeur `etat.sondes` à t = 400 s (PM) converti en profondeur sous ZH (fond NM = niveau maree_monde − sonde ; ZH −4,79) : 629 900 → 1,68 m (carte DEPARE 0–2 : ok) ; 629 700 → −3,51, 629 650 → −1,27, 629 610 → −0,76 (carte −8,2–0 : ok) ; **630 150 → 3,92 m contre carte 0–2 m (écart ≥ 1,9 m)** |

## Défauts
1. Phileas `instructeur/regards_vues.gd:43` (`draw_colored_polygon(points, …)` du cône de vue) : 7 erreurs « triangulation failed » sur la carte déplacée hors champ à échelle 0,0026 px/m. Cause probable : à grande distance de l'écran, `origine + (bout - origine).normalized() * LONGUEUR` donne des points confondus (polygone sans surface) ; aucune garde. Absent au run du 29/11 (87a1b39). Rendu tout de suite à `main`.
2. (mineur, à voir) sonde de la carte contre sondeur à 630 150 / 470 795 (axe amont du chenal) : 3,92 m sous ZH au sondeur, bande DEPARE 0–2 m à la carte. Cause non cherchée dans `derives.py` (bande dérivée d'une grille plus grossière ?).
3. (information) le fiche `tancarville.md` du 30/11 prévoit un canal à 3,5 m et un chenal à 3,0 m ; fonds mesurés ici : −8,7 à −4,0 m NM le long du chenal, aucune valeur de 3,0 m lisible au sondeur.

## Non vérifié
Rendu réel des mâts de jour comme de nuit à l'écran (feux colorés vus sur `m1_pdm_vue3d`, pas les hauteurs en pixels) ; cote des mâts contre le gpkg du maître ; carte S-57 à BM ; Tancarville avant-port Nord ; mesure de cadence.

## Processus
Serveurs : 25344 (premier), puis un par cycle de marée (10448, 24168, 12480, 3944, et deux de brume dont 16992), nohup 12024 ; tous arrêtés par `taskkill /PID /T /F` ; client Python 6728 arrêté ; ports 47960/47961 libres. Godot tous sortis seuls (SORTIE=0). Les deux Godot 2132 et 15484 vus pendant le run sont ceux de G3 (port 47970), non touchés.

## Références
Utilisés : `recette_monde_final.md` (reprise du 02/12), `recette_commun.md`, `journal\recette_portes.md`, `recette_monde_final_g2.md` (29/11), `maree_etat_preuve.md`, `portes_epaisseur.md`, `mats_hauteur.md`, `tancarville.md`, `monde_canal_tancarville.md`, `poste\vue3d\decor_portes.gd`, `instructeur\regards_vues.gd`. Utiles : `docs/10_physique.md` § 5.8, `docs/30_monde.md` § 7.12, `docs/50_postes.md`.
