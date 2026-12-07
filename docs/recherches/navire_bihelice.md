<!-- ETDEL © 2026 — recherche : second navire de validation bi-hélice (document de travail, non publié) -->
## Bilan de vérification

J'ai ouvert moi-même chaque source citée pour le navire recommandé et pour le second choix. Les PDF J-STAGE ont été récupérés avec WebFetch puis convertis en texte. Pour les deux PDF scannés (Lee 1988 et Yasukawa 2011), j'ai extrait les images des pages et je les ai lues.

**Sources confirmées (existence, accès, valeurs) :**
- feuille de route locale § 15 et `CLAUDE.md` ;
- Okuda 2019A, Tableaux 1 à 5 et Fig. 4 ;
- Okuda 2019S, Tableaux 1 à 6 ;
- Okuda 2021, Tableaux 1 à 4, Fig. 4 à 11, éq. 11 à 22 ;
- Lee 1988, Tableaux 1 et 2, p. 109 à 116 ;
- Yasukawa 2011, p. 210 à 215, Tableaux 2, 3, 4 et 6, Fig. 10 ;
- Okuda 2024, éq. 2 et 6, Tableau 6 ;
- JMST 2022 (payant) ;
- Yoshimura 2016, Tableau 2 ;
- Kobayashi 1994 (page de l'article) ;
- Efremov 2023 ;
- Thrustmaster et Wärtsilä ;
- `navire.toml` du KVLCC2.

**Affirmations corrigées :**
1. **Dérivées en φ (2019A).** Il y en a 11, pas 10. Dans 2019A, elles sont estimées par la méthode de Yasukawa, Sakuno et Yoshimura (2019). La reprise des valeurs d'un car-carrier n'est écrite que dans 2021, et seulement pour l'eau peu profonde.
2. **Contrôle d'équilibre.** La masse volumique ne peut pas expliquer l'écart, car ρ s'élimine. Recalculé, l'équilibre est à 0,724 m/s, soit +1,6 %. Avec le sillage du jeu B, il est à +0,2 %.
3. **Cal.(1) et Cal.(2).** Leur définition est confirmée par le texte. Les zig-zags ne montrent que Cal.(2).
4. **Profondeur des essais libres de 2021 : point tranché.** Ils ont été faits dans un bassin de 0,8 m au plus, soit h/d ≤ 5,5. Les essais captifs en eau profonde sont à h/d = 23,3.
5. **2019S.** En rotation intérieure, la vitesse d'approche est de 1,44 m/s, et non 1,39 m/s.
6. **Giration à h/d = 1,5 : point tranché.** Mesures : A_D/L = 2,97 et D_T/L = 3,90.
7. **Lee 1988.**
   - γ vaut environ 0,6 quand le safran est à l'intérieur de la giration et environ 0,4 à l'extérieur. Il ne dépend pas du bord.
   - Le modèle final utilise une ligne brisée δ_R(β_R).
   - a_H, x'_H et k_x sont donnés dans le texte.
   - Le zig-zag a été fait à 0,358 m/s et 11,5 tr/s.
   - Les essais libres sont aux Fig. 14 à 16.
   - Les masses ajoutées sont dans le membre de droite.
   - Navire réel : 117 m.
8. **Ferry de 155 m.**
   - La coque est chiffrée (Tableau 6), et non seulement en graphiques.
   - Les coefficients sont identifiés à 21,5 kn.
   - f_y, f_n et f_x sont écrits dans le texte, p. 214.
9. **Safran à volet.** Okuda 2024 en porte un.
10. **Libellés de X'vr et Y'r.** L'interprétation de la synthèse est étayée par les libellés de Yasukawa 2011. Elle reste une déduction.
11. **JMST 2022.** Y. Yoshimura fait aussi partie des auteurs. Prix : 39,95 €.
12. **Rapport kN/kW de Thrustmaster.** Il est CALCULÉ à partir du catalogue, la page ne l'indique pas.
13. **Okuda 2024.** La liste d'auteurs est tronquée sur la page. Un erratum existe.

**Introuvables ou non vérifiés :**
- **Kan 2026 :** le DOI mène à ScienceDirect (PII S0029801826039296), mais la page renvoie une erreur 403. SSRN renvoie aussi 403. Une recherche sur le titre exact ne donne rien. Titre, auteurs et contenu ne sont pas vérifiés.
- **x'_Hβ :** la Fig. 4 de 2021 n'a pas pu être affichée.
- **Lectures de figures :** les valeurs de la Fig. 22 d'Okuda 2024 et f_N ≈ 0,75 sur Suzaku ne sont pas vérifiées.
- **61 gf :** pas relu, mais cohérent avec 14,5 t / 62³ = 60,8 gf.
- **Non ouverts :** Lee et Fujino 2003. Je n'ai pas non plus rouvert Smogeli, Yabuki, Hawdon, Min 2025, T2015, ITTC Esso Osaka et Yasukawa & Yoshimura 2015, qui sortent du périmètre des deux navires.

Textes et images extraits :
- `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\pdf\okuda2019A.txt`
- `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\pdf\okuda2019S.txt`
- `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\pdf\okuda2021.txt`
- `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\lee_img\tab1.png`
- `%USERPROFILE%\AppData\Local\Temp\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\yas_img\ap_060_2803x4015.png`

---

# Second navire de validation bi-hélice : synthèse des 4 recherches (version vérifiée)

## 1. Conclusion

- **Navire principal : le ferry bi-hélice de 100 m de l'université d'Hiroshima** (Okuda, Yasukawa et al., avec le NRIFE/FTI).
  - C'est le seul bi-hélice qui a en libre accès un jeu MMG complet et des essais libres chiffrés.
  - Les données ont la même nature que celles du KVLCC2 : essais captifs, puis essais libres sur une maquette de 3 m.
  - Il porte un propulseur d'étrave (2019S), mais aucune poussée n'est publiée pour celui-ci.
  - C'est un projet des auteurs, pas un navire en service. Il n'y a donc pas d'essais en mer.
- **Second choix : le transporteur de charges lourdes bi-hélice de Lee, Fujino et Fukasawa (1988).**
  - Navire large à faible tirant d'eau : 117 m, C_b = 0,77, maquette au 1/50.
  - La coque nue est complète et chiffrée, et les masses ajoutées viennent d'essais PMM.
  - Les interactions et les essais libres sont surtout publiés en graphiques, avec quelques valeurs approchées dans le texte. On ne pourra pas viser ±3 %.
- **Compléments, qui ne servent pas à la validation :**
  - Le ferry de 155 m de Yasukawa et al. (2011) donne la seule loi de propulseur d'étrave mesurée sur un ferry. Ses coefficients de coque sont chiffrés, à 21,5 kn. Il n'a aucun essai libre.
  - Okuda et al. (2024, CC BY) donnent le modèle de propulseur d'étrave le plus complet en accès libre, et un safran à volet. Mais c'est un navire mono-hélice.
- **À surveiller :** Kan et al. (2026, Ocean Engineering 367:128095).
  - Le DOI mène bien vers un article Elsevier, mais la page est bloquée (403). Titre, auteurs et contenu n'ont pas pu être vérifiés.
  - Le preprint SSRN est aussi bloqué (403).
  - Ce pourrait être un meilleur candidat, mais rien n'est confirmé.
- **ONR Tumblehome (ONRT) :** les essais libres sont chiffrés en libre accès, mais aucun coefficient MMG n'est ouvert, et c'est une forme de navire de guerre. Il n'est pas retenu. Cette partie n'a pas été revérifiée.

## 2. Classement des candidats

Légende :
- **O** : publié, chiffré et en libre accès.
- **G** : graphique seulement, ou partiel.
- **N** : absent.
- **$** : payant ou non lu.
- **E** : à estimer.

| Navire | Masse et inertie | Coque | R'0 | Hélices | Safrans | Interactions | Masses ajoutées | Propulseur d'étrave | Essais libres | Accès |
|---|---|---|---|---|---|---|---|---|---|---|
| **Ferry 100 m (Okuda 2019A, 2019S, 2021)** | O (k_zz posé) | O, 2 jeux, 3 profondeurs | O, 8 kn seulement | O : K_T par bord ; x'_P est E | O : x'_R est E ; l'_R estimé par les auteurs | O | O (Motora et BEM) | Physique, mais N en données | **O, en tableaux (2019S) et en barres chiffrées (2021)** | Libre (J-STAGE) ; JMST 2022 $ |
| Lee 1988, charges lourdes | O | **O, complète (21 termes)** | N | G (géométrie O) | O (géométrie, f_α) | G, avec valeurs approchées dans le texte | O (PMM) | N | G | Libre (PDF scanné) |
| Ferry 155 m (Yasukawa 2011) | O | **O (forme en β, polynôme réduit, Tableau 6)** | N (valeur non lue) | O | O (l'_R posé à −1,0) | O | O (Motora) | **G, mesuré ; 3 valeurs dans le texte** | **N** | Libre (scanné, CC BY-NC-ND) |
| ONRT (IIHR, SIMMAN 2020)* | O | $ (Araki, Guo) ; CFD hors MMG (Aram) | N | G (zip non ouvert) | G (surface seule) | N | N | Aucun | **O : giration et 20/20 (Min 2025, CC BY)** | Géométrie libre ; captifs réservés aux inscrits |
| Cargos de Yoshimura 2016 | G | N (Yoshimura et Sakurai 1989 introuvable) | N | O (modèle équivalent) | O (modèle équivalent) | O | N | N | G | Libre |
| DTMB 5415* | O | $ (Abkowitz) | N | O (eau libre MARIN) | G | N | N | Aucun | N en public | Géométrie libre |
| Kobayashi 1992 et 1994 | G | G | N | G | G | G | N | N | G (portuaire) | Libre (1994 : CC BY-NC-ND) |
| Kan 2026, Khanfir 2011, Kim 2007, Dash* | $ | $ | $ | $ | $ | $ | $ | ? | $ ou N | Payant ou non vérifiable |

\* Lignes non revérifiées dans ce passage.

## 3. Navire principal : le ferry de 100 m

### 3.1 Deux jeux de coefficients à ne pas mélanger

Deux publications identifient les coefficients du même navire en eau profonde à 8 kn :
- **jeu A** : Okuda 2019A, Tableau 3, p. 480 ;
- **jeu B** : Okuda 2021, Tableau 3, p. 483.

Les deux jeux diffèrent aussi par le modèle :
- le sillage du jeu A contient w_Pmin, celui du jeu B non ;
- dans le jeu B, J_Pi tient compte de la vitesse locale de l'hélice, (u − y_Pi·r) (éq. 14 de 2021) ;
- dans le jeu B, a_H et x'_H dépendent de |β| (éq. 21 et 22).

**Les deux articles placent les masses ajoutées dans le membre de gauche** : (m + m_x)u̇ − (m + m_y)v_m·r … = X (éq. 5). Le jeu B imprime pourtant les libellés « X'vr − m'y » et « Y'r − m'y ». Le calcul de la synthèse les explique. Avec les masses de Motora du jeu A (m'y = 0,145 et m'x = 0,006) :
- 0,097 − 0,145 = **−0,048**, ce qui est exactement le X'vr du jeu A ;
- 0,0491 + 0,006 = **0,055**, ce qui est exactement le Y'r du jeu A.

**Une source indépendante va dans le même sens.** Yasukawa et al. (2011), du même laboratoire avec le même modèle à safran unique équivalent, impriment en forme β les coefficients « X'βr − m'y » et « Y'r − m'x » (Tableau 6). Ce sont les coefficients combinés tels qu'on les mesure en essai de giration captif.

Conséquences :
- **Le jeu A est en coefficients purs**, comme le KVLCC2 de Pytheas (X'vr = 0,002 dans `navire.toml`).
- **Le jeu B publie des coefficients combinés.**
  - 0,097 vaut (X'vr + m'y) : en passant de β à v, le signe de m'y n'a pas été retourné dans le libellé.
  - 0,0491 vaut (Y'r − m'x) : le « m'y » imprimé est une coquille.
  - C'est une déduction fortement étayée, mais elle n'est pas écrite par les auteurs.
- Pour reprendre le jeu B dans Pytheas avec ses propres masses BEM : X'vr = 0,097 − 0,134 = −0,037 et Y'r = 0,0491 + 0,007 = 0,056.

**Y'vvv vaut −1,702 dans le jeu A et −0,1712 dans le jeu B. La valeur du jeu B est très probablement une faute de frappe pour −1,712.**
- Toutes les autres dérivées en Y et en N concordent à moins de 4 % entre les deux jeux (vérifié).
- En eau peu profonde, le jeu B donne Y'vvv = −14,934 à h/d = 1,5, puis −26,760 à h/d = 1,2.
- Les autres navires ont des valeurs du même ordre : −1,607 pour le KVLCC2, −2,02 pour le ferry de 155 m (Y'βββ = 2,02), −0,7712 chez Lee 1988.
- Je propose de garder −1,712 avec un statut ESTIME. Méthode : la valeur du jeu B est jugée être une faute de frappe, au vu du jeu A et de la suite en profondeur.
- Test pour trancher : simuler avec les deux valeurs et voir laquelle reproduit le calcul Cal.(2) des auteurs (§ 3.4).

### 3.2 Valeurs à reprendre

**Géométrie (2019A, Tableaux 1 et 2, p. 479)**

| Grandeur | Réel | Maquette 1/33,333 |
|---|---|---|
| L | 100,00 m | 3,000 m |
| B | 18,00 m | 0,540 m |
| d | 4,85 m | 0,1455 m |
| ∇ | 4796,5 m³ | 0,1295 m³ |
| C_b | 0,5494 | 0,5494 |
| x_G | −2,36 m | −0,071 m |
| GM | 1,5 m | 0,045 m |
| KM | 9,51 m | 0,286 m |
| D_P | 3,33 m | 0,100 m |

- **Hélices :** Z = 4, rapport de pas p = 0,9, rotation vers l'extérieur pendant les essais en bassin.
- **Entraxe des hélices :** 180 mm sur la maquette, donc y_P = ±90 mm, soit ±3,0 m au réel (y'_P = 0,030, CALCULÉ).
- **Safrans** (valeurs avec la corne) : H_R = 3,60 m, B_R = 2,61 m, Λ = 1,38, A_R = 9,40 m² par safran (0,00849 m² sur la maquette), A_R/(Ld) = 1/51,3, η = 0,92.
- **f_α = 2,33 :** publié, calculé par les auteurs avec la formule de Fujii, 6,13Λ/(2,25 + Λ).
- **k_zz = 0,25 L :** valeur posée par les auteurs (2019A, Tableau 5).
- **Quilles de roulis :** 990 mm × 21,0 mm, de S.S.3 à S.S.6,3.

**Hélices (2019A, à côté de la Fig. 4, p. 479)**

- Tribord : K_T1 = 0,4140 − 0,3302 J − 0,1172 J².
- Bâbord : K_T2 = 0,4244 − 0,3341 J − 0,1164 J².

**Coque, interactions et masses ajoutées en eau profonde**

| Grandeur | Jeu A (2019A, Tab. 3, p. 480) | Jeu B (2021, Tab. 3, p. 483) |
|---|---|---|
| R'0 | 0,0256 (8 kn) | non donné : prendre A |
| X'vv | −0,0633 | −0,0821 |
| X'vr | −0,0480 | 0,097 combiné, soit −0,037 |
| X'rr | −0,0039 | −0,0036 |
| X'vvvv | 0,628 | 0,632 |
| Y'v | −0,414 | −0,412 |
| Y'r | 0,055 | 0,0491 combiné, soit 0,056 |
| Y'vvv | −1,702 | −0,1712 (faute probable) |
| Y'vvr | −0,821 | −0,801 |
| Y'vrr | −0,629 | −0,632 |
| Y'rrr | −0,0270 | −0,0270 |
| N'v | −0,128 | −0,128 |
| N'r | −0,067 | −0,0661 |
| N'vvv | −0,381 | −0,378 |
| N'vvr | −0,646 | −0,641 |
| N'vrr | −0,150 | −0,145 |
| N'rrr | −0,0352 | −0,0352 |
| m'x, m'y, J'z | 0,006 ; 0,145 ; 0,009 (abaques de Motora, § 5.1) | 0,007 ; 0,134 ; 0,008 (BEM, § 5.1) |
| t_P | 0,105 | 0,105 |
| Sillage | w_P0 0,149 ; w_Pmax 0,273 ; w_Pmin 0,003 ; β_Pmax 0,285 ; C −7,56 | w_Pmax 0,330 ; β_Pmax 0,350 ; C0 −8,0 |
| t_R | 0,112 | 0,043 |
| a_H | 0,215 | 0,229 − 0,217·\|β\| |
| x'_H | −0,513 | −0,508 + x'_Hβ·\|β\| (voir § 6, n° 4) |
| ε ; κ | 0,80 ; 0,65 | 0,79 ; 0,72 |
| γ_R | 0,385 | 0,385 |
| l'_R | non donné : prendre B | −0,800 (estimé par les auteurs par régression sur C_b) |

Remarques :
- Le sillage du jeu A redonne bien w_P0 : w_P(β_P = 0) = 0,270 × e^(−0,614) + 0,003 = 0,149 (contrôle CALCULÉ).
- Le sillage du jeu B donne w_P(0) = 0,124 (CALCULÉ).
- Dans le jeu B, R0 vient des essais de résistance par la méthode d'extrapolation 3D (2021, § 5.1).

**Roulis, pour le 4DDL de J3 (2019A, Tableaux 4 et 5)**
- Paramètres : z_H/d = 0,334, z_R/d = 0,588 (mi-hauteur du safran), k_xx/B = 0,46, a = 0,116, b = 0,005.
- **Dérivées en φ : 11** (X' ×3, Y' ×4, N' ×4).
- Origine :
  - dans 2019A, les dérivées en φ et z_H/d sont **estimés par la méthode de Yasukawa, Sakuno et Yoshimura (2019)** ;
  - dans 2021, pour l'eau peu profonde, les auteurs **reprennent les dérivées du car-carrier de Yasukawa et Sakuno (2020)** ;
  - dans les deux cas, elles ne sont pas mesurées sur le ferry.
- k_xx/B, a et b viennent d'essais d'extinction de roulis. Le jeu de 2021 donne k_xx/B = 0,458.

**Contrôle d'équilibre (CALCULÉ, jeu A, recalculé)**
- Conditions : 9,9 tr/s et 0,713 m/s, ce qui donne J = 0,613.
- Poussée nette (1 − t)·ΣT = 3,01 N, pour une résistance R = 2,84 N.
- La vitesse d'équilibre est de **0,724 m/s, soit +1,6 %**.
- **La masse volumique de l'eau n'explique rien** : la poussée et la résistance sont toutes deux proportionnelles à ρ.
- Avec le sillage du jeu B (w_P(0) = 0,124), l'équilibre tombe à **0,714 m/s, soit +0,2 %**. Le jeu B avec le R'0 du jeu A est donc cohérent au point maquette.
- L'écart du jeu A est à consigner. Cause possible : le w_P0 du jeu A, ou un R'0 qui n'est pas strictement celui de la maquette. Le point reste à éclaircir.

### 3.3 Trous et méthode ESTIME proposée

| Trou | Proposition | Méthode et source |
|---|---|---|
| x'_P | Lire la position sur le plan de formes (2019A, Fig. 2). À défaut, **−0,48** | Lee 1988, Tableau 1 : x_P/Lpp = −1,128/2,340 = −0,482 sur un bi-hélice. C'est aussi la valeur ESTIME du KVLCC2 dans `navire.toml` |
| x'_R | **−0,5** | Lee 1988 : −1,170/2,340 = −0,500. Pratique MMG standard (KVLCC2) |
| l'_R | −0,800 | Publié dans B, mais estimé par les auteurs par régression linéaire sur C_b. Base : deux bi-hélices (Yoshimura et Sakurai 1989) et un car-carrier. Il faut le signaler |
| R'0 hors 8 kn | Le déduire du point d'autopropulsion publié : 19,0 tr/s à 1,39 m/s, soit 15,6 kn, en rotation extérieure | ESTIME : R'0 tel que (1 − t)ΣT = R. Avec t_P et w_P0 du jeu A : **R'0(15,6 kn) ≈ 0,0256** (CALCULÉ, J = 0,623). Aucun coefficient publié n'est retouché |
| Sillage bâbord du jeu B | w_P2 = w_Pmax·exp{C0(β_P + β_Pmax)²} | L'éq. (15) de 2021 imprime la même expression pour les deux bords (vérifié). On complète par symétrie, d'après la forme de 2019A |
| Vitesse de barre des essais de 2021 | 13,35 °/s sur la maquette, soit 2,31 °/s au réel (CALCULÉ) | Valeur publiée seulement dans 2019S. ESTIME pour les essais à 8 kn |
| Échelle réelle (facultatif) | R'0 extrapolé par Schoenherr, comme pour le KVLCC2 | ESTIME. **La validation se fait à l'échelle maquette** |

Les régressions de Kijima ou de Clarke ne sont pas nécessaires ici, car toute la coque est publiée. Aucune recherche ne les a d'ailleurs ouvertes. Elles ne pourraient servir qu'en contrôle de vraisemblance, pas comme source.

### 3.4 Essais de validation et valeurs cibles

Toutes les valeurs sont à l'échelle maquette (3 m), à régime d'hélice constant.

**(1) Vérification du code (comme le critère J1, ±3 % et ±1°), contre le calcul des auteurs.** Okuda 2021, eau profonde, 8 kn, Fig. 8 et Fig. 11 :

| Essai | Mesuré (Exp.) | Calcul Cal.(1) | Calcul Cal.(2) |
|---|---|---|---|
| Giration 35°, A_D/L | 3,05 | 2,96 | 2,98 |
| Giration 35°, D_T/L | 2,96 | 3,05 | 3,11 |
| Zig-zag 10/10, 1er dépassement | 5,5° | | 3,5° |
| Zig-zag 10/10, 2e dépassement | 7,9° | | 4,5° |
| Zig-zag 20/20, 1er dépassement | 12,1° | | 9,6° |

- Il faut le jeu B, complété par R'0 et K_T du jeu A et par x'_P et x'_R estimés.
- **Confirmé par le texte (2021, § 5.2 et 5.3) :**
  - Cal.(1) ne tient pas compte de la variation de a_H et x'_H avec β ; Cal.(2) en tient compte.
  - Pour les zig-zags, seul Cal.(2) est tracé. Je l'ai donc placé dans la colonne Cal.(2).
- Eau peu profonde, pour mémoire :
  - h/d = 1,5 : A_D/L Exp. 2,97, Cal. 3,10 et 3,10 ; D_T/L Exp. 3,90, Cal. 4,35 et 4,24.
  - h/d = 1,2 : A_D/L Exp. 4,06, Cal. 4,25 et 4,11.

**(2) Validation du modèle, contre les mesures.**
- Les auteurs sous-estiment eux-mêmes les dépassements de 2,0° à 3,4° en eau profonde.
- Le critère de ±1° n'est donc pas tenable contre les mesures : il faut consigner l'écart sans retoucher les coefficients.
- **Attention :** ces essais libres « en eau profonde » de 2021 ont été faits à h/d ≤ 5,5 (§ 3.5).

**(3) Okuda 2019S, Tableaux 4 à 6, p. 513 à 515 : 15,6 kn au réel, eau profonde (h = 3,2 m, h/d = 23,3), 19,0 tr/s.**
- **Rotation extérieure : 1,39 m/s. Rotation intérieure : 1,44 m/s** au même régime.
- La vitesse de barre de la maquette est de 13,35 °/s.

| Essai | Rotation extérieure | Rotation intérieure |
|---|---|---|
| Giration +35°, A_D/L et D_T/L | 3,27 et 2,90 | 3,32 et 2,91 |
| Giration −35°, A_D/L et D_T/L | 3,23 et 2,80 | 3,27 et 2,89 |
| 1er dépassement +10/10 | 8,6° | 9,0° |
| 1er dépassement −10/10 | 8,7° | 9,3° |
| 1er dépassement +20/20 | 20,1° | 20,8° |
| 1er dépassement −20/20 | 19,2° | 21,9° |
| 2e dépassement +10/10 | 11,0° | 11,8° |
| 2e dépassement −10/10 | 10,7° | 11,5° |
| Arrêt en crash à −15,2 tr/s : x_s/L | 5,28 | 5,93 |
| Arrêt en crash : y_s/L | −0,07 | −0,21 |
| Arrêt en crash : t_s | 18,7 s | 20,1 s |

- Ces essais servent pour J2 et J4. L'arrêt en crash demande le modèle en 4 quadrants.
- Limite : les coefficients ont été identifiés à Fn = 0,13, alors que ces essais sont à Fn ≈ 0,26.

**(4) Plus tard :**
- les historiques temporels de 2019A (Fig. 6 à 11), à numériser ;
- l'eau peu profonde (2021) ;
- le déplacement latéral (crabbing) de 2019S, Fig. 14 à 17, avec le Tableau 3 des combinaisons de régimes.

### 3.5 Limites

- **Navire de projet :** aucun essai en mer. Maquette de 3 m, donc nombre de Reynolds faible.
- **Coefficients à 8 kn seulement** (Fn = 0,131), bien en dessous d'une vitesse de service de ferry.
- **Profondeur des essais libres de 2021 : point tranché.**
  - 2021, § 4.1 : ils ont été faits dans le bassin à houle du FTI (40 × 20 m, profondeur maximale 0,8 m), soit h/d ≤ 5,5.
  - Les essais captifs en eau profonde ont été faits à h/d = 23,3 (Fig. 5), dans le bassin d'Hiroshima de 3,5 m.
  - Le bassin de 3,2 m est celui des essais de 2019S à 15,6 kn.
- **Modèle à safran unique équivalent (ESR).** Les deux safrans tournent du même angle. Le modèle ne couvre ni la barre différentielle, ni le déplacement latéral, ni la manœuvre portuaire.
- **Hélices à pas fixe et à régime constant.**
- **Forme de navire de commerce** (ferry à chaises d'arbre, C_b = 0,55). C'est la plus proche d'un ro-pax parmi les candidats.

### 3.6 Conséquences pour le code

- Le format de `navire.toml` contient déjà `[[helices]]` avec `y_P`, et `[[safrans]]` avec `helice`. Vérifié dans `D:\CLAUDE_CODE\Pytheas\bibliotheque\navires\kvlcc2\navire.toml`.
- **Deux instances d'hélice** avec leurs propres k_0, k_1 et k_2.
- **Un modèle de sillage gaussien par bord**, à la place de C_1 et C_2.
- **N_P = (1 − t_P)(T2 − T1)·y_P** (éq. 11). Ce terme sort naturellement de N = −y·X si l'effort de chaque hélice est appliqué à son ordonnée.
- **Point d'attention :** les coefficients t_R, a_H, x'_H, ε, κ et γ_R ont été identifiés pour l'ESR. Il faut un module « safran équivalent » :
  - F_N = 2 × ½ρA_R·U_R²·f_α·sin α_R (éq. 17) ;
  - J_P, K_T et u_P moyennés sur les deux hélices, avec un seul γ_R.
  - Les appliquer safran par safran serait incohérent avec la façon dont ils ont été identifiés.

## 4. Second choix : Lee, Fujino et Fukasawa (1988)

**Navire :** transporteur de charges lourdes, large et à faible tirant d'eau, de Lpp = 117 m et C_b = 0,77 (p. 109). Maquette au 1/50.

**Ce qui est publié et en libre accès (Tableau 1, p. 110, et Tableau 2, p. 111, relus sur l'image) :**
- Maquette : Lpp = 2,340 m, B = 0,600 m, D = 0,140 m, d = 0,077 m, assiette 0,016 m, déplacement 80,60 kgf, C_b = 0,769, k_zz = 0,2536 Lpp, entraxe des hélices 0,240 m.
- Hélices : 4 pales, D_P = 0,059 m, P/D = 0,735, x_P = −1,128 m. Pas à gauche à bâbord et à droite à tribord : la rotation est donc vers l'extérieur.
- Safrans semi-compensés : A_R = 0,004866 m², H = 0,074 m, Λ = 1,1255, f_α = 1,2067 (mesuré), x_R = −1,170 m.
- Coque nue, 21 termes, dont les termes d'accélération obtenus en PMM :
  - X'u̇ = −0,02656, X'vv = −0,1361, X'vr = −0,0267, X'rr = −0,03882, X'vvvv = 0,37847 ;
  - Y'v̇ = −0,1495, Y'ṙ = 0,00171, Y'v = −0,2656, Y'r = 0,05912, Y'vvv = −0,7712, Y'vvr = −0,5397, Y'vrr = −0,2374, Y'rrr = 0,01481 ;
  - N'v̇ = 0,01149, N'ṙ = −0,00862, N'v = −0,04186, N'r = −0,03587, N'vvv = 0,1310, N'vvr = −0,2597, N'vrr = 0,05773, N'rrr = −0,0067.
- Essais captifs à 0,582 m/s (8,0 kn au réel), β de 0 à ±20°, r' de 0 à ±0,5.

**Convention (éq. 1 à 3, p. 110) : les masses ajoutées sont dans le membre de droite**, sous la forme X_u̇·u̇, (X_vr − Y_v̇)·vr et (Y_r + X_u̇·u)·r.
- Pour Pytheas : m'x = −X'u̇ = 0,02656, m'y = −Y'v̇ = 0,1495, J'z = −N'ṙ = 0,00862 (CALCULÉ).
- X'vr et Y'r sont alors directement des coefficients purs.
- Les termes croisés Y'ṙ et N'v̇ sont absents du MMG standard. Les négliger serait ESTIME.

**Ce qui manque, avec la méthode proposée :**
- R0 : non trouvé.
- K_T (Fig. 2), sillage (Fig. 3, 4, 11 et 12) et (1 − t) (Fig. 5) : seulement en graphiques, à numériser (ESTIME).
- Interactions, **valeurs approchées données dans le texte** (p. 113 et 114) :
  - a_H ≈ 0,35 et x'_H ≈ −0,4 ;
  - k_x ≈ 0,7 pour J_s de 0,3 à 0,7 ;
  - γ ≈ 0,6 quand le safran est à l'intérieur de la giration, et ≈ 0,4 à l'extérieur. Il ne dépend pas du bord.
- **Le modèle final n'utilise pas de γ** : les auteurs approchent δ_R(β_R) de chaque safran par une ligne brisée à 3 segments (Fig. 9, éq. 18 et 19), avec l_R = x_R.

**Essais libres (p. 115 et 116) :** régime égal sur les deux hélices, rotation vers l'extérieur.
- **Fig. 14 :** giration stabilisée (spirale), U/U0, r', T et F_N en fonction de δ, à 0,582 m/s et 20,4 tr/s.
- **Fig. 15 :** giration à 20° au seul safran tribord, safran bâbord fixé à 0°, à 0,582 m/s et 20,4 tr/s.
- **Fig. 16 :** zig-zag 20/20 au seul safran tribord, **à 0,358 m/s et 11,5 tr/s**.
- Tout est en graphiques : pas de cible à ±3 %. Les Fig. 17 et 18 portent sur une méthode simplifiée, pas sur les essais libres.

**Intérêt :**
- C'est un **modèle à safrans séparés**, avec F_N(p) et F_N(s) et le moment −(1 − t_R)(b/2)(F_N(p) − F_N(s)) sin δ.
- Il comporte des essais libres avec un seul safran braqué.
- C'est ce qu'il faudra pour l'E-Flexer en manœuvre portuaire.

## 5. Propulseur d'étrave

**Sur le ferry de 100 m (2019S, p. 512) :**
- Roue de 39,0 mm sur la maquette, soit environ 1,30 m au réel (CALCULÉ), 4 pales, placée à S.S.9 (photo en Fig. 4).
- Cela donne x'_S ≈ +0,40, CALCULÉ en supposant que S.S.0 est la perpendiculaire arrière et S.S.10 la perpendiculaire avant.
- Le propulseur est piloté à la main pendant le déplacement latéral. Aucune poussée n'est publiée.

**Modèle recommandé : Okuda et al. (2024, libre, CC BY 4.0), éq. (2) et (6), vérifiées.**
- X_B = Y_B0(n_B)·f_X(Fn), Y_B = Y_B0·f_Y(Fn), N_B = N_B0·f_N(Fn).
- N_B0 = ρ·n_B²·D_B⁴·L_B·K_NB.
- **Tableau 6, vérifié :**

| | Eau profonde | h/d = 1,5 | h/d = 1,2 |
|---|---|---|---|
| K_NB, n_B > 0 | 0,302 | 0,296 | 0,282 |
| K_NB, n_B < 0 | 0,327 | 0,323 | 0,309 |

- En Fn = 0 : f_X = 0 et f_Y = f_N = 1.
- **Le texte ne donne aucune valeur chiffrée de f_Y ni de f_N en fonction de Fn.** La lecture de la Fig. 22 par une recherche (f_Y ≈ 0,71 à Fn = 0,04, 0,53 à 0,05, 0,25 à 0,09–0,10) n'est pas revérifiée.
- Navire : porte-conteneurs côtier « Suzaku », mono-hélice, maquette au 1/27,667. Propulseur de D_B = 55,0 mm (1,52 m au réel) à S.S.9,43 ; poussée maximale 3,04 N sur la maquette, 6,5 t au réel.

**Courbes propres à un ferry : Yasukawa et al. (2011), Fig. 10, p. 215, et texte p. 214.** Ferry de 155 m au 1/62, Fn de 0 à 0,2, roue de ±31,2 tr/s :
- f_y = 0,25 et f_n = 0,55 à Fn = 0,1 ;
- −f_x ≈ 1,0 à Fn = 0,2.

Ces trois valeurs sont écrites dans le texte. Poussée à l'arrêt : T_S0 = 14,5 t. Position : x_S/L = 0,41. Roue de 39 mm sur la maquette (2,42 m au réel).

**La dispersion entre navires est réelle.** À Fn ≈ 0,1, f_N vaut 0,55 sur le ferry de 155 m. La valeur d'environ 0,75 sur Suzaku est une lecture de figure non vérifiée. La transposition à Fn égal reste donc ESTIME. Je propose de retenir les courbes du ferry de 155 m, numérisées : même laboratoire, même type de carène, plage de Fn plus large.

**Poussée statique : deux estimations à signaler comme telles.**
- **(a) Hypothèse de la même unité de maquette.**
  - Les deux ferries d'Hiroshima ont une roue de 39 mm (vérifié dans 2011 et dans 2019S).
  - Celle du ferry de 155 m donne 14,5 t au réel, soit 14,5 t / 62³ = 60,8 gf sur la maquette (CALCULÉ ; la valeur de 61 gf à 31,2 tr/s n'a pas été relue).
  - Au 1/33,333, cela fait ≈ **2,25 t** (CALCULÉ, hypothèse non vérifiée : même roue et même régime).
- **(b) Rapport de puissance tiré du catalogue Thrustmaster.** Propulseurs tunnel électriques de 16 kN pour 100 kW à 557 kN pour 3730 kW, soit **0,14 à 0,16 kN/kW**. Ce rapport est CALCULÉ, la page ne l'indique pas. Il faut alors la puissance installée.

**Validation du module seul :** Okuda 2024 (Suzaku) est le seul cas ouvert avec des essais libres d'accostage, en eau profonde et à h/d = 1,5 et 1,2. Mais c'est un mono-hélice, et sa coque est un modèle tabulaire en (β, α_r), pas le polynôme MMG. Il ne sera donc reproductible qu'en partie.

## 6. Contradictions entre les recherches

1. **Y'vvv : −1,702 contre −0,1712.** La valeur −0,1712 est bien imprimée dans le jeu B. Faute de frappe probable (§ 3.1). Non tranché sans le JMST 2022.
2. **Libellés de X'vr et de Y'r.** **Fortement étayé.**
   - Le calcul est exact à 3 décimales.
   - Yasukawa 2011 imprime « X'βr − m'y » et « Y'r − m'x » pour les coefficients combinés.
   - Le jeu A est en coefficients purs. Le jeu B imprime des coefficients combinés, avec deux coquilles de libellé.
   - Reste une déduction, non écrite par les auteurs.
3. **t_R (0,112 contre 0,043), κ (0,65 contre 0,72), sillage (w_Pmax, β_Pmax, C0).** Ce ne sont pas des fautes : ce sont deux identifications faites avec deux modèles différents. On garde un jeu cohérent, sans mélanger.
4. **x'_Hβ en eau profonde : −0,1021 (Tableau 3) ou −1,021 (Fig. 4, équation tracée).** Les deux valeurs sont bien imprimées.
   - Indice en faveur de −1,021 : le texte décrit une baisse visible de x'_H avec β en eau profonde. Avec −0,1021, la variation ne serait que de 0,018 à 10°.
   - Second indice : l'ordre de grandeur est le même que +1,081 à h/d = 1,2.
   - L'enjeu est important : à β = 0,2 rad, x'_H vaut −0,53 dans un cas et −0,71 dans l'autre.
   - **Non tranché** : il faut relire l'image de la figure ou le JMST 2022.
5. **Giration à h/d = 1,5 : tranché.**
   - A_D/L : Exp. 2,97, Cal. 3,10 et 3,10.
   - D_T/L : Exp. 3,90, Cal. 4,35 et 4,24.
   - Méthode : position des étiquettes dans la couche texte du PDF, par rapport aux axes « AD/L » et « DT/L ». Résultat cohérent avec la physique, car D_T augmente en eau peu profonde.
6. **Surface du safran de Lee 1988 : tranché.** Le Tableau 1 lu sur l'image donne 0,004866 m² ; de plus, H²/Λ = 0,004866 m².
7. **Propulseur d'étrave du ferry de 100 m.** Il est décrit dans 2019S, absent de 2021. Pas de contradiction réelle.
8. **Lee et Fujino 2003 (International Shipbuilding Progress).** Une recherche le présente comme la version anglaise de l'article de 1988. Ce n'est vérifié par aucune.
9. **Numéros de figure des essais libres de Lee 1988 : tranché.** Ce sont les Fig. 14 à 16. Les Fig. 17 et 18 portent sur la méthode simplifiée.

## 7. Vers l'E-Flexer (J5)

- **Bi-hélice.** Les modules validés sur le ferry de 100 m se reprennent tels quels : deux hélices, sillage par bord, terme N_P.
- **L'ESR ne suffit plus** dès qu'il y a un pas différencié, un arbre seul, une barre différentielle ou une évolution sur place. Il faut un modèle par bord :
  - safrans séparés, avec δ_R(β_R) par safran (Lee 1988) ;
  - 4 quadrants par bord (Kobayashi 1994, de la vitesse normale à la très basse vitesse) ;
  - angles neutres asymétriques des safrans, −7,8° et +5,4° (Efremov et Milanov 2023).
- **Hélice à pas variable.** Aucun bi-hélice à pas variable avec un MMG et des essais libres n'a été trouvé.
  - Marche avant : interpoler K_T(J, P/D) dans les séries B (ESTIME). Smogeli met en garde contre cette approximation, car une série à P/D variable n'équivaut pas au changement de pas d'une même hélice.
  - Marche arrière et 4 quadrants : coefficients de Fourier de la B4-70 (Smogeli 2006, Tableau A.3). Une recherche a vérifié par calcul K_T(β = 0) = 0,4451 et K_T(180°) = −0,3471. Non revérifié ici.
  - Formulation MMG d'une hélice à pas variable en arrière : Yabuki et al. 2006.
  - Courbes hors pas nominal : Hawdon et al. 1976.
  - Séries Wageningen C et D : accessibles seulement par l'outil MCD de MARIN, sur demande.
- **Safrans à volet : correction.** Okuda 2024, déjà cité, porte un safran à volet sur Suzaku (mono-hélice) :
  - corde principale 0,050 m et volet de 0,015 m sur la maquette, volet ≈ 23 % de la surface ;
  - angle du volet lié à la barre par une biellette (Fig. 6) ;
  - essais de force sur le safran, avec ε et κ au Tableau 5 (valeurs non lues) ;
  - efforts X et Y en fonction de la barre à h/d = 1,5 (Fig. 16), avec un décrochage du volet vers +45°.
  - Le f_α du safran à volet n'est pas donné dans le texte.
  - C'est un point de départ, pas un jeu bi-safran. Une recherche dédiée reste nécessaire, et la formule de Fujii ne s'applique pas à un safran à volet sans un statut ESTIME.
- **Trois propulseurs d'étrave.** Le modèle d'Okuda 2024 s'applique à chaque propulseur, avec sa position. L'interaction entre propulseurs n'est pas documentée.
  - Pour la puissance, vos données de navire priment.
  - À défaut : 0,14 à 0,16 kN/kW (CALCULÉ, catalogue Thrustmaster), ou la moyenne des ferries de 0,54 kW par m² de surface latérale exposée au vent (Wärtsilä ; jusqu'à 0,96, tendance 0,6 à 0,8). Statut ESTIME.
- **Petits fonds.** Le jeu de 2021 à h/d = 1,5 et 1,2 donne des ordres de grandeur :
  - Y'v est multiplié par environ 2 à h/d = 1,5 (−0,860) et par environ 6 à h/d = 1,2 (−2,447) ;
  - t_P passe à 0,330 à h/d = 1,2.

  Transposer ces valeurs à l'E-Flexer serait ESTIME.
- **Tolérance.** Le comité ITTC sur l'Esso Osaka montre une forte dispersion entre laboratoires (non revérifié ici). Une tolérance de ±3 % n'est réaliste que contre le calcul publié dans le même article.

## 8. Documents à obtenir, par priorité

1. **Okuda et al. 2022 (JMST, payant, 39,95 €).** Pour arbitrer Y'vvv et x'_Hβ, et peut-être y trouver x'_P et x'_R.
2. **Relecture humaine de la seule Fig. 4 d'Okuda 2021** (x'_Hβ en eau profonde). Le PDF est libre. Le Tableau 3 et les Fig. 8 et 11 sont désormais lus.
3. **Kan et al. 2026 :** le DOI existe, mais l'article et le preprint SSRN sont inaccessibles ici (403).
4. **Mémoire d'Elshiekh 2014** : essais libres chiffrés de l'ONRT, PDF libre de 69 Mo.

---

## Références

**Origine des preuves de lecture.** Pour chaque source, la « preuve » indique un endroit et une valeur relevés dans ce passage. Les citations mot pour mot sont limitées à une seule, en raison des règles de reproduction.

### Documents utilisés

1. **Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019).** Maneuvering simulations of a twin-propeller and twin-propeller ship by an equivalent single-rudder model (sic, titre anglais imprimé). 2019A-GS21-3, en japonais. Conf. Proc. JASNAOE 29:477-482. DOI 10.14856/conf.29.0_477.
   - URL : https://www.jstage.jst.go.jp/article/conf/29/0/29_477/_article/-char/ja
   - Accès : libre.
   - Contenu chiffré : Tableaux 1 à 5, K_T à côté de la Fig. 4.
   - Preuve : p. 480, Tableau 3, R'0 = 0,0256 ; p. 479, entraxe des hélices 180 mm.
2. **Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019).** Effect of Propeller Rotation Direction on Maneuverability of a Twin-Propeller and Twin-Rudder Ship. 2019S-GS21-2. Conf. Proc. JASNAOE 28:511-516. DOI 10.14856/conf.28.0_511.
   - URL : https://www.jstage.jst.go.jp/article/conf/28/0/28_511/_article/-char/ja
   - Accès : libre.
   - Contenu chiffré : Tableaux 1 à 6.
   - Preuve : p. 513, Tableau 4, +35° A_D/L = 3,27 ; p. 512, rotation intérieure à 1,44 m/s.
3. **Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021).** Shallow Water Maneuvering Simulation of a Twin-Screw Ship by the MMG-Based Equivalent Single Rudder Model. 2021S-GS13-2. Conf. Proc. JASNAOE 32:479-484. DOI 10.14856/conf.32.0_479.
   - URL : https://www.jstage.jst.go.jp/article/conf/32/0/32_479/_article/-char/en
   - Accès : libre.
   - Contenu chiffré : Tableaux 1 à 4, Fig. 4 à 11, éq. (11) à (22).
   - Preuve : p. 482, Fig. 6, γ_R = 0,385, 0,316 et 0,373 ; p. 481, bassin de 0,8 m au plus.
4. **Yasukawa H., Hirata N., Tanaka S., Ito S. (2011).** バウスラスタを有する2軸2舵船の操縦流体力特性. Titre anglais non relu ; traduction : caractéristiques hydrodynamiques de manœuvre d'un navire bi-hélice bi-safran avec propulseur d'étrave. J. Japan Inst. Navig. 125:209-219. DOI 10.9749/jin.125.209.
   - URL : https://www.jstage.jst.go.jp/article/jin/125/0/125_KJ00007563185/_article/-char/ja
   - Accès : libre, CC BY-NC-ND 4.0, PDF scanné.
   - Contenu chiffré : Tableaux 2, 3, 4 et 6 ; Fig. 10 ; texte p. 214.
   - Preuve : p. 215, Tableau 6, C0 = −11 et « Y'r − m'x » = 0,032 ; p. 210, L = 155,0 m au 1/62.
5. **Lee S.K., Fujino M., Fukasawa T. (1988).** A Study on the Manoeuvring Mathematical Model for a Twin-Propeller Twin-Rudder Ship. J. Soc. Nav. Arch. Japan 163:109-118. DOI 10.2534/jjasnaoe1968.1988.109.
   - URL : https://www.jstage.jst.go.jp/article/jjasnaoe1968/1988/163/1988_163_109/_pdf
   - Accès : libre, PDF scanné.
   - Contenu chiffré : Tableaux 1 et 2, éq. (1) à (25), Fig. 2 à 16.
   - Preuve : p. 111, Tableau 2, Y'v = −0,2656 ; p. 110, Tableau 1, A_R = 0,004866 m².
6. **Okuda R., Yasukawa H., Hirata N., …, Matsuda A. (2024).** A study on berthing and unberthing of a single-shaft ship with a bow thruster. J Mar Sci Technol 29:53-74. DOI 10.1007/s00773-023-00968-z.
   - La liste d'auteurs est tronquée sur la page.
   - Erratum : DOI 10.1007/s00773-024-00995-4, non lu.
   - URL : https://link.springer.com/article/10.1007/s00773-023-00968-z
   - Accès : libre, CC BY 4.0.
   - Contenu chiffré : éq. (2), (6) et (7), Tableau 6, Fig. 21 et 22.
   - Preuve : Tableau 6, K_NB = 0,302 et 0,327. Seule citation retenue (§ 2.2) : « A large lift force is expected from the flap effect. »
7. **Yoshimura Y., Kondo M., Nakano T., Yamashita R. (2016).** Equivalent Simple Mathematical Model for the Manoeuvrability of Twin-propeller Ships under the same propeller-rps. J. JASNAOE 24:157-166. DOI 10.2534/jjasnaoe.24.157.
   - URL : https://www.jstage.jst.go.jp/article/jjasnaoe/24/0/24_157/_pdf
   - Accès : libre.
   - Contenu chiffré : Tableaux 1 et 2.
   - Preuve : Tableau 2, l'_R = −0,994 et −0,858.
8. **Kobayashi H., Ishibashi A., Shimokawa K., Shimura Y. (1994).** 二軸二舵船の操縦運動数学モデルに関する研究 (étude d'un modèle mathématique de manœuvre pour navire bi-hélice bi-safran, de la vitesse normale à la très basse vitesse). J. Japan Inst. Navig. 91:263-270. DOI 10.9749/jin.91.263.
   - URL : https://www.jstage.jst.go.jp/article/jin/91/0/91_KJ00004721687/_article/-char/ja
   - Accès : libre, CC BY-NC-ND 4.0.
   - Preuve : la page de l'article et le résumé (4 régimes hélice et safran) ont été vérifiés. Le Tableau 1 n'a pas été relu.
9. **Efremov D., Milanov E. (2023).** Investigation of asymmetric twin-rudder load behaviour through free-running model tests. Polish Maritime Research 30(3):4-11. DOI 10.2478/pomr-2023-0034.
   - URL : https://reference-global.com/download/article/10.2478/pomr-2023-0034.pdf
   - Accès : libre. La licence n'a pas été relue.
   - Preuve : angles neutres de −7,8° et +5,4°.
10. **Smogeli O.N. (2006).** Control of Marine Propellers: From Normal to Extreme Conditions. Thèse de doctorat NTNU 2006:187.
    - URL : https://assor.folk.ntnu.no/PhD%20Thesis/Smogeli_PhD_Thesis.pdf
    - Accès : libre.
    - Non revérifiée dans ce passage.
11. **Yabuki H., Yoshimura Y., Ishiguro T., Ueno M. (2006).** Turning motion of a ship with single CPP and single rudder during stopping maneuver under windy condition. MARSIM 2006.
    - URL : https://eprints.lib.hokudai.ac.jp/repo/huscap/all/14446/MARSIM2006.pdf
    - Accès : libre.
    - Non revérifiée.
12. **Hawdon L., Carlton J.S., Leathard F.I. (1976).** The Analysis of Controllable Pitch Propeller Characteristics at Off-Design Conditions. Trans. I. Mar. E. 88.
    - URL : https://library.imarest.org/record/2097/files/2124.pdf
    - Accès : libre.
    - Non revérifiée.
13. **Min G. et al. (2025).** Evaluation of Push-Pull manoeuvring mode for a naval ship using CFD. Ocean Engineering 330:121143.
    - URL : https://pure.strath.ac.uk/ws/portalfiles/portal/278728935/Min-etal-2025-Evaluation-of-Push-Pull-manoeuvring-mode-for-a-naval-ship-using-CFD.pdf
    - Accès : libre, manuscrit accepté.
    - Non revérifiée.
14. **Tokyo 2015 Workshop (NMRI), page ONRT Geometry and Conditions.**
    - URL : https://t2015.nmri.go.jp/onrt_gc.html
    - Accès : libre.
    - Non revérifiée.
15. **ITTC (2002).** The Specialist Committee on Esso Osaka, Final Report, 23rd ITTC.
    - URL : https://ittc.info/media/1423/esso-osaka.pdf
    - Accès : libre.
    - Non revérifiée.
16. **Thrustmaster of Texas, page « Electric Motor Driven Tunnel Thruster ».**
    - URL : https://thrustmaster.net/tunnel-thrusters/electric-motor-driven-tunnel-thruster/
    - Accès : libre.
    - Preuve : 30TT150ML, 16 kN pour 100 kW ; le plus grand modèle, 557 kN pour 3730 kW. Le rapport kN/kW est CALCULÉ.
17. **Wärtsilä, Encyclopedia of Ship Technology, entrée « Bow thruster ».**
    - URL : https://www.wartsila.com/encyclopedia/term/bow-thruster
    - Accès : libre.
    - Preuve : 0,54 kW/m² de surface latérale exposée au vent, en moyenne pour les ferries.
18. **Yasukawa H., Yoshimura Y. (2015).** Introduction of MMG standard method for ship maneuvering predictions. J Mar Sci Technol 20:37-52 (convention MMG de Pytheas).
    - URL : https://link.springer.com/content/pdf/10.1007/s00773-014-0293-y.pdf
    - Non rouvert. X'vr = 0,002 a été vérifié dans `navire.toml`.
19. **Okuda R., Yasukawa H., Sano M., Hirata N., Yoshimura Y., Furukawa Y., Matsuda A. (2022).** Maneuvering simulations of twin-propeller and twin-rudder ship in shallow water using equivalent single rudder model. JMST 27:948-970. DOI 10.1007/s00773-022-00881-x.
    - Accès : payant, 39,95 €.
    - Seule la page de présentation a été lue.
20. **Cahier des charges de Pytheas,** document local :
    - `D:\CLAUDE_CODE\Pytheas\docs\90_ORGANISATION_ET_FEUILLE_DE_ROUTE.md`, § 15 ;
    - `D:\CLAUDE_CODE\Pytheas\CLAUDE.md` ;
    - `D:\CLAUDE_CODE\Pytheas\bibliotheque\navires\kvlcc2\navire.toml`.

### Documents utiles, non lus ou à obtenir

- **Kan J., Villa D., Piaggio B., Tonelli R., Viviani M. (2026).** Development of a full 4-DoF MMG manoeuvring model for a twin-screw ferry under different heel conditions. Ocean Engineering 367:128095. DOI 10.1016/j.oceaneng.2026.128095.
  - Le DOI mène à ScienceDirect (PII S0029801826039296), mais la page renvoie 403.
  - Titre et auteurs ne sont pas vérifiés.
  - Preprint SSRN 10.2139/ssrn.7167640 : 403.
- **Piaggio B., Rimini, Villa D., Viviani M. et al. (2022).** An investigation on the heel influence on manoeuverability: a twin-screw RORO vessel case study. Repéré par recherche, non ouvert.
- **KRISO (2021).** Essais libres d'un car-ferry bi-hélice gîté (giration, 10/10 et 20/20), en coréen. Repéré par recherche, non ouvert.
- **Kisjes, Quadvlieg, Ferrari (OMAE 2019, MARIN).** Incertitude des essais libres d'un ferry bi-hélice moderne. Repéré par recherche, non ouvert.
- **Yasukawa H., Sakuno R., Yoshimura Y. (2019).** Practical maneuvering simulation method of ships considering the roll-coupling effect. JMST 24. Source de la méthode d'estimation des dérivées en φ de 2019A.
- **Yasukawa H., Sakuno R. (2020).** JMST 25:196-200. Source des dérivées du car-carrier reprises dans 2021.
- **Sanada Y., Elshiekh H., Toda Y., Stern F. (2019).** ONR Tumblehome course keeping and maneuvering in calm water and waves. JMST 24(3):948-967. Payant.
- **Elshiekh H.A. (2014).** Maneuvering characteristics in calm water and regular waves for ONR Tumblehome. Mémoire de master, University of Iowa. DOI 10.17077/etd.8fia5blv. Libre, non lu (69 Mo).
- **Araki M. et al. (2012).** Ocean Eng 51:63-84. Payant.
- **Khanfir S. et al. (2011).** JMST 16(4):472-490. Payant.
- **Kim Y.-G. et al. (2007).** JMST 12(3):130-138. Payant.
- **Lee S.K., Fujino M. (2003).** International Shipbuilding Progress 50(1-2):109-123. Inaccessible.
- **Yoshimura Y., Sakurai H. (1989).** J. Kansai Soc. Nav. Arch. 211:115-126. Non trouvé.
- **Sukas O.F., Kinaci O.K., Bal S. (2019).** Applied Ocean Research 84:145-162. Payant.
- **Crane C.L. (1979).** SNAME Trans. 87:251-283. Payant.
- **Kijima K., Inoue S. (1975).** Notice TRID seulement : https://trid.trb.org/View/159173
- **Iglesias Baniela S. (2009).** J. Navigation 62(4):631-642. Payant.
- **MARIN, séries Wageningen C et D** (outil MCD). Sur demande.
- **Données captives SIMMAN 2020 (ONRT).** Sur inscription.

---

Note d'un passage précédent : en voulant vérifier les figures d'Okuda 2021 dans le navigateur intégré, l'adresse du PDF a ouvert une fenêtre d'enregistrement. Vous pouvez l'annuler. Dans ce passage, les PDF ont été lus sans le navigateur. Le point n° 5 du § 6 est tranché, le n° 4 reste ouvert.