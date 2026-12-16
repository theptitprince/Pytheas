<!-- ETDEL © 2026 — recherche : ferry « classe E-Flexer » construit par estimation (document de travail, non publié) -->
# Fiche de construction : ferry « classe E-Flexer » pour Pytheas (J5)

Date de vérification : 26/10/2026. Navire visé : la version standard de 214,5 m, celle de *Côte d'Opale* sur Calais–Douvres, avec 3 propulseurs d'étrave. Tirant d'eau de conception : 6,4 m. Convention Pytheas : indice 1 = tribord (y = +y_P), indice 2 = bâbord (y = −y_P). N = x·Y − y·X, N > 0 abat sur tribord.

---

## 1. Bilan de vérification

Verdicts possibles : **CONFIRMÉ** (source ouverte et lue), **CORRIGÉ**, **ÉCARTÉ** (exact mais inutilisable pour ce navire), **INTROUVABLE**, **NON REVÉRIFIÉ** (repris du constat sans réouverture, hors chemin critique).

### 1.1 Données E-Flexer

| Constat | Verdict | Ce que j'ai lu moi-même |
|---|---|---|
| *Stena Estrid*, fiche NI Ferry | CONFIRMÉ, avec deux précisions | Loa 214,5 m, Lpp 202,5 m, B 27,8 m (28,43 m hors tout), T 6,4 m (conception), 9 777 tpl, 41 671 GT, 22 nd en service, **22,4 nd aux essais au tirant d'eau de conception**. Machine : 2 × MaK 12 M43 C pour 25 200 kW au total, réducteurs Renk RSHL-1120. Hélices : 2 × Berg MPP 1410f (PB58547), diamètre absent. Safrans : 2 safrans « high lift » à volet, MM Offshore. Appareil à gouverner Rolls-Royce. Propulseurs : 2 × Wärtsilä WTT24 CP de 2 400 kW, place prévue pour un 3e. Ailerons Mitsubishi rétractables ; 3 × 8L20 ; 2 alternateurs attelés de 2 600 kW. **Précisions :** (1) la page ne donne pas la puissance par moteur ; les 12 600 kW viennent de Caterpillar via Cruise Ship Industry et Riviera. (2) Passagers : 927 dans le tableau, « environ 1 000 » dans le texte. |
| *Galicia*, NI Ferry | CONFIRMÉ | Safrans EMPRESS-EMPIRE (MM-Offshore) à bord d'attaque vrillé, bulbe et volet. **Les moyeux d'hélice sont intégrés aux bulbes de safran, donc chaque safran est dans l'axe de sa ligne d'arbres (y_R = y_P).** Lpp 202,5 m ; T 6,7 m ; 7 700 tpl ; 2 × WTT24 CP de 2 400 kW. |
| *Salamanca*, NI Ferry | NON REVÉRIFIÉ | Puissance confirmée par Riviera 2021 (ligne ci-dessous). |
| Deltamarin, fiches de référence | CONFIRMÉ pour *Stena Estrid* et *Côte d'Opale* ; autres fiches non revérifiées | *Estrid* : 214,50 / 27,80 / 6,40 / 9 777 / GT 41 469 / 927 pax / 3 100 ml / DNV-GL / glace 1C / 2019 ; dans le périmètre : « Development of the E-Flexer concept ». *Côte d'Opale* : Loa 214,00, B 27,80, **T 6,40**, 9 712 tpl, GT 41 000, 890 pax / 3 090 ml, DNV, glace 1C, gas ready, SRtP, 2021. Aucune donnée machine. |
| Safrans E-Flexer (Riviera 2020 et 2018) | CONFIRMÉ | 2020 : safrans à volet profilés, bord d'attaque vrillé, bulbes ; MPP 1410f ; mise en drapeau possible sur chaque bord ; interceptor « duck tail » ; grilles de propulseurs adaptées au sillage du bulbe ; « 215-m ». 2018 : le safran Empire de MM-Offshore associe un volet à un safran suspendu, destiné aux navires lents à moyens qui manœuvrent beaucoup (ropax cités) ; volet jusqu'à 100°, présenté au conditionnel. Aucune donnée de portance. |
| *Salamanca*, Riviera 2021 | CONFIRMÉ | 2 × 12V46DF de 13 740 kW ; propulseurs d'étrave travaillant avec des safrans articulés, ce qui supprime le besoin de propulseurs arrière ; ailerons stabilisateurs. |
| Une seule ligne d'arbres | CONFIRMÉ, et **CORRIGE le critère J5 du doc 90** | Cruise Ship Industry : jusqu'à 12 600 kW par moteur ; MPP 1410f à mise en drapeau ; essais sur deux lignes, sur une ligne, et sur une ligne avec l'autre en drapeau ; 18,5 nd sur un seul moteur (P. Wimby, Stena Teknik). NI Ferry, page de synthèse : à 18 nd ou moins, un moteur et une hélice suffisent, l'autre hélice en drapeau. **Le doc 90 écrit « 18 nœuds au plus sur une seule ligne ». Il faut lire : 18 nd en exploitation, 18,5 nd atteints aux essais sur un moteur.** |
| *Côte d'Opale* (DFDS, Baird) | CONFIRMÉ | DFDS : 215,9 m ; 27,8 m ; T 6,6 m ; 3e propulseur d'étrave ; livré le 17/05/2021. Baird : 2 moteurs principaux, **3 propulseurs latéraux**, 22 nd au maximum, stabilisation active, diesel, 930 pax et 70 membres d'équipage. **Divergence :** Riviera (17/06/2024) écrit que les autres E-Flexer ont deux propulseurs. Je retiens DFDS, armateur-exploitant. |
| *Ala'suinu*, Riviera 2024 | CONFIRMÉ (forum non revérifié) | Plateforme raccourcie à 203 m ; 46DF ; CPP Wärtsilä ; 3 grands propulseurs d'étrave sans puissance donnée ; batterie Corvus Orca de 2 MWh ; glace 1A. |
| *Stena Estrid*, forum Dover Ferry Photos | CONFIRMÉ | Lpp 202,50 m ; 28,43 m hors tout ; **creux 9,5 m** ; T 6,70 m ; 41 671 / 14 991 / 9 777 ; IMO 9807293 ; coque W0263. |
| Wikipedia, classe E-Flexer | CONFIRMÉ (source secondaire) | Infobox lue. Colonne DFDS : 2 × MaK M43C de 12 600 kW, 22 nd, 40 331 GT, sans propulseurs. |
| ship-technology 2019 | CONFIRMÉ | Hélices « MPP1500F et MPP1410F » selon les sources ; 214,5 / 27,8 / 6,4 ; GT 40 500 ; 22 nd au maximum ; WE Tech 2 × 2 600 kW ; variateur raccordé à un tableau à bus continu qui alimente les propulseurs et la prise de force. |
| Stena RoRo, *Stena Estelle* (Baird), *Saint-Malo* (JDE), archive NI Ferry | NON REVÉRIFIÉ | Variantes hors cible. |
| Synthèse « fiche plausible » | **CORRIGÉ** | (a) « D ≈ 0,75–0,80·T » n'avait pas de source. Je le remplace par le D/T des ferries bi-hélice publiés : 0,69 (Okuda 2021) et 0,72 (FSB, Taimuri 2020). (b) Cb : les courbes de Townsin et de Schneekluth & Bertram donnent 0,62 à 0,63 à Fn = 0,254 (mon calcul). Les ferries bi-hélice publiés sont à 0,53–0,55 (Okuda, Yasukawa 2011) et 0,661 (FSB). Je retiens Cb = 0,60 (ESTIMÉ). |
| Diamètre et régime d'hélice, rapport de réduction | INTROUVABLE (confirmé) | Rien ne relie « 1410 » ou « 1500 » à un diamètre ; aucune recherche n'a abouti. |

