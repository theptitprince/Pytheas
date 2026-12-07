<!-- ETDEL © 2026 — compte rendu : trafic, état « à quai », étape 2 (accostage et cinématique) -->
# Trafic à quai — étape 2 : accostage et cinématique (17/11/2026)

Chantier `chantiers\instructeur` (`pytheas.__file__` = chantier). Rien de commité, pas de `git stash`, aucun serveur lancé, aucune fenêtre.

## Premier contrôle (avant la décision d'ETDEL)
Un flanc posé exactement sur la face est jugé « à terre » sur une partie des faces : la grille du fond (mailles de 5 m, terre au-dessus de la PM95, −7,94 m ZH) déborde le trait S-57 du quai.
- **port_2000** : 416 points sur 12 320 (3,4 %), retrait médian 0,20 m, 90 % sous 2,54 m, max 28,95 m (quai 174).
- **le_havre** : 115 points sur 1 032 (11,1 %), retrait médian 0,30 m, max 2,05 m.

Ailleurs, la cote sur la face est celle de l'eau devant. Arrondis d'un contour collé : δ jusqu'à 1,3·10⁻¹⁰ m.

**Décision d'ETDEL (17/11/2026)** : écarter au plus juste, au plus une largeur, sinon refus avec motif.

## Fichiers et lignes
- `pytheas/serveur/scenario/exercice.py` :
  - l. 128-130 : en-tête.
  - l. 173-174 : import de `CLE_QUAI` et `STATUT_A_QUAI`.
  - l. 187-190 : imports de `physique.contact`.
  - l. 202-206 : `PAS_ECART_QUAI = 0.01` et `TOLERANCE_FACE = 1e-3`, marqués ESTIME comme tolérances de calcul.
  - l. 521-522 (`_etat_pnj`) : `discrets["quai"] = True` pour un statut a_quai.
  - l. 652 (`preparer_pnj`) : le statut est passé à `_preparer_navire`.
  - l. 687-695 (`_verifier_contacts_depart`) : un ouvrage touché par un navire à quai n'est pas un « contact au départ ».
  - l. 760-767 (`_preparer_navire`) : `accoster` est appelé avant `controler_position` pour un navire de trafic a_quai.
  - l. 784 : vitesse imposée à 0 à quai.
  - l. 1147-1214 : `accoster` et `_distance_point_segment` (seconde passe : recherche sur deux critères).
- `pytheas/serveur/trafic/cinematique.py` :
  - l. 30-32 : en-tête.
  - l. 119 : import de `STATUTS_TRAFIC`.
  - l. 133-134 : `CLE_QUAI`, `STATUT_ROUTE`, `STATUT_A_QUAI`.
  - l. 759-760 : `quai` retiré à tout événement « point ».
  - l. 767-770 : statut a_quai et u > 0 donnent « route », avec l'événement « statut » (point visé).
  - Mouvements illustratifs inchangés.
- `tests/scenarios/test_trafic_a_quai.py` (neuf, 12 tests).

## Règle codée (`accoster`, fonction pure)
1. **Face** : l'obstacle `OUVRAGE` (indexé par le fournisseur d'environnement) le plus proche du contour posé, à au plus B ; à égalité, le premier dans l'ordre de la zone. Sinon, refus « aucune face de quai à moins d'une largeur ».
2. **Cap** : celui de la face ou son opposé, le plus proche du cap posé.
3. **Position** : pied de la perpendiculaire sur la droite de la face, plus (B/2 + k·0,01 m) vers l'eau. k part de 0 et s'arrête au premier écart qui remplit deux critères, testés dans cet ordre (le moins cher d'abord) :
   - le contour ne pénètre aucune autre face ni défense de plus de 1 mm (filtre par boîtes, puis `penetration`) ;
   - `controler_position`, inchangé, admet le navire.
   Jusqu'à B ; sinon, refus « aucune position admise à moins d'une largeur … », suivi du dernier motif (dont « coin, coude ou défense » pour un coin rentrant).
4. **Quai à défenses** : refusé si une défense est pénétrée flanc sur la face (k = 0), jusqu'au jalon Amarrage (défaut de l'étude gardé). Aucune défense dans port_2000 ni le_havre : non éprouvé.

