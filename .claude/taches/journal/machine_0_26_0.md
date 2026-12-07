Rapport — machine 0.26.0 : Demi en avant, lancements alternés, puissance des lignes à pas fixe (agent propulsion, 12/11/2026)

**Fichiers modifiés (point 3 seulement ; points 1 et 2 : aucun changement, causes ci-dessous)**
- `Pytheas/pytheas/serveur/physique/helices.py` : l'hélice à pas fixe en quatre quadrants publie aussi `puissance` = 2π·n·Q (W) dans ctx["helices"][i] ; en-tête du module à jour.
- `Pytheas/pytheas/serveur/publication.py` : pour un navire à pas fixe à machine dynamique dont `commandes.puissance_max_ligne` donne la puissance maximale (les sept deux-temps), l'état publie « puissances » (kW, une par hélice), le champ déjà défini pour le pas variable ; absent sinon. En-tête à jour (39 octets au plus pour une ligne).
- Tests ajoutés : `tests/propulsion/test_quatre_quadrants.py::test_puissance_absorbee_dans_les_quatre_quadrants` et `tests/serveur/test_puissance_pas_fixe.py` (KVLCC2 publiée, ferry d'Hiroshima absente).
- Phileas non touché : `onglet_conduite.gd::_jauge_charge` lit déjà `etat.puissances` et `navires[].puissance_max`, que `commandes.py` tire de `puissance_MCR_kW`. La jauge des deux-temps passe donc d'elle-même de « RPM » à « LOAD ». Pas d'import Godot, puisque rien n'a changé dans Phileas.

**1. Demi en avant depuis l'arrêt : cause trouvée, déjà corrigée en 0.25.0, rien touché**
- L'essai de la fiche tient le navire stoppé pendant 10 min (`cinematique=True`) : c'est un point fixe.
- Les hélices du Marco Polo et de l'élancé (P/D élevé, J de service ≈ 0,85) demandent au point fixe environ 2,0 fois le couple MCR au régime MCR (Marco Polo : K_Q0 0,0404, q0 = 2,04).
- Avec le limiteur du KVLCC2 recopié avant 0.25.0 (0,4 + 0,6·n/n_MCR), l'arbre s'établit sous 90 % du régime de Demi.
- Depuis 0.25.0, `estimer_navire` relève `a` pour garder 1,1 fois le couple au point fixe sous 60 % du régime (contrôle du § 5.4) : [0,55 ; 0,45] pour le Marco Polo, [0,65 ; 0,35] pour l'élancé. Cette méthode suit le § 5.4 ; je ne l'ai pas étendue à 68 % (Demi) faute de source.
- Relevés (code actuel, et limiteur [0,4 ; 0,6] posé en mémoire pour comparer) :

| Navire | Demi (tr/min) | Régime à 10 min, limiteur actuel | Avec [0,4 ; 0,6] | Navire libre |
|---|---|---|---|---|
| Marco Polo | 69,52 | 90 % à 108 s, établi à 63,98 tr/min (92,0 %) | 60,98 tr/min (87,7 %) : non atteint | 90 % à 108 s, 99 % à 222 s, 13,9 nœuds à 10 min |
| Élancé | 70,88 | 90 % à 109 s, établi à 65,34 tr/min (92,2 %) | 60,44 tr/min (85,3 %) : non atteint | 90 % à 108 s, 99 % à 220 s |
| Transporteur K | 68,15 | 90 % à 108 s, établi à 92,8 % (limiteur [0,4 ; 0,6] inchangé) | — | 99 % à 222 s |

- Les 108 s, communs à tous les deux-temps, sont fixés par la consigne filtrée (τ = 50 s). Au point fixe, le régime reste borné par le limiteur de couple ; navire libre, il atteint Demi dès que J monte.
- L'entrée « Machine : Demi en avant… » de l'À faire 0.26.0 (doc 10) est donc périmée.

**2. Lancements alternés : même cause que l'E4-8 du KVLCC2, pas le dimensionnement ; rien touché, aucun navire réestimé**
- Depuis l'arrêt, condition de la règle UR M61 (12 lancements alternés, compresseurs arrêtés, essai en mémoire), tous tiennent la règle. Lancements obtenus avant refus et bar par lancement :

| Navire | Lancements depuis l'arrêt | bar par lancement |
|---|---|---|
| KVLCC2 | 12 | 1,52 à 2,12 |
| VLCC | 12 | 1,52 à 2,12 |
| Marco Polo | 17 | 1,09 à 1,31 |
| Panamax | 18 | 1,03 à 1,19 |
| Blandine Delmas | 20 et plus | 0,9 à 1,0 |
| Transporteur K | 20 et plus | 0,68 à 0,73 |
| Élancé | 20 et plus | 0,57 à 0,60 |

- L'essai de la fiche (`essais_j4.lancements`) inverse toutes les 45 s une machine qui tourne vers 21 tr/min, navire tenu stoppé. Chaque inversion freine l'arbre à l'air depuis environ 0,28 n_MCR avant de le relancer. Elle coûte 2,3 à 2,9 fois l'air d'un lancement depuis l'arrêt (sur les 10 premières secondes ; KVLCC2 : 4,18 bar contre 1,52).
- Comme le couple de l'air suit p − 1, la consommation s'emballe quand la pression baisse.
- Le nombre d'inversions réussies suit la constante de temps de l'arbre 2π·I·n_MCR/Q_MCR (inertie en D⁵ de la méthode) et le seuil d'air de freinage :

| Navire | Inversions réussies | 2π·I·n_MCR/Q_MCR |
|---|---|---|
| Élancé | 12/12 | 3,0 s |
| Transporteur K | 12/12 | 3,7 s |
| Blandine Delmas | 10/12 | 4,8 s |
| Panamax | 9/12 | 5,5 s |
| Marco Polo | 8/12 | 5,9 s |
| VLCC | 7/12 | 8,2 s (air de freinage à 25 %) |
| KVLCC2 | 5/12 | 8,2 s (air de freinage à 30 %) |

- Choix : la consommation recopiée du KVLCC2 (0,016/s) laisse aux estimés au moins la marge du KVLCC2 sur la règle. La recaler navire par navire comme le KVLCC2 (12 lancements tout juste) l'augmenterait sur cinq navires, et ces navires tomberaient vers 5/12 à l'essai d'inversion. L'écart du KVLCC2 vient de sa consommation ESTIME calée sur des lancements depuis l'arrêt, pas de ses bouteilles publiées : gardé, tel que consigné.

**3. Puissance des lignes à pas fixe : fait, sans effet sur le mouvement**
- Mouvement au bit près : KVLCC2, Marco Polo, ferry d'Hiroshima et chalutier, 300 s avec inversion et barre, machine du jeu ; empreinte SHA-256 de η, ν, actionneurs et régimes identique avec et sans la clé `puissance`.
- Taille de la trame (exercice en mémoire, zone d'essai, 12 nœuds) : partie navire de 616 octets (KVLCC2) et 755 octets (Marco Polo), sous le budget de 850. Ferry d'Hiroshima inchangé, 790 octets, sans le champ. Exemples publiés : 10 183 kW pour le KVLCC2, 7 658 kW pour le Marco Polo.
- Protocole : version 1 gardée. « puissances » était déjà facultatif (tableau de nombres ou null) ; aucun champ nouveau.

**Vérifications**
- `pytest tests/propulsion tests/hydro tests/noyau tests/navires tests/serveur` : 1 891 réussis, 4 échecs attendus (xfail), 1 échec hors de mon périmètre. L'échec : `tests/noyau/test_protocole.py::test_constantes_communes_identiques`, `ACTIONS_PNJ` vaut ['ajouter','retirer','livree'] dans `protocole.py` et ['ajouter','retirer'] dans `protocole.gd` (travail en cours de la tâche trafic et protocole).
- Banc complet : `.venv/Scripts/python.exe -m pytheas.banc_essais --complet --rapport --sortie %TEMP%\banc_machine_0_26`, 1 h 43 min, code 1 (le banc rend 1 tant qu'il reste des non-conformités ; il en reste 4).
- Comparaison ligne à ligne avec `%TEMP%\banc_pas_manoeuvre`, durées et coûts mis à part. Aucune ligne ne bouge sur les 17 autres navires. Deux lignes bougent, toutes deux sur l'E-Flexer, et aucune ne vient de moi :
  - E4-10 « symétrie : pas ≥ 0,980 » : 516,0 s, NON CONFORME devenu relevé (décision d'ETDEL du 12/11, § 5.13). Non-conformités : 5 → 4 ; relevés : 727 → 728.
  - E4-10 « décharge normale, butée avant → pas nul » : 15,2 → 15,9 s, toujours conforme.
  - Cause des deux : `essais_j4.py` a été modifié à 02:18, après le banc de référence (01:52). L'E-Flexer, à pas variable, ne passe pas par le code touché.
- Écarts consignés : 10, inchangés. Aucun critère ne sort, aucun n'est touché.

**À faire hors de mon périmètre**
- Agent principal, `docs/10_physique.md` :
  - À faire 0.26.0 : retirer « Machine : Demi en avant… » (résolu en 0.25.0) et « Puissance absorbée des lignes à pas fixe » (fait).
  - Lancements alternés : consigner au § 5.13 « navires estimés mono : 7 à 12 inversions sur 12 en inversant une machine qui tourne, 12 et plus depuis l'arrêt ». Ou ouvrir une question : l'essai devrait-il compter des lancements depuis l'arrêt, condition de l'UR M61 ? Défaut : essai gardé, écart consigné.
- Agent principal, `PROTOCOLE_RESEAU.md` (lignes 1590 et 1635) : « puissances » est aussi publiée pour un navire à pas fixe dont la machine donne sa puissance maximale. Agent principal, `physique/__init__.py` : le tableau de ctx["helices"] ne liste pas les grandeurs des quatre quadrants à pas fixe (K_Q, Q, puissance, beta_4q, quadrant…).
- Agent validation, `banc_essais/fiches.py` :
  - Le libellé dit « machine stoppée » alors que l'essai inverse une machine qui tourne.
  - « possibles » moyenne les chutes en comptant les périodes refusées (chute nulle), donc surestime.
- Agent interface : dans `onglet_conduite.gd`, le commentaire de `_jauge_charge` dit « RÉG. », le titre affiché est « RPM ».

**Ce qui n'est pas vérifié**
- La jauge n'a pas été vue dans un lancement réel du conning ; vérifié seulement par la trame publiée et le code GDScript lu.
- L'essai des lancements depuis l'arrêt est le mien, en mémoire, pas un essai du banc.

Références — utilisés : `docs/10_physique.md` § 5.4, § 5.13, § 5.15 et À faire 0.26.0 ; `docs/40_navires.md` § 8.2 ; `docs/50_postes.md` § 11.9 ; `docs/recherches/j4_arriere_basse_vitesse.md` § 4.1, § 4.2, § 7 et § 8 ; IACS UR M61 (par la note J4) ; `navires/kvlcc2/navire.toml` [machine.dynamique] ; `pytheas/outils/estimer_navire.py` (famille mono) ; `pytheas/banc_essais/essais_j4.py` et `fiches.py`. Utiles : MAN B&W S80MC-C8.2 Project Guide, chapitres de l'air de lancement et du diagramme de charge (limiteur de couple au point fixe) ; Mournianakis 2015.
