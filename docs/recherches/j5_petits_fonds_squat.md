<!-- ETDEL © 2026 — note de recherche du jalon J5 : corrections de petits fonds, squat, zone d'essai (document de travail) -->
# J5 — Petits fonds (h/d), squat de Barrass, chenal dragué de la zone d'essai

Note de travail, 28/10/2026 (version 0.10.0). Reste du jalon J5 (§ 15) : « corrections de petits fonds h/d et squat
(Barrass) ; zone d'essai complétée selon le § 7.5 par un chenal dragué balisé et les petits fonds ; affichage minimal
au poste 2D : sonde, hauteur sous quille et enfoncement de squat dans le panneau d'état ». Code :
`pytheas/serveur/physique/petits_fonds.py` (facteurs et squat), `coque_mmg.py` et `helices.py` (application),
`pytheas/commun/bathymetrie.py` (zone), `pytheas/banc_essais/essais_j5.py` (essais E5-1 à E5-5).

## 1. Sources lues, et ce qui n'a pas pu l'être

- **Kijima, Nakiri, Tsutsui, Matsunaga (1990)**, MARSIM & ICSM 90 ; **Ankudinov et al. (1990)**, même congrès ;
  **Amin & Hasegawa (2010)** : originaux non accessibles (pas de version ouverte trouvée). Les formules sont reprises
  de leur compilation par **Taimuri et al. (2020)**, Ocean Engineering 218, 108103, tableau 7 (accès ouvert, PDF trop
  lourd pour être relu ici), telles que transcrites dans le code ouvert `pymaneuvering` (N. Paulig, licence MIT,
  fonction `_shallow_water_hdm`, citant Taimuri et al. 2020), seule transcription lisible obtenue. **Non vérifiées
  sur les originaux : question 23.** Les deux formules de Kijima retenues (Y′_v, N′_r) et les facteurs K0, K1, K2
  d'Ankudinov sont par ailleurs ceux que reproduisent les études qui citent ces méthodes.
- **Paulig & Okhrin (2023)**, arXiv:2303.15178 (lu) : emploie ces corrections et les borne à h/T ≥ 1,2, en dessous
  desquelles le comportement devient irréaliste.
- **Barrass (2004)**, via **Serban & Panaitescu (2016)**, Scientific Bulletin of Naval Academy XIX(1):105-111 (lu,
  accès ouvert) : S_max = K·C_b·V²/100 ; K fonction du facteur de blocage S, « S = 0,10 équivaut à une rivière large
  (chenal non restreint), K = 1, diviseur 100 ; chenal restreint, S = 0,25, K = 2, diviseur 50 » ; « K = 1 si S <
  0,10 » ; domaine 1,10 ≤ h/T ≤ 1,4, 0,10 ≤ S ≤ 0,25, C_b de 0,5 à 0,85 (tableau 1) ; squat à l'avant pour C_b > 0,7,
  à l'arrière pour C_b < 0,7 ; chenal non restreint quand la largeur dépasse 8·B, section prise égale à 8·B·h. Les
  équations sont des images dans ce PDF : la loi K = 5,74·S^0,76 (forme publiée par Barrass) est vérifiée sur les deux
  points cités par le texte (5,74·0,10^0,76 = 1,00 ; 5,74·0,25^0,76 = 2,00). Même source : ICORELS,
  S_b = 2,4·∇/L²·Fn_h²/√(1 − Fn_h²) (comparaison seulement).
- **Lackenby (1963)**, dans la forme des procédures de l'ITTC pour la correction des essais de vitesse en eau peu
  profonde : ΔV/V = 0,1242·(A_M/H² − 0,05) + 1 − √tanh(g·H/V²), domaine A_M/H² ≥ 0,05. Procédure ITTC non relue ici
  (forme connue) : question 27.
