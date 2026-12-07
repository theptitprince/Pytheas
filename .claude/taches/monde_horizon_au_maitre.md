Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `monde_modeles_horizon.md`, `monde_urbanisme_visible_le_havre.md`, `monde_muma_ensm_maitre.md` et `monde_ensm_port_2000.md` dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`.

## But 1 : les huit modèles de la ligne d'horizon aux maîtres
Les huit modèles sont faits, dans `build/banque_neufs/` (`.glb`, fiche `.json`, `catalogue_ajouts.json`) : Horizon 360°, Docks Vauban, Haropa, CMA CGM, cathédrale, Cloche des Dockers, terminal croisières, Siemens Gamesa.

Fais pour eux ce qui a été fait pour le MuMa et l'ENSM :
- entrée dans `banque/remarquables/` (fiche versionnée à côté du `.glb`) et au catalogue, cote d'origine au seul `charte.origine_ign69_m` ;
- entrée au maître de son patch par `[[terre.ajouts]]`, `BUISGL_P`, `CONVIS = 2` (l'ENSM était dans le patch de port_2000, pas du Havre : vérifie le patch de chacun) ;
- bâti de la BD TOPO qu'il recouvre exclu dans **les deux** maîtres, avec le motif « déjà dans le modèle <nom> ». Rien ne doit être construit deux fois ni sous un modèle ; vérifie-le avec `cmp.py` et en plan.

Puis lance la chaîne des deux maîtres jusqu'aux cellules, avec deux passes aux mêmes octets.

## But 2 : LHV-RADRFL-0002
`navigation --ecraser` du Havre le perd, avec ou sans les amers neufs : c'est une dérive antérieure, de cause non trouvée. Trouve la cause, corrige-la par l'outil ou la fiche, jamais à la main, et vérifie que le maître le garde.

## Édition
Les cellules restent en **édition 4**, décision de l'orchestrateur : l'édition 4 n'est livrée nulle part avant la bascule. Les amers hors du patch entrent à la cellule, comme l'agent de l'urbanisme l'a fait. Vérifie que la couverture (`M_COVR`) et les raccords avec les autres cellules restent justes.

**Contrôles** : toute la chaîne des deux maîtres en code 0, sauf les six estrans connus du Havre à `releve_carte --cellule`. Comparaison table par table avec l'état d'avant : seuls les ajouts, les exclusions et les ids changent, plus RADRFL-0002 s'il revient. Sauvegarde les maîtres avant d'écrire.

**Fichiers** : fiches et maîtres du Havre et de Port 2000, `banque/remarquables/`, `banque/catalogue.json`, `outils/monde_s57/` s'il le faut, sorties de ces maîtres sous `build/`. Un agent `monde_3d` modifie en même temps `outils/monde_3d/` et `outils/monde_recette/` : n'y touche pas. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_horizon_au_maitre.md`, 15 lignes au plus. Réponse finale : six lignes au plus, avec les md5 des cellules.
