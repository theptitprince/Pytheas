<!-- ETDEL © 2026 — note de construction 0.13.1 : lignes d'arbres de l'E-Flexer, pas symétrique et crabe en lignes opposées -->
# E-Flexer : pas symétrique en mode manœuvre et crabe en lignes opposées (0.13.1)

Correction demandée par ETDEL après J6a (28/10/2026), `docs/travaux_en_attente.md`. Navire : `ferry_cote_d_opale`
(navire estimé, `docs/recherches/ferry_cote_d_opale_estime.md`). Propulseurs d'étrave : **inchangés** (« oublie les
propulseurs, c'est bon comme ça »).

## 1. Observation d'ETDEL (prime sur toute autre source)

- En 0.13.0, pour craber en lignes opposées, il fallait une ligne En arrière toute et seulement 12 à 15 % en avant sur
  l'autre pour ne pas partir en avant : « ça rend la manœuvre quasi impossible ».
- « En mode manœuvre, mettre 20% en avant fait avancer. Mais si sur l'autre ligne d'arbre on met 20% en arrière, on
  avance pas, juste on fait "craber" ».
- « en vrai, le pas va de 0 a 100 en manoeuvre » ; rapport avant/arrière « quasi 1:1 » en manœuvre.

## 2. Diagnostic sur la 0.13.0 (banc, mêmes conditions qu'au § 4)

Trois causes, cumulées, de la faiblesse de la poussée arrière :

1. **Pas arrière borné à −62 %** (`pas_arriere_levier = -0.62`, ESTIME de J4) : levier −20 % → pas −12,4 %.
2. **Pénalités du pas inversé** (valeurs par défaut de `helices.py`, J4 § 2.8) : α_T = 0,74, α_Q = 0,92, pas effectif
   0,93 : au point fixe, à pas égal, poussée arrière ≈ 0,70 × l'avant (contrôle des coefficients K_T, K_Q à J = 0).
3. **Limiteur de charge en arrière** : borne de 70 % de la puissance admise (MAN 48/60CR, ESTIME de J4). L'enveloppe du
   programme de charge suit la charge réelle plus une marge de 10 % ; une ligne en arrière bornée à 70 % de cette
   enveloppe ne la fait jamais monter au-delà de 60 % : l'arrière reste plafonné à 0,7 × 0,6 = **42 %** de la puissance
   (relevé : point fixe à −20 %, pas réel limité à −0,11, 5,3 MW).

Le pas symétrique seul (levier −x → pas −x, loi linéaire de J4) ne suffit pas : +20/−20 donne encore **2,3 nœuds**
d'erre en avant au bout de 15 min. De plus, la loi linéaire du pas inversé (interpolation de K entre le pas nul et le
pas arrière maximal) devient fausse quand le pas arrière maximal passe de −0,62 à −1 : la corde surestime le couple
aux pas intermédiaires (K_Q convexe en pas ; à −50 % : K_Q 0,040 contre 0,024 en avant), ce qui fait intervenir le
limiteur bien plus tôt en arrière qu'en avant.

## 3. Méthode retenue

### 3.1 Pas symétrique (observation ETDEL)
`[machine.dynamique] pas_arriere_levier = -1.0` et `[[helices]] pas_arriere_max = -1.0` : en mode manœuvre, levier
−x → pas −x·P_D_max. Le mode combiné garde sa table (`combinateur_pas`, −0,62 en arrière toute).

### 3.2 Loi du pas inversé par symétrie (nouvelle clé `loi_pas_arriere`, par hélice)
Le principe de symétrie déjà posé par la note J4 (§ 2.8, point 1 : changer le signe du pas et de la vitesse d'avance
change le signe de la poussée sans changer le couple) est appliqué **à chaque pas inversé** et non plus seulement au
pas arrière maximal :

```
K_T(J, p) = K_T(J, 0) + α_T·[−K_T,av(−J, r·|p|·P_D_max) − K_T(J, 0)]
K_Q(J, p) = K_Q(J, 0) + α_Q·[ K_Q,av(−J, r·|p|·P_D_max) − K_Q(J, 0)]        p_AR ≤ p < 0
```

K_av : courbes du pas avant déjà codées (série B, 4e quadrant de la B4-70, linéaires sous P/D 0,6) ; r :
`rapport_pas_effectif`. Continue en p = 0 pour tout J ; exacte (K_T(J, −p) = −K_T,av(−J, p)) avec α_T = α_Q = r = 1.
Le limiteur de charge en arrière cherche le pas par dichotomie, comme en avant. La loi linéaire de J4 reste le défaut :
les navires sans la clé (aucun autre navire de la bibliothèque n'a d'hélice à pas variable) sont identiques au bit
près.