### 1.2 Régressions d'estimation

| Constat | Verdict | Vérification |
|---|---|---|
| MMG standard (Yasukawa & Yoshimura 2015) | CONFIRMÉ | Le §5.1 dit bien que les masses ajoutées viennent des abaques de Motora, que f_α vient de la formule de Fujii (éq. 38), que la résistance est extrapolée en 3D avec Schoenherr, et que w_P0 vaut 0,40 (maquette L7) et 0,35 (navire réel). **Aucune occurrence de twin, multi ou thruster dans le texte.** Équations 9–11, 15–16 et 18–25 relues. Le tableau 2 donne des combinaisons (par ex. X′vr + m′ + m′y = 0,518 ; Y′R − m′ − m′x = −0,233) ; le tableau 3 donne les dérivées pures. |
| Kijima 1990, d'après Kim & Lee 2021 | CONFIRMÉ, avec un ajout | Formules (éq. 7) et tableau 1 relus : 13 maquettes, L/B 4,5–6,9, Cb 0,52–0,84 ; B/d 2,4–4,1 (mon calcul). **Ajout :** l'E-Flexer a L/B = 7,28 et B/d = 4,34, il est **hors domaine**. J'ai contrôlé ma conversion vers la convention MMG sur le KVLCC2 (§ 3.4). |
| Kijima 1990, notice TRID | NON REVÉRIFIÉ | |
| Yoshimura & Ma 2003 | CONFIRMÉ, puis **ÉCARTÉ** | Domaine lu : 2,6 < L/B < 5,2 ; 0,37 < d/B < 0,46 (navires de pêche). L'E-Flexer est hors domaine. |
| pymaneuvering | CONFIRMÉ, puis **ÉCARTÉ comme source de valeurs** | Défauts vus dans le code : R′0 « ARBITRARY » (l. 697) ; t_P = −0,27 par défaut (l. 647) ; Y′vrr divisé par d au lieu de B (l. 624). |
| Yoshimura & Masumoto 2012 | ÉCARTÉ | Formules connues seulement par un code, original non trouvé. |
| Clarke 1983, code MSS | CONFIRMÉ | `clarke83.m`, l. 77–84, lu : normalisation ½ρL³ (masses) et ½ρL²U (amortissements) ; pour passer au MMG, multiplier par L/d. Söding : A11 = 2,7ρ∇^(5/3)/L². |
| Taimuri et al. 2020 | CONFIRMÉ | Éq. 24 (méthode de référence) ; γ_R de Lee & Shin (éq. 20) ; décrochage supposé à 30° ; w et t de Holtrop. FSB : 216,8 / 32,2 / 7,2 / Cb 0,661 (données Luhmann 2009). Hélices : D 5,2 m, P/D 1,167, AE/A0 0,936, Z = 5, x_P = −104,2 m. Safran (tableau 3) : A_R 20 m², Λ 1,59, x_R −108,4 m, 5 °/s. Avec les formules empiriques, la vitesse de giration est surestimée de 35 % ; navire de référence : Yasukawa & Hirata 2013. |
| Holtrop & Mennen, formules bi-hélice | CONFIRMÉ et **CORRIGÉ** | Le premier coefficient est bien **C_B** : l'OCR lisait « Cp ». Chalfant et al. (MIT/NOAA) reproduisent : w = 0,3095·C_B + 10·C_V·C_B − 0,23·D/√(BT) et t = 0,325·C_B − 0,1885·D/√(BT). Pour η_R bi-hélice, c'est bien C_P : 0,9737 + 0,111(C_P − 0,0225·lcb) − 0,06325·P/D. Keller : K = 0,1 en bi-hélice lent, 0,0 en bi-hélice rapide (> 20 nd selon Chalfant). Domaine de la méthode, d'après Birk cité par Chalfant : C_P 0,55–0,85 ; L/B 3,9–9,5. |
| Série B, code MSS `wageningen.m` | CONFIRMÉ | Somme Σ C·J^s(P/D)^t(AE/A0)^u Z^v, coefficients dans WageningData.mat, licence MIT, référence Barnitsas 1981. Le commentaire « P/D 0,5–2,5 » dépasse le domaine de la série. Čalić 2025, MARIN C/D et Yasukawa & Hirata 2013 : NON REVÉRIFIÉS. |

### 1.3 Extensions du MMG

