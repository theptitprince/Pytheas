<!-- ETDEL © 2026 — cahier des charges de Pytheas, moteur physique et banc d'essais (§ 5, annexe A ; document de travail, non publié) -->
# Pytheas — Moteur physique et banc d'essais

Ce document s'adresse aux agents `hydro`, `propulsion`, `environnement` et `validation`, et à toute session qui touche la physique du serveur, qui le lisent après `00_cadre.md` (contrat des modules § 4.5, conventions § 4.7, déterminisme § 4.8).

## 5. Moteur physique

La physique est dans `pytheas/serveur/physique/` (un fichier par module de forces), l'environnement dans `pytheas/serveur/environnement/`. Le monde calcule d'abord l'environnement local de chaque navire, puis les modules dans l'ordre du registre (`physique/__init__.py`, propriété de l'agent principal) : petits fonds → machine → hélices → safrans → coque → berge → propulseurs latéraux → vent → roulis → mouillage → contacts. Chaque module lit dans `ctx` ce que publient ceux qui le précèdent, et chacun peut être désactivé par configuration (banc, mode labo).
- **Les modèles des navires sont jugés bons par ETDEL :** un écart connu est consigné (§ 5.13), jamais corrigé en retouchant un coefficient ; tout correctif se confirme avec lui.
- Un ajout de modèle qui ne concerne pas un navire validé laisse son calcul identique au bit près. Contrôle : empreintes du banc (`banc_essais/empreintes.py`), comparées par les tests de la physique.
- **Plan de calcul :** Lambert Manche du monde (§ 4.7, § 7), convergence par le module géo ; cap grille et cinématique gardent leur forme (§ 5.2 ; À faire 0.28.0). Le facteur d'échelle du plan (0,03 % au plus dans l'emprise du monde, PROJ) est ignoré par la cinématique.
- Les navires de trafic sont cinématiques et ne passent pas par ces modules (§ 9).

### 5.1 Degrés de liberté
- **L'état est en 6DDL** (§ 4.5) : il n'a jamais à être refondu.
- **Les degrés de liberté s'activent un à un**, chaque étape étant validée avant la suivante :
  1. plan horizontal en 3DDL (cavalement, embardée, lacet) ;
  2. roulis couplé (4DDL) : gîte en giration et sous le vent, effet de la gîte sur la manœuvre (§ 5.2) ;
  3. pilonnement et tangage : hydrostatique, assiette, squat dynamique, réponse à la houle (À faire 0.33.0).
- **Un degré de liberté non activé est gelé exactement** (valeur et dérivée nulles).
- **Choix par navire :** la clé `[roulis] ddl` de `navire.toml` vaut 4 pour un navire qui a des données de roulis, et 3 pour les maquettes de validation et les navires qui n'en ont pas. Le jeu prend les degrés du navire (`navire.ddl_navire`).
- **Choix par banc :** les bancs J1 et J4 intègrent en 3DDL, parce que les valeurs publiées sont en 3DDL. Le banc du roulis impose le 4DDL. En 3DDL, le module roulis est désactivé et les termes en φ ne sont pas calculés.

### 5.2 Équations du mouvement
Les termes de **corps rigide** portent sur la vitesse fond ν. Les termes de **masse ajoutée** et les efforts hydrodynamiques portent sur la vitesse relative à l'eau ν_r = ν − ν_c :

M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A*(ν_r)·ν_r = τ_H(ν_r) + τ_P + τ_R + τ_T + τ_W + τ_A + τ_C

(H coque et berge, P hélices, R safrans, T propulseurs latéraux, W vent, A mouillage, C contacts.)

**En 3DDL, sous forme explicite** (origine au milieu de Lpp, G en x_G, vitesses au milieu) :
- X : m·(u̇ − v·r − x_G·r²) + m_x·u̇_r − m_y·v_r·r = X
- Y : m·(v̇ + u·r + x_G·ṙ) + m_y·v̇_r + m_x·u_r·r = Y
- N : (I_zG + x_G²·m + J_z)·ṙ + x_G·m·(v̇ + u·r) = N

**C_A\*** ne garde que les termes du MMG (−m_y·v_r·r en X, +m_x·u_r·r en Y). Il n'y a **pas de moment de Munk explicite**, car N′_v le contient déjà ; la matrice C_A complète de Fossen le compterait deux fois.

Pour un courant ν_c exprimé dans le repère navire et constant dans le repère de calcul : u̇_c = r·v_c et v̇_c = −r·u_c.

**Exigences** (tests de la physique) :
- sans courant, ces équations se réduisent exactement à celles de Yasukawa & Yoshimura (2015) ;
- **invariance** : en courant uniforme et constant, le mouvement relatif à l'eau est identique à celui sans courant, à la précision machine (en 3DDL comme en 4DDL).

En 4 et 6DDL, la structure est la même avec les matrices complètes (Fossen 2011). C_A* n'y garde que les termes absents des dérivées hydrodynamiques du modèle employé.

#### Roulis couplé (`roulis.py`, sections `[roulis]` et `[coque.gite]` de `navire.toml`)
Construction détaillée, sources et valeurs par navire : `docs/recherches/j3_roulis.md`.
- **Modèle :** MMG à 4DDL d'Okuda et al. (2019A, éq. 5, 7, 8, 9), repris de Yasukawa, Sakuno et Yoshimura (2019).
  - Moment : K = −z_H·Y_H − z_R·Y_R − z_T·Y_T + K_W − m·g·GM·sin φ − K_ṗ·p − K_ṗṗ·p·|p|.
  - Amortissement : K_ṗ = (2/π)·a·√(m·g·GM·(I_xx + J_xx)) et K_ṗṗ = 0,75·b·(180/π)·(I_xx + J_xx), avec a et b les coefficients d'extinction de Froude (Δφ = a·φ_m + b·φ_m², en degrés).
  - Le terme centrifuge m·z_G·u·r, les couplages −m·z_G·(v̇ + x_G·ṙ) et le terme I_xx + m·z_G² viennent du corps rigide de l'intégrateur, avec r_G = (x_G, 0, z_G).
  - J_xx et le couplage −m_y·α_z sont dans M_A.
- **Repère des vitesses :** tant que pilonnement et tangage sont gelés, on emploie le repère navire **horizontal** (Hamamoto & Kim 1993, celui de 2019A) : il suit le cap, pas la gîte.
  - ṅ et ė viennent de la seule rotation de cap ; φ̇ = p et ψ̇_g = r ; le courant est ramené par la rotation de cap.
  - L'invariance en courant uniforme reste exacte en 4DDL.
  - En 6DDL, on emploie le repère complet (Euler zyx).
- **Effet de la gîte sur la manœuvre :** dérivées en φ de X′_H, Y′_H et N′_H (2019A, tableau 4) pour le ferry d'Hiroshima. Il n'est pas modélisé pour les navires sans dérivées publiées.
- **Non modélisés :**
  - courbe GZ (on prend GM·sin φ) ;
  - amortissement variable avec la vitesse ;
  - vitesse due au roulis aux safrans et aux hélices ;
  - effet de la gîte sur le vent ;
  - ailerons stabilisateurs.
