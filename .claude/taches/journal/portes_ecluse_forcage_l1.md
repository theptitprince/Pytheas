<!-- ETDEL © 2026 — rapport L1 : portes d'écluse, état et forçage (27/11/2026) -->
# L1 — état et forçage des portes (commit 54a2c4a, `chantier/portes`, depuis 176a7cc)

## Fait
- `MareeMonde.portes_effectives(t, forcees)` : ouverte par la marée ET non forcée ; niveaux jamais touchés.
- `Monde` (sur le modèle de zones et marée) : `portes_forcees` (frozenset), `regler_portes()` sous le verrou (ValueError « porte(s) inconnue(s) » si un id n'est pas dans `environnement_retenu().monde.portes`, rien déposé), application au début du pas **après la marée**, `journal_portes` (pas, ids triés), `portes_forcees_retenues()`, instantané (avec dépôts en attente), restauration (instantané ancien : vide), troncature ; `environnement_effectif` pose `portes_forcees` dans les réglages ; `__post_init__` amorce depuis `reglages_environnement.portes_forcees` (scénario).
- `types.py` : `ReglagesEnvironnement.portes_forcees: frozenset = frozenset()` (en fin de classe, aucun appel positionnel touché).
- `journaux.py` : ligne `{"pas","genre":"portes","forcees":[…]}` ; `rejouer.py` : genre `portes` ajouté à `GENRES_JOURNAL` (liste blanche) et rejoué avant son pas.

## Choix
- Validation des id au dépôt (erreur immédiate pour l'appelant), pas au pas : le journal ne contient que des jeux valides.
- Un fournisseur sans portes (zone sans `maree_monde`, uniforme) refuse tout forçage.

## Preuves
- `tests/environnement/test_portes_forcees.py` (6 tests : portes_effectives, dépôt/application/journal, id inconnu, instantané/restauration/troncature, amorçage, genre rejouable) ; `test_maree_portes.py` inchangé, passe.
- `pytest -m "not lent"` : 2458 passés, 81 ignorés, 3 xfail, 0 échec (code 0).
- `tests/serveur/test_sessions.py` (lent, serveur réel) : 8 passés dont `test_session_rejouee_au_bit_pres` : une session sans genre `portes` se rejoue au bit près.

## Pas fait / pas vérifié
- **Scénario `[environnement] portes_forcees`** : la lecture est hors des cinq fichiers autorisés, je n'y ai pas touché. Côté Monde l'amorçage est prêt ; reste, hors périmètre : `commun/bibliotheque.py` (liste des clés admises ligne ~1596, validation : tableau de chaînes, comme `maree_*` ~1623), `serveur/scenario/exercice.py` `reglages_scenario` (~356 : `portes_forcees=frozenset(section.get("portes_forcees", ()))`), et vérifier que `salle.py` (préparation, ~186/532) le recopie. Id inconnu au scénario : le `__post_init__` ne valide pas (le fournisseur n'existe pas encore à la construction) ; à valider à la mise en service du monde.
- Journal avec forçage + rejeu bout en bout (session réelle avec ordre `portes`) : non essayé (pas de protocole, lot L2) ; seul le genre dans la liste blanche et `regler_portes` côté rejeu sont testés unitairement.
- Aucune consommation du forçage (champs, contact) : lots suivants.

## Références
- `docs/10_physique.md` § 5.8 (décisions 24-25/11/2026) ; `docs/00_cadre.md` § 4.5, § 4.8 ; tâche `.claude/taches/portes_ecluse_forcage.md`.
