Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, monde produit `build/monde/` (version 930221bf845e), lecture seule. Lis dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les comptes rendus `monde_controles_complets.md`, `monde_sol_departage.md`, `monde_urbanisme_visible_le_havre.md`, `monde_lidar_sainte_adresse.md`, `monde_horizon_au_maitre.md` et `monde_bati_niveaux.md`, et la question 35 de `docs/30_monde.md`.

## Où on en est
Dans `journal\monde_controles_complets\`, `controles.py` a tourné sur ce monde (`sortie_930221.txt`, `stash.pkl` à jour) :
- index, terrain, placements, habillage et sol sont verts ;
- ouvrages : 106 en écart à l'ancien découpage ;
- sol au seuil 0 : le_havre 346 points loin d'un bord sur 3 469, port_2000 2 037 sur 9 726.

`classer.py` a été coupé par un `timeout` de 20 min au début de la partie bâti. `classement.txt` n'a donc que les ouvrages : 41 rattachés, 53 neufs de l'édition 4 et **12 défauts possibles**, tous de classe « AUTRE cote seule » : LHV-LNDARE-0020 et 0022, PDM-LNDARE-0013, 0022, 0035, 0047, 0063, 0069, 0076 et 0077, PDM-SLCONS-0013 et 0026. Les écarts de cote vont jusqu'à 3,3 m, aux pieds des ouvrages sous l'eau.

`classer.py` ne connaît que l'édition 4 de 7673266. Depuis, le monde a reçu :
- le départage du sol sous dalle, « la plus basse des mailles à égalité » (`generer.sol`, patch `journal\monde_sol_departage\generer_departage_bas.patch`), qui change le terrain dessiné et les pieds des ouvrages ;
- l'urbanisme visible du Havre avec Sainte-Adresse, et le LiDAR HD étendu (`[relief].extensions`) ;
- les huit modèles de la ligne d'horizon et leurs exclusions de bâti ;
- les nœuds `corps` et `detail` du bâti.

## But : aucun changement aux outils ni au monde
1. Ajoute à `classer.py` les classes de ces changements. Pour le **départage**, recalcule la cote de chaque sommet en écart avec l'ancien code de `sol` (le patch à l'envers, en mémoire, sans toucher l'arbre). Un sommet dont l'écart disparaît avec l'ancien code se rattache au départage. Fais de même, si besoin, pour l'urbanisme, le MNT et le MNS étendus, et les modèles.
2. Relance `classer.py` en entier, sans `timeout`, en avant-plan : ouvrages, bâti et sol.
3. Rattache chaque écart, ouvrages, bâti et points de sol, à un changement. Liste à part tout écart qui ne se rattache à rien, comme **défaut**, avec sa position et une image s'il le faut dans `D:\CLAUDE_CODE\_SIMU\captures\monde_controles\`.

Ne modifie que `journal\monde_controles_complets\`. Aucun commit, rien sous `build/` ni dans le dépôt. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_urbanisme.md`, 15 lignes au plus. Réponse finale : cinq lignes au plus, les défauts d'abord.