| Constat | Verdict | Vérification |
|---|---|---|
| Okuda et al. 2021, safran unique équivalent (ESR) | CONFIRMÉ, avec des précisions | Éq. 11–20 et a_H = a_H0 + a_Hβ\|β\|, x′_H = x′_H0 + x′_Hβ\|β\| (lu). Ferry : 100 / 18 / 4,85 m ; ∇ 4 796,5 m³ ; Cb 0,549 ; x_G −2,36 m ; GM 1,5 m ; D_P 3,33 m ; P/D 0,9 ; Z = 4 ; y_P = 3,0 m ; hélices à rotation extérieure ; k_zz/L = 0,25. Safran : H_R 3,60 m ; corde 2,61 m ; Λ 1,38 ; A_R 9,40 m² ; A_R/(Ld) = 1/51,3 ; f_α 2,33. Colonne « profond » du tableau 3 reconstruite, voir § 3.4. **Écart :** en profond, le tableau donne x′_Hβ = −0,1021. |
| Okuda et al. 2022, JMST | CONFIRMÉ (métadonnées Crossref) | JMST 27:948–970 ; texte intégral payant. |
| Yasukawa et al. 2011, ferry bi-hélice avec propulseur d'étrave | CONFIRMÉ (OCR bruité) | L/B 6,25 ; B/d 3,75 ; Cb 0,53 (résumé) ; κ 0,74 ; ε 0,86 ; a_H 0,144 au point navire. À Fn = 0,1 : f_y ≈ 0,25 et f_n ≈ 0,55. À Fn = 0,2 : −f_x ≈ 1,0. Poussée à l'arrêt 14,5 t. Zig-zag 10/10 à 21,5 nd (Fn 0,284) : 1er dépassement 9,3° ; le 2e est lu « /6,3 », probablement 16,3°. |
| Yoshimura et al. 2016, équivalence √2 | CONFIRMÉ | n/√2, √2·D, aire de safran doublée ; tableau 2 ; 2y_P/L = 0,0552 et 0,1512 ; a = 1,046, c = 6,22. γ_R vaut environ la moitié de la valeur mono-hélice pour un arrière à double skeg, et une valeur normale pour des lignes d'arbres sur chaises. |
| Okuda 2019 (sens de rotation) ; Okuda 2019 (courbes K_T par bord) ; Yasukawa & Miyazawa 2001 ; Khanfir 2008 | CONFIRMÉ | Mêmes conclusions que les constats (crabe : hélice à pas fixe à rotation extérieure, hélice à pas variable à rotation intérieure ; K_T1 et K_T2 lus). |
| Okuda et al. 2024, propulseur d'étrave et safran à volet | CONFIRMÉ | Éq. 2 (X_B, Y_B, N_B = Y_B0·f_X, Y_B0·f_Y, N_B0·f_N) ; loi de commande n_B = n_B0 − G_P·ψ − r·G_D. Volet ≈ 23 % de la surface du safran. Avec volet, le déplacement latéral est plus grand de 0,2L (accostage) et 0,3L (appareillage) à t = 60 s. |
| Takenaka et al. 2024 | CONFIRMÉ | 126,5 / 21,8 / 7,0 m. Pivotement sur place : 0,5 à 1L mesuré contre près de 2L calculé ; vitesse de giration calculée environ 2 fois la mesure. |
| Takashina et al. 2024 | CONFIRMÉ | k0 0,345, k1 −0,250, k2 −0,280 ; u_R = (ε − √η·k_x)(1 − w_P)·u + √η·k_x·n·P, avec k_x = εκ ; Y_P en marche arrière avec k*_y. |
| Miyauchi et al. 2021 | CONFIRMÉ | Modèle unifié de coque (éq. 4, d'après Yoshimura, Nakao & Ishibashi, MARSIM 2009) ; t_P = 0 si n_P < 0 ; w_P = 0 si u < 0 ; γ_P et γ_N. |
| Khanfir 2011 | CONFIRMÉ (métadonnées seulement) | |
| Kondo 2015, Lee 1988, Kobayashi 1990–1994, Delefortrie 2021, Coraddu 2013, propulseurs (Okamoto, Kijima, Fujino), Chislett / Reichel, Paroka 2017, Kang 2008 | NON REVÉRIFIÉ | Hors chemin critique ; cités en « documents utiles ». |

**Sources que j'ai ajoutées et lues :** Chalfant et al. (MIT/NOAA) pour Holtrop bi-hélice, Keller et le domaine de validité ; brochure Becker Flap Rudder ; cours MEiL Varsovie sur la plaque mince à volet ; page mnvdet pour les formules de Cb (Townsin, Schneekluth & Bertram ; source web secondaire).

---

## 2. Principe : réponse à la question de l'utilisateur

- **Oui pour la structure, non pour les coefficients.** Le MMG de 2015 découpe les efforts en modules coque, hélice et safran, chacun décrit par des formules physiques (poussée K_T(J), force normale du safran, sillage, redressement de l'écoulement). Ces modules se généralisent bord par bord : les extensions publiées le font (Okuda 2021 pour le bi-hélice bi-safran, Yoshimura 2016 pour l'équivalence √2, Okuda 2024 pour le propulseur d'étrave).
- **Ce que le papier ne fournit pas.** Les coefficients du MMG 2015 ne sont **pas** fonction des dimensions : ils sortent d'essais captifs sur le KVLCC2. Pour un nouveau navire, il faut :
  1. des régressions (Kijima 1990, Clarke 1983, Holtrop), valables seulement dans leur domaine ;
  2. pour le bi-hélice, les safrans à volet et les propulseurs, les données mesurées d'un navire semblable, transposées par la « méthode de référence » de Taimuri (éq. 24).
- **Taimuri le chiffre :** appliquer directement les formules mono-hélice à un bi-hélice surestime la vitesse de giration de 35 %.
- **Conséquence.** On peut construire un E-Flexer **plausible**. Il sera calé ensuite sur la fiche pilote fournie par ETDEL, et chaque calage touche uniquement des paramètres ESTIMÉS et nommés (§ 6).

---

## 3. Grandeurs de `navire.toml`

Statut : **S** = sourcé (source en § 8) ; **E** = ESTIMÉ (méthode donnée). Les clés marquées † sont des **propositions** : le format actuel n'a qu'une hélice et un safran MMG mono, le changement de format revient à l'agent principal.

### 3.1 [identite], [sources], [dimensions]

| Clé | Valeur | St. | Source / méthode |
|---|---|---|---|
| nom | « Ferry classe E-Flexer » | – | Nom générique (règle 10, aucune marque) |
| Loa † | 214,5 m | S | NI Ferry, Deltamarin (*Estrid*), ship-technology. DFDS donne 215,9 m pour *Côte d'Opale*. |
| Lpp | 202,5 m | S | NI Ferry (*Estrid*, *Galicia*), forum Dover (*Estrid*) |
| B | 27,8 m (28,43 m hors tout) | S | Deltamarin, NI Ferry, DFDS, forum Dover |
| d | 6,4 m | S | Tirant d'eau de conception : Deltamarin (*Estrid*, *Côte d'Opale*), ship-technology. C'est celui des 22,4 nd d'essais (NI Ferry). Les 6,6–6,7 m (DFDS, NI Ferry *Galicia*, forum) sont probablement le tirant d'eau d'été ou d'échantillonnage : **E**, hypothèse non confirmée. |
| creux † | 9,5 m | S | Forum Dover (amateur) ; sert plus tard au fardage et au franc-bord |
| C_b | 0,60 (plage 0,57–0,63) | E | Townsin : 0,70 + ⅛·atan((23 − 100·Fn)/4) = 0,633 ± 0,025 à Fn = 0,254 (22 nd). Schneekluth & Bertram : 0,623. Ces courbes de navires marchands surestiment les ferries publiés (FSB 0,661 contre 0,75 pour Townsin à Fn ≈ 0,21 ; Okuda 0,549 ; Yasukawa 2011 0,53), d'où 0,60. Recaler si ETDEL obtient le déplacement. |
| deplacement_volume | 21 617 m³ (Δ ≈ 22 160 t) | E | Lpp·B·d·Cb, moulé. Contrôle : Δ − 9 777 tpl ≈ 12 400 t de navire lège si le port en lourd est donné à 6,4 m (non vérifiable). |

### 3.2 [masse]

| Clé | Valeur | St. | Méthode |
|---|---|---|---|
| masse_volumique_eau | 1025 kg/m³ | E | Même hypothèse que pour le KVLCC2 |
| x_G | −4,8 m | E | Même x_G/L que le ferry d'Okuda 2021 (−2,36 m sur 100 m, soit −0,0236) |
| y_G | 0 | – | Symétrie |
| k_zz | 0,25 | E | Okuda 2021 prend k_zz/L = 0,25 ; MSS : R66 ≈ 0,25L pour les petits navires |
| z_G, k_xx, k_yy | non renseignés | – | Roulis : demander GM et KG à ETDEL (pour mémoire, Okuda 2021 : GM 1,5 m sur 100 m) |

### 3.3 [coque] : masses ajoutées (Cb = 0,60)

Méthode retenue : méthode de référence de Taimuri (éq. 24). On applique C_EF = C_approx(EF) × C_mesuré(Okuda) / C_approx(Okuda), avec Söding pour m′x et Clarke pour m′y et J′z. Les valeurs du navire de référence ont été obtenues par les abaques de Motora, comme dans le MMG.

| Clé | Valeur | St. | Calcul / plage |
|---|---|---|---|
| m_x_prime | 0,004 | E | Söding EF 0,0084 × (0,007/0,0152). Plage 0,004–0,008. |
| m_y_prime | 0,099 | E | Clarke EF 0,131 × (0,134/0,177). Plage 0,10–0,13. |
| J_z_prime | 0,0074 | E | Clarke EF 0,0082 × (0,008/0,0089). Plage 0,0067–0,0082. |

Contrôle sur le KVLCC2 : Clarke donne m′y 0,244 contre 0,223 (Motora) et J′z 0,0126 contre 0,011 ; Söding donne m′x 0,036 contre 0,022. Ces formules surestiment, d'où le rapport à la référence.

### 3.4 [coque] : dérivées hydrodynamiques

Conversion de Kijima vers la convention MMG (β = −v′) :

- Y′v = −[(π/2)k + 1,4·Cb·B/L], avec k = 2d/L
- Y′r = (m′ + m′x) − 1,5·Cb·B/L, avec m′ = 2·Cb·B/L
- N′v = −k
- N′r = −0,54k + k²

**Contrôle de la conversion sur le KVLCC2** (calculé, puis comparé au tableau 3 de Y&Y) :

| Dérivée | Kijima | Tableau 3 |
|---|---|---|
| Y′v | −0,410 | −0,315 |
| Y′r | 0,095 | 0,083 |
| N′v | −0,130 | −0,137 |
| N′r | −0,053 | −0,049 |

| Clé | EF (Kijima seul) | Rapport mesuré / Kijima sur le ferry d'Okuda | **Valeur retenue** | St. |
|---|---|---|---|---|
| Y_v_prime | −0,215 | 1,417 (−0,412 / −0,291) | **−0,304** | E |
| Y_r_prime | 0,050 | 0,995 (0,056 / 0,056)* | **0,049** | E |
| N_v_prime | −0,063 | 1,320 (−0,128 / −0,097) | **−0,083** | E |
| N_r_prime | −0,030 | 1,538 (−0,0661 / −0,043) | **−0,046** | E |

\* Le libellé de cette ligne du tableau 3 d'Okuda est mal extrait (« Y′r − m′… » = 0,0491). Lu comme Y′r − m′x, il donne Y′r = 0,056, à 1 % de Kijima. **À vérifier sur l'image du PDF avant usage.**

**Termes non linéaires, ESTIMÉS par similitude.** On reprend tels quels les coefficients sans dimension du ferry d'Okuda (bi-hélice, chaises d'arbres, eau profonde, tableau 3, colonne réalignée sur le texte brut) :

