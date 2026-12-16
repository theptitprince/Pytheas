<!-- ETDEL © 2026 — note de recherche du jalon J3 : roulis couplé (4DDL) -->
# J3 — Roulis couplé (4DDL) : modèle, sources, valeurs par navire, critères

Note de travail, 28/10/2026, écrite avant le code (version 0.9.0). Jalon J3 (§ 15) : « Couplage roulis, gîte en
giration et sous le vent. Critère : gîte en giration du bon côté et d'ordre de grandeur plausible ; période de roulis
cohérente avec GM » ; plus l'effet de la gîte sur la manœuvre (§ 5.1).

## 1. Sources lues

- **Okuda et al. 2019A** (Conf. Proc. JASNAOE 29:477-482, doi:10.14856/conf.29.0_477), relu contre le PDF de J-STAGE
  le 28/10/2026 (texte et formules extraits des flux du PDF ; glyphes des formules décodés à la main, voir § 6) :
  - éq. (5) : MMG à 4DDL (cavalement, embardée, lacet, roulis), repère au milieu, z vers le bas, φ > 0 sur tribord
    (« vu de l'arrière, sens horaire ») :
    - X : (m + m_x)·u̇ − (m + m_y)·v_m·r − x_G·m·r² + z_G·m·r·p = X
    - Y : (m + m_y)·v̇_m + (m + m_x)·u·r + x_G·m·ṙ − (m_y·α_z + m·z_G)·ṗ = Y
    - N : (I_zz + J_zz + m·x_G²)·ṙ + x_G·m·(v̇_m + u·r) − x_G·z_G·m·ṗ = N
    - K : (I_xx + J_xx + m·z_G²)·ṗ − (m_y·α_z + m·z_G)·v̇_m − m·z_G·(x_G·ṙ + u·r) = K
  - éq. (7) : K = −Y_H·z_H − Y_R·z_R − m·g·GM·φ + K_ṗ·p + K_ṗṗ·p·|p| ;
  - éq. (8) : K_ṗ = −(2/π)·a·√(m·g·GM·(I_xx + J_xx)) ; K_ṗṗ = −0,75·b·(180/π)·(I_xx + J_xx) ;
  - éq. (9) et **tableau 4** : 11 dérivées en φ de X′_H, Y′_H, N′_H, estimées par les auteurs par la méthode de
    Yasukawa, Sakuno et Yoshimura (2019) : X′_vφ 0,0295 ; X′_rφ 0,0137 ; X′_φφ −0,0168 ; Y′_φ 0,0138 ;
    Y′_vvφ 0,123 ; Y′_vφφ −0,174 ; Y′_rφφ −0,139 ; N′_φ −0,0119 ; N′_vvφ −0,303 ; N′_vφφ −0,0821 ; N′_rφφ 0,112 ;
  - **tableau 5** : z_H/d = 0,334 (méthode de Yasukawa et al. 2019) ; z_R/d = 0,588 (mi-envergure du safran) ;
    k_zz/L = 0,25 ; k_xx/B = 0,46, a = 0,116, b = 0,005 (essais d'extinction) ;
  - **Fig. 7** (giration de la maquette à 35°, « Half », 0,713 m/s) : courbes de gîte calculée et mesurée, lues
    dans le dessin vectoriel du PDF (§ 6) : calcul, transitoire vers l'intérieur +0,24° (vers 1,5 s), pointe vers
    l'extérieur −1,04° (vers 10 s), gîte établie **−0,73°** ; essai libre, établie **−0,95°** (moyenne de 40 à
    100 s, bruit ±0,15°), transitoire vers l'intérieur jusqu'à +0,5°.
- **Okuda et al. 2021** (Conf. Proc. JASNAOE 32:479-484), relu le 28/10/2026 : tableau 4 « Coefficients related to
  free-roll tests » : k_xx/B = 0,458 ; a = 0,116 ; b = 0,005 [1/°] en eau profonde (0,466, 0,143, 0,009 à h/d = 1,5 ;
  0,486, 0,155, 0,015 à h/d = 1,2) ; en eau peu profonde, dérivées en φ et z_H/d d'un transporteur de voitures
  (Yasukawa & Sakuno 2020) ; z_R/d = 0,588. Tableau 1 : GM 1,5 m, KM 9,51 m (maquette 0,045 et 0,286 m).
- **SIMMAN 2008, KVLCC2** (page « Geometry and Conditions », lue le 28/10/2026) : GM = 5,71 m (maquette L7 :
  0,125 m), ixx/B = 0,40, izz/Lpp = 0,25, « Bilge keels : None », LCG 11,1 m, ∇ 312 622 m³. KG et KM non publiés.
- **Yasukawa, Sakuno, Yoshimura 2019** (JMST 24:1280-1296) : source de la méthode, article payant non lu ; son
  contenu n'est connu que par 2019A.

## 2. Modèle retenu

### 2.1 Équations
Celles de 2019A (éq. 5), réalisées par l'intégrateur 6DDL existant :
- corps rigide réduit à O (`MassesNavire`, `_efforts_corps_rigide`) : M_RB avec r_G = (x_G, 0, z_G) redonne
  exactement les termes m·z_G de l'éq. 5 (−m·z_G·ṗ en Y, I_xx + m·z_G² et −m·z_G·(v̇ + x_G·ṙ) en K, terme
  centrifuge −m·z_G·u·r en K, m·z_G·r·p en X, −m·x_G·z_G·ṗ en N) : vérifié terme à terme (DÉDUIT) ;
