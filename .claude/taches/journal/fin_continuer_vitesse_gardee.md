<!-- ETDEL © 2026 — compte rendu : fin « continuer », vitesse courante gardée après le dernier point -->
# Fin « continuer » : vitesse courante gardée (27/11/2026)

Rien n'est commité. Copie `chantiers\defauts_instructeur`.

## Changement (`pytheas/serveur/trafic/cinematique.py`)
- `_sortie_continuer` supprimée ; les deux appels (`pas_cinematique`, phase `fin` ; `_terminer`) reviennent à `_sortie_libre` (cap et vitesse gardés, comme `main`).
- Gardés : décélération anticipée du dernier point dans `_en_route`, `nouveau["vitesse"]` posé au passage du point (`_en_route`, `_terminer`), arrêt au point si vitesse 0.
- Commentaires et en-tête du module ajustés (« fin »).

## Test
`tests/scenarios/test_route_arret.py` (non suivi) : `test_continuer_en_fin_mis_a_zero_reste_a_zero` (3 cas : dernier point sans vitesse, 0, 4 nd ; navire en phase `fin` posé à u = 0, 10 min : reste à 0, position inchangée). Test « vitesse non nulle » réécrit : 7 nd (plus rapide que la route) : reste à 5 nd ; 3 nd : atteint à 0,5 % près puis gardé.

## Chiffres
- Chiffre demandé (dernier point plus lent que la route) : la décélération anticipée atteint la vitesse du point avec un léger défaut : 3 nd demandés, 2,988 nd au passage (1,5369 m/s pour 1,5433 m/s, soit -0,4 %), puis gardés tels quels (avant, le navire rattrapait les 3 nd après le point). Essai réel à 4 nd : 4,00 nd affiché au passage.
- Dernier point à une vitesse plus rapide que la route (7 nd, route à 5 nd) : n'accélère plus après le point (5 nd gardés) ; la consigne d'avant le chantier n'avait pas ce cas non plus.
- Après un déplacement à 0 nd en `fin` avec dernier point à 4 nd ou sans vitesse : `nouveau["vitesse"]` reste celle du point, la phase publiée reste « fin » (pas « arret »).

## Essais réels (zone d'essai, ports 47978/47979, enregistrements au scratchpad)
- Sans vitesse au dernier point, déplacé à 0 nd en `fin` : 0,00 nd pendant 181 s.
- Dernier point à 4 nd, déplacé à 0 nd : 0,00 nd pendant 181 s. Sans déplacement : 4,00 nd au passage (82 s) et pendant 181 s après.
- Dernier point à 0 : arrêt au point, phase `arret`, 0,00 nd pendant 181 s après déplacement.
- PID serveurs lancés, tous arrêtés : 2696, 13584, 26756, 3104 (et 19324, arrêté sur échec de connexion, essai refait).

## Identité avec `main`
Empreinte SHA-256 de 12 trajectoires (4 routes, `continuer`, sans vitesse au dernier point, u0 = 0, 3, 8 nd, 2400 s à 20 ms) identique entre `D:\CLAUDE_CODE\_SIMU\Pytheas` et la copie (2ad56d19…) ; les trois références du test (176a7cc) passent.

## Pytest
`pytest -m "not lent" -q` : 2491 passés, 69 sautés, 179 désélectionnés, 3 xfail.

## Non vérifié
Pas de Godot ; défaut de 0,4 % à 3 nd non corrigé (décision laissée).

## Références
Documents utilisés : `CLAUDE.md` ; `docs\00_cadre.md` § 4.8 ; `journal\reprise_poste_fin_continuer.md` ; `pytheas\serveur\trafic\cinematique.py`.
Documents utiles : `tests\scenarios\test_route_arret.py`.
