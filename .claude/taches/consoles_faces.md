<!-- ETDEL © 2026 — tâche : consoles de passerelle sans faces coplanaires à l'import (27/11/2026) -->
# Consoles de passerelle : faces coplanaires et doublons retirés à l'import

Tu es l'agent `navires` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\navires.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et `docs\40_navires.md`). Diagnostic : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md`, section 3 (pupitre de l'E-Flexer qui clignote : 361 paires de faces coplanaires de même sens dans le modèle reçu `integrated_navigation_system`, images d'écran posées sur le boîtier, écrans en double, écran éteint rendu double face ; souris ouverte par la décimation). Scripts d'analyse du diagnostic : `C:\Users\Etienne\AppData\Local\Temp\claude\c11eb42b794eada2\29825be8-c224-4d83-b02f-ac235f286e11\scratchpad\pupitre\`.

## Copie de travail, la seule où tu écris du code
`D:\CLAUDE_CODE\_SIMU\chantiers\consoles_faces` (Pytheas, branche `chantier/consoles_faces`, depuis `main` 176a7cc). Délégation : `pytheas/outils/importer_modele.py`, fonction `importer_console` et ce qu'elle appelle. Rien d'autre. Aucun commit, pas de `git stash`, aucun téléchargement. Jamais `python` nu : `.venv\Scripts\python.exe` depuis la racine de la copie, `PYTHONPATH` fixé à la copie, `pytheas.__file__` contrôlé.

**Attention, données partagées** : `modeles_tiers\` du chantier est une jonction vers celui de `Pytheas` (`main`, et source du dossier d'essai). N'écris **jamais** dans `modeles_tiers\passerelles\` : le modèle reçu (`.zip`, `source.toml`) reste intact et les `console.glb` en place ne changent pas avant la fusion. Pour produire : copie `modeles_tiers\passerelles\` dans `C:\Users\Etienne\AppData\Local\Temp\claude\c11eb42b794eada2\29825be8-c224-4d83-b02f-ac235f286e11\scratchpad\consoles\modeles_tiers\passerelles\` et lance l'import en pointant le dossier des modèles sur cette copie (par `DOSSIER_MODELES` modifié dans un petit script d'appel au scratchpad, pas par une option ajoutée à l'outil).

## À faire, règles générales valables pour toute console
1. Faces coplanaires recouvertes par un écran : retirées (la face du boîtier sous l'image d'écran).
2. Doublons exacts (mêmes sommets, même sens) : retirés.
3. Écran éteint : simple face.
4. Souris : par le réglage `retirer_pieces` déjà présent si elle s'y prête ; sinon sortie de la décimation. Pas de troisième mécanisme. Dis ce qui fait son blanc.
Le plus petit changement ; aucun cas particulier pour une console ; tolérances commentées (`# ESTIME` avec la méthode).

## Preuve
- Import de **toutes** les consoles (`integrated_navigation_system`, `integrated_navigation_system_court`, `ships_driving_systems_2`) dans la copie du scratchpad : pour chacune, nombre de paires coplanaires de même sens et de doublons avant (le `console.glb` en place) et après, triangles avant/après, et si elle change.
- Captures avant/après de l'E-Flexer, mêmes angles que celles du diagnostic (`D:\CLAUDE_CODE\_SIMU\captures\pupitre_clignotement\rendu3d_regard_*.png`, `rendu3d_plongee_*.png`), rangées dans ce même dossier (`navires_avant_*.png`, `navires_apres_*.png`). Pour l'« après », Phileas lit les consoles d'abord dans les racines de la variable d'environnement `PYTHEAS_MODELES_TIERS` (`navires3d/modele_tiers.gd`, `dossiers()`) : pointe-la sur la copie du scratchpad pour ce seul processus. Phileas : `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` en lecture seule (n'y écris rien), serveur Pytheas `main`, `manche_eflexer_maquette.toml`, ports 47370/47371 (47300 est à ETDEL ; 47360 à une autre tâche). Un seul Godot de ta part à la fois, et pas pendant qu'un autre Godot de `chantiers\defauts_phileas` fait un essai de mesure (vérifie les processus avant) ; tous tes processus arrêtés par PID.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\consoles_faces.md` (en-tête ETDEL, terminé par les références) : changement (fichier, lignes), tableau par console, captures, `git diff --stat`, chemin des `console.glb` produits. Réponds-moi en 10 lignes au plus.
