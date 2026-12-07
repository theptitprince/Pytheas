<!-- ETDEL © 2026 — tâche : réimport contrôlé des modèles 3D après la décision d'ETDEL sur l'étirement -->
# Réimport contrôlé des modèles reçus (chantier/import_largeur)

Tu tournes sans personne pour te répondre. Décision d'ETDEL (01/12/2026) : on garde l'étirement du modèle à la largeur de la fiche (coque vue = coque physique). Le réimport est autorisé **dans cette copie seulement**, par l'orchestrateur général.

**Copie :** `D:\CLAUDE_CODE\_SIMU\chantiers\import_largeur`, branche `chantier/import_largeur` (56a07f3).
**Python :** `.venv` de la copie, en `-m` depuis sa racine, `pytheas.__file__` vérifié (doit être dans la copie). Jamais `python` nu, pas de `git stash`.

## Ne rien écrire hors de la copie

Les fichiers de `navires\` de la copie sont des **liens physiques** vers `Pytheas\navires` (main) et vers d'autres chantiers. Écrire dedans en place modifierait main.

## 0. Rebase sur main

- `git rebase ca74140` (main Pytheas, fusion de construire_zones). Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`.
- Un conflit est rendu, pas tranché.

## 1. Avant le réimport

1. Liste les navires qui ont un `[modele_3d]` dans leur `navire.toml`.
2. Pour chacun, copie `navires\<id>\` (manifeste, `.glb`, vues) dans le scratchpad, en `reimport\avant\<id>\`. Note les SHA-256.
3. **Casse les liens physiques** de ces fichiers dans la copie : pour chaque fichier, copie vers un temporaire, supprime l'original **dans la copie**, renomme le temporaire.
4. Vérifie avec `fsutil hardlink list` que chaque fichier n'a plus qu'un seul chemin, celui de la copie.
5. Relève les SHA-256 de ces fichiers sous `Pytheas\navires` : ils servent de témoin.

## 2. Réimport

- Lance `python -m pytheas.outils.importer_modele --fiches` sur ces navires, dans la copie.
- **Aucun autre calcul lourd en même temps.**

## 3. Contrôle

1. Pour chaque navire, lance `tests\outils\comparer_glb.py` sur le `.glb` d'avant et celui d'après.
2. Fais le diff des manifestes, hors dates, durées, version et durées de LOD.
3. Dresse le tableau, une ligne par navire. Colonnes :
   - B du manifeste avant et après ;
   - facteur d'étirement en Phileas (B fiche / B manifeste) ;
   - points `cote_babord` / `cote_tribord` (y, z) avant et après ;
   - `.glb` : bloc binaire identique ou non ;
   - autres écarts.
4. Attendu : seules la largeur et les feux de côté changent. **Tout autre écart est rendu, pas corrigé** : ni le code, ni la fiche, ni le modèle ne sont retouchés à la main.
5. Témoin : les SHA-256 de `Pytheas\navires` sont inchangés.

## 4. Fin

- `git status` de la copie. Seuls les `navire.toml` sont suivis : un commit n'a lieu que si un fichier suivi a changé, et alors on dit pourquoi.
- Pas de suite entière : l'orchestrateur la passe.
- Ne lance que `tests\navires` et `tests\outils` de la copie, avec le nombre de sautés et pourquoi.
- Tout est fini avant 17 h 15 (chaîne du monde de 17 h 30 à 22 h). Sinon, arrête-toi proprement et dis où tu en es.

## Compte rendu

Écris-le dans `.claude\taches\journal\reimport_controle.md`. Il donne :
- le SHA après rebase ;
- le tableau ;
- le témoin main ;
- les tests (passés, échecs, sautés et pourquoi).

## Références
- `.claude\taches\journal\reimport_largeurs.md`, `.claude\taches\journal\import_largeur.md`
- `docs\40_navires.md`
