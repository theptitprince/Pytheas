Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_maitre.md` (le MuMa entré au maître du Havre aujourd'hui) et `monde_contours_bassins_2.md` (édition 4 de port_2000, faite aujourd'hui).

## But
L'ENSM est dans le patch de port_2000, pas du Havre. Fais pour elle à port_2000 ce qui vient d'être fait pour le MuMa au Havre, **dans la même édition 4** (ses cellules ne sont livrées nulle part) : un `[[terre.ajouts]]` `BUISGL_P`, `CONVIS = 2`, modèle `ensm_le_havre` ; le bâtiment PDM-BUISGL-15518 qu'il remplace exclu par `[terre.bati.exclus]` (le_havre l'exclut déjà de son côté) ; ôte les deux clés provisoires de `[terre.non_repris]` de `port_2000.toml` et de le_havre si elles n'ont plus d'objet ; ôte l'entrée de portique de l'ENSM de `[habillage]` de `le_havre.toml` (une seule pose, celle de l'objet du maître, comme le MuMa). Puis la chaîne de port_2000 jusqu'à `XX5P2000` et `XX4P2APP`, édition 4.

**Contrôles** : toute la chaîne de port_2000 en code 0 (comme au compte rendu des contours), seconde passe de `derives` et `exporteur` aux mêmes octets de cellule ; `terre` le_havre toujours en code 0 ; comparaison table par table du maître de port_2000 à son état d'avant : rien d'autre ne change.

**Fichiers** : `config/zones/port_2000.toml`, `le_havre.toml` (`[habillage]` de l'ENSM et `[terre.non_repris]` seulement), `maitres/port_2000/`, sorties de port_2000 sous `build/`. Pas `terre.py` sauf nécessité dite. Ni `grilles`, ni `monde`, ni `paquet`, ni recette ; aucun commit, aucun téléchargement. Un agent `monde_3d` travaille en même temps sur `banque/catalogue.json` et `outils/monde_3d/` : n'y touche pas. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Sauvegarde du maître dans ton scratchpad avant d'écrire.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_ensm_port_2000.md`, 15 lignes au plus. Réponse finale : cinq lignes au plus, dont l'identifiant de l'objet et la cote d'origine du modèle qu'il faudrait au catalogue si la pose 3D en dépend.