- X′vv −0,0821 ; « X′vr − m′y » 0,097 (même réserve de libellé) ; X′rr −0,0036 ; X′vvvv 0,632
- Y′vvv −0,1712 ; Y′vvr −0,801 ; Y′vrr −0,632 ; Y′rrr −0,0270
- N′vvv −0,378 ; N′vvr −0,641 ; N′vrr −0,145 ; N′rrr −0,0352

**Valeurs atypiques** (|N′vvv| > |Y′vvv|) : relire sur le PDF. Kijima n'est pas transposable ici : sa forme est quadratique en |β|β, alors que le MMG est cubique.

**Résistance.** `resistance = "holtrop_mennen_cale"` †. Calculer une courbe R(U) par Holtrop & Mennen 1982/1984 (dans le domaine : C_P ≈ 0,61, L/B 7,28), avec les appendices bi-hélice : 1 + k2 = 2,8 pour les safrans compensés, 3,0 pour les chaises d'arbres (scan de 1982, OCR). Puis caler sur l'essai E1 (§ 5). **Utiliser une courbe R(U) plutôt qu'un R′0 constant** : à Fn ≈ 0,25 la résistance de vagues fait varier R′ avec la vitesse, ce qui fausserait l'essai sur une ligne d'arbres à 18,5 nd.

### 3.5 [[helices]] × 2 (pas variable)

| Clé | Valeur | St. | Source / méthode |
|---|---|---|---|
| type | « CPP » avec mise en drapeau | S | NI Ferry, Riviera 2020, Cruise Ship Industry |
| D_P | 4,6 m (plage 4,4–5,0) | E | D/T des ferries publiés : 0,69 (Okuda), 0,72 (FSB). Coefficient de charge à 22,4 nd ≈ 0,8 (calcul ci-dessous). |
| Z, AE_A0 † | 4 ; 0,6–0,7 | E | Keller (via Chalfant) : AE/A0 = (1,3 + 0,3Z)·T/((p0 − pv)·D²) + K, avec K = 0 (bi-hélice > 20 nd). T ≈ 710 kN par hélice, moyeu à 3,8 m d'immersion : 0,61 (Z = 4), 0,68 (Z = 5). |
| P_D_nominal †, regime | P/D ≈ 1,0–1,2 ; n ≈ 150–165 tr/min | E | Ordre de grandeur (série B). V_A = V(1 − w), T = R/(2(1 − t)), R tiré de 0,9 × 25 200 kW avec η_D ≈ 0,65 (ESTIMÉ). À **recalculer au banc** avec la série B. |
| x_P_prime | −0,48 | E | FSB : −104,2 / 216,8 = −0,481 |
| y_P | ±5,0 m | E | y_P/B = 0,167 (Okuda) à 0,20 (Yoshimura 2016, cargo bi-hélice classique). 2y_P/D ≈ 2,2 : au-delà de 2D, Yoshimura 2016 ne trouve plus d'effet du sillage de l'autre hélice. |
| sens_rotation † | extérieur | E | Inconnu. Effet presque nul en eau profonde sur la giration, le zig-zag et l'arrêt (Okuda 2019). Déterminant pour le crabe (§ 4.6). |
| t_P | 0,105 | E | Okuda 2021 (tableau 3, profond). Contrôle Holtrop bi-hélice : t = 0,325·C_B − 0,1885·D/√(BT) = 0,13. |
| sillage † | w_Pmax 0,330 ; β_Pmax 0,350 ; C_0 −8,0 | E | Okuda 2021, éq. 15 et tableau 3. Contrôle : w_P(β_P = 0) = 0,124 pour Okuda, contre 0,118 par Holtrop bi-hélice (w = 0,3095·C_B + 10·C_V·C_B − 0,23·D/√(BT), avec C_V ≈ 0,0019, C_F ITTC-57 à Re = 1,96·10⁹). Les deux concordent. |
| K_T, K_Q | Série B de Wageningen, P/D 0,6–1,4 | S / E | Coefficients de MSS `WageningData.mat` (MIT ; Barnitsas 1981) à transcrire une fois, avec leur source. **Hors de 0,6–1,4 et en pas inversé : ESTIMÉ**, voir § 4.2. |

### 3.6 [machine] † et transmetteur

| Clé | Valeur | St. | Source / méthode |
|---|---|---|---|
| puissance_max_par_ligne | 12 600 kW | S | Cruise Ship Industry, Riviera 2020 ; total de 25 200 kW (NI Ferry) |
| prise_de_force | 2 × 2 600 kW | S | NI Ferry, ship-technology. Hors service pour les essais (E). |
| mode | régime d'hélice constant, pas commandé | E | Combinateur inconnu. Le variateur sur bus continu (ship-technology) permet aussi un régime variable. **À demander à ETDEL.** |
| vitesse de variation du pas, temps de mise en drapeau | inconnus | E | À fixer par ETDEL |
| organes du poste | 2 leviers de pas | S | Doc 50. Le format `[transmetteur]` ne porte que des régimes : extension à décider par l'agent principal. |

### 3.7 [[safrans]] × 2 (à volet, un derrière chaque hélice)

