<!-- ETDEL © 2026 — rapport : deux-temps en manœuvre, étape 2, montée en allure d'après les temps du constructeur -->
# Deux-temps en manœuvre : consigne de régime d'après les temps du constructeur (agent propulsion, 17/11/2026)

Copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps` (branche `chantier/deux_temps`, depuis `main` ebd9f9d) ; `git status --short` vide à la reprise (vérifié). Rien de commité, pas de `git stash`, aucune fenêtre, aucun serveur laissé en marche. Banc d'essais et `docs\` intouchés.

## 1. Loi retenue

La loi a été écrite ici avant de coder ; un point a changé en codant (zone linéaire, § 1.4). Le texte ci-dessous est la loi codée.

### 1.1 Ce que dit le manuel (LU)
Source : WinGD, *Marine Installation Manual* RT-flex58T-E (2020-06) et RT-flex50DF (2020-07), § 5.4.2, tableau 5-2 (hélice à pas fixe) et figure 5-5 ; note `docs/recherches/rtflex_manoeuvre.md`.
- **Temps de montée recommandés par cran**, plages de régime en % du régime **CMCR** :
  - Dead slow (25-35 %) et Slow (35-45 %) : 0 ;
  - Half (45-55 %) : 0,1 min ;
  - Full de manœuvre (60-70 %) : 0,5 min ;
  - au-dessus, programme de charge jusqu'à 100 % : Full sea 1 (92 %) en 15 min au 58T-E et 12 min au 50DF ; Full sea 2 (100 %) en 32 min et 24 min.
- **Une baisse** peut se faire en moitié moins de temps.
- **En arrière**, mêmes crans (figure 5-5).
- **Le manuel ne donne pas** de valeur en tr/min par seconde, ni rien au-delà de Full astern.

### 1.2 Ce que j'en déduis (ESTIME, méthode)
- **Référence des pourcentages : le régime MCR spécifié de la fiche (`regime_MCR_tr_min`, 76,3 tr/min au KVLCC2).**
  - Le tableau se termine à 100 % de la puissance (Full sea 2), c'est-à-dire au CMCR, le régime de contrat. Dans le modèle, ce régime de contrat est le MCR spécifié.
  - `regime_nominal_tr_min` (78 tr/min, L1 du S80MC-C8.2) reste la référence des pourcentages MAN de la séquence d'inversion.
  - Écart avec le « régime nominal » écrit dans la tâche : 2,2 % (45 % donne 34,3 tr/min au lieu de 35,1). Défaut pris, voir § 7.
- **La plage se lit sur la consigne courante |c|** (décision d'ETDEL : par le régime), ni sur le nom du cran, ni sur l'ordre.
- **Pente d'une ligne du tableau = (haut − bas) × n_MCR / temps** : la plage du cran est parcourue dans le temps du cran. Un temps de 0 veut dire sans borne.
- **Chaque ligne vaut depuis le haut de la précédente jusqu'à son propre haut.**
  - L'intervalle de 55 à 60 % prend donc la pente de Full de manœuvre. Méthode : le temps d'un cran est celui de la montée vers ce cran ; entre le haut de Half et le bas de Full, la machine monte vers Full.
  - Sous 25 % (le régime minimal est à 23,6 % du MCR), c'est la première ligne : sans borne.
- **Descente :** la pente est divisée par `fraction_temps_descente` = 0,5 (LU : « moitié moins de temps »).
- **Au-dessus du haut de la dernière ligne (70 % du MCR) :**
  - montée en avant : programme de charge, de pente (n_MCR − 0,70·n_MCR) / `duree_programme_charge_s`. La durée reste celle de la fiche (1800 s), et vaut maintenant de 70 à 100 % ;
  - montée en arrière (En arrière toute est à 90 % du MCR) : la pente de la dernière ligne est prolongée. ESTIME : le manuel n'a pas de programme en arrière, et le modèle n'en avait pas ;
  - descente, dans les deux sens : la pente de descente de la dernière ligne est prolongée. ESTIME : le modèle n'avait pas de programme de baisse ; voir la question au § 7.
- **Le seuil du programme est le haut de la dernière ligne.** La clé `fraction_debut_programme` sort, pour ne pas écrire le même nombre deux fois.
- **Le programme n'agit plus sous son seuil.** Le plafond (pente + (n_début − c)/τ) et le terme de remontée au ralenti (`TAU_REMONTEE_RALENTI`, 2 s) sortent. Après un lancement, la consigne part du régime réel (vers 10 % du MCR), dans la plage sans borne : elle rejoint le régime minimal pendant la stabilisation, en avant comme en arrière.
- **Inchangés :** lancement, stabilisation de 7 s au régime minimal, régulateur PI, limiteur de couple, inertie, air.

### 1.3 Forme codée (`ParametresDeuxTemps.derivee_consigne`, `machine.py` l. 496)
Notations : a = sens·c (consigne en valeur absolue), e = sens·(cible − c) (écart dans le sens de marche), τ_c = `TAU_CONSIGNE`. Chaque plage k a un début, un haut et une pente.
```
dc/dt   = sens · sat( e/τ_c , −B_desc(a) , B_mont(a) )
B_mont  = min sur les plages k telles que haut_k > a        de  pente_k     + max(début_k − a, 0)/τ_c
B_desc  = min sur les plages k telles que début_k < a       de  pente_k/0,5 + max(a − haut_k, 0)/τ_c
```
- Une plage fictive « au-dessus » (de 70 % à l'infini) a pour pente : en montée, le programme en avant ou la pente de Full en arrière ; en descente, la pente de Full.
- Dans la plage où se trouve a, la borne vaut la pente de cette plage.
- À l'approche d'une plage plus lente, la borne y descend au premier ordre de τ_c. Elle reste ainsi **continue en a**, et la consigne, intégrée par le RK4, reste continue.
- La fonction est pure, et tout l'état est dans `EtatNavire` (actionneur `consigne_<i>`, inchangé).

### 1.4 Point changé en codant : la zone linéaire
- **Première idée :** la consigne rejoint l'ordre en `TAU_SUIVI_CONSIGNE` = 1 s, et la pente change en saut au bord d'une plage.
- **Ce que le RK4 a montré :** au bord de la plage sans borne, la borne passe d'une valeur infinie à 1,27 tr/min par s au milieu d'un pas. La consigne a franchi le bord de 0,38 tr/min en un pas, ce qui raccourcit la plage Half de 0,3 s (5,72 s au lieu de 6).
- **Correction :** une constante propre, `TAU_CONSIGNE` = 0,1 s (`# ESTIME` : le constructeur dit 0 ; c'est la plus petite constante que le pas de 20 ms résout bien, 5 pas), et une borne continue d'une plage à l'autre (forme du § 1.3).
- **Coût mesuré :**
  - Half : 6,08 s ;
  - Full de manœuvre : 30,2 s en avant, 30,0 s en arrière ;
  - de 55 à 60 % : 15,0 s ;
  - de 23,6 % (régime minimal) à 45 % : 0,5 s.
