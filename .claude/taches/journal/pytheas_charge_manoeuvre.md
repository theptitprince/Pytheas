<!-- ETDEL © 2026 — rapport : Pytheas, prise de charge en mode manœuvre et urgence du mode combiné (agent propulsion) -->
# Prise de charge en mode manœuvre, urgence sur levier glissé : rapport

Chantier `charge_manoeuvre` (branche `chantier/charge_manoeuvre`, base 8f1ef1f), aucun commit. Aucun serveur lancé,
rien sur le port 47300.

## Fichiers
- `chantiers/charge_manoeuvre/pytheas/serveur/physique/machine.py` (machine `pas_variable_dynamique`).
- `chantiers/charge_manoeuvre/navires/ferry_eflexer/navire.toml` : commentaires seulement (aucune valeur changée).
- `Pytheas/tests/propulsion/test_machine.py` : 3 tests ajoutés (les tests vivent hors du chantier : ils échouent sur
  le code de `main` jusqu'à la fusion).

## Choix
1. **Mode manœuvre : aucune pente** (ni programme de charge ni pente d'urgence) ; seule la régulation de charge
   (pas rogné, couple disponible) borne la puissance. Raisons : la note J4 § 5.1 (ERSIM, van Beek 2004) dit que la
   poussée monte plus vite en manœuvre, le moteur étant déjà à son régime ; la décision du 11/11 (vitesse hydraulique
   seule) serait encore annulée par la pente d'urgence : 10 → 100 % en 60 s, soit environ 45 s depuis le pas nul
   (charge 25 %) contre 14 s de course du pas ; la pente d'urgence du MAN 48/60CR est la dérogation d'urgence du programme
   de charge, rien n'en fait une loi du régime constant ; la cible de réglage du régulateur (UR M3 : 50 % de charge d'un coup,
   retour au régime en 5 s, note J4 § 4.2 et critère E4-10) est tenue sans pente (E4-10 : écart de régime 2,2 %, retour en 1,8 s).
   L'enveloppe `charge_admise` reste intégrée en manœuvre mais suit la charge réelle + marge (constante
   `TAU_SUIVI_ENVELOPPE` = 0,2 s, ESTIME, voir « Corrections après relecture ») : un passage en mode combiné repart de
   la charge du moment, sans chute de puissance. Le mode combiné garde son programme (test ajouté).
2. **Urgence du mode combiné** : levier passé de ≥ +0,5 à ≤ −0,5 en `FENETRE_URGENCE_S` = 5 s au plus (en un ordre ou
   levier glissé, ordres intermédiaires). **ESTIME** (aucune durée publiée ; W46F dit seulement « grand déplacement du
   levier ») : jetée à la main, la demi-course se fait en 1 à 2 s ; 5 s laissent une marge pour un geste en deux temps
   et restent courtes devant une réduction ordinaire, qui marque le Stop. Soit une course complète +1 → −1 en 10 s au
   plus. Constante du module (pas de clé de fiche : même réglage pour les 5 navires « bi »). État : discrets
   `t_avant` (horloge du dernier levier ≥ seuil, remplace `levier`) ; l'horloge machine tourne pendant la fenêtre
   (levier < seuil, moins de 5 s après), arrêtée sinon : `etablir_actionneurs` converge toujours. `etablir` met
   `t_avant` à 0 si le levier d'établissement est ≥ seuil (l'ordre unique suivant reste une urgence). Levée inchangée
   (levier ≥ 0). Déterministe, fonctions pures (test du contrat inchangé, passé).
3. **Commentaire de `navire.toml`** : butée à butée (+1,0 → −1,0) en 28,5 s (0,07 × P_D_max/s) ; 0,08 P/D/s inchangé.
   Commentaires du programme de charge et du seuil d'urgence mis à jour.

## Relevés avant → après (E-Flexer, mode manœuvre, 3DDL, eau profonde, calme)
Montée en allure, levier 0 → +100 % sur les deux lignes (vitesse établie 23,06 nœuds) :

| Départ | P 60 / 90 / 97 % | 90 % de la variation de vitesse | u à 60 / 120 / 300 s |
|---|---|---|---|
| Arrêt, avant | 16 / 353 / 432 s | 292 s | 7,0 / 12,9 / 20,9 nd |
| Arrêt, après | 7,5 / 11 / 16 s | 200 s | 9,3 / 16,1 / 22,6 nd |
| 10 nœuds (levier 0,33), avant | 7 / 345 / 424 s | 322 s | 14,4 / 17,5 / 21,5 nd |
| 10 nœuds, après | 4,5 / 8 / 13 s | 176 s | 16,3 / 20,1 / 22,9 nd |

