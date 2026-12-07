ETDEL © 2026 — tâche : le radar garde le pas de 5 m près du navire sur le monde en tuiles (22/11/2026)

## Constat
`pytheas/serveur/capteurs/radar/grille.py` l.142 : une seule grille pour toute l'emprise de la zone, `pas = max(PAS_MIN, sqrt(surface / CASES_MAX))`. Sur le monde `manche` (202 × 156 km), le pas est de **36,27 m** contre 5 m sur `le_havre` : quais, ouvrages et bâti du port ne sont plus résolus. Le pas grossira encore à chaque tuile ajoutée jusqu'à Dunkerque. C'est une régression à corriger avant de retirer les anciennes zones (journal `pytheas_monde_tuiles.md`).

## But
Près du navire, le radar voit le monde au pas de 5 m, quelle que soit la taille du monde ; au loin, la grille grossière actuelle suffit.

## Copie et contraintes
- Copie `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`, branche `chantier/pyramide` (55fa1cc). Monde `chantiers\pyramide\monde\manche\` (1c1ef0a3d43e) ; n'écris jamais dans `Pytheas\monde\` ni `_SIMU_ESSAI`. Ports 47310/47311.
- Lis d'abord `grille.py` (en entier) et `processus.py` (`grille_au_pas`, `construire_grille`, `_Exercice`, repérage de la marée d'un monde par case, l.470-600) : la marée d'un monde (commits 9aa71a8, dedc876, 5b62681 de l'orchestrateur de la marée) calcule ses repères une fois par case de la grille.

## Solution attendue (la plus petite qui tienne)
- Garder la grille grossière de tout le monde pour les grandes portées ; ajouter **une fenêtre fine au pas de 5 m** autour du navire, dimensionnée d'après les portées du radar (`antennes[...].portees_milles`) et `CASES_MAX`, pas d'après un chiffre arbitraire ; dis la taille retenue et pourquoi.
- **Origine de la fenêtre calée sur un réseau fixe du plan** (multiple de sa demi-largeur, par exemple) : son contenu ne dépend que de la position, pas de la route suivie.
- **Reconstruction hors de la boucle vidéo** (une construction coûte 10 à 15 s aujourd'hui) : l'ancienne fenêtre sert jusqu'à ce que la nouvelle soit prête ; mesure les instantanés jetés au changement de fenêtre.
- Échantillonnage : la fenêtre fine là où elle couvre, la grossière ailleurs. Repères de la marée d'un monde calculés aussi pour la fenêtre.
- Le radar reste en processus séparé, sans rétroaction sur la physique (§ 4.8).
- Zone `essai` et anciennes zones (`le_havre`, `port_2000`, grilles déjà au pas de 5 m) : **vidéo identique au bit** à l'avant.

## Contrôles
1. Pas effectif près du navire sur `manche` : 5 m ; mémoire du processus radar avant/après.
2. Paire de captures de la vidéo radar au Havre (même position, même portée courte, 0,75 ou 1,5 mille) : `le_havre` (copie lue, lecture seule) contre `manche`. Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar_monde\`.
3. Navire déplacé hors de la fenêtre : nouvelle fenêtre construite sans arrêt de la vidéo ; instantanés jetés comptés.
4. Zone `essai` : vidéo identique au bit avant/après ; essais existants du radar passent.
5. Rejeu `python -m pytheas.outils.rejouer derniere` identique.

## Commit
Sur `chantier/pyramide` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — radar : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; pas de push, pas de fusion. Valeur estimée : `# ESTIME` avec sa méthode.

## Rapport
`.claude\taches\journal\radar_fenetre_fine.md`, 40 lignes au plus : solution (fichiers, lignes), taille de la fenêtre et sa raison, mesures, captures, commit, non vérifié ; liste de références à la fin.
