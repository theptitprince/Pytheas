<!-- ETDEL © 2026 — journal de la tâche depot_unique_outils, 07/12/2026 -->
# depot_unique_outils : rapport

## Fichiers changés, créés ou supprimés (rien n'est commité)
- `chantier.py` : un chantier est un worktree de `_SIMU` entier (`DEPOT = SIMU`). Liens gardés : jonctions `Pytheas\.venv`, `Pytheas\enregistrements`, `Pytheas\monde_production\.venv` ; lien physique `Pytheas\config_locale.toml` (s'il existe). Liens retirés : `.claude`, `modeles_tiers`, paquets de zone, fichiers des navires. `monde_production\build` **non partagé** (deux chaînes s'écraseraient) ; `CACHES` ne prend plus tout dossier nommé `build` : seuls `Pytheas/build/` et `Pytheas/dist/` partent avec le retrait, un `monde_production\build` fait refuser le retrait. Plus de mention de l'outil dans les commentaires ni le message.
- `nouveau_chantier.bat` : commentaire d'en-tête (dépôt unique).
- `Pytheas\installation\construire.ps1` : le dossier d'essai n'est choisi que pour le dépôt principal (`_SIMU\.git` est un dossier) ; avant, depuis un chantier neuf, la sortie serait allée dans `_SIMU\chantiers\_SIMU_ESSAI`. Repli Phileas « deux niveaux au-dessus » et reprises de `navires`/`monde` depuis le dossier principal retirés (tout est versionné). En-tête UTF-8 BOM gardé ; analyse PowerShell : 0 erreur.
- `Pytheas\monde\le_havre`, `Pytheas\monde\port_2000` : **supprimés** (non suivis par git, 400 fichiers, 84,5 Mo, sans point de reparse).
- `Pytheas\tests\scenarios\test_trafic_a_quai.py` : 8 cas sur `port_2000`/`le_havre` retirés (2 de `DENTS` × 2 tests, 4 paramètres du navire joué) ; leurs équivalents sur `manche` existaient déjà dans les mêmes tests.
- `Pytheas\tests\navires\test_fiches_navires.py` : `test_fichiers_des_modeles_jamais_versionnes` supprimé (contredit la décision du 07/12 : modèles importés versionnés ; il échouait).
- `Pytheas\tests\hydro\test_quai_monde.py` : chemin de la session d'ETDEL relatif au dépôt (`RACINE / "enregistrements"…`) au lieu d'un chemin absolu.
- `Pytheas\pytheas\commun\zone.py` : commentaire seulement.
- `Pytheas\.gitignore` : commentaire de `enregistrements/`.
- `LISEZMOI.md` : réécrit pour le dépôt unique. `REPRISE.md` : créé.

Tout ce qui est touché par l'item 2 a été listé d'abord (git grep `le_havre|port_2000|havre|port.?2000` hors `monde_production`, `docs`, `.claude`, `monde\manche`). Pas touchés, volontairement :
- les scénarios `le_havre_eflexer_maquette`, `port_2000_eflexer_maquette`, `port_2000_eflexer_eure` sont déjà sur `zone = "manche"` (nom de lieu, pas de zone) ;
- `exemples_protocole\scenario_supprimer.json` : nom de scénario d'exemple ;
- le nom de la session dans `test_quai_monde.py` ;
- Phileas, le lanceur et l'installation ne nomment pas ces zones.

