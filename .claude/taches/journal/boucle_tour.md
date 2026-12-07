<!-- ETDEL © 2026 — journal : rattrapage borné par tour de la boucle temps réel, pause et accélération relues en surcharge -->
# Rattrapage borné par tour (01/12/2026)

Copie : `chantiers\boucle_tour` (Pytheas, `chantier/boucle_tour`, partie de `main` 7288957). Seul fichier du code touché : `pytheas\serveur\boucle.py` ; essais dans `tests\noyau\test_temps_reel.py`.

## À décider par l'orchestrateur général (pause)
- **Aujourd'hui** : un tour finit toujours son rattrapage. Au début du tour suivant, si la pause est lue, le temps d'horloge de ce tour n'est pas crédité (`if not en_pause`). En surcharge, la dette tombe donc à moins d'un pas, puis la boucle s'arrête : la pause « efface » le dernier tour (des dizaines de secondes). À la reprise, aucun saut, car `precedent` est remis à jour pendant la pause.
- **Avec la borne**, la dette survit d'un tour à l'autre dans `temps_du`. Trois variantes :
  - **A, borne seule** : la boucle calcule encore des pas en pause, tant que la dette n'est pas payée. Horloge factice, ×1, pas de 1,7 dt, pause au pas 882 (retard 12,4 s) : le dernier pas tombe 25,0 s après la demande, soit 614 pas calculés en pause. Elle ne remplit pas la preuve « pause en moins d'une seconde ».
  - **B, retenue** : borne, et aucun pas en pause (`pas_dus = numero_pas` en pause). Mêmes conditions : 0 pas après la demande. Le retard est gardé à 12,29 s, constant et publié pendant la pause, puis rattrapé à la reprise.
  - **C, écartée** : la dette effacée à la pause, ce qui est le plus proche du résultat visible d'aujourd'hui. Elle rabat `temps_du`, contraire au point 3.
- Conséquence de B : **à la sortie de pause, la boucle rattrape la dette gardée en courant plus vite que le temps réel**, ce qui n'existait pas avant. Ni l'ordre ni le nombre des pas ne changent.
- La tranche d'horloge du tour où la pause est demandée (au plus `DUREE_TOUR`) n'est toujours pas créditée. C'est l'exception existante, gardée : le retard publié baisse d'au plus 0,1 s quand la pause prend effet (12,39 s lus à la demande, 12,29 s gardés).

## Fait
- `boucle.py` :
  - `DUREE_TOUR = 0.1` s d'horloge, `# ESTIME` : période des états publiés (`PERIODE_ETATS`), pour qu'un ordre de l'instructeur prenne effet en moins d'une période. La boucle interne s'arrête quand `perf_counter() - maintenant ≥ DUREE_TOUR` : un pas au moins par tour, chaque tour dure au plus 0,1 s plus un pas, `apres_pas` compris.
  - Ensuite, retour au début du tour, qui relit l'horloge, la pause et l'accélération.
  - En pause, `pas_dus = numero_pas`.
  - Docstring complétée.
- Inchangés :
  - accumulateur, sens de `temps_du`, jamais rabattu hors de l'exception de la pause ;
  - commandes prises avant chaque pas ;
  - sommeil : en retard, `prochain < 0`, donc attente 0 et aucun sommeil, comme avant ;
  - mesure (`retard_actuel`, `acceleration_effective`) et publication.
- Changement d'accélération : la tranche d'horloge écoulée du tour en cours est créditée à la nouvelle valeur. C'est le comportement d'aujourd'hui, mais sur au plus 0,1 s au lieu d'un tour entier.
- `stats.retard` et `retard_max` (« fin de tour ») sont désormais relevés au moins toutes les 0,1 s environ. `journaux._surveiller` lit `retard_actuel()`, sans changement.

