<!-- ETDEL © 2026 — rapport : deux-temps en manœuvre, étape 1, relevé des temps de réponse du modèle actuel (aucun réglage) -->
# Deux-temps en manœuvre : relevé des temps de réponse du modèle actuel (agent propulsion, 17/11/2026)

**C'est un relevé, rien n'a été réglé.** Aucun fichier suivi par git n'a changé dans le chantier `deux_temps` (`git status --short` vide). Le seul fichier ajouté est le script du relevé, dans `tests/`, dossier ignoré par git. Rien n'a été commité, aucune fenêtre n'a été ouverte, aucun serveur n'est resté en marche.

## Comment le relevé a été fait
- **Script :** `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps\tests\releve_deux_temps.py`.
- **Commande pour le refaire à l'identique :**
  ```
  cd D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps
  .venv\Scripts\python.exe tests\releve_deux_temps.py 1 2 3 4
  ```
  Les arguments choisissent les parties (1 à 4). Les tableaux sortent en Markdown. Le calcul complet dure environ 213 s et il est déterministe : deux passages ont donné les mêmes chiffres.
- **Modèle :** c'est celui du jeu, assemblé comme le fait `scenario/exercice.py`, l. 707-708 et 856-858 :
  - `modele_depuis_navire(avec_machine_dynamique(d), ddl_navire(d))`, sans aucun module écarté ; les sept navires sont en 4DDL ;
  - au départ, `etablir_machine`, puis `etablir_actionneurs` ;
  - intégration par le `Monde` du serveur (`banc_essais.manoeuvres._monde`, comme `arriere.simuler`), pas fixe de 20 ms, RK4 (`pas_rk4`) ;
  - ordres du transmetteur par `essais_j4.ordres_fpp` (barre 0, propulseurs à 0) ;
  - eau profonde et calme, sans vent ni courant (`environnement_essai`), navire libre.
- **Grandeurs relevées à chaque pas de 20 ms :**
  - régime réel (actionneur `regime_reel_0`) et consigne filtrée (`consigne_0`) ;
  - phase de la machine (`discrets["machine"]`) ;
  - couple moteur et sortie du régulateur (`MachineDeuxTemps._couple_moteur`, la fonction même du module), limite de couple (`couple_limite`) ;
  - état du plafond du programme de charge (même calcul que `machine.py`, l. 580-583) ;
  - u et pression d'air.
- **Seuils :** ils se comptent en % de la variation de régime demandée, |n − n₀| ≥ x·|n₁ − n₀|, avec une interpolation linéaire entre deux pas. Chaque temps est compté depuis l'ordre.
- **Lecture des tableaux :**
  - le premier nombre est le temps du **régime réel de l'arbre** ; celui entre parenthèses est le temps de la **consigne filtrée** ;
  - leur écart est le retard propre de la ligne d'arbres (inertie, régulateur PI, limiteur de couple).

## Les temps du constructeur mis en regard
Ils viennent de la note `docs/recherches/rtflex_manoeuvre.md` (WinGD, manuels RT-flex, tableau 5-2, hélice à pas fixe).
- Ce sont des **temps de consigne recommandés par cran** (taux de variation du programme du moteur), **pas des temps de montée de la ligne d'arbres**.
- Valeurs : Dead slow 0, Slow 0, Half 6 s, Full de manœuvre 30 s. Le programme de charge commence au-dessus de Full de manœuvre, à 60-70 % du régime nominal. Une baisse peut se faire en deux fois moins de temps.
- **Les crans ne tombent pas dans les mêmes plages de régime.** Les crans des navires du simulateur sont tous au même pourcentage de leur régime nominal (78 tr/min pour le KVLCC2), et ce pourcentage les place souvent dans une autre plage du tableau que leur nom :

