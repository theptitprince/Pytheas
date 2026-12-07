<!-- ETDEL © 2026 — compte rendu de la tâche trafic_statut_0_26_0 (agent scenarios), 12/11/2026 -->
# Statut de navigation et livrée du trafic, part serveur et protocole (aucun commit)

## Fichiers (dépôt Pytheas)
- `pytheas/commun/protocole.py` : `STATUTS_TRAFIC`, `ACTION_LIVREE` (dans `ACTIONS_PNJ`) ; `statut` dans `preparation.navires[]`, `pnj.navire`, les points de route (absent quand il est null) et `etat.navires[]` ; champ `livree` du message `pnj` ; statut refusé à un navire de cabine (comme la route).
- `pytheas/serveur/feux_navire.py` : table `STATUTS` (feux, feux de plus en erre, marques, état AIS) remplace les « situations » ; `situation_pnj(fige, statut, noms)`, `feux_pnj(..., erre, ...)`, `marques_pnj(situation)`, `statut_ais`.
- `pytheas/serveur/trafic/cinematique.py` : `CLE_STATUT` ; `avancer_pnj` prend le statut d'un point au passage (événement « point »), événement `statut` au journal.
- `pytheas/serveur/monde.py` : `statut_pnj` ; feux et marques selon statut, erre, nuit, visibilité.
- `pytheas/serveur/flux.py` : message AIS 1 du trafic avec l'état de navigation de son statut.
- `pytheas/serveur/publication.py` : `statut` publié pour le trafic (vérité, `etat` seulement) ; une ligne dans `_navire_pnj`.
- `pytheas/serveur/scenario/exercice.py` : statut au départ (`_etat_pnj`), `controler_statuts` (« peche » refusé sans feux de pêche), statut des points de route ↔ scénario, `changer_livree`.
- `pytheas/serveur/salle.py` : statut dans la préparation, le scénario écrit et relu ; `preparation_livree`, `regler_livree` ; contrôle « peche » d'une route en direct.
- `pytheas/serveur/reseau.py` : action `livree` (préparation et direct) ; description (zone, navires) recodée après tout changement du trafic en direct.
- `pytheas/commun/bibliotheque.py` (**hors du périmètre nommé**, indispensable : la préparation passe par un scénario TOML) : `[[navires]] statut` (navire non joué) et `statut` d'un point de route.
- `PROTOCOLE_RESEAU.md` : ligne 0.26.0 de la table des versions, objet route, `preparation`, `pnj`, `route`, `etat`, constantes, § 11. Trames : 4 valides et 4 refus nouveaux, `lu` de 31 trames complétés des seuls défauts nouveaux.
- Tests : `tests/scenarios/test_statut_trafic.py` (23), `tests/serveur/test_trafic_statut.py` (2), `tests/scenarios/test_feux_trafic.py` mis aux nouvelles signatures.

## Statuts, feux, marques, AIS (RIPAM ; ITU-R M.1371-5, message 1)
| statut | feux (nuit, visibilité < 2 milles) | de plus en erre | marques | AIS |
|---|---|---|---|---|
| `route` | mât(s), côtés, poupe (r. 23) | — | — | 0 |
| `mouillage` | mouillage avant, arrière, ponts (r. 30 a à c) | — | B | 1 |
| `non_maitre` | rouge 1, rouge 3 (r. 27 a) | côtés, poupe | BB | 2 |
| `manoeuvre_restreinte` | rouge 1, blanc 2, rouge 3 (r. 27 b) | mât(s), côtés, poupe | BLB | 3 |
| `tirant_eau` | feux de route + rouges 1, 3, 4 (r. 28) | — | C | 4 |
| `peche` | feux de pêche ; chalutier : feu de mât (r. 26) | côtés, poupe | VH | 7 |
| `echoue` | rouges 1, 3, feux de mouillage (r. 30 d) | — | BBB | 6 |