- **Okuda et al. (2021)**, Conf. Proc. JASNAOE 32:479-484 (déjà lu pour le ferry d'Hiroshima, texte extrait en
  0.5.0) : essais captifs et libres du ferry d'Hiroshima en eau profonde, à h/d = 1,5 et 1,2 ; tableau 3 : jeu
  complet de coefficients à chaque profondeur (dérivées, masses ajoutées m′_y 0,134 → 0,261 → 0,408, t_P 0,043 →
  0,035 → 0,195, sillage, a_H, x′_H, γ_R…) ; § 4.2 : points de maquette à n_P = 9,9 tr/s, 0,713, 0,683 et 0,633 m/s ;
  Fig. 8 : giration 35°, A_D/L et D_T/L calculés et mesurés à h/d = 1,5 (Cal.(2) 3,10 et 4,24 ; Exp. 2,97 et 3,90) et
  A_D/L à h/d = 1,2 (Cal.(2) 4,11 ; Exp. 4,06).
- **SIMMAN 2014 et 2020, KVLCC2 en petits fonds** : conditions retrouvées (maquette au 1/75, Fn = 0,0647, h/T = 1,2,
  giration 35° sur bâbord, zig-zag 20°/5°, essais libres de Flanders Hydraulics et de MARIN ; Deng, Eloot, Van
  Hoydonck, JH 2019, lu) ; résultats seulement en figures, dispersion des essais signalée par les auteurs : **aucune
  valeur numérique lue** (question 31). Le KVLCC2 est donc comparé qualitativement (§ 5.1).
- Non trouvés en accès ouvert : Furukawa, Nakiri, Kijima (2011 et 2016, dérivées linéaires et longitudinales en
  petits fonds) ; Vantorre (2001) ; données ouvertes de Taimuri sur le KVLCC2 en petits fonds.

## 2. Méthode retenue

### 2.1 Profondeur prise en compte
h = moyenne des hauteurs d'eau aux cinq points de carène d'`EnvironnementLocal` (avant et arrière à ±Lpp/2, milieu,
flancs à ±B/2), soit 1/5 à l'avant, 3/5 au milieu, 1/5 à l'arrière : les formules sont établies à fond plat ; sur un
fond variable, la moyenne le long de la coque, plus lourde au milieu, est la plus proche d'une profondeur
« équivalente » sans prétendre à plus. h/T = h/d, d tirant d'eau statique de navire.toml. Le squat n'entre pas dans
h/T : les essais captifs sous-jacents sont faits à enfoncement libre, l'y ajouter compterait deux fois l'enfoncement.

### 2.2 Facteurs par grandeur (les trois navires joués, même méthode)

| Grandeur | Facteur (h = T/H) | Source |
|---|---|---|
| Y′_v | 1/(1 − h)^n − h, n = 0,4·C_b·B/T | Kijima & Nakiri 1990 |
| N′_r | 1/(1 − h)^m − h, m = 1,5 − 14,28·T/Lpp | Kijima & Nakiri 1990 |
| N′_v | f_nv = K0 + K1·B1/T + K2·(B1/T)² | Ankudinov et al. 1990 |
| Y′_r, X′_vr | f_yr = K0 + 2/5·K1·B1/T + 24/105·K2·(B1/T)² | Ankudinov |
| X′_rr | f_nr = K0 + 1/2·K1·B1/T + 1/3·K2·(B1/T)² | Ankudinov |
| X′_vv, X′_vvvv, Y′_vvv, N′_vvv, Y′_vvr, Y′_vrr, N′_vvr, N′_vrr | f_yv = 1,5·f_nr − 0,5 | Ankudinov |
| Y′_rrr, N′_rrr | g_nr = K0 + 8/15·K1·B1/T + 40/105·K2·(B1/T)² | Ankudinov |
| w_P | ×[1 + (−4,932 + 0,6425·C_b·L/T − 0,0165·(C_b·L/T)²)·h^1,655] | Amin & Hasegawa 2010 |
| 1 − t_P | ×[1 + (29,495 − 14,089·C_b·L/B + 1,6486·(C_b·L/B)²)·(1/250 − 7h/200 − 13h²/125)] | Amin & Hasegawa |
| R′₀ ou R′(U) | ×1/(1 − ΔV/V)², ΔV/V de Lackenby | Lackenby 1963 (ITTC), DÉDUIT |
| C_D (coque basse vitesse) | facteur de Y′_v | ESTIME (§ 2.6) |