| Cran du simulateur | % du nominal | Plage RT-flex du même nom | Plage RT-flex qui contient ce régime |
|---|---|---|---|
| Très lentement (Dead slow) | 33 | 25-35 %, 0 | Dead slow, 0 |
| Lentement (Slow) | 49 | 35-45 %, 0 | Half (45-55 %), 6 s |
| Demi (Half) | 67 | 45-55 %, 6 s | Full de manœuvre (60-70 %), 30 s |
| En avant toute | 94-95 | Full de manœuvre (60-70 %), 30 s | au-dessus de Full sea 1 (92 %) : programme de charge (12 à 15 min pour 92 %) |
| En arrière toute (KVLCC2) | 88 | — | au-dessus de Full de manœuvre |

Les tableaux ci-dessous donnent le temps du constructeur par le nom du cran. Le tableau ci-dessus donne la correspondance par le régime.

## 1. KVLCC2, de Stop à chaque cran, départ arrêté
Départ : erre nulle, machine stoppée, air à 30 bar, compresseurs arrêtés. Le lancement est le temps jusqu'au passage en phase « marche », c'est-à-dire jusqu'au premier tour sous combustible, quand le régime atteint le niveau combustible (7,8 tr/min).

| Cran | Ordre (tr/min) | % nominal | Lancement (s) | 50 % (s) | 63 % (s) | 90 % (s) | 95 % (s) | Vitesse à 95 % (nœuds) | Constructeur, par le nom du cran |
|---|---|---|---|---|---|---|---|---|---|
| Très lentement en avant | 26,00 | 33 | 3,3 | 9,5 (9,5) | 12,7 (12,6) | 72,4 (72,3) | 107,1 (107,0) | 0,17 | 0 |
| Lentement en avant | 38,00 | 49 | 3,3 | 17,3 (17,4) | 32,5 (32,4) | 98,0 (97,9) | 132,7 (132,5) | 0,39 | 0 |
| Demi en avant | 52,00 | 67 | 3,3 | 27,9 (27,7) | 42,9 (42,8) | 108,4 (108,2) | 143,1 (142,9) | 0,73 | 6 s |
| En avant toute | 73,71 | 94 | 3,3 | 37,5 (37,3) | 55,3 (55,1) | 1414,5 (164,0) | 2024,3 (607,8) | 13,07 | 30 s (Full de manœuvre) |
| Très lentement en arrière | −26,00 | 33 | 3,2 | 5,4 (5,0) | 6,8 (7,2) | 67,9 (67,8) | 102,5 (102,5) | −0,12 | 0 |
| Lentement en arrière | −38,00 | 49 | 3,2 | 13,6 (13,5) | 28,6 (28,5) | 94,0 (94,0) | 128,7 (128,6) | −0,28 | 0 |
| Demi en arrière | −52,00 | 67 | 3,2 | 24,1 (24,1) | 39,2 (39,1) | 104,7 (104,6) | 139,3 (139,2) | −0,53 | 6 s |
| En arrière toute | −68,70 | 88 | 3,2 | 30,1 (30,0) | 45,2 (45,1) | 110,6 (110,5) | 145,3 (145,1) | −0,92 | 30 s (Full de manœuvre) |

Ce que le relevé montre :
- **Lancement :** 3,2 à 3,3 s. Un lancement consomme 1,5 bar (30 → 28,5 bar).
- **Stabilisation :** 7 s au régime minimal (18 tr/min).
- **À la fin de la stabilisation (t = 10,3 s) :**
  - en avant, la consigne n'est qu'à 13,9 tr/min, sous le régime minimal : le plafond du programme de charge est resté actif pendant les 7 s (voir le § 5) ;
  - en arrière, la consigne est à −17,7 tr/min, c'est-à-dire au ralenti.
  - C'est pourquoi les premiers seuils sont plus courts en arrière (63 % de Très lentement : 6,8 s contre 12,7 s).