- masses ajoutées : J_xx en M_A[3, 3] ; couplage −m_y·α_z en M_A[1, 3] = M_A[3, 1] ; C_A* inchangé (termes du MMG,
  comme 2019A) ;
- module `roulis` (nouveau, après le vent dans le registre) : rappel, amortissement et moments des efforts latéraux
  (éq. 7, 8) ; le moment du vent K_W vient du module vent (Fujiwara 2005, éq. 26), déjà écrit.

### 2.2 Choix et écarts à 2019A
- **Rappel :** −m·g·GM·sin φ (GZ = GM·sin φ) au lieu de −m·g·GM·φ : identique aux petits angles. Aucune courbe GZ
  n'est publiée pour ces navires ; une courbe GZ(φ) pourra remplacer GM·sin φ (ajout compatible de [roulis]).
- **k_xx des ferries :** 2019A et 2021 tirent k_xx des essais d'extinction, qui ne mesurent que l'inertie apparente
  I_xx + J_xx (la période donne (I_xx + J_xx)/(m·g·GM)) ; J_xx n'est pas publié à part. Interprétation retenue :
  k_xx est le rayon apparent, J_xx = 0 en plus (J_xx_sur_I_xx = 0). KVLCC2 : ixx/B de SIMMAN est le rayon de la masse
  (consigne de lestage) : J_xx ESTIME = 0,15·I_xx.
- **α_z** (cote du centre de la masse ajoutée latérale) : non publié ; ESTIME α_z = z_H.
- **Propulseurs latéraux :** K_T = −z_T·Y_T ajouté (absent de 2019A : pas de propulseur dans l'article).
- **Non modélisés :** effort latéral des hélices (nul dans le MMG de route) ; vitesse due au roulis aux safrans et
  aux hélices (termes z_R·p′ et z_P·p′ de β_R et β_P dans 2019A) ; amortissement variable avec la vitesse ;
  effet de la gîte sur le vent (vent apparent et surfaces du navire droit) ; ailerons stabilisateurs.
- **Effet de la gîte sur la manœuvre :** dérivées en φ de 2019A (tableau 4) pour le ferry d'Hiroshima (réel et
  maquette), section [coque.gite] ; **non modélisé** pour le KVLCC2 et l'E-Flexer (aucune dérivée publiée ; les
  dérivées du ferry, elles-mêmes estimées par une méthode non lue, ne sont pas transposées).

