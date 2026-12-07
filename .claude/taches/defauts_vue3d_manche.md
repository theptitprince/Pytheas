<!-- ETDEL © 2026 — tâche : défauts de la vue 3D sur le monde manche, reproduction et diagnostic (27/11/2026) -->
# Vue 3D : gel au chargement du décor, plantage au dézoom à plusieurs vues — reproduire et diagnostiquer

Tu es l'agent `rendu3d` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`).

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas` (Phileas, branche `chantier/defauts_phileas`). Elle porte les correctifs de l'ECDIS (937226f, 1ebd741) : n'y touche pas. Rien ailleurs : ni `Phileas`, ni `Pytheas`, ni un autre chantier, ni `_SIMU_ESSAI`. Aucun commit, pas de `git stash`, aucun téléchargement. Sondes de diagnostic permises, toutes retirées à la fin. Ne touche pas à `%APPDATA%\Godot\app_userdata\Phileas\` : lance avec `--sans-reglages`.

## Ce qui est demandé : reproduire, mesurer, trouver la cause. Ne corrige rien.
1. **Gel de 1 à 2 s de la vue 3D au chargement du décor de `manche`** (`.claude\taches\journal\phileas_trafic_fluide.md`, lignes 100-118 et 153 : Δt d'image max 2,095 s et 1,053 s, chargement du décor 10,9 s). Mesure chaque image de plus de 100 ms pendant le chargement et ce qui s'y fait (tuile, niveau, placement, matériau, collision, `ResourceLoader`, `instantiate`, ajout à l'arbre, compilation de shaders…), avec la durée. La plus longue image et sa cause, fichier et ligne.
2. **Plusieurs vues 3D côte à côte : le dézoom plante** (`docs\50_postes.md` vers 691 ; `.claude\taches\journal\instructeur_0_30_0.md` ligne 63, piste : champ porté à la limite de la caméra, ou frustum décentré dégénéré quand `gauche` approche `droite`). Trouve comment Phileas ouvre plusieurs vues côte à côte (panorama, fenêtres secondaires, rôle `vue`…) et ce que fait le dézoom ; reproduis-le (hors écran si le dézoom peut être commandé par argument, sondes ou script ; sinon une passe avec petites fenêtres) ; la pile du plantage (`--verbose`, stderr de la console Godot) et la cause.

## Comment lancer (ports à toi : 47360/47361 ; 47300 est à ETDEL)
- Serveur, depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --port-tcp 47360 --port-udp 47361 --duree 150 --sans-journaux` (attendre `PRET`). Jamais `python` nu.
- Vue 3D : `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\defauts_phileas -- --serveur 127.0.0.1 --port-tcp 47360 --port-udp 47361 --navire propre --role vue3d --passerelle --mesure-ips --sans-reglages --quitter-apres 90`. Attention : en `--headless` le rendu n'est pas fait ; si le gel tient au rendu (shaders, téléversement GPU), une passe avec fenêtre (sans `--headless`, petite fenêtre) est nécessaire pour le mesurer.
- Le PC est partagé avec des chaînes lourdes : une seule passe Godot à la fois, au moins 3 passes par mesure, arrête tous tes processus par leur PID après chaque passe. Note les PID.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\defauts_vue3d_manche.md` (en-tête ETDEL, terminé par les références) : pour chacun des deux défauts, reproduit ou non (passes, configurations), la preuve (mesures, pile), la cause à la racine avec fichier et ligne, et le plus petit correctif complet que tu proposes (fichiers, lignes, sans le coder ; s'il y a deux voies de taille différente, les deux, avec ce que chacune change pour l'utilisateur). Sorties brutes dans un sous-dossier du scratchpad `C:\Users\Etienne\AppData\Local\Temp\claude\c11eb42b794eada2\29825be8-c224-4d83-b02f-ac235f286e11\scratchpad\vue3d\`. Réponds-moi en 15 lignes au plus.
