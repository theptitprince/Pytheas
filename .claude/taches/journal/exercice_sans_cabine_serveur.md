<!-- ETDEL © 2026 — compte rendu : exercice sans cabine, étape 2 (serveur) -->
# Exercice sans cabine, étape 2 : serveur (17/11/2026)
Copie `chantiers/instructeur`, `pytheas/serveur/reseau.py` seulement (non committé).
- l. 427 : `self._cabines_dites` (un message `cabines` non vide a été envoyé).
- l. 934-937 : à l'ouverture du poste instructeur, `cabines` part si `_cabines_a_dire()` (écrans, dispositions ou navire de la préparation avec cabine).
- l. 1517 : `_cabines_a_dire()`.
- l. 1770-1772 (`_direction`, après `diffuser_salle`) : `_diffuser_cabines()` (poste instructeur seulement) si `_cabines_a_dire()` ou si un message non vide a déjà été envoyé (pour que la liste vide efface les cabines d'attente).
Appelants lus : `_diffuser_cabines` (fermeture d'écran, `_ecran`, configurateur), `message_cabines`, `_navires_cabines`, `_attribues`, tous les appels de `diffuser_salle`. Seul `_direction` change la préparation (préparation, exercice, libérer, déplacer, scénario) ; les routes PNJ ne touchent pas aux cabines.
Test : `tests/serveur/test_cabines_preparation.py` (+ copies des `__init__`, `conftest`, `test_instructeur_cabines`, `test_salle_cabine` de `Pytheas/tests/serveur`, non versionnés, le chantier n'en avait pas). Sans le changement, il échoue.
Commande : `.venv\Scripts\python.exe -m pytest tests/serveur/test_cabines_preparation.py tests/serveur/test_instructeur_cabines.py tests/serveur/test_salle_cabine.py -m "not lent" -q` → 28 passed, 1 deselected.
Défauts pris : garde pour ne rien envoyer quand rien n'a de cabine, avec mémo pour envoyer une fois le message vide.
Douteux : un message `cabines` de plus par changement de préparation (petit, poste instructeur seul), avant l'accusé comme `_ecran` : ordre des accusés inchangé. Non vérifié : rendu au poste Godot, suite entière.
## Références
Documents utilisés : exercice_sans_cabine.md, exercice_sans_cabine_etude.md, `reseau.py`. Utiles : `docs/50_postes.md` § 10.2, 11.11.

## Simplification apres relecture (17/11/2026)
L'attribut `_cabines_dites` et la methode `_cabines_a_dire` decrits plus haut sont retires : `_direction` diffuse `cabines` sans condition apres `diffuser_salle` ; a l'ouverture du poste, la condition est etendue en ligne aux navires de la preparation qui ont une cabine. Diff final de `reseau.py` : +4/-1. Trois fichiers de test : 28 passes.
