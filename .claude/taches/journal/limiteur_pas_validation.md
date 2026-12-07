<!-- ETDEL © 2026 — journal : validation indépendante du limiteur de charge (chantier/limiteur_pas 0ea5270) -->
# Validation du limiteur de charge à grand J — compte rendu (agent validation)

Avant = `Pytheas` main 0472028 ; après = `chantiers\limiteur_pas` (902e31c + 0ea5270). `-m` depuis la racine de chaque
copie, `pytheas.__file__` vérifié. Sorties : `scratchpad\valid_lim\` (`avant\`, `apres\`, `*.log`, `emp_*.json`,
`p5_*.csv`, scripts `empreintes_j1.py`, `compare_p5.py`, `descente_p5.py`). Aucun fichier suivi modifié.

## 1. Essais E4 des navires à pas variable
Navires à `pas_variable_dynamique` (fiches) : E-Flexer, Barfleur, Côte d'Opale, Pride of Kent, Coraggio.
Commande : `--essais machine modes arret marche_arriere non_regression --rapport` (E-Flexer : E4-7, E4-11, E4-10 ×2,
E4-18 ; estimés : E4-15, E4-16, E4-18 ; E4-2 ne vise pas ces navires).

| Navire | Mesures | Conformes avant / après | Non conformes avant / après | Valeurs |
|---|---|---|---|---|
| ferry_eflexer | 61 | 34 / 34 | 0 / 0 | identiques |
| ferry_barfleur | 25 | 10 / 10 | 0 / 0 | identiques |
| ferry_cote_d_opale | 25 | 10 / 10 | 0 / 0 | identiques |
| ferry_pride_of_kent | 25 | 10 / 10 | 0 / 0 | identiques |
| roulier_coraggio | 25 | 10 / 10 | 0 / 0 | identiques |

`diff` des deux rapports : seules les durées de calcul diffèrent ; les 161 valeurs, tolérances et verdicts sont les
mêmes. Critères sensibles (après = avant) : E4-18 descente au Stop 24,0 s (24,0 s ± 10 %) ; ordre au Stop → 50 %
52,3 / 54,3 / 52,3 / 54,9 / 53,2 s (50 s ± 10 %) ; urgence 12,6 / 7,0 / 12,6 / 7,2 / 11,7 s ; recul du pas
0,0011 à 0,0020 (≤ 0,01) ; E4-10 décharge 30,4 s (≥ 30 s), vitesse du pas 0,0800 P/D/s.
Aucun changement de verdict.

Empreintes au bit près (`empreintes.empreinte_condensee`) des campagnes J1 giration, zig-zag, lignes, vitesse des cinq
navires : **identiques** avant / après. Les essais E4 n'ont pas d'empreinte stockée pour ces navires ; égalité jugée sur
les valeurs du rapport (arrondies).

Conséquence : le banc n'atteint pas la branche corrigée (pas nul qui surcharge). Le défaut 5-a ne s'y voyait pas avant,
la correction ne s'y voit pas après : le banc ne garde pas ce cas.

## 2. Rejeu p5 (`a1\...\2026-11-28_124228_p5_essai`, `--chaque-pas`)
Avant : IDENTIQUE au bit près à la trace de la recette. Après : divergent dès 444 s, attendu.

| Grandeur | Avant | Après |
|---|---|---|
| palier 409–520 s (cible du combinateur 0,7104) : pas de l'actionneur en descente | 1 287 / 5 549 | 892 / 5 549 |
| pas minimal de l'actionneur après 443 s | 0,6935 | 0,7060 |
| Stop 537–538 s : régime de ligne | chute 2,0122 → 2,0080 tr/s | 2,0122 → 2,0124 |
| Stop 538 s : charge_0 | 0,134 (à-coup) | 0,118 (continue) |
| vitesse à 600 s | 4,592 m/s | 4,642 m/s |

Au Stop, l'actionneur suit l'ordre 0 à la même vitesse dans les deux cas (0,1210 / 0,1208 à 538 s) ; l'à-coup de
régime et de charge d'avant (pas effectif passé à 0 d'un coup) disparaît.

## 3. Jugement physique
- « Aucun pas admis : pas de moindre couple » : **cohérent**. Le limiteur ne fait que rogner le pas ; là où K_Q croît
  quand le pas baisse, réduire chargerait davantage. Le reste de la surcharge porte sur le programme de charge, pas sur
  la machine : `puissance_max` = min(programme, 2π·n·Q_disponible), et le régulateur PI borné par le limiteur de couple
  (§ 5.4) tient ou laisse tomber le régime. Au p5 (Stop), la charge au pas nul (0,142) dépasse l'enveloppe (0,065 à
  0,085) mais reste loin du couple disponible : régime tenu à 2,0154 tr/s, sans à-coup. Un programme de charge
  n'empêche pas le freinage de l'eau au pas nul sur un vrai quatre-temps : rien d'anormal.
- L'ancien retour à 0 était le contraire du physique : pas effectif sauté à 0 d'un pas de calcul, alors qu'un pas réel
  ne bouge qu'à la vitesse du servomoteur, et K_Q(0) > K_Q au pas réel : plus de charge au lieu de moins.
- `limite_charge` faux au Stop quand aucun pas n'est admis : **pas un défaut de la correction**. Sa définition
  (« vrai quand le pas effectif ou l'ordre sont rognés ») est respectée : rien n'est rogné. Ce n'est pas un témoin de
  surcharge ; aucun poste ne l'affiche (aucun `limite_charge` dans Phileas). Le banc le lit (E4-10, E4-18 urgence) :
  valeurs inchangées.

## Verdict
Correction **acceptée** : aucun verdict ni empreinte J1 changés sur les cinq navires à pas variable ; le cas 5-a
rejoué perd le rabattement à 0 et l'à-coup au Stop ; repli physiquement défendable et conforme au § 5.4.

## Réserves
- Le banc ne couvre pas le cas corrigé (palier sans demande du levier, grand J, pas nul qui surcharge) : manque un
  essai E4 « baisse d'allure puis Stop en mode combiné, navire libre » qui l'atteigne (à décider par l'agent principal).
- Reste un rognage du pas de ≤ 0,0045 sur le palier (892 pas de descente de l'actionneur) : enveloppe sans marge, hors
  de cette correction (rapport de `propulsion`).
- Pas effectif = min(pas réel, pas_limite) reste instantané : si le moindre couple est intérieur à [0, haut], le pas
  effectif y saute d'un pas de calcul (non observé au p5 ; non cherché ailleurs).
- La forme de K_Q à grand J (K_Q_pas_nul constant en J, ESTIME, relié linéairement à la série B négative vers P/D 0,6)
  est ce qui crée l'intervalle admis qui ne part pas de 0 ; non jugé ici.
- Grille de 64 points : un intervalle admis plus étroit que haut/64 échappe (raccourci noté dans le code).

## Références
**Documents utilisés** : `.claude\taches\limiteur_pas_validation.md` ; `docs\10_physique.md` § 5.4, § 5.13 ;
journaux `recette_a1.md` (défaut 5-a), `limiteur_pas.md` ; `git show 0ea5270` ; code lu : `banc_essais\essais_j4.py`,
`quatre_temps.py`, `empreintes.py`, `serveur\physique\helices.py` (l. 860–950), `machine.py` (l. 160–210, 1027–1110).

**Documents utiles** : Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 ; Hawdon, Carlton et
Leathard 1976 (couple au pas nul en route).
