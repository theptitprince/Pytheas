<!-- ETDEL © 2026 — tâche monde_preuve_pose_sol (diagnostic, lecture seule) -->
# Diagnostic : la preuve ne détecte plus « base posée décalée de 1 m vers le bas »

Tu tournes sans personne pour te répondre : ne pose aucune question. **Lecture seule** : tu n'écris que ton rapport. Ne lance aucun outil qui écrit dans `build\`. Ne relance ni la chaîne ni la recette du monde. La preuve travaille sur une copie : tu peux rejouer ce seul défaut si l'outil le permet sans écrire dans `build\`. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 5a7cdef. `build\` est celui de la chaîne du 25/11/2026 au soir.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Lecture seule aussi** : `chantiers\3D`, la référence où la preuve donnait 27 sur 27.

## Constat
La recette du monde est conforme (0 échec sur 458). La preuve (`outils.monde_recette.preuve --monde`) donne « Preuve INCOMPLETE : 1 défaut(s) non détecté(s) sur 27 » :
- `[MANQUE] base d'un bâtiment posé sur le sol 3D décalée de 1 m vers le bas (inscription comprise) → None : None`
- Le défaut symétrique, vers le haut, est détecté : « le_havre : Bâti collé ↔ maître : LHV-BUISGL-28119 : base posée à 73.47 m, sol 3D le plus bas le long des murs à 72.47 m ».

Toutes les preuves précédentes donnaient 27 sur 27, à chaque fusion dans `chantier/3D`. Depuis, la copie a reçu :
- l'estuaire de la Seine (gel 4) ;
- la voie ouest ;
- les portes de la marée ;
- les remarquables de l'estuaire et leurs variantes ;
- `recette.py` (commit 5a7cdef : chenal à sondes jugé d'un seul côté, contrôle « Cotes » seulement).
Le log complet est `C:\Users\Etienne\AppData\Local\Temp\claude\fbde629bfa256e7d\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\chaine_fusion.log`, à partir de la ligne « preuve --monde (23:58) ».

## Questions
1. Comment la preuve pose-t-elle ce défaut (`outils/monde_recette/preuve.py`) ? Quel bâtiment choisit-elle ? Pourquoi « → None : None » : aucun bâtiment trouvé, ou un bâtiment trouvé mais pas de détection ?
2. Qu'est-ce qui a changé depuis `chantier/3D` et explique le manque : le choix du bâtiment, le sol 3D sous lui, une inscription `pose_sol`, ou le commit 5a7cdef ?
3. Est-ce un trou de la recette (un défaut réel qui passerait), ou de la preuve (aucun bâtiment ne convient pour poser ce défaut) ?
4. Quelle correction proposes-tu, et dans quel fichier ? Dis aussi quels octets changeraient : seules les sorties de recette et de preuve devraient changer.

## Rapport
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_preuve_pose_sol.md` :
- 20 lignes au plus ;
- chemins `fichier:ligne` ;
- références à la fin.

Réponse finale en trois lignes.