### 3.3 Valeurs de l'E-Flexer (ESTIME, calées sur l'observation d'ETDEL)
| Clé de `[[helices]]` | 0.13.0 | 0.13.1 | Statut |
|---|---|---|---|
| `pas_arriere_max` | −0,62 | −1,0 | observation ETDEL |
| `loi_pas_arriere` | (linéaire) | `"symetrie"` | ESTIME (méthode § 3.2) |
| `alpha_T_arriere` | (0,74) | 1,0 | ESTIME, calé sur l'observation |
| `alpha_Q_arriere` | (0,92) | 1,0 | ESTIME, calé sur l'observation |
| `rapport_pas_effectif` | (0,93) | 1,0 | ESTIME, calé sur l'observation |
| `fraction_puissance_arriere` | (0,70) | 1,0 | ESTIME : régulation de charge identique dans les deux sens en mode manœuvre (Berg, W46F, note J4 § 5.1) |

Choix : la **symétrie complète** (une hypothèse simple plutôt qu'un réglage fin). Ordre de grandeur de ce qu'exige le
critère : autour de u = 0, la poussée de la ligne avant baisse et celle de la ligne arrière monte avec J
(d(ΔK_T)/dJ ≈ −0,5 à ±20 %) ; pour |u| < 0,3 nœud (J ≈ 0,01), l'écart de K_T au point fixe doit rester sous 0,005
environ, soit α_T ≥ 0,95 avec un pas effectif de 1 (≥ 1,02 avec 0,93). Contrôle au banc des variantes (+20/−20, erre
à 15 min) : loi symétrique avec les pénalités de J4, 1,46 nœud ; symétrie complète mais borne de 70 % gardée : 0,03
nœud à ±20 %, mais 4,9 et 10,1 nœuds à ±50 et ±100 % (plafond de 42 % de la puissance en arrière, § 2).

**Écart à la littérature, écrit franchement** : au point fixe, la poussée arrière d'une hélice à pas variable vaut
d'ordinaire 60 à 75 % de l'avant à pas égal (B4-70 à P/D 0,8 : 0,74 ; Yabuki 1999 ; profil cambré travaillant à
l'envers). Le critère d'ETDEL exige au moins 95 % : l'E-Flexer de Pytheas prend 100 % (question 58).

## 4. Banc de crabe (avant / après)

Navire stoppé (pas nul établi 300 s), eau profonde, sans vent ni courant, mode manœuvre, barre 0, propulseurs à 0,
leviers donnés à t = 0. Mesures à 3 et 10 min (u : longitudinale, v : transversale, nœuds ; r : °/min, > 0 sur
tribord ; T : poussée par ligne bâbord/tribord, kN ; PF : poussées au point fixe, vitesses imposées nulles, 90 s).
Résultats en miroir exact pour les ordres inversés (bâbord en arrière) : seuls les signes de v et r changent.

| Leviers bâbord/tribord | Version | PF (kN) | u 3 min | u 10 min | v 10 min | r 10 min | T 10 min (kN) |
|---|---|---|---|---|---|---|---|
| +20 / −20 | 0.13.0 | +361 / −158 | +1,77 | **+2,52** | −0,19 | +5,9 | +256 / −225 |
| +20 / −20 | 0.13.1 | +361 / −361 | −0,00 | **+0,03** | +0,05 | +12,6 | +359 / −361 |
| +50 / −50 | 0.13.0 | +903 / −298 | +4,67 | **+5,89** | −0,44 | +10,7 | +637 / −502 |
| +50 / −50 | 0.13.1 | +903 / −903 | −0,04 | **−0,03** | +0,02 | +23,2 | +902 / −900 |
| +100 / −100 | 0.13.0 | +977 / −298 | +5,96 | **+10,80** | −0,53 | +12,0 | +1004 / −606 |
| +100 / −100 | 0.13.1 | +977 / −978 | −0,07 | **−0,13** | +0,01 | +27,9 | +1247 / −1242 |
| +20 / 0 | 0.13.0 et 0.13.1 | +361 / 0 | +2,99 | **+4,00** | −0,09 | +2,8 | +198 / −146 |

À ±100 %, les poussées au point fixe sont bornées par le programme de charge (enveloppe à 60 % de la puissance après
90 s, puis 60 → 100 % en 7,5 min) ; elles sont égales dans les deux sens.

**Critère (ESTIME du banc, `references.E4_13_U_MAX_NOEUDS`)** : |u| < 0,3 nœud de 3 à 10 min après l'ordre, à ±20,
±50 et ±100 %, dans les deux sens ; une ligne seule à +20 % : u > 1 nœud à 10 min. 0,3 nœud = 0,15 m/s, soit 28 m en
3 min (0,13 L) : moins du dixième de l'erre d'une ligne seule à +20 % (4 nœuds), trois fois la résolution d'un loch
Doppler en manœuvre (0,1 nœud). 0.13.0 : non conforme (2,5 à 10,8 nœuds) ; 0.13.1 : conforme (au plus 0,13 nœud).
Essai E4-13 du banc (`essais_j4.essai_E4_13`, rapport complet, groupe `crabe`) et de la validation
(`tests/validation/test_j4.py`, `test_E4_13_*`) ; la fiche de l'E-Flexer donne le crabe à ±20 et ±100 %.

## 5. Vitesses établies, deux lignes au même levier (mode manœuvre, depuis l'arrêt, 40 min)

| Levier | 0.13.0 | 0.13.1 |
|---|---|---|
| +100 % | +23,06 nœuds | +23,06 nœuds |
| +50 % | +13,98 | +13,98 |
| +20 % | +7,06 | +7,06 |
| −20 % | −3,34 | −6,33 |
| −50 % | −7,37 | −12,64 |
| −100 % | −13,32 | **−21,53** |

La marche avant est inchangée au bit près (loi du pas avant intacte). En arrière, la vitesse établie approche celle de
l'avant : c'est la conséquence directe d'une hélice symétrique à pleine puissance et d'une coque dont la résistance en
marche arrière n'est pas plus forte qu'en avant dans ce modèle. Sur un navire réel, la vitesse En arrière toute est
d'ordinaire nettement plus faible (charge ou pas bornés en arrière à vitesse, résistance de la carène en arrière) :
question 58 (a), sans retouche en attendant la réponse d'ETDEL.

## 6. Autres effets

- **Arrêt d'urgence E4-7** (levier −100 % depuis 22,4 nœuds) : pas arrière maximal −1,0 au lieu de −0,62 et sans
  borne de 70 % : course 636 m (3,1 L) en 1 min 50 s, contre 850 m (4,2 L) en 2 min 51 s en 0.13.0 (critère OMI
  ≤ 15 L tenu dans les deux cas).
- **E4-10, En avant toute → En arrière toute à 24 nœuds** : le régime de ligne tombe à 89,3 % du nominal vers 20 s
  (91,7 % avec la borne de 70 % gardée, 89,9 % avec une borne de 90 %) : la charge arrière admise à pleine vitesse
  monte plus vite que le régulateur de régime (PI, ESTIME) ne réagit. Cible UR M3 (écart ≤ 10 %) manquée de 0,7 point :
  écart consigné (xfail strict `test_E4_10_regime_tenu_en_arriere_toute_a_24_noeuds`), sans retouche du régulateur.
- **Mode combiné** : table inchangée, mais la borne de 70 % de la puissance en arrière ne s'applique plus (la clé est
  par hélice) : question 58 (b).
- **Effort latéral en pas inversé** : Y* et N* restent donnés au pas arrière maximal, désormais −1,0 ; à −62 % il vaut
  0,38 fois celui de la 0.13.0.
- **Postes** : `pas_min` publié passe à −1,0 (trame d'exemple `navires_pas_variable` régénérée) ; Phileas lit cette
  valeur, aucun changement de code.

## 7. Ce qui reste ESTIME
Loi symétrique et valeurs α_T, α_Q, pas effectif, borne de charge en arrière (calées sur l'observation d'ETDEL, au-dessus
de la littérature) ; vitesse en marche arrière qui en découle ; critère chiffré 0,3 nœud. Question 58.

## Références

### Documents utilisés
- Observation ETDEL du 28/10/2026 (mode manœuvre de l'E-Flexer : pas de 0 à 100 % dans les deux sens, crabe à
  +20/−20 %, rapport avant/arrière quasi 1:1).
- Note de construction J4 (`docs/recherches/j4_arriere_basse_vitesse.md`) : § 2.8 (pas inversé, symétrie), § 4.4
  (machine de l'E-Flexer), § 5 (modes, pas inversé, régulation de charge), § 6.3.
- Fiche de construction de l'E-Flexer estimé (`docs/recherches/ferry_cote_d_opale_estime.md`).
- Yabuki H., Sasaki N., Yoshimura Y. (1999). Stopping ability of a ship with single CPP and single rudder. J. Japan
  Inst. Navigation 101, p. 95-102 (pas effectif en pas inversé).
- Smogeli Ø.N. (2006). *Control of Marine Propellers: from Normal to Extreme Conditions*. Thèse, NTNU (quatre
  quadrants, couple à pas nul).
- Roddy R.F., Hess D.E., Faller W. (2006), coefficients de la B4-70 à P/D 0,8 lus dans Mournianakis K. (2015), thèse
  NTUA, tableau 7.5 (rapports arrière/avant au point fixe 0,74 et 0,92).
- Berg Propulsion, *ERC 3000, Operation & Service Manual* ; Wärtsilä (2020), *Wärtsilä 46F Product Guide*, § 2.2
  (régulation de charge des hélices à pas variable).
- Cahier des charges de Pytheas (ETDEL, 2026) : § 5.4 (hélices et machine), § 5.13 (banc d'essais).

### Documents utiles
- Carlton J. (2018). *Marine Propellers and Propulsion*, 4e éd. Butterworth-Heinemann (hélices à pas variable hors du
  point de projet, poussée en arrière).
- Hawdon L., Carlton J.S., Leathard F.I. (1976). The analysis of controllable pitch propeller characteristics at
  off-design conditions. Trans. I. Mar. E. 88.
- Koike H., Noborio Y., Maki A. (2024). Simplified model of CPP and its estimation considering unbalanced hydrodynamic
  force during low-speed maneuvering. Conf. Proc. JASNAOE 39, p. 263-267.