- `TAU_SUIVI_CONSIGNE` (1 s, suivi du régime réel hors marche) est inchangé.

### 1.5 Valeurs au KVLCC2 (n_MCR = 76,3 tr/min)

| Plage de la consigne, % MCR | tr/min | Montée, tr/min par s | Descente, tr/min par s |
|---|---|---|---|
| 0 à 45 | 0 à 34,34 | sans borne (τ_c = 0,1 s) | sans borne (τ_c = 0,1 s) |
| 45 à 55 (Half, 6 s) | 34,34 à 41,97 | 1,272 | 2,543 |
| 55 à 70 (Full de manœuvre, 30 s par 10 %) | 41,97 à 53,41 | 0,2543 | 0,5087 |
| au-dessus de 70 %, en avant | 53,41 à 76,3 | 0,01272, soit 0,763 tr/min par min (programme) | 0,5087 |
| au-dessus de 70 %, en arrière | 53,41 à 68,7 | 0,2543 | 0,5087 |

**Programme de 70 à 100 % du MCR :**
- avec la durée de la fiche : 30 min ;
- avec les durées du manuel (non appliquées) : 15 min de 70 à 92 %, puis 32 min de 92 à 100 % au RT-flex58T-E, soit 47 min ; 12 + 24 = 36 min au RT-flex50DF.

**Jusqu'à En avant toute du KVLCC2** (73,71 tr/min, 96,6 % du MCR), en partant de 70 % :
- avec la fiche : 26,6 min ;
- au 58T-E : 15 + 18,4 = 33,4 min ;
- au 50DF : 12 + 13,8 = 25,8 min.

**Avant ce changement,** le programme allait de 90 à 100 % en 30 min (0,254 tr/min par min), précédé du filtre de 50 s.

## 2. Fichiers et lignes touchés

### `pytheas/serveur/physique/machine.py`
- **En-tête du module, l. 75-78 :** la marche du deux-temps (consigne par plages, programme de charge).
- **`TAU_CONSIGNE` = 0,1 s, l. 327-330 :** nouvelle constante (ESTIME) ; `TAU_REMONTEE_RALENTI` retiré.
- **`ParametresDeuxTemps` :**
  - champs `plages`, `fraction_descente` et `pente_programme` ; `tau_consigne` et `n_debut_programme` retirés ;
  - lecture et contrôle de `plages_manoeuvre` et de `fraction_temps_descente` (l. 451-463) ; pente du programme (l. 477) ;
  - nouvelle méthode `derivee_consigne` (l. 496-509).
- **`MachineDeuxTemps.derivees` :** la ligne de dc/dt appelle `p.derivee_consigne(c, cible, sens)`. Le filtre, la remontée au ralenti et le plafond sont retirés.

### `navires/kvlcc2/navire.toml`, `[machine.dynamique]`
- `constante_temps_consigne_s` et `fraction_debut_programme` sortent, avec leurs commentaires.
- `plages_manoeuvre` (l. 134) et `fraction_temps_descente` (l. 135) entrent, avec leur source.
- `duree_programme_charge_s` est gardée, commentaire refait (l. 136-139).

