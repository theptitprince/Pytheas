# Monde, base de la baie de Seine — retour au rang 1 (retrait de la généralisation)

Tâche confiée par la session principale du chantier `base`. Agent du domaine : `monde_s57`. Décision d'ETDEL du 15/11/2026 (« Rang 1 ») : la généralisation au rang 4 de la cellule de base élargit l'estran de 80 à 112 km² et ferme des chenaux (rapport `.claude\taches\journal\monde_base_estran.md`) ; on revient à la cellule d'avant.

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, propre, au commit `6a57054`). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

Le commit `6a57054` n'a changé que deux fichiers par rapport à `4a5ec57` : `outils/monde_s57/derives.py` (le rang se lit dans `[derives].rang` de la fiche) et `config/zones/base.toml` (table `[derives]`, `rang = 4`). À l'état `4a5ec57`, la cellule de base avait l'empreinte SHA-256 `317adab842701cb21afbc39a6d2ddd54396981d5e1c216143b8593ed00331389` (939 241 octets, 243 DEPARE).

## À faire
1. Remettre ces deux fichiers, et eux seuls, dans leur état du commit `4a5ec57` dans la copie de travail (`git restore --source=4a5ec57 -- outils/monde_s57/derives.py config/zones/base.toml`), sans commit. Vérifier par `git diff --stat 4a5ec57` qu'aucun fichier versionné ne diffère plus de `4a5ec57`.
2. Relancer, en arrière-plan : `python -m outils.monde_s57.derives --zone base`, puis `python -m outils.monde_s57.exporteur --zone base`, puis `python -m outils.monde_s57.apercu --zone base`. Tous leurs contrôles doivent passer.
3. Vérifier que `build/enc/ENC_ROOT/XX3SEINE.000` a exactement l'empreinte `317adab8…1389` ci-dessus. Si elle diffère, ne cherche pas à la faire coïncider : dis-le, avec la taille et les nombres d'objets.
4. Donner les empreintes des quatre autres cellules du dossier (elles ne sont pas refaites : `XX5LEHAV`, `XX4LHAPP`, `XX5P2000`, `XX4P2APP`), la surface d'estran des dérivés (`DEPARE_A` à `DRVAL1` < 0 ; attendu : environ 80 km²), le nombre de zones, et regarder les aperçus refaits (`build/apercus/base/cellule_u3*.png`, lecture d'image) : le chenal d'accès de Ouistreham est-il ouvert, la digue d'Antifer est-elle sans large estran, la Seine en amont du pont de Normandie est-elle sans blocs ?
5. Rapport court dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_rang_1.md`, terminé par une liste de références.

## Règles
- Seuls changent `outils/monde_s57/derives.py` et `config/zones/base.toml` (retour à `4a5ec57`), et les sorties de `build/`. Aucun autre fichier, aucun commit (la session principale commite après la validation d'ETDEL), aucun téléchargement, aucune fenêtre à l'écran. Pas de `git stash`, pas de changement de branche.
- Aucun code nouveau.

## Terminé quand
La cellule de base a l'empreinte attendue, les contrôles passent, les aperçus sont regardés, le rapport est écrit ; `git status --short` ne montre que les deux fichiers.

## Références
Documents utilisés : `.claude/taches/journal/monde_base_estran.md`, `monde_base_baie_de_seine.md` ; `docs/90_organisation.md` § 14.6.
Documents utiles : `outils/monde_s57/derives.py`, `config/zones/base.toml`.