- **Ensuite, la consigne filtrée à 50 s commande seule la montée.** Le régime suit la consigne à 0,1-0,3 s près ; l'écart consigne − régime ne dépasse pas 0,5 tr/min en avant et 1,8 tr/min en arrière. Le limiteur de couple n'est jamais saturé, en avant comme en arrière, de Très lentement à Demi et jusqu'à En arrière toute.
- **En avant toute :**
  - la consigne monte à 50 s vers 68,7 tr/min (90 % du MCR), puis suit le programme de charge (0,254 tr/min par minute) ;
  - le limiteur de couple est saturé pendant 1955 s : l'hélice lourde, navire lent, retient l'arbre jusqu'à 13,4 tr/min sous la consigne ;
  - 95 % du régime est atteint à 2024 s (34 min) à 13,1 nœuds, alors que la consigne y était à 608 s.

## 2. KVLCC2, d'un cran à l'autre, régime et route établis au cran de départ
La route droite est établie au cran de départ (`fiches.vitesse_etablie` : racine de u̇, machine du jeu en service). Les vitesses de départ sont celles du commentaire du transmetteur du `navire.toml` (J1b) : 5,42, 7,92, 10,83 et 15,35 nœuds.

| De → à | tr/min | Vitesse au départ (nœuds) | 50 % (s) | 63 % (s) | 90 % (s) | 95 % (s) | Vitesse à 95 % (nœuds) | Constructeur, par le nom du cran d'arrivée |
|---|---|---|---|---|---|---|---|---|
| Très lentement → Lentement | 26,00 → 38,00 | 5,42 | 34,8 (34,7) | 49,9 (49,7) | 115,3 (115,1) | 149,9 (149,8) | 5,62 | 0 |
| Lentement → Demi | 38,00 → 52,00 | 7,92 | 34,8 (34,7) | 49,9 (49,7) | 115,3 (115,1) | 150,0 (149,8) | 8,25 | 6 s |
| Demi → En avant toute | 52,00 → 73,71 | 10,83 | 51,8 (51,5) | 83,4 (83,1) | 1046,4 (895,7) | 1521,2 (1151,8) | 14,61 | 30 s (Full de manœuvre) |
| En avant toute → Demi | 73,71 → 52,00 | 15,35 | 34,9 (34,7) | 50,0 (49,7) | 115,3 (115,1) | 149,9 (149,8) | 14,66 | baisse : moitié du temps |
| Demi → Lentement | 52,00 → 38,00 | 10,83 | 34,8 (34,7) | 49,9 (49,7) | 115,3 (115,1) | 149,9 (149,8) | 10,50 | baisse : moitié du temps |
| Lentement → Très lentement | 38,00 → 26,00 | 7,92 | 34,8 (34,7) | 49,8 (49,7) | 115,2 (115,1) | 149,9 (149,8) | 7,71 | baisse : moitié du temps |

Ce que le relevé montre :
- **Tout changement de cran sous 90 % du MCR suit un premier ordre de 50 s,** à la montée comme à la descente. On retrouve exactement les temps théoriques : τ·ln 2 = 34,7 s, τ = 50 s, τ·ln 10 = 115,1 s, τ·ln 20 = 149,8 s. L'arbre suit à 0,1-0,2 s près, avec un écart d'au plus 0,2 tr/min.
- **À la descente,** le couple moteur est borné à 0 (l. 535) et l'hélice ralentit l'arbre assez vite pour suivre la consigne : le temps de descente est celui de la montée.
- **Demi → En avant toute :**
  - programme de charge au-dessus de 68,7 tr/min ;
  - limiteur de couple saturé pendant 1417 s ;
  - 95 % atteint à 1521 s (25 min).

## 3. KVLCC2, coup de fouet depuis l'arrêt
Départ arrêté comme en partie 1. L'ordre est tenu le temps indiqué, puis Stop.
- La poussée est celle de `ctx["helices"][0]["T"]` au pas de la fin de l'ordre.
- La référence est la poussée navire stoppé, machine établie au régime du cran : 2133 kN à 52 tr/min, 4285 kN à 73,71 tr/min.

