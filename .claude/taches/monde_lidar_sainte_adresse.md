Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `monde_bati_niveaux.md`, `monde_urbanisme_visible_le_havre.md` et `monde_contours_bassins_2.md` (extension « nord » du LiDAR HD par `[relief].extensions`) dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`.

## But
1. **LiDAR HD de Sainte-Adresse.** 1 008 bâtiments vus de l'eau, dans l'urbanisme visible du Havre (Sainte-Adresse surtout), sont hors du LiDAR HD téléchargé : ils n'ont ni forme de toit ni cote mesurée. Étends le LiDAR HD du Havre à toute l'emprise de l'urbanisme (`[terre.bati].urbanisme` de la fiche) par `[relief].extensions` et `telecharger_lidar`, comme pour l'extension « nord ». Le téléchargement du LiDAR HD de l'IGN relève de l'accord permanent d'ETDEL : sans compte, inscrit au registre. Donne la taille avant de lancer, mais n'attends pas de réponse. Vérifie que le MNT maître dans le contour d'eau ne change pas, au bit près ; s'il change, dis où et pourquoi, et ne l'accepte que s'il vient de dalles nouvelles hors du contour. Vérifie aussi que les hauteurs du bâti de l'urbanisme se reprennent sur le MNS neuf quand l'outil du bâti les mesure.
2. **PDM-BUISGL-12658** : son faîtage passe sous le sol du monde. Exclus-le par la fiche de Port 2000, avec son motif, comme 10477.
3. Lance la chaîne des deux maîtres jusqu'aux cellules, toujours en édition 4, avec deux passes aux mêmes octets. Fais la comparaison table par table avec l'état d'avant (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\cmp.py`). Sauvegarde les maîtres avant d'écrire.

**Fichiers** : fiches et maîtres du Havre et de Port 2000, `sources/registre.csv`, `outils/monde_s57/` s'il le faut, sorties de ces maîtres sous `build/`. Ne touche pas `outils/monde_3d/`, `outils/monde_recette/` ni `banque/`. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_lidar_sainte_adresse.md`, 12 lignes au plus. Réponse finale : cinq lignes, avec les md5 des cellules.
