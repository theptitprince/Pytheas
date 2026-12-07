<!-- ETDEL © 2026 — journal : scénarios et emprise (30/11/2026) -->
# Scénarios et emprise de la zone essai

Commit 707841b sur chantier/scenarios_emprise : essai_radar_manoeuvre_cibles.toml.
Emprise de essai (plan) : n 82062 à 106062, e 126029 à 150029 (±12 km). Dernier point de chaque route ramené à 1 km du bord, même direction depuis le point précédent (plan, PlanMonde).

| Navire (point) | Avant | Après |
|---|---|---|
| collision30 (2) | 46,2021987 / −7,0231032, 80,1 km | 45,9838011 / −6,1405169, 7,6 km |
| route90 (2) | 46,6774902 / −5,9471369, 80,1 km | 46,0947929 / −6,0953904, 14,3 km |
| giration (5) | 46,6635540 / −6,0285893, 80,4 km | 46,0977370 / −6,0282958, 17,4 km |
| vitesse (3) | 45,2951145 / −6,4020514, 80,2 km | 45,8969597 / −6,0930246, 8,9 km |

Preuve : controler_route passe pour les quatre routes (zone essai). Rendu radar des rencontres (CPA) non recalculé.

## Autres points hors emprise (non corrigés)
- essai_radar_manoeuvre_deux : x_route 2, y_vitesse 2 et 3, z_rencontre 2.
- essai_radar_manoeuvre_porteur : croiseur 1, rattrape 1.
- Les 5 scénarios de zone manche : non évalués ici (monde\manche absent de cette copie, zone introuvable).
- Positions de départ : aucune hors emprise.

## Point 2 : pourquoi cibles « valide » et trafic « refusé »
controler_route contrôle tous les points (salle.py:429), pas seulement le n° 1. Mais le chargement d'un scénario ne l'appelle pas : preparation_depuis_scenario (salle.py:237-275) fabrique la préparation sans clé « motif » (donc null) et sans contrôle de route, ni de position. Le motif n'apparaît qu'après un message de l'instructeur (glissé, etc.) qui passe par lire_preparation, laquelle appelle controler_route (salle.py:387) ; d'où « point n° 1 » sur trafic après glissé (recette_a2), le premier point fautif étant le n° 1 pour lui.
Trois chemins d'appel actuels : édition de la préparation lire_preparation salle.py:387 ; route d'un navire en préparation preparation_route salle.py:961 ; en direct ajout de PNJ salle.py:1027 et regler_route salle.py:1067. Chargement d'un scénario : aucun.
Changement : dans preparation_depuis_scenario, après la construction de chaque navire, mettre « motif » par les mêmes contrôles qu'à lire_preparation (position dans l'emprise l.368, controler_route pour une route sans cabine) ; le plus simple : une fonction commune qui renvoie la liste des motifs, appelée par lire_preparation et preparation_depuis_scenario. À faire sur chantier/route_a_terre (fonction controler_route déjà modifiée là).

## Références
Utilisés : recette_scenarios.md, recette_a2.md, salle.py, zone.py.

## Suite : deux et porteur (commit 35f8636)
Même méthode (1 km du bord, ESTIME). x_route 2 : 45,2495083 / −6,1253484 (80 km) -> 45,8954573 / −6,1267945 (8,2 km). y_vitesse 2 : 48,7505560 / −6,1087895 (309 km) -> 46,0944361 / −6,1034556 (13,4 km, vitesse 14 gardée) ; son point 3 (375 km) supprimé, il se confondait avec le point 2 écrêté. z_rencontre 2 : 46,1929117 / −7,0366938 (80 km) -> 45,9708617 / −6,1393269 (6,3 km). croiseur 1 : 45,7893262 / −7,0010874 (80 km) -> 46,0122509 / −6,1431353 (9,0 km). rattrape 1 : 46,7209734 / −6,1065151 (80 km) -> 46,0943543 / −6,1053033 (10,4 km). « mouille » garde statut = "mouillage".
Zone manche et petits fonds : les 7 scénarios (5 manche, 2 petits_fonds) n'ont qu'un navire « propre », sans route, position dans l'emprise, hors terre : aucun fautif. Les 12 scénarios passent position et controler_route.
CPA (cinématique rectiligne, points de route suivis, propre en route droite, 0 à 3600 s) avant = après : croiseur 0,18 NM à 1024 s ; rattrape 0,10 NM à 1196 s ; x_route 1,38 NM ; y_vitesse 0,10 NM à 2125 s ; z_rencontre 0,59 NM (routes en « continuer » : même droite). Écart < 0,1 NM partout. Non vérifié : giration des cibles aux virages, exercice réel.