| Ordre | Tenu (s) | Régime à la fin de l'ordre (tr/min) | % de l'écart demandé | Poussée (kN) | % de la poussée au point fixe au régime du cran | Vitesse (nœuds) | Constructeur, par le nom du cran |
|---|---|---|---|---|---|---|---|
| Stop → Demi (52,00) | 10 | 13,5 | 26 | 144 | 7 | 0,00 | consigne à Half en 6 s |
| Stop → Demi (52,00) | 15 | 18,5 | 36 | 271 | 13 | 0,01 | |
| Stop → Demi (52,00) | 20 | 21,6 | 42 | 367 | 17 | 0,01 | |
| Stop → Demi (52,00) | 30 | 27,1 | 52 | 577 | 27 | 0,03 | |
| Stop → En avant toute (73,71) | 10 | 13,5 | 18 | 144 | 3 | 0,00 | consigne à Full de manœuvre en 30 s |
| Stop → En avant toute (73,71) | 15 | 18,8 | 25 | 277 | 6 | 0,01 | |
| Stop → En avant toute (73,71) | 20 | 23,5 | 32 | 435 | 10 | 0,01 | |
| Stop → En avant toute (73,71) | 30 | 31,7 | 43 | 790 | 18 | 0,04 | |

Ce que le relevé montre :
- À 10 s, la machine est encore en stabilisation au régime minimal ; la consigne y remonte, retenue par le plafond du programme. Le régime est donc le même pour les deux ordres.
- Le régime atteint à la fin de l'ordre est aussi le plus haut : au Stop, le combustible est coupé et l'arbre redescend aussitôt.
- Pour un coup de fouet de 15 à 20 s, la poussée vaut 6 à 17 % de celle que donnerait le régime du cran au point fixe.

## 4. Les six autres deux-temps, Stop → Demi et Stop → En avant toute
Départ arrêté, air à 30 bar. Le KVLCC2 figure en tête pour comparaison.

| Navire | Ordre | tr/min | % nominal | Lancement (s) | 63 % (s) | 95 % (s) | Vitesse à 95 % (nœuds) | Limiteur saturé (s) | Constructeur, par le nom du cran |
|---|---|---|---|---|---|---|---|---|---|
| kvlcc2 | Demi | 52,00 | 67 | 3,3 | 42,9 (42,8) | 143,1 (142,9) | 0,73 | 0 | 6 s |
| kvlcc2 | En avant toute | 73,71 | 94 | 3,3 | 55,3 (55,1) | 2024,3 (607,8) | 13,07 | 1955 | 30 s |
| conteneurs_blandine_delmas | Demi | 83,83 | 67 | 1,9 | 42,6 (42,4) | 142,8 (142,5) | 1,61 | 0 | 6 s |
| conteneurs_blandine_delmas | En avant toute | 118,82 | 94 | 1,9 | 55,1 (54,7) | 710,5 (606,7) | 11,12 | 630 | 30 s |
| conteneurs_cma_cgm_marco_polo | Demi | 69,52 | 67 | 2,3 | 42,7 (42,4) | 142,8 (142,5) | 3,09 | 0 | 6 s |
| conteneurs_cma_cgm_marco_polo | En avant toute | 98,54 | 95 | 2,3 | 55,1 (54,8) | 883,2 (607,8) | 21,44 | 826 | 30 s |
| conteneurs_elance | Demi | 70,88 | 67 | 1,2 | 43,0 (42,5) | 142,7 (142,6) | 5,67 | 0 | 6 s |
| conteneurs_elance | En avant toute | 100,47 | 94 | 1,2 | 55,6 (54,8) | 606,6 (607,5) | 22,81 | 387 | 30 s |
| petrolier_panamax | Demi | 71,56 | 67 | 2,2 | 42,6 (42,4) | 142,8 (142,5) | 1,59 | 0 | 6 s |
| petrolier_panamax | En avant toute | 101,44 | 95 | 2,2 | 55,0 (54,7) | 766,5 (608,1) | 12,33 | 685 | 30 s |
| petrolier_vlcc | Demi | 52,00 | 67 | 3,3 | 42,9 (42,8) | 143,1 (142,9) | 0,72 | 0 | 6 s |
| petrolier_vlcc | En avant toute | 73,71 | 94 | 3,3 | 55,3 (55,1) | 1758,5 (607,8) | 12,73 | 1679 | 30 s |
| transporteur_voitures_k | Demi | 68,15 | 67 | 1,4 | 42,8 (42,4) | 142,8 (142,5) | 3,05 | 0 | 6 s |
| transporteur_voitures_k | En avant toute | 96,61 | 95 | 1,4 | 55,3 (54,7) | 705,1 (608,2) | 16,46 | 646 | 30 s |

