<!-- ETDEL © 2026 — tâche monde_portes_cles (agent monde_socle) -->
# Portes d'écluse : clés cabine, epaisseur et dessus dans plans_eau.json

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **À rendre avant 23 h 15 ce soir**, ou au plus tard demain 10 h 30 si tu reprends le matin (vérifie l'heure avec `date`). Le travail est commité, même partiel et dit tel.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\portes_cles`, branche `chantier/portes_cles` (tête 9896e34). Elle n'a pas de `build\`. Les entrées utiles se lisent dans `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\`, en lecture seule : une chaîne y tourne, n'y écris rien et n'y lance rien.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Données** : `[[portes]]` de `config/zones/havre_bassins.toml` (6 portes) et `config/zones/port_2000.toml` (4 portes), écrites dans `maree/plans_eau.json` par `outils/monde_socle/maree_cours_eau.py` (`portes_livrees`, l. 569).

## Décision (orchestrateur général, par délégation d'ETDEL, 28/11/2026)
Version minimale des portes, pour que la porte fermée arrête le navire au serveur et que Phileas la montre en pavé gris. Sur les portes des **écluses navigables** seulement, trois clés :
- `cabine = true` ;
- `epaisseur`, en m ;
- `dessus`, en m NM : la cote du bajoyer, c'est-à-dire du haut du mur de l'écluse au droit de la porte.

Rien n'est inventé : chaque valeur a une source citée en commentaire ou est marquée `# ESTIME` avec sa méthode (mesure sur le maître, SLCONS et leur `x3d_hauteur`, ou sur le LiDAR HD et l'ortho, creux de la porte dans le bajoyer). Google Earth se regarde seulement.

## À faire
1. **Trie les 10 portes** : écluse navigable ou non (porte de bassin hors service, vanne…). Donne la raison de chaque choix.
2. **Pose les trois clés** dans les fiches, sur les seules portes retenues, avec source ou `# ESTIME`.
3. **`portes_livrees`** : passe les trois clés quand elles sont dans la fiche, comme `mats` (environ 3 lignes). Mets à jour la docstring du module.
4. **Refais `maree/plans_eau.json`** par `maree_cours_eau`, deux passes aux mêmes octets. Dans le JSON, seules les clés ajoutées changent : vérifie-le en comparant les deux JSON à 9896e34, hors des portes retenues.
5. **Commit** sur `chantier/portes_cles` (fiches, outil, `maree/plans_eau.json`) :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_portes_cles.md`, 15 lignes au plus, références à la fin. Il donne :
- la table des portes : id, retenue ou non, epaisseur, dessus, source ou méthode ;
- le changement, avec `fichier:ligne` ;
- les deux passes ;
- le commit ;
- ce qui n'a pas été vérifié.

Réponse finale en trois lignes.
