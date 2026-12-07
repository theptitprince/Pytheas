<!-- ETDEL © 2026 — tâche monde_fusion_seine (agent monde_s57) -->
# Fusion de `chantier/seine` (gel 4 de l'estuaire, validé par ETDEL le 25/11/2026)

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note chaque choix. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, coupée de `chantier/3D` à bf59821. `build\` et les MNT des bases y sont recopiés. Ne touche ni à `chantiers\3D` ni à `chantiers\seine`, qui sont en lecture seule pour toi.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Références d'avant la fusion** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\fusion_seine_avant\cellules.sha` (32 cellules et CATALOG) et `manifeste_monde.json`.
- **À lire** :
  - `docs/30_monde.md` : § 7.6.4, § 7.8.1, questions 59 à 70 ;
  - les journaux `monde_seine*.md` de `.claude\taches\journal\` ;
  - `git log cb47aff..f10c570` et `git log cb47aff..bf59821`.

## Ce qui est fusionné
`git merge f10c570`. Base commune cb47aff ; sept commits de la seine (5e6483b, 13c9a42, 218c926, 27dfef5, db27c0c, 6f58067, f10c570). Neuf conflits :
- `config/monde.toml` (ajouté des deux côtés) ;
- `config/zones/seine_estuaire.toml` ;
- `maitres/seine_estuaire/mnt_maitre.tif` (binaire) ;
- dans `outils/monde_s57/` : `bati.py`, `fonds.py`, `navigation.py`, `paquet.py`, `terre.py` et `urbanisme.py` (ajouté des deux côtés).

`derives.py`, `exporteur.py`, `squelette.py` et `releve_carte.py` se fusionnent seuls, mais servent toutes les fenêtres.

## Règles de résolution
1. **Ce que 3D a corrigé depuis le 17/11 est gardé** : Q64 (isobathes de `derives.py`), Q66 (éditions), plans d'eau, emprises, rangs, listes de tuiles. De la seine, on prend ce qui est propre à l'estuaire : fonds (raccords aux dragues, sondes dans les dragues), navigation, terre, bâti et urbanisme de Honfleur au gel 4.
2. **`config/monde.toml`** : celui de 3D fait foi. Compare ses listes de tuiles à celles de la seine. Toute tuile que la seine a en plus est **listée dans le compte rendu, jamais ajoutée** (accord de l'orchestrateur général d'abord).
3. **`mnt_maitre.tif` de seine_estuaire** : ni l'un ni l'autre ; refais-le par le script de fonds, sur le maître fusionné.
4. **Défaut de `derives` sur seine_estuaire** (« faces étroites sans zone de profondeur voisine », POINT 616753.8, 467206.7) : il se règle à la source, dans le maître ou la donnée. Aucune exception codée.
5. **Octets des cellules existantes** : les cellules de le_havre, port_2000, havre_bassins, antifer et de toutes les fenêtres de base doivent garder leurs octets. Sont attendus changés : les cellules de seine_estuaire (XX5SESTU, XX4SEAPP), plus XX3SEINE et CATALOG si le gel 4 les touche de droit.
   - Si une autre cellule change, ne décide **aucune** édition suivante.
   - Trouve la cause et l'outil en jeu. Si un outil commun fusionné change ces octets sans que l'estuaire le justifie, garde le comportement de 3D pour les autres zones (sans `if zone ==`), puis remesure.
   - Si un écart reste, arrête-toi à ce point et rends le compte rendu avec la cause : c'est l'orchestrateur général qui tranche.
6. **Les fichiers de build de la seine** dont l'estuaire a besoin (`build/derives/seine_estuaire`, `carte_shom`, `releve_seine`, apercus) se **copient** de `chantiers\seine\build` vers la copie, sans les déplacer.

## À faire
1. Fusion, résolution, MNT de seine_estuaire, essais des outils touchés (`*_essai.py` existants).
2. Pour **toutes** les zones de `config/zones` qui ont une cellule : `derives` puis `exporteur` (Q66), en deux passes aux mêmes octets. Ensuite, la table des SHA-256 avant et après, cellule par cellule, en indiquant pour chacune si elle est inchangée, changée et attendue, ou changée et inattendue (avec sa cause).
3. Recette par zone de seine_estuaire (`python -m outils.monde_recette.recette --zone seine_estuaire`), et des zones dont une cellule change.
4. Ne lance pas la chaîne du monde (`grilles`, `monde`, `donnees_moteur`, `paquet --monde`).
5. Avant de commiter : `grep -h '^code' config/zones/*.toml | sort | uniq -d` doit être vide.
6. Commite sur `chantier/fusion_seine` :
   - identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Reprise après la plage de calme (orchestrateur général, 25/11/2026)
- La fermeture des 29 poches (108,1 m²) est acceptée. Le message du commit de fusion la nomme « retouche postérieure à la validation du 25/11/2026 », avec le nombre, la surface et le motif.
- Le maître d'avant est copié dans `build\sauvegardes\seine_estuaire_maitre_avant_poches.gpkg`. Il est gardé jusqu'à la distribution.
- Reprends au point d'arrêt noté dans ton compte rendu (`fonds seine_estuaire`).

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_fusion_seine.md` en entier, terminé par les références. Il donne :
- les conflits et leur résolution ;
- la table des cellules avant et après ;
- les tuiles que la seine a en plus ;
- le sort du défaut de `derives` ;
- les fichiers non versionnés copiés ;
- ce qui n'est pas vérifié.

Réponse finale : cinq lignes.
