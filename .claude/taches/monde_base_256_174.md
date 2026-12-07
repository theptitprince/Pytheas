Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (5a430f2). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md` (demande d'ETDEL) ; dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_manche_inventaire.md` (§ 2 et 3, fenêtre T3), `monde_manche_telechargements.md`, `monde_base_extension_outils.md` et `monde_base_bessin.md` (même chaîne, déjà faite sur une fenêtre) ; `docs/30_monde.md` § 7.5.1 et 7.5.2.

## But : la base de la tuile 9/256/174, première tuile de la Manche
La tuile (0° à 0,703° E, 49,382° à 49,838° N) prend quatre fenêtres de base. `base` est faite ; n'y touche pas, ses empreintes restent.
1. **`base_fecamp`** et **`base_dieppe`** : leurs fiches existent (pavage validé par ETDEL le 15/11/2026). Produis-les comme `base_bessin` : `base_terre --zone`, puis `base_fonds --zone`, l'empreinte reportée dans la fiche, deux passes aux mêmes octets, dérivés et cellules (`XX3FECAM`, `XX3DIEPP`).
2. **`base_seine_aval`**, fenêtre neuve (T3), de 0°30' E à 0,703° E et de 49,382° à 49°45' N, bornes de la tuile. Au nord de 49°45', c'est `base_dieppe`. Écris la fiche sur le modèle de `base_fecamp.toml`, code `BSAV`. Sources :
   - OSM haute Normandie ;
   - les 8 dalles de `ign_rge_alti_seine_aval_5m` ;
   - le MNT de façade du SHOM.

   Terre/mer et MNT seulement, pas de cellule : les surfaces `maree/ZH.f32` et `PM95.f32` ne valent rien dans le fleuve (ZH à −4,99 m partout). Prends-les telles quelles pour la séparation terre/eau du MNT et marque-le `# ESTIME` dans la fiche. Chiffre ce que cela fait, à l'eau du fleuve : écart entre la PM95 lue et le plus haut niveau mesuré de Hub'Eau. Le zéro de Hub'Eau n'est pas connu : dis-le à côté du chiffre.
3. **Couture** (`base_couture` ou le contrôle de `monde_base_bessin.md`) sur chaque bord commun : `base`/`base_fecamp`, `base`/`base_seine_aval`, `base_fecamp`/`base_dieppe`, `base_dieppe`/`base_seine_aval`. Ce qui est attendu :
   - les bouts de côte se répondent ;
   - aucune terre face à de l'eau ;
   - en mer, le MNT est égal au bit (la tolérance 0 du transformateur trouvée à Bessin) ;
   - à terre, l'écart est de quelques centimètres au plus.

**Ne fais pas** : `config/monde.toml`, `grilles`, monde 3D, recette. La lecture de plusieurs bases par tuile est la tâche suivante, à l'agent `monde_3d`. Pas de `docs/`. Aucun téléchargement : s'il manque une source, dis-le et passe.

Lance tout en avant-plan, par lots si c'est long. N'écris que dans ta copie, sous `maitres/base_*`, `build/` et le scratchpad. N'arrête que tes propres processus.

**Commit** sur `chantier/3D` des fiches et des outils, si tu en touches, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — base de la tuile 9/256/174 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git (`.gitignore`).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_256_174.md`, 20 lignes au plus :
- par fenêtre, la durée, les empreintes, la cellule et ses contrôles ;
- la couture, bord par bord ;
- l'écart de la PM95 dans le fleuve ;
- ce qui manque ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
