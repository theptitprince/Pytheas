<!-- ETDEL © 2026 — tâche monde_passe_editions (agent monde_s57) -->
# Passe des éditions après Antifer : question 66, le_havre éd. 5, base_bessin

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, tête 1b30771. Antifer et BLHG y sont fusionnés.
Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
Lis : `docs/30_monde.md`, questions 64 et 66 (closes), § 7.8.1 (éditions), § 7.4 (dérivés).

## À faire
1. **Question 66** dans `outils/monde_s57/derives.py` (ou dans le module qui pose les sondes), à la lettre de la décision :
   - une sonde dans tout carré de 3 600 m au moins à moitié en eau ;
   - la sonde toujours en eau, jamais à terre ni sur l'estran découvrant ;
   - sa valeur est le fond du monde à ce point, par la même loi que les autres sondes.
   Ajoute l'essai : un carré à 50 % d'eau reçoit une sonde, en eau.
2. **Régénère les dérivés et les cellules de toutes les fenêtres** dont la sortie change. La règle est la même pour toutes.
   - `le_havre` passe en **édition 5**, avec la question 64 (59fb4e3, déjà dans la copie) et la question 66 s'il y a lieu.
   - `base_bessin` est repris (question 64).
   - Toute autre cellule qui change prend l'édition suivante, selon le § 7.8.1.
   - Donne la liste des cellules changées. Mets à part celles qu'ETDEL a déjà relues dans OpenCPN (XX5LEHAV, Port 2000).
   - Deux passes aux mêmes octets pour chaque cellule changée.
3. **Limite connue à écrire** dans le journal : les sondes d'obstacle sont écrites en float32 (`navigation.py:407`, 11 obstacles sur 14, écart ≤ 6e-7 m). Elles ne sont pas corrigées : on ne réécrit pas des maîtres gelés pour moins d'un micron (orchestrateur général, 24/11/2026).
4. **Ne lance pas la chaîne du monde** : ni `grilles`, ni `monde`, ni `donnees_moteur`, ni `paquet --monde`, ni la recette ou la preuve du monde. `build\monde` est en cours de distribution, et l'orchestrateur la lance lui-même. Tu peux lancer `recette` et `relire` par zone.
5. **Commite** sur `chantier/3D`.
   - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
   - Le message commence par « Monde, travail en cours vers 0.29.0 — ».
   - Aucune mention d'outil ni Co-Authored-By. Pas de push.
   - Avant le commit : `grep '^code' config/zones/*.toml | sort | uniq -d` doit être vide.

Ne touche pas à `outils/monde_3d/generer.py` ni au contrôle du bâti : une autre tâche s'en charge en même temps.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_passe_editions.md` en entier, sans historique, terminé par les références. Il donne :
- les commits ;
- les cellules changées, avec leur édition, et celles relues par ETDEL à part ;
- le nombre de sondes ajoutées par cellule ;
- l'essai ;
- ce qui n'est pas fait ou pas vérifié.

Réponse finale : cinq lignes.
