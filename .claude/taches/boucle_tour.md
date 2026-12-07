<!-- ETDEL © 2026 — tâche : rattrapage borné par tour de la boucle temps réel (pause et accélération relues en surcharge) — à valider par l'orchestrateur général avant tout code -->
Tu tournes sans personne pour te répondre. **Cœur du temps réel** : rien n'est codé avant l'accord de l'orchestrateur général sur cette tâche. Périmètre d'écriture : copie Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\boucle_tour` (branche `chantier/boucle_tour`, partie de `main` après la fusion de `chantier/boucle_retard`) : `pytheas\serveur\boucle.py` seulement ; tests dans `tests\` de la copie ; journal `.claude\taches\journal\boucle_tour.md`. Python : `.venv` de la copie, `-m` depuis sa racine, `pytheas.__file__` vérifié ; jamais `python` nu ; pas de `git stash`. Aucun serveur sur 47300-47302 ; aucune mesure de cadence longue ; pas de suite entière (l'orchestrateur la passe).

Lis : `CLAUDE.md` (règles 7 et 8), `docs\00_cadre.md` § 4.8, `journal\boucle_retard.md` (constat de l'agent : tours de rattrapage qui s'allongent de 1,7 fois, 0,07 ; 0,24 ; 0,72 ; 2,2 ; 6,3 ; 18 ; 53 s, sur horloge factice, pas coûtant 1,7 × dt/accélération), `pytheas\serveur\boucle.py` (méthode `run`, l. 85-130 environ, `retard_actuel`, `acceleration_effective`).

## Défaut
Dans `run`, `pas_dus` est calculé une fois en début de tour ; la boucle interne avance jusqu'à lui sans relire l'horloge ni `_en_pause` ni `_acceleration`. En surcharge soutenue, chaque tour dure plus que le précédent : un ordre de pause ou de changement d'accélération de l'instructeur ne prend effet qu'après des dizaines de secondes.

## Correction (la plus petite ; cadre de l'orchestrateur général, 01/12/2026)
1. **Borner le rattrapage d'un tour** : au plus N pas ou D s d'horloge par tour (une seule borne, la plus simple ; valeur `# ESTIME` avec sa méthode en commentaire, par exemple D = 0,1 s d'horloge, la période des états publiés), puis retour au début du tour, qui relit l'horloge, la pause, l'accélération.
2. **Aucun pas sauté ni réordonné** : la suite des pas, leur nombre et les numéros auxquels les commandes s'appliquent restent ceux d'aujourd'hui (les commandes sont toujours prises avant chaque pas, comme maintenant) ; l'accumulateur et `temps_du` ne changent pas de sens.
3. **Retard non rattrapé** : il est **gardé** (le temps dû reste dû, `temps_du` n'est jamais rabattu) et **publié** (`retard_actuel`, surveillance, anomalies) ; il n'est jamais effacé. Exception déjà existante : la pause, qui arrête l'horloge due (dis ce que fait le code aujourd'hui à la sortie de pause et garde-le).
4. Rien d'autre ne change : sommeil, mesure, publication.

## Preuves
- **Rejeu au bit près** d'une séance enregistrée (`D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-30_082112_q41`, `--sans-trace-fine`, rien écrit dans ce dossier ; `monde\manche` à copier dans la copie s'il le faut) et tests de rejeu et de déterminisme existants.
- **Horloge factice** (comme `tests\noyau\test_temps_reel.py` de `chantier/boucle_retard`) : avec un pas coûtant 1,7 × dt/accélération, la durée d'un tour reste bornée (la suite 0,07 ; 0,24 ; 0,72… disparaît) ; une pause demandée en surcharge prend effet en moins d'une seconde d'horloge ; un changement d'accélération aussi ; le nombre total de pas et leur ordre sont identiques à ceux d'une horloge non chargée pour le même temps dû ; deux horloges différentes donnent les mêmes empreintes.
- Tests existants de `tests\noyau` sur la boucle.
Commit sur `chantier/boucle_tour` : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`, message en français, aucune mention de l'outil, aucune ligne Co-Authored-By ; en-tête gardé. Compte rendu court : diff, SHA, borne choisie et sa méthode, chiffres des preuves.

## Précisions de l'orchestrateur général (01/12/2026)
1. Au journal, chiffres à l'appui sur l'horloge factice : ce qui se passe quand la surcharge cesse avec un grand retard gardé (le serveur rattrape-t-il en courant plus vite que le temps réel ? pendant combien de temps ? le poste le voit-il : `retard`, `acceleration_effective`, états publiés ?). C'est le comportement d'aujourd'hui : à décrire, pas à changer.
2. « Même nombre et même ordre de pas » se juge **sur une même durée simulée**, pas sur une même durée d'horloge : l'essai l'écrit ainsi.
3. Lancement seulement après la fusion de `chantier/boucle_retard` dans `main` (la copie part de ce `main`).
