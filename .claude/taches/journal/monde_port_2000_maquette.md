# Port 2000, étape 5 : maquette grise (15/11/2026)

Faite par l'agent principal, sans agent : la chaîne existait, il n'a fallu que la lancer. Maître et MNT maître au gel 2 (validé par ETDEL le 15/11/2026, repère à poser au commit), inchangés.

## Fait
- **Fiche** (`config/zones/port_2000.toml`) : table `[vues_3d]`, sept vues à 25 m (chenal, darse, zone d'évitage, bassin Ducrocq vers René Coty, sommet 5 vu de l'Est, sas Quinette, Eure) ; cadrage ESTIME, œil et cibles aux milieux des `[profils]` ou aux centres des fonds dragués.
- **Outil** (`outils/monde_3d/generer.py`) : le bilan du bâti s'arrêtait sur une zone sans bâtiment (`max()` d'une liste vide) ; il rend la main quand il n'y a rien à compter. Seul changement.
- **Monde** (`build/godot/`, qui ne porte plus que Port 2000) : 48 tuiles de 1 km (603_469, toute sous le ZH et sans ouvrage, n'a pas de 3D, § 7.5.2), 373 443 triangles de terrain et 6 493 d'ouvrages, 15,4 Mo de tuiles ; `bathy/port_2000.bin` 1 400 × 1 400 mailles de 5 m ; `balisage.json` et `obstacles.json` vides (étape 6). Version `092da5b4cd36` après `donnees_moteur`.
- **Contrôles du générateur**, tous passés : altitude des tuiles égale au MNT maître ; bords de terrain identiques entre tuiles (81 bords) ; 190 ouvrages à leur position (0,04 mm) et à leur cote (0,000 mm) ; aucun jour au bord d'une dalle ; bathymétrie du moteur égale au MNT maître ; manifeste exact. Deux passes du générateur : même version (`5fef645eae74`).
- **Non construits, sans cote au maître** : les trois bateaux-portes des formes de radoub de l'Eure (`PDM-SLCONS-0093` à `0095`) et deux lignes d'OSM de catégorie 1 (`PDM-SLCONS-0100` à 604 654 / 470 458, `-0101` à 606 318 / 470 356). Les formes paraissent ouvertes sur l'Eure ; les coter rouvrirait le gel 1.
- **Pytheas** (chantier `geo_monde`) : monde copié dans `monde\port_2000\` (hors git) ; scénario `pytheas/banc_essais/scenarios/port_2000_eflexer_maquette.toml` : E-Flexer à 8 nœuds au milieu du profil « chenal, en travers » (603 900 / 469 875 ; 49,4701882° N, 0,1004075° E), cap vrai 132,654° (grille 131,560 + γ 1,094) vers le milieu de l'entrée de la darse, à 648 m ; mi-marée, sans vent ni courant. Serveur lancé sans fenêtre 10 s (ports éphémères, le 47300 étant pris par une autre session) : 500 pas, calcul moyen 0,9 ms. Hauteurs d'eau lues par le chargeur à mi-marée : 19,89 m au départ, à l'entrée et à la zone d'évitage (15,1 + 4,79), 19,39 m au bassin Ducrocq, 9,69 m au bassin Bellot, 0 sur un terre-plein.

## À voir par ETDEL
- Sommet 5 vu de l'Est (`maquette_sommet_5_est.png`) : hors du patch, à l'Ouest de l'éperon, le terrain est le relief brut, le pilote n'étant pas chargé.
- Bassin Bellot et Eure : l'eau y est au niveau de la mer (un port, un zéro tant que l'écluse n'existe pas côté moteur).

## Essai d'ETDEL (15/11/2026)
- Maquette essayée dans le simulateur : « Port 2000 me semble bien », puis « on valide en gris, on peut continuer ». Second scénario à sa demande, `port_2000_eflexer_eure.toml` : E-Flexer arrêté au centre du chenal de 4,0 m du bassin de l'Eure (605 424,6 / 471 583,4 ; 49,4852840° N, 0,1218968° E), cap vrai 19,223°, 8,89 m d'eau à mi-marée ; serveur éprouvé 10 s sans fenêtre.
- Commande de la cabine : `--navire propre` (nom du navire au scénario), pas `eflexer`.
- **La carte marine ne s'affiche pas sur un monde de Monde** (remarque d'ETDEL) : `_charger_monde` de `pytheas/commun/zone.py` rend `terres=()` et un paquet sans carte ; les cellules S-57 ne font pas partie du monde livré (§ 7.12.1). Tâche à part, côté Pytheas et Phileas : `.claude/taches/carte_monde.md`, à lancer sur ordre d'ETDEL.
- Gel 2 commité le 15/11/2026 (`7149c69`, repère `port_2000-gel-2`).

## Non fait, non vérifié
- Phileas n'a pas été lancé sur ce monde (aucune fenêtre ouverte) ; cellule non ouverte dans OpenCPN.
- Aucun commit, dans aucun dépôt.

## Références
Documents utilisés : `docs/30_monde.md` § 7.5.2, § 7.8.1 (étape 5), § 7.8.4, § 7.12.1, § 7.13.2 ; `.claude/taches/monde_le_havre_maquette.md` ; `chantiers\geo_monde\pytheas\banc_essais\scenarios\le_havre_eflexer_maquette.toml`.
Documents utiles : `.claude/taches/journal/monde_port_2000_fonds.md` ; `.claude/taches/ecluse_plans_eau_etude.md`.
