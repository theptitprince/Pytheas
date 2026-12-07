<!-- ETDEL © 2026 — compte rendu : trafic, route hors zone refusée aussi en préparation -->
# Trafic : route hors zone refusée en préparation (chantier `instructeur`)

## Changement
- `pytheas/serveur/salle.py`, `Salle.preparation_route` (l. ~936-940) : appel de `controler_route(route, charger_zone(zone de la préparation), nom)` avant d'écrire la route. Même contrôle et même motif qu'en direct (`regler_route`) ; ErreurPreparation devient ErreurProtocole dans `reseau._direction`/`_pnj_route`, donc réponse `erreur`, préparation inchangée, route précédente gardée. `reseau.py` non touché.
- Test : `tests/serveur/test_trafic_route_hors_zone.py` (vrai réseau, fixture `salle_preparation`) : route valide acceptée, point hors emprise refusé avec « hors de l'emprise », vitesse 99 refusée, route précédente intacte et navire sans motif.

## Chemins d'entrée d'une route en préparation
- Message `route` (`_pnj_route` -> `preparation_route`) : couvert.
- Message `pnj` ajouter avec route : déjà refusé avant (motif de `lire_preparation` -> retrait -> erreur) ; non modifié.
- Message `preparation` complet (poste qui renvoie tout) et scénario chargé : non refusés, volontairement (le scénario enregistré hors zone doit se charger, navire invalide avec motif, comme aujourd'hui). Conséquence : un poste qui enverrait une route hors zone par `preparation` plutôt que par `route` la verrait acceptée en rouge ; non vérifié si le poste instructeur utilise ce chemin pour éditer des routes.
- `deplacer` en préparation : ne porte pas de route.

## Tests
- `.venv\Scripts\python.exe -m pytest tests/serveur/test_trafic_route_hors_zone.py -m "not lent" -q` : 1 passed.
- `... -m pytest tests/serveur tests/scenarios -k "trafic or route or preparation or cabine" -m "not lent" -q` : 136 passed, 193 deselected.
- Preuve d'échec sans le changement : copie du chantier dans un dossier temporaire (TEMP\avant_route, supprimé ensuite) avec les lignes retirées de `salle.py` : le test échoue (`accuse` au lieu de `erreur`). Réserve : le serveur de test étant lancé par sous-processus, l'import de `pytheas` dans la copie est probable mais pas prouvé ; l'échec observé est cohérent avec l'ancien comportement.

## Défauts pris
- Test dans un fichier neuf plutôt que dans `test_trafic_statut.py` (qu'il importe pour CIBLE et ROUTE).
- Zone chargée par `charger_zone` à chaque ordre de route (même appel que `lire_preparation`, qui le refait ensuite).

## Références
`docs/50_postes.md` § 9.2, § 10.2 ; `.claude\taches\trafic_route_hors_zone.md` ; `pytheas/serveur/salle.py` (`controler_route`, `regler_route`, `lire_preparation`) ; `pytheas/serveur/reseau.py` (`_pnj_route`).
