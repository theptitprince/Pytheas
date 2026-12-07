<!-- ETDEL © 2026 — journal de la recette : marée lue par la vue 3D (tout_en_un contre vue3d), 28/11/2026 -->
# Marée de la vue 3D : tout_en_un contre vue3d

Copies figées de `main` (Pytheas `chantiers\recette`, Phileas `chantiers\recette_phileas` d4be821), rien modifié, rien commité. Serveur `python -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/manche_eflexer_maquette.toml` (zone `manche`, marée du monde, coefficient 95, Le Havre, PM au début de l'exercice : `maree_pm_h = 0`), ports 47970/47971 ; un Godot à la fois, hors écran, pilote `--script` hors dépôt qui lit `Passerelle3D._maree_cible`, `_maree_affichee`, `_zone.maree`. Navire joué dans le chenal, 1 km avant les musoirs (pas à quai : le scénario n'en a pas).

## Verdict : (a) est vrai, (b) est faux
| Rôle | 5 s | 30 s | 120 s | Capture |
|---|---|---|---|---|
| `tout_en_un --passerelle` | cible 0,00 / affichée 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | `mv_tout_passerelle.png` |
| `tout_en_un` (carte) | 0,00 / 0,00 (vue 3D créée mais masquée) | 0,00 / 0,00 | 0,00 / 0,00 | `mv_tout_carte.png` (carte, pas de vue 3D visible) |
| `vue3d --passerelle` | 7,93 / 7,93 | 7,93 / 7,93 | 7,93 / 7,93 | `mv_vue3d.png` |
`zone.maree` = 0,0 dans les trois cas. Le « rattrapage en 2 s » n'existe pas : la ligne de journal « marée au navire 0.00 m » de `tout_en_un` est la marée affichée, qui ne bouge plus. Sur les captures : `vue3d` montre l'eau à hauteur des quais et digues du Havre ; `tout_en_un` montre les mêmes quais très au-dessus de l'eau (mer dessinée à la marée 0, soit 7,93 m trop bas).

## Cause
- `reseau/protocole.gd:465-466` : `tout_en_un` reçoit le flux `etat` (vérité), `vue3d` le flux `monde`.
- Serveur : `publication.py:797` ajoute `champs_locaux_monde` (donc `maree`) aux navires du seul `message_monde` ; `message_etat` (l. 247-282) ne l'ajoute pas.
- Poste : `protocole.gd:4162-4175` (`lire_etat`) ne lit pas `maree` ; `EtatNavire.maree` reste NAN (défaut l. 948). Seul `lire_monde` la lit (l. 4217).
- Vue : `passerelle_3d.gd:923` `regler_maree(navire.maree si fini, sinon _zone.maree)` ; `_zone.maree` = marée fixe de la zone (`protocole.gd:3214`, 0 pour `manche`) ; `poste.gd:1129` appelle `recevoir_etat` avec l'état reçu, quel que soit le flux.
- Constat 3 de `recette_a3.md` à corriger : « probablement seulement la ligne de journal » est faux, c'est la hauteur de l'eau.

## Plus petite correction (non codée)
Publier la marée aussi dans l'`etat` (précédent : `portes_fermees`, 0.29.0, ajoutées aux deux flux) :
1. Pytheas `publication.py`, `message_etat` : pour chaque navire de `navires`, `{**navire, **champs_locaux_monde(exercice, instantane, navire)}` (navires joués seulement suffit ; ne pas modifier les dicts partagés).
2. Phileas `reseau/protocole.gd` : canonique de l'etat (l. ~3586-3592) `nv["maree"] = l.nombre_ou_null_facultatif(o, "maree", chemin)` ; `lire_etat` (l. ~4175) `en.maree = NAN if o["maree"] == null else float(o["maree"])`. Aucun changement dans `passerelle_3d.gd`.
Interface du protocole : à faire par l'agent principal (Pytheas `publication.py`, `protocole.gd`) ; ajouter `maree` (et `visibilite`) à la description de l'etat dans `docs/50_postes.md`/protocole.

## Non vérifié
Hauteur de l'eau contre un quai cartographié (navire en chenal, non à quai) ; rendu réel à l'écran ; PM exacte du coefficient 95 contre la table (7,93 m lu, valeur du serveur).

## PID
Serveur 4856 (python, enfant du lanceur bash) arrêté ; 3 Godot sortis seuls (SORTIE=0, aucun SCRIPT ERROR) ; ports 47970/47971 libres.

## Références
Utilisés : `recette_maree_vue.md`, `recette_commun.md`, `journal\recette_a3.md`, `poste\passerelle_3d.gd`, `reseau\protocole.gd`, `poste\poste.gd`, `pytheas\serveur\publication.py`. Utiles : `docs/50_postes.md`, `docs/30_monde.md`.
