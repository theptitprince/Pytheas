<!-- ETDEL © 2026 — tâche monde_derives_gpkg_date (agent monde_s57) -->
# Dérivés : .gpkg reproductibles (date fixe)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête du moment.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Une preuve tourne sur `build\`** : n'y écris rien. Tes essais écrivent dans un dossier temporaire, par l'option de sortie de `derives` s'il en a une. Sinon, copie la fiche et les entrées utiles dans un dossier temporaire, ou attends : dis ce que tu as fait.

## Constat
Relevé par le balisage de la base, en deux passes sur val_de_saire : `derives_u3.gpkg` diffère d'une passe à l'autre. Toutes les tables sont identiques ; seule change la date `last_change` de `gpkg_contents`. `base_terre` écrit déjà une date fixe.

## À faire
1. Repère comment `base_terre` fixe la date de ses .gpkg, et applique la même chose aux .gpkg écrits par `outils/monde_s57/derives.py`, sans recopier le code : réemploie la fonction si elle existe. Cherche aussi par grep les autres écrivains de .gpkg de la chaîne de Monde (dérivés des maîtres fins, `derives.gpkg`) et dis lesquels ont le même défaut.
2. **Preuve** sur deux zones, une base (val_de_saire ou base_hastings) et un maître fin (le_havre) :
   - deux passes, aux mêmes octets ;
   - les tables identiques à celles de `build\derives\<zone>\` (comparaison par lecture des couches, pas par octets) ;
   - les cellules que l'exporteur en tire, inchangées si tu peux les produire hors de `build\`.
3. **Commit** sur `chantier/fusion_seine` :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_derives_gpkg_date.md`, 10 lignes au plus, références à la fin. Il donne :
- le changement, avec `fichier:ligne` ;
- la preuve ;
- les autres écrivains de .gpkg concernés ;
- le commit.

Réponse finale en deux lignes.