- **Résultats du banc (essais E3) :**
  - Périodes d'extinction : 19,9 s (KVLCC2), 14,2 s (ferry d'Hiroshima), 18,1 s (Ferry 215 m). Elles sont à moins de 10 % de 2π·√((I_xx + J_xx)/(m·g·GM)). Le couplage libre embardée-roulis raccourcit celle du KVLCC2 de 4,6 % (19,93 s contre 20,89 s), son centre de gravité étant sous la flottaison ; il allonge celles des deux ferries (+5,4 % et +8,2 %).
  - Gîte établie en giration à 35° : vers l'extérieur, après un transitoire vers l'intérieur. Elle vaut −0,10° (KVLCC2 à 15,5 nœuds), −0,58° (ferry à 8 nœuds) et −1,84° (Ferry 215 m à 22,4 nœuds, pointe à 5,3°), soit 0,74 à 0,91 fois V²·(KG − d/2)/(g·R·GM).
  - Maquette du ferry : −0,72°, pour −0,73° calculés par Okuda et al. (Fig. 7 ; −0,95° à l'essai libre).
  - Vent de 40 nœuds par le travers : 2,2° (ferry), 2,2° (Ferry 215 m, fardage du modèle reçu), 0,05° (KVLCC2).

### 5.3 Coque (`coque_mmg.py`)
- **Modèle :** MMG standard (Yasukawa & Yoshimura 2015) pour la manœuvre à vitesse normale, sur les vitesses relatives à l'eau au milieu de Lpp. Les masses ajoutées et C_A* sont dans l'intégrateur.
- **KVLCC2, navire de référence :** coefficients de l'**annexe A**, vérifiés contre la publication. On prend le tableau 3 de l'article (coefficients « used in the simulations »), pas les combinaisons du tableau 2. Seule exception : R′₀, qui ne figure qu'au tableau 2 (maquette L3) et que l'article extrapole par Schoenherr.
- **Ferry bi-hélice de 100 m d'Hiroshima, second navire de validation :** jeu d'Okuda et al. (2021) en coefficients purs, complété et vérifié valeur par valeur (`docs/recherches/navire_bihelice.md`).
  - L'article imprime deux valeurs contradictoires. Pytheas retient x′_Hβ = −0,1021 et Y′_vvv = −1,712, parce que ce sont elles qui redonnent le calcul publié des auteurs.
- **Autres carènes :**
  - jeux publiés quand ils existent (KCS : SIMMAN) ;
  - sinon, estimation (§ 5.15), marquée `# ESTIME` avec sa méthode.
- **Résistance**, au choix par navire :
  - R′₀ constant, extrapolé à l'échelle du navire par le frottement de Schoenherr (`resistance = "extrapolation_schoenherr"`) ;
  - ou courbe R′(U), indispensable dès que la résistance de vagues fait varier R′ (Fn de 0,2 à 0,3). Elle se calcule hors exécution par Holtrop & Mennen (`pytheas.outils.holtrop`). Dans X′_H, on prend −R′(U) au lieu de −R′₀. L'interpolation est linéaire en U ; hors de la table, R′ est tenu à la valeur du premier ou du dernier point.
- **Basse vitesse et dérive sur 360° (exigence critique pour le port) :** le MMG est adimensionné par U et diverge quand U → 0. La coque suit donc un modèle **unifié pour la manœuvre au large et au port** (Yoshimura, Nakao & Ishibashi 2009). Il vaut pour toute dérive, en marche avant comme en arrière et en giration sur place, et il se raccorde continûment au MMG.
- **Navire sans section `[coque.basse_vitesse]` :** sous la vitesse de seuil U_s = Fn_s·√(g·Lpp), avec Fn_s = 0,01 par défaut (ESTIME ; clé `Fn_seuil_basse_vitesse` ; KVLCC2 : 0,56 m/s), v′ et r′ sont calculés avec U_s, l'adimensionnement restant en U². Les efforts restent finis et continus, mais il n'y a aucun amortissement de lacet à U = 0. Tout navire de la bibliothèque a donc sa coque de basse vitesse.

#### Coque de basse vitesse (`coque_mmg.py`, section `[coque.basse_vitesse]`)
Construction détaillée : `docs/recherches/j4_arriere_basse_vitesse.md`, § 3.
- **Pourquoi :** hors de son domaine d'identification (KVLCC2 : |β| ≤ 20°, |r′| ≤ 0,8), le polynôme MMG double l'effort latéral à 90° de dérive, invente une poussée et un moment, et n'amortit pas le lacet à U = 0.
- **Modèle :** Yoshimura, Nakao et Ishibashi (2009), sur les vitesses relatives à l'eau, avec β = atan2(−v_m, u) sur 360°.
  - Résistance X′₀(β) = −R′(U)·[1 + (k_A − 1)·|β|/π], qui s'oppose toujours à u (k_A : rapport des résistances arrière/avant). Gardée telle quelle, k_A ESTIME, poussée arrière 1:1 (décision d'ETDEL, 11/11/2026 : Ferry 215 m à −21,5 nœuds en arrière toute, ferries estimés d'après lui de −18,7 à −22,9 nœuds).
  - Termes linéaires du MMG en u ou |u|, et non en U.
  - **Traînée transversale** intégrée le long de la coque (coefficients C_D, C_rY dans Y, C_rN dans N).
  - On emploie les dérivées **pures** du MMG du navire : les termes croisés de masse ajoutée restent dans l'intégrateur.
  - À u = v = 0, il reste l'amortissement de lacet N = −½ρ·L⁴·d·C_D·C_rN²·r·|r|/32.
  - Les intégrales sont calculées en forme fermée, avec une quadrature de Gauss à nombre de points fixe là où les différences s'annulent mal (déterministe).
- **Raccord avec le MMG de route (ESTIME) :** F_H = w·F_MMG + (1 − w)·F_U, avec w = w_β·w_r et des transitions en S(x) = 3x² − 2x³. Aucune division par u ni par U n'a lieu hors des branches.
  - Les bornes sont prises au-dessus des maxima atteints aux essais J1 : le poids vaut 1 dans tous ces essais, qui restent identiques au bit près.
  - Bornes : β de 25 à 45°, r′ de 1,0 à 1,4 ; Ferry 215 m : r′ de 1,4 à 1,8 (giration à 45° de barre : r′ 1,213).
- **Coefficients (tous ESTIME, méthode écrite dans chaque `navire.toml`) :**
  - KVLCC2 : C_D 0,854, C_rY 1,749, C_rN 0,566, k_A 1,316 (Esso Osaka mesuré, transposé ; k_A du KVLCC1 mesuré) ;
  - ferry d'Hiroshima : 0,74, 1,72, 1,01, 1,09 ;
  - Ferry 215 m : 0,64, 2,53, 1,08, 1,09 (hors du domaine des régressions : C_D par Hoerner en 2D) ;
  - navires estimés : § 5.15.

  Un calage sur l'évitage (E4-9) reste possible, un seul coefficient à la fois, avec l'essai cible noté.
- **Non modélisés :** effort longitudinal à 90° de dérive (Karasuno, Eloot) ; asymétrie avant-arrière (sur le PCC, moment de giration pure trop faible de 20 à 30 %). Aucune mesure des navires de la bibliothèque au-delà de 30° de dérive.
- **Résultats :**
  - navire stoppé pris par un courant traversier : −4 à −6° de cap en 10 min ;
  - ferry d'Hiroshima au propulseur d'étrave de 100 kN : cap +14,4° en 30 s et +47,4° en 60 s.

### 5.4 Hélices et machine

#### Hélices à pas fixe (`helices.py`)
- **Premier quadrant :** K_T(J) du MMG, k0 + k1·J + k2·J². La forme développée est définie en n = 0 : T = ρ·D²·[k0·(nD)² + k1·(nD)·u_P + k2·u_P²]. La succion est t_P.
- **Sillage**, au choix par hélice :
  - MMG standard en giration (éq. 16 de 2015, C₁, C₂ selon le signe de β_P) ;
  - ou gaussien par bord (Okuda et al. 2021, éq. 15 : w_Pmax, β_Pmax, C₀) ;
  - option : vitesse axiale locale (u − y_P·r) de chaque hélice en giration.
- **Plusieurs lignes d'arbres :** hélices indépendantes, chacune avec son régime, sa position transversale y_P, son sillage et ses K_T. Leur moment vaut N_P = −y_P·X_P, ce qui redonne N_P = (1 − t_P)·(T₂ − T₁)·y_P pour deux hélices symétriques.

#### Quatre quadrants (`quatre_quadrants.py`)
- **Formulation de Smogeli (2006) en angle d'avance**, défini partout, y compris en n = 0 :
  - β = atan2(u_P, 0,7·π·n·D) ;
  - T = C_T(β)·½ρ·V²·(π/4)·D² et Q = C_Q(β)·½ρ·V²·(π/4)·D³.

  n est compté positif dans le sens qui pousse en avant ; la main de l'hélice n'agit que sur les efforts latéraux.
- **Forme :** série B4-70 de Wageningen en séries de Fourier.
  - P/D 1,0 : Smogeli, tableau A.3.
  - P/D 0,8 : Mournianakis 2015, tableau 7.5, d'après Roddy et al. 2006.
  - Entre les deux, interpolation linéaire bornée à [0,8 ; 1,0] (ESTIME).
- **Ancrage sur l'hélice du navire (ESTIME, méthode) :** C_navire(β) = s(β)·C_série(β + δ(β)).
  - s(β) est linéaire par morceaux entre des ancres : continuité avec le polynôme du navire à J = 0 et à J_lim ; point fixe arrière (à défaut K_T0r = 0,60·K_T0) ; hélice bloquée (rapport des A_E/A_0) ; mesures du 2e quadrant.
  - δ(β) aligne le zéro de poussée.
  - Au premier quadrant, pour J ≤ J_lim, le polynôme MMG du navire s'applique exactement (banc J1 au bit près).
- **Succion et sillage hors du premier quadrant**, au choix par hélice (`[helices.quatre_quadrants] succion`) :
  - `kitagawa_2024` (KVLCC2 et navires estimés « mono ») : Kitagawa et Tsukada (2024), avec une transition linéaire en β de 90 à 100° (ESTIME) ;
  - `takashina` (ferry d'Hiroshima, chalutiers) : forme simple de Takashina (2024), avec 1 − t_P constant ;
  - au 4e quadrant (n ≥ 0, vitesse axiale < 0), 1 − w_P = 1 pour toute hélice (Takashina 2024).
- **Efforts déséquilibrés de l'hélice en arrière :** Y_P = ρ·n²·D⁴·Y* et N_P = ρ·n²·D⁴·L·N*.
  - KVLCC2 : Y* = −0,032 et N* = +0,019 (lectures de Tanaka 2015).
  - Autres navires : moyennes de Kitagawa 2024, −0,048 et +0,0166.
  - Le signe suit la main de l'hélice : une hélice à droite fait abattre l'avant sur tribord en arrière.

#### Hélices à pas variable
- **Courbes :** série B de Wageningen (Oosterveld & van Oossanen 1975, coefficients de Barnitsas et al. 1981 tirés de MSS), K_T(J, P/D) et K_Q(J, P/D).
  - Petits pas, 4e quadrant (pas avant, navire culant) et pas nul prolongé : ESTIME, méthode dans `docs/recherches/j4_arriere_basse_vitesse.md`, § 2.8.
  - Pas de correction de Reynolds, ce qui surestime un peu le couple (ESTIME).
- **Commande :** régime de ligne constant et pas commandé, à vitesse de variation limitée (`vitesse_pas_P_D_s`, 0,08 P/D par seconde pour le ferry de 215 m, ESTIME).
- **Limiteur de charge** (décision d'ETDEL, 11/11/2026 : c'est le pas qui cède, le régime reste) : le pas est borné à tout instant pour que 2π·n·Q ne dépasse pas la puissance admise de la ligne ; en marche établie, il atteint ±P_D_max dès que la charge le permet, environ 100 % (décision d'ETDEL, 11/11/2026 : +0,986 en avant toute sur le ferry de 215 m, admis tel quel). Mêmes règles en avant et en arrière. En arrière, la charge est bornée à `fraction_puissance_arriere` fois la puissance admise (0,70 par défaut, ESTIME d'après MAN 48/60CR ; Ferry 215 m : 1,0). Le pas limite est le plus grand pas admis sous le pas visé (le plus grand du pas réel et de la consigne) ; si aucun pas de [0, pas visé] n'est admis, c'est le pas de moindre couple, le pas réel au Stop : réduire le pas là où K_Q croît quand il baisse chargerait davantage, le reste de la surcharge revient au limiteur de couple du régulateur. Cause : à grand J, K_Q décroît du pas nul jusque vers P/D 0,6, les pas admis ne partent plus de 0 (défaut 5-a de la recette du 28/11/2026, atteignable depuis le palier 67f8303 ; essai E4-19). Réserves :
  - rognage résiduel du pas ≤ 0,0045 sur le palier (enveloppe sans marge sans demande du levier) ;
  - pas effectif instantané : saut possible si le moindre couple tombe à l'intérieur de [0, haut], non observé ;
  - forme de K_Q à grand J (K_Q_pas_nul constant en J, ESTIME) non jugée ;
  - grille de 64 points : un intervalle admis plus étroit que haut/64 peut échapper.
- **Drapeau :** la ligne est débrayée et K_T = K_Q = 0, traînée négligée.
- **Pas inversé** (`pas_arriere_max` < 0) :
  - loi par défaut : interpolation linéaire entre le pas nul et le pas arrière maximal, avec les pénalités de profil α_T = 0,74, α_Q = 0,92 et un pas effectif de 0,93 ;
  - loi `loi_pas_arriere = "symetrie"` : le principe de symétrie (T(−P, −V_a) = −T(P, V_a), Q inchangé) s'applique à chaque pas inversé, avec `alpha_T_arriere`, `alpha_Q_arriere` et `rapport_pas_effectif` réglables par hélice.
- **Ferry 215 m en mode manœuvre** (mesure ETDEL : pas de 0 à 100 % dans les deux sens, rapport avant/arrière quasi 1:1) :
  - arbre à 100 % de son régime ; seul le pas varie : levier ±x % → pas ±x % de P_D_max, 100 % au levier = P_D_max (`pas_arriere_levier = -1.0`) ;
  - loi symétrique avec α_T = α_Q = 1, pas effectif 1, charge en arrière bornée comme en avant (ESTIME, calé sur cette mesure : `docs/recherches/eflexer_pas_symetrique.md`) ;
  - une ligne à +x % et l'autre à −x % font craber sans erre (critère E4-13, § 5.13) ;
  - le mode combiné suit sa table (−0,62·P_D_max en arrière toute).

  La littérature donne d'ordinaire 60 à 75 % de poussée arrière à pas égal : l'écart est assumé.
- **Effort latéral en pas inversé :** forme de Koike et al. (2024) en (θ − θ₀)², nulle au pas de poussée nulle, calée pour donner Y* et N* au pas arrière maximal (ESTIME).

#### Machines (`machine.py`)
- **Équation d'arbre :** 2π·I·ṅ = Q_moteur − Q_hélice − Q_frottement (Theotokatos 2008 ; Mournianakis 2015).
  - Q_hélice est le couple en quatre quadrants : il comprend le moulinet et le freinage par l'eau.
  - Le régulateur PI de régime a une sortie bornée par un limiteur de couple.
  - L'état reste dans `EtatNavire` : régime réel par ligne, pression d'air, intégrales du régulateur dans `actionneurs`, phases dans `discrets` (§ 4.5).
- **Types de `[machine] type`** (banc et validation seulement) :
  - `regime_constant` : régime imposé, sans dynamique. C'est la condition des essais publiés (banc J1, Okuda 2021).
  - `regime_constant_pas_variable` : lignes à régime constant, pas commandé (Ferry 215 m au banc J1).
- **Types de `[machine.dynamique] type`** (le jeu) :
  - `deux_temps_reversible` : deux-temps lent réversible à prise directe (KVLCC2 et navires estimés « mono »). Séquence MAN :
    - Stop, combustible coupé, puis moulinet ;
    - air de freinage, puis lancement dans l'autre sens sous le niveau d'air de freinage (30 % du régime nominal, haut de la plage MAN, ESTIME) ;
    - combustible au-delà du niveau combustible, puis stabilisation ;
    - manœuvre regrettée ;
    - échec et nouvelle tentative, refus après le nombre maximal de tentatives ;
    - arrière maximal à 90 % du régime MCR ;
    - consigne de régime bornée par plage de régime, d'après WinGD (RT-flex58T-E, *Marine Installation Manual* 2020-06, § 5.4.2, tableau 5-2, LU ; `ParametresDeuxTemps.derivee_consigne`, `plages_manoeuvre` et `programme_charge` de `[machine.dynamique]`) : plages lues sur la consigne courante, en % du régime MCR spécifié (CMCR) ; sans attente jusqu'à 45 % (Dead slow, Slow : constante de 0,1 s, ESTIME) ; Half (45-55 %) en 6 s ; Full de manœuvre (60-70 %) en 30 s, pente prolongée de 55 à 60 % (ESTIME) ; programme de charge en avant de 70 à 92 % en 15 min puis de 92 à 100 % en 32 min (le 58T-E pour les sept navires, ETDEL, 17/11/2026) ; une baisse suit la même pente en moitié moins de temps, programme à l'envers au-dessus de 70 % ; en arrière, pente de Full prolongée au-dessus de 70 % (ESTIME) ; bornes continues d'une plage à l'autre. Un Stop ou un ordre de sens opposé coupe le combustible aussitôt : la baisse programmée ne retarde pas l'arrêt d'urgence. « Stop puis Demi » depuis une allure de mer contourne la baisse programmée (52 tr/min environ 90 s après le Stop) : laissé ainsi (ETDEL).

    **Air de lancement :** pression des bouteilles, au moins 12 lancements consécutifs alternés (IACS UR M61), compresseurs et recharge, alarme de basse pression, lancement refusé sous la pression minimale.
  - `loi_inversion` : le régime rejoint l'ordre à pente constante après un délai, sans moulinet ni air. C'est la loi de l'essai publié d'Okuda (2019S) : ferry d'Hiroshima et chalutiers (inverseur-réducteur).
  - `pas_variable_dynamique` : pas variable (Ferry 215 m et navires estimés « bi ») à deux modes par ligne.
    - **Mode combiné :** le combinateur tire régime et pas du levier (régime minimal 70 %). Loi de charge d'après Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 (LU ; valeurs de bord d'ETDEL prioritaires) :
      - charge [0,10 ; 0,50 ; 1,0] en 50 s puis 180 s (`programme_charge_fractions`, `programme_charge_durees_s` ; MaK VM 43 C 08.2012 § 2.4 p. 10, combinateur 1 → 2 en 50, 2 → 5 en 180, unité non imprimée, secondes supposées ; points 1 et 2 lus sur la figure, non cotés, ESTIME : point 1 ≈ 60 % du régime et ≈ 5 % de puissance, point 2 ≈ 95 % et 51–53 % ; palier à 0,50 et départ à 0,10 ESTIME) ;
      - l'enveloppe ne suit le programme que sur une demande du levier (pas ou régime visé au-delà du réel, poids linéaire sur la bande de retenue du pas). Sans demande, elle revient à la charge réelle : un ordre part de la charge du moment (0,06 à 0,085 au Stop, sous le 0,10 ESTIME de la fiche). De l'ordre au Stop à 50 % de puissance : 52 à 55 s selon le navire (correction du 27/11/2026 ; l'enveloppe se posait avant à charge + marge + pente × tau_charge, soit 0,18 de trop).
      - urgence à 0,018/s (`pente_charge_urgence_s`, 0,90 en 50 s) ;
      - décharge normale de 30 s (`duree_decharge_min_s`), appliquée à la course du pas, retour de l'arrière vers le pas nul compris (ESTIME) ; la descente d'urgence de 10 s n'est pas appliquée, la vitesse du servomoteur la borne (environ 14 s) ;
      - load control : le levier est retenu, le pas visé reste sous le pas du combinateur au régime de consigne et la consigne de régime attend le pas ; la retenue lâche, sans bascule (poids linéaires sur une bande), quand la capacité de la régulation de charge (couple du limiteur) passe sous l'enveloppe ; marche avant seulement, le pas ne recule pas sur un coup de fouet navire libre ;
      - mêmes valeurs pour les quatre navires à pas variable : `ferry_215`, `ferry_158`, `ferry_180`, `roulier_199` (les trois derniers, sorties d'`estimer_navire` d'après le ferry de 215 m).
    - **Mode manœuvre :** régime constant, le levier donne le pas.
    - Programme normal de pas en avant et décharge de 30 s au moins en mode combiné seulement ; vitesse hydraulique seule en arrière et en urgence (levier de ≥ +0,5 à ≤ −0,5 en 5 s au plus, en un ordre ou levier glissé ; fenêtre ESTIME).
    - En mode manœuvre, vitesse hydraulique seule dans les deux sens (décision d'ETDEL, 11/11/2026 : mêmes vitesses en avant et en arrière). Un changement de mode pendant une course change la vitesse du pas dès le pas de calcul suivant, jamais sa position.
    - Enveloppe de charge (programme, pente d'urgence) en mode combiné seulement ; en mode manœuvre, limiteur de charge seul, sans programme ni pente (décision d'ETDEL, 15/11/2026 : prise de charge trop lente ; pleine puissance en une quinzaine de secondes au lieu de 7 min) ; régulation de charge par le couple disponible.
    - Mise en drapeau et sortie du drapeau en 90 s.
- **Survitesse :** le régulateur du moteur ramène l'arbre aux vitesses normales ; l'automate du pas est indépendant et n'agit pas sur la survitesse (mesure ETDEL). Cas typique : réduction du pas en route. Le couple d'hélice au pas nul en route est faible et positif (Hawdon, Carlton et Leathard 1976, hélice à pas variable n° 120, fig. 4 et 12), si bien que l'eau n'emballe pas l'arbre : régime tenu sous 104 % sur le ferry de 215 m.
- **Plage critique de régime :** aucune, faute de valeur publiée pour ces machines (ESTIME, `docs/recherches/j4_arriere_basse_vitesse.md` § 8.2). Contrôle de la forme ESTIME du limiteur de couple : au moins 1,1 fois le couple de l'hélice au point fixe sous 60 % du régime, marge exigée par Everllence pour franchir une plage critique.
- **Table transmetteur → régime ou pas,** par navire (crans avant et arrière, positions de levier) : données dans `navire.toml` (§ 8).

### 5.5 Safrans et appareil à gouverner (`safrans.py`)
- **MMG (2015, éq. 18 à 25) :** vitesse d'entrée dans le flux de l'hélice (u_R par la forme développée, définie au point fixe), angle effectif, effort normal, interactions coque-safran t_R, a_H, x_H, γ_R, ℓ′_R, ε, κ.
- **Safran unique équivalent** (ferry d'Hiroshima, `[safran_equivalent]`, Okuda 2021) : F_N = 2 × ½ρA_R·U_R²·f_α·sin α_R, avec J_P, K_T et u_P moyennés sur les deux hélices et un seul γ_R.
  - Cal.(2) : a_H = a_H0 + a_Hβ·|β| et x′_H = x′_H0 + x′_Hβ·|β|, bornés au domaine des essais captifs.
  - Cal.(1) : a_H et x′_H constants.
- **Safrans séparés** (Ferry 215 m, navires « bi ») : on applique les coefficients du safran équivalent safran par safran (ESTIME), et on retrouve le safran équivalent quand les deux bords sont égaux.
  - Chaque u_R est tiré de son hélice.
  - Le bras de levier géométrique y_R·(1 − t_R)·F_N·sin δ s'ajoute.
  - Chaque safran suit son ordre de barre.
- **Volet** (ESTIME, aucune formule publiée vérifiée) : α_eff = α_R + τ_eff·k_F·δ et F_N ∝ sin(min(|α_eff|, α_s)). τ_eff est un paramètre de calage, au plus 0,586 (plaque mince). Le gain du volet n'agit que sur l'eau venant de l'avant.
- **Décrochage :** plafond de l'effort normal au-delà de α_s (`alpha_decrochage_deg`).
  - KVLCC2 : 35° (ESTIME, borne des essais MMG).
  - Navires à volet : valeur propre.
- **Grande dérive et marche arrière** (même poids w que la coque) :
  - entrée transversale en U·sin β = −v_m ;
  - a_H constant jusqu'à 60° de dérive, puis nul à 90° (Okuda et al. 2023) ;
  - navire culant : α_R par atan2 et effort en u_R·|u_R| ;
  - hélice en arrière : vitesse d'entrée de Kitagawa et Tsukada (2024) et interactions de Kitagawa 2015 pour J_P < −1.

  Au-delà de 45° de dérive, le safran n'est qu'un ordre de grandeur.
- **Types :** classique, ou à volet haute portance (type Becker). Angle de barre maximal par navire, jusqu'à 45° pour les safrans à volet.
- **Appareil à gouverner :** la barre réelle (actionneur) rejoint l'ordre par une saturation de vitesse suivie d'une zone linéaire étroite. La loi est continue, sans dépassement.
  - SOLAS II-1/29 : de 35° d'un bord à 30° de l'autre en 28 s au plus, soit 2,32 °/s au moins.
  - La vitesse de barre est donnée par navire (KVLCC2 : 2,34 °/s, annexe A).
  - Ni pompes ni pannes de l'appareil à gouverner.

### 5.6 Propulseurs latéraux (`propulseurs_lateraux.py`)
- **Efforts** (Yasukawa et al. 2011, éq. 19 ; même forme chez Okuda et al. 2024, éq. 2) :
  - Y_B = T·f_Y(Fn) et N_B = x_B·T·f_N(Fn) ;
  - X_B = |T|·f_X(Fn)·u/U : la traînée du jet, quel que soit le sens de poussée, orientée contre le mouvement (ESTIME hors de la route droite) ;
  - f_X, f_Y, f_N sont donnés par points dans `navire.toml` (par défaut, courbes du ferry de 155 m de Yasukawa 2011), interpolés et tenus au-delà du dernier point.
- **Interaction avec la coque :** contenue dans f_X, f_Y, f_N. Le courant agit par Fn (vitesse relative à l'eau). En 4DDL, le moment de roulis vaut K_T = −z_T·Y_T.
- **Poussée :** T = T_max·ν·|ν|, avec ν la fraction réelle du régime (actionneur). ν rejoint l'ordre (−1 à +1, > 0 pousse l'étrave sur tribord) à vitesse 1/t_m, avec une zone linéaire de fin de rampe. T_max est l'effort latéral navire stoppé, donné par navire (ESTIME pour les navires estimés).
- **Mise en service :** propulseurs en service au choix ; un propulseur hors service a un ordre nul.
- **Alimentation dans un mode** (`[machine.dynamique] propulseurs_mode_requis`). Ferry 215 m : mode manœuvre, parce que les générateurs attelés ne produisent qu'au régime constant de ce mode (mesure ETDEL).
  - Les propulseurs sont alimentés dès qu'une ligne au moins est dans le mode requis, et coupés quand plus aucune ligne n'y est.
  - Sans alimentation, l'ordre effectif est nul et les propulseurs en service sont déclenchés : aucun ne reste ni ne se met en service (mise en service sans effet), et leur régime redescend avec sa montée habituelle.
  - Au retour de l'alimentation, ils restent arrêtés jusqu'à ce qu'on les remette en service : le mode manœuvre permet de les allumer, il ne les allume pas (`commandes.regle_service_propulseurs`).
  - Sur un tel navire, aucun propulseur n'est en service au départ d'un exercice.
- **Non modélisés :** gîte, petits fonds (tableau 6 d'Okuda 2024), interaction entre propulseurs voisins.

### 5.7 Vent (`vent.py`, `environnement/rafales.py`)
- **Efforts :** X_W, Y_W, N_W et moment de gîte K_W par la méthode de Fujiwara, Ueno et Ikeda (2005) : modèles de composantes, tableau 3, relus contre l'ITTC 7.5-04-01-01.1.
  - C_X est interpolé linéairement entre 80 et 100° de vent apparent.
  - M_W = 0.
  - La section `[vent]` de chaque navire donne L_OA, A_F, A_L, A_OD, C, H_C, H_BR et x_milieu_L_OA. Pour les navires estimés, les surfaces sont mesurées sur le modèle 3D (§ 5.15).
- **Vent apparent :** vent vrai moins vitesse fond du navire, au point O, dans le repère navire.
  - Navire droit : roulis et assiette sont négligés.
  - Le vent à 10 m s'applique à toute la hauteur, sans profil vertical (ESTIME).
  - ρ_air = 1,225 kg/m³ (atmosphère type).
  - Sans vent vrai, le navire en route subit sa propre résistance de l'air.
- **Vent vrai :** vent moyen réglé, uniforme. Un réglage s'applique sur 60 s de temps simulé, par interpolation des vecteurs. Dans une zone de l'instructeur qui règle le sien, c'est celui de la zone qui s'applique (§ 5.8). La **rafale** du navire s'y ajoute.
- **Rafales :**
  - **Spectres :** forme du spectre NPD (ISO 19901-1, DNV-RP-C205) pour la composante longitudinale ; Kaimal (CEI 61400-1), avec σ_v = 0,8·σ_u, pour la composante latérale ; bande de 1/600 à 0,5 Hz.
  - **Niveau :** le niveau vient du **facteur de rafale** G (rafale de 3 s sur vent moyen de 10 min, définition de l'OMM).
    - Défaut : 1,23, mer ouverte (Harper, Kepert & Ginger 2008).
    - L'intensité de turbulence est déduite par la théorie du maximum de Davenport (1964).
  - **Génération :** 128 raies par composante, fréquences et phases tirées une fois par le générateur du navire (SeedSequence, § 4.8 ; Shinozuka & Deodatis 1991). C'est une fonction pure du temps, rejouée au bit près.
  - **Réglage :** le facteur est réglable (rampe de 60 s) et une zone de l'instructeur peut fixer le sien. L'anémomètre mesure la rafale (§ 6.2).
- **Non modélisés :**
  - direction moyenne variable (seule la rafale latérale fait varier la direction instantanée, d'environ 4° d'écart type en mer) ;
  - corrélation spatiale entre navires ;
  - profil vertical ;
  - grains ;
  - effet de la gîte sur le vent.

### 5.8 Courant, marée et eau (`environnement/champs.py`)
- **Fournisseur d'environnement** (`EnvironnementZone`) : fonction pure du numéro du pas et de l'état (§ 4.5). Il donne pour chaque navire :
  - les hauteurs d'eau aux cinq points de carène (avant, arrière, milieu, flancs) et aux 77 points du profil de berge (§ 5.9), la marée étant prise au milieu du navire pour tous ces points ;
  - le courant aux trois points de coque (avant, milieu, arrière) ;
  - le vent et la rafale (§ 5.7) ;
  - la masse volumique de l'eau.

  Sans marée variable, sans zone, sans rafale et sans eau de densité variable, le calcul est celui du fournisseur uniforme au bit près.
- **Zones de l'instructeur** (vent, courant, visibilité, facteur de rafale), rangées dans le scénario, réglées en préparation ou en direct (rampe de 60 s), journalisées et rejouées (§ 10.2).
  - Le poids d'une zone est son intensité multipliée par un raccord linéaire sur sa bordure intérieure (500 m par défaut, ESTIME).
  - Les zones se composent dans leur ordre : v ← v + w·(v_zone − v), sur les vecteurs (vent, courant), sur le facteur de rafale, et pour la visibilité sur le coefficient d'extinction σ = −ln 0,05 / V (Koschmieder, seuil de contraste de 5 % de l'OMM).
  - C'est la position du milieu du navire qui décide.
- **Fond, livré par le monde (§ 7.12.1 ; niveaux : À faire 0.28.0 ; livrables : À faire 0.29.0) :**
  - **pied des ouvrages (zone du monde ; ETDEL, 15/11/2026)** : dans un carré de la grille qui mêle des mailles au-dessus de la PM95 (la terre, critère de « à terre ») et des mailles en eau, un point du côté de l'eau est interpolé sur les seules mailles en eau (poids bilinéaires renormalisés), et l'on garde le plus profond de cette valeur et de la valeur brute ; un quai, une digue ou un enrochement est donc un mur vertical à l'isoligne PM95, sans talus ; le fond n'est jamais rendu moins profond ; « à terre », la carte et la zone d'essai ne changent pas ;
  - **faces de quai (zone du monde)** : les traits SLCONS de quai des cellules S-57 de la zone (CATSLC 6, 15, 16 ; un objet porté par plusieurs cellules est pris dans la plus grande échelle) sont des ouvrages de contact nus (§ 5.10) ; côté terre décidé sur la grille (±0,25 m, puis ± le pas de la grille, puis vote de la polyligne ; une face indécise est écartée et signalée) ; la terre est prise sur le pas de la grille derrière la face ; môles, appontements, brise-lames, enrochements et rampes ne sont pas des ouvrages de contact ;
  - **pied des faces de quai (zone du monde ; ETDEL, 27/11/2026, choix B ; `environnement/champs.py`)** :
    - un point de carène lu à terre (cote sous `cote_terre`), à moins d'un pas de la grille d'une face de quai (le pas du niveau le plus fin qui répond au point, la bande étant bornée à la profondeur de la face), au droit du segment et d'un côté ou de l'autre, prend la hauteur d'eau lue à un pas devant la face, côté eau ;
    - la règle ne joue pas si ce point-là est lui-même à terre (angle rentrant) ; le fond n'est jamais rendu moins profond (on garde la plus profonde de la valeur brute et de la valeur corrigée) ;
    - près d'une face de quai, le mur que lit le fond est donc la face, et non l'isoligne PM95 qui en déborde de quelques décimètres ;
    - « à terre », la carte, la pose à quai (`controler_position`), le profil de berge et les autres ouvrages (portes d'écluse comprises) ne changent pas ; aucune double correction si la grille est déjà en eau au pied de la face (choix C, à venir chez Monde) ;
    - même règle pour le trafic et le navire joué ; sans zone du monde (zone d'essai) : tableau identique au bit près ;
  - niveaux : NM, zéro du monde (cotes du fond et des ouvrages) ; ZH, BM du coefficient 120 (sondes de la carte) ;
  - grilles des fonds par tuile de la pyramide du monde, au pas de leur niveau, la plus fine présente à un point l'emportant (§ 7.3.6, § 7.5.2 ; float32 brut, en-tête JSON) ;
  - hauteur d'eau d'un point = `profondeur(x, y, t)` du module du monde (hauteur de marée moins cote du fond), au moins 0. La physique, le sondeur et la vue voient cette hauteur ; la carte garde ses sondes au ZH ;
  - obstacles ponctuels (`obstacles.json`), testés en plus de la grille : § 5.10.
- **Marée (À faire 0.28.0) :** `maree(x, y, t, regime_ou_coef, heure_pm)` du module du monde donne la hauteur et le courant (u, v).
  - Deux régimes précalculés pour toute la Manche à partir de Copernicus Marine NW Shelf (NWSHELF_ANALYSISFORECAST_PHY_004_013) : vives-eaux (VE, coefficient 95) et mortes-eaux (ME, coefficient 45). En chaque point de grille : fondamentale et ses cinq premières harmoniques (§ 7.7.1), pour la hauteur et les deux composantes du courant ; cycle de 12 h 25, raccord de boucle exact par construction.
  - Coefficient : interpolation linéaire entre 45 et 95 sur les amplitudes complexes, extrapolée de 20 à 120.
  - Temps en heure-marée depuis la PM de Brest ; l'instructeur fixe l'instant (date et heure) d'une PM au port de référence, Le Havre, d'où la phase ; la marée suit l'heure de l'exercice, changée à chaud comprise (ETDEL, 16/12/2026 ; § 10.2). Coefficient et instant de PM sont des réglages de l'exercice, journalisés et rejoués (§ 10.2) : `[environnement]` du scénario, `maree_coefficient` (20 à 120 ; défaut 95, VE) et `maree_pm` (ISO 8601). Scénarios antérieurs, toujours lus : `maree_port` (port de `maree/ports.json`, défaut Brest) et `maree_pm_h` (heure de sa PM, en heures depuis le début de l'exercice, défaut 0). Un scénario qui écrit `maree_m` garde sa marée fixe.
  - Aucune date : la même marée revient toutes les 12 h 25 (limites : § 7.7.5).
  - **Moteur** (`environnement/maree_monde.py`, `pytheas/commun/maree.py` ; chantier `maree_monde`, 21/11/2026) : en un point, dans l'ordre, la mer (bilinéaire de la grille de 1 500 m), le cours d'eau dans son couloir (loi de ses nœuds, raccordée à la mer sur son premier segment), les masques de courant, puis le plan d'eau à régime propre ; fichiers `maree/` du monde (§ 7.12.1), refusés avec leur motif s'ils sont faux ou incomplets.
  - **Cours d'eau** (`maree/fleuves.json`, § 7.12.1) : seule la partie simulée a des nœuds sur l'axe (§ 7.5.2) ; amplitude et phase interpolées à part entre deux nœuds, niveau moyen propre compris (rang 0) ; courant le long de l'axe ; au plus 90° de phase entre nœuds voisins sur chaque terme de plus de 1 cm, vérifié au lancement. Le décor suit la marée de la grille, sans courant propre.
- **Courant :** courant de marée, atténué par les masques du monde (bassins, abri des digues : `plans_eau.json`), plus courant réglé (uniforme, rampe de 60 s, ou celui de la zone de l'instructeur qui règle le sien).
  - **Courant traversier :** les efforts hydrodynamiques prennent le courant aux trois points de la coque (avant, milieu, arrière), pour le cas de l'avant déjà en eau calme et de l'arrière encore porté aux musoirs ; l'invariance en courant uniforme (§ 5.2) est gardée, et le banc le vérifie (À faire 0.28.0 et 0.29.0 ; Questions ouvertes, 1).
- **Plans d'eau à régime propre** (`plans_eau.json` : polygone et régime marée, niveau fixe ou écluse ; masques d'atténuation du courant, facteur de 0 à 1 et raccord linéaire sur leur bordure ; format au § 7.12.1) ; courant de marée nul dans un plan d'eau à niveau fixe ou derrière une écluse :
  - une écluse est ouverte tant que la marée est à moins de 50 cm sous la PM, fermée sinon ; le bassin est tenu à PM − 50 cm, jamais rempli ni vidé : aucun modèle de manœuvre d'écluse ;
  - les durées d'ouverture découlent de la marée et se contrôlent par essai, sans jamais être codées en dur ;
  - **ouvrages, décisions d'ETDEL du 14/11/2026** (premier cas : sas Quinette de Rochemont et bassins Bellot et de l'Eure, maître `port_2000` ; étude : `.claude/taches/journal/ecluse_plans_eau_etude.md`) : une porte a **deux poses fixes, ouverte ou fermée, commutées sans animation** ; fermée, c'est **un contact qui arrête le navire** ; **signaux du mât** (« SS (INT) » au plan du SHOM, signaux internationaux de trafic portuaire) : **trois feux rouges écluse fermée, trois feux verts écluse ouverte** ; **sondes du bassin au zéro du port** (un port, un zéro, § 7.3.4), pas de référence propre ; une forme de radoub est du décor, porte fermée en tout temps ; réalisation après le gel 1 de `port_2000` (préalable : marée VE et ME dans Pytheas).
  - **porte d'écluse, décisions du 24/11/2026 (étude : `.claude/taches/journal/etude_porte_ecluse.md`)** :
    - **état dérivé** (orchestrateur général, par délégation d'ETDEL) : une porte est ouverte tant que le bassin ou le sas suit la marée, fermée tant qu'il est tenu ; l'instructeur peut la forcer fermée, jamais ouverte ; aucune marche de niveau à travers une porte ouverte ;
    - **une seule règle pour tous les sas et portes, Quinette compris (ETDEL, 24/11/2026)** : « On garde pour tous les sas et portes comme unique règle les 50 cm » ; porte ouverte tant que la marée dépasse PM − 0,50 m, valeur d'ETDEL, non plus une estimation. Écart au réel connu et accepté : le *Guide du port du Havre* (HAROPA, 2016, p. 34) donne Quinette toutes portes ouvertes de PM − 2 h à PM + 15 min ;
    - **cote d'un plan tenu (orchestrateur général, par délégation d'ETDEL, 24/11/2026)** : un plan tenu prend sa cote (PM − 0,50 m) à la porte mer sur la mer atteinte en franchissant le moins de portes par le graphe des « entre » ; à égalité, la porte au plus petit identifiant ; une porte mer sur un fleuve ne sert que si aucune porte sur la mer n'est atteignable. Ses autres portes suivent la règle unique des 50 cm face à cette cote : ouvertes quand le niveau en face est au-dessus de la cote tenue, sans fenêtre propre au lieu. Limites connues et acceptées : le niveau réel des bassins est tenu par le port ; à égalité (Bellot, sas Vétillart), les portes départagées sont dans le même port, PM égales à quelques cm et secondes près (ESTIME) ;
    - **données** : les portes viennent de `[[portes]]` des fiches de maître (`id`, `segment`, `entre`, `mats`), le sas étant un plan d'eau à part, et le contour d'un plan de `zone` uni à `prolongement` s'il existe (canal de Tancarville, HBF-PLANS-0001) ; niveaux des plans faits (plans_eau.json depuis les fiches, 25/11/2026) ;
    - **état des portes, décisions du 25/11/2026 (orchestrateur général, par délégation d'ETDEL)** : une porte est ouverte si tout plan tenu de ses côtés a sa marée libre, à sa porte de référence, strictement au-dessus de sa cote, et si l'instructeur ne l'a pas forcée fermée ; la même règle pour toutes, portes sur un fleuve comprises. Écart connu et accepté : à Tancarville (HBF-PORTE-0005 et 0006), la Seine et le plan tenu à la cote de François Ier diffèrent de 25 cm au plus porte ouverte (mesuré au moteur, coefficients 45 et 95), contre « aucune marche à travers une porte ouverte ». Le forçage ne touche que le contact et les feux, jamais les niveaux : derrière une porte mer forcée fermée, le bassin suit encore la marée (limite connue ; aucun état dépendant du chemin). Contact d'une porte fermée et feux des mâts : seulement quand la porte est visible en cabine (modèles ouverte et fermée, mâts) ; figeage d'une porte qui se ferme sur une coque : règle du quai (0,4 m/s), avec l'essai « porte qui se ferme sur un navire à l'arrêt ». D'abord : livraison des portes, état et forçage, protocole, poste instructeur ;
    - **forçage, contact et feux (27/11/2026, orchestrateur général par délégation d'ETDEL ; Pytheas 7358789, Phileas ac35408)** :
      - état : une porte est ouverte si la marée l'ouvre et si elle n'est pas forcée ; un seul calcul pour les champs, le contact et la cabine (`maree_monde.portes_effectives`) ;
      - forçage : fermée seulement, par l'instructeur, en séance, en préparation ou par le scénario (`[environnement] portes_forcees`). Il est porté par le monde du serveur, appliqué au début du pas, journalisé avec son numéro, mis dans l'instantané et rejoué ; il ne touche jamais les niveaux d'eau ;
      - visibilité : clé `"cabine": true` par porte dans `plans_eau.json`, posée par Monde à la livraison du modèle 3D. Une porte non visible n'a ni contact ni place dans `monde.portes_fermees` ; elle reste dans les champs de l'instructeur ;
      - contact d'une porte fermée visible : deux faces d'ouvrage décalées de ±e/2, chacune portant e/2, avec la raideur du quai nu ; au-delà de 0,4 m/s, figeage (règle du quai). Un navire sous une porte qui se ferme ne suit que cette règle ;
      - épaisseur e : clé `"epaisseur"` (m) livrée par Monde, sinon `EPAISSEUR_PORTE` = 1 m `# ESTIME` (ordre de grandeur d'une porte busquée en acier). Écart connu : une épaisseur livrée mince pourrait être traversée sous 0,4 m/s ;
      - écart connu jusqu'au jalon Amarrage (J15) : le contact se fait en un point par face, pour les portes comme pour les quais. Un navire à l'arrêt en travers, quand la porte se ferme sur lui, pivote de 5,3° et se déplace de 0,86 m en 60 s à 0,1 °/s, sans divergence ni vitesse au-delà de 0,4 m/s ;
      - feux des mâts : la cabine déduit 3 rouges ou 3 verts de `monde.portes_fermees` ; le rendu vient avec les modèles ;
      - rejeu : un journal qui a perdu des écritures (`erreur_journaux`) est annoncé en tête du compte rendu du rejeu. À faire : le dire aussi dans `serveur.log` et au poste instructeur.
    - **pour plus tard, non codés** : sassement automatique (durée sans source) et cycle VHF, dans « À faire ».
- **Marée figeable (À faire 0.30.0) :** l'instructeur règle et fige le niveau d'eau ; journalisé et rejoué, il est vu par la physique, les instruments et la vue 3D. Niveau figé dans la fenêtre d'une écluse : elle reste ouverte sans limite.
- **Zone d'essai :** sans courant de marée ; marée fixe (nulle) par défaut ; un `[maree]` de zone autre que « fixe » est refusé avec son motif (code de J12 retiré, `chantier/maree_j12` 5bd466d, 24/11/2026). Un scénario qui écrit `maree_m` garde sa marée fixe.
- **Eau :** masse volumique de la zone, ou interpolée entre des points déclarés (`[[eau.masses_volumiques]]` de `zone.toml` ; par endroit dans le monde : à définir avec le premier monde, § 7.12.5), tirée en estuaire des salinités publiées par l'équation d'état UNESCO/EOS-80.
  - L'enfoncement en eau moins dense, ΔT = d·(C_b/C_wp)·(ρ_zone/ρ − 1) avec C_wp ≈ (1 + 2·C_b)/3 (ESTIME, Schneekluth & Bertram 1998), est compté comme une baisse de la hauteur d'eau sous le navire.

### 5.9 Petits fonds, squat, berges

#### Petits fonds (`petits_fonds.py`, `docs/recherches/j5_petits_fonds_squat.md`)
- **Module `petits_fonds`, premier du registre :** il ne produit aucun effort et publie dans `ctx` les facteurs que lisent les hélices et la coque. En petits fonds, le navire tient mieux sa route et tourne plus difficilement. Les corrections s'appliquent à tout navire, car aux postes h/T peut descendre sous 2 à basse mer.
- **Profondeur :** moyenne des hauteurs d'eau aux cinq points de carène, rapportée au tirant d'eau statique. Le squat n'y entre pas, car les essais captifs sous-jacents sont faits à enfoncement libre.
- **Méthode, la même pour tous les navires :**
  - Kijima & Nakiri (1990) pour Y′_v et N′_r ;
  - Ankudinov et al. (1990) pour N′_v, Y′_r, X′_vr, X′_rr et les dérivées non linéaires (compilation de Taimuri et al. 2020, tableau 7) ;
  - Amin & Hasegawa (2010) pour le sillage et la succion ;
  - perte de vitesse de Lackenby (forme ITTC) pour la résistance ;
  - C_D de la coque basse vitesse corrigé comme Y′_v (ESTIME).
  - Les polynômes de Kijima pour Y′_r, N′_vvr et N′_vrr sont écartés : hors domaine pour les ferries, ils ne reviennent pas à 1 en eau profonde.
  - Ne sont pas corrigés : γ_R, les interactions coque-safran et les masses ajoutées (constantes dans l'intégrateur).
- **Domaine (ESTIME) :**
  - sous h/T = 1,2, les facteurs sont tenus à leur valeur de 1,2 ;
  - de 1,2 à 3, les formules s'appliquent telles quelles ;
  - de 3 à 4, raccord lissé ;
  - au-delà de 4, aucune correction.

  Chaque facteur est en outre borné au domaine de sa formule : aucune source ouverte ne publie ces domaines (ni Taimuri et al. 2020, ni les originaux accessibles), les bornes sont donc ESTIME, prises sur l'étendue des carènes de commerce conventionnelles (L/B de 5 à 8) des fiches validées, arrondie vers l'extérieur : T/Lpp de 0,03 à 0,07 (N′_r de Kijima), C_b·B/T de 2,0 à 2,7 (Y′_v de Kijima), C_b·L/T de 11 à 21 (sillage), C_b·L/B de 3,0 à 6,5 (succion) ; le facteur de 1 − t_P est rapporté à sa valeur en eau profonde, pour un effet nul en eau libre (`petits_fonds.py`).

  En eau profonde (hauteurs infinies ou h/T ≥ 4), le calcul est identique au bit près au calcul sans module (empreintes J1 et J4).
- **Résultats du banc :**
  - KVLCC2 à Fn = 0,0647 (conditions SIMMAN en petits fonds) : D_T/L passe de 3,59 à 3,78 puis 7,09 (bâbord ; h/T ∞, 1,5, 1,2), et le premier dépassement du zig-zag 20°/5° de 3,6° à 2,2° à h/T = 1,2 ;
  - maquette du ferry d'Hiroshima à h/d = 1,5 et 1,2 : giration à ±10 % du calcul d'Okuda et al. (2021), sans aucun coefficient de leur jeu en petits fonds ;
  - vitesse à régime constant trop basse (résistance de Lackenby) : écart consigné E5-5 (§ 5.13).

#### Squat
- **Barrass :** S_max = K·C_b·V²/100, avec K = 5,74·S^0,76 borné à [1, 2] et S = T/(8h) (chenal non restreint).
  - Squat à l'avant si C_b > 0,7, à l'arrière sinon.
  - Valeur atténuée de h/T = 1,4 à 3 (ESTIME).
  - Fn_h est publié : au-delà de 0,7 environ, aucune formule ne vaut.
- **Grandeurs calculées** (`petits_fonds.grandeurs_fond`) : sonde au milieu, hauteur sous quille `hsq` (plus petite hauteur d'eau aux points de carène, moins le tirant d'eau et le squat) et squat.
  - Le flux `etat` (poste instructeur, tout-en-un, labo) publie `hsq` et `sondes` (distance au fond des deux transducteurs du sondeur, squat compris). La sonde au milieu et le squat ne sont publiés à aucun flux (cabines : § 6.2).
  - Une hauteur sous quille négative donne l'alerte `echouage`, et le navire est figé (§ 5.10).
- **Squat dynamique** par le pilonnement et le tangage : À faire 0.33.0.

#### Effet de berge (`berge.py`, `docs/recherches/j12_environnement.md` § 4)
- **Formulation :** Norrbin (1974), lue dans Vantorre et al. (2003) : Y = ρ·C_B·B·T·u²·η·[0,0926 + 0,372·(T/h)²] et N = −ρ·C_B·L·B·T·u²·η·[0,0025 + 0,0755·(T/h)²]. L'effort attire l'arrière vers la berge et écarte l'avant (succion de l'arrière, abattée de l'avant).
- **Profil :** 77 hauteurs d'eau en travers du maître-couple, marée comprise.
  - La distance à la berge est celle de la hauteur T/2 (mi-tirant d'eau : Ch'ng et al. 1993, Vantorre 2003).
  - Deux berges se superposent : η = B·(φ_t/y_t − φ_b/y_b), nul au milieu d'un chenal symétrique.
  - La largeur d'influence vaut y_infl = B·(5·Fr_h + 5) (Lataire & Vantorre 2008), avec un raccord continu de 0,8 à 1·y_infl.
  - h est la moyenne en travers, chaque hauteur étant bornée à 3·T.
- **Domaine signalé :** h/T < 1,1 (inversion non représentée), Fr_h > 0,84, marche arrière, berge sous la coque.
- **Eau libre :** nul au bit près (profil absent, aucune berge à portée, u = 0).
- **Validation contre Lataire (2015, tableau 5) :** les signes et le classement des pentes sont conformes. Norrbin surestime la force (×1,7 au mur) et sous-estime le moment (×0,46). L'écart est consigné, sans retouche (Questions ouvertes, 3).
- **Hors du modèle :**
  - berges noyées plus profondes que T/2 ;
  - effet de l'hélice ;
  - force longitudinale ;
  - transitoires au bout d'un quai ou à l'entrée d'un bassin (profil au seul maître-couple) ;
  - dérive et vitesse de lacet du navire ;
  - interaction navire-navire (§ 5.12).

  L'effet de berge et la succion entre navires sont des efforts hydrodynamiques, pas des contacts.

### 5.10 Contacts (`physique/contact.py`, `serveur/contacts.py`)
Note de construction : `docs/recherches/j6a_contacts_accostage.md`.
- **Principe :** aucun modèle d'avarie (brèche, envahissement, échouage qui pivote, déséchouement). Un contact qui abîmerait réellement le navire **fige ce navire**, comme on arrête l'exercice sur un vrai simulateur. Seuls les contacts sans dégât sont simulés.
- **Géométrie :**
  - coque : contour convexe de 13 sommets (celui de la carte), à l'échelle de L_OA et de B, tableau à ±0,30·B ;
  - fiche avec `[contact] demi_largeur_tableau` w (§ 8.1) : tableau en (−0,50·L_OA ; ±w), hanche en (−0,46·L_OA ; ±h), h placée entre la corde fin du flanc (−0,38 ; 0,50·B) – tableau et le flanc (0,50·B) dans la proportion de la hanche générique (0,43·B entre sa corde 0,367·B et 0,50·B, λ = 0,475) ; contour convexe pour 0 < w/B < 0,5 (refus sinon). Sans la clé, contour générique au bit près. Les séances enregistrées avant ce changement où le ferry de 215 m ou le roulier de 199 m touchent par l'arrière ne se rejouent plus au bit près (le contour fait partie du calcul) ;
  - ouvrages du monde (faces : traits de quai des cellules, § 5.8 ; défenses : à définir avec le premier monde, § 7.12.5 ; zone d'essai : `[[ouvrages]]` de `zone.toml`), découpés en faces orientées vers l'eau : défenses (axe, demi-épaisseur), quais (arête, terre derrière), ducs-d'Albe (contour fermé) ;
  - obstacles ponctuels du monde (`obstacles.json` : épaves, roches, obstructions ; position, rayon, cote, découvrant ou non), testés en plus de la grille contre le contour de la coque, que les cinq points de carène manqueraient (À faire 0.29.0) ;
  - bouées : disque de 1,5 m ;
  - pénétration par découpage de la coque à la bande de chaque face, abordage par axes séparateurs ;
  - obstacles proches cherchés dans un index à mailles de 500 m.
- **Défenses** (module `contacts`, dernier du registre) :
  - ressort linéaire équivalent en énergie, k = 2·E_nom/δ_nom² ;
  - amortissement ζ = 0,15 ;
  - frottement régularisé μ·F_n·tanh(v_t/0,05 m/s), μ = 0,2 ;
  - efforts dans le plan seulement.

  Fiche de chaque défense : `energie_kJ`, `ecrasement_m`, `frottement` ; à défaut, 400 kJ, 70 % de la saillie et 0,2 (ESTIME, PIANC 2002).
- **Ouvrage nu :** contact de pénalité (période propre de 4 s, ζ = 0,3, μ = 0,3). La raideur de toute défense est bornée pour rester intégrable au pas de 20 ms. Loin du port, le module rend −0,0 : le calcul reste identique au bit près.
- **Figeage, examiné au début de chaque pas** sur l'état de début de pas, dans un ordre fixe. Causes, par priorité :
  1. **abordage** : tout contact entre deux navires fige les deux, joués ou trafic ;
  2. **ouvrage** sans défense touché au-dessus de 0,4 m/s de vitesse normale (valeur d'ETDEL du 15/11/2026) ;
  3. **défense** chargée au-delà de son énergie nominale (½·k·δ² > E_nom).

     Le critère est en énergie et non en vitesse : à vitesse égale, le KVLCC2 arrive avec près de quinze fois l'énergie du ferry de 215 m.
  4. **échouage**, à toute vitesse : hauteur sous quille publiée moins ½·B·|sin φ| < 0, ou obstacle ponctuel dont le sommet dépasse la quille dans le contour de la coque. Une terre a une hauteur d'eau nulle.
- **Bouée heurtée :** la simulation continue. L'événement est journalisé, sans effet sur le navire ni sur la bouée.
- **Navire figé :** seul ce navire s'arrête, le reste du monde continue.
  - Il garde sa position et son cap, vitesses nulles (`discrets["fige"]` = cause, objet, pas, position, vitesse normale, énergie).
  - Il sort de l'intégration (actionneurs compris), et ses ordres sont ignorés.
  - Il reste un obstacle (radar, AIS, contacts).
  - Son poste affiche la cause (champ `fige` de l'état publié).
  - Les événements `contact` vont dans `anomalies.jsonl`.
- **Un exercice dont un navire est au contact au départ est refusé** (une bouée touchée est admise).
- **Reprise :**
  - libération par l'instructeur (`Monde.liberer`, journalisée et rejouée), avec remise à zéro des ordres. La **règle de dégagement** s'applique : un contact présent à la libération ne refige pas tant qu'il n'a pas cessé, mais un nouveau contact refige ;
  - déplacement du navire par l'instructeur, en pause ou non (§ 10.2) ;
  - retour arrière à un état de contrôle, rejoué au bit près (§ 10.3 ; À faire 0.37.0) ;
  - nouveau lancement du scénario.

### 5.11 Mouillage et manœuvres sur ancre (`mouillage.py`)
Le mouillage fait partie du cœur de la physique : mouillage au large, évitage sur ancre, ancre en drague pour tenir l'avant ou tourner dans un bassin, appareillage. Le module est réservé dans le registre (À faire 0.34.0).
- **Ancre :** masse, type (pouvoir de tenue selon le type et la nature du fond), position de l'écubier ; un ou deux bords.
- **Chaîne :**
  - masse linéique, longueur par bord en maillons, **longueur du maillon en paramètre** de `navire.toml` (27,5 m par défaut), marques ;
  - **modèle en chaînette** avec contact sur le fond : tension à l'écubier, longueur posée, angle de la chaîne (« à pic », « long », « dans l'axe », « par le travers ») ;
  - efforts transmis au navire en X, Y, N (et Z, K, M en 6DDL).
- **Comportement de l'ancre :** chute, prise, tenue, **dérapage** (ancre qui chasse) au-delà de la capacité de tenue, décrochage au virage, ancre en drague (frottement contrôlé avec peu de chaîne).
- **Guindeau :** filer en chute libre avec frein, filer moteur, virer (vitesse et effort limités), frein et stoppeur, rupture possible en cas d'effort excessif.
- **Nature du fond :** propriété du monde (sable, vase, roche, gravier…), avec une valeur par défaut et des polygones ; sa livraison est à définir avec le premier monde (§ 7.12.5). Elle règle la tenue.
- **Grandeurs publiées pour l'affichage :** cercle d'évitage, position de l'ancre, longueur filée, tension, direction de la chaîne, alarme de dérapage.
- **État :** variables continues (chaîne filée, position de l'ancre) dans `actionneurs`, états discrets (crochée, frein) dans `discrets` (§ 4.5).

### 5.12 Évolutions physiques ultérieures
Houle et 6DDL, amarrage, propulsion azimutale (remorqueur ASD), interactions navire-navire et remorqueurs : contenu et version dans À faire. La houle se règle indépendamment du vent, par l'instructeur : direction, hauteur, période (§ 10.2). Les termes du roulis non modélisés (§ 5.2 : courbe GZ, amortissement variable, ailerons stabilisateurs) s'ajoutent sans changer la structure.

### 5.13 Banc d'essais et validation (`pytheas/banc_essais/`)
- **Manœuvres scriptées sans affichage, en accéléré :**
  - essais OMI MSC.137(76) et MSC/Circ.1053 : giration à la barre maximale, giration initiale 10°, zig-zag 10/10 et 20/20, arrêt d'urgence ;
  - spirale directe et inverse (OMI MSC/Circ.1053, appendice 4 ; groupe `spirale`, tous les navires joués) : largeur de boucle au plus la largeur admise (§ 2.3.1), critère pour les navires de 100 m et plus, relevé en dessous ;
  - point d'autopropulsion ;
  - essais à basse vitesse : giration sur place, évitage aux propulseurs, marche arrière, crabe ;
  - lignes d'arbres : une ligne seule, l'autre en drapeau ;
  - vitesse et puissance ;
  - roulis ;
  - petits fonds ;
  - machine et air de lancement.
- **Commandes :**
  - `python -m pytheas.banc_essais --navire <nom> [--rapport] [--tracer]` ;
  - `--complet` pour tous les navires ;
  - `--essais` restreint à des groupes (`giration`, `arret`, `marche_arriere`, `machine`, `modes`, `evitage`, `basse_vitesse`, `roulis`, `petits_fonds`…).
- **Critères OMI** (navires de 100 m et plus ; eau profonde, pleine charge, sans assiette ; vitesse d'essai V ≥ 90 % de la vitesse à 85 % de la puissance maximale continue) :
  - giration : avance ≤ 4,5 L ; diamètre tactique ≤ 5 L ;
  - giration initiale : barre 10°, changement de cap de 10° obtenu en ≤ 2,5 L parcourues ;
  - zig-zag 10/10, 1er dépassement : ≤ 10° si L/V < 10 s ; ≤ 20° si L/V ≥ 30 s ; sinon ≤ (5 + 0,5·L/V)° ;
  - zig-zag 10/10, 2e dépassement : ≤ 25° si L/V < 10 s ; ≤ 40° si L/V ≥ 30 s ; sinon ≤ (17,5 + 0,75·L/V)° ;
  - zig-zag 20/20, 1er dépassement : ≤ 25° ;
  - arrêt d'urgence : course ≤ 15 L, jusqu'à 20 L pour un navire de grand déplacement (MSC.137(76) § 5.2.3).

  Un navire de moins de 100 m prend ces critères comme repère.
- **KVLCC2 :** le banc reproduit les **valeurs calculées publiées** par Yasukawa & Yoshimura (2015) à ±3 % et ±1° ; l'écart aux essais libres est consigné (annexe A).
- **Ferry d'Hiroshima** (maquette au 1/33,333, eau profonde, 0,713 m/s, 9,9 tr/s) : le banc reproduit le calcul publié d'Okuda et al. (2021) à ±3 % et ±1°, dans les deux variantes du safran équivalent.

  | Essai (barre à tribord) | Cal.(1) | Cal.(2) | Essai libre (pour mémoire, bassin de h/d ≤ 5,5) |
  |---|---|---|---|
  | Giration 35°, A_D/L | 2,96 | 2,98 | 3,05 |
  | Giration 35°, D_T/L | 3,05 | 3,11 | 2,96 |
  | Zig-zag 10/10, 1er / 2e dépassement | — | 3,5° / 4,5° | 5,5° / 7,9° |
  | Zig-zag 20/20, 1er dépassement | — | 9,6° | 12,1° |

  À l'échelle réelle (15,6 nœuds), ce sont les critères OMI qui s'appliquent. L'arrêt en crash à −15,2 tr/s (Okuda 2019S, tableau 6) donne x_s/L 5,28, y_s/L −0,07 et t_s 18,7 s en rotation extérieure, avec une tolérance de ±10 %.
- **Essais à basse vitesse et machine (E4-1 à E4-19)** :
  - continuité des efforts sur des balayages de n, u, β et U → 0 (aucun saut, aucun NaN) ;
  - non-régression J1 au bit près ;
  - navire stoppé dans un courant traversier ;
  - arrêts d'urgence (KVLCC2, maquette L7, ferry d'Hiroshima, Ferry 215 m, chalutier, navires estimés) ;
  - machine du KVLCC2 : moulinet, 12 lancements alternés, alarme, recharge, montée en charge ;
  - E4-18, prise de charge du mode combiné des quatre-temps à pas variable (`banc_essais/quatre_temps.py`, groupe `machine` des navires `pas_variable_dynamique`) : 5 critères par navire à ±10 % (convention E4-8) : 1 → 2 et 2 → 5 au prorata sur 35–48 % et 60–90 % de la charge, descente sur le pas, urgence, recul du pas ≤ 0,01 (ESTIME du banc), ordre au Stop en combinateur → point 2 (puissance ≥ 0,50) : 50 s ± 10 % (MaK VM 43 C 08.2012 § 2.4 p. 10 ; points ESTIME ; bande ±10 % : ESTIME, écart relatif entre les 45 s du guide M 43 C et les 50 s du guide VM 43 C 08.2012 § 2.4 (même famille de moteurs) ; aucune tolérance publiée par MaK ; une mesure de bord d'ETDEL la remplace).
  - E4-10 (Ferry 215 m, navire libre, groupes `modes` et `lignes` de `banc_essais/essais_j4.py`) : décharge minimale de 30 s (MaK VM 43 C 08.2012 § 2.4, appliquée à la course du pas, ESTIME), palier du combinateur tiré du programme de charge de la fiche (50 + 180 s, du point 1 à 1,0) + 3 tau_charge (ESTIME : 95 % de la course de l'enveloppe), soit 260 s pour le ferry de 215 m. C'est un essai mis en accord avec la loi sourcée ; l'ancien palier de 90 s ne passait que parce que l'enveloppe partait 0,18 trop haut (0,265 au lieu de 0,085 au Stop). Borne de régime ≥ 99 % inchangée ;
  - E4-17, montée en allure des sept deux-temps d'après le tableau 5-2 (`banc_essais/deux_temps.py`, groupe `machine` de tout navire à `deux_temps_reversible`) : 20 critères par navire, temps des plages (0 à ≤ 3 s ; 6 s ; 15 s ; 30 s ; programme 15 min puis 32 min jusqu'à 99,5 % ; baisse en moitié moins de temps, avant et arrière) à ±10 % (±10 % sur les durées : convention du banc, `# ESTIME`, non publiée par les constructeurs, comme pour E4-18) ; suivi du régime réel relevé sans critère ;
  - évitage sur place ;
  - pas variable, navire libre : avant toute → arrière toute, puis arrière toute → avant toute ; le pas suit l'ordre à la vitesse de la fiche (0,08 P/D/s) tant que le limiteur de charge (§ 5.4) ne le borne pas, régime tenu, mêmes vitesses de pas, même instant du pas nul et mêmes bornes dans les deux sens (temps jusqu'à |pas| ≥ 0,98 relevé seulement : il dépend de la reprise de vitesse du navire, donc de la coque, décision d'ETDEL du 12/11/2026) ; pas borné : `limite_charge` vrai, borne plus restrictive que l'ordre et pas réel à moins de 0,05 de la borne (ESTIME du banc) ; en marche établie, |pas| ≥ 0,98 de P_D_max dans les deux sens (pas arrière −1,0 mesuré par ETDEL) ;
  - marche arrière établie ;
  - giration au repos amortie ;
  - E4-19, limiteur de charge à grand J du ferry de 215 m (`banc_essais/quatre_temps.py`, groupe `machine`) : mode combiné, navire libre, En avant toute, Demi en avant à 360 s, Stop à 480 s (séquence de la recette A1, défaut 5-a). Trois critères tirés du § 5.4, admission lue par le module hélices sur une grille de 201 points :
    - un pas admis : pas limite jamais nul, cas « pas visé et pas nul refusés » atteint ;
    - aucun pas admis : pas limite = pas réel à 1e-9 près ;
    - |Δn| d'un pas de calcul au suivant borné par l'équation d'arbre (0,081 tr/s).

  **Crabe du ferry de 215 m (E4-13) :** une ligne à +x % et l'autre à −x %, pour x = 20, 50 et 100 dans les deux sens, doivent donner |u| < 0,3 nœud de 3 à 10 min après l'ordre. Une ligne seule à +20 % donne u > 1 nœud à 10 min.
- **Roulis (E3-1 à E3-3) :**
  - extinction : période à ±10 % de 2π·√((I_xx + J_xx)/(m·g·GM)) et à ±3 % du modèle couplé ;
  - gîte en giration : du bon côté, rapport à la formule entre 0,5 et 1,5 ; maquette du ferry à ±0,10° de −0,73° ;
  - gîte sous vent de travers établi : ±2 % (navire tenu) et ±10 % (navire libre).
- **Petits fonds (E5-1 à E5-5) :**
  - giration et zig-zag 20°/5° du KVLCC2 : tendances de la littérature ;
  - squat égal à Barrass recalculé ;
  - passage dans un chenal dragué (celui de la zone d'essai, puis le fond synthétique propre au banc) ;
  - ferry d'Hiroshima à ±10 % du calcul publié.
- **Navires estimés :** chacun passe les critères OMI, plus l'arrêt d'urgence (E4-15) et la marche arrière établie (E4-16).
- **Écarts consignés :** un essai hors tolérance dont la cause est établie, ou qui est une limite connue du modèle, est dit « écart consigné » au rapport, jamais « conforme », et aucun coefficient n'est retouché ; les tests le marquent échec attendu strict. Écarts consignés :
  - KVLCC2, giration sur tribord à l'échelle réelle : annexe A ;
  - E4-4, arrêt du ferry d'Hiroshima : t_s +15 % ; y_s/L 0,00 contre −0,07 (le modèle, symétrique à barre 0, ne dévie pas) ;
  - E4-5, arrêt d'urgence du KVLCC2 : 18,2 L (air de freinage admis sous 30 % du régime) ;
  - E4-6, maquette L7 : X/L 4,67 et Y/L 0,99 ;
  - E4-8, machine du KVLCC2 : chute au moulinet en 13,7 s contre 6 s ; 5 lancements sur 12 en inversant une machine qui tourne (12 sur 12 depuis l'arrêt), 5,0 possibles de 30 à 10 bar ; montée en charge plafonnée à 72,1 tr/min ;
  - E5-5, ferry d'Hiroshima en petits fonds : vitesse à 9,9 tr/s trop basse (résistance de Lackenby).

  Banc complet du 23/11/2026 (loi MaK) : 262 essais, 1 941 mesures, aucune non-conformité, 15 écarts consignés.
- **Variantes du banc** (`references.VARIANTES`) : elles ne forcent que des clés de réglage du modèle (ferry d'Hiroshima : Cal.(1) et Cal.(2) par `variation_beta`), jamais un coefficient. Un écart ne se traite pas par une variante.
- **Rapport automatique** dans `enregistrements/rapports` (graphiques matplotlib) : trajectoires, séries temporelles, tableau de conformité (mesuré, référence, tolérance, verdict), écarts consignés, puis liste des références (§ 3).
- **Fiches de manœuvre :** les fiches des navires (`--fiches`) sont calculées par le même banc (§ 8.4).
- **Indépendance :** le banc est écrit par l'agent `validation`, distinct des agents qui écrivent la physique, à partir de ce document et des publications, jamais à partir du code testé.
- **Mouillage** (À faire 0.34.0) : chaînette (tension, longueur posée) contre la solution analytique ; évitage sur ancre sous vent et courant ; seuil de dérapage cohérent avec la tenue déclarée.

### 5.14 Performances
- **Calcul :** intégration vectorisée (numpy) sur l'ensemble des navires (code : un navire à la fois, `monde.py`).
- **Objectifs :** un navire joué et 20 cibles (cinématiques, § 9) à 50 Hz en temps réel sur le PC serveur ; essais du banc en accéléré à ×50 au moins, sans affichage.
- **Mesure :** le coût d'un pas complet (tous modules, 4 évaluations RK4) est mesuré par le banc (`manoeuvres.mesurer_cout_pas`) et consigné dans le rapport. En Python pur, le surcoût par appel domine pour un seul navire.
- **Accéléré :** seul le banc d'essais calcule en accéléré. Aucun prédicteur ne simule la physique en avance (§ 4.8, § 6.4). Accélérer l'horloge du monde entier, tous navires et instruments ensemble, n'est pas une prédiction.
- **Si les objectifs ne sont pas tenus après optimisation numpy :** `numba` sur le cœur physique, avec des mesures avant et après, sans `parallel` ni `fastmath` (§ 4.8). `numba` n'est pas employé.

### 5.15 Navires construits par estimation (`pytheas/outils/estimer_navire.py`)
Tout navire de la bibliothèque peut être conduit en cabine ou suivre une route au trafic : chacun a donc sa physique complète et passe le banc. Les données de chaque navire sont dans `40_navires.md` ; ce paragraphe fixe la méthode.
- **Principe :** le MMG découpe les efforts en modules (coque, hélices, safrans, propulseurs) qui se généralisent bord par bord. Ses coefficients ne sont pas des fonctions des dimensions : pour un navire sans essais publiés, on les estime.
  - Un navire **plausible**, chaque valeur marquée `ESTIME` avec sa méthode, est admis. Il n'a pas à être identique au navire réel. Il se juge à sa plausibilité : vitesse de service à la puissance de service, critères OMI avec l'arrêt d'urgence et la marche arrière établie (§ 5.13), évitage sur place jugé par ETDEL.
  - Chaque extension du MMG (deux hélices, deux safrans, propulseurs latéraux) est d'abord validée sur un cas publié quand il en existe un (ferry d'Hiroshima).
- **Entrées :** section `[estimation]` de `navire.toml` (famille, puissance, vitesse de service, hélice, GM…) et grandeurs publiques du navire réel. Sections écrites à la main et cycle de l'outil : 40, § 8.2. L'outil ne tourne jamais dans le serveur, et son résultat ne dépend que de ses entrées.
- **Méthodes :**
  - masses ajoutées par Söding (m′_x) et Clarke 1983 (m′_y, J′_z) ;
  - dérivées linéaires par Kijima et al. (1990, convention MMG) ;
  - ces valeurs sont ramenées à un navire de référence par la méthode de Taimuri et al. (2020, éq. 24) : C = C_formule(navire) × C_publié(référence) / C_formule(référence) ;
  - termes non linéaires : par similitude avec la référence ;
  - résistance par Holtrop & Mennen (1982, 1984), puis un **seul calage nommé** sur la vitesse de service à la puissance de service : ΔC_A, ou k_W sur la seule résistance de vagues pour la pêche ;
  - hélice : série B de Wageningen, A_E/A_0 de Keller, sillage et succion de Holtrop & Mennen ;
  - safran : surface de Det Norske Veritas (Molland & Turnock 2007) ou rapport à la référence, f_α de Fujii ;
  - traînée transversale de basse vitesse : C_D par Hoerner en 2D ;
  - fardage : surfaces mesurées sur le modèle 3D du navire s'il est installé, méthode de Fujiwara (2005) ;
  - machine, transmetteur, roulis et instruments : ceux de la référence, mis à l'échelle.
- **Familles** (`[estimation] famille`) :

  | Famille | Propulsion | Navire de référence |
  |---|---|---|
  | `mono` | une hélice à pas fixe, deux-temps lent réversible | KVLCC2 (ancres de ses quatre quadrants, air de freinage calculé sur le couple de l'eau) |
  | `bi` | deux hélices à pas variable, deux safrans | ferry d'Okuda et al. (2021), par la fiche du ferry de 215 m |
  | `peche` | une hélice à pas fixe, inverseur-réducteur | chalutier de Kim & Lee (2021) et `chalutier_16` (`docs/recherches/j10_pnj.md` § 10) |

- **Chalutiers :** les formules sont hors de leur domaine (L/B ≈ 2). N′_r est prolongé linéairement au-delà du bord du domaine, puis l'amortissement de lacet est calé par un paramètre nommé, `k_N_r` ≈ 1,9 (ESTIME, signalé). Résultat : 50 à 75 °/min à 5° de barre et 9 nœuds, diamètre tactique ≈ 3 L.
- **Ferry 215 m** (source : classe E-Flexer) : fiche tenue à la main, dossier de construction `docs/recherches/ferry_215_estime.md`.
  - Coque : méthode de référence de Taimuri, à partir du ferry d'Hiroshima.
  - Résistance de Holtrop & Mennen calée sur 22,4 nœuds à 87,6 % de 25 200 kW.
  - Deux safrans séparés à volet (τ_eff calé sur la giration) et trois propulseurs d'étrave (poussée ESTIME, paramètre de calage sur l'évitage).
- **Règle de calage :** on ne cale que des paramètres ESTIME et nommés, un à la fois, avec l'essai cible noté. Une valeur publiée n'est jamais retouchée.
- **Mesures et données d'ETDEL** (livret de manœuvre, fiche pilote, poster de passerelle OMI A.601(15)) : elles priment sur toute estimation et servent à caler les paramètres ESTIME.

## Annexe A — Données de référence KVLCC2

Source : Yasukawa H., Yoshimura Y. (2015), *Introduction of MMG standard method for ship maneuvering predictions*, J Mar Sci Technol 20:37–52. Valeurs relues contre le PDF de l'article (tableaux 1, 3 à 7) par une relecture indépendante. La convention de signe de la barre de l'article est celle de Pytheas (§ 4.7 : δ > 0 barre à tribord, qui fait abattre sur tribord).

**Dimensions**

| Grandeur | Échelle réelle | Maquette L7 |
|---|---|---|
| Lpp | 320,0 m | 7,00 m |
| B | 58,0 m | 1,27 m |
| d | 20,8 m | 0,46 m |
| Déplacement ∇ | 312 600 m³ | 3,27 m³ |
| x_G | 11,2 m | 0,25 m |
| C_b | 0,810 | 0,810 |
| Diamètre d'hélice D_P | 9,86 m | 0,216 m |
| Hauteur de safran H_R | 15,80 m | 0,345 m |
| Surface de safran A_R | 112,5 m² | 0,0539 m² |

**Coefficients de coque (tableau 3, vérifiés ; R′₀ : tableau 2)**
- R′₀ = 0,022 : résistance de la maquette L3 des essais captifs (tableau 2, § 3.2.1, U₀ = 0,76 m/s), extrapolée à l'échelle de chaque navire par le frottement de Schoenherr (§ 5.3). Valeur effective : 0,007885 au réel, 0,017475 en L7.
- X′_vv = −0,040 ; X′_vr = 0,002 ; X′_rr = 0,011 ; X′_vvvv = 0,771
- Y′_v = −0,315 ; Y′_r = 0,083 ; Y′_vvv = −1,607 ; Y′_vvr = 0,379 ; Y′_vrr = −0,391 ; Y′_rrr = 0,008
- N′_v = −0,137 ; N′_r = −0,049 ; N′_vvv = −0,030 ; N′_vvr = −0,294 ; N′_vrr = 0,055 ; N′_rrr = −0,013
- m′_x = 0,022 ; m′_y = 0,223 ; J′_z = 0,011
- Rayon de giration en lacet : k_zz = 0,25 Lpp

**Hélice**
- t_P = 0,220 ; w_P0 = 0,40 (L7) ou 0,35 (échelle réelle)
- K_T : k0 = 0,2931 ; k1 = −0,2753 ; k2 = −0,1385
- Correction de sillage en giration : C₁ = 2,0 ; C₂ = 1,6 si β_P > 0, 1,1 si β_P < 0
- x′_P : non chiffré dans l'article → −0,48 `# ESTIME` (valeur couramment reprise ; toute position plausible de −0,45 à −0,52 change A′_D et D′_T de 0,3 % au plus)
- Hélice réelle (SIMMAN 2008) : P/D 0,721, A_E/A_0 0,431, 4 pales, à droite ; essais en eau libre du NMRI (le polynôme les suit à 0,004 près de J = 0 à 0,80, J_lim = 0,80)

**Safran et interactions**
- t_R = 0,387 ; a_H = 0,312 ; x′_H = −0,464 ; x′_R = −0,5
- γ_R = 0,395 si β_R < 0, 0,640 si β_R > 0 ; ℓ′_R = −0,710
- ε = 1,09 ; κ = 0,50
- f_α = 2,747 (valeur du tableau ; la formule de Fujii donnerait 3,04 et ne s'emploie pas)

**Roulis** (SIMMAN 2008) : GM 5,71 m, ixx/B 0,40 (rayon de la masse seule), pas de quilles de roulis ; KM, J_xx, z_H, z_R, a et b sont ESTIME (`docs/recherches/j3_roulis.md`).

**Conditions d'essai**
- U₀ = 15,5 nœuds à l'échelle réelle (Fn = 0,14234, arrondi à 0,142 dans l'article) ; maquette L7 à Fn égal, U₀ = 1,1793 m/s ; L/V ≈ 40 s.
- Régime d'hélice constant, fixé au point d'autopropulsion (X = 0 à U₀) : 73,71 tr/min au réel, 10,81588 tr/s en L7.
- Vitesse de barre : **2,34 °/s à l'échelle réelle** et **15,8 °/s pour la maquette L7** (SIMMAN 2008), cohérentes avec les rampes de barre des fig. 14, 16 et 17 de l'article et proches du minimum SOLAS II-1/29 (2,32 °/s). Le texte du § 5.1 de l'article donne 1,76 °/s : cette valeur est contredite par les figures qui ont produit les tableaux 6 et 7, et elle n'est pas conforme à SOLAS (choix ETDEL).

**Valeurs cibles (calculées dans l'article, tableaux 4 à 7) — tolérance ±3 % et ±1°**

| Grandeur (δ = +35° / −35°) | Maquette L7 | Échelle réelle |
|---|---|---|
| Avance A′_D (A/L) | 3,31 / 3,26 | 3,62 / 3,56 |
| Diamètre tactique D′_T (D/L) | 3,36 / 3,26 | 3,71 / 3,59 |

| Dépassements (calculés) | Maquette L7 | Échelle réelle |
|---|---|---|
| Zig-zag +10/+10 (1er / 2e) | 5,2° / 15,8° | 5,8° / 20,5° |
| Zig-zag +20/+20 (1er) | 10,9° | 11,8° |
| Zig-zag −10/−10 (1er / 2e) | 7,6° / 10,2° | 8,8° / 12,6° |
| Zig-zag −20/−20 (1er) | 14,5° | 16,1° |

À titre d'information, les essais libres de maquette donnent 8,2° et 21,9° pour le zig-zag +10/+10 : le MMG standard les sous-estime, c'est connu, et cela ne se « corrige » pas.

**Giration sur tribord à l'échelle réelle : limite de reproduction de la publication (écart consigné).**
- Le banc donne A′_D = 3,506 (−3,1 %) et D′_T = 3,544 (−4,5 %) contre 3,62 et 3,71. Les 18 autres valeurs passent.
- Sur la maquette L7, l'écart sur tribord existe aussi, sous la tolérance (−2,5 % et −2,8 %). Le bâbord est reproduit à 0,4 % près aux deux échelles.
- L'asymétrie est inversée : l'article donne le cercle le plus large sur tribord.
- **Cause établie au niveau du terme :** c'est la correction de sillage de l'hélice en giration sur la branche β_P > 0 (éq. 16, C₁ = 2,0, C₂ = 1,6).
  - En giration établie sur tribord, (1 − w_P)/(1 − w_P0) = 1,43, contre 1,07 sur bâbord : l'entrée du safran est accrue d'environ 10 % de plus, ce qui resserre le cercle.
  - Avec un argument C₁·|β_P| deux fois plus faible, les 20 valeurs publiées passent à 1 % et 0,5° près, aux deux échelles.
- **Termes écartés comme cause :**
  - γ_R : le corriger fait sortir le 2e dépassement du −10/−10 ;
  - x′_P dans sa plage géométrique ;
  - ℓ′_R, κ, ε, t_R, a_H, t_P, vitesse de barre, R′₀ et w_P0 : leurs effets sont symétriques ;
  - coque de basse vitesse et quatre quadrants : sans effet au bit près ; pas de temps (0,1 s au réel, 5 ms en L7) : écart inférieur à 0,01 %.
- **Décision :** aucun coefficient n'est retouché. Une correction de C₁ ou de la définition de β_P ne se ferait que sur une source : figure des essais captifs, erratum ou programme des auteurs.

## À faire

### 0.28.0 — Monde phase 0 : socle
- **Plan de calcul Lambert Manche**, convergence par le module géo (§ 4.7) ; équations du mouvement inchangées (§ 5.2).
- **Marée et courant VE/ME** (§ 5.8) ; le fournisseur ne garde ni prédiction harmonique datée, ni atlas, ni interpolation entre ports. Fait sur `chantier/maree_monde` (3c089fe, 70b39e9, non fusionné) : mer, cours d'eau, plans d'eau et masques évalués par le serveur, rejeu au bit près, protocole inchangé. Faits ensuite sur la même branche : publication au poste instructeur (`marees` des ports de `maree/ports.json`, coefficient de `champs` ; a9fc7b7) et marée du monde vue par le radar (§ 6.3 ; 9aa71a8, dedc876). Données de Monde faites sur `chantier/maree_seine` (1607915, non fusionné) : `maree/` livré au monde, la Seine dans `maree/fleuves.json`, `plans_eau.json` (écluse du sas Quinette de Rochemont, des bassins Bellot et de l'Eure ; canal de Caen à +2,701 m NM ; deux masques), lus tels quels par le moteur. Faits depuis : fusion avec `chantier/pyramide` (main), retrait du code J12 (`chantier/maree_j12`, 5bd466d, 24/11/2026). Restent : porte d'écluse et ses signaux (après le gel 1 de `port_2000`).
- **Courant aux trois points de la coque dans les efforts :** le fournisseur donne celui du milieu aux trois points et l'intégrateur ne lit que lui ; invariance gardée, validée au banc (Questions ouvertes, 1).

### 0.29.0 — Monde phase 1 : Le Havre pilote
- **Fond synthétique propre au banc** pour ses essais en petits fonds et en chenal dragué (§ 5.13) : la zone d'essai est retirée une fois Le Havre validé (§ 7.16).
- **Livrables du monde lus par le moteur** (contrat du § 7.12.1, à la place du paquet de zone actuel) : grille bathymétrique, `obstacles.json` (§ 5.10), `plans_eau.json` (régimes, masques de courant, écluses : § 5.8) ; puis les données définies avec ce monde (§ 7.12.5 : nature du fond, masse volumique par endroit, faces d'ouvrages et défenses, géométrie des berges, bord du monde).
- Essai d'entrée du Havre au flot, à la barre ; effet de berge (Questions ouvertes, 3) et courant traversier en trois points (Questions ouvertes, 1) jugés avec ETDEL sur cet essai. Point de vigilance : dérive du timonier d'essai (170 m, cause non établie).

### 0.30.0 — Fonctionnement
- **Quatre-temps en manœuvre** (ETDEL, 17/11/2026) : le mode combiné des quatre-temps à pas variable suit la loi MaK (§ 5.4, E4-18 au § 5.13), codée sur `chantier/quatre_temps_mak` (copie `chantiers\quatre_temps_mak`), banc complet passé, à fusionner (reporter dans `Pytheas	ests` la décharge de 30 s de `test_machine.py`). Reste : `loi_inversion` (ferry d'Hiroshima, chalutiers : pente constante après un délai, loi d'un essai publié) gardée telle quelle ; mode manœuvre gardé tel quel (ETDEL, 17/11/2026) ; les deux questions ouvertes 9 et 10.
- Heure de PM d'un port, régime ou coefficient saisis par l'instructeur (§ 5.8).
- Marée figeable (§ 5.8).

### 0.33.0 — J13 Houle, tangage, pilonnement
- 6DDL : hydrostatique, assiette, pilonnement, tangage, réponse à la houle, état de mer par zone ; masses ajoutées, amortissements et efforts dans la même structure (§ 5.1, § 5.2).
- Houle réglée par l'instructeur indépendamment du vent : direction, hauteur, période (§ 5.12).
- Squat dynamique par le pilonnement et le tangage, au lieu de la seule grandeur de Barrass (§ 5.9).

### 0.34.0 — J14 Mouillage
- Module `mouillage` (§ 5.11) et ses essais au banc (§ 5.13).

### 0.35.0 — J15 Amarrage
- Amarres, treuils, bollards ; efforts du vent et du courant à quai.
- Défenses de quai activables (ETDEL, 17/11/2026 ; postes : document 50, À faire 0.35.0) : le module de contact les porte déjà (§ 5.10) ; à voir avec lui avant de coder : le critère de figeage en énergie (une défense de 400 kJ fige le ferry de 215 m vers 0,19 m/s, le quai nu à 0,4 m/s), et la courbe de réaction (le ressort linéaire donne +44 % pour un cône et −39 % pour une pneumatique en fin d'écrasement, calcul `ESTIME` de l'étude `.claude\taches\journal\defenses_quais_etude.md`).
- Élément « ligne » générique entre deux corps (amarre, remorque, aussière de remorqueur), les deux bouts intégrés dans le même pas ; valeurs d'OCIMF MEG4 ; remorqueurs en J26+ (`docs/recherches/bridge_command.md`, k).

### 0.37.0 — J17 Retour arrière et rejeu des sessions archivées
- Retour arrière à un état de contrôle, rejoué au bit près depuis le journal archivé (§ 5.10, § 10.3).

### 0.41.0 — J22 Station instructeur complète
- Pannes de machine : black-out, perte d'une ligne, pas bloqué (§ 5.4). Déclenchement par l'instructeur : § 10.2.
- Homme à la mer et objets à la dérive (radeau, navire désemparé), largués par l'instructeur, en cinématique déterministe au courant et au vent, coefficient de dérive des tables SAR (`docs/recherches/bridge_command.md`, l).

### 0.45.0 et + — J26+ Options
- Propulsion azimutale (remorqueur ASD), en toute fin, avec une manette à part : organes du pod (schottel direct ou en miroir, orientation à vitesse bornée, rampe de régime, ralenti, embrayage à hystérésis, maître et esclave), physique des publications (`docs/recherches/bridge_command.md`, m).
- Interactions navire-navire (dépassement, croisement).
- Remorqueurs (pousser, tirer, bridle) ; un remorqueur peut être commandé par l'instructeur, qui joue alors son patron (§ 10.2).

## Questions ouvertes
1. **Courant en trois points :** comment le courant avant, milieu et arrière entre-t-il dans les efforts (vitesse de lacet relative à l'eau, ou efforts par tranche) ? Défaut : méthode choisie au banc et jugée sur l'essai d'entrée du Havre (0.29.0).
2. **Calage `k_N_r` ≈ 1,9 des trois chalutiers** (amortissement de lacet ; 50 à 75 °/min à 5° de barre et 9 nœuds, diamètre tactique ≈ 3 L). Défaut : gardé.
3. **Effet de berge :** Norrbin surestime la force et sous-estime le moment face au cas publié de Lataire. Défaut : formule de Norrbin telle quelle, sans retouche, jusqu'à l'essai d'entrée du Havre (0.29.0).
4. **Giration sur tribord du KVLCC2 :** sur la figure des essais captifs de Yasukawa & Yoshimura (2015), les points de (1 − w_P)/(1 − w_P0) à β_P ≈ 0,6 rad valent-ils 1,25 à 1,3 plutôt que 1,43, et β_P y est-il défini comme dans l'éq. 16 ? Défaut : C₁ = 2,0 et C₂ du tableau 3 gardés, écart consigné (annexe A).
5. **Lancements alternés des deux-temps (IACS UR M61)** : depuis l'arrêt, tous tiennent 12 lancements ou plus (KVLCC2 12, `conteneurs_396` 17, `petrolier_260` 18, les autres 20 et plus) ; l'essai de la fiche inverse toutes les 45 s une machine qui tourne, l'air freinant d'abord l'arbre : 5 (KVLCC2) à 12 inversions sur 12, selon l'inertie de la ligne (rapport `.claude/taches/journal/machine_0_26_0.md`). Le critère compte-t-il les lancements depuis l'arrêt ? Défaut : oui (texte de l'UR M61) ; inversions en marche relevées, écart du KVLCC2 consigné tel quel (consommation ESTIME calée au plus juste).
6. **Quai d'une zone du monde, sans défenses livrées** (ETDEL, 15/11/2026) : un quai est un ouvrage nu, figé au-delà de 0,4 m/s de vitesse normale (sa valeur). Restent ouverts : défenses (position, saillie) et talus des enrochements, à demander à Monde (§ 7.12.5) ; môles, appontements, jetées, brise-lames, enrochements et rampes, qui ne sont pas des ouvrages de contact tant qu'ETDEL ne l'a pas décidé (longueurs : `.claude/taches/journal/quai_fond_et_faces.md`). Défaut : rien de plus.
7. **Prise de charge et sélecteur de mode (pas variable)** : en mode manœuvre l'enveloppe de charge suit la charge réelle (sans programme, décision d'ETDEL du 15/11/2026) ; passer quelques secondes en manœuvre pendant la montée lente du mode combiné, puis revenir en combiné, donne aussitôt la pleine charge. Défaut : ainsi (le passage repart de la charge du moment, sans chute de puissance) ; à revoir sur relevé de bord (le pupitre bloque-t-il ce contournement ?). Couple au pas nul : 25 % de la puissance, alors que Hawdon (1976) le dit faible ; défaut : inchangé, il ne pèse plus qu'en mode combiné.
8. **Deux-temps, montée en allure** (loi de WinGD codée et fusionnée : § 5.4, E4-17 au § 5.13). Défauts pris en codant, à confirmer par ETDEL : pourcentages rapportés au régime MCR spécifié et non au nominal L1 (seuil du KVLCC2 à 53,4 tr/min au lieu de 54,6) ; de 55 à 60 %, pente de Full de manœuvre ; au-dessus de 70 % en arrière, pente de Full prolongée, sans programme ; temps du RT-flex58T-E (15 et 32 min) pour les sept navires, alors que le RT-flex50DF en donne 12 et 24 et que les machines estimées sont des MAN (temps non vérifiés) ; stabilisation de 7 s après le lancement inchangée. Le moteur réel de bord prime.

9. **Quatre-temps en mode combiné : départ de l'enveloppe de charge.** Fermée le 27/11/2026 : cause établie et corrigée (§ 5.4).
10. **Quatre-temps en mode combiné, navire tenu :** le pas monte à 0,75–0,80 puis redescend lentement de 0,08 à 0,10 pendant que le régime monte sous l'enveloppe (pas final 0,656 au point fixe, celui du mode manœuvre) ; aucune source ne le fixe. Défaut : laissé ainsi. La correction du 27/11/2026 ne la change pas : mêmes pas maximal et final au banc (0,751 puis 0,656 pour le ferry de 215 m), atteints 19 à 20 s plus tard (107 s contre 88 s).
11. **Bande d'un pas derrière une face de quai** (`.claude/taches/journal/quai_fond_face.md`) : un navire de trafic, avec ou sans `quai`, qui approche une face à moins de 0,4 m/s (contact lent admis) peut y entrer jusqu'à un pas de la grille (5 m) sans être figé : le contact « ouvrage » ne fige pas sous 0,4 m/s et le fond au pied des faces (§ 5.8) efface l'échouage dans cette bande. Le trou existait déjà dans `main` sur 3 à 4 m (jusqu'à l'isoligne PM95) ; il passe à 5 m. Défaut : inchangé, à voir à l'essai.

## Références

### Documents utilisés
- Yasukawa H., Yoshimura Y. (2015). *Introduction of MMG standard method for ship maneuvering predictions.* J Mar Sci Technol 20:37–52. https://link.springer.com/content/pdf/10.1007/s00773-014-0293-y.pdf
- Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019A). *Maneuvering simulations of a twin-propeller and twin-rudder ship by an equivalent single-rudder model.* Conf. Proc. JASNAOE 29:477-482. https://doi.org/10.14856/conf.29.0_477
- Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019S). *Effect of propeller rotation direction on maneuverability of a twin-propeller and twin-rudder ship.* Conf. Proc. JASNAOE 28:511-516. https://doi.org/10.14856/conf.28.0_511
- Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). *Shallow water maneuvering simulation of a twin-screw ship by the MMG-based equivalent single rudder model.* Conf. Proc. JASNAOE 32:479-484. https://doi.org/10.14856/conf.32.0_479
- Okuda R., Yasukawa H., Hirata N., Matsuda A. et al. (2024). *A study on berthing and unberthing of a single-shaft ship with a bow thruster.* J Mar Sci Technol 29:53-74 (CC BY 4.0). https://doi.org/10.1007/s00773-023-00968-z
- Okuda R., Yasukawa H., Yamashita T., Matsuda A. (2023). Diaporama, Université d'Hiroshima (résumé d'Applied Ocean Research 135:103567). https://naoe.hiroshima-u.ac.jp/3koza/topics/2023/20230601-slide.pdf
- Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). Caractéristiques hydrodynamiques de manœuvre d'un navire bi-hélice bi-safran avec propulseur d'étrave. J. Japan Inst. Navig. 125:209-219. https://doi.org/10.9749/jin.125.209
- Yasukawa H., Ishikawa T., Yoshimura Y. (2021). *Investigation on the rudder force of a ship in large drifting conditions with the MMG model.* J Mar Sci Technol 26(4):1078-1095 (résumé).
- Yoshimura Y., Nakao I., Ishibashi A. (2009). *Unified mathematical model for ocean and harbour manoeuvring.* MARSIM 2009.
- Smogeli Ø. N. (2006). *Control of Marine Propellers: from Normal to Extreme Conditions.* Thèse, NTNU. https://hdl.handle.net/11250/237615
- Mournianakis K. (2015). *Modeling and simulation of the starting procedure of a large two-stroke marine diesel engine.* Thèse de diplôme, NTUA (tableau 7.5, d'après Roddy, Hess & Faller 2006).
- Kitagawa Y., Tsukada Y., Miyazaki H. (2015). Conf. Proc. JASNAOE 20:117-120 ; Kitagawa Y., Tsukada Y. (2024). Conf. Proc. JASNAOE 38:413-420 (hélice en marche arrière, safran, succion et sillage).
- Tanaka S., Hori S. (2015). Conf. Proc. JASNAOE 21:511-514 (efforts en marche arrière).
- Takashina J., Yasukawa H., Ito M. (2024). Conf. Proc. JASNAOE 39:245-254 (modèle simplifié de basse vitesse).
- Koike H., Noborio Y., Maki A. (2024). Conf. Proc. JASNAOE 39:263-267 (effort latéral en pas inversé).
- Yabuki H., Sasaki N., Yoshimura Y. (1999). *Stopping ability of a ship with single CPP and single rudder.* J. Japan Inst. Navigation 101:95-102.
- Oosterveld M. W. C., van Oossanen P. (1975). *Further computer-analyzed data of the Wageningen B-screw series.* International Shipbuilding Progress 22:251-262 ; coefficients de Barnitsas M. M., Ray D., Kinley P. (1981), University of Michigan, publication 237, transcrits depuis MSS (Fossen, licence MIT). https://github.com/cybergalactic/MSS
- Theotokatos G. P. (2008). *Ship propulsion plant transient response investigation using a mean value engine model.* Int. J. Energy 2(4):66-74.
- MAN Diesel & Turbo (2014). *MAN B&W S80MC-C8.2-TII Project Guide* (§ 6.03, fig. 16.01.08a) ; Everllence (2026). *48/60CR Project Guide – Marine* ; Caterpillar Motoren / MaK (2008). *Project Guide VM 43 C Propulsion* ; Wärtsilä (2020). *Wärtsilä 46F Product Guide*.
- IACS — UR M61 Rev.3 (2024), *Starting arrangements of internal combustion engines* ; UR M3 Rev.5 et M25 Rev.3.
- Fujiwara T., Ueno M., Ikeda Y. (2005). *A new estimation method of wind forces and moments acting on ships on the basis of physical component models.* J. JASNAOE 2:243-255. https://doi.org/10.2534/jjasnaoe.2.243
- ITTC (2021). Procédure 7.5-04-01-01.1 rév. 06, annexe F.4 (coefficients de vent).
- Harper B. A., Kepert J. D., Ginger J. D. (2008). *Wind speed time averaging conversions for tropical cyclone conditions.* 28th AMS Conference on Hurricanes and Tropical Meteorology, tableau 1.
- ISO 19901-1:2015 et DNV-RP-C205 (spectre NPD), lus dans SINTEF, documentation SIMO ; CEI 61400-1 éd. 3, annexe B (Kaimal), lue dans la documentation ScientiMate.
- Davenport A. G. (1964). *Note on the distribution of the largest value of a random function with application to gust loading.* Proc. ICE 28:187-196.
- Shinozuka M., Deodatis G. (1991). *Simulation of stochastic processes by spectral representation.* Applied Mechanics Reviews 44(4):191-204.
- ETDEL (2026). *Procédure de référence — Monde de simulation S-57 et 3D* (Marée et courants, Le maître, Interfaces avec le moteur), reprise au § 7 (`docs/30_monde.md`).
- Copernicus Marine Service. *NWSHELF_ANALYSISFORECAST_PHY_004_013* (plateau Nord-Ouest européen, marée incluse). https://data.marine.copernicus.eu/product/NWSHELF_ANALYSISFORECAST_PHY_004_013/description
- Millero F. J., Poisson A. (1981). *International one-atmosphere equation of state of seawater.* Deep-Sea Research 28A ; Fofonoff N. P., Millard R. C. (1983). UNESCO Tech. Pap. Mar. Sci. 44.
- Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). *A 6-DoF maneuvering model for the rapid estimation of hydrodynamic actions in deep and shallow waters.* Ocean Engineering 218:108103 (tableau 7 : Kijima & Nakiri 1990, Ankudinov et al. 1990, Amin & Hasegawa 2010 ; éq. 24 : méthode de référence).
- Paulig N. pymaneuvering, `_shallow_water_hdm` (licence MIT). https://github.com/nikpau/mmgdynamics
- Lackenby H. (1963). *The effect of shallow water on ship speed* ; forme des procédures ITTC 7.5-04-01-01.2.
- Barrass C. B. (2004), lu dans Serban P. S., Panaitescu V. N. (2016). Scientific Bulletin of Naval Academy XIX(1):105-111.
- Norrbin N. H. (1974), lu dans Vantorre M., Delefortrie G., Eloot K., Laforce E. (2003). *Experimental investigation of ship-bank interaction forces.* MARSIM'03.
- Lataire E., Vantorre M. (2008). *Ship-bank interaction induced by irregular bank geometries.* 27th Symposium on Naval Hydrodynamics ; Lataire E. et al. (2007) ; Lataire E. (2015), prix De Paepe-Willems, AIPCN (tableau 5).
- PIANC (2002). *Guidelines for the Design of Fender Systems*, rapport WG 33.
- Holtrop J., Mennen G. G. J. (1982). *An approximate power prediction method.* ISP 29:166-170 ; Holtrop J. (1984), ISP 31.
- Kim S.-H., Lee C.-K. (2021). *Estimation of maneuverability of trawl fishing vessel using an analytical method.* J. Mar. Sci. Eng. 9:854 (formules de Kijima et al. 1990).
- Clarke D., Gedling P., Hine G. (1983). Trans. RINA 125 ; Söding H. (1982) : lus dans MSS (`clarke83.m`).
- Kijima K. et al. (1990). *On the manoeuvring performance of a ship with the parameter of loading condition.* J. Soc. Naval Arch. Japan 168, lu dans Kim & Lee (2021, éq. 7) (dérivées linéaires, § 5.15).
- Hoerner S. F., coefficient de traînée transversale en 2D, lu dans MSS (`Hoerner.m`, `crossFlowDrag.m`, licence MIT). https://github.com/cybergalactic/MSS
- Keller (A_E/A_0), lu dans Chalfant J. S., Bonfiglio L., Chryssostomidis C. *Decarbonization of the Cargo Shipping Fleet.* MIT Sea Grant, dépôt NOAA. https://repository.library.noaa.gov/view/noaa/38565/noaa_38565_DS1.pdf
- Fujii, formule de f_α, lue dans Yasukawa & Yoshimura (2015), éq. 38.
- Hamamoto M., Kim Y.-S. (1993), repère navire horizontal, celui d'Okuda et al. (2019A) (§ 5.2).
- Ch'ng P. W., Doctors L. J., Renilson M. R. (1993). *A method of calculating the ship-bank interaction forces and moments in restricted water.* International Shipbuilding Progress 40(421):7-23, lu dans Vantorre et al. (2003) (distance à mi-tirant d'eau, § 5.9).
- Molland A. F., Turnock S. R. (2007). *Marine Rudders and Control Surfaces* (surface de safran de DNV).
- Schneekluth H., Bertram V. (1998). *Ship Design for Efficiency and Economy.* Butterworth-Heinemann (coefficient de flottaison, § 5.8).
- SIMMAN 2008 — MOERI Tanker KVLCC2, *Geometry and Conditions* ; essais en eau libre NMRI. http://www.simman2008.dk/KVLCC/KVLCC2/kvlcc2_geometry.html
- OMI — Résolution MSC.137(76), *Normes de manœuvrabilité des navires* ; MSC/Circ.1053, appendice 3 ; SOLAS chapitre II-1, règle 29.
- Notes de travail : `docs/recherches/j3_roulis.md`, `j4_arriere_basse_vitesse.md`, `j5_petits_fonds_squat.md`, `j6a_contacts_accostage.md`, `j12_environnement.md`, `eflexer_pas_symetrique.md`, `navire_bihelice.md`, `ferry_215_estime.md`, `j10_pnj.md` (§ 10), `0151_propulseurs_sondeur.md`.
- Code : `pytheas/serveur/physique/` (registre et modules), `pytheas/serveur/environnement/`, `pytheas/serveur/contacts.py`, `pytheas/banc_essais/`, `pytheas/outils/estimer_navire.py`, `pytheas/outils/holtrop.py` ; zone d'essai `monde/essai/zone.toml`.

### Documents utiles
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control.* Wiley.
- Yasukawa H., Sakuno R., Yoshimura Y. (2019). *Practical maneuvering simulation method of ships considering the roll-coupling effect.* J Mar Sci Technol 24:1280-1296.
- Okuda R. et al. (2022). *Maneuvering simulations of twin-propeller and twin-rudder ship in shallow water using equivalent single rudder model.* J Mar Sci Technol 27:948-970 (payant).
- Roddy R. F., Hess D. E., Faller W. (2006). *Neural network predictions of the 4-quadrant Wageningen propeller series.* NSWCCD-50-TR-2006/004.
- Inoue S., Hirano M., Kijima K. (1981). *Hydrodynamic derivatives on ship manoeuvring.* International Shipbuilding Progress 28.
- Oltmann P., Sharma S. D. (1984). *Simulation of combined engine and rudder maneuvers using an improved model of hull-propeller-rudder interactions.* 15th ONR Symposium on Naval Hydrodynamics.
- Isherwood R. M. (1972). *Wind resistance of merchant ships.* Trans. RINA 115.
- Andersen O. J., Løvseth J. (2006). *The Frøya database and maritime boundary layer wind description.* Marine Structures 19.
- Eloot K. (2006). *Selection, experimental determination and evaluation of a mathematical model for ship manoeuvring in shallow water.* Thèse, Universiteit Gent.
- Lataire E. (2014). *Experiment based mathematical modelling of ship-bank interaction.* Thèse, Université de Gand.
- PIANC (2014). *Harbour Approach Channels — Design Guidelines*, rapport 121.
- SIMMAN 2014 et 2020 — KVLCC2 en eau peu profonde.
- Delefortrie G., Eloot K. (2021). Ocean Engineering 235:109347 (propulsion et barre découplées).
- OCIMF — *Anchoring Systems and Procedures* ; règles des sociétés de classification sur les apparaux de mouillage.
- OMI — Résolution A.601(15), *Présentation à bord des renseignements sur la manœuvrabilité.*
- Dai K., Li Y. (2019). *Manoeuvring prediction of KVLCC2 with hydrodynamic derivatives generated by a virtual captive model test.* Polish Maritime Research 26(4). https://journal.mostwiedzy.pl/pmr/article/view/421
- Kim D. et al. (2022). *Experimental study on turning characteristics of KVLCC2 tanker in long-crested irregular waves.* Ocean Engineering (essais libres de giration en eau calme).
- `docs/recherches/bridge_command.md` : mécanismes retenus de Bridge Command (élément ligne, homme à la mer, pod azimutal), sans reprise de code.
- `CHANGELOG.md` et git : historique de la physique livrée.