### Les six fiches estimées
`conteneurs_blandine_delmas`, `conteneurs_cma_cgm_marco_polo`, `conteneurs_elance`, `petrolier_panamax`, `petrolier_vlcc`, `transporteur_voitures_k`.
- Écrites par `estimer_navire.estimer()` du chantier (le texte que l'outil écrit, sans le réglage du pilote qui suit).
- **Vérifié avant le changement :** l'estimation refaite redonnait chaque fiche au caractère près.
- **Différence après le changement :** 3 lignes par fiche seulement (commentaire de `[machine.dynamique]`, deux clés sorties, deux clés entrées). Les clés viennent du KVLCC2 (`famille_mono` en copie la section `[machine.dynamique]`), donc une estimation refaite redonne la nouvelle loi.

### `pytheas/outils/estimer_navire.py`, l. 457
Seulement le commentaire écrit au-dessus de `[machine.dynamique]` : la source WinGD y est ajoutée. Aucun code de calcul n'a été touché.

### Tests (`tests\` n'est pas suivi par git ; copiés de `D:\CLAUDE_CODE\_SIMU\Pytheas\tests`)
- **`tests\propulsion\__init__.py` et `tests\propulsion\conftest.py` :** copiés tels quels.
- **`tests\propulsion\test_machine.py` :**
  - nouveaux : `parametres_kvlcc2`, `test_consigne_pente_par_plage_signes_et_descente`, `instants_consigne`, `test_consigne_temps_par_plage_depuis_l_arret[73.71 et −68.7]`, `test_consigne_descente_en_moitie_moins_de_temps`, `test_programme_ne_retient_pas_la_remontee_au_ralenti[52 et −52]`, `test_sauvegarde_et_restauration_en_cours_de_montee_au_bit_pres` (l. 280-378) ;
  - `test_inversion_a_l_arret`, l. 101 : borne −26,0 portée à −26,0 − 1e-9. Avec la nouvelle loi, l'arbre est établi à −26 tr/min au bout de 60 s, et l'arrondi le place 3·10⁻¹⁵ dessous. Avec le filtre de 50 s, il n'y arrivait pas.
  - Aucun test existant ne portait sur le filtre de 50 s lui-même.
- **`tests\releve_deux_temps.py` :** adapté à la loi (indicateur « programme », colonne du constructeur par la plage de régime en % du MCR, libellé « plages » au lieu de « filtre »).

## 3. Tests
Commande, depuis `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps` :
```
.venv\Scripts\python.exe -m pytest tests/propulsion/test_machine.py -q -p no:cacheprovider
```
- **Avant le changement :** `54 passed in 65.16s`.
- **Après :** `61 passed in 72.52s (0:01:12)`.

Seuls ces tests de la machine ont été lancés, pas la suite entière.

## 4. Relevé, avant et après

**Commandes :**
- avant : relevé `deux_temps_releve.md`, même commit, script reconnu déterministe ;
- après :
  ```
  set PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps
  .venv\Scripts\python.exe tests\releve_deux_temps.py 1 2 3 4
  ```
  252 s de calcul.

**Lecture des tableaux :**
- le premier nombre est le temps du régime réel, en secondes depuis l'ordre ; celui entre parenthèses est le temps de la consigne ;
- « % MCR » est le régime de l'ordre ; la plage du constructeur appliquée est dans la dernière colonne.

### 4.1 KVLCC2, de Stop à chaque cran, départ arrêté

| Cran | tr/min | % MCR, plage | 63 % avant | 63 % après | 95 % avant | 95 % après | Vitesse à 95 %, avant → après (nœuds) |
|---|---|---|---|---|---|---|---|
| Très lentement en avant | 26,00 | 34, sans attente | 12,7 (12,6) | 5,5 (3,5) | 107,1 (107,0) | 12,1 (10,5) | 0,17 → 0,01 |
| Lentement en avant | 38,00 | 50, Half | 32,5 (32,4) | 11,8 (10,3) | 132,7 (132,5) | 15,6 (12,2) | 0,39 → 0,02 |
| Demi en avant | 52,00 | 68, Full de manœuvre | 42,9 (42,8) | 14,4 (10,5) | 143,1 (142,9) | 46,3 (46,1) | 0,73 → 0,24 |
| En avant toute | 73,71 | 97, programme | 55,3 (55,1) | 34,7 (34,4) | 2024,3 (607,8) | 2008,3 (1368,6) | 13,07 → 13,07 |
| Très lentement en arrière | −26,00 | 34 | 6,8 (7,2) | 5,4 (3,4) | 102,5 (102,5) | 11,8 (10,4) | −0,12 → −0,01 |
| Lentement en arrière | −38,00 | 50 | 28,6 (28,5) | 11,6 (10,3) | 128,7 (128,6) | 14,5 (12,1) | −0,28 → −0,01 |
| Demi en arrière | −52,00 | 68 | 39,2 (39,1) | 13,7 (10,5) | 139,3 (139,2) | 46,2 (46,1) | −0,53 → −0,18 |
| En arrière toute | −68,70 | 90, pente de Full prolongée | 45,2 (45,1) | 22,1 (22,0) | 145,3 (145,1) | 108,6 (108,4) | −0,92 → −0,68 |

Temps à 50 % et à 90 %, avant → après :
- Très lentement en avant : 9,5 → 4,6 et 72,4 → 11,7 ;
- Lentement en avant : 17,3 → 10,5 et 98,0 → 14,9 ;
- Demi en avant : 27,9 → 12,4 et 108,4 → 36,1 ;
- En avant toute : 37,5 → 15,8 et 1414,5 → 1398,5 ;
- Très lentement en arrière : 5,4 → 4,6 et 67,9 → 11,5 ;
- Lentement en arrière : 13,6 → 10,5 et 94,0 → 14,0 ;
- Demi en arrière : 24,1 → 12,1 et 104,7 → 36,0 ;
- En arrière toute : 30,1 → 14,0 et 110,6 → 95,1.

À la fin de la stabilisation (10,3 s), la consigne est à 18,0 tr/min en avant comme en arrière : avant le changement, elle n'était qu'à 13,9 tr/min en avant (le programme ne retient plus la remontée au ralenti). Le limiteur de couple est saturé 3,6 à 9,3 s jusqu'à Demi (jamais avant) : l'arbre suit la consigne avec 8 à 15 tr/min de retard pendant quelques secondes.

### 4.2 KVLCC2, d'un cran à l'autre, régime et route établis au cran de départ

| De → à | 50 % avant → après | 63 % avant → après | 90 % avant → après | 95 % avant → après | Vitesse à 95 %, avant → après |
|---|---|---|---|---|---|
| Très lentement → Lentement (26 → 38) | 34,8 → 1,5 (0,1) | 49,9 → 1,9 | 115,3 → 2,9 | 149,9 → 3,1 (2,8) | 5,62 → 5,42 |
| Lentement → Demi (38 → 52) | 34,8 → 15,3 | 49,9 → 22,5 | 115,3 → 37,4 | 150,0 → 40,1 (39,9) | 8,25 → 7,99 |
| Demi → En avant toute (52 → 73,71) | 51,8 → 748,7 | 83,4 → 970,6 | 1046,4 → 1691,5 | 1521,2 → 2166,4 (1516,7) | 14,61 → 14,61 |
| En avant toute → Demi (73,71 → 52) | 34,9 → 21,6 | 50,0 → 27,2 | 115,3 → 38,6 | 149,9 → 40,8 (40,5) | 14,66 → 15,21 |
| Demi → Lentement (52 → 38) | 34,8 → 14,0 | 49,9 → 17,5 | 115,3 → 21,2 | 149,9 → 21,5 (21,0) | 10,50 → 10,80 |
| Lentement → Très lentement (38 → 26) | 34,8 → 3,3 (1,5) | 49,8 → 4,3 | 115,2 → 6,9 | 149,9 → 7,5 (1,7) | 7,71 → 7,91 |

- **Lentement → Demi** traverse le haut de Half puis Full de manœuvre : 40 s, dont 37 s pour 41,97 → 52 tr/min à la pente de Full.
- **Demi → En avant toute** est plus lent qu'avant : de 52 à 53,41 tr/min à la pente de Full, puis programme de charge dès 70 % du MCR au lieu de 90 %. La consigne arrive à 95 % à 1517 s au lieu de 1152 s. Le limiteur de couple est saturé 841 s, contre 1417 s avant.
- **Les descentes** se font à la pente de descente de la plage. Pour Lentement → Très lentement, la consigne est au bout en 1,7 s ; l'arbre met 7,5 s, couple moteur nul, freiné par l'hélice.

### 4.3 KVLCC2, coup de fouet depuis l'arrêt (ordre tenu, puis Stop)

| Ordre | Tenu (s) | Régime à la fin de l'ordre, avant → après (tr/min) | % de l'écart demandé | Poussée, avant → après (kN) | % de la poussée au point fixe au régime du cran |
|---|---|---|---|---|---|
| Stop → Demi (52) | 10 | 13,5 → 18,1 | 26 → 35 | 144 → 258 | 7 → 12 |
| Stop → Demi (52) | 15 | 18,5 → 34,5 | 36 → 66 | 271 → 939 | 13 → 44 |
| Stop → Demi (52) | 20 | 21,6 → 42,8 | 42 → 82 | 367 → 1444 | 17 → 68 |
| Stop → Demi (52) | 30 | 27,1 → 45,2 | 52 → 87 | 577 → 1607 | 27 → 75 |
| Stop → En avant toute (73,71) | 10 | 13,5 → 18,1 | 18 → 25 | 144 → 258 | 3 → 6 |
| Stop → En avant toute (73,71) | 15 | 18,8 → 34,5 | 25 → 47 | 277 → 939 | 6 → 22 |
| Stop → En avant toute (73,71) | 20 | 23,5 → 42,8 | 32 → 58 | 435 → 1444 | 10 → 34 |
| Stop → En avant toute (73,71) | 30 | 31,7 → 45,2 | 43 → 61 | 790 → 1607 | 18 → 38 |

Les références au point fixe sont inchangées : 2133 kN à 52 tr/min, 4285 kN à 73,71 tr/min. Les deux ordres donnent le même régime jusqu'à 30 s, parce que la consigne est encore dans les plages communes (Half, puis Full jusqu'à 53,41 tr/min).

