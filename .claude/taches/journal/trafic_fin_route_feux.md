Rapport : trafic, fin de route (§ 9.2) et feux du navire de pêche (§ 9.3)

Fichiers modifiés
- `Pytheas/pytheas/commun/protocole.py` : `FIN_CONTINUER = "continuer"` ajouté en tête de `FINS_ROUTE`, devenu `FIN_ROUTE_DEFAUT`.
- `Pytheas/pytheas/serveur/trafic/cinematique.py` : fin « continuer » : cap et vitesse gardés après le dernier point (`_sortie_libre`, partagé avec « sans route ») ; événement `fin` émis aussi pour cette fin ; en-tête mis à jour.
- `Pytheas/pytheas/serveur/feux_navire.py` : `FEUX_CHALUT_ROUTE` = feu de mât avant + `FEUX_PECHE_ROUTE`, allumé pour un chalutier en route (r. 26 b ii) ; commentaires mis à jour.
- `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` : objet route, table des constantes, ligne 0.25.0.
- `Phileas/reseau/protocole.gd` : miroir de `FINS_ROUTE` et `FIN_ROUTE_DEFAUT`.
- `Phileas/instructeur/pnj/route_pnj.gd` : libellé « Garder cap et vitesse » (premier du menu de l'éditeur) ; `trace_routes.gd` : pas de symbole de fin pour « continuer », commentaires.
- `Pytheas/tests/scenarios/test_routes.py`, `test_feux_trafic.py` : les deux marques xfail retirées.
- Trames d'exemple : aucune ne dépend du défaut (toutes donnent `"fin": "boucler"`), aucune changée.

Vérifications
- `pytest tests/scenarios tests/noyau -q -m "not lent"` : 698 réussis (constantes Python et GDScript identiques).
- Serveur réel (ports libres, sans NMEA, `--enregistrements` temporaire), navire de trafic à 10 nœuds, route d'un point sans `fin` : point passé à 97 s, événement `fin: continuer`, puis 5,144 m/s et cap grille tenus jusqu'à 120 s. `rejouer --sans-trace-fine` : IDENTIQUE au bit près.
- `godot --headless --import` : aucune erreur. Poste instructeur sans écran contre le serveur pendant 60 s : session établie, aucun « SCRIPT ERROR » (seulement les fuites signalées à l'arrêt forcé).
- Feux : chalutier en route de nuit → mât avant, côtés, poupe, vert, blanc ; fileyeur → sans feu de mât.

Choix et doutes
- Feu de mât seulement pour le chalutier : la règle 26 c (autre que chalut) ne prévoit pas de feu de mât ; l'allumer violerait le RIPAM. Le § 9.3 dit « pêche » sans distinguer : à préciser dans le doc (navires/scénarios).
- Le feu de mât d'un chalutier doit être « en arrière du feu vert et plus haut » (r. 26 b ii) ; les modèles de pêche n'en ont qu'un, au sommet du mât des feux de pêche : position à vérifier par l'agent navires (§ 8.7).
- Attente au dernier point avec « continuer » : le navire, arrêté, garde cap et vitesse nulle (il ne repart pas). Non prévu par le § 9.2 ; à trancher.
- Compatibilité : une route sans `fin` (scénario ou trame) continue désormais au lieu de stopper ; aucun scénario enregistré n'a de route. Un poste antérieur refuse `continuer`.
- Le menu de l'éditeur de route n'a pas été ouvert pour de vrai (lancement sans écran seulement).

Hors de mon périmètre : `docs/50_postes.md` § 15 « À faire 0.26.0 » cite encore ces deux écarts (à retirer par l'agent principal).