## Vérifications
- **Chantier d'essai** `essai_outils`, créé puis retiré avec le `chantier.py` neuf :
  - création en 7 s ; les 3 jonctions sont en place, et la jonction de mémoire aussi ;
  - `import pytheas` y résout vers le chantier ;
  - retrait refusé avec un `monde_production\build\essai.txt` (« fichiers ignorés… ») et avec un `nouveau.txt` non suivi (« travail non enregistré ») ;
  - retrait accepté une fois le dossier propre. Ensuite, `.venv`, `enregistrements` et `monde_production\.venv` de `_SIMU` sont intacts, la jonction de mémoire est retirée et le worktree n'est plus listé.
  - **La branche `chantier/essai_outils` reste** (la supprimer est une écriture git : à l'orchestrateur).
- **Suite dans le chantier d'essai** (état HEAD, avant mes modifications des tests) : 1 échec (le test supprimé), 2862 passés, 17 sautés, 13 xfail. Les sautés sont ceux de la suite principale plus les 8 cas des anciennes zones, absents d'un clone.
- **Suite principale** (`.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider -rfEs`, 1 h 48) : 1 échec, 2862 passés, 9 sautés, 13 xfail. L'échec vient de `test_fichiers_des_modeles_jamais_versionnes`, supprimé pendant le passage. Après sa suppression, les fichiers touchés ont été rejoués : 119 passés, 8 sautés. Résultat attendu de la suite entière : **2862 passés, 0 échec, 9 sautés, 13 xfail**. Écart avec la référence (2879 / 1 sauté) :
  - −8 cas des anciennes zones ;
  - −1 test supprimé ;
  - −8 de `tests\noyau\test_depot.py` (5 sur Pytheas, 3 sur Phileas), sautés « n'est pas un dépôt git » : `Pytheas` et `Phileas` n'ont plus de `.git` depuis le dépôt unique, ce n'est pas dû à cette tâche.
  - Le 9e sauté est `test_monde_carte_radar.py:53` (« zone essai_monde absente », déjà dans la référence).
- **Serveur hors écran**, 5 s, `--sans-journaux --sans-nmea`, ports 47390–47393, écoute 127.0.0.1 (aucune boîte du pare-feu) : `manche` (`le_havre_eflexer_maquette.toml`), monde version 0fc43c5735c4, PRET, code 0 ; `essai` (`essai_eflexer_petits_fonds.toml --zone essai`), PRET, code 0.
- `installer_dependances.bat a_blanc sans_pause` : dépôt `D:\CLAUDE_CODE\_SIMU\Pytheas`, Python 3.15.0, contrôle final `Pytheas 0.29.0`, code 0. `pyproject` ne prend que `pytheas*` : `monde_production` n'entre pas dans le paquet.
- `construire.bat` **non lancé** ; relu. Depuis `_SIMU` il construit comme avant vers `D:\CLAUDE_CODE\_SIMU_ESSAI` (logique évaluée à blanc pour les deux chemins). Le miroir se fait zone par zone : `_SIMU_ESSAI\Pytheas\monde\le_havre` et `port_2000` **resteront** au dossier d'essai après la prochaine construction (rien n'y est supprimé : à ETDEL).