### 4.4 Les sept deux-temps, Stop → Demi et Stop → En avant toute

| Navire | Ordre | 63 % avant → après | 95 % avant → après | Vitesse à 95 %, avant → après | Limiteur saturé, avant → après (s) |
|---|---|---|---|---|---|
| kvlcc2 | Demi | 42,9 → 14,4 | 143,1 → 46,3 | 0,73 → 0,24 | 0 → 9,3 |
| kvlcc2 | En avant toute | 55,3 → 34,7 | 2024,3 (607,8) → 2008,3 (1368,6) | 13,07 → 13,07 | 1955 → 1946 |
| conteneurs_blandine_delmas | Demi | 42,6 → 11,3 | 142,8 → 45,1 | 1,61 → 0,56 | 0 → 3,6 |
| conteneurs_blandine_delmas | En avant toute | 55,1 → 33,4 | 710,5 (606,7) → 1367,4 (1367,0) | 11,12 → 12,20 | 630 → 3,6 |
| conteneurs_cma_cgm_marco_polo | Demi | 42,7 → 12,0 | 142,8 → 76,1 (45,2) | 3,09 → 2,12 | 0 → 41,2 |
| conteneurs_cma_cgm_marco_polo | En avant toute | 55,1 → 33,9 | 883,2 (607,8) → 1368,1 (1367,8) | 21,44 → 22,93 | 826 → 286 |
| conteneurs_elance | Demi | 43,0 → 9,6 | 142,7 → 47,7 (44,0) | 5,67 → 2,30 | 0 → 5,5 |
| conteneurs_elance | En avant toute | 55,6 → 33,1 | 606,6 (607,5) → 1367,2 (1366,5) | 22,81 → 23,00 | 387 → 96 |
| petrolier_panamax | Demi | 42,6 → 11,9 | 142,8 → 45,3 | 1,59 → 0,54 | 0 → 4,5 |
| petrolier_panamax | En avant toute | 55,0 → 33,7 | 766,5 (608,1) → 1368,0 (1367,7) | 12,33 → 13,55 | 685 → 4,5 |
| petrolier_vlcc | Demi | 42,9 → 14,3 | 143,1 → 46,3 | 0,72 → 0,24 | 0 → 8,8 |
| petrolier_vlcc | En avant toute | 55,3 → 34,7 | 1758,5 (607,8) → 1780,6 (1368,6) | 12,73 → 12,73 | 1679 → 973 |
| transporteur_voitures_k | Demi | 42,8 → 10,5 | 142,8 → 55,0 (44,3) | 3,05 → 1,44 | 0 → 16,2 |
| transporteur_voitures_k | En avant toute | 55,3 → 33,2 | 705,1 (608,2) → 1367,5 (1367,0) | 16,46 → 17,56 | 646 → 181 |

