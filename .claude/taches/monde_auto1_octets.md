<!-- ETDEL © 2026 — tâche monde_auto1_octets (automatisation, étape 1) -->
# Automatisation, étape 1 : la table des octets d'une fusion, par un outil

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 0ce33c9.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **N'écris rien dans `build\`** et ne lance aucun outil de la chaîne. Un autre agent lit la copie en même temps : ne touche pas à `outils/monde_3d/monde.py`.
- **Étude** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_automatisation_etude.md`, § 2 (« Fusion et table des octets ») et § 5, étape 1.

## Le besoin
À chaque fusion, l'orchestrateur relève les SHA-256 de `build\` (hors `build\recette\`) avant et après la chaîne, puis classe les écarts à la main. L'outil fait ce classement. Tout fichier hors des classes attendues arrête l'outil, avec un code de sortie non nul et la liste des fichiers en cause.

## À faire
1. Écris `outils/monde_recette/octets.py` (neuf), le plus court possible. Deux usages :
   - `--releve <fichier.sha>` écrit le relevé de `build\`, hors `build\recette\`, au format `sha256sum` (`<sha> *<chemin>`, chemins `build/...` triés) ;
   - `--avant a.sha --apres b.sha` compare deux relevés et imprime la table : neufs, disparus et changés, regroupés par motif (`tuiles/<niveau>/...`, cellules, fichiers du monde).
   Il range chaque écart dans une classe attendue, ou l'arrête :
   - les tuiles neuves ou disparues (d'après `config/monde.toml`, comparé à l'état d'avant si besoin ; sinon, une tuile neuve est admise si elle figure dans les listes du `monde.toml` courant) ;
   - les **terrain.glb des voisines de même niveau** d'une tuile neuve ou changée, dont `altitude.bin` est inchangé. C'est la couture de `monde.py:15-19`, admise par le général le 26/11/2026 : une ligne attendue, pas une exception. Prends les voisines dans `monde.dependantes` si la fonction le permet sans rien écrire ;
   - les fichiers de tuile d'une mère dont une fille de 15 est neuve (ouvrages et bâti passés au 15) ;
   - les fichiers globaux : `monde.json`, `tuiles/index.json`, `manifeste.json`, `paquet.json`, `mentions.md`, `ecdis/ENC_ROOT/CATALOG.031` ;
   - les cellules et les dérivés de zones nommées en option (`--zones base_hastings,...`) ;
   - les remarquables `bati_<n>_<x>_<y>.glb` des tuiles déjà admises.
   Pas d'autre option.
2. **Preuve sur les relevés réels** du dossier `C:\Users\Etienne\AppData\Local\Temp\claude\fbde629bfa256e7d\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\` (lecture seule) :
   - `octets_apres_recette.sha` → `octets_apres_e2965bf.sha` (38 tuiles de 15 de l'estuaire) : tout est admis, sans option de zone ;
   - `octets_apres_e2965bf.sha` → `octets_apres_hastings.sha` (tuile 9/256/171) : tout est admis avec `--zones base_hastings`, et l'outil s'arrête sans l'option ;
   - un relevé falsifié (un `fonds_*` d'une tuile non voisine dont le SHA change) : l'outil s'arrête.
   Comme `monde.toml` a changé entre ces états, prends l'état d'avant par `git show <commit>:config/monde.toml` si l'outil en a besoin, avec une option `--toml-avant <commit>`, et dis-le.
3. Écris un petit test, `outils/monde_recette/test_octets.py`, sur des relevés fabriqués : un cas admis et un cas arrêté.
4. **Commit** sur `chantier/fusion_seine` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push ;
   - en-tête « ETDEL © 2026 — <rôle> » en tête des fichiers neufs.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_auto1_octets.md`, 15 lignes au plus, références à la fin. Il donne :
- l'usage exact ;
- les trois résultats de preuve, avec leur sortie résumée ;
- le commit.

Réponse finale en trois lignes.
