<!-- ETDEL © 2026 — rapport : quatre-temps en manœuvre, étape 1, relevé des temps de réponse du modèle et temps du constructeur (aucun réglage) -->
# Quatre-temps en manœuvre : relevé des temps de réponse du modèle et temps du constructeur (agent propulsion, 17/11/2026)

**C'est un relevé, rien n'a été réglé.** Aucun fichier suivi par git n'a changé dans le chantier `quatre_temps` (branche `chantier/quatre_temps`, depuis `chantier/deux_temps` 990f50d). Seuls ajouts : le script du relevé et ses sorties brutes, dans `tests/`, dossier ignoré par git. Rien n'a été commité, aucune fenêtre ouverte, aucun serveur laissé en marche.

## Comment le relevé a été fait
- **Script :** `D:\CLAUDE_CODE\_SIMU\chantiers\quatre_temps\tests\releve_quatre_temps.py` (sorties brutes : `tests\sortie_p1.md`, `tests\sortie_p2.md`).
- **Commande pour le refaire à l'identique** (parties au choix ; `pytheas.__file__` contrôlé dans la copie) :
  ```
  cd D:\CLAUDE_CODE\_SIMU\chantiers\quatre_temps
  .venv\Scripts\python.exe tests\releve_quatre_temps.py 1 1b 2 3 4 5
  ```
  Durée : parties 1, 1b et 3 : 182 s ; parties 2 et 4 : 437 s ; partie 5 : 11 s.
- **Modèle :** celui du jeu, assemblé comme `scenario/exercice.py` : `modele_depuis_navire(avec_machine_dynamique(d), ddl_navire(d))`, aucun module écarté ; `etablir_machine` (par `arriere.en_service`) puis `etablir_actionneurs` ; `Monde` du serveur (`manoeuvres._monde`), pas de 20 ms, RK4 ; eau profonde et calme (`environnement_essai`), sans vent ni courant. Ordres : levier `pas_<ligne>` et `mode_<ligne>` (`essais_j4.ordres_cpp`, `arriere.ordres_mode`), barre 0, propulseurs à 0 ; loi d'inversion : `essais_j4.ordres_fpp`.
- **Deux façons de dérouler un ordre :**
  - **navire tenu** (parties 1, 2, 4, 5) : la vitesse du navire est tenue à celle du départ (modèle cinématique : seuls les actionneurs évoluent). C'est la réponse de la machine seule. La **référence** de chaque grandeur est sa valeur établie sous le nouvel ordre à cette même vitesse ; les seuils (50, 63, 90, 95 %) se comptent sur l'écart départ → référence, avec interpolation au pas de 20 ms, depuis l'ordre ;
  - **navire libre** (parties 1 bis et 3) : pour voir ce que la prise de vitesse change, et pour le coup de fouet.
