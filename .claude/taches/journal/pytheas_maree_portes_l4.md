# Lot L4 — état des portes d'écluse dans `champs` (chantier/maree_portes)
- `PROTOCOLE_RESEAU.md` § 6 `champs` : ligne `portes` ajoutée telle quelle.
- `protocole.py` : `champs.portes` facultatif (`[]`), objets `{id, nom, ouverte, segment}`, segment = exactement deux points [n, e] (`_segment_porte`).
- `publication_champs.py` : `portes` rempli depuis `monde.portes_ouvertes(t)` (t = instant du pas) et `Porte.segment` (n, e) ; champ absent sans portes.
- `exemples_protocole/champs.json` (deux portes, trame et « lu ») ; invalides : `champs_porte_segment_a_trois_points`, `champs_porte_sans_ouverte`.
- Preuve zone d'essai : message `champs` (stub d'exercice, pas 1500, même scénario) identique au bit près avant/après (json trié, `cmp`).
- Preuve réelle : zone `manche` + marée/plans d'eau de `chantiers\maree_plans_eau\maree` (via `_construire`, un serveur complet n'a pas été lancé) : 10 portes, toutes fermées à cet instant ; encoder → lire → encoder → lire stable.
- Suite rapide : 2468 réussis, 65 sautés, 3 xfail. Copies `tests` et `monde\manche` effacées.
- Pas fait / pas vérifié : aucun serveur ni poste réel lancé ; pas de test unitaire neuf dédié (les exemples valides/invalides du jeu commun portent l'essai) ; état « ouverte » vrai non observé sur le monde réel (couvert par les tests de L2) ; docs/ non touchés (hors périmètre) ; Phileas (L5) à faire.
Références : docs/00_cadre.md, docs/90_organisation.md, docs/10_physique.md § 5.8, docs/30_monde.md, PROTOCOLE_RESEAU.md.
