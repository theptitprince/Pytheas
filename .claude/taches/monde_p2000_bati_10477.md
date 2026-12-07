Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_contours_bassins_2.md` (PDM-BUISGL-15791, sorti par la règle du bâti) et `monde_ensm_port_2000.md`.

## Le constat
La recette du monde relève : « PDM-BUISGL-10477 : non construit, faîtage du maître à 3.90 m, sous le terrain du MNT maître (4.35 m) ».

## But
Dis pourquoi ce bâtiment n'a pas été traité comme 15791 : le MNT a-t-il changé sous lui avec l'édition 4, ou l'écart existait-il déjà ? Applique alors la règle du bâti que l'outil applique déjà (celle qui a sorti 15791), par l'outil et jamais à la main. Cherche aussi tout autre bâtiment des deux maîtres dans le même cas. Puis rejoue la chaîne de port_2000 jusqu'à `XX5P2000` et `XX4P2APP`, en édition 4, et refais la seconde passe de `derives` et `exporteur` : mêmes octets de cellule. Inscris l'écart au gel comme les autres. S'il touche aussi le Havre, fais de même pour le Havre.

**Contrôles** : toute la chaîne en code 0 ; une comparaison table par table avec l'état d'avant montre ce seul changement. Script `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\cmp.py`. Sauvegarde le maître dans ton scratchpad avant d'écrire.

**Fichiers** : `maitres/port_2000/` (et `le_havre/` s'il le faut), `[gels.admis]` des fiches, sorties de ces maîtres sous `build/`. Ni `grilles`, ni `monde`, ni `paquet`, ni la recette ; aucun commit. Un agent `monde_recette` modifie en même temps `outils/monde_recette/` : n'y touche pas. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance la chaîne en avant-plan et ne rends la main qu'une fois tout conclu, sans rien laisser tourner en arrière-plan.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_p2000_bati_10477.md`, 12 lignes au plus. Réponse finale : quatre lignes au plus, avec les md5 des cellules.