K0 = 1 + 0,0775/F² − 0,011/F³ + 0,000068/F⁵ ; K1 = −0,0643/F + 0,0724/F² − 0,0113/F³ + 0,0000767/F⁵ ; K2 = 0,0342/F
pour B/T ≤ 4 ; F = H/T − 1 ; B1 = C_b·B·(1 + B/Lpp)².

**Écartés (CALCULÉ le 28/10/2026)** : les polynômes de Kijima pour Y′_r, N′_vvr et N′_vrr (coefficients en C_b·B/T
et (1 − C_b)·T/B) sortent de leur domaine pour les ferries : N′_vrr de l'E-Flexer change de signe (−4,9 à h/T = 2),
N′_vvr du ferry d'Hiroshima vaut −0,79 à h/T = 1,2 et 3,7 à h/T = 2, et aucun ne revient à 1 en eau profonde (0,46 à
h/T = 10). Les facteurs d'Ankudinov, réguliers et qui tendent vers 1, les remplacent (question 24). La correction
transcrite de γ_R (redressement de l'écoulement au safran) ne tend pas vers 1 en eau profonde (0,49 à h/T = 3 pour le
KVLCC2) : non appliquée.

Valeurs (h/T = 1,2 ; 1,5 ; 2 ; 3), CALCULÉ :

| Navire | f(Y′_v) | f(N′_r) | f_nv | f_yv | sillage | succion | résistance |
|---|---|---|---|---|---|---|---|
| KVLCC2 | 4,21 ; 2,03 ; 1,37 ; 1,11 | 1,95 ; 1,21 ; 0,99 ; 0,93 | 4,47 ; 2,13 ; 1,40 ; 1,14 | 3,76 ; 1,85 ; 1,26 ; 1,08 | 1,38 ; 1,26 ; 1,16 ; 1,08 | 1,05 ; 1,04 ; 1,02 ; 1,01 | 1,71 ; 1,38 ; 1,18 ; 1,07 (7 nœuds) |
| Ferry d'Hiroshima | 3,48 ; 1,78 ; 1,26 ; 1,06 | 3,42 ; 1,76 ; 1,25 ; 1,05 | 4,05 ; 1,98 ; 1,33 ; 1,11 | 3,52 ; 1,77 ; 1,23 ; 1,06 | 1,17 ; 1,12 ; 1,07 ; 1,04 | 0,82 ; 0,88 ; 0,93 ; 0,96 | 2,13 ; 1,56 ; 1,26 ; 1,10 (8 nœuds) |
| E-Flexer | 5,64 ; 2,48 ; 1,56 ; 1,19 | 5,71 ; 2,50 ; 1,57 ; 1,20 | 4,63 ; 2,19 ; 1,41 ; 1,15 | 3,86 ; 1,88 ; 1,27 ; 1,08 | 1,98 ; 1,67 ; 1,42 ; 1,21 | 1,06 ; 1,04 ; 1,02 ; 1,01 | 2,67 ; 1,73 ; 1,32 ; 1,12 (12 nœuds) |

### 2.3 Lecture de K2 pour B/T > 4 (E-Flexer, B/T = 4,34)
La transcription donne K2 = 0,137·B/(F·T) au-delà de B/T = 4, soit 16 fois la valeur de B/T ≤ 4 à la frontière ;
la lecture 0,137·(T/B)/F donne exactement 0,0342/F à B/T = 4 (continuité). Retenue (DÉDUIT), question 23.

### 2.4 Domaine (ESTIME)
- Sous h/T = 1,2 : facteurs tenus à leur valeur de 1,2 (divergence en h → 1 ; borne de Paulig 2023).
- De h/T = 3 à 4 : raccord f_eff = 1 + (f − 1)·w, w = S((4 − h/T)/1), S(x) = 3x² − 2x³ ; aucune correction au-delà
  de 4 (« eau profonde » au-delà de 3 dans la classification usuelle des profondeurs relatives). Entre 1,2 et 3, les
  formules publiées sont prises telles quelles. Sans ce raccord, la seule formule de Kijima pour Y′_r (écartée) donnait
  encore −7 % à h/T = 10.