Les temps de lancement ne changent pas (1,2 à 3,3 s).

**Stop → Demi :**
- la consigne arrive à 95 % vers 44 à 46 s sur les sept navires ;
- l'arbre y arrive au même moment, sauf là où le limiteur de couple le retient : Marco Polo 76 s, transporteur de voitures 55 s.

**Stop → En avant toute :**
- la consigne arrive à 95 % vers 1367 s (22,8 min) sur les sept navires, au lieu de 607 s avant. C'est l'effet du seuil du programme abaissé de 90 à 70 % ;
- le limiteur de couple pèse moins, puisque le navire a le temps de prendre de l'erre ;
- l'arbre arrive à 95 % à la même heure que la consigne sur les cinq navires autres que les deux VLCC (KVLCC2 2008 s, VLCC 1781 s).

## 5. Ce que le banc d'essais et les fiches pourraient voir changer
Rien n'a été modifié dans `pytheas/banc_essais/`. Aucun essai du banc ne lit `constante_temps_consigne_s`, `fraction_debut_programme` ou `TAU_REMONTEE_RALENTI` (recherche dans `pytheas/`). En revanche, tout ce qui fait tourner la machine du jeu (`essais_j4.py`, `arriere.py`, `fiches.py`) verra la nouvelle dynamique :
- **E4-5, arrêt d'urgence du KVLCC2 au réel, et arrêts en marche arrière (`arriere.py`) :** en arrière, la consigne monte plus vite (En arrière toute à 95 % en 108,6 s au lieu de 145,3 s). La distance et le temps d'arrêt devraient raccourcir ; les fourchettes de référence peuvent ne plus être tenues.
- **E4-8, lancements alternés et inversions en marche** (fiche : un lancement toutes les 45 s) : entre deux lancements, l'arbre atteint maintenant son régime. La chute de pression par inversion et le nombre de lancements réussis peuvent changer (12/12 au KVLCC2 auparavant, 5 inversions en marche sur 12, question ouverte 5 de `docs/10_physique.md`).
- **Fiche de manœuvre PDF, ligne « Stop → Demi en avant : 90 % du régime » :** KVLCC2 108 s avant, 36 s maintenant (relevé, 90 % à 36,1 s).
- **Empreintes au bit près (`empreintes.py`) des campagnes qui emploient la machine du jeu :** elles changent. Les campagnes à régime imposé du banc J1 (`[machine] type = "regime_constant"`) ne changent pas.
- **Pilote (`essais_pilote`, `[pilote]`) :** il n'a pas été vérifié s'il emploie la machine du jeu. S'il l'emploie, son réglage peut bouger.

## 6. Lecteurs hors de mon périmètre (signalés, non modifiés)
- **`docs/10_physique.md` § 5.4, l. 177** : « plage de manœuvre filtrée au premier ordre, programme de charge au-dessus de 90 % du MCR ». À remplacer par : consigne par plage de régime d'après les temps du constructeur (WinGD, tableau 5-2), programme de charge au-dessus de 70 % du MCR.
- **`docs/10_physique.md`, « À faire » 0.30.0, « Deux-temps en manœuvre » :** à mettre à jour ou à retirer quand ETDEL aura validé.
- **`docs/recherches/rtflex_manoeuvre.md`, l. 39-40 :** décrit le modèle d'avant (filtre de 50 s, seuil à 90 %).
- **`D:\CLAUDE_CODE\_SIMU\Pytheas\tests\propulsion\test_machine.py` (main) :** ancienne version, à remplacer par celle du chantier à la fusion.
- **Phileas :** il lit `ctx["machine"]` (`regime_consigne`, etc.), dont les clés ne changent pas ; aucun de ses fichiers `.gd` ne lit les clés retirées (recherche faite).

## 7. Défauts pris et questions pour ETDEL (à porter dans les « Questions ouvertes » de `docs/10_physique.md`)
1. **Référence des pourcentages :** le régime MCR spécifié (CMCR du manuel), pas le régime nominal L1 ; écart de 2,2 %. Le seuil du programme est à 70 % de 76,3, soit 53,4 tr/min, au lieu de 54,6.
2. **Intervalle de 55 à 60 % :** il prend la pente de Full de manœuvre.
3. **« Sans attente » (temps 0) :** la consigne rejoint l'ordre au premier ordre de 0,1 s (`TAU_CONSIGNE`, ESTIME) ; la même constante adoucit l'entrée dans une plage plus lente (Half 6,08 s, Full 30,2 s mesurés).
4. **Au-dessus de 70 % :**
   - en arrière, la pente de Full est prolongée (pas de programme) ;
   - en descente, dans les deux sens, la pente de descente de Full est prolongée : En avant toute → Demi en 41 s.
   - Le manuel lu à la lettre (une baisse en moitié du temps du programme) donnerait environ 13 min d'En avant toute à 70 %. Défaut : pas de programme de baisse.
