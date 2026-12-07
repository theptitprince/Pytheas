<!-- ETDEL © 2026 — journal : limiteur de charge qui rabat le pas à 0 à grand J (défaut 5-a de la recette A1) -->
# Limiteur de charge à grand J — compte rendu (agent propulsion)

Chantier `chantiers\limiteur_pas`, branche `chantier/limiteur_pas`, commit **0ea5270** (parent 902e31c).

## Cause établie (isolement)
Espion sur `pas_limite_charge` pendant le rejeu de `a1\enreg\sessions\2026-11-28_124228_p5_essai` jusqu'au pas 28 000
(script `scratchpad\limiteur\isoler.py`). Cause supposée confirmée :
- K_Q au pas nul = 0,009662 (constante `K_Q_pas_nul` de `CourbesCPP`, indépendante de J) ; sous P/D 0,6, K_Q est
  linéaire du pas nul à la série B, qui à grand J est négative (≈ −0,005 à pas 0,5), puis croît.
- Relevé à 443,42 s : J 0,8609, 127,8 tr/min, P admise 690 kW, K_Q,max 0,005246 ; K_Q(0,7104) ≈ 0,0053 > K_Q,max
  de peu, K_Q(0) > K_Q,max → 0 rendu, alors que les pas ≈ [0,31 ; 0,7097] sont admis.
- 4 948 appels rendent 0 avec un pas visé > 0, sur 800 pas, de 443 à 464 s (baisse) et de 536 à 543 s (Stop).
- Stop, 536,8 s : J 0,6944, K_Q,max 0,00765, pas réel 0,161 ; K_Q décroît sur [0 ; 0,161], aucun pas admis → 0.
- Le servomoteur suit aussi min(ordre, pas_limite) : le pas réel tiré vers le bas (19 % des pas de la recette) vient
  au moins en partie de ce 0.

**Avant ou après le palier** : même rejeu sur 67f8303^ (copie détachée, retirée depuis) : 290 520 appels du
limiteur au 1er quadrant, K_Q,max jamais sous 0,01354 (> K_Q(0) = 0,009662) ; **aucun** appel avec K_Q(0) > K_Q,max. Défaut latent depuis la 0.6.0
(hypothèse « intervalle issu de 0 »), rendu atteignable par 67f8303 : sans demande du levier, l'enveloppe revient à
la charge réelle sans marge, K_Q,max ≈ K_Q au pas réel, sous K_Q(0).

## Correction (`machine.pas_limite_charge`, docstring de `helices.py` à jour)
Branches « pas visé admis » et « pas nul admis » inchangées (mêmes opérations : bit près). Pas nul qui surcharge :
grille fixe de 64 points de `haut` vers 0, premier pas admis, dichotomie de 52 itérations au-dessus. Aucun pas
admis : pas de moindre couple de la grille (`haut` à égalité, 0 compris). Raison : le limiteur ne peut décharger que
là où réduire le pas réduit K_Q ; là où K_Q croît quand le pas baisse, réduire chargerait davantage ; le reste de
la surcharge revient au limiteur de couple du régulateur de régime (§ 5.4). K_Q croissant avec le pas : 0 comme
avant. Appelants vérifiés : `helices.py` l. 879 (1er quadrant), 918 (quatre quadrants, avant) et 929 (arrière,
loi « symetrie ») ; même forme de courbe ou décroissante, sans cas nouveau.

Après correction, même rejeu : 0 appel rendant 0 ; pas visé > 0,5 : pas limite ≥ 0,7059 (écart ≤ 0,0045) ;
Stop : pas limite = pas réel sur les 7 386 appels. Rejeu divergent dès 444 s, attendu.

## Tests
- Neuf : `chantiers\limiteur_pas\tests\propulsion\test_limiteur_pas.py` (5 tests : cas relevé 443,42 s, Stop
  536,8 s, K_Q croissant → 0, cas courants), à recopier dans `Pytheas\tests\propulsion\` à la fusion.
- Passés (ciblés) : `test_limiteur_pas`, `test_helices_pas_variable`, `test_machine`, `test_charge_mak`,
  `test_drapeau_reembrayage`, `test_enveloppe_depart` : 159 réussis.
- Ni suite complète ni banc. Empreintes du banc non contrôlées : peuvent changer les essais E-Flexer en mode combiné
  qui passent à grand J sous une enveloppe proche de la charge (quatre-temps, baisse d'allure, Stop, E4-10).

## Reste (hors de cette correction)
- Le limiteur rogne encore le pas de ≤ 0,0045 à 443–464 s : enveloppe du palier sans marge sans demande du levier
  (K_Q,max ≈ K_Q au pas réel). À trancher côté palier (`machine.py`, programme de charge).
- `limite_charge` publié faux au Stop quand aucun pas n'est admis (pas limite = pas visé), alors que la puissance
  dépasse la puissance admise.
- K_Q au pas nul constant en J (`K_Q_pas_nul`, ESTIME) : non examiné.
- Décision à porter dans `docs/10_physique.md` § 5.4 par l'agent principal : repli « pas de moindre couple ».