Ce que le relevé montre :
- **Les six se comportent comme le KVLCC2 jusqu'à Demi :**
  - lancement de 1,2 à 3,3 s, selon l'inertie de la ligne ;
  - 63 % vers 43 s et 95 % vers 143 s ;
  - même filtre de 50 s, même stabilisation de 7 s, même seuil de 90 % du MCR (le `navire.toml` de chacun reprend ces valeurs du KVLCC2).
- **À En avant toute, la consigne atteint 95 % vers 607 s sur tous les navires.** Le régime suit selon la saturation du limiteur de couple :
  - Elance : sans retard, à 607 s ;
  - autres porte-conteneurs, Panamax et transporteur de voitures : 705 à 883 s ;
  - KVLCC2 et VLCC : 1759 à 2024 s.
  - Écart consigne − régime le plus grand : 10,6 à 20,3 tr/min.

## 5. Ce qui borne la montée, phase par phase (lecture du code)
Sources : `pytheas/serveur/physique/machine.py` (numéros de ligne du chantier, depuis `main` ebd9f9d) et `navires/kvlcc2/navire.toml`, `[machine.dynamique]`.

| Phase | Ce qui borne la montée | Code | Valeur KVLCC2 |
|---|---|---|---|
| Lancement à l'air | Couple de l'air, proportionnel à (p − 1), contre l'inertie de la ligne et le couple de l'hélice ; l'arbre passe en marche au niveau combustible | `couple`, l. 410-412 ; couple en lancement, l. 524-525 ; départ, l. 640-643 ; passage en marche, l. 621-622 ; équation d'arbre, l. 596 | 0,3·Q_MCR à 30 bar (toml l. 178) ; niveau combustible 10 % du nominal (l. 127) ; inertie 3,0·10⁶ kg·m² (l. 138) |
| Stabilisation | Régime visé tenu au régime minimal pendant `duree_stabilisation_s` | l. 528-529 ; l'horloge avance pendant la stabilisation, l. 586 | 7 s (l. 128) ; 18 tr/min (l. 121) |
| Remontée au ralenti | Terme (n_min − c)/2 s ajouté à la dérivée de la consigne | l. 580 ; `TAU_REMONTEE_RALENTI`, l. 329 | 2 s, **mais plafonné en avant** par la ligne suivante |
| Plafond du programme (marche avant seulement) | dc/dt ≤ pente + max(n_debut − c, 0)/τ. Sous le seuil, le plafond vaut à peu près (n_debut − c)/τ : il borne la remontée au ralenti à environ 1 tr/min/s au départ. Pour un ordre au-dessus du seuil (En avant toute), la consigne monte avec τ vers n_debut et non vers l'ordre, puis suit la pente | l. 581-583 ; n_debut et pente, l. 461-462 | n_debut = 0,90 × 76,3 = 68,7 tr/min (88 % du nominal, toml l. 134) ; pente 0,10 × 76,3 / 1800 s = 0,254 tr/min par minute (l. 135) |
| Plage de manœuvre | Consigne filtrée au premier ordre, (cible − c)/τ, même τ à la montée et à la descente | l. 580 | τ = 50 s (toml l. 131, ESTIME tiré de MSS) |
| Régulateur PI | u = K_p·e + x·Q_MCR ; intégrale avec anti-emballement | l. 534, l. 585 ; gains, l. 348-351 et l. 445-446 | ω = 1 rad/s, ζ = 0,8 (l. 143-144) |
| Limiteur de couple | Q_e borné à [0, Q_lim(n)], Q_lim/Q_MCR = min(1 ; a + b·n/n_MCR) | `couple_limite`, l. 467-469 ; saturation, l. 535 | [0,4 ; 0,6] (l. 148) |
| Inertie de la ligne | 2π·I·ṅ = Q_e − Q_hélice − Q_frottement | l. 596 | 3,0·10⁶ kg·m², frottement 3 % du Q_MCR (l. 138, l. 140) |