u = 0, `quai` posé.

## Écarts trouvés
- **port_2000**, quai 164 (49,47938283 N 0,13563769 E) : 1,4485 m, débord de la grille.
- **port_2000**, Quai des Amériques, ligne brisée (49,47552335 N 0,16292082 E) : 1,15 m. Flanc sur la face, le contour pénètre un autre segment du même quai ; l'accostage est désormais écarté au lieu d'être refusé.
- **le_havre**, quai 41 (49,48224274 N 0,10691029 E) : 0,4448 m.
- **Quai de l'Atlantique** : 0 au bit près.

## Balayage
Méthode : un essai tous les 10 m de chaque face, navire posé à 3 m au large, cap de la face, marée 4,79 m. Les écarts sont mesurés à la face retenue.

| zone, navire | essais | admis | écartés (médiane, max) | coin rentrant | étrave ou arrière à terre | échoué | milieu ou flanc à terre |
|---|---|---|---|---|---|---|---|
| port_2000, ferry_eflexer (B 27,8 m) | 1 341 | 1 137 | 526 (0,01 m ; 27,22 m) | 110 | 72 | 22 | 0 |
| port_2000, peche_chalutier (B 7,0 m) | 1 341 | 1 310 | 61 (0,24 m ; 5,62 m) | 15 | 3 | 11 | 2 |
| le_havre, ferry_eflexer | 160 | 68 | 40 (0,05 m ; 5,41 m) | 82 | 5 | 5 | 0 |
| le_havre, peche_chalutier | 160 | 127 | 33 (0,14 m ; 6,37 m) | 13 | 1 | 19 | 0 |

- Aucun refus « aucune face à moins de B », « hors de l'emprise » ni « quai à défenses ».
- Avant cette passe, le ferry à port_2000 : 661 admis et 476 refus « pénètre une autre face ».
- **le_havre, ferry** : 92 refus sur 160, dont 82 pour coin rentrant. Les tronçons droits sont courts (146 m au plus, la plupart sous 60 m) pour un navire de 202,5 m : ses bouts pénètrent les faces coudées voisines jusqu'à B. Le tirant d'eau ne joue que pour 5 refus.
- **le_havre, chalutier** (15 m, d = 2,6 m) : 127 admis. Ses refus sont surtout des postes à moins de 2,6 m d'eau à 4,79 m de marée.

Tronçons où l'écart admis dépasse 5 m (point posé, WGS84) :
- **port_2000, ferry** :
  - Quai Pierre Callet : 49,480719 0,106763 (27,22 m), 49,478544 0,120570 (5,63 m).
  - quai 164 : 49,479299 0,136316 (24,98 m), 49,480463 0,126409 et 49,480552 0,126435 (24,88 m), 49,479316 0,136180 (18,77 m), 49,479332 0,136044 (16,57 m), 49,479349 0,135909 (9,95 m).
  - quai 162 : 49,480606 0,124892 et 49,480695 0,124918 (24,96 m).
  - quai 166 : 49,481451 0,132374 (21,02 m), 49,480944 0,136466 (14,85 m).
  - quai 174 : de 49,463969 0,120599 à 49,464585 0,120803, 8 points (14,36 à 19,89 m).
  - Quai de l'Asie : 49,469538 0,160575 (18,88 m), 49,469571 0,160703 (6,34 m).
  - Quai de la Guinée : 49,486926 0,121771 et 49,486950 0,121637 (16,6 m) ; de 49,483817 0,120383 à 49,484240 0,120613, 6 points (8,21 à 12,81 m).
  - Quai Joannes Couvert : 49,476861 0,132958 (13,62 m), 49,477768 0,126508 (6,41 m).
  - Quai Renaud : 49,487049 0,124569 (7,48 m), 49,486988 0,124535 (5,29 m).
  - quai 188 : 49,484817 0,123367 (5,77 m), 49,485062 0,123934 (5,20 m), 49,485091 0,123803 (5,17 m).
  - Quai des Amériques : 49,475826 0,167338 (5,06 m).
