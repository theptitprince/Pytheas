Rapport — scenarios_conformite (10/11/2026)

Fichiers modifiés :
- `pytheas/commun/bibliotheque.py` (`lire_scenario`) : la racine n'admet que `identite`, `simulation`, `environnement`, `navires` ; toute autre section est refusée et nommée (§ 10.1).
- `pytheas/serveur/scenario/__init__.py` : en-tête et docstring conformes au § 10.1 (situation de départ, aucun déclencheur ni mission ; chemin `enregistrements/scenarios/`).
- `pytheas/outils/rejouer.py` : `regler_modules_desactives(d.get("modules_desactives", ()))` avant `charger_exercice`, dans le `try` (un nom inconnu devient une ErreurRejeu).
- `tests/scenarios/test_cinematique.py` : 7 appels adaptés à `mouvements_initiaux` → (mouvements, aleas) et `etat_depart(..., aleas)` ; exigences inchangées.
- `tests/scenarios/test_scenario.py` : marque d'échec attendu du § 10.1 retirée.

Vérification : `pytest tests/scenarios tests/environnement -q` → 260 passed, 2 xfailed (les écarts 2 et 3). 18 fiches lues par `lire_navire`, scénario d'essai chargé sur la zone `essai`. Serveur réel (ports 0, `--sans-nmea`, enregistrements temporaires, 15 s) sur le scénario d'essai plus un chalutier de trafic sur route en boucle : rejeu IDENTIQUE au bit près. Même chose avec 35 nœuds de vent et `--sans-module vent` : IDENTIQUE ; sans le correctif, ÉCART dès le pas 0. Fichiers temporaires effacés.

Laissé (hors périmètre, marques d'échec attendu gardées) :
- Écart 2 (§ 9.2) : le défaut est `FIN_ROUTE_DEFAUT = FIN_STOPPER` dans `pytheas/commun/protocole.py`, et `FINS_ROUTE` n'a aucune valeur « garder cap et vitesse ». À faire par l'agent principal : une fin (ex. `continuer`) dans `FINS_ROUTE`, devenue `FIN_ROUTE_DEFAUT`, plus `PROTOCOLE_RESEAU.md` et les menus de Phileas. Côté `trafic/cinematique.py`, il faudra alors que `_suivant` rende None et que `_arret_au_point` soit faux pour cette fin : cap et vitesse gardés après le dernier point (je le ferai sur demande).
- Écart 3 (§ 9.3) : `FEUX_PECHE_ROUTE` est dans `pytheas/serveur/feux_navire.py`, à qui ajouter `"mat_avant"`. À confier à l'agent qui possède ce fichier.

Doutes : sous Windows, mes écritures en Python avaient passé 5 fichiers en CRLF ; je les ai remis en LF (diff vérifié). `bibliotheque.py` a d'autres modifications non commitées qui ne viennent pas de moi : je n'y ai touché qu'aux lignes de `lire_scenario`.
