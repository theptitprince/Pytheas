<!-- ETDEL © 2026 — journal route_a_terre : controler_route refuse un point tournant à terre -->
# route_a_terre (30/11/2026)

`salle.controler_route` : après le test d'emprise, un point tournant à terre (`zone.a_terre(n, e)`) est refusé, sauf le
dernier point de la route (accostage, « à quai »). Motif : « navire « x » : point tournant n° k à terre (n = …, e = …) ».
Tests : `tests/serveur/test_route_a_terre.py` (zone factice ; 11 scénarios livrés rejoués par `controler_route`).

## Texte proposé pour docs\50_postes.md § 9.2 (à ajouter à la fin de la 1re puce, après « cap tenu) »)
« Un point tournant à terre (fond de la grille au-dessus de la PM du coefficient 95, ou polygone de terre) est refusé
avec son motif, en préparation comme en direct, **sauf le dernier point de la route** (accostage d'un navire « à
quai ») ; un point sur un banc reste admis (le navire s'y échoue). »

## Contrôle commun au chargement d'un scénario
`salle.motifs_lieu(zone, zone_nom, n, e, route, nom)` : emprise de la position puis `controler_route`, commune à `lire_preparation` et `preparation_depuis_scenario` (qui n'en posait aucun : motif nul). Un scénario fautif se charge ; le navire porte son motif. Lancement inchangé : `navires_valides` écarte les navires à motif, refus « aucun navire valide » s'il n'en reste aucun. Les 11 scénarios livrés : motifs nuls. Scénario « test » d'ETDEL (copie au scratchpad, zone le_havre absente de la copie, essai en zone manche) : s'ouvre, motifs nuls. Réserve : `python -m pytheas.serveur --scenario` sert encore le fichier tel quel (`Salle.scenario_source`, `__main__`), motif ignoré.

