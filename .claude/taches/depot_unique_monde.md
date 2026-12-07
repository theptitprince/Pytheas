<!-- ETDEL © 2026 — tâche depot_unique_monde (agent monde_socle), 07/12/2026 -->
# depot_unique_monde : la production du monde dans le dépôt unique

## Contexte (décisions d'ETDEL, 07/12/2026)
- Un seul dépôt git : `D:\CLAUDE_CODE\_SIMU` (GitHub privé `theptitprince/Pytheas`). Deux projets : `Pytheas` et `Phileas`.
- L'ancien projet Monde est maintenant `Pytheas\monde_production` (c'est l'ancienne copie `chantiers\fusion_seine`, tête 0bd736e, avec son `build\` et ses MNT de base). `_SIMU\Monde` et tous les `chantiers\<nom>` n'existent plus.
- Les sources ne sont plus dans le dépôt : `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde\` (`etdel`, `telechargements`, `sketchup`, `releves_amers`, `bibliotheque_3d_ancienne`, `reprises`). Seul `Pytheas\monde_production\sources\registre.csv` reste versionné.
- But : l'ordinateur peut être effacé ; on reprend avec un clone de GitHub, plus le dossier de sauvegarde reposé à côté de `_SIMU`.
- Le monde produit distribué est versionné : `Pytheas\monde\manche` (version 0fc43c5735c4).

## À faire, dans `Pytheas\monde_production` seulement
1. **Racine des sources** (`outils/chemins.py`) : variable d'environnement `SIMU_SOURCES` si elle existe, sinon `<racine du dépôt _SIMU>\..\_SAUVEGARDE_SOURCES_SIMU\sources_monde`. Message clair si le dossier manque. Plus aucune lecture de `_SIMU\Monde\sources`.
2. **Entrées prises ailleurs**, déjà recopiées dans `sources_monde\reprises\` : les faire lire là, par la racine des sources, et les inscrire au registre.
   - `config/zones/havre_bassins.toml` l. 1312–1313 : `../../captures/monde_havre_bassins/rastermarine` et `rastermarine_9` → `reprises\rastermarine_havre_bassins`, `reprises\rastermarine_9_havre_bassins`.
   - `config/zones/seine_estuaire.toml` l. 297 : `../../chantiers/3D/build/banque_neufs_seine` → `reprises\banque_neufs_seine`.
   - `config/zones/seine_estuaire.toml` l. 992 : `../../chantiers/seine/build/carte_shom/seine_estuaire` → `reprises\carte_shom_seine_estuaire`.
3. **Tout autre chemin qui sort de `monde_production`** : les chercher tous (`Monde`, `chantiers`, `geo_monde`, `fusion_seine`, `captures`, `outils\blender`, `parents[n]`, chemins absolus, distribution vers `Pytheas\monde\manche`) et les corriger pour la nouvelle place. `requirements.txt` : le module géo vient de Pytheas du même dépôt (`..`), plus de `chantiers\geo_monde`. L'environnement `monde_production\.venv` a été déplacé (il était dans `_SIMU\Monde`) et pointait sur `chantiers\geo_monde`, qui n'existe plus : le remettre en état de marche et dire la commande exacte qui le refait de zéro.
4. **Registre** : pour chacun des jeux, dire s'il se retélécharge par script, par une marche à suivre écrite, ou pas du tout (données d'ETDEL). Lister ceux qui n'ont ni script ni marche à suivre. Ne rien télécharger.
5. **`D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md`** : ce que contient le dossier, à quoi il sert, où le reposer sur un autre ordinateur, ce qui se retélécharge et ce qui ne se retrouve nulle part ailleurs (données d'ETDEL). Dire si `bibliotheque_3d_ancienne` sert encore à un outil ; sinon le signaler, sans le supprimer.

## Vérifications
- Les commandes légères seulement : essais unitaires des outils (`essai_derives`, etc.), contrôle du paquet, un outil qui lit les sources et un qui lit chacune des quatre reprises. **Pas la chaîne entière** (des heures).
- Dire ce qu'une preuve complète demanderait, et la commande de la chaîne entière à la nouvelle place.

## Règles
- Ne modifier que `Pytheas\monde_production\**` et le `LISEZMOI.md` du dossier de sauvegarde. Rien dans `Pytheas\monde\`, `docs\`, `CLAUDE.md`, ni ailleurs : le signaler.
- **Aucune commande git qui écrit** (`add`, `commit`, `stash`, `checkout`, `restore`) : l'orchestrateur relit et commite. D'autres agents travaillent dans le même dépôt sur d'autres fichiers.
- Ne rien supprimer dans `build\` ni dans le dossier de sauvegarde. Jamais `python` nu : `monde_production\.venv\Scripts\python.exe`.
- En-tête « ETDEL © 2026 — <rôle> » sur tout fichier créé. Rien d'inventé.

## Rapport
`.claude\taches\journal\depot_unique_monde.md`, court : fichiers changés, vérifications passées avec leur sortie, ce qui n'a pas été vérifié, questions. Terminé par une liste de références.