- **port_2000, chalutier** : Quai Joannes Couvert 49,477785 0,126367 (5,62 m) ; Quai Pierre Callet 49,478527 0,120711 (5,30 m).
- **le_havre, ferry** : quai 41 49,482227 0,106676 (5,41 m).
- **le_havre, chalutier** : quai 22 49,486411 0,111925 (6,37 m) ; quai 41 49,481425 0,105889 (6,07 m) ; quai 45 49,486467 0,112850 (6,03 m) et 49,486679 0,114172 (5,52 m).

**Durée** (ferry, port_2000) :
- refus : médiane 85 ms, max 933 ms (avant : max 863 ms) ;
- admis : médiane 0,4 ms, max 664 ms.

## Vérifications
`D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/scenarios tests/serveur/test_trafic_statut.py tests/serveur/test_trafic_route_hors_zone.py tests/hydro/test_figeage.py tests/hydro/test_contact.py tests/hydro/test_quai_monde.py tests/noyau/test_protocole.py`, lancé depuis la racine du chantier : **719 passed, 8 skipped** (41 s).

Sautés :
- 5 tests de `test_quai_monde.py` : le chantier n'a pas de lien vers les zones du monde.
- 3 tests de constantes GDScript.

Le test neuf seul : **13 passed** (13 s) :
- face sûre collée au bit près (milieu = pied + B/2·ν exactement) ;
- bord opposé ;
- débord du quai 164 ;
- ligne brisée du Quai des Amériques écartée, pas refusée ;
- refus à 2 B ;
- refus au quai 174 ;
- le_havre ;
- dix minutes immobile, non figé, roulis gardé ;
- appareillage à 60 s : statut « route » au pas 3000, `quai` retiré au point 0 au pas 7850 ;
- rejeu au bit près ;
- sauvegarde du scénario ;
- ajout en direct rejoué au bit près ;
- navire non à quai identique au code d'avant (commit bd1a56a).

## Pour l'étape 3 (`salle.deplacer`)
Appeler `exercice.accoster(exercice.zone, exercice.monde.environnement.obstacles, navire.donnees, n, e, cap_grille, lieu, hauteurs_eau)`, avec la même fonction `hauteurs_eau` que `_preparer_navire`, pour un navire dont l'état porte `discrets["quai"]`. Elle rend (n, e, cap grille) ou lève `ErreurBibliotheque`.

