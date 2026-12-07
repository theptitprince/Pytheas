<!-- ETDEL © 2026 — tâche monde_plans_eau_havre (agent monde_s57) -->
# Plans d'eau du Havre : canal de Tancarville, porte de Tancarville, scission de PDM-PLANS-0001

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`. havre_bassins (rang 101) et l'extrême nord y sont fusionnés.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **À lire** :
  - `docs/30_monde.md`, question 65 (close) et § 7.6.6 (plans d'eau) ;
  - la fiche `config/zones/havre_bassins.toml` et le journal `.claude\taches\journal\monde_havre_bassins.md` ;
  - la fiche `config/zones/port_2000.toml`.

## Format accordé avec l'orchestrateur de la marée (24/11/2026)
L'outil `maree_cours_eau.py` lit les `[[plans_eau]]` (clé `zone`) et les `[[portes]]` des fiches, et la couche `plans_eau` du maître. Les id doivent être identiques entre la fiche et la couche.
- Une porte : `id`, `segment` d'un bajoyer à l'autre en Lambert, `entre = [plan, plan ou "mer"]`, `mats` facultatifs avec leur source.
- Un plan « ecluse » doit atteindre au moins une porte « mer » par le graphe des `entre`. Tout id cité dans `entre` doit exister au monde.
- Le milieu d'une porte « mer » doit tomber dans l'eau de la marée du monde : la grille de 1 500 m ou les nœuds de `fleuves.json`.

## À faire
1. **Canal de Tancarville** : `prolongement` de HBF-PLANS-0001 devient un polygone en Lambert, de la même forme que `zone`.
   - Prends-le dans le contour d'eau du canal au niveau 13 de la zone, de la jonction avec HBF jusqu'à l'écluse de Tancarville.
   - Cite la source en commentaire.
   - Il ne recouvre ni `zone` ni aucun autre plan.
2. **Porte de Tancarville** : `HBF-PORTE-0005`, `entre = ["HBF-PLANS-0001", "mer"]`, avec son segment en Lambert et sa source (OSM ou LiDAR HD, déjà sur le disque).
   - Vérifie que son milieu tombe dans l'eau de `fleuves.json`, dans la Seine.
3. **Scission de PDM-PLANS-0001** dans `port_2000`, selon la question 65 :
   - PDM-PLANS-0001 garde Bellot et l'Eure ;
   - le sas Quinette devient PDM-PLANS-0002, le sas de la Citadelle PDM-PLANS-0003 ;
   - fiche `[[plans_eau]]` et `[[portes]]`, couche `plans_eau` du maître, avec les mêmes id ;
   - correspondance au journal des écarts ;
   - `port_2000` est en édition 5 depuis la question 66. Si la cellule change, dis pourquoi (elle ne devrait pas : les plans d'eau ne sont pas dans la cellule).
4. **Contrôle** :
   - tout id cité dans `entre` existe ;
   - chaque plan « ecluse » atteint une porte « mer » ;
   - aucune surface d'eau dans deux plans ;
   - `recette --zone` pour `havre_bassins` et `port_2000` ;
   - deux passes aux mêmes octets pour les maîtres et cellules touchés.
5. **Ne lance pas la chaîne du monde** : ni `grilles`, ni `monde`, ni `donnees_moteur`, ni `paquet --monde`. L'orchestrateur la lance.
6. **Commite** sur `chantier/3D` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil ni Co-Authored-By ; pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_plans_eau_havre.md` en entier, terminé par les références. Réponse finale : quatre lignes.
