<!-- ETDEL © 2026 — journal bati_eau (agent monde_3d), compte rendu PARTIEL -->
# bati_eau : compte rendu partiel (rejeu en attente du signal)
- Changement : `outils/monde_3d/bati.py` : `PART_EAU_MAX = 0.5` (# ESTIME : vues de 3239, 15769, 15846, LHV-8544) et `plus_bas_a_terre` ; appelée pour `plus_bas` dans `construire` et pour la base des bâtiments posés (`sol_pose`). Sol = plus bas des points du pied à terre (> 0 m NM) si l'eau couvre au plus 50 % du pied, sinon tout le pied.
- Essai : `outils/monde_3d/essai_bati_eau.py` (20 % d'eau -> terre ; 99 % -> fond ; 50 % pile -> terre ; tout eau / tout terre inchangés) : ok.
- Étude rejouée sur rec2.pkl (embouchure, 55016 bâtiments construits) : 12 changent (3239 : -10,8 -> 3,7 m ; 2591 ; PDM-10208 ; 10393 ; 2583 ; LHV-1458 ; ...), 15769 inchangé (-19,39). Les autres : mêmes valeurs. seine_aval (RPJ-*) : 3239 et 2591 y sont les plus gros changements, posés sur la terre au lieu du fond.
- Vues (30 m de haut, avant/après) : `captures\monde_tuiles\bati_eau_{PDM-BUISGL-10208,PDM-BUISGL-10393,LHV-BUISGL-1458,PDM-BUISGL-15769}.png`. Pas de vue de 3239 : maître seine_aval absent de la copie.
- Commit : voir `git log` de chantier/bati_eau (une validation de code seule).
- Non fait, en attente du signal : rejeu du bâti des cinq zones (comparaison d'octets, liste des bâtiments changés avec sol avant/après) ; vues de 3239.
- Non vérifié : le rejeu réel de `construire` ; ma copie n'a pas de build\ (grilles) ; sol_pose appliqué à la base des posés non éprouvé par l'étude.
Références : monde_cadre_30_11.md ; bati_eau.md ; docs/30_monde.md.