Point fixe, manœuvre, 0 → +100 % (bâbord) : avant, pas 0,476 et P 60 % à 16 s, 64 % à 56 s ; après, pas 0,641 et
P 91 % à 11 s, pas 0,655 et 98 % (plafond de la régulation) dès 16 s.

Point fixe, combiné, +100 → −100 % : levier glissé en 2 s, avant pas d'urgence (pas −0,53, P 65 % à 28 s, puis pente
lente) ; après urgence reconnue (pas −0,62 et P 88 % à 28 s, comme l'ordre unique). Glissé en 8 s (demi-course 4 s) :
urgence aussi. Ordre unique : inchangé.

Banc (sorties `%TEMP%\charge_manoeuvre\{avant,apres}_{eflexer,bi}`) : 45 conformes / 0 non conforme / 30 relevés
avant et après (E-Flexer) ; 4 / 0 / 6 par navire « bi » avant et après.

| Essai | Avant | Après |
|---|---|---|
| E4-7 E-Flexer, course d'arrêt | 3,16 L | 3,09 L |
| E4-10 avant ⇄ arrière, pas ≥ 0,98 (arrière → avant) | 515 s | 431 s |
| E4-10 pas nul, vitesse du pas | 14,1 / 14,3 s ; 0,080 P/D/s | inchangés |
| E4-10 modes, écart de régime 0 → 1 ; retour à ±1 % | 0,9 % ; 0,0 s | 2,2 % ; 1,8 s (≤ 10 %, 5 s) |
| E4-10 point fixe, pas réduit par la régulation | 0,656 | 0,656 |
| E4-13 crabe ±100 %, \|u\| max | 0,13 nd | 0,14 nd (< 0,3) |
| E4-11 marche arrière, E4-9 évitage, giration J1 | — | inchangés |
| E4-15 arrêt : Barfleur, Pride of Kent, Côte d'Opale, Coraggio | 3,20 / 3,29 / 3,16 / 3,34 L | 3,12 / 3,22 / 3,09 / 3,25 L |
| E4-16 marche arrière des « bi » | — | inchangée |

Tests : `Pytheas\tests\propulsion` lancés depuis le chantier avec `PYTHONPATH` = chantier (vérifié :
`pytheas.__file__` dans le chantier) : 320 passés (317 existants + 3 nouveaux ; 322 après relecture) ; les 2 tests nouveaux du mode
manœuvre et du levier glissé échouent sur le code d'avant (vérifié). Suite complète (`Pytheas\tests`, même
lancement, 1 h 45) : 2 565 passés, 13 xfail, 7 échecs étrangers à la tâche :
- 6 de `noyau/test_protocole.py` (exemples de protocole et constantes de `Phileas/protocole.gd` en avance sur la base
  du chantier ; ils échouent aussi sur le code d'avant) ;
- `noyau/test_determinisme.py::test_independance_de_pythonhashseed` : le test lance ses processus neufs avec
  `PYTHONPATH` = `Pytheas` (code de `main`), l'empreinte du chantier diffère donc par construction (état discret
  `t_avant`, enveloppe en manœuvre). Vérifié à la main : `noyau.exercice_noyau` avec le code du chantier donne la même
  empreinte (2cc44f0c…) pour PYTHONHASHSEED 0, 1 et 20261110 et dans le processus. Le test passera après la fusion.

## Corrections après relecture
1. Comparateurs de la fenêtre d'urgence : `<` dans `maj_discrete` comme dans `derivees` (un écart figé à 5,0 exactement
   ne laisse plus la fenêtre ouverte).
2. Suivi de l'enveloppe en manœuvre : au lieu d'ajouter un second usage à `TAU_SUIVI_CONSIGNE` (1 s), constante
   propre `TAU_SUIVI_ENVELOPPE` = 0,2 s, `# ESTIME` avec sa méthode. Raison : la mesure a montré que 1 s ne tenait pas.
   La charge monte jusqu'à 15,4 %/s au point fixe (levier 0 → +100 %, vers 8,5 s), donc avec 1 s l'enveloppe passait
   0,35 % sous la charge réelle, et une bascule en mode combiné à cet instant rognait la puissance. Avec 0,2 s, le
   retard est de 3 %, sous la marge de 10 %, et τ vaut 10 pas de calcul. Sans effet sur les essais en mode manœuvre
   (l'enveloppe n'y borne rien) : banc non relancé.
