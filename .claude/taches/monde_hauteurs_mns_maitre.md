Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 8cf437b). Lis dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les comptes rendus `monde_toits_pointes.md`, `monde_lidar_sainte_adresse.md` et `monde_urbanisme_visible_le_havre.md`.

## Constat
La BD TOPO donne à certains bâtiments des hauteurs fausses. Elle les mesure par corrélation d'images : dans l'ombre d'une tour, une annexe basse reçoit les cotes de la tour. LHV-BUISGL-2358 est une annexe de 6,5 m au MNS, mais la BD TOPO lui donne 18,6 m à l'égout et 37,6 m au faîtage. Même défaut pour PDM-BUISGL-10980 (MNS 8,6 m, BD TOPO 37,6 m), et pour LHV-BUISGL-2369 à 2371, corrigés aujourd'hui à la main par `[terre.bati.hauteurs]`.

Décision de l'orchestrateur : **le maître porte la mesure**. Les hauteurs se corrigent donc dans le maître, par l'outil, et non à la construction 3D. La cellule et le modèle 3D les reçoivent ensuite.

## But
1. Dans l'outil du bâti des maîtres (`outils/monde_s57/bati.py` ou `terre.py`, là où les hauteurs se mesurent déjà sur le MNS), pour tout bâtiment couvert par le MNS du LiDAR HD : si le faîtage de la BD TOPO dépasse de plus de 3 m le 95e centile du MNS sous le cœur de l'emprise (`# ESTIME`, avec sa raison), prends le faîtage et l'égout au MNS. Faîtage : ce centile. Égout : une mesure robuste du MNS au bord de l'emprise, ou une règle que tu justifies. Ni l'un ni l'autre ne descend sous le sol. Inscris chaque bâtiment corrigé dans un registre, avec son motif et les deux valeurs, avant et après.
2. Les entrées faites à la main de `[terre.bati.hauteurs]` qui deviennent inutiles : dis lesquelles, et retire-les si l'outil donne la même chose à 0,5 m près.
3. Compte les bâtiments corrigés, dans les deux maîtres et par tranche d'écart, avec dix exemples à vérifier sur la BD ORTHO et le MNS. Les vignettes vont dans `D:\CLAUDE_CODE\_SIMU\captures\monde_hauteurs_mns\`.
4. Lance la chaîne des deux maîtres jusqu'aux cellules, en **édition 4**, avec deux passes aux mêmes octets. Fais la comparaison table par table avec l'état d'avant : seuls les `HEIGHT` des bâtiments corrigés doivent changer. Sauvegarde les maîtres avant d'écrire.

**Fichiers** : `outils/monde_s57/`, fiches et maîtres du Havre et de Port 2000, sorties de ces maîtres sous `build/`. Un agent `monde_3d` modifie en même temps `outils/monde_3d/bati.py` et `bati_enrichi.py`, et un agent `monde_recette` modifie `outils/monde_recette/` : n'y touche pas. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_hauteurs_mns_maitre.md`, 12 lignes au plus. Réponse finale : cinq lignes au plus, avec les md5 des cellules.