| Clé | Valeur | St. | Source / méthode |
|---|---|---|---|
| helice | 0 (tribord) et 1 (bâbord) | S | Moyeux intégrés aux bulbes de safran (NI Ferry, *Galicia*) |
| y_R | = y_P = ±5,0 m | S (alignement) / E (valeur) | Idem |
| x_R_prime | −0,5 | E | Convention MMG ; FSB −108,4 / 216,8 = −0,500 |
| H_R | 5,0 m | E | H_R ≈ 1,08·D (FSB 1,084, Okuda 1,081) ; donne η = D/H_R ≈ 0,92 |
| A_R (par safran) | 16,6 m² | E | Λ = 1,5 (entre Okuda 1,38 et FSB 1,59) ; A_R/(L·d) = 1/78 par safran, comme le FSB (Okuda : 1/51) |
| f_alpha | 2,45 | E | Fujii 6,13Λ/(Λ + 2,25), méthode d'Okuda 2021 |
| t_R ; a_H0 ; a_Hβ ; x_H0′ ; x_Hβ′ | 0,043 ; 0,229 ; −0,217 ; −0,508 ; −0,1021 | E | Okuda 2021, tableau 3 profond (identifiés en ESR) |
| ε ; κ ; γ_R (les deux signes) ; l_R′ | 0,79 ; 0,72 ; 0,385 ; −0,800 | E | Idem. Recoupement Yasukawa 2011 : κ 0,74, ε 0,86. |
| volet † : c_f/c ; k_F ; τ | 0,23 ; 1,0 ; τ_ideal = 0,586 (borne haute) | E | c_f/c : volet ≈ 23 % de la surface (Okuda 2024). k_F = angle du volet sur le safran / angle de barre : 45° de barre donnent 90° de volet, soit 45° relatifs (Becker ; fabricant différent de MM-Offshore). τ par la plaque mince : τ = (π − θ_f + sin θ_f)/π, avec cos θ_f = 2·c_f/c − 1 (cours MEiL). |
| barre_max_deg | 35 (45 si ETDEL le confirme) | E | SOLAS (35° à 30°) ; Becker conçoit ses safrans à volet pour 45° et jusqu'à 65° en crabe |
| vitesse_barre_deg_s | 2,32 | E | Moyenne SOLAS : 65° en 28 s. FSB : 5 °/s (Taimuri, tableau 3), plausible avec deux pompes. **À confirmer par ETDEL.** |

### 3.8 [[propulseurs]] × 3 (étrave)

