<!-- ETDEL © 2026 — tâche monde_auto2_base_tuile (automatisation, étape 2) -->
# Automatisation, étape 2 : l'enchaîneur d'une tuile de base

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête b61cf74.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **N'écris rien dans `build\`.** Les preuves écrivent dans un dossier temporaire, par l'option de sortie des outils (`--sortie` ou équivalent). Si un outil ne sait écrire que dans `build\`, ne le lance pas et dis-le.
- Un autre agent lit `outils/monde_3d/monde.py` : n'y touche pas.
- **Heure limite** : l'ordinateur s'arrête ce soir. Rien de long après 21 h 30. À 21 h 45, travail commité (même partiel, et dit tel) et rapport écrit.
- **Étude** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_automatisation_etude.md`, § 1 et § 5, étape 2.

## À faire
1. **`outils/monde_socle/base_tuile.py`** (neuf), sans aucun calcul neuf, juste un enchaînement : `python -m outils.monde_socle.base_tuile 9/x/y [--controle]`.
   - Il lit la fiche de base dont la fenêtre couvre la tuile (dans `config/zones/`), puis enchaîne les outils du § 1 de l'étude, dans l'ordre :
     - `base_terre --zone`, `base_fonds --zone` ;
     - **`derives --zone`**, toujours avant les grilles (décision du général, 26/11/2026 ; à la fusion de Hastings, `grilles` s'arrêtait sans les dérivés de bande 3) ;
     - l'exporteur ;
     - `base_couture` avec chaque voisine ;
     - `grilles --tuile --controle`, `monde --tuile --controle` ;
     - `donnees_moteur --monde`, `paquet --monde --controle` ;
     - `recette --monde`, `preuve` ;
     - puis `outils.monde_recette.octets` (étape 1).
   - Il s'arrête au premier code non nul.
   - L'écriture du squelette de fiche (rang, code, mentions, lignes de `monde.toml`) n'est **pas** de cette étape : elle viendra ensuite. Écris seulement une fonction qui **vérifie** ces lignes : rang libre, code unique (ce que fait aujourd'hui `grep '^code' | uniq -d`), tuile présente dans `tuiles_9`.
2. **`pyramide.tuiles_11(...)`** : renvoie les tuiles de 11 d'une tuile de 9 qui portent la côte ou un estran au-dessus du ZH du lieu, d'après le maître et le MNT de la base. Règle mesurée dans les commentaires de `config/monde.toml` (exemple : 9/256/171).
   - **Preuve** : elle redonne exactement les listes de `monde.toml` pour 9/256/171 (6 tuiles), 9/253/173 (aucune) et une tuile côtière française de ton choix.
   - Si elle ne les redonne pas, ne force rien : dis lesquelles diffèrent, et pourquoi.
3. **Preuve de l'enchaîneur** en mode « à blanc » (`--a-blanc` : imprime la suite des commandes sans rien lancer), sur 9/253/173 et 9/256/171. Si le temps le permet, sur 9/253/173 seule et en sortie temporaire : fiche, maître, MNT et cellule aux SHA-256 commités.
4. **Commit** sur `chantier/fusion_seine` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push ;
   - en-tête ETDEL en tête des fichiers neufs ;
   - un petit test pour `tuiles_11`.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_auto2_base_tuile.md`, 20 lignes au plus, références à la fin. Il donne :
- l'usage ;
- la suite à blanc pour 9/256/171 ;
- les preuves de `tuiles_11` ;
- ce qui reste ;
- le commit.

Réponse finale en trois lignes.