3. Tests ajoutés ou modifiés dans `Pytheas\tests\propulsion\test_machine.py` :
   - (a) Expiration de la fenêtre : levier +1, puis 0,3 tenu 10 s, puis −1 → pas d'urgence ; dérivée de l'horloge nulle
     après la fenêtre.
   - (b) Bascule manœuvre → combiné en pleine montée (à 4 et 8,5 s) : puissance jamais sous sa valeur juste avant la
     bascule ; le test échoue avec τ = 1 s (vérifié), passe avec 0,2 s.
   - (c) Marge du test du programme combiné : < 0,80 au lieu de < 0,70. Mesuré : 0,63 avec le programme, contre 0,98
     sans programme et 0,98 avec la pente d'urgence (vérifié) ; la distinction reste entière.
4. Tests de propulsion depuis le chantier : 322 passés.

Noté pour ETDEL, non corrigé : en mode combiné, passer une dizaine de secondes en manœuvre puis revenir donne la pleine
charge aussitôt, puisque l'enveloppe a suivi la charge réelle. L'agent principal le met en question ouverte.

## Critères du banc qui changent
Aucun verdict ne change. À l'agent validation de juger s'il ajoute : E4-10, en mode manœuvre, puissance ≥ 97 % de
la régulation au point fixe moins de 20 s après l'ordre depuis le pas nul ; urgence du combiné sur levier glissé.
Le relevé « symétrie : pas ≥ 0,98 » passe de 515/312 s à 431/310 s (fixé par l'erre, plus par la charge).

## Ce qui revient aux autres agents
- **Agent principal, `docs/10_physique.md` § 5.4** (machines, `pas_variable_dynamique`), proposition :
  « Programme normal de pas en avant et décharge de 15 s au moins en mode combiné seulement ; vitesse hydraulique
  seule en arrière et en urgence (levier passé de ≥ +0,5 à ≤ −0,5 en 5 s au plus, en un ordre ou levier glissé,
  ESTIME). » et « Enveloppe de charge (programme, pente d'urgence) en mode combiné seulement ; en mode manœuvre, la
  régulation de charge seule (décision d'ETDEL, 15/11/2026). »
- **Agent principal ou validation, note J4** (`docs/recherches/j4_arriere_basse_vitesse.md`) : tableau des essais
  E4-10 « Avant toute → arrière toute en 23 s » et question 8 « défaut 23 s » : 28,5 s avec le pas arrière −1,0.
- **Questions ouvertes de § 5 (proposition)** : couple au pas nul, 25 % de la puissance (3 137 kW) au point fixe comme
  à 21 nœuds, alors que Hawdon 1976 parle d'un couple « faible » ; défaut : inchangé (hors de cette tâche). Il ne
  pèse plus sur la prise de charge en manœuvre, seulement en combiné (enveloppe de départ 0,35 à 0,46).
- **Phileas** : rien à changer ; l'état publié garde `urgence` et `levier` (lu de l'ordre).

## Références
### Documents utilisés
- `docs/00_cadre.md` (§ 4.5, § 4.8) ; `docs/10_physique.md` § 5.4, § 5.13 ; `docs/90_organisation.md`.
- `.claude/taches/journal/pytheas_pas_lent.md` (diagnostic).
- `docs/recherches/j4_arriere_basse_vitesse.md` § 4.2, § 4.4, § 5.1 à 5.4 ; `docs/recherches/eflexer_pas_symetrique.md`.
- Everllence/MAN, *48/60CR Project Guide*, fig. 16 ; Wärtsilä, *46F Product Guide* § 2.2 ; IACS UR M3 ; ERSIM, *CPP
  propulsion* ; van Beek T. (2004), *Technology guidelines for efficient design and operation of ship propulsors*
  (tous lus par la note J4).
- `Phileas/poste/commandes.gd` (levier continu, curseur).
### Documents utiles
- Guide de projet MaK M43C (diagramme de prise de charge lisible).
- Hawdon L., Carlton J.S., Leathard F.I. (1976), Trans. I. Mar. E. 88 (couple au pas nul).