| Clé | Valeur | St. | Source / méthode |
|---|---|---|---|
| nombre | 3 (version *Côte d'Opale*) ; 2 sur *Stena Estrid* | S | DFDS, Baird ; NI Ferry |
| puissance | 2 400 kW chacun | S (2 premiers) / E (3e) | NI Ferry : WTT24 CP. Le 3e est supposé identique. |
| T_B0 (poussée à l'arrêt) | 288 kN chacun (plage 240–336) | E | 0,10 à 0,14 kN/kW, ratio relevé sur une fiche commerciale (DTG DT-0560) **non vérifiée**, page renvoyant une erreur 403. **Paramètre de calage.** |
| x_B | +89, +85, +81 m (0,44 / 0,42 / 0,40 L) | E | Références : 0,41L (Yasukawa 2011), 0,443L (Okuda 2024, Takenaka 2024) |
| f_X, f_Y, f_N (Fn) | (0, 1, 1) à Fn = 0 ; f_Y ≈ 0,25 et f_N ≈ 0,55 à Fn = 0,1 ; f_X ≈ −1,0 à Fn = 0,2 | S (points) / E (entre les points) | Yasukawa 2011, ferry bi-hélice. Interpolation linéaire. Fn = 0,1 correspond à 8,7 nd pour 202,5 m. |
| propulseur arrière | aucun | S | Riviera 2021 (*Salamanca*) ; aucune fiche E-Flexer n'en mentionne |
| stabilisateurs | ailerons rétractables | S | NI Ferry ; non modélisés avant le roulis |

### 3.9 [essais] et sections ultérieures

- **vitesse_essai_noeuds** = 22,4 au tirant d'eau de 6,4 m (S, NI Ferry).
- **Fardage :** non traité ici (aucune source vérifiée). Méthode à choisir par l'agent hydro, ou surfaces relevées par ETDEL.

---

## 4. Extensions du MMG à coder

### 4.1 Hélices par bord (Okuda 2021, éq. 11–15 ; régime et pas par ligne : extension ESTIMÉE)

```
T_i   = ρ · n_i² · D⁴ · K_T(J_Pi, P/D_i)                         i = 1 tribord, 2 bâbord
J_Pi  = (u − y_Pi·r)(1 − w_Pi) / (n_i·D)                         y_P1 = +y_P, y_P2 = −y_P
β_P   = β − x′_P·r′
w_P1  = w_Pmax · exp{C_0·(β_P − β_Pmax)²}
w_P2  = w_Pmax · exp{C_0·(β_P + β_Pmax)²}                        [signe ESTIMÉ par symétrie ; le texte extrait donne la même expression pour les deux bords]
X_P   = (1 − t_P)(T_1 + T_2)
Y_P   = 0                                                        (marche avant)
N_P   = (1 − t_P)(T_2 − T_1)·y_P                                 (cohérent avec N = x·Y − y·X)
Q_i   = ρ · n_i² · D⁵ · K_Q / η_R  → puissance 2π·n_i·Q_i ≤ 12 600 kW par ligne
```

η_R bi-hélice (Holtrop, via Chalfant) : 0,9737 + 0,111(C_P − 0,0225·lcb) − 0,06325·P/D.

### 4.2 Pas variable, quatre quadrants et basse vitesse

- **Pas avant, P/D de 0,6 à 1,4 :** série B (S).
- **Petits pas, pas inversé, U → 0 : ESTIMÉ.** Aucune série CPP ouverte n'existe (MARIN C/D réservées). On s'inspire de Takashina 2024 :
  - T = ρD²{k0·nD|nD| + k1·nD|u_P| + k2·u_P|u_P|}, avec des coefficients fonction du pas ;
  - en pas inversé, k0 et k1 sont multipliés par α_k ≈ 0,6. Cette valeur vient d'une hélice à pas fixe en rotation inverse et n'est transposée qu'à titre d'analogie (E) ;
  - **à caler** sur le rapport des poussées arrière/avant au point fixe, si ETDEL le connaît.
- **Règles de quadrant** (Miyauchi 2021) : t_P = 0 si la poussée est inversée ; w_P = 0 si u < 0. Pour une hélice à pas variable, la condition « n_P < 0 » se lit « pas < 0 » (E).
- **Hélice en drapeau** (aucune source) : K_T = 0, K_Q = 0, traînée négligée (E). Cela biaise vers le haut la vitesse sur une seule ligne : en tenir compte dans le critère E2.

### 4.3 Safrans

**(a) Fonctionnement symétrique, modèle ESR d'Okuda 2021 (S) :**

```
X_R = −(1 − t_R)·F_N·sin δ
Y_R = −(1 + a_H)·F_N·cos δ
N_R = −(x_R + a_H·x_H)·F_N·cos δ
F_N = ½ρ·(2A_R)·U_R²·f_α·sin α_R
v_R = U·γ_R·β_R,   avec β_R = β − l′_R·r′
u_R = ε·u_P·√η·{1 + κ(√(1 + 8K_T/(πJ_P²)) − 1)} + (1 − η)       [J_P, K_T, u_P : moyennes des deux bords]
a_H = a_H0 + a_Hβ·|β|
x′_H = x′_H0 + x′_Hβ·|β|
```

**(b) Fonctionnement découplé : pas différents, ou barre différente sur chaque bord (ESTIMÉ).** Appliquer les coefficients de l'ESR safran par safran ; on retrouve l'ESR quand les deux bords sont identiques :

```
F_Ni = ½ρ·A_R·U_Ri²·f_α·sin α_Ri          (u_Ri tiré de l'hélice i)
X_R  = −(1 − t_R)·Σ F_Ni·sin δ_i
Y_R  = −(1 + a_H)·Σ F_Ni·cos δ_i
N_R  = −(x_R + a_H·x_H)·Σ F_Ni·cos δ_i + Σ y_Ri·(1 − t_R)·F_Ni·sin δ_i     [bras de levier géométrique ; s'annule si les deux bords sont égaux]
```

**À basse vitesse** (Takashina 2024, S pour une hélice à pas fixe) :
u_Ri = (ε − √η·k_x)(1 − w_P)·u + √η·k_x·n_i·P_i, avec k_x = εκ et P_i le **pas en mètres**, ce qui convient naturellement au pas variable. En pas inversé, le second terme est multiplié par α_C ≈ 0,25 (E, par analogie).

**(c) Volet (ESTIMÉ).** Aucune formule publiée de force normale d'un safran à volet n'a été trouvée.

```
α_eff,i = α_Ri + τ_eff·k_F·δ_i
F_Ni    = ½ρ·A_R·U_Ri²·f_α·sin(min(|α_eff,i|, α_s))·signe(α_eff,i)
```

- 0 ≤ τ_eff ≤ τ_ideal = 0,586 : bouton de calage (§ 6).
- α_s, angle de décrochage effectif : ESTIMÉ, 30° dans l'hypothèse de Taimuri pour un safran classique ; à caler.
- Dans le domaine linéaire, l'effort est au plus ≈ 1,59 fois celui d'un safran classique au même angle de barre.

### 4.4 Propulseurs d'étrave (forme d'Okuda 2024, éq. 2)

```
X_BT = Σ_i T_B0,i·c_i·f_X(Fn)
Y_BT = Σ_i T_B0,i·c_i·f_Y(Fn)
N_BT = Σ_i x_B,i·T_B0,i·c_i·f_N(Fn)
```

- c_i ∈ [−1, 1] : ordre du propulseur i, avec une rampe de montée ESTIMÉE.
- f_X, f_Y, f_N d'après Yasukawa 2011 (§ 3.8).
- Sommation simple : **aucune source sur l'interaction entre propulseurs voisins (E).**

### 4.5 Coque à basse vitesse (modèle unifié, Yoshimura et al. 2009, lu via Miyauchi 2021, éq. 4)

```
X_H = ½ρLd·[X′0(F) + (X′0(A) − X′0(F))·|β|/π]·u·U + X′vr·L·v_m·r
Y_H = ½ρLd·[Y′v·v_m·|u| + Y′r·L·r·u] − ½ρd·∫ C_D·|v_m + C_rY·r·x|·(v_m + C_rY·r·x) dx
N_H = ½ρL²d·[N′v·v_m·u + N′r·L·r·|u|] − ½ρd·∫ C_D·|v_m + C_rN·r·x|·(v_m + C_rN·r·x)·x dx
```

L'intégrale court de −L/2 à +L/2. La forme |β|/π est ma lecture du texte extrait. C_D, C_rY et C_rN ont été identifiés par CMA-ES chez Miyauchi ; **pour l'E-Flexer : ESTIMÉS, à caler sur l'évitage (E7).** Le raccord entre ce modèle et les polynômes cubiques du MMG en route est une décision de l'agent hydro (E).

### 4.6 Petits fonds (J5)

- Okuda 2021 publie aussi les jeux de coefficients à h/d = 1,5 et 1,2 du ferry de référence.
- Méthode ESTIMÉE : appliquer aux termes **linéaires** de l'E-Flexer le rapport C(h/d)/C(profond) du navire de référence.
- Prendre les termes non linéaires et d'interaction tels quels : leurs rapports sont instables (Y′vvv passe de −0,17 à −14,9).
- Le sens de rotation devient déterminant pour le déplacement latéral en eau peu profonde (Okuda 2019).

---

## 5. Essais de plausibilité (banc d'essais)

| # | Essai | Critère | Source |
|---|---|---|---|
| E0 | **Validation du code bi-hélice** sur le ferry d'Okuda avec ses coefficients publiés | Giration à 35° en eau profonde : A_D/L ≈ 2,96–3,05 et D_T/L ≈ 2,96–3,11 (calculs et essai libre, fig. 8). Conditions d'essai à relire au §5 d'Okuda 2021. | Okuda 2021 |
| E0b | Non-régression de l'estimateur | Sur le ferry d'Okuda, l'estimateur rend exactement ses dérivées linéaires (par construction). Sur le KVLCC2, consigner les écarts de Kijima (Y′v +30 %, t_R 0,22 contre 0,387, γ_R 0,20 contre 0,40/0,64). | Ce document, § 3.4 |
| E1 | Vitesse et puissance, 2 lignes, T = 6,4 m | **22,4 nd** à 85–90 % de 25 200 kW (E, doc 90) ; 22 nd en service. Bouton : courbe R(U). | NI Ferry |
| E2 | Une seule ligne, l'autre en drapeau | V_max ≈ **18–18,5 nd** à 12 600 kW au plus, sans dépasser le couple ; barre de route faible (à juger par ETDEL). Ordre de grandeur : P ∝ V^3 à V^4 donne 10 600 à 12 800 kW à 18,5 nd, depuis 90 % de la PMC à 22,4 nd. | Cruise Ship Industry, NI Ferry |
| E3 | Giration à la barre maximale | MSC.137(76) : A_D ≤ 4,5L, D_T ≤ 5L. Bande plausible : A_D/L et D_T/L ≈ 3 à 3,5 (E, ferries bi-hélice publiés). Bouton : τ_eff. Puis fiche pilote d'ETDEL. | Doc 10 ; Okuda 2021 |
| E4 | Zig-zag 10/10 et 20/20 | L/V = 202,5/11,32 = 17,9 s, donc 1er dépassement ≤ 13,9°, 2e ≤ 30,9°, 20/20 ≤ 25°. Référence : 9,3° et ≈ 16,3° (10/10, Fn 0,284). | Doc 10 ; Yasukawa 2011 |
| E5 | Giration initiale 10° | ≤ 2,5L | Doc 10 |
| E6 | Arrêt d'urgence, pas tout en arrière depuis 22 nd | ≤ 15L (≈ 3,0 km) ; valeur réaliste selon ETDEL | Doc 10 |
| E7 | **Évitage sur place** : 3 propulseurs seuls, puis avec lignes en opposition et volets à la barre | r établi, temps pour 90° et 180°, point de pivot ; critère ETDEL. **Prudence :** Takenaka 2024 obtient avec un modèle de ce type un pivotement 2 fois trop large. Bouton : C_D, et T_B0 si besoin. | Doc 90 ; Takenaka 2024 |
| E8 | Efficacité des propulseurs en route (4, 6, 8,7 nd) | Y_BT/Y_B0 ≈ 0,25 et N_BT/N_B0 ≈ 0,55 à Fn = 0,1 | Yasukawa 2011 |
| E9 | Crabe (propulseurs + lignes en opposition + safrans) | Possible en eau profonde. En eau peu profonde : sensible au sens de rotation (pas fixe extérieur ou pas variable intérieur recommandés). | Yasukawa & Miyazawa 2001 ; Okuda 2019 |

---

## 6. Limites

1. **Aucune donnée E-Flexer** sur les formes, Cb, D, régime, surface des safrans, géométrie du volet, angle de barre maximal, poussée des propulseurs, ni aucun essai de manœuvre. Tout cela est ESTIMÉ.
2. **Extrapolation.** L/B = 7,28 et B/d = 4,34 dépassent la base de Kijima (L/B ≤ 6,9) et les ferries de référence (Okuda 5,56 ; Yasukawa 2011 6,25 ; FSB 6,73).
3. **Coefficients ESR** identifiés à régime et barre égaux sur les deux bords. Leur emploi découplé (§ 4.3 b) est une extrapolation ; les modèles mesurés (Delefortrie & Eloot 2021) sont payants.
4. **Pas variable :** aucune série ouverte ; la série B à pas variable et le pas inversé sont des approximations. **Volet :** pas de formule publiée vérifiée, τ par la plaque mince n'est qu'une borne haute. **Hélice en drapeau :** traînée inconnue.
5. **Propulseurs :** rapport kN/kW non vérifié ; effet de la vitesse connu sur un seul ferry et à deux Fn ; interaction entre trois propulseurs voisins inconnue ; modèles de pivotement peu fiables d'après la littérature.
6. **Tableau 3 d'Okuda transcrit depuis le texte extrait :** libellés des combinaisons ambigus (« X′vr − m′y », « Y′r − m′… ») ; vérifier aussi si les dérivées sont pures ou combinées, comme dans le tableau 2 de Y&Y. À relire sur l'image avant d'écrire `navire.toml`.
7. **Règle de calage.** On ne cale que des paramètres ESTIMÉS et nommés : R(U) via C_A ou (1 + k), τ_eff, T_B0, C_D, α_s. Chaque calage est consigné avec l'essai cible. On ne touche jamais aux valeurs publiées d'Okuda ni aux formules sources.
8. **Données à obtenir d'ETDEL**, par priorité :
   1. fiche pilote ou poster de passerelle (giration, arrêt) ;
   2. déplacement à 6,4 m ;
   3. D et régime des hélices, mode combinateur ;
   4. angle de barre maximal, vitesse de barre, angle du volet ;
   5. poussée des propulseurs ;
   6. GM et KG.

---

## 7. Références

### 7.1 Documents utilisés (ouverts et lus le 26/10/2026)

1. Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering predictions. *J Mar Sci Technol* 20:37–52. https://link.springer.com/content/pdf/10.1007/s00773-014-0293-y.pdf. Libre. Lu : §5.1 (Motora, Fujii, Schoenherr, w_P0 0,40/0,35), éq. 9–25, tableau 2 (X′vr + m′ + m′y = 0,518).
2. Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow water maneuvering simulation of a twin-screw ship by the MMG-based equivalent single rudder model. *Conf. Proc. JASNAOE* 32:479–484. https://www.jstage.jst.go.jp/article/conf/32/0/32_479/_pdf/-char/ja. Libre. Lu : éq. 11–20 ; N_P = (1 − t_P)(T_2 − T_1)·y_P ; tableaux 1 à 3.
3. Okuda R. et al. (2022). *J Mar Sci Technol* 27:948–970. doi:10.1007/s00773-022-00881-x. Payant ; métadonnées Crossref seulement.
4. Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). Hydrodynamic force characteristics on maneuvering of a twin-propeller twin-rudder ship with bow thruster. *J. Japan Inst. Navig.* 125:209–219. https://www.jstage.jst.go.jp/article/jin/125/0/125_KJ00007563185/_pdf/-char/ja. Libre (scan OCR). Lu : L/B 6,25 ; κ 0,74 ; ε 0,86 ; f_y 0,25 et f_n 0,55 à Fn 0,1.
5. Yoshimura Y., Kondo M., Nakano T., Yamashita R. (2016). Equivalent simple mathematical model for the manoeuvrability of twin-propeller ships under the same propeller-rps. *J. JASNAOE* 24:157–166. doi:10.2534/jjasnaoe.24.157. Libre. Lu : tableau 2 ; a = 1,046 ; c = 6,22.
6. Okuda R., Yasukawa H., Hirata N., Matsuda A. (2024). A study on berthing and unberthing of a single-shaft ship with a bow thruster. *J Mar Sci Technol* 29:53–74. https://link.springer.com/content/pdf/10.1007/s00773-023-00968-z.pdf. CC BY 4.0. Lu : éq. 2 ; propulseur à 0,443L ; volet ≈ 23 %.
7. Okuda R., Suzuki T. et al. (2019). Effect of propeller rotation direction… *Conf. Proc. JASNAOE* 28:511–516. https://www.jstage.jst.go.jp/article/conf/28/0/28_511/_pdf/-char/ja. Libre. Conclusions lues.
8. Okuda R. et al. (2019). Maneuvering simulations of a twin-propeller and twin-rudder ship by an ESR model. *Conf. Proc. JASNAOE* 29:477–482. https://www.jstage.jst.go.jp/article/conf/29/0/29_477/_pdf/-char/ja. Libre. Lu : K_T1 = 0,4140 − 0,3302J − 0,1172J².
9. Takenaka A., Matsuda A., Yasukawa H. (2024). Turning simulations of a ship using side thrusters. *Conf. Proc. JASNAOE* 39:283–290. https://www.jstage.jst.go.jp/article/conf/39/0/39_283/_pdf/-char/ja. Libre. Lu : pivotement 0,5–1L mesuré contre ≈ 2L calculé.
10. Takashina J., Yasukawa H., Ito M. (2024). Simplified mathematical model… low-speed manoeuvring (2nd report). *Conf. Proc. JASNAOE* 39:245–254. https://www.jstage.jst.go.jp/article/conf/39/0/39_245/_pdf/-char/ja. Libre. Lu : u_R = C_u·u + C_n·nP ; k_x = εκ.
11. Miyauchi Y., Maki A., Umeda N., Rachman D.M., Akimoto Y. (2021). System parameter exploration of ship maneuvering model for automatic docking/berthing using CMA-ES. arXiv:2111.06124. https://arxiv.org/pdf/2111.06124. Libre. Lu : éq. 4 et réf. 41.
12. Khanfir S. et al. (2008). Mathematical model for maneuverability… twin-propeller twin-rudder ship. *Conf. Proc. JASNAOE* 7K:57–60. https://www.jstage.jst.go.jp/article/conf/7K/0/7K_57/_pdf/-char/ja. Libre. Lu : navire de 49,0 × 14,0 × 2,65 m.
13. Yasukawa H., Miyazawa M. (2001). Crabbing performance of a twin screw vessel with bow thruster. *J. SNAJ* 190:181–189. https://www.jstage.jst.go.jp/article/jjasnaoe1968/2001/190/2001_190_181/_article/-char/en. Résumé lu (maquette de 7,10 m).
14. Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). A 6-DoF maneuvering model for the rapid estimation of hydrodynamic actions in deep and shallow waters. *Ocean Eng.* 218:108103. https://acris.aalto.fi/ws/portalfiles/portal/52676716/FINAL_PUBLISHED_PAPER.pdf. CC BY-NC-ND. Lu : éq. 24, tableaux 1–3, §5.2.
15. Kim S.-H., Lee C.-K. (2021). Estimation of maneuverability of trawl fishing vessel using an analytical method. *J. Mar. Sci. Eng.* 9:854. https://mdpi-res.com/d_attachment/jmse/jmse-09-00854/article_deploy/jmse-09-00854.pdf. CC BY. Lu : éq. 7 et tableau 1 (formules de Kijima et al. 1990, *J. SNAJ* 168:141–148).
16. Yoshimura Y., Ma N. (2003). Manoeuvring prediction of fishing vessels. MARSIM'03. https://eprints.lib.hokudai.ac.jp/repo/huscap/all/757/MARSIM2003.PDF. Libre. Lu : domaine 2,6 < L/B < 5,2 (écarté).
17. Fossen T.I. MSS : `clarke83.m`, `addedMassSurge.m`, `wageningen.m`, LICENSE (MIT). https://github.com/cybergalactic/MSS. Lus en entier.
18. Paulig N. pymaneuvering, `dynamics.py`. https://github.com/nikpau/mmgdynamics. MIT. Lu : l. 568–700 (écarté).
19. Holtrop J., Mennen G.G.J. (1982). An approximate power prediction method. *ISP* 29:166–170 ; Holtrop J. (1984), *ISP* 31. Scan : https://moodle2.units.it/pluginfile.php/493107/mod_resource/content/0/Holtrop%20calcolo%20statistico%20resistenza.pdf. Lu : formules bi-hélice (OCR) ; 1 + k2 = 2,8 et 3,0.
20. Chalfant J.S., Bonfiglio L., Chryssostomidis C. *Decarbonization of the Cargo Shipping Fleet*. MIT Sea Grant, dépôt NOAA. https://repository.library.noaa.gov/view/noaa/38565/noaa_38565_DS1.pdf. Libre. Lu : w, t et η_R bi-hélice en C_B ; Keller (K = 0,1 / 0,0) ; domaine de Birk.
21. Warsaw University of Technology, MEiL. *Aerodynamics I, L03 : thin airfoil theory*. https://meil.pw.edu.pl/content/download/29675/155205/file/Aerodynamics_L03.pdf. Lu : C_L = 2πα + 2(π − θ_f + sin θ_f)·tan β_f, avec cos θ_f = 2f − 1.
22. Becker Marine Systems. *Becker Flap Rudder* (brochure 2.1). https://becker-marine-systems.com/fileadmin/redakteure/bilder/Company/Media/Downloads/Product_brochures_NEW/2.1_Becker_Flap_Rudder.pdf. Lu : 45° de barre donnent 90° de volet ; jusqu'à 65° de barre en crabe.
23. MNV Det. *Initial Hullform Definition*. https://mnvdet.com/Post-Processors/Initial%20Hullform%20Definition.html. Source web secondaire. Lu : Townsin (via Watson & Gilfillan) ± 0,025 ; Schneekluth & Bertram.
24. NI Ferry Site : *Stena Estrid*, https://www.niferry.co.uk/stena-estrid-stena-line/ ; *Galicia*, https://www.niferry.co.uk/galicia-brittany-ferries/ ; synthèse E-Flexer, https://www.niferry.co.uk/stena-e-flexer-overview/. Site d'amateur. Lus.
25. Deltamarin, références RoPax : https://deltamarin.com/references/ropax_ferry/stena-estrid/ et https://deltamarin.com/references/ropax_ferry/cote-dopale/. Lues.
26. Riviera Maritime Media : E-Flexer (21/02/2020), https://www.rivieramm.com/news-content-hub/news-content-hub/stenarsquos-e-flexer-ferries-how-they-achieved-high-energy-efficiency-levels-58224 ; safrans (29/05/2018), https://www.rivieramm.com/opinion/incremental-gains--rudders-at-the-forefront-of-design-innovation-24600 ; *Salamanca* (20/01/2021), https://www.rivieramm.com/news-content-hub/first-lng-powered-ferry-to-serve-uk-takes-to-the-water-62904 ; *Ala'suinu* (17/06/2024), https://www.rivieramm.com/news-content-hub/news-content-hub/enter-10th-e-flexer-with-its-series-of-firsts-81086. Lus.
27. *Stena Estrid's propulsion package unveiled*, Cruise Ship Industry (13/01/2020). https://www.cruise-ship-industry.com/stena-estrids-propulsion-package-unveiled/. Lu.
28. DFDS (17/05/2021), *Côte d'Opale delivered to DFDS*, https://www.dfds.com/en/about/media/news/cotedopale-delivered-to-dfds ; Baird Maritime (06/09/2021), https://www.bairdmaritime.com/work-boat-world/passenger-vessel-world/ro-pax/vessel-review-cote-dopale-new-215m-ro-pax-for-dfds-dover-calais-route/. Lus.
29. Dover Ferry Photos Forums, *MV Stena Estrid – past and present*. https://www.doverferryphotosforums.co.uk/mv-stena-estrid-past-and-present/. Forum d'amateurs. Lu.
30. Wikipedia, *E-Flexer-class ferry*, https://en.wikipedia.org/wiki/E-Flexer-class_ferry ; ship-technology, *Stena E-Flexer RoPax Ferry*, https://www.ship-technology.com/projects/stena-e-flexer-ropax-ferry/. Lus.
31. Crossref, métadonnées : Khanfir et al. (2011), *JMST* 16:472–490, doi:10.1007/s00773-011-0140-3 ; Okuda et al. (2022), *JMST* 27:948–970.

