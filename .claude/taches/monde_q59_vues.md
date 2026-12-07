<!-- ETDEL © 2026 — tâche monde_q59_vues (agent monde_3d, lecture seule hors captures) -->
# Question 59 : trois vues avant/après pour ETDEL

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Après** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\monde`, monde d1f88e72cac4 (question 59 codée en c49d322).
- **Avant** : `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche`, monde 4bf48600e5cc. **Lecture seule** : c'est le monde distribué.
- Une preuve tourne sur `build\` : n'y écris rien et ne lance aucun outil de la chaîne. Tu ne fais que lire les `terrain.glb`, ou leur image de sol.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, avec `PYTHONPATH=.` depuis `chantiers\fusion_seine` si tu emploies ses outils (par exemple `outils/monde_recette/lire_glb`).
- **Réemploi** : regarde d'abord comment ont été faites les vues `captures\monde_tuiles\9_253_173_raccord_02_terrain_9_253_174_bord_nord_avant_apres.png` et `9_254_172_03_vue_de_haut_avec_voisines.png` (tâches `.claude\taches\monde_raccord_253_173.md` et `monde_base_254_172.md`, journaux correspondants). Refais pareil.

## À faire
Trois planches, chacune avec « avant » à gauche et « après » à droite, vue de haut sur la texture du sol (terre, estran, eau), à la même échelle :
1. **Polders de Flandre** : 9/259/171, avec 9/258/171 si elle tient dans la vue.
2. **Baie de Somme** : estran haut au-dessus de 3,15 m, tuiles 11/1032-1033/689-692.
3. **Vallée de l'Ouse** : 11/1024/687, avec 9/256/171 autour.

Fichiers : `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\q59_01_flandre_avant_apres.png`, `q59_02_baie_de_somme_avant_apres.png`, `q59_03_ouse_avant_apres.png`. Ce sont des vues de travail, sans texte explicatif dans l'image. Seuls figurent le nom de la tuile et les mots « avant » et « après ».

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_q59_vues.md`, 10 lignes au plus, références à la fin. Il donne :
- la méthode employée ;
- pour chaque planche, ce qui se voit, en une ligne ;
- ce qui n'a pas été vérifié.

Réponse finale en trois lignes.
