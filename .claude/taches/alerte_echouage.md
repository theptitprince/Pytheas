<!-- ETDEL © 2026 — tâche : alerte echouage levée tant que le navire est figé pour cause echouage (recette F3) -->
Tu tournes sans personne pour te répondre. Périmètre d'écriture : copie `D:\CLAUDE_CODE\_SIMU\chantiers\alerte_echouage` (branche `chantier/alerte_echouage`, partie de `main` 1293f8a ; `tests\` et `monde\manche` copiés) : `pytheas\serveur\publication.py` seulement, et des tests dans `tests\` de la copie (non suivi : chemins listés au journal) ; ton journal `.claude\taches\journal\alerte_echouage.md` ; un dossier à toi dans le scratchpad. Physique, `contacts.py`, `petits_fonds.py`, figeage : **non touchés**. Python : `.venv` de la copie, `-m` depuis sa racine, `pytheas.__file__` vérifié ; jamais `python` nu ; pas de `git stash`.

Lis : `journal\recette_alerte_echouage.md` (cause et chiffres), `docs\10_physique.md` l. 355-410 (hauteur sous quille, alerte `echouage`, figeage), `pytheas\serveur\publication.py` autour des l. 347 et 487 (`fond["echouage"]`), `contacts.py` l. 250-275 (figeage `echouage`) et la façon dont l'état figé et sa cause sont portés par l'état du navire (`discrets`, `_fige`).

## Défaut
Le figeage `echouage` retient le squat et la bande ; l'alerte ne voit ni la bande ni, une fois le navire arrêté, le squat. En F3 : figé au pas 32958, alerte seulement au pas 68540 (712 s).

## Correction (la plus petite)
L'alerte `echouage` est levée si le critère actuel la lève **ou** si le navire est figé pour cause `echouage` ; aux deux endroits (trafic l. ~347, navire joué l. ~487), par une seule expression partagée si le code le permet. Rien d'autre ne change.

## Tests
1. Navire figé « echouage » ⇒ alerte au même pas, et tant qu'il reste figé (même si le critère actuel ne la lève pas : cas limite fabriqué, hsq entre 0 et bande + squat).
2. Libéré (libération par l'instructeur) ⇒ l'alerte retombe selon le critère actuel.
3. Navire figé « ouvrage » ⇒ pas d'alerte `echouage`.
4. Même écart vérifié pour un **navire de trafic** figé « echouage » : avant la correction (preuve de l'écart, ou constat qu'il n'existe pas) et après.
5. Rejeu au bit près de la séance F3 : `python -m pytheas.outils.rejouer D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-28_160824_manche_eflexer_maquette --sans-trace-fine` lancé depuis la copie (ne rien écrire d'autre dans ce dossier) ; tests de rejeu existants.
Commit sur `chantier/alerte_echouage` : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`, message en français, aucune mention de l'outil, aucune ligne Co-Authored-By ; en-têtes ETDEL gardés.

Ne lance pas la suite entière (l'orchestrateur la lance). Compte rendu court : diff résumé, SHA, tests et chemins, point 4 (trafic), rejeu.