### 7.2 Documents utiles (non ouverts, ou résumé seulement)

- Yoshimura Y., Nakao I., Ishibashi A. (2009). Unified mathematical model for ocean and harbour manoeuvring. MARSIM 2009, pp. 116–124.
- Delefortrie G., Eloot K. (2021). *Ocean Eng.* 235:109347 (propulsion et barre découplées).
- Coraddu A. et al. (2013). *Ocean Eng.* 68:47–64 (asymétrie des lignes d'arbres).
- Kang D. et al. (2008). *JMST* 13:207–222.
- Lee S.K., Fujino M., Fukasawa T. (1988). *J. SNAJ* 163:109–118.
- Kondo M. et al. (2015). *J. Japan Inst. Navig.* 133:28–33.
- Kobayashi H. et al. (1992, 1994). *J. Japan Inst. Navig.* 86, 87, 91.
- Kobayashi E. (1990). MARSIM & ICSM 90, p. 447.
- Yasukawa H., Hirata N. (2013). *J. JASNAOE* 17:19–29 (navire de référence de Taimuri).
- Oosterveld M.W.C., van Oossanen P. (1975). *ISP* 22:251–262 ; Barnitsas M.M., Ray D., Kinley P. (1981), Univ. Michigan, publ. 237 ; Roddy, Hess & Faller (2006), série B en 4 quadrants, NSWCCD-50-TR-2006/004.
- Dang J. et al. (2013). The Wageningen C- and D-series propellers. FAST 2013.
- Clarke D., Gedling P., Hine G. (1983). *Trans. RINA* 125:45–68 ; Söding H. (1982), *Schiffstechnik* ; Brix J. (1993), *Manoeuvring Technical Manual*.
- Chislett M.S., Björheden O. (1966). Rapport n° 8, HyA Lyngby ; Reichel M. (2018), *Polish Maritime Research* 25(S1):74–79 ; Iglesias Baniela S. (2009), *J. Navigation* 62(4):631–642.
- Okuda R. et al. (2023). Safran à volet aux grands angles de dérive, *Applied Ocean Research* 135 (référence vue dans des résultats de recherche, non ouverte).
- Yoshimura Y., Masumoto Y. (2012). *J. JASNAOE* 14:63–73 ; Inoue S., Hirano M., Kijima K. (1981), *ISP* 28 ; Lee T.I., Shin H.S. (1998).
- OMI : résolution MSC.137(76) et MSC/Circ.1053 (critères déjà repris dans le doc 10).
- Birk L. (2019). *Fundamentals of Ship Hydrodynamics*, Wiley (domaine de Holtrop & Mennen, cité par Chalfant).

Fichiers de travail de cette vérification : PDF téléchargés, textes extraits et script de calcul dans `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\verif_fiche\`. Le calcul est dans `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\verif_fiche\scripts\calc.py`.