## Défauts pris
- La recherche ne tient compte que de `controler_position` et des pénétrations. L'échouage des contacts (squat, gîte des mouvements) n'y entre pas ; il reste vérifié au départ par `_verifier_contacts_depart`.
- La position du pied est prise sur la droite de la face, pas bornée au segment.
- Quai à défenses refusé flanc sur la face (défaut de l'étude), plutôt qu'écarté au-delà de la défense.
- Événement « statut » sans `point` si le navire n'a pas de route.
- Sauvegarde du scénario : `scenario_toml` (`salle.py`, hors périmètre) arrondit la position posée à 10⁻⁹°. Rechargé, le navire reste collé à la même face au même cap, déplacé de moins de 1 mm le long d'elle. Le scénario enregistré est rejoué au bit près.

## Douteux, non vérifié
- **Écarts de 5 à 27 m** (liste ci-dessus) : admis par la règle (au plus B), mais à l'œil le navire n'est plus à quai. À signaler à l'orchestrateur du monde : faces peut-être mal orientées, grille de terre décalée, ou faces doublées. Le quai 146 et le quai 144 portent deux lignes de quai parallèles à 2 m l'une de l'autre.
- **Écart médian de 0,01 m** pour le ferry à port_2000 : sur les quais légèrement brisés, le navire se pose à 1 cm de la face retenue, invisible à l'œil.
- Défense : aucune dans ces deux zones, refus non éprouvé.
- Ni lancement réel du serveur, ni `rejouer derniere` : à l'orchestrateur.

## Références
**Documents utilisés** : `CLAUDE.md` ; `.claude/taches/trafic_a_quai.md` ; `.claude/taches/journal/trafic_a_quai_etude.md` ; `.claude/taches/journal/trafic_a_quai_1.md` ; code du chantier cité ci-dessus.
**Documents utiles** : `docs/50_postes.md` § 9.3 ; `docs/10_physique.md` § 5.10 ; `docs/30_monde.md` (grille du fond, PM95).

## Écart maximal de 5 m (17/11/2026, décision d'ETDEL)
Chantier `chantiers\instructeur`, `pytheas.__file__` = chantier. Rien de commité, aucun serveur ni fenêtre.

**Fichiers et lignes**
- `pytheas/serveur/scenario/exercice.py` : constante `ECART_QUAI_MAX = 5.0` (l. 207, « valeur d'ETDEL du 17/11/2026 ») ; boucle de `accoster` : `range(int(ECART_QUAI_MAX / PAS_ECART_QUAI) + 1)` au lieu de `largeur` ; motif final « aucune position admise à moins de 5 m (écart maximal) de la face « … » (<dernier motif>) » ; deux docstrings. Distance de prise (une largeur), pas de 0,01 m, critères, tolérance de 1 mm, ordre des tests : inchangés.
- `tests/scenarios/test_trafic_a_quai.py` : import de `ECART_QUAI_MAX` ; bornes `< B` devenues `<= ECART_QUAI_MAX` (quai 164 à 1,4485 m, quai 41 du Havre) ; motif du quai 174 ; nouveau test paramétré `test_a_quai_refuse_au_dela_de_5_m` (Quai Pierre Callet 49,480719 0,106763, 27,22 m avant ; quai 164 49,479299 0,136316, 24,98 m avant : refusés, motif « à moins de 5 m »). Écart nul au bit près : `test_a_quai_colle_a_une_face_sure` (inchangé) ; navire non à quai : `test_navire_qui_n_est_pas_a_quai_inchange_au_bit_pres` (inchangé).

**Vérification** : `…\chantiers\instructeur\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/scenarios` : **182 passed** (24 s).

**Balayage** (un essai tous les 10 m de chaque face, début de face compris, 3 m au large, cap de la face, marée 4,79 m, `accoster` seul ; un tronçon qui compte plusieurs faces est compté pour chacune, d'où des effectifs au-dessus du balayage d'avant : 1 430 contre 1 341) :

| zone, navire | essais | admis | refusés | coin rentrant | étrave ou arrière à terre | échoué | milieu ou flanc à terre | écart max admis |
|---|---|---|---|---|---|---|---|---|
| port_2000, ferry_eflexer | 1 430 | 1 154 | 276 | 147 | 93 | 33 | 3 | 4,97 m |
| port_2000, peche_chalutier | 1 430 | 1 380 | 50 | 24 | 9 | 13 | 4 | 3,93 m |
| le_havre, ferry_eflexer | 236 | 85 | 151 | 142 | 1 | 8 | 0 | 3,81 m |
| le_havre, peche_chalutier | 236 | 170 | 66 | 29 | 3 | 34 | 0 | 5,00 m |

Aucun refus « aucune face à moins d'une largeur » ni « hors de l'emprise ». Tous les refus portent le motif de la dernière position essayée, sous le préfixe « à moins de 5 m ». Médiane de l'écart admis : 0 à 0,01 m. Le 5,00 m du chalutier au Havre (quai 45, 49,48661 0,11447) est le plafond atteint (5,000000000006 m : arrondi de 500 pas de 0,01 m).

## Douteux, non vérifié
- Les refus ont augmenté par rapport au balayage d'avant, en grande partie les quais de 5 à 27 m d'écart (liste plus haut) ; leur cause (faces ou grille de terre) reste à l'orchestrateur du monde.
- Mon premier calcul de l'écart (face la plus proche du résultat) a donné 24,78 m pour un point qui était en fait collé à une autre face : l'écart ci-dessus est mesuré à la face retenue par `accoster` (même règle de choix, recopiée dans le script de balayage, non versionné).
- Pas de lancement réel ni de rejeu de session : à l'orchestrateur.