- **Grandeurs :** pas réel de la ligne bâbord (fraction de P_D_max ; les deux lignes sont identiques), régime réel de la ligne bâbord (tr/min d'arbre), poussée des deux hélices (kN, `ctx["helices"][i]["T"]`).
- **Crans :** ceux du transmetteur (`[transmetteur] positions`, levier 0,154 ; 0,259 ; 0,381 ; 0,942). Le même levier ne donne pas le même pas dans les deux modes : en manœuvre, pas = levier ; en combiné, le combinateur (levier 0,154 → pas 0,345 à 70 % du régime ; 0,381 → 0,710 à 74 % ; 0,942 → 0,958 à 100 %).

## 1. E-Flexer, de Stop à chaque cran, navire tenu à l'arrêt
Départ : Stop établi dans le mode (combiné : 120,9 tr/min, 70 % ; manœuvre : 172,7 tr/min, 100 %), pas nul, lignes embrayées. Temps en s depuis l'ordre, pour 50 / 63 / 90 / 95 % de l'écart. « — » : pas de variation demandée (régime constant).

### Mode combiné
| De → à (levier) | Pas : départ → établi | Régime tr/min : départ → établi | Poussée kN : départ → établie | Pas (s) | Régime (s) | Poussée (s) | Le plus lent |
|---|---|---|---|---|---|---|---|
| Stop → Très lentement en avant (0,154) | 0 → 0,345 | 120,9 → 120,9 | 0 → 610 | 2,8 / 3,5 / 5,0 / 5,5 | — | 2,8 / 3,5 / 5,1 / 5,6 | poussée |
| Stop → Lentement en avant (0,259) | 0 → 0,580 | 120,9 → 120,9 | 0 → 1050 | 4,6 / 5,8 / 8,6 / 9,3 | — | 4,8 / 6,0 / 9,0 / 9,8 | poussée |
| Stop → Demi en avant (0,381) | 0 → 0,710 | 120,9 → 127,9 | 0 → 1501 | 5,7 / 7,2 / 11,7 / 14,6 | 1,3 / 1,7 / 8,4 / 19,0 | 6,1 / 7,7 / 12,8 / 15,7 | régime (poussée à 15,7 s) |
| Stop → En avant toute (0,942) | 0 → 0,656 | 120,9 → 172,7 | 0 → 2492 | 5,2 / 6,6 / **251,8 / 351,5** | 7,8 / 9,5 / 13,5 / 14,3 | 21,7 / 27,7 / **284,6 / 369,1** | poussée |
| Stop → Très lentement en arrière (−0,154) | 0 → −0,239 | 120,9 → 120,9 | 0 → −423 | 1,7 / 2,1 / 3,2 / 3,7 | — | 1,7 / 2,2 / 3,3 / 3,8 | poussée |
| Stop → Lentement en arrière (−0,259) | 0 → −0,401 | 120,9 → 120,9 | 0 → −711 | 2,9 / 3,6 / 5,2 / 5,7 | — | 2,9 / 3,6 / 5,3 / 5,8 | poussée |
| Stop → Demi en arrière (−0,381) | 0 → −0,591 | 120,9 → 120,9 | 0 → −1075 | 4,2 / 5,3 / 7,6 / 8,1 | — | 4,4 / 5,5 / 7,8 / 8,6 | poussée |
| Stop → En arrière toute (−0,942) | 0 → −0,620 | 120,9 → 167,7 | 0 → −2194 | 4,4 / 5,6 / **91,0 / 171,7** | 7,2 / 8,6 / 12,2 / 12,9 | 6,4 / 21,4 / **119,1 / 186,8** | poussée |

### Mode manœuvre
| De → à (levier) | Pas : départ → établi | Régime : creux (tr/min) | Poussée kN : départ → établie | Pas (s) | Poussée (s) | Le plus lent |
|---|---|---|---|---|---|---|
| Stop → Très lentement en avant (0,154) | 0 → 0,154 | 171,4 | 0 → 557 | 1,1 / 1,4 / 2,3 / 2,8 | 1,1 / 1,4 / 2,4 / 2,9 | poussée |
| Stop → Lentement en avant (0,259) | 0 → 0,259 | 171,2 | 0 → 936 | 1,8 / 2,3 / 3,4 / 3,9 | 1,9 / 2,4 / 3,6 / 4,1 | poussée |
| Stop → Demi en avant (0,381) | 0 → 0,381 | 171,2 | 0 → 1377 | 2,7 / 3,4 / 4,9 / 5,4 | 2,8 / 3,5 / 5,0 / 5,6 | poussée |
| Stop → En avant toute (0,942) | 0 → 0,656 (limiteur de charge au point fixe) | 169,0 | 0 → 2492 | 4,7 / 5,9 / 8,4 / 9,6 | 5,0 / 6,3 / 9,4 / 10,7 | poussée |
| Stop → crans arrière | symétriques des crans avant, au signe près (mêmes temps) | | | | | |

Ce que le relevé montre :
- **Mode manœuvre :** tout est fait en 3 à 11 s ; c'est la vitesse hydraulique du pas (0,08 P/D par seconde, soit 0,070 P_D_max par seconde) qui fait le temps ; la poussée suit le pas à 0,1-1 s près ; le régime ne fléchit que de 1 à 2 % et revient. Au point fixe, En avant toute est borné par le limiteur de charge à 0,656 (pleine puissance) ; il n'y a ni programme ni pente.
- **Mode combiné, jusqu'à Demi :** 4 à 16 s ; programme de pas en avant (0 → 50 % en 8 s), vitesse hydraulique en arrière, pente de régime de 2 %/s.
- **Mode combiné, En avant toute et En arrière toute :** 63 % de la poussée vers 21-28 s, puis le **programme de charge** (60 → 100 % de la charge en 450 s) : 95 % de la poussée à **369 s** en avant, **187 s** en arrière (navire tenu à l'arrêt).

### 1 bis. Navire libre, Stop → Demi et Stop → En avant toute
Mêmes références que ci-dessus (établies navire tenu à l'arrêt).

| Mode | Ordre | Pas (s) | Régime (s) | Poussée max kN (à s) | Pas à 60 s | Pas à 300 s | Vitesse à 60 / 120 / 300 s (nœuds) |
|---|---|---|---|---|---|---|---|
| combiné | Stop → Demi | 5,7 / 7,2 / 11,7 / 13,5 | 1,3 / 1,7 / 8,3 / 17,5 | 1423 (18,5) | 0,710 | 0,710 | 5,33 / 9,24 / 13,13 |
| combiné | Stop → En avant toute | 5,2 / 6,6 / 65,5 / 83,6 | 7,9 / 9,5 / 13,5 / 14,3 | 1728 (31,7) | 0,581 | 0,895 | 6,12 / 12,22 / 20,67 |
| manœuvre | Stop → Demi | 2,7 / 3,4 / 4,9 / 5,4 | — | 1336 (7,6) | 0,381 | 0,381 | 5,02 / 8,19 / 11,12 |
| manœuvre | Stop → En avant toute | 4,7 / 5,9 / 8,4 / 9,3 | — | 2404 (15,0) | 0,752 | 0,942 | 9,27 / 16,15 / 22,22 |

Navire libre, la charge baisse à pas égal quand l'erre monte : en combiné, le pas de 95 % (0,62) est atteint à 84 s au lieu de 352 s, mais le pas du levier (0,958) n'est pas atteint à 300 s (0,895) ; la poussée plafonne à 1 728 kN, 69 % de celle du mode manœuvre (2 404 kN). À 60 s, le navire a 6,1 nœuds en combiné et 9,3 en manœuvre.

## 2. E-Flexer, d'un cran à l'autre (navire tenu à la vitesse établie au cran de départ)
Vitesses de départ : route établie au cran de départ dans le mode (`fiches.vitesse_etablie`). Temps en s pour 50 / 63 / 90 / 95 % de l'écart. « (urgence) » : la pente d'urgence s'est déclenchée.

### Mode combiné
| Vitesse au départ (nœuds) | De → à | Pas | Régime tr/min | Poussée kN | Pas (s) | Régime (s) | Poussée (s) | Le plus lent |
|---|---|---|---|---|---|---|---|---|
| 7,41 | Très lentement → Lentement | 0,345 → 0,580 | 120,9 | 151 → 587 | 1,9 / 2,4 / 4,0 / 4,5 | — | 2,0 / 2,5 / 4,3 / 5,0 | poussée |
| 10,93 | Lentement → Demi | 0,580 → 0,710 | 120,9 → 127,9 | 313 → 721 | 1,7 / 2,2 / 3,3 / 3,8 | 1,5 / 2,0 / 4,5 / 5,2 | 1,8 / 2,3 / 3,7 / 4,4 | régime |
| 13,67 | Demi → En avant toute | 0,710 → 0,817 | 127,9 → 172,7 | 480 → 1916 | 1,4 / 1,8 / 2,8 / 3,1 | 6,5 / 8,2 / 11,7 / 12,4 | 14,4 / **71,3 / 337,6 / 391,7** | poussée |
| 22,65 | En avant toute → Demi | 0,958 → 0,710 | 172,8 → 136,7 | 1453 → −255 | 1,9 / 2,3 / 3,5 / 4,0 | 5,7 / 6,9 / 9,6 / 10,5 | 2,7 / 3,3 / 7,3 / 8,8 | régime |
| 13,67 | Demi → Lentement | 0,710 → 0,580 | 127,9 → 120,9 | 480 → 85 | 1,0 / 1,2 / 2,2 / 2,7 | 1,8 / 2,2 / 3,4 / 3,9 | 1,1 / 1,4 / 2,5 / 3,0 | régime |
| 10,93 | Lentement → Très lentement | 0,580 → 0,345 | 120,9 | 313 → −121 | 1,8 / 2,2 / 3,3 / 3,8 | — | 1,7 / 2,2 / 3,3 / 3,8 | pas |
| 0 | En avant toute → En arrière toute (urgence) | 0,656 → −0,620 | 172,7 → 167,7 | 2492 → −2194 | 9,1 / 11,5 / 16,4 / 17,3 | 3,3 / 4,1 / 9,9 / 10,0 | 8,7 / 11,3 / 16,7 / 17,7 | poussée |
| 0 | En arrière toute → En avant toute | −0,620 → 0,656 | 167,7 → 172,7 | −2194 → 2492 | 9,6 / 12,2 / **51,2 / 227,6** | 0,5 / 0,7 / 0,9 / 0,9 | 10,0 / 12,7 / **116,7 / 265,0** | poussée |
| 22,65 | En avant toute → En arrière toute (urgence) | 0,958 → −0,412 | 172,8 → 167,7 | 1453 → −3314 | 9,8 / 12,3 / 24,1 / 31,8 | 6,3 / 6,5 / 7,0 / 7,1 | 8,0 / 10,6 / 18,2 / 29,1 | pas |
| 13,67 | Demi → Demi en arrière | 0,710 → −0,591 | 127,9 → 120,9 | 480 → −1656 | 9,8 / 12,2 / 17,2 / 18,2 | 1,9 / 2,4 / 3,6 / 3,9 | 7,5 / 9,9 / 18,2 / 19,2 | poussée |

### Mode manœuvre (régime constant à 172,7 tr/min, creux de 3 % au plus, pointe à 178,1 tr/min en baisse depuis En avant toute)
| Vitesse au départ (nœuds) | De → à | Pas | Poussée kN | Pas (s) | Poussée (s) | Le plus lent |
|---|---|---|---|---|---|---|
| 5,74 | Très lentement → Lentement | 0,154 → 0,259 | 93 → 473 | 0,7 / 1,0 / 1,9 / 2,4 | 0,8 / 1,0 / 2,0 / 2,5 | poussée |
| 8,61 | Lentement → Demi | 0,259 → 0,381 | 200 → 641 | 0,9 / 1,1 / 2,0 / 2,5 | 0,9 / 1,1 / 2,1 / 2,7 | poussée |
| 11,49 | Demi → En avant toute | 0,381 → 0,784 | 344 → 2013 | 2,9 / 3,6 / 5,6 / 6,8 | 3,3 / 4,1 / 6,7 / 8,0 | poussée |
| 22,40 | En avant toute → Demi | 0,942 → 0,381 | 1412 → −929 | 4,0 / 5,0 / 7,2 / 7,7 | 4,1 / 5,0 / 7,1 / 7,6 | pas |
| 11,49 | Demi → Lentement | 0,381 → 0,259 | 344 → −97 | 0,9 / 1,1 / 2,0 / 2,5 | 0,9 / 1,1 / 2,1 / 2,6 | poussée |
| 8,61 | Lentement → Très lentement | 0,259 → 0,154 | 200 → −180 | 0,7 / 1,0 / 1,9 / 2,4 | 0,8 / 1,0 / 1,9 / 2,4 | poussée |
| 0 | En avant toute ↔ En arrière toute | 0,656 ↔ −0,656 | 2492 ↔ −2492 | 9,3 / 11,8 / 16,8 / 17,8 | 9,3 / 11,9 / 17,3 / 18,7 | poussée |
| 22,40 | En avant toute → En arrière toute (urgence) | 0,942 → −0,419 | 1412 → −3352 | 9,7 / 12,2 / 17,5 / 18,7 | 8,1 / 10,6 / 16,9 / 18,4 | pas |
| 11,49 | Demi → Demi en arrière | 0,381 → −0,381 | 344 → −1471 | 5,4 / 6,8 / 9,8 / 10,3 | 3,6 / 4,5 / 8,8 / 9,9 | pas |

Ce que le relevé montre :
- **Manœuvre :** tout changement de cran en 2,4 à 8 s, inversion complète en 18-19 s : vitesse hydraulique du pas seule.
- **Combiné :** les changements de cran sous Demi et toutes les baisses en 3 à 10 s ; les inversions vers l'arrière (urgence) en 17 à 32 s ; **les montées vers En avant toute (depuis Demi : 392 s ; depuis En arrière toute : 265 s) suivent le programme de charge** (aucune urgence dans ce sens).

## 3. E-Flexer, coup de fouet depuis l'arrêt (navire libre ; ordre tenu, puis Stop)
Valeurs à la fin de l'ordre, et en % de l'écart vers la valeur établie navire tenu à l'arrêt (combiné : Demi 0,710 ; 127,9 tr/min ; 1 501 kN — En avant toute 0,656 ; 172,7 ; 2 492 kN ; manœuvre : Demi 0,381 ; 172,7 ; 1 377 kN — En avant toute 0,656 ; 172,7 ; 2 492 kN).

| Mode | Ordre | Tenu (s) | Pas (% de l'écart) | Régime tr/min (% de l'écart) | Poussée kN (% de l'écart) | Vitesse (nœuds) |
|---|---|---|---|---|---|---|
| combiné | Stop → Demi | 5 | 0,312 (44 %) | 127,1 (89 %) | 606 (40 %) | 0,12 |
| combiné | Stop → Demi | 10 | 0,575 (81 %) | 126,7 (83 %) | 1119 (75 %) | 0,46 |
| combiné | Stop → Demi | 15 | 0,687 (97 %) | 127,5 (94 %) | 1383 (92 %) | 0,95 |
| combiné | Stop → Demi | 20 | 0,710 (100 %) | 127,9 (100 %) | 1418 (94 %) | 1,49 |
| combiné | Stop → En avant toute | 5 | 0,312 (48 %) | 137,0 (31 %) | 703 (28 %) | 0,12 |
| combiné | Stop → En avant toute | 10 | 0,400 (61 %) | 155,4 (67 %) | 1078 (43 %) | 0,52 |
| combiné | Stop → En avant toute | 15 | **0,283 (43 %)** | 171,7 (98 %) | **918 (37 %)** | 0,90 |
| combiné | Stop → En avant toute | 20 | 0,341 (52 %) | 172,4 (99 %) | 1134 (46 %) | 1,28 |
| manœuvre | Stop → Demi | 5 | 0,347 (91 %) | 171,3 | 1218 (88 %) | 0,24 |
| manœuvre | Stop → Demi | 10 | 0,381 (100 %) | 172,8 | 1324 (96 %) | 0,74 |
| manœuvre | Stop → Demi | 15 | 0,381 (100 %) | 172,8 | 1288 (94 %) | 1,24 |
| manœuvre | Stop → Demi | 20 | 0,381 (100 %) | 172,8 | 1251 (91 %) | 1,73 |
| manœuvre | Stop → En avant toute | 5 | 0,351 (53 %) | 171,2 | 1230 (49 %) | 0,24 |
| manœuvre | Stop → En avant toute | 10 | 0,636 (97 %) | 170,3 | 2267 (91 %) | 0,93 |
| manœuvre | Stop → En avant toute | 15 | 0,668 (102 %) | 172,6 | 2404 (96 %) | 1,84 |
| manœuvre | Stop → En avant toute | 20 | 0,678 (103 %) | 172,7 | 2381 (96 %) | 2,75 |

Ce que le relevé montre :
- **En manœuvre, le coup de fouet existe :** 90 % de la poussée de Demi en 5 s, de la pleine poussée en 10 s.
- **En combiné, Stop → En avant toute fouette moins bien que Stop → Demi** pendant 20 s (918 à 1 134 kN à 15-20 s, contre 1 383 à 1 418 kN). Le pas **recule** entre 10 et 15 s (0,400 → 0,283) : la consigne de régime monte à 2 %/s vers 100 %, l'enveloppe du programme de charge ne monte que de 1,1 % de la puissance par seconde, et à puissance admise donnée un régime plus haut laisse un pas plus petit (la puissance absorbée croît comme n³ à pas égal). C'est un effet de la loi actuelle, signalé sans y toucher.

## 4. Les autres navires à pas variable
Navires de `[machine.dynamique] type = "pas_variable_dynamique"` : `ferry_eflexer`, `ferry_barfleur`, `ferry_cote_d_opale`, `ferry_pride_of_kent`, `roulier_coraggio`. Les quatre autres reprennent du `navire.toml` de l'E-Flexer le combinateur, le programme de pas, la décharge, le programme de charge, la pente de régime et la vitesse de pas (vérifié par lecture) ; seuls changent puissance, régime, inertie.

Navire tenu à l'arrêt. Temps à 63 et 95 % de la poussée établie (et 95 % du pas et du régime).

| Navire | Mode | Ordre | Poussée établie kN | Poussée 63 % (s) | Poussée 95 % (s) | Pas 95 % (s) | Régime 95 % (s) |
|---|---|---|---|---|---|---|---|
| ferry_eflexer | combiné | Demi | 1501 | 7,7 | 15,7 | 14,6 | 19,0 |
| ferry_eflexer | combiné | En avant toute | 2492 | 27,7 | 369,1 | 351,5 | 14,3 |
| ferry_eflexer | manœuvre | Demi | 1377 | 3,5 | 5,6 | 5,4 | — |
| ferry_eflexer | manœuvre | En avant toute | 2492 | 6,3 | 10,7 | 9,6 | — |
| ferry_barfleur | combiné | Demi | 751 | 7,3 | 13,1 | 12,7 | 15,3 |
| ferry_barfleur | combiné | En avant toute | 1362 | 25,8 | 363,5 | 363,1 | 14,3 |
| ferry_barfleur | manœuvre | Demi | 729 | 3,5 | 5,6 | 5,4 | — |
| ferry_barfleur | manœuvre | En avant toute | 1362 | 6,5 | 11,2 | 10,3 | — |
| ferry_cote_d_opale | combiné | Demi | 1501 | 7,7 | 15,7 | 14,6 | 19,0 |
| ferry_cote_d_opale | combiné | En avant toute | 2492 | 27,7 | 369,1 | 351,5 | 14,3 |
| ferry_cote_d_opale | manœuvre | Demi | 1377 | 3,5 | 5,6 | 5,4 | — |
| ferry_cote_d_opale | manœuvre | En avant toute | 2492 | 6,3 | 10,7 | 9,6 | — |
| ferry_pride_of_kent | combiné | Demi | 1151 | 7,2 | 13,0 | 12,7 | 15,1 |
| ferry_pride_of_kent | combiné | En avant toute | 2142 | 25,2 | 361,7 | 365,9 | 14,3 |
| ferry_pride_of_kent | manœuvre | Demi | 1131 | 3,5 | 5,6 | 5,4 | — |
| ferry_pride_of_kent | manœuvre | En avant toute | 2142 | 6,6 | 11,3 | 10,5 | — |
| roulier_coraggio | combiné | Demi | 1529 | 7,3 | 14,7 | 14,1 | 17,9 |
| roulier_coraggio | combiné | En avant toute | 2595 | 28,4 | 365,6 | 361,8 | 14,3 |
| roulier_coraggio | manœuvre | Demi | 1475 | 3,5 | 5,6 | 5,4 | — |
| roulier_coraggio | manœuvre | En avant toute | 2595 | 6,1 | 10,5 | 9,7 | — |

Les quatre se comportent comme l'E-Flexer, à moins d'une seconde près (Côte d'Opale : chiffres identiques, même fiche machine).

## 5. Loi d'inversion (régime imposé ; navire tenu à l'arrêt, le régime ne dépend pas de la vitesse)
Navires de `type = "loi_inversion"` : `ferry_hiroshima`, `ferry_hiroshima_maquette` (maquette, non jouée, sans transmetteur : délai 0,7 s, pente 13,05 % de 1 140 tr/min par seconde, non déroulée), `peche_chalutier`, `peche_chalutier_20m`, `peche_chalutier_use`.

**Rappel :** c'est la loi d'un essai publié (Okuda et al. 2019S, fig. 6, ferry d'Hiroshima ; reprise pour les chalutiers à inverseur-réducteur) : délai, puis pente constante. Elle n'est pas à retoucher sans décision d'ETDEL.

| Navire | De → à | tr/min | Délai (s) | Pente (tr/min par s) | 50 % (s) | 63 % (s) | 90 % (s) | 95 % (s) |
|---|---|---|---|---|---|---|---|---|
| ferry_hiroshima | Stop → Très lentement (avant ou arrière) | 0 → ±43,0 | 4,04 | 3,81 | 9,7 | 11,2 | 14,2 | 14,8 |
| ferry_hiroshima | Stop → Lentement | 0 → ±65,0 | 4,04 | 3,81 | 12,6 | 14,8 | 19,4 | 20,3 |
| ferry_hiroshima | Stop → Demi | 0 → ±86,3 | 4,04 | 3,81 | 15,4 | 18,4 | 24,5 | 25,6 |
| ferry_hiroshima | Stop → En avant toute | 0 → 168,4 | 4,04 | 3,81 | 26,2 | 31,9 | 43,9 | 46,1 |
| ferry_hiroshima | Stop → En arrière toute | 0 → −134,7 | 4,04 | 3,81 | 21,8 | 26,4 | 35,9 | 37,7 |
| ferry_hiroshima | En avant toute ↔ En arrière toute | 168,4 ↔ −134,7 | 4,04 | 3,81 | 43,9 | 54,2 | 75,7 | 79,7 |
| peche_chalutier | Stop → Très lentement / Lentement / Demi | 0 → ±60 / ±100 / ±144 | 1,00 | 43,4 | 1,7 / 2,2 / 2,7 | 1,9 / 2,5 / 3,1 | 2,3 / 3,1 / 4,0 | 2,3 / 3,2 / 4,2 |
| peche_chalutier | Stop → En avant toute / En arrière toute | 0 → 241,0 / −192,8 | 1,00 | 43,4 | 3,8 / 3,2 | 4,5 / 3,8 | 6,0 / 5,0 | 6,3 / 5,2 |
| peche_chalutier | En avant toute ↔ En arrière toute | 241,0 ↔ −192,8 | 1,00 | 43,4 | 6,0 | 7,3 | 10,0 | 10,5 |
| peche_chalutier_20m | Stop → Très lentement / Lentement / Demi | 0 → ±55,5 / ±91,7 / ±130,7 | 1,00 | 38,4 | 1,8 / 2,2 / 2,7 | 1,9 / 2,5 / 3,2 | 2,3 / 3,2 / 4,1 | 2,4 / 3,3 / 4,3 |
| peche_chalutier_20m | Stop → En avant toute / En arrière toute | 0 → 213,1 / −170,5 | 1,00 | 38,4 | 3,8 / 3,2 | 4,5 / 3,8 | 6,0 / 5,0 | 6,3 / 5,2 |
| peche_chalutier_20m | En avant toute ↔ En arrière toute | 213,1 ↔ −170,5 | 1,00 | 38,4 | 6,0 | 7,3 | 10,0 | 10,5 |
| peche_chalutier_use | Stop → Très lentement / Lentement / Demi | 0 → ±52,3 / ±86,6 / ±121,7 | 1,00 | 34,7 | 1,8 / 2,3 / 2,8 | 2,0 / 2,6 / 3,2 | 2,4 / 3,3 / 4,2 | 2,5 / 3,4 / 4,4 |
| peche_chalutier_use | Stop → En avant toute / En arrière toute | 0 → 192,6 / −154,1 | 1,00 | 34,7 | 3,8 / 3,2 | 4,5 / 3,8 | 6,0 / 5,0 | 6,3 / 5,2 |
| peche_chalutier_use | En avant toute ↔ En arrière toute | 192,6 ↔ −154,1 | 1,00 | 34,7 | 6,0 | 7,3 | 10,0 | 10,5 |

Délai et pente relevés = ceux du `navire.toml` (ferry : 4,04 s, 2,261 % de 168,37 tr/min par seconde ; chalutiers : 1 s, 18 % du régime maximal par seconde). Le régime réel suit la loi au pas près ; la poussée suit le régime sans autre retard (pas fixe). Le chalutier fait Stop → En avant toute en 6,3 s, le ferry en 46 s.

## 6. Ce qui borne la montée (lecture du code)
Sources : `pytheas/serveur/physique/machine.py` (numéros de ligne du chantier `quatre_temps`) et `navires/ferry_eflexer/navire.toml`, `[machine.dynamique]` (l. 214-285) et `[[helices]]` (l. 372-426).

| Ce qui borne | Code | Valeur E-Flexer | Combiné | Manœuvre |
|---|---|---|---|---|
| Vitesse hydraulique du pas | `vitesse_pas`, l. 245-247 ; l. 1023-1032 | 0,08 P/D par s = 0,070 P_D_max/s (ESTIME, *Coastal Inspiration*) | en arrière et en urgence | **dans les deux sens : c'est elle qui fait le temps** |
| Programme de pas en avant | `vitesse_programme_pas`, l. 897-903 ; l. 1027-1029 | 50 % en 8 s, 80 % en 16 s, 95 % en 25 s, 100 % en 40 s (ESTIME, Berg ERC3000) | montée en avant (0,0625/s sous 50 %, un peu sous l'hydraulique) | non |
| Décharge | l. 1027, 1029-1031 | 15 s au moins de 100 à 0 % (ESTIME, W46F) | baisse en avant, retour de l'arrière | non |
| Pente de consigne de régime | l. 1010 | 2 % du régime nominal par s (ESTIME, MAN 48/60CR) | 70 → 100 % en 15 s | sans objet (régime constant) |
| Enveloppe et programme de charge | `pente_charge`, l. 905-913 ; l. 1035-1040 ; borne, l. 976-981 | 10 → 60 % en 45 s, 60 → 100 % en 450 s ; marge 10 %, retour en 10 s (ESTIME, MAN 48/60CR fig. 16) | **au-dessus d'environ 60 % de charge : 95 % de la poussée à 369 s (avant toute), 187 s (arrière toute), navire tenu** | non : l'enveloppe suit la charge (τ = 0,2 s, l. 1037-1038) |
| Pente d'urgence | l. 908-909 ; détection, l. 1055-1060 | 10 → 100 % en 60 s (ESTIME) | levier de ≥ +0,5 à ≤ −0,5 en 5 s au plus | non |
| Limiteur de charge (régulation) | `couple_disponible`, l. 890-895 ; l. 976-977 ; pas limite dans `helices.py` | Q_lim = min(1 ; 0,2 + 0,8·n/n_nom), moins le frottement (2 %) et K_p·retard | borne le pas à la puissance du moment | **borne le pas au point fixe (0,656 au lieu de 0,942)** ; seul frein en dehors de l'hydraulique |
| Régulateur PI | l. 958-960 ; l. 1014 | ω = 2 rad/s, ζ = 0,8 (ESTIME) | régime en retard de moins de 1 s | creux de 1 à 2 % |
| Inertie de la ligne | l. 1015 | 55 000 kg·m² (ESTIME) | idem | idem |

**Ce qui domine :**
- **en mode manœuvre** : la vitesse hydraulique du pas (3 à 11 s de Stop à n'importe quel cran) ; puis le limiteur de charge au point fixe. Pas de programme ni de pente : rien à corriger d'évident, sauf si les valeurs d'ETDEL disent un autre temps de course du pas ;
- **en mode combiné** : jusqu'à Demi, la pente de régime et le programme de pas (15 à 20 s) ; à En avant toute et En arrière toute, **le programme de charge** (6 min pour 95 % de la poussée navire tenu, plus de 5 min pour atteindre le pas du levier navire libre). C'est la « montée lente » ; elle donne aussi le recul du pas pendant un coup de fouet (partie 3).

## 7. Temps du constructeur (partie B)
Recherche sur les guides de projet publics, sans téléchargement gardé, sans compte. **Les temps de prise de charge des quatre-temps ne sont donnés qu'en figures** (courbes charge-temps), que la lecture du texte ne restitue pas ; je n'en tire aucun chiffre. Ce qui est écrit en toutes lettres :

| Document | Ce qui est écrit | Où |
|---|---|---|
| MaK (Caterpillar Motoren), *Project Guide VM 43 C Propulsion*, 09.2008 (moteur de l'E-Flexer : M43C) | figure « Loading conditions at operating temperature », trois courbes : « Emergency loading », « Loading with constant speed », « Loading with combinator min. speed = 70 % nominal speed » ; graduations lues dans le texte de la page : temps 0, 45, 50, 60, 300 s ; charge 0, 25, 50, 70, 75, 100 %. **Quelle courbe passe par quel temps n'est pas lisible dans le texte** : à lire sur la figure. Régulateur : « Adjustable acceleration and deceleration times » (§ 22, sans valeur) ; régime minimal 165 tr/min ; charge au-dessus de la courbe limite évitée par le « load control device » (§ 4) | § 4, p. 6-7 ; § 22, p. 68 ; https://pdfcoffee.com/project-guide-mak-vm-43-c-propulsion-pdf-free.html (copie tierce) |
| MAN Diesel & Turbo, *48/60CR IMO Tier III Project Guide – Marine*, révision 03.2016/2.4 (2017-03-03) | § 2.9.6 « Load application for mechanical propulsion (CPP) », p. 59-61 : fig. 24 (paliers de charge, chute et reprise de régime) et **fig. 25 « Control lever setting and corresponding engine specific acceleration times (for guidance) »** : valeurs en figure seulement ; les temps « concernent le moteur seul », la dynamique du navire pouvant être « jusqu'à 1:100 » plus lente. Moteur froid, urgence (§ 2.9.3, p. 54) : 30 % de charge en 6 à 8 min. § 2.14.3, p. 77-79 : « automatic limitation of the rate of load increase », deux courbes d'accélération (normale, urgence) sans valeur ; moulinet sous 40 s ; contact de réduction du pas à 60 % de la puissance. Réduction de protection (§ 2.10, p. 63) : −5 % en 5 s, puis −35 % en 30 s | https://pdfcoffee.com/man-48-60cr--pdf-free.html (copie tierce) |
| Wärtsilä, *Wärtsilä 46F Product Guide*, 2/2019 | § 2.2 et 2.2.1, p. 14-15 : rampes « preheated » (HT ≥ 70 °C, huile ≥ 40 °C ; la seule à employer si la commande n'a qu'une rampe), « normal » (après 6 min au-dessus de 30 % de charge), « emergency » (alarme visible, déclenchement à la main ou sur condition, par exemple « steering as fast as possible ») ; fig. 2-2 « Maximum load increase rates for variable speed engines » : valeurs en figure seulement. Baisse : au moins 15 s de 100 à 0 % en service normal ; au besoin aussi vite que le pas le permet | https://www.manualslib.com/manual/1643282/W-Rtsil-46f.html?page=14 |
| Wärtsilä, *Wärtsilä 31 Product Guide*, a1, 18/10/2016 | § 2.2.1, p. 2-2 : même structure (fig. 2-2, valeurs en figure) ; « emergency » proche de la capacité maximale ; § 2.2.2, p. 2-3 (électrique, pas notre cas) : positionnement dynamique, rampes de **20 à 30 s de zéro à pleine charge** | https://www.manualslib.com/manual/1228139/Wartsila-31.html?page=12 et ?page=13 |
| Wärtsilä 20 Product Guide, 3/2009 | même texte, fig. 2.3, valeurs en figure | https://studfile.net/preview/1850126/page:3/ |
| Wärtsilä 32, MAN 32/44CR | non lus (copies Scribd seulement, inaccessibles) | — |

**Ce qui n'a pas été trouvé :** aucun temps chiffré dans le texte pour la prise de charge normale, préchauffée ou d'urgence d'un quatre-temps semi-rapide entraînant une hélice à pas variable ; aucun document public de système de commande (programme de pas, « load control », « fast / crash ») au-delà du Berg ERC3000 déjà cité par la note J4 (§ 5.4). Les valeurs du modèle (10 → 60 % en 45 s, 60 → 100 % en 450 s, urgence en 60 s) viennent d'une lecture de la fig. 16 d'une autre édition du guide 48/60CR (note J4 § 4.4, ESTIME) ; je ne les ai pas revérifiées sur la figure.

### Mise en regard
| Cas | Ce que mesure le temps | Modèle, combiné | Modèle, manœuvre | Constructeur |
|---|---|---|---|---|
| Stop → Demi | poussée 95 %, navire tenu | 15,7 s | 5,6 s | non chiffré pour un cran : les guides donnent la charge du moteur, pas la poussée |
| Stop → En avant toute | poussée 95 %, navire tenu | 369 s | 10,7 s | — |
| Stop → En avant toute | charge du moteur 60 → 100 % (programme) | 450 s (ESTIME, lecture MAN 48/60CR fig. 16) | aucun programme | MaK VM 43 C : graduations 45, 50, 60, 300 s ; courbes à lire. MAN : fig. 25, à lire |
| Urgence | charge 10 → 100 % | 60 s (ESTIME, idem) | sans objet | W46F : « emergency » proche de la capacité maximale, valeur en figure |
| Baisse | charge 100 → 0 % | 15 s au moins (décharge du pas) | vitesse hydraulique | W46F, W31, W20 : au moins 15 s ; aussitôt en urgence (LU) |
| Positionnement dynamique (électrique) | charge 0 → 100 % | — | — | W31 : 20 à 30 s (LU) |
| Course du pas | pas de 0 à P_D_max | 14 s (hydraulique) ; programme 40 s en avant | 14 s | non publié par les motoristes |

## Choix à poser à ETDEL (questions fermées, chacune avec son défaut)
1. **Mode manœuvre** (3 à 11 s de Stop à un cran, fait par la vitesse du pas) : le garder tel quel ? Défaut : oui.
2. **Programme de charge du mode combiné** (60 → 100 % en 450 s ; 95 % de la poussée d'En avant toute en 6 min navire tenu) : faut-il le remplacer par la courbe d'un constructeur ? Défaut : oui, par la courbe « Loading with combinator min. speed = 70 % » du guide MaK VM 43 C (moteur de l'E-Flexer), lue sur la figure par ETDEL ou sur ses valeurs de bord, qui priment.
3. **Quelle rampe en manœuvre en combiné :** « préchauffée » (Wärtsilä : la seule si une seule rampe), « normale » (moteur chaud), ou les deux selon le temps passé en charge ? Défaut : une seule rampe, celle du moteur préchauffé, comme le recommande Wärtsilä.
4. **Rampe d'urgence :** garder son déclenchement actuel (levier de ≥ +0,5 à ≤ −0,5 en 5 s) ou l'ajouter à la main (bouton « emergency », alarme visible, comme W46F) ? Défaut : garder le déclenchement actuel.
5. **Recul du pas pendant la montée en régime** (coup de fouet Stop → En avant toute en combiné : la poussée à 15 s est plus faible qu'à Demi) : le corriger quand la loi de charge sera fixée, en laissant le régime monter moins vite que l'enveloppe, ou le laisser ? Défaut : le corriger avec la nouvelle loi (le pas ne recule pas sur un vrai combinateur à « load control », qui retient la montée du levier plutôt que de réduire le pas).
6. **Loi d'inversion** (ferry d'Hiroshima, chalutiers) : la garder, loi d'un essai publié ? Défaut : oui, inchangée.
7. **Autres navires « bi »** (Barfleur, Côte d'Opale, Pride of Kent, Coraggio) : leur appliquer la même loi que l'E-Flexer ? Défaut : oui (même jeu de valeurs aujourd'hui).
8. **Même levier, pas différent selon le mode** (0,154 → pas 0,154 en manœuvre, 0,345 en combiné ; Très lentement à 7,4 nœuds en combiné contre 5,7 attendus) : est-ce voulu ? Défaut : oui, c'est le combinateur ; signalé seulement.

## Défauts pris
1. **Crans arrière de l'E-Flexer** : le transmetteur n'en a pas ; pris en miroir des crans avant (−0,154 ; −0,259 ; −0,381 ; −0,942). Ferry d'Hiroshima : mêmes régimes qu'en avant, En arrière toute à −134,7 tr/min (note J4 § 4.3).
2. **Navire tenu** pour les seuils (réponse de la machine seule, références établies à la même vitesse) ; navire libre seulement en partie 1 bis et pour le coup de fouet.
3. **Départ** : Stop établi dans le mode, enveloppe de charge convergée (`etablir_actionneurs`, pas de 0,1 s, 3 000 s au plus), donc le moteur au repos depuis longtemps.
4. **Grandeurs** : ligne bâbord pour le pas et le régime ; poussée des deux lignes.
5. **Inversion en route** (partie 2) : depuis la route établie (`fiches.vitesse_etablie`), navire tenu à cette vitesse.
6. **Temps du constructeur** : rien n'a été lu sur les figures ; les graduations de la figure MaK sont données telles que le texte de la page les livre.

## Ce qui reste douteux ou non vérifié
- **Figures des constructeurs non lues** : MaK VM 43 C (p. 7), MAN 48/60CR fig. 25, W46F fig. 2-2. Sans elles, aucune valeur de prise de charge du constructeur n'est chiffrée ici ; les valeurs actuelles du modèle (lecture MAN fig. 16, autre édition) ne sont pas revérifiées.
- **Navire tenu contre navire libre** : en combiné, la montée dépend de la vitesse (navire libre, 95 % du pas de référence à 84 s au lieu de 352 s) ; les temps des tableaux tenus sont un pire cas au point fixe.
- **Serveur en marche** : relevé sur le modèle, le `Monde` et l'intégrateur du serveur, sans lancer le serveur ni une cabine.
- **Question ouverte 7** (contournement du programme par un passage en manœuvre ; couple au pas nul à 25 % de la puissance) : non relevée ici.
- **Sur le disque seulement** : le script est dans `tests/` (ignoré) du chantier `quatre_temps` ; il disparaîtra au retrait du chantier s'il n'est pas déplacé.

## Références
### Documents utilisés
- `.claude/taches/quatre_temps_releve.md` (tâche) ; `.claude/taches/journal/deux_temps_releve.md` et son script (méthode).
- `docs/10_physique.md`, § 5.4 « Hélices à pas variable » et « Machines », « À faire » 0.30.0, questions ouvertes 7 et 8 ; `docs/00_cadre.md` (§ 4.5, § 4.8) ; `docs/90_organisation.md`.
- `docs/recherches/j4_arriere_basse_vitesse.md` (§ 4.3, 4.4, 5) ; `docs/recherches/ferry_eflexer_estime.md` (moteurs MaK M43C).
- `Pytheas/pytheas/serveur/physique/machine.py` ; `banc_essais/arriere.py`, `essais_j4.py`, `fiches.py`, `manoeuvres.py` (chantier `quatre_temps`).
- `navires/<id>/navire.toml` des cinq navires à pas variable et des cinq à loi d'inversion.
- Caterpillar Motoren / MaK (2008). *Project Guide VM 43 C Propulsion*, § 4, 22. https://pdfcoffee.com/project-guide-mak-vm-43-c-propulsion-pdf-free.html
- MAN Diesel & Turbo (2017). *48/60CR IMO Tier III Project Guide – Marine*, rév. 03.2016/2.4, § 2.9, 2.10, 2.14. https://pdfcoffee.com/man-48-60cr--pdf-free.html
- Wärtsilä (2019). *Wärtsilä 46F Product Guide*, 2/2019, § 2.2. https://www.manualslib.com/manual/1643282/W-Rtsil-46f.html?page=14
- Wärtsilä (2016). *Wärtsilä 31 Product Guide*, a1, § 2.2. https://www.manualslib.com/manual/1228139/Wartsila-31.html?page=12
- Wärtsilä (2009). *Wärtsilä 20 Product Guide*, 3/2009, § 2.2. https://studfile.net/preview/1850126/page:3/
- Okuda R. et al. (2019S). Conf. Proc. JASNAOE 28:511-516 (loi d'inversion). https://doi.org/10.14856/conf.28.0_511

### Documents utiles
- Berg Propulsion. *ERC 3000 Operation & Service Manual*, issue 1.1 (programme de pas). https://maritimeexpert.wordpress.com/wp-content/uploads/2017/12/berg-manual-cpp-contr-pitch-propeller.pdf
- Wärtsilä 32 et MAN 32/44CR, guides de projet, § « Loading capacity » / « Load application » (non lus).
- `docs/recherches/rtflex_manoeuvre.md` (méthode suivie pour les deux-temps).