## Choix
- Statut `""` = par défaut : en pêche pour un navire de pêche, en route sinon (comportement antérieur gardé). Rangé dans `discrets["statut"]` seulement s'il est donné ; un point sans statut garde la forme canonique d'avant : routes et sessions antérieures inchangées au bit près.
- Le statut d'un point est pris quand le navire « passe » le point au sens de la route : au début du virage pour un point tournant, au point pour un arrêt ou un point sans changement de route.
- Erre = vitesse non nulle (le trafic stoppé l'est exactement ; vitesse fond, le trafic n'a pas de dérive). Changement voulu : un chalutier stoppé en pêche n'allume plus côtés et poupe (r. 26 b iii).
- Figé par un contact : `echoue` ou `non_maitre` l'emporte sur le statut donné, pour les feux, les marques et l'AIS.
- Statut seulement à la création et aux points de route (§ 9.3), pas de changement direct en cours d'exercice.
- Livrée en place : action `livree` du message `pnj` (pas de nouveau type de message) ; tout navire, en préparation (préparation changée, livrée inconnue refusée sans toucher au navire) ou en cours (`hasard` : une autre que la sienne et celles du même modèle) ; aucun effet sur le monde, notée aux événements (`anomalies.jsonl`), pas rejouée (elle ne change rien à l'état).
- En passant : la description (`navires`) n'était pas recodée après un ajout de trafic en direct ; elle l'est maintenant après tout changement du trafic en direct.

## Pour l'agent instructeur (Phileas)
**Envoyer**
- `pnj` `ajouter` : `navire.statut` (`""` : par défaut, sinon l'un de `STATUTS_TRAFIC`), en préparation comme en cours.
- `preparation` : `navires[].statut` pour un navire sans cabine (avec cabine : trame refusée).
- `route` : `route.points[].statut` (absent ou null : inchangé), réglage du point dans l'éditeur de route.
- `pnj` `livree` : `{"type":"pnj","action":"livree","nom":…,"livree": "" | <livrée du modèle> | "hasard"}`, en préparation et en cours ; accusé, puis zone, navires et salle.

**Montrer**
- Page « Trafic et routes » : choix du statut au départ (Par défaut, En route, Au mouillage, Non maître de sa manœuvre, Capacité de manœuvre restreinte, Handicapé par son tirant d'eau, En pêche, Échoué) ; choix de la livrée sur un navire existant (`salle.bibliotheque.navires[].livrees`, Au hasard, Par défaut), sans retirer le navire.
- Réglages du point : « Statut au passage » (inchangé par défaut) ; sur la carte, le point qui change le statut repérable.
- Liste du trafic : statut en vigueur `etat.navires[].statut` (vérité) et livrée appliquée `navires[].livree`.
- Refus en clair (`erreur.message`) : statut `peche` pour un navire sans feux de pêche, livrée inconnue.
- Vue 3D et cartes (agents rendu3d, interface) : feux et marques arrivent déjà par `etat` et `monde` ; à un nouveau message `navires`, la livrée d'un navire déjà présent se repeint en place.

## Vérification (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas`)
- `pytest tests/scenarios tests/serveur tests/noyau tests/capteurs` : 1 068 réussis, 1 en échec attendu : `test_constantes_communes_identiques` (`ACTIONS_PNJ` vaut encore `ajouter, retirer` dans `Phileas/reseau/protocole.gd`).
- Serveur réel sur ports libres (`--port-tcp 0 --port-udp 0 --sans-nmea`, enregistrements dans le dossier temporaire), dans `test_trafic_statut.py` : trafic ajouté en direct avec un statut, route dont le point 0 le change, statut et marques suivis dans `etat`, livrée changée en place (message `navires`), session rejouée : code 0.
- Lancement depuis un scénario TOML (chalutier en route qui passe en pêche à 40 m ; ferry au mouillage, livrée au hasard), `python -m pytheas.serveur --scenario … --duree 30` : événement `statut` au pas 971 ; `python -m pytheas.outils.rejouer` : « IDENTIQUE au bit près ». Fichiers temporaires effacés.

## Hors de mon périmètre, à faire
- Phileas `reseau/protocole.gd` : `livree` dans `ACTIONS_PNJ`, `STATUTS_TRAFIC`, formes canoniques (défauts `statut`, `pnj.livree`), nouvelles trames ; puis le poste instructeur selon la liste ci-dessus.
- `docs/50_postes.md` § 9.3, § 9.4, § 10.2 (statuts et leurs feux, règle de l'erre, défaut, livrée en place) ; `docs/20_instruments.md` § 6.6 (état AIS du trafic accordé à son statut) ; `CHANGELOG.md` « En cours ».
- Revoir mon ajout dans `bibliotheque.py`.

## Questions ouvertes (avec leur défaut)
1. Moment du changement de statut à un point tournant : défaut, au début du virage.
2. Changement de statut direct en cours d'exercice, sans route : défaut, non (§ 9.3).
3. Feux de pont au mouillage sous 100 m (r. 30 c : facultatifs) : défaut, allumés.
4. Capacité de manœuvre restreinte au mouillage (r. 27 b iv : feux de mouillage en plus) : défaut, non combinée ; un seul statut à la fois.

Constat : à la position `CIBLE` de `tests/serveur/test_deroule.py` (n 3 500, e 4 000), le KVLCC2 touche le fond une fois l'exercice servi ; mon test prend le ferry de 100 m.

## Suite (12/11/2026) : trafic ajouté avant le déclenchement publié sans statut
- **Cause** : un navire ajouté après le lancement, avant le déclenchement, est déposé dans le monde mais pas encore posé (pas suivant). L'aperçu publié en pause le montre, mais `Monde.est_cinematique` ne le connaissait pas : il passait par la publication d'un navire de cabine, sans `statut` (le poste lisait `""`), avec barres et régimes de son modèle.
- **Correction** (`pytheas/serveur/monde.py`) : `est_cinematique` et `statut_pnj` reconnaissent un navire de trafic déposé et pas encore au monde (`_depot_en_attente`), le statut par défaut venant des feux de son dépôt. Le calcul d'un pas ne change pas : ces deux fonctions répondent comme avant pour tout navire déjà au monde.
- **Tests** : `tests/scenarios/test_statut_trafic.py::test_9_3_trafic_ajoute_avant_le_declenchement_publie_avec_son_statut` (aperçu, puis premier pas : chalutier par défaut `peche`, navire au mouillage `mouillage`, publié en navire de trafic). Sans la correction, il échoue (`KeyError: 'statut'`). `tests/serveur/test_trafic_statut.py::test_trafic_ajoute_avant_le_declenchement_publie_avec_son_statut` : vrai serveur en préparation, Charger, ajout d'un chalutier, `etat` le publie `peche` avant le déclenchement et après (marques `VH`) ; session rejouée par `pytheas.outils.rejouer` : code 0.
- **Vérification** : `pytest tests/scenarios tests/serveur tests/noyau tests/capteurs` : 1 071 réussis, aucun échec (le `protocole.gd` de Phileas porte maintenant `livree` et `STATUTS_TRAFIC`).
- **Reste, laissé tel quel** : avant le premier pas, l'aperçu ne porte encore ni feux ni marques, ni pour un navire déposé ni pour le trafic du scénario au pas 0 : ils sont calculés au début de chaque pas. Défaut proposé : ainsi (le premier pas suit le déclenchement).