## `.gitignore` (racine, Pytheas, Phileas, monde_production)
- Aucun fichier suivi qui soit ignoré (`git ls-files -ci --exclude-standard` vide). Pas de fichier ≥ 100 Mo ; deux ≥ 50 Mo (avertissement GitHub) : `Pytheas/navires/ferry_pride_of_kent/modele_importe.glb` (59,1 Mo) et `Pytheas/modeles_tiers/navires_recus/pride_of_kent/pride_of_kent.glb` (54,4 Mo). Total suivi : environ 1,7 Go sur le disque (pack 154 Mo).
- Suivis et peut-être inutiles : 14 archives `.zip` reçues dans `modeles_tiers` (l'importeur lit les zip : ce sont des entrées). Pour pride_of_kent, le `.zip` (17,6 Mo) et le `.glb` extrait (54,4 Mo) sont versionnés tous les deux.
- Utiles à la reprise et encore ignorés :
  - `Pytheas\enregistrements\` : la session d'ETDEL lue par `test_quai_monde.py` (son essai sera sauté sur un clone) ;
  - `outils\` : versions et source de Mayara dans `outils\mayara\source.toml`, recopiées dans `REPRISE.md` ;
  - `monde_production\build\`, `maitres\base*\mnt_maitre.tif`, `maitres\essai\` : refaits par script ;
  - `.claude\taches\journal\monde_controles_complets\*.pkl` et ses sous-dossiers `le_havre`/`port_2000` : données de contrôle, ignorées par la règle `*.pkl`.
- Pas de `.gitattributes` à la racine : `nouveau_chantier.bat` est en CRLF dans l'index, donc correct au clonage, mais pas protégé. Fichiers de données de `monde\manche` : tous détectés binaires ou JSON, pas de conversion de fins de ligne à craindre.

## Non vérifié
- `construire.bat` réel, depuis `_SIMU` comme depuis un chantier.
- Un clone neuf de GitHub et `REPRISE.md` suivi pas à pas sur un autre poste. Les étapes 5 (import Godot), 7 (mémoire) et 8 (outils) n'ont pas été rejouées.
- `chantier.py` neuf avec un `Pytheas\config_locale.toml` présent (absent de ce poste : lien physique non essayé).
- La production du monde depuis un chantier. La racine des sources de l'autre agent est calculée depuis la racine du dépôt : depuis `chantiers\<nom>`, elle tomberait dans `_SIMU\chantiers\_SAUVEGARDE_SOURCES_SIMU` sauf `SIMU_SOURCES`. À voir avec `depot_unique_monde`.

## Questions ouvertes
1. **`tests\noyau\test_depot.py` est sauté en entier** depuis le dépôt unique. Je l'ai rebranché sur les sous-dossiers, puis remis tel quel : rebranché, il échoue sur deux points.
   - En-tête absent de `tests/outils/__init__.py`.
   - Mots interdits : `.claude/taches` cité dans 4 tests et 2 outils de production ; `D:\CLAUDE_CODE` dans `monde/essai/paquet/ecdis/opencpn_cabine1.ini` et `machine_reference.toml` ; « Saint-Étienne » (Honfleur), qui tombe sur le prénom, dans 12 fichiers du monde.
   - La règle est à redéfinir maintenant que `.claude`, `docs` et `CLAUDE.md` sont versionnés. Par défaut, laissé sauté.
2. **`monde_production\build` partagé entre chantiers ?** Par défaut : non (chaque chantier refait sa chaîne).
3. **Doublon** `le_havre_eflexer_maquette.toml` / `manche_eflexer_maquette.toml` : même contenu au nom près. Par défaut, gardés tous les deux (noms livrés et lus par les tests).
4. **Branche `zone.py` du format 1** (ancien découpage), désormais morte : à retirer ? Par défaut, gardée.
5. **`.claude\memoire`** est une copie : elle vieillit si la mémoire vivante (`%USERPROFILE%\.claude\projects\D--CLAUDE-CODE\memory`) change. Recopie à chaque commit, ou jonction inverse ?
6. À mettre d'accord (hors de mon périmètre) :
   - `CLAUDE.md` : « Dossiers et travail à plusieurs », `nouveau_chantier.bat` « (dépôt Pytheas) », `Monde`, et le jalon qui cite `le_havre`/`port_2000` jouables ;
   - `docs\90_organisation.md` et `docs\00_cadre.md` : trois dépôts ;
   - `docs\40_navires.md` § 8.1 : modèles « jamais versionnés ».
7. **`construire.bat`, en-tête** : « monde\ et navires\ vides » est périmé (sans effet sur la construction).

## Références
### Documents utilisés
- `.claude\taches\depot_unique_outils.md` (tâche) ; `.claude\taches\depot_unique_monde.md` (tâche voisine).
- `CLAUDE.md`, `docs\00_cadre.md`, `docs\90_organisation.md` (consignes, lues sans les modifier).
- `chantier.py`, `Pytheas\installation\construire.ps1`, `construire.bat`, `installer_dependances.bat`, `installer_godot.ps1`, `NOTICE_ANDROID.md`.
- `Pytheas\monde_production\config\machine_reference.toml`, `requirements.txt`, `outils\mayara\source.toml`.

### Documents utiles
- `REPRISE.md`, `LISEZMOI.md`.
- `docs\30_monde.md`, `docs\40_navires.md`.
