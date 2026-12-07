<!-- ETDEL © 2026 — compte rendu : trafic, état « à quai », étape 1 (protocole, feux, contacts) -->
# Trafic à quai — étape 1 : protocole, feux, contacts (17/11/2026)

Chantier `chantiers\instructeur` (Pytheas). Rien de commité, aucun serveur laissé en marche, aucune fenêtre.

## Fichiers et lignes
- `pytheas/commun/protocole.py` l. 270-276 : `"a_quai"` en dernier de `STATUTS_TRAFIC` ; nouvelle constante `STATUTS_POINT_ROUTE = STATUTS_TRAFIC[:-1]`. L. 1388-1389 : `_statut_au_point` lit `STATUTS_POINT_ROUTE` (a_quai refusé à un point de route, message `route` et routes de `preparation`). Création (`pnj.navire.statut`, `preparation.navires[].statut`) et `etat.navires[].statut` : `_statut_trafic` inchangé, a_quai accepté. Navire de cabine : déjà refusé par `_route_sans_cabine`.
- `pytheas/commun/bibliotheque.py` l. 244-245 (import), l. 1720-1721 : point de route d'un scénario TOML contre `STATUTS_POINT_ROUTE`. L. 1671 inchangée : a_quai accepté au départ d'un navire non joué, refusé pour un navire joué.
- `pytheas/serveur/feux_navire.py` l. 328 (déballage `STATUT_A_QUAI`), l. 343-345 : `STATUT_A_QUAI: (("ponts",), (), "", 5)`.
- `pytheas/serveur/contacts.py` l. 21 (en-tête), l. 195-196 (`_decider`) : un navire qui porte `discrets["quai"]` n'est figé par aucun `ouvrage:*` ; abordage, défense et échouage inchangés ; `releves` inchangé.
- `pytheas/commun/PROTOCOLE_RESEAU.md` : l. 46 (ligne 0.31.0 du tableau des versions), l. 246 (objet route, `statut` d'un point), l. 1950-1951 (constantes `STATUTS_TRAFIC`, `STATUTS_POINT_ROUTE`), l. 2133-2135 (historique des exemples).
- Exemples : `pnj_ajouter_a_quai.json`, `etat_statut_a_quai.json`, `invalides/route_statut_a_quai.json` (neufs) ; `invalides/pnj_statut_inconnu.json` : statut `a_quai` remplacé par `ancre` (il était l'exemple de statut inconnu).
- Tests : `tests/scenarios/test_statut_trafic.py` (`ATTENDUS` + a_quai ; refus au scénario par `ancre` au lieu de `a_quai` ; test neuf `test_9_3_a_quai_refuse_a_un_point_de_route`) ; `tests/hydro/test_figeage.py` (test neuf `test_9_1_navire_de_trafic_a_quai_ni_fige_par_un_ouvrage_ni_exempte_du_reste`, `quai` posé à la main).

## Lecteurs relevés, hors de l'étape 1 (non modifiés)
- Étape 2 : `exercice.py` `_etat_pnj` (l. 499-510), `controler_statuts` (l. 618), `preparer_pnj` (l. 653), `_verifier_contacts_depart` ; `cinematique.py` l. 754-760 (statut au point), `etat_depart`, `avancer_pnj`.
- Étape 3 : `salle.py` (statut transmis l. 267, 394, 472, 918, 1042-1047, 1143 ; `deplacer`).
- Sans changement nécessaire : `monde.statut_pnj` et `_feux_pnj`, `publication.py` l. 341, `flux.py` l. 293-294 (AIS 5 par la table ; `nmea.periode_ais_classe_a` traite déjà 5 : 3 min sous 3 nœuds).
- Étape 4 : `Phileas/reseau/protocole.gd` l. 309-310, 2871-2874, 2897-2900 ; `test_protocole.py::test_constantes_communes_identiques` compare `STATUTS_TRAFIC` (et `STATUTS_POINT_ROUTE` s'il est ajouté au miroir) : sauté ici, `chantiers\Phileas` n'existant pas ; contre le Phileas de `main`, il échoue jusqu'à l'étape 4.
- Étape 5 : `route_pnj.gd`, `editeur_route.gd`. Étape 6 : `docs/50_postes.md` l. 53 (liste des statuts), CHANGELOG.

## Vérifications
`D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/noyau/test_protocole.py tests/scenarios/test_feux_trafic.py tests/scenarios/test_statut_trafic.py tests/hydro/test_figeage.py tests/hydro/test_contact.py tests/scenarios/test_cinematique.py tests/scenarios/test_trafic_direct.py tests/scenarios/test_routes.py tests/serveur/test_trafic_statut.py tests/serveur/test_trafic_route_hors_zone.py` depuis la racine du chantier (`pytheas.__file__` = chantier) : **662 passed, 3 skipped** (25 s). Les trois sautés : constantes GDScript, `chantiers\Phileas\reseau\protocole.gd` absent.

## Défauts pris
- Constante publique `STATUTS_POINT_ROUTE` plutôt qu'un test « a_quai » écrit en dur à deux endroits : le miroir GDScript la reprend sous le même nom.
- Tout ouvrage est ignoré pour un navire à quai (étude, § 2), pas seulement « son » quai.
- Trames d'exemple : valeurs d'illustration (position de la zone d'essai, bit 11 = `ponts` de `NOMS_FEUX`).

## Douteux, non vérifié
- À l'étape 1, un navire a_quai n'est pas accosté : posé en eau libre, il y reste avec l'éclairage des ponts et AIS 5 (l'étape 2 le colle ou le refuse).
- Un Phileas antérieur refuse un `etat` qui porte `a_quai` : Pytheas et Phileas se livrent ensemble.

## Références
**Documents utilisés** : `CLAUDE.md` ; `.claude/taches/trafic_a_quai.md` ; `.claude/taches/journal/trafic_a_quai_etude.md` ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; code du chantier cité ci-dessus.
**Documents utiles** : ITU-R M.1371-5, message 1, état de navigation ; COLREG 1972 (RIPAM), règle 30 ; `docs/50_postes.md` § 9.3 ; `docs/10_physique.md` § 5.10.