**Ce qui domine dans la plage de manœuvre** (Très lentement à Demi, avant et arrière, En arrière toute compris) : **le filtre de consigne de 50 s**.
- Il fait toute la montée d'un cran à l'autre : 63 % à 50 s, 95 % à 150 s.
- Depuis Stop, il s'y ajoute 10 à 13 s fixes : lancement de 1,2 à 3,3 s, stabilisation de 7 s, et, en avant, remontée au ralenti retenue par le plafond du programme.
- L'inertie et le régulateur PI ne retardent l'arbre que de 0,1 à 0,3 s, avec un écart de 0,1 à 1,8 tr/min. Le limiteur de couple n'est jamais saturé dans cette plage.

**Au-delà, à En avant toute** (94-95 % du nominal), deux causes bornent la montée :
- le programme de charge, au-dessus de 88 % du nominal, qui borne la consigne ;
- le limiteur de couple, qui retient l'arbre sous la consigne tant que le navire est lent : jusqu'à 2024 s pour le KVLCC2.

## Défauts pris
1. **Assemblage du navire :** celui du serveur (`ddl_navire` : 4DDL pour les sept navires, aucun module écarté). Les fiches et le banc J4 emploient un modèle 3DDL (`essais_j4.modele`). La différence en route droite, barre 0, n'a pas été mesurée.
2. **Départ arrêté :** `etablir_machine` sous Stop (bouteilles à `pression_max_bar`, 30 bar pour les sept navires ; compresseurs arrêtés), puis `etablir_actionneurs`, comme `exercice.py`.
3. **« Premier tour sous combustible » :** c'est l'instant du passage en phase « marche », quand le régime atteint `fraction_combustible` × régime nominal. La phase est lue dans les discrets de l'état à la fin de chaque pas : la précision est de ±20 ms.
4. **Seuils :** ils portent sur le régime réel, avec une interpolation linéaire au pas de 20 ms, et se comptent depuis l'ordre, appliqué au début du pas (§ 4.8).
5. **Route établie de la partie 2 :** `fiches.vitesse_etablie`, dont les actionneurs sont établis au pas de 0,1 s ; la manœuvre elle-même est calculée au pas de 20 ms.
6. **Partie 3 :**
   - la poussée de la fin de l'ordre est évaluée avant l'application du Stop, au même pas ; elle ne dépend que du régime réel et de la vitesse ;
   - la référence au point fixe est calculée sans `etablir_actionneurs`.
7. **Décomposition du temps dans le script :** les quatre premiers comptes sont exclusifs ; « limiteur saturé » et « couple nul » se comptent en parallèle.
   - « Stabilisation » compte les 7 s de stabilisation.
   - « Prog. » compte le plafond du programme actif hors stabilisation.
   - « Filtre » compte la marche hors des deux cas précédents ; à En avant toute, une fois la consigne arrivée à l'ordre, ce compte veut dire « consigne arrivée, arbre en retard ».
   - « Limiteur saturé » compte les instants où la sortie du régulateur atteint la limite de couple.
   - « Couple nul » compte les instants où la sortie du régulateur est ≤ 0.