5. **Durée du programme :** 1800 s de la fiche (MAN, donnée de 90 à 100 %), gardée de 70 à 100 %. Elle donne 26,6 min de 70 % à En avant toute au KVLCC2, contre 33,4 min au RT-flex58T-E et 25,8 min au RT-flex50DF.
6. **Stop → En avant toute plus lent qu'avant :** la consigne arrive à 95 % en 22,8 min au lieu de 10,1 min, à cause du seuil abaissé (décision d'ETDEL). Pour un navire qui quitte un poste à quai, l'ordre En avant toute est donc un ordre de mer.
7. **Manœuvre regrettée à En avant toute** (comportement inchangé dans son principe) : le combustible revient avec 7 s de stabilisation au régime minimal ; la consigne descend alors à la pente de Full (0,51 tr/min par s, environ 3,6 tr/min en 7 s), puis remonte au programme (0,76 tr/min par min), soit environ 5 min pour reprendre ces 3,6 tr/min. Le modèle d'avant en perdait davantage. Non relevé en détail.

## 8. Ce qui reste douteux ou non vérifié
- **Banc et suite complète :** ni le banc d'essais ni la suite complète des tests n'ont été lancés (c'est le travail de l'orchestrateur). Les tests du noyau (`test_contrat_modules`, `test_determinisme`) n'ont pas été copiés ni lancés ; ils emploient toute la bibliothèque avec la machine du jeu.
- **Serveur réel et conning :** aucun lancement réel du serveur ni du conning.
- **Moteur de référence :** les machines des sept navires sont des MAN MC/ME estimés ; les temps viennent de WinGD RT-flex. Que MAN donne les mêmes temps n'est pas vérifié.
- **Continuité :** la borne de pente est continue en |c| tant que les pentes décroissent en montant (c'est le cas du tableau). Une fiche qui ferait suivre une plage lente d'une plage plus rapide aurait un saut de borne, sans danger mais avec une petite erreur du RK4 au passage. Ce cas n'est pas contrôlé à la lecture.
- **Incident pendant le travail : écriture dans `main`.** Le `.venv` du chantier résout `pytheas` vers `D:\CLAUDE_CODE\_SIMU\Pytheas` (installation en mode modifiable) quand un script est lancé hors de la racine du chantier.
  - Mon premier passage d'estimation (script de vérification dans le dossier temporaire) a donc tourné sur `main`. Il a réécrit les six fiches estimées de `main`, octet pour octet identiques, puisque le KVLCC2 de `main` n'avait pas changé : `git status --short` de `main` est vide.
  - Seules les dates de modification de ces six fichiers ont changé.
  - Tout le reste a été refait avec `PYTHONPATH` pointé sur le chantier, et vérifié (`pytheas.__file__`).
  - **Le relevé de l'étape 1 a lui aussi tourné sur le code de `main`**, au même commit ebd9f9d : ses chiffres valent pour le chantier.
- **Fragilité pour la suite :** `python tests\releve_deux_temps.py` sans `PYTHONPATH` mesure `main`, pas le chantier. `python -m pytest` depuis la racine du chantier mesure bien le chantier (vérifié).
- **Relevé « après » :** il n'a été passé qu'une fois. Le déterminisme est couvert par les tests (`test_etat_dans_l_etat_du_navire…`, `test_sauvegarde_et_restauration_en_cours_de_montee_au_bit_pres`).
- **Hors du relevé :** inversions en marche, lancements sous pression réduite et effet de la profondeur n'ont pas été relevés avec la nouvelle loi.

## 9. Suite : programme de charge du RT-flex58T-E et baisse programmée (décisions d'ETDEL après la validation)

Base : commit a6f9acf. Les fichiers non commités de l'agent `validation` (`pytheas/banc_essais/essais_j4.py`, `references.py`, `deux_temps.py`) n'ont pas été touchés. Le relevé lit `essais_j4.ordres_fpp` et `vitesse_reference` dans la version de la validation. Rien de commité, pas de `git stash`, rien dans `main` (`git status` de `main` vide). `PYTHONPATH` pointe sur le chantier et `pytheas.__file__` a été contrôlé avant chaque passage.

### 9.1 Ce que je retiens de la note (tableau 5-2, RT-flex58T-E, LU)
- **Les temps sont « par cran » :** chacun est le temps pour passer du cran précédent à ce cran.
  - Full sea 1 (92 % du CMCR) : 15 min depuis Full de manœuvre, dont le haut (70 %) est l'endroit où le manuel fait commencer le programme. Ligne retenue : [0,70, 0,92, 900 s].
  - Full sea 2 (100 %) : 32 min depuis Full sea 1. Ligne retenue : [0,92, 1,00, 1920 s].
- **Baisse :** « moitié moins de temps que les valeurs du tableau ». Le programme est parcouru à l'envers, deux fois plus vite (même `fraction_temps_descente`).
- **Arrière :** la note dit seulement que « les mêmes crans valent en arrière (figure 5-5) », jusqu'à Full astern. Elle ne parle d'aucun programme en arrière : mon défaut est inchangé (au-dessus de 70 %, pente de Full prolongée, en montée comme en baisse).

### 9.2 Loi du programme, KVLCC2 (n_MCR = 76,3 tr/min), en avant au-dessus de 70 % du MCR

| Plage, % MCR | tr/min | Montée | Baisse |
|---|---|---|---|
| 70 à 92 (Full sea 1, 15 min) | 53,41 à 70,20 | 1,119 tr/min par min | 2,238 tr/min par min |
| 92 à 100 (Full sea 2, 32 min) | 70,20 à 76,30 | 0,191 tr/min par min | 0,381 tr/min par min |

- **Durées qui en découlent :**
  - de 70 % à En avant toute (73,71 tr/min, 96,6 %) : 900 + 1104 = 2004 s (33,4 min) ;
  - baisse d'En avant toute à 70 % : 1002 s (16,7 min).
- **Avant (a6f9acf) :** une seule pente de 0,763 tr/min par min de 70 à 100 %, sans baisse programmée.
- **Code :** les lignes du programme sont des plages de plus, à la suite de `plages_manoeuvre`, dans la même fonction `derivee_consigne`. La dernière est ouverte vers le haut.
- **Continuité :** les bornes restent continues ; les pentes décroissent en montant (sans borne, sans borne, 1,27, 0,254, 0,0187, 0,0032 tr/min par s).
- **Arrière :** une seule plage au-dessus de 70 %, à la pente de Full.

### 9.3 Fichiers et lignes
- **`pytheas/serveur/physique/machine.py` :**
  - en-tête, l. 77-79 ;
  - champ `programme` (l. 433), à la place de `pente_programme` ;
  - lecture de `plages_manoeuvre` et `programme_charge` à la suite, contrôle commun (hauts croissants d'une liste à l'autre), dernière ligne ouverte (l. 451-467 et 483) ;
  - `derivee_consigne` (l. 502-514) : plages de manœuvre plus programme en avant, ou plus la pente de Full prolongée en arrière ; même formule de bornes, montée et baisse.
- **`navires/kvlcc2/navire.toml`, l. 136-139 :** `duree_programme_charge_s` sort ; `programme_charge = [[0.70, 0.92, 900.0], [0.92, 1.00, 1920.0]]` entre, avec sa source.
- **Les six fiches estimées :** réécrites par `estimer_navire.estimer()` du chantier ; une ligne change par fiche (`duree_programme_charge_s` sort, `programme_charge` entre).
  - `estimer_navire.py` n'est pas modifié : il copie `[machine.dynamique]` du KVLCC2, et son commentaire cite déjà le tableau 5-2 pour le programme de charge.
- **`tests\propulsion\test_machine.py` :**
  - `test_consigne_pente_par_plage_signes_et_descente` : pentes Full sea 1 et Full sea 2, baisse à l'envers, arrière inchangé ;
  - `test_consigne_temps_par_plage_depuis_l_arret` : 70 → 71 % en 900/22 s en avant ;
  - `test_consigne_descente_en_moitie_moins_de_temps` : part maintenant de 69 % ; 65 → 60 % en 7,5 s, 55 → 45 % en 3 s ;
  - nouveaux : `instants_loi` (la loi seule, RK4 au pas de 20 ms) et `test_programme_de_charge_en_deux_temps_et_baisse_en_moitie_moins_de_temps` (70 → 92 % en 900 s, 92 → 96 % en 960 s ; baisse 96 → 92 % en 480 s, 92 → 70 % en 450 s ; arrière 70 → 80 % en 30 s et 80 → 70 % en 15 s).
- **`tests\releve_deux_temps.py` :** nouvelle partie 5.

### 9.4 Tests
Depuis `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps`, `PYTHONPATH` sur le chantier :
```
.venv\Scripts\python.exe -m pytest tests/propulsion/test_machine.py -q -p no:cacheprovider
```
Résultat : `62 passed in 72.67s (0:01:12)`.

### 9.5 Relevé, avant (a6f9acf) et après
Commande : `.venv\Scripts\python.exe tests\releve_deux_temps.py 5`. Avant : 124 s de calcul ; après : 134 s. Temps du régime réel en s depuis l'ordre, consigne entre parenthèses.

| Ordre | Départ | 50 %, avant → après | 63 %, avant → après | 90 %, avant → après | 95 %, avant → après | Vitesse à 95 %, avant → après (nœuds) |
|---|---|---|---|---|---|---|
| Stop → En avant toute | arrêté | 15,8 (12,8) → 15,8 (12,8) | 34,7 (34,4) → 34,7 (34,4) | 1398,5 (1078,8) → 1398,4 (755,2) | 2008,3 (1368,6) → 2008,3 (952,8) | 13,07 → 13,07 |
| Demi → En avant toute | 10,83 nœuds | 748,7 → 512,4 | 970,6 → 663,7 | 1691,5 (1431,4) → 1432,0 (1328,2) | 2166,4 (1516,7) → 1906,9 (1669,7) | 14,61 → 14,61 |
| En avant toute → Demi | 15,35 nœuds | 21,6 → 749,7 | 27,2 → 825,4 | 38,6 → 982,5 | 40,8 (40,5) → 1003,7 (1003,3) | 15,21 → 13,79 |

| Depuis En avant toute (15,35 nœuds) | Combustible coupé | Marche arrière | Régime à 60 s | Régime à 300 s | Arrêt (u ≤ 0) | Distance jusqu'à l'arrêt | Vitesse à 600 s |
|---|---|---|---|---|---|---|---|
| → Stop, avant et après (identiques) | 0,0 s | — | 33,4 tr/min | 28,0 tr/min | non atteint en 1800 s | 9148 m en 1800 s | 10,80 nœuds |
| → En arrière toute, avant et après (identiques) | 0,0 s | 591,6 s | 33,4 tr/min | 28,0 tr/min | 1202,9 s | 5679 m | 10,77 nœuds |

**Lecture :**
- **Stop → En avant toute :** la consigne arrive plus tôt (953 s au lieu de 1369 s), parce que Full sea 1 est plus raide que l'ancienne pente unique. L'arbre, lui, arrive à 95 % à 2008 s comme avant : il est retenu par le limiteur de couple tant que le navire est lent.
- **Demi → En avant toute :** l'arbre arrive à 95 % à 1907 s au lieu de 2166 s.
- **En avant toute → Demi :** 1004 s au lieu de 41 s. La consigne descend à l'envers du programme : 92 % en 8 min, puis 70 % en 7,5 min, puis Demi en quelques secondes à la pente de Full. Le navire garde son erre plus longtemps (13,79 nœuds à 95 % de la baisse).
- **En avant toute → Stop et arrêt d'urgence (En avant toute → En arrière toute) : rien ne change, au chiffre près.**
  - L'ordre Stop, comme un ordre de sens opposé, coupe le combustible aussitôt (phase « arrêt »). Hors marche, la consigne suit le régime réel ; la baisse programmée ne joue qu'en marche, sous un ordre plus bas dans le même sens.
  - **La baisse programmée ne retarde donc pas un arrêt d'urgence.** Je n'ai rien eu à garder à part pour Stop et l'arrière.
  - La marche arrière de l'arrêt d'urgence ne vient qu'à 592 s, avant comme après. C'est l'attente de l'air de freinage, qui n'est admis que quand le moulinet est passé sous 30 % du régime nominal (23,4 tr/min). La séquence MAN et cette valeur n'ont pas changé.

### 9.6 Questions restantes (pour les « Questions ouvertes » de `docs/10_physique.md`)
1. **Réduire vite depuis la mer, par Stop puis Demi.**
   - Constat : Stop coupe le combustible. L'arbre tombe au moulinet (33 tr/min à 60 s). Un ordre Demi redonne le combustible aussitôt (manœuvre regrettée : l'arbre tourne au-delà du niveau combustible), avec 7 s de stabilisation, puis la consigne repart du régime réel par les plages de manœuvre.
   - Mesure : depuis la route établie à En avant toute, Stop tenu 30 s puis Demi. Le régime est à 34,5 tr/min à l'ordre Demi ; il atteint 52 tr/min vers 60 s après cet ordre, soit 90 s après le Stop. Le navire file encore 14,6 nœuds.
   - Conséquence : par Stop puis Demi, on passe d'En avant toute à Demi en 1,5 min, au lieu des 17 min de la baisse programmée.
   - Défaut : ainsi. C'est le comportement de la séquence MAN modélisée, et la note ne dit rien d'une baisse imposée après un Stop.
   - À trancher par ETDEL : est-ce ce que fait le système de commande à distance réel ?
