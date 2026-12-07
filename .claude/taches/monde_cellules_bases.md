Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, à partir de c09ee43 (monde 6838d448b9aa dans `build/`). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_seine_eau_maree.md`, `monde_base_256_174.md`, `monde_plusieurs_bases.md`. Puis `docs/30_monde.md` § 7.5 et § 7.12.

## À faire
1. **Cellule XX3SAVAL** (fenêtre `base_seine_aval`) : l'exporteur s'arrête sur M_COVR, le bord Sud de la zone tombant à 2 unités de 1e-7° pour 1,5 admises. Trouve la cause (arrondi du rectangle, coordonnées de la fiche, reprojection) et corrige-la à la source, pour que le bord tombe juste. N'élargis la tolérance que si la cause est un arrondi inévitable, et dis pourquoi. Les niveaux du fleuve sont maintenant établis (journal de la Seine) : produis la cellule, édition 1, deux passes aux mêmes octets.
2. **Les fenêtres neuves dans le monde** : `base_fecamp`, `base_dieppe` et `base_seine_aval` n'ont ni rang ni `[mentions]` dans `[maitres]` de `config/monde.toml` ; XX3FECAM, XX3DIEPP et XX3SAVAL ne sont donc pas dans l'ENC_ROOT du monde. Donne-leur rang et mentions comme `base`, et vérifie qu'elles arrivent dans l'ENC_ROOT du paquet.
3. Dans `config/monde.toml`, corrige le commentaire qui dit la Seine « toute à terre ».
4. **Chaîne** : dérivés et cellules, `grilles`, `monde` en entier (pas `--tuile`), `donnees_moteur --monde`, `recette --monde`, `paquet --monde`, preuve. Deux passes aux mêmes octets, recette CONFORME, preuve passée. Les cellules des maîtres (Le Havre, Port 2000, Antifer, estuaire), XX3SEINE, XX3FECAM et XX3DIEPP gardent leurs octets. `monde --controle` s'arrête sur 106 écarts anciens à l'ancien découpage de Pytheas : ce n'est pas à toi de le corriger ; rejoue à part les contrôles qui suivent, comme l'a fait l'agent de la Seine.
5. Une vue de XX3SAVAL rendue (apercu) dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_174\cellules\`.

Ne touche pas à `docs/`. Aucun téléchargement. N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance tout en avant-plan. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — cellules des fenêtres de base : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_cellules_bases.md`, 15 lignes au plus : cause et correction de M_COVR, XX3SAVAL (édition, md5), ENC_ROOT du monde, monde, recette, preuve, commit. Termine par les références. Réponse finale : cinq lignes.