8. **Temps du constructeur :** ils sont donnés par le nom du cran ; la correspondance par le régime est dans le tableau du début. Aucune valeur n'en est tirée pour le modèle.

## Ce qui reste douteux ou non vérifié
- **Serveur en marche :** le relevé emploie le modèle, le `Monde` et l'intégrateur du serveur, mais sans lancer le serveur (`python -m pytheas.serveur`) ni une cabine. Le temps de réponse vu au conning d'une séance n'a pas été relevé.
- **Plafond du programme et remontée au ralenti :**
  - le plafond retient la remontée au ralenti à chaque démarrage en avant ; c'est la cause de l'écart avant/arrière des premiers seuils ;
  - le commentaire du `navire.toml` (« il ne joue qu'au-delà de l'arrière maximal ») ne décrit pas cet effet, ni celui sur la consigne d'un ordre au-dessus du seuil ;
  - je ne sais pas si c'est voulu : je le signale sans y toucher.
- **Correspondance des crans :** les crans des navires du simulateur ne tombent pas dans les plages de régime des crans RT-flex du même nom. Demi est à 67 % du nominal, dans la plage Full de manœuvre ; En avant toute est à 94-95 %, en mer. La comparaison dépend donc du choix entre le nom et le régime : c'est à ETDEL de trancher.
- **Moteur de référence :** les moteurs des sept navires sont des MAN MC/ME estimés (KVLCC2 : 6S80MC-C8.2 plausible), alors que les temps du constructeur viennent de WinGD RT-flex. Que les deux fabricants aient les mêmes temps de manœuvre n'est pas vérifié.
- **Hors de la plage relevée :**
  - inversions en marche (relevées au banc E4-8, voir le rapport `machine_0_26_0.md`) ;
  - lancements sous pression réduite ;
  - effet de la profondeur.
- **Sur le disque seulement :** le script est dans le dossier ignoré `tests/` du chantier `deux_temps`. Il disparaîtra au retrait du chantier (`chantier.py retirer deux_temps`) s'il n'est pas déplacé avant.

## Références
### Documents utilisés
- `docs/recherches/rtflex_manoeuvre.md` (WinGD, *Marine Installation Manual* RT-flex58T-E et RT-flex50DF, § 5.4.2, tableaux 5-2 et 5-3).
- `docs/10_physique.md`, § 5.4 « Machines » et « À faire » 0.30.0, « Deux-temps en manœuvre ».
- `docs/00_cadre.md` (§ 4.5, § 4.8) ; `docs/90_organisation.md`.
- `.claude/taches/deux_temps_releve.md` (tâche).
- `Pytheas/pytheas/serveur/physique/machine.py` ; `Pytheas/pytheas/serveur/scenario/exercice.py` ; `Pytheas/pytheas/serveur/monde.py` ; `Pytheas/pytheas/banc_essais/arriere.py`, `essais_j4.py`, `fiches.py`, `manoeuvres.py` (chantier `deux_temps`, depuis `main` ebd9f9d).
- `navires/<id>/navire.toml` des sept deux-temps, `[machine.dynamique]` et `[transmetteur]`.

### Documents utiles
- `.claude/taches/journal/machine_0_26_0.md` (limiteur de couple, lancements alternés).
- `docs/recherches/j4_arriere_basse_vitesse.md` (note J4, § 4 et § 5).
- Winterthur Gas & Diesel Ltd. *Operation Manual RT-flex50DF*. https://www.wingd.com/en/documents/rt-flex50df/engine-operation/operation-manual-(om)
- MAN Diesel & Turbo (2014). *S80MC-C8.2-TII Project Guide*, § 16.01, fig. 16.01.08a.
- Mizythras P., Boulougouris E., Theotokatos G. (2017). *Numerical study of propulsion system performance during ship acceleration.* Ocean Engineering.