2. **Arrière au-dessus de 70 %** (En arrière toute à 90 % du MCR) : pente de Full prolongée dans les deux sens, faute de source. Défaut inchangé.
3. **Le RT-flex50DF** donne 12 et 24 min au lieu de 15 et 32. ETDEL a retenu le 58T-E pour les sept navires, dont les machines estimées sont des MAN. Les temps de MAN ne sont pas vérifiés.

### 9.7 Ce qui reste non vérifié
- Ni le banc d'essais ni la suite complète n'ont été lancés ; ni le serveur réel ni le conning.
- **Ce que le banc pourrait voir changer** par rapport à a6f9acf :
  - les essais qui montent au-delà de 70 % en avant, ou qui réduisent depuis En avant toute sans Stop, par exemple une vitesse établie atteinte en partant d'un cran plus haut ;
  - les empreintes de la machine du jeu.
  - Les arrêts (E4-5) et les inversions (E4-8) ne bougent pas, d'après la partie 5.
- Les parties 1 à 4 du relevé n'ont pas été refaites. Elles ne changent que pour En avant toute (consigne à 95 % plus tôt) et pour En avant toute → Demi (baisse programmée).

## Références
### Documents utilisés
- Winterthur Gas & Diesel Ltd. *Marine Installation Manual RT-flex58T-E*, édition 2020-06, § 5.4.2, tableau 5-2, figure 5-5 ; *Marine Installation Manual RT-flex50DF*, édition 2020-07, § 5.4.2 (par la note `docs/recherches/rtflex_manoeuvre.md`).
- MAN Diesel & Turbo (2014). *S80MC-C8.2-TII Project Guide*, § 16.01, fig. 16.01.08a (durée du programme de charge de la fiche).
- `.claude/taches/deux_temps_constructeur.md` (tâche) ; `.claude/taches/journal/deux_temps_releve.md` (relevé de l'étape 1, chiffres « avant »).
- `docs/00_cadre.md` § 4.5 et § 4.8 ; `docs/90_organisation.md` ; `docs/10_physique.md` § 5.4 et « À faire » 0.30.0.
- Chantier `deux_temps` : `pytheas/serveur/physique/machine.py`, `pytheas/outils/estimer_navire.py`, `pytheas/banc_essais/fiches.py`, `essais_j4.py`, `arriere.py` (lecture), `navires/<id>/navire.toml` des sept deux-temps, `tests/propulsion/test_machine.py`, `tests/releve_deux_temps.py`.

### Documents utiles
- Winterthur Gas & Diesel Ltd. *Operation Manual RT-flex50DF*. https://www.wingd.com/en/documents/rt-flex50df/engine-operation/operation-manual-(om)
- `.claude/taches/journal/machine_0_26_0.md` (limiteur de couple, lancements alternés).
- Mizythras P., Boulougouris E., Theotokatos G. (2017). *Numerical study of propulsion system performance during ship acceleration.* Ocean Engineering.
