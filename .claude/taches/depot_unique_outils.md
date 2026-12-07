<!-- ETDEL © 2026 — tâche depot_unique_outils, 07/12/2026 -->
# depot_unique_outils : chantiers, anciennes zones, notice de reprise

## Contexte (décisions d'ETDEL, 07/12/2026)
- Un seul dépôt git : `D:\CLAUDE_CODE\_SIMU` (GitHub privé `theptitprince/Pytheas`), branche `main`. Deux projets : `Pytheas` et `Phileas`. À la racine : `docs\`, `.claude\`, `CLAUDE.md`, `LISEZMOI.md`, `chantier.py`, `nouveau_chantier.bat`. Hors dépôt (ignorés) : `chantiers\`, `captures\`, `outils\`, `Gnomon\` (son propre dépôt).
- Désormais versionnés : les tests, les modèles de navires importés (`navires\*\modele_importe.glb`, `manifeste.json`, vues), `modeles_tiers\`, le monde produit `Pytheas\monde\manche` et la zone `essai`, la mémoire des sessions (`.claude\memoire\`).
- La production du monde est dans `Pytheas\monde_production` (un autre agent s'en occupe : ne pas y toucher). Ses sources sont dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\`.
- But : l'ordinateur peut être effacé ; on reprend le travail sur un autre avec un clone de GitHub (plus le dossier de sauvegarde pour refaire le monde).
- ETDEL ne garde que le monde récent (`manche`) : les zones à l'ancien découpage `le_havre` et `port_2000` disparaissent. La zone fictive `essai` reste (banc et tests).

## À faire
1. **Chantiers** (`chantier.py`, `nouveau_chantier.bat`) : une copie de travail est maintenant une copie du dépôt unique entier (`git worktree` de `_SIMU`, dans `_SIMU\chantiers\<nom>`, branche `chantier/<nom>`). Garder les liens vers ce qui n'est pas versionné et se partage (`Pytheas\.venv`, `Pytheas\enregistrements`, `Pytheas\config_locale.toml`, `Pytheas\monde_production\.venv` et `build` s'il le faut) ; retirer les liens devenus inutiles (navires, `modeles_tiers`, `.claude`, paquets de zone). `retirer` retire toujours les liens d'abord et refuse s'il reste du travail. Vérifier par un chantier d'essai créé puis retiré.
2. **Anciennes zones** : retirer `le_havre` et `port_2000` partout où elles sont nommées comme zones jouables — `Pytheas\monde\le_havre`, `Pytheas\monde\port_2000` (dossiers à supprimer), scénarios du banc et de la bibliothèque, tests, `installation\construire.ps1` et `.bat`, lanceur, Phileas. Un scénario ou un test qui ne vaut que pour ces zones est supprimé ; s'il a un équivalent utile sur `manche`, le dire au lieu de l'inventer. Les maîtres `le_havre` et `port_2000` de `monde_production` ne sont pas concernés (ils composent le monde `manche`). Lister d'abord tout ce qui est touché.
3. **Reprise sur un ordinateur neuf** : `REPRISE.md` à la racine (français), pas à pas et vérifiable : cloner, installer (Python, Godot figé, dépendances, import Godot), reposer la mémoire des sessions (`.claude\memoire\` vers le dossier de mémoire de l'outil), Blender, JDK et SDK Android (`outils\`, versions de `config\machine_reference.toml`), lancer les tests, construire le dossier d'essai, et ce qu'il faut de plus pour refaire le monde (dossier de sauvegarde). Mettre `LISEZMOI.md` d'accord avec la nouvelle arborescence. Vérifier que `installation\installer_dependances.bat` et `construire.bat` marchent encore tels quels à la nouvelle place ; corriger ce qui casse.
4. **`.gitignore`** : relire les trois (`_SIMU`, `Pytheas`, `Phileas`) contre ce qui est sur le disque ; signaler tout fichier utile à la reprise encore ignoré, et tout fichier lourd ou inutile suivi.

## Vérifications
- Suite de Pytheas entière depuis `Pytheas` : `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -rfEs` — donner passés, échecs, sautés et pourquoi. Référence avant la tâche : 2879 passés, 13 xfail, 1 sauté.
- `installation\construire.bat sans_pause` **n'est pas lancé** (le dossier d'essai sert à ETDEL) : relire seulement, et dire ce qui changerait.
- Démarrage du serveur sur `manche` et sur `essai`, quelques secondes, hors écran.

## Règles
- Ne pas toucher `Pytheas\monde_production\**`, `docs\`, `CLAUDE.md`, `captures\` : le signaler.
- **Aucune commande git qui écrit** dans `_SIMU` (`add`, `commit`, `stash`, `checkout`, `restore`), sauf `git worktree add/remove` pour l'essai du chantier : l'orchestrateur relit et commite.
- Jamais `python` nu. Ne rien supprimer dans `D:\CLAUDE_CODE\_SIMU_ESSAI`. Ne rien pousser.
- `.bat` en ASCII pur avec « ETDEL (c) 2026 - <rôle> » ; ailleurs « ETDEL © 2026 — <rôle> ». Aucun fichier ne nomme l'outil de développement ni le prénom de l'utilisateur.

## Rapport
`.claude\taches\journal\depot_unique_outils.md`, court : fichiers changés ou supprimés, vérifications avec leur sortie, non vérifié, questions. Terminé par une liste de références.
