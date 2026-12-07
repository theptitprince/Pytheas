<!-- ETDEL © 2026 — compte rendu : trafic, état « à quai », étape 4 (miroir du protocole) -->
# Trafic à quai — étape 4 : miroir du protocole (17/11/2026)

Chantier `chantiers\instructeur_phileas`. Rien de commité, aucune fenêtre.

## Fichier et lignes
`reseau/protocole.gd` : l. 309-313 (`STATUTS_TRAFIC` + `"a_quai"` en dernier ; constante neuve `STATUTS_POINT_ROUTE`, même nom et mêmes valeurs que Python) ; point de route de `_canonique_route` (l. ~2873-2874) contrôlé contre `STATUTS_POINT_ROUTE`. `_statut_trafic` (création, état) inchangé : accepte `a_quai`.

## Lecteurs de STATUTS_TRAFIC hors de mon fichier (non modifiés)
- `instructeur/pnj/editeur_route.gd` l. 200, 379, 459 : liste des statuts d'un point de route, index `selected - 1` : doit passer à `STATUTS_POINT_ROUTE` (étape 5), sinon « À quai » y serait proposé.
- `instructeur/pnj/panneau_pnj.gd` l. 141, 363, 601, 688 : statut au départ ; reçoit `a_quai` automatiquement ; libellé « en clair » à vérifier (l. 684-688, `route_pnj.gd` l. 27 : table des libellés, étape 5).
- Aucun lecteur dans les appareils AIS ni ailleurs (grep `*.gd`).

## Vérifications
- `godot --headless --path . --import` (exe 4.7.2 console direct) : aucune ligne d'erreur ni de script.
- `verifier_protocole.gd` contre `chantiers\instructeur\pytheas\commun\exemples_protocole` : **199 trames valides relues à l'identique, 236 trames invalides refusées, 0 fautes ; conforme**.

## Douteux
Le nombre de trames n'est pas comparé à l'avant (pas de mesure antérieure) ; les trois nouvelles sont comprises dans les totaux.

## Références
**Documents utilisés** : `.claude/taches/trafic_a_quai.md` ; `journal/trafic_a_quai_1.md` ; `pytheas/commun/protocole.py`.
**Documents utiles** : `PROTOCOLE_RESEAU.md`.