## Preuves
- `tests/noyau/test_temps_reel.py`, 3 tests nouveaux. Le fichier entier passe, 26 tests. Contre l'ancien `boucle.py`, les deux premiers échouent.
  - **Tour borné** : ×4, pas de 1,7 dt/4, 3000 pas. Le plus long tour vaut au plus `DUREE_TOUR` plus un pas. Le retard est gardé (au-delà de 10 s) et `retard_actuel()` égale le vrai.
    - Ancien code, constat de `boucle_retard` : 0,07 ; 0,24 ; 0,72 ; 2,2 ; 6,3 ; 18 ; 53 s.
  - **Pause et accélération en surcharge** : ×1, pas de 1,7 dt.
    - La pause est demandée au pas 600 : le dernier pas tombe à moins d'une seconde d'horloge de la demande. En pause, numéro de pas et retard sont constants, retard au-delà de 5 s.
    - Reprise 5 s plus tard : les numéros se suivent sans trou.
    - ×4 demandé au pas 700 : en vigueur en moins d'une seconde d'horloge.
  - **Même durée simulée, chargée ou non** : 400 pas, pas instantané contre pas de 1,7 dt (surcharge), ordres déposés aux pas 10 et 250. Les deux horloges donnent :
    - les mêmes numéros de pas, de 1 à 400, dans l'ordre ;
    - les mêmes ordres, journalisés aux mêmes pas ;
    - les mêmes empreintes d'état.
  - Le test existant `test_deux_horloges_meme_trajectoire` passe.
- Rejeu de `2026-11-30_082112_q41`, `--sans-trace-fine` : IDENTIQUE au bit près, 302 lignes, pas 0 à 15043. Le monde `manche` a été lié par une jonction temporaire, retirée ensuite ; dates du dossier de séance inchangées. `tests/noyau/test_determinisme.py` : 13 réussis. Le rejeu ne passe pas par `BouclePhysique` : c'est une non-régression du monde, pas une preuve de la borne. Celle-ci est sur l'horloge factice.
- Aucune suite entière ni banc (consigne de charge) ; tests ciblés un fichier à la fois.

## Fin de surcharge avec un grand retard gardé (comportement d'aujourd'hui, décrit, non changé)
Horloge factice : 60 s de surcharge, pas de 1,7 dt/acc, puis pas de 0,2 dt/acc. Publication lue à 10 Hz.

| t horloge (s) | ×1 : retard (s) | ×1 : tenue | ×4 : retard (s) | ×4 : tenue |
|---|---|---|---|---|
| 60 | 24,7 | ×0,59 | 98,9 | ×2,35 |
| 61 | 20,8 | ×1,45 | 82,9 | ×5,9 |
| 63 | 12,8 | ×3,2 | 50,9 | ×13,0 |
| 65 | 4,8 | ×5,0 | 18,9 | ×20,0 |
| 66 | 0,8 | ×5,0 | 2,9 | ×20,0 |
| 67 | 0,02 | ×4,35 | 0,02 | ×17,3 |
| 71 | 0,02 | ×1,08 | 0,02 | ×4,25 |

- **Oui, le serveur rattrape en courant plus vite que le temps réel**, au rythme de la machine (dt / coût du pas), sans borne : ×5 au lieu de ×1, ×20 au lieu de ×4 ici. La dette décroît de (dt/coût − accélération) s par s : environ 6,2 s pour 24,7 s de retard à ×1, et pour 98,9 s à ×4.
- **Le poste le voit** :
  - `retard` publié décroît ;
  - `acceleration_effective` monte au-dessus de la valeur demandée, ×5 pour ×1 demandé, et l'étiquette « tenue » passe en couleur d'avertissement ;
  - elle redescend sur la fenêtre de 5 s après la fin du rattrapage.
- **Les états publiés** (10 Hz d'horloge) montrent l'heure et les navires qui avancent en accéléré pendant le rattrapage.
- Même chose à la sortie d'une pause demandée en surcharge, avec la variante B.

## Références
Documents utilisés :
- `.claude\taches\boucle_tour.md` (précisions de l'orchestrateur général comprises) ;
- `CLAUDE.md` (règles 7 et 8) ;
- `docs\00_cadre.md` § 4.8 ;
- `journal\boucle_retard.md` ;
- code : `pytheas/serveur/boucle.py`, `publication.py`, `journaux.py`, `pytheas/commun/protocole.py` (`PERIODE_ETATS`) ;
- essais : `tests/noyau/test_temps_reel.py`.

Documents utiles :
- essais hors dépôt `scratchpad\boucle_tour\mesures.py` (variantes A et B, sortie de surcharge) et `rejeu_q41.txt`.