- **Identité en eau profonde** : hauteur infinie (banc d'essais, zone sans bathymétrie) → le module ne publie rien,
  les autres modules font les opérations de la 0.9.0 au bit près ; h/T ≥ 4 → publication à poids nul, même identité
  (essais `tests/hydro/test_petits_fonds.py`, empreintes J1 et J4 inchangées).

### 2.5 Non corrigés, et limite connue
- **Masses ajoutées** : constantes dans l'intégrateur (matrice de masse établie une fois) ; Okuda 2021 les donne pour
  le ferry : m′_y ×1,95 à h/d = 1,5 et ×3,0 à 1,2. Effet surtout transitoire (zig-zag), peu sur la giration établie.
  Question 26.
- **Interactions coque-safran** (a_H, x′_H, γ_R, ε, κ) : non corrigées (Okuda 2021 les donne pour le ferry).
- **Résistance** : la perte de vitesse de Lackenby appliquée à R′ est trop forte en très petits fonds (E5-5 : maquette
  du ferry à 9,9 tr/s, 0,610 et 0,539 m/s calculés pour 0,683 et 0,633 m/s publiés ; sans la correction : 0,696 et
  0,684). **Écart consigné** (xfail strict), aucun réglage : question 27.

### 2.6 Coque basse vitesse
Les dérivées du MMG utilisées par le modèle unifié de Yoshimura (X′_vr, Y′_v, Y′_r, N′_v, N′_r) reçoivent les mêmes
facteurs ; le coefficient de traînée transversale C_D, de même origine physique que Y′_v (blocage de l'écoulement
transversal sous la quille), reçoit le facteur de Y′_v (ESTIME, faute de source pour C_D en petits fonds).

## 3. Squat (Barrass)

- S_max = K·C_b·V²/100 (m, V vitesse surface en nœuds), K = 5,74·S^0,76 borné à [1, 2] ; S = A_s/A_c = (B·T)/(8·B·h) =
  T/(8h) (chenal non restreint ; le chenal dragué de la zone d'essai, 700 m au plafond, est plus large que 8·B pour les
  trois navires) ; à l'avant pour C_b > 0,7 (KVLCC2), à l'arrière sinon (ferries).
- Au-delà du domaine (h/T > 1,4), valeur atténuée par S((3 − h/T)/1,6), nulle à h/T = 3 (ESTIME : la formule ne
  dépend de la profondeur que par K ; l'atténuation reste du même ordre que la formule d'ICORELS, qui décroît avec
  Fn_h : KVLCC2 à 10 nœuds et h/T = 2, 0,55 m atténué contre 0,49 m pour ICORELS). Question 28.
- Comparaison (E5-3, CALCULÉ) : KVLCC2 à h/T = 1,2, 5, 10, 15 nœuds : 0,21 ; 0,83 ; 1,88 m (ICORELS 0,20 ; 0,84 ;
  2,05) ; ferry d'Hiroshima à 10 nœuds : 0,57 m (ICORELS 0,73) ; E-Flexer à 10 nœuds : 0,62 m (ICORELS 0,55).
  Au-delà de Fn_h ≈ 0,7, aucune des deux formules ne vaut (écoulement transcritique) : Fn_h publié dans ctx.
- Grandeur publiée seulement (pas de pilonnement avant J13) ; hauteur sous quille = plus petite hauteur d'eau aux
  points de carène − d − squat ; négative : alerte `echouage` (pas de contact physique avant J7 : le navire continue
  sur son erre, seule l'alerte le signale).

## 4. Zone d'essai (§ 7.5)

Bathymétrie entièrement synthétique, paramétrique, dans `zone.toml` ([bathymetrie], produit par
`pytheas/outils/zone_essai.py`), cotes au zéro hydrographique, marée nulle. Valeurs de conception (ESTIME) : large
100 m (KVLCC2 h/T = 4,8 : eau profonde pour les corrections ; départ d'`essai_libre` et quart Sud-Ouest inchangés) ;
talus côtier 3 % vers toutes les terres ; seuil de la passe 18 m ; **Chenal de la Rade dragué à 30 m** (700 m au
plafond, talus 1/4, arête au droit des bouées latérales ; KVLCC2 h/T = 1,44, échoué hors du chenal) ; rade 32 m ;
petits fonds : KVLCC2 h/T = 1,2 / 1,5 / 2 (25, 31, 42 m, dans le large Nord) ; dans la rade, 7,7 m (E-Flexer 1,2),
9,6 m (1,5), 12,8 m (2,0), 5,8 m (ferry d'Hiroshima 1,2) ; plateau rocheux de la passe à 4 m ; basse de la Roche du
Sud à 6 m. Grille du fond naturel à 50 m (talus côtier calculé à 200 m : une roche plus petite, comme la Roche du Sud,
n'a qu'une cote réduite, la terre restant signalée par l'alerte « à terre »), chenal évalué analytiquement ; message
« zone » : grille de 81 × 81 cotes au pas de 300 m (41 ko), chenaux, isobathes 5, 10, 20, 30, 50 m.

## 5. Résultats (banc `essais_j5`, 0.10.0)

### 5.1 KVLCC2 (échelle réelle, Fn = 0,0647, 7,04 nœuds, 3DDL)
- **E5-1, giration 35°** (A_D/L ; D_T/L) : bâbord ∞ 3,48 ; 3,59 — h/T 2 3,23 ; 3,42 — 1,5 3,24 ; 3,78 — 1,2 4,52 ;
  7,09 ; tribord ∞ 3,42 ; 3,54 — 2 3,15 ; 3,33 — 1,5 3,14 ; 3,63 — 1,2 4,29 ; 6,54. **Diamètre tactique croissant
  quand h/T diminue (∞ → 1,5 → 1,2) : conforme** (tendance de la littérature : plus faible taux de giration, plus
  grand diamètre en petits fonds). À h/T = 2, léger resserrement (−5 %), relevé : N′_r de Kijima passe par un minimum
  (0,93 à h/T = 3, 0,99 à 2) avant de croître.
- **E5-2, zig-zag 20°/5°** (1er ; 2e dépassement) : ∞ 3,57° ; 8,78° (tribord), 4,22° ; 6,88° (bâbord) — h/T 1,5
  4,40° ; 10,94°, 5,13° ; 8,92° — 1,2 2,23° ; 2,96°, 2,36° ; 2,77°. **Premier dépassement plus petit à h/T = 1,2 :
  conforme** (stabilité de route accrue en très petits fonds) ; à 1,5, dépassements plus grands qu'en eau profonde
  (moindre stabilité aux profondeurs intermédiaires, tendance aussi rapportée), relevé.
- Régime du point d'autopropulsion à 7,04 nœuds : 33,50 tr/min en eau profonde, 37,31 à h/T = 1,2.

### 5.2 Ferry d'Hiroshima (maquette, Okuda et al. 2021), E5-5
- Vitesse à 9,9 tr/s : ∞ 0,714 m/s (0,713 publiés, conforme) ; h/d 1,5 : 0,610 (0,683) ; 1,2 : 0,539 (0,633) :
  **écart consigné** (§ 2.5, question 27).
- Giration 35° tribord : h/d 1,5 A_D/L 3,06 (Cal.(2) 3,10, Exp. 2,97), D_T/L 3,92 (Cal.(2) 4,24, Exp. 3,90) ; h/d 1,2
  A_D/L 3,93 (Cal.(2) 4,11, Exp. 4,06), D_T/L 6,02 (non publié) : **conforme à ±10 % du calcul des auteurs**, et plus
  près encore de la mesure, avec les formules empiriques et sans aucun coefficient du jeu en petits fonds. Le jeu
  publié pourrait remplacer les formules pour ce navire (question 25).

### 5.3 Squat et chenal (E5-3, E5-4)
- Squat du module égal à Barrass recalculé (10⁻¹² m), extrémité selon C_b : conforme pour les trois navires.
- KVLCC2 à 8 nœuds dans le chenal dragué, 10 min barre à zéro : écart à l'axe 0,1 m, sonde 30,00 m, squat 0,52 m
  (Barrass), hauteur sous quille 8,68 m, aucune alerte : conforme. E-Flexer à 12 nœuds sur la Basse de la Rade
  (7,7 m) : hauteur sous quille la plus petite 0,45 m, squat 0,85 m, sonde 8,02 m, aucune alerte (relevé).

### 5.4 Budget de la trame d'état
`sonde`, `hsq` et `squat` au centimètre (38 octets au plus, `squat` omis quand il est nul, les trois absents à
h/T ≥ 4) : E-Flexer 1 189 octets en eau profonde (inchangé), 1 216 au plus en petits fonds ; budget porté à
1 250 octets par navire (six navires de ce genre dans un datagramme de 8 192 octets : 280 + 6 × 1 251 = 7 786).

## 6. Questions (docs/questions_en_attente.md, 23 à 31)
Transcription des formules ; polynômes de Kijima écartés ; jeu publié du ferry d'Hiroshima ; masses ajoutées ;
résistance de Lackenby ; squat hors domaine et sonde affichée sous 4 tirants d'eau ; seuil d'alarme de la hauteur
sous quille ; cotes de la zone d'essai ; valeurs numériques de SIMMAN 2014.

## Références

### Documents utilisés
- Kijima K., Nakiri Y., Tsutsui Y., Matsunaga M. (1990). Prediction method of ship manoeuvrability in deep and shallow
  waters. MARSIM & ICSM 90, Tokyo (via Taimuri et al. 2020).
- Ankudinov V., Miller E., Jakobsen B., Daggett L. (1990). Manoeuvring performance of tug/barge assemblies in
  restricted waterways. MARSIM & ICSM 90, Tokyo (via Taimuri et al. 2020).
- Amin O. M., Hasegawa K. (2010). Generalised mathematical model for ship manoeuvrability considering shallow water
  effect. Conference Proceedings, JASNAOE 10 (via Taimuri et al. 2020).
- Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). A 6-DoF maneuvering model for the rapid
  estimation of hydrodynamic actions in deep and shallow waters. Ocean Engineering 218, 108103, tableau 7.
  https://doi.org/10.1016/j.oceaneng.2020.108103
- Paulig N. (2022-2026). pymaneuvering (mmgdynamics), `src/pymaneuvering/mmg/dynamics.py`, `_shallow_water_hdm`,
  licence MIT. https://github.com/nikpau/mmgdynamics
- Paulig N., Okhrin O. (2023). Robust path following on rivers using bootstrapped reinforcement learning.
  arXiv:2303.15178.
- Serban P. S., Panaitescu V. N. (2016). Comparison between formulas of maximum ship squat. Scientific Bulletin of
  Naval Academy XIX(1):105-111, éq. (1) à (4), tableau 1. https://doi.org/10.21279/1454-864X-16-I1-018
- Barrass C. B. (2004). Ship Squat — A Guide for Masters ; Ship Squat and Interaction (via Serban & Panaitescu 2016).
- Lackenby H. (1963). The effect of shallow water on ship speed. Shipbuilder and Marine Engine-Builder 70 ; forme des
  procédures de l'ITTC (7.5-04-01-01.2, analyse des essais de vitesse).
- Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow water maneuvering simulations of
  a twin-propeller and twin-rudder ship by an equivalent single-rudder model. Conf. Proc. JASNAOE 32:479-484,
  § 4.2, tableaux 3 et 4, Fig. 8. https://doi.org/10.14856/conf.32.0_479
- Deng G., Eloot K., Van Hoydonck W. (2019). Simulation CFD de la giration et du zig-zag du KVLCC2 en eau peu
  profonde. 17es Journées de l'Hydrodynamique, Nantes.
- Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering predictions. J Mar Sci
  Technol 20:37-52.

### Documents utiles
- SIMMAN 2014 et 2020 — KVLCC2 en eau peu profonde (Flanders Hydraulics, MARIN).
- Furukawa Y., Ibaragi H., Nakiri Y., Kijima K. (2016). Shallow water effects on longitudinal components of
  hydrodynamic derivatives. MASHCON 2016.
- Vantorre M. (2001). Manoeuvring coefficients for a container carrier in shallow water: an evaluation of semi-
  empirical formulae. Mini Symposium on Prediction of Ship Manoeuvring Performance, Tokyo.
- PIANC (2014). Harbour approach channels — Design guidelines, rapport WG 121.
- Eloot K. (2006). Selection, experimental determination and evaluation of a mathematical model for ship manoeuvring
  in shallow water. Thèse, Universiteit Gent.
