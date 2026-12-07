# Rapport : pilote_source (11/11/2026)

Aucun commit. `pytheas/serveur/physique/`, `dist/` et `docs/` non touchés.

## Fichiers
- `pytheas/serveur/monde.py` : `sources_absentes(navire)` ne regarde plus que les instruments en service posés par l'exercice (§ 6.10) ; l'afficheur éteint n'y entre plus (§ 6.5). Le relevé des réglages des cabines au début du pas et `_pas_entame` (le réglage journalisé au pas suivant) retirés : ils n'existaient que pour ce lien, et les réglages des cabines sont de nouveau sans effet sur l'état simulé. Gardés : refus du mode cap et du passage à une source hors service, `surveiller_source` à chaque pas (retour en HAND, alarme), accusé du pilote dans `reseau.py`, voyant de Phileas.
- `pytheas/serveur/pilote.py` : docstring (source absente = instrument hors service ; l'afficheur éteint ne la retire pas).
- `tests/serveur/test_pilote_source.py` réécrit : gyro retiré des instruments en préparation, exercice lancé ; mode cap refusé (accusé manuel + `source_absente`, état publié idem), compas magnétique choisi : mode cap, alarme tombée ; afficheur gyro éteint puis rallumé : le pilote reste en cap sans alarme ; rejeu de la session.
- `tests/capteurs/test_pilote.py` : titre de section (§ 6.10) et docstring : la perte en cours d'exercice est la panne à venir (J22).
- `bibliotheque/cabines/exemple_materiel_etdel.toml` : `gps,loch,anemometre` → `gps,loch,rd33` ; `gyro,ais` → `gyro,fa170`.

## Vérifications
- Les 5 configurations de `bibliotheque/cabines/` passent `lire_configuration` ; l'ancienne ligne `gyro,ais` est bien refusée.
- `.venv/Scripts/python.exe -m pytest tests -q -m ""` (lents compris) : 2 281 passés, 4 xfail, 0 échec.
- Serveur réel avec session enregistrée et `rejouer --sans-trace-fine` identique (code 0) : par `test_pilote_source.py`.

## Laissé, doutes
- `surveiller_source` reste appelé à chaque pas alors qu'aucune source ne disparaît encore en cours d'exercice : c'est le point d'entrée des pannes (J22), sans effet sur l'état tant qu'aucune ne manque.
- Hors périmètre : la copie de l'exemple dans `dist/` nomme toujours `anemometre` et `ais` (refusée au chargement) ; elle sera remplacée à la reconstruction du dossier d'essai. Agent principal : `pytheas/commun/PROTOCOLE_RESEAU.md` ligne 818 dit encore « instrument de la source hors service, ou son afficheur éteint : gyrocompas arrêté » ; retirer « ou son afficheur éteint… ». Plus aucune mention ailleurs dans `pytheas/serveur`.
- Non vérifié : Phileas (rien n'y change).