### 2.3 Activation des degrés de liberté et non-régression
- Clé `ddl` de la section [roulis] de navire.toml : 4 pour les trois navires joués (kvlcc2, ferry_hiroshima,
  ferry_cote_d_opale), 3 pour la maquette du ferry (validation, 4DDL imposé par le banc J3) ; navire sans [roulis]
  (kvlcc2_l7) : 3DDL par défaut, faute de données (aucune valeur inventée).
- `modele_depuis_navire` intègre en 3DDL par défaut : le banc J1 et J4 (valeurs publiées en 3DDL) ne change pas ;
  seul le jeu (`exercice`) passe les degrés du navire (`ddl_navire`). En 3DDL le module roulis est désactivé et les
  termes en φ ne sont pas calculés (φ exactement nul) : calcul identique au bit près (empreintes J1/J4).

## 3. Valeurs par navire

| Grandeur | KVLCC2 | Ferry d'Hiroshima (réel / maquette) | E-Flexer |
|---|---|---|---|
| GM | 5,71 m (SIMMAN 2008) | 1,5 / 0,045 m (2021, tab. 1) | 2,32 m ESTIME (GM/B du ferry) |
| KM | 23,92 m ESTIME (Schneekluth, Morrish) | 9,51 / 0,286 m (2021, tab. 1) | 15,54 m ESTIME (formules × rapport du ferry) |
| z_G = GM − KM + d | +2,59 m (KG 18,21 m) | −3,16 / −0,0955 m | −6,82 m (KG 13,22 m) |
| k_xx/B | 0,40 (SIMMAN, masse seule) | 0,458 apparent (2021, tab. 4) | 0,458 ESTIME (ferry) |
| J_xx/I_xx | 0,15 ESTIME | 0 (compris dans k_xx) | 0 |
| z_H/d | 0,5 ESTIME (mi-tirant d'eau) | 0,334 (2019A, tab. 5) | 0,334 ESTIME (ferry) |
| z_R/d | 0,620 ESTIME (mi-hauteur du safran) | 0,588 (2019A, tab. 5) | 0,588 ESTIME (ferry) |
| z_T/d | sans objet | 0,5 ESTIME | 0,5 ESTIME |
| α_z/d | 0,5 ESTIME (= z_H) | 0,334 ESTIME (= z_H) | 0,334 ESTIME |
| a ; b (1/°) | 0,063 ; 0 ESTIME (ζ ≈ 0,02, sans quille) | 0,116 ; 0,005 (2021, tab. 4) | 0,116 ; 0,005 ESTIME (ferry) |
| Dérivées en φ | non modélisées | 2019A, tab. 4 | non modélisées |
| T_φ = 2π·k·B/√(g·GM) | 20,9 s (k apparent 0,429) | 13,5 s / 2,34 s | 16,8 s |

Méthode de KM (ESTIME) : KB de Morrish, d·(5/6 − C_b/(3·C_WP)) ; BM = C_I·Lpp·B³/∇ avec C_WP = (1 + 2·C_b)/3 et
C_I = 0,1216·C_WP − 0,0410 (Schneekluth & Bertram 1998). Contrôle sur le ferry : 8,13 m pour 9,51 m publiés
(−15 %) ; l'E-Flexer, de même type, est corrigé par ce rapport (1,170), le KVLCC2 (carène pleine à flancs droits)
ne l'est pas. GM de l'E-Flexer : question 21 à ETDEL (`docs/questions_en_attente.md`).

## 4. Critères des essais (banc J3, `pytheas/banc_essais/essais_j3.py`)

- **E3-1 Extinction de roulis** (navire stoppé, φ₀ = 5°) : période propre mesurée (passages par zéro) comparée à
  T_φ = 2π·√((I_xx + J_xx)/(m·g·GM)) à ±10 % (période « cohérente avec GM » : le couplage embardée-roulis libre
  l'allonge de quelques %) et à la période du modèle couplé T_c = 2π·√(I_eff/(m·g·GM)),
  I_eff = I_xx + J_xx + m·z_G² − (m_y·α_z + m·z_G)²/(m + m_y), à ±3 % ; coefficients d'extinction a, b relevés
  (régression de Δφ/φ_m sur φ_m) ; ferry : T_φ publié implicitement par k_xx = 0,458 (essais d'extinction).
- **E3-2 Gîte en giration** (barre 35°, régime constant au point d'autopropulsion, eau calme, sans vent, 540°) :
  côté (vers l'extérieur en giration établie, transitoire initial vers l'intérieur) ; ordre de grandeur :
  rapport à la formule φ ≈ −V²·(KG − d/2)/(g·R·GM) entre 0,5 et 1,5 ; maquette du ferry : gîte établie calculée
  par 2019A (Fig. 7, −0,73°) à ±0,10°, essai libre (−0,95°) relevé.
- **E3-3 Gîte sous vent de travers établi** : navire tenu (roulis seul libre), vent de 40 nœuds par le travers
  bâbord : φ = K_W/(m·g·GM) (à sin φ près) à ±2 % ; navire libre de dériver : gîte relevée et comparée à
  (K_W + z_H·Y_W)/(m·g·GM) (bras de levier entre le centre de dérive et le centre de fardage, critère de
  l'OMI) à ±10 %.

## 5. Références

### Documents utilisés
- Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). 等価一舵モデルによる2軸2舵船の操縦運動シミュレーション
  (Maneuvering simulations of a twin-propeller and twin-rudder ship by an equivalent single-rudder model). Conf.
  Proc. JASNAOE 29:477-482. https://doi.org/10.14856/conf.29.0_477
- Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow water maneuvering simulation of
  a twin-screw ship by the MMG-based equivalent single rudder model. Conf. Proc. JASNAOE 32:479-484.
  https://doi.org/10.14856/conf.32.0_479
- SIMMAN 2008 — MOERI Tanker KVLCC2, Geometry and Conditions. FORCE Technology.
  http://www.simman2008.dk/KVLCC/KVLCC2/kvlcc2_geometry.html
- Fujiwara T., Ueno M., Ikeda Y. (2005). Cruising performance of a large passenger ship in heavy sea. J. Japan Soc.
  Naval Archit. Ocean Eng. 2:243-255 (moment de gîte du vent, éq. 26 ; module vent).
- Schneekluth H., Bertram V. (1998). Ship Design for Efficiency and Economy. Butterworth-Heinemann, § 2.6 (KB, BM).
- Fossen T. I. (2011). Handbook of Marine Craft Hydrodynamics and Motion Control. Wiley, chap. 3 (corps rigide 6DDL).

### Documents utiles
- Yasukawa H., Sakuno R., Yoshimura Y. (2019). Practical maneuvering simulation method of ships considering the
  roll-coupling effect. J Mar Sci Technol 24:1280-1296. https://doi.org/10.1007/s00773-019-00625-4
- Yasukawa H., Sakuno R. (2020). Application of the MMG method for the prediction of steady sailing condition and
  course stability of a ship under external disturbances. J Mar Sci Technol 25:196-220.
- Himeno Y. (1981). Prediction of ship roll damping — state of the art. Univ. of Michigan, rapport 239.
- Ikeda Y. (2004). Prediction methods of roll damping of ships and their application to determine optimum stabilization
  devices. Marine Technology 41(2):89-93.
- OMI — Code international de stabilité à l'état intact 2008 (critère de roulis et de vent fort, § 2.3).
- Mendeley Data — KVLCC2 roll decay (essais de maquette et calcul potentiel), doi:10.17632/2stvkyngj9.2.

## 6. Lecture des PDF
Les PDF de J-STAGE ont des polices japonaises en CID sans texte pour les formules : le texte japonais a été lu par
les tables ToUnicode, les formules et les tableaux par les numéros de glyphes (alphabet latin et grec des polices de
formules, identifiés sur des étiquettes connues : Y′_rrr = −0,0270 du tableau 3), les courbes de la Fig. 7 par les
chemins vectoriels (axes : 0 à 100 s, −3 à +1°, grille relevée sur les traits du cadre). Outils écrits pour
l'occasion, hors dépôt.
