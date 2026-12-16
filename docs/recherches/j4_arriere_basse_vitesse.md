<!-- ETDEL © 2026 — recherche : J4, marche arrière, quatre quadrants, basse vitesse, machine (document non publié) -->
# Note de construction : J4, marche arrière, quatre quadrants, basse vitesse et machine

Date : 27/10/2026. Jalon : J4 (`docs/90` § 15) : modèle unifié 360° (§ 5.3), marche arrière, hélice 4 quadrants. Critères : efforts continus, aucune divergence à U → 0, arrêt d'urgence conforme OMI, évolutions sur place plausibles selon ETDEL.

Lecteurs : agents `hydro`, `propulsion` et `validation` ; ETDEL pour les choix nautiques (questions regroupées au § 8.2, non posées).

Statuts employés :
- **LU** : lu dans la source citée (page, tableau ou équation) ;
- **DÉDUIT** : calculé à partir de valeurs lues ; le script est cité ;
- **ESTIMÉ** : aucune source directe ; la méthode est écrite ;
- **NON TROUVÉ** : cherché sans résultat.

Scripts de calcul (hors dépôt) : `%TEMP%\claude\D--CLAUDE-CODE\6855175a-a8af-414d-ac5d-7426afd156eb\scratchpad\j4_verif\` (`quatre_q.py`, `calculs.py`, `kvlcc2_table.py`). Téléchargements : dossier `scratchpad\j4\` du même chemin.

**Décisions proposées, en bref**
1. Hélice : formulation en angle d'avance β (Smogeli 2006), définie en n = 0. Forme prise sur la série B4-70 en 4 quadrants (P/D 0,8 et 1,0), ancrée sur les mesures propres à chaque hélice. Le polynôme MMG reste exact au 1er quadrant : les résultats J1 ne bougent pas.
2. Coque : modèle unifié de Yoshimura, Nakao et Ishibashi (2009), mélangé au MMG par un poids continu hors du domaine d'identification du MMG.
3. Safran : vitesse transversale en sin β (Okuda et al. 2023) et plafond de l'effort normal, avec le même poids. Hélice en arrière : vitesse d'entrée de Kitagawa et Tsukada (2024).
4. Machine : équation d'arbre avec couple d'hélice 4 quadrants, régulateur et limiteurs. Séquence d'inversion MAN pour le KVLCC2, avec bouteilles d'air (consommation, alarme, recharge). Loi d'essai publiée pour le ferry d'Hiroshima. Programmes de charge MaK et MAN pour l'E-Flexer.
5. Pas variable : modes « combiné » (combinateur) et « manœuvre » (régime constant), pas inversé jusqu'à −0,62 × P_D_max, vitesse du pas de 0,08 P/D par seconde.

---

## 1. Bilan de vérification

### 1.1 Constats revérifiés dans leur source

| # | Constat | Source rouverte | Verdict | Remarque |
|---|---|---|---|---|
| 1 | Coefficients de Fourier B4-70, P/D 1,0 ; K_T0 0,445, K_Q0 0,0666, K_T0r 0,347, K_Q0r 0,0628 | Smogeli 2006, tableau A.3 et tableau 2.2, p. a-3 et 14 ; éq. 2.29 à 2.38 | CONFIRMÉ | Recalcul indépendant : 0,4451 ; 0,06660 ; −0,3471 ; −0,06280. Valeurs du 2e quadrant de la recherche retrouvées (−0,323 à J = −0,2 ; −0,744 à −1,0 ; −1,588 à −1,82). |
| 2 | Modèle 4 quadrants de Takashina : éq. 32 à 34, tableaux 4 à 7 | Takashina et al. 2024, p. 251-252 (pages rendues) | CONFIRMÉ | α_k ≈ 0,6 ; k_y* = 0,20 ; α_C ≈ 0,25 ; 1 − t constant ; 1 − w_P = 1 si u < 0. Navire A : k0 0,345, k1 −0,250, k2 −0,280. |
| 3 | Succion, sillage et efforts déséquilibrés hélice en arrière | Kitagawa et Tsukada 2024, tableaux 3, 4 et 5, p. 415-416 | CONFIRMÉ | 1 − t_P : 0,8461 ; 1,749 + 0,9035·J_P ; 0,9322 − 0,8740·J_P, seuil −0,4599 (continu à 0,001 près). Y_P* moyen −4,807E-02 ; Y_P*·x_PR* moyen 1,656E-02. |
| 4 | Modèle unifié : tableau 2, éq. 11 à 13, régressions 19 à 21 | Yoshimura et al. 2009, p. 6 à 9 (pages rendues) | CONFIRMÉ, avec un complément (§ 1.2) | Esso Osaka : C_D 0,879 ; C_rY 2,058 ; C_rN 0,543 ; Y′v −0,3777 ; N′v −0,1429 ; N′r −0,0562. PCC : moment de giration pure calculé 20 à 30 % sous la mesure (fig. 5). |
| 5 | Air de lancement et compresseurs du S80MC-C8.2 | MAN, guide de projet S80MC-C8.2 (2014), § 6.03 | CONFIRMÉ | 6S et 7S : 2 × 12,0 m³ et 720 m³/h ; 8S : 2 × 12,5 m³ et 750 m³/h ; non réversible : 2 × 6,5 m³ et 390 m³/h ; 30,0 bar. |
| 6 | Séquence d'inversion d'un MC/MC-C à hélice fixe | MAN, même guide, § 16.01, fig. 16.01.08a (page rendue) | CONFIRMÉ | Air de freinage 15 à 30 %, niveau combustible 8 à 12 % (du régime MCR nominal), stabilisation 6 à 8 s, palier 5 s, manœuvre regrettée environ 2 à 3 s, arrière maximal 90 % du régime MCR spécifié, programme de charge d'environ 30 min. |
| 7 | 12 démarrages (réversible) ou 6 (non réversible), deux compresseurs, remplissage en 1 h | IACS UR M61 Rev.3 (2024), § M61.1.3 à M61.1.5 | CONFIRMÉ | — |
| 8 | Formule d'arrêt S = A·ln(1 + B) + C et tableaux A3-1 à A3-3 | OMI MSC/Circ.1053, appendice 3 | CONFIRMÉ, calcul de C précisé (§ 1.2) | A : ferry 8-9, VLCC 14-16 ; B diesel 0,6-1,0 ; C : 2,3 / 1,1 / 0,8 pour 100 / 200 / 300 m à 15 nœuds et 60 s. |
| 9 | MaK VM 43 C : air, régimes, bouteilles | Guide de projet VM 43 C (09.2008), § 5 et 14 (texte) | CONFIRMÉ | 30 bar maximum, 14 bar minimum (moteur préchauffé), 3,0 Nm³ par démarrage (12 cyl.) ; 2 × 1 500 l en installation à deux moteurs ; capacité des compresseurs = volume total × 30 ; régime minimal 165 tr/min. |
| 10 | Arrêts du ferry de 100 m | Okuda et al. 2019S, tableau 6 et fig. 6 (PDF téléchargé, pages rendues) | CONFIRMÉ et COMPLÉTÉ | 5,28 / −0,07 / 18,7 s (rotation extérieure) ; 5,93 / −0,21 / 20,1 s (intérieure). Loi de régime lue sur la fig. 6 : voir § 4.3. |
| 11 | Essais en eau libre NMRI de l'hélice du KVLCC | Fichier `KVLCC_POT_NMRI.txt` (SIMMAN 2008) | CONFIRMÉ | Le polynôme MMG (k0, k1, k2) suit les mesures à 0,004 près de J = 0 à 0,80. |
| 12 | v_R = U·γ_R·β_R avec β en radians | `pytheas/serveur/physique/safrans.py`, l. 263 à 265 | CONFIRMÉ | À β = 90°, β·U vaut 1,57·U ; à 180°, 3,14·U pour une vitesse transversale nulle. |

### 1.2 Corrections et compléments
- **Second jeu 4 quadrants, P/D 0,8 (nouveau).** La recherche « hélices » n'avait trouvé qu'un jeu (P/D 1,0). Le tableau 7.5 de Mournianakis (2015) donne les coefficients de Fourier de la B4-70 à P/D 0,8, ordre 30, tirés de Roddy, Hess et Faller (2006). Contrôle au 1er quadrant contre les polynômes d'Oosterveld : écart sur K_T de 0,01 au plus, sur 10K_Q de 0,016 au plus (DÉDUIT, `quatre_q.py`). Convention lue par ce contrôle : poussée × 100, couple × 1 000 avec le **signe inversé**. Ce jeu est plus proche des hélices du KVLCC2 (P/D 0,72) et du ferry (P/D 0,9).
- **Masses ajoutées dans le modèle unifié.** Chez Yoshimura (2009, éq. 14 et 16), les seuls termes d'accélération sont −m_x·u̇, −m_y·v̇, −J_zz·ṙ. Les termes croisés de masse ajoutée sont donc dans les coefficients combinés « m′y + X′vr » et « Y′r − m′x ». Pytheas garde ces termes dans l'intégrateur (C_A*, `docs/10` § 5.2) : il faut employer les dérivées **pures** (X′vr, Y′r), celles du MMG de chaque navire. Le moment de Munk reste dans N′v, comme dans Pytheas.
- **Coefficient C de la formule d'arrêt.** C est la moitié de la distance parcourue pendant l'établissement de la poussée arrière, en longueurs : C = V·t/(2L). Cette définition redonne le tableau A3-3 (2,31 ; 1,16 ; 0,77). Pour le KVLCC2 à 15,5 nœuds et 60 s : C = 0,75, et non 0,83.
- **Rapport du réducteur de l'E-Flexer.** La recherche « pas variable » donnait 3,0 à 3,4, sur un régime d'hélice de 150 à 165 tr/min. Le `navire.toml` porte maintenant 172,75 tr/min : rapport de 2,89 (500 tr/min) à 2,98 (514 tr/min), comme la recherche « machine ».
- **Moteur plausible du KVLCC2.** Puissance absorbée par l'hélice à 15,5 nœuds et 73,71 tr/min : 21,0 MW (DÉDUIT : J = 0,428, K_T 0,150, K_Q 0,0189 d'après NMRI). Avec 15,5 nœuds à 90 % de la puissance maximale (hypothèse du `navire.toml`), on obtient environ 23,4 MW à 76,3 tr/min. C'est un 6S80MC-C8.2 déclassé (L1 : 25 080 kW à 78 tr/min). Ses bouteilles sont celles du 7S : 2 × 12,0 m³, 720 m³/h.
- **Régime de moulinet du KVLCC2.** K_Q = 0 vers J = 0,85 (ajustement NMRI, DÉDUIT). À 15,5 nœuds, l'hélice en moulinet tourne vers 37 tr/min, soit 49 % de 76,3. C'est cohérent avec le 6S70MC de Mournianakis (43 tr/min sur 91, soit 47 %).

### 1.3 Repris sans réouverture (NON REVÉRIFIÉ)
Lectures de figures de Kitagawa (2015, 2024), Tanaka et Hori (2015) et Wang et al. (2018) ; programme de retard Berg (8 / 16 / 25 / 40 s) ; 1,8 °/s de *Coastal Inspiration* (TSB) ; 25 s de la carte de pilotage (Nautical Institute) ; 32 s du manuel Lips ; Yabuki et al. (1999, 2007) ; Koike et al. (2024) ; Hawdon et al. (1976) ; Eloot (2006) ; temps et courbes du guide 48/60CR ; guide W46F ; nombres de démarrages DNV et ABS ; IACS UR M25 Rev.3 et M3 Rev.5 ; SOLAS II-1/28.

### 1.4 État du code au départ de J4
- `helices.py` : 1er quadrant seulement. Hors domaine, la loi est évaluée sur max(n, 0) et max(u_P, 0) : effort borné mais faux (drapeau `hors_domaine`). Pas de couple pour les hélices à pas fixe. Hélice à pas variable : J ≥ 0 et pas ≥ 0.
- `machine.py` : régime imposé sans dynamique (pas fixe) ; régime constant et pas à vitesse limitée (pas variable). Ni inversion, ni air, ni programme de charge.
- `coque_mmg.py` : MMG avec seuil de vitesse U_s. À U = 0 en giration pure, aucun amortissement. En marche arrière, −R′₀ devient moteur.
- `safrans.py` : v_R proportionnel à β en radians ; effort normal f_α·sin α_R sans décrochage ; u_R borné à u_P ≥ 0.

---

## 2. Hélice 4 quadrants

### 2.1 Formulation retenue (LU : Smogeli 2006, § 2.1.2)
```
β   = atan2(u_P, 0,7·π·n·D)                       angle d'avance, défini en n = 0
V²  = u_P² + (0,7·π·n·D)²
T   = C_T(β) · ½ρ·V²·(π/4)·D²
Q   = C_Q(β) · ½ρ·V²·(π/4)·D³
K_T = C_T · (π/8)·(J² + (0,7π)²)                 même relation pour K_Q ; (π/8)(0,7π)² = 1,899
```
- Quadrants : 1er 0 à 90° (u_P ≥ 0, n ≥ 0) ; 2e 90 à 180° (u_P ≥ 0, n < 0) ; 3e −180 à −90° (u_P < 0, n < 0) ; 4e −90 à 0° (u_P < 0, n ≥ 0).
- n est compté **positif dans le sens qui pousse en avant**, pour chaque hélice. La main de l'hélice (à droite, à gauche) n'agit alors que sur les efforts latéraux (§ 2.6). Häusler et al. le font par β = π − atan2 pour une hélice à gauche (LU) ; c'est la même chose.
- Plus de singularité en n = 0 ni en u = 0. Le couple est disponible partout : il alimente la dynamique d'arbre (§ 4).

### 2.2 Données de forme (DÉDUIT des coefficients LUS)
Courbes de la série B4-70 (Z = 4, A_E/A_0 = 0,70), calculées par `quatre_q.py`.

| β (°) | C_T, P/D 0,8 | 10·C_Q, P/D 0,8 | C_T, P/D 1,0 | 10·C_Q, P/D 1,0 |
|---|---|---|---|---|
| −180 | −0,134 | −0,209 | −0,183 | −0,331 |
| −150 | 0,158 | 0,161 | 0,101 | 0,126 |
| −120 | 0,681 | 0,885 | 0,638 | 0,985 |
| −90 | 0,758 | 0,863 | 0,708 | 0,963 |
| −60 | 0,830 | 0,976 | 0,822 | 1,227 |
| −30 | 0,463 | 0,526 | 0,509 | 0,703 |
| 0 | 0,182 | 0,226 | 0,234 | 0,351 |
| 30 | −0,119 | −0,119 | −0,061 | −0,068 |
| 60 | −0,638 | −0,782 | −0,607 | −0,916 |
| 90 | −0,796 | −0,954 | −0,770 | −1,149 |
| 120 | −0,712 | −0,879 | −0,732 | −1,157 |
| 150 | −0,358 | −0,424 | −0,386 | −0,588 |
| 180 | −0,134 | −0,209 | −0,183 | −0,331 |

| Grandeur | P/D 0,8 | P/D 1,0 |
|---|---|---|
| K_T0 / K_Q0 (point fixe avant) | 0,346 / 0,0430 | 0,445 / 0,0666 |
| K_T0r / K_Q0r (point fixe arrière) | −0,255 / −0,0397 | −0,347 / −0,0628 |
| Rapport des poussées arrière / avant au point fixe | 0,74 | 0,78 |
| J de poussée nulle / de couple nul (moulinet) | 0,852 / 0,902 | 1,026 / 1,103 |
| K_T au 2e quadrant, J = −0,5 / −1,0 / −1,82 | −0,259 / −0,672 / −1,474 | −0,321 / −0,744 / −1,588 |

Pour un autre P/D : interpolation linéaire entre les deux jeux, bornée à [0,8 ; 1,0] (ESTIMÉ). Réserve de Smogeli (remarque 2.3) : une série d'hélices fixes n'est pas une hélice à pas variable dont on change le pas.

### 2.3 Ancrage sur l'hélice de chaque navire (ESTIMÉ, méthode)
```
C_T,navire(β) = s_T(β) · C_T,série(β + δ(β))        de même pour C_Q avec s_Q et δ_Q
```
- s_T est linéaire par morceaux en β, périodique, fixé à des **ancres** :
  - β = 0 : rapport des K_T au point fixe, navire / série ;
  - β = 180° : point fixe en arrière mesuré ; à défaut, K_T0r = 0,60 × K_T0 (mesure du KVLCC1 par Kitagawa 2015 ; α_k de Takashina 2024) ;
  - β = ±90° (hélice bloquée) : rapport des A_E/A_0, navire / 0,70 ; à défaut, moyenne des ancres à 0 et 180° ;
  - autres ancres là où le navire a des mesures (2e quadrant du KVLCC2).
- δ(β) aligne le zéro de poussée du navire sur celui de la série, puis décroît linéairement jusqu'à 0 à 90°. Il évite un facteur négatif près de K_T = 0.
- Pas de données aux 3e et 4e quadrants pour aucun navire : interpolation entre les ancres.

**KVLCC2 (DÉDUIT : `kvlcc2_table.py`).** Série P/D 0,8. Zéros de poussée : navire J = 0,768 (β = 19,25°), série 0,852 (21,18°).

| Ancre β (°) | s_T | Origine |
|---|---|---|
| −180 et 180 | 0,70 | Point fixe arrière : 0,179, entre Kitagawa 2015 (0,173) et Tanaka 2015 (0,19) |
| −90 et 90 | 0,62 | A_E/A_0 0,431 / 0,70 |
| 0 | 0,847 | Continuité avec le MMG à J = 0 (k0 = 0,2931) |
| 19,99 (J = 0,80) | 0,852 | Continuité avec le MMG à J_lim, avec δ = 1,91° |
| 140 / 145 / 150 / 155 / 160 | 1,00 / 0,95 / 0,87 / 0,78 / 0,75 | Points de Tanaka et Kitagawa convertis en C_T |

Écart aux mesures du 2e quadrant (K_T) : au plus 0,031 (palier de Kitagawa vers J = −0,3) et 0,042 (Tanaka, J = −1,82). Hélice bloquée : C_T(90°) = −0,493, soit un k2 équivalent en n = 0 de −0,194 (le polynôme MMG prolongé donnerait −0,1385).

Couple du KVLCC2 : au 1er quadrant, ajustement NMRI (DÉDUIT, écart ≤ 0,0003) : K_Q = 0,03071 − 0,01856·J − 0,02045·J². Ancres s_Q : 0,715 à β = 0 ; 0,62 à ±90° ; 0,86 à 140° ; 0,45 à ±180°. Les ancres arrière reposent sur une lecture de Tanaka (10K_Q « très proche » de K_T) : couple arrière incertain, à surveiller (§ 8).

### 2.4 Raccord avec le MMG au 1er quadrant
- Si n > 0 et 0 ≤ J ≤ J_lim : polynôme MMG du navire, **mêmes opérations que le code actuel**. Les essais J1 restent identiques au bit près.
- Ailleurs : table C_T(β), C_Q(β), construite hors exécution par un outil (proposé : `pytheas/outils/quatre_quadrants.py`), écrite dans `navire.toml` (`[helices.quatre_quadrants]` : `beta_deg`, `C_T`, `C_Q`), interpolée linéairement. Continuité C⁰ par construction aux ancres J_lim et J = 0.
- J_lim : fin des données du polynôme. KVLCC2 0,80 (NMRI) ; ferry d'Hiroshima 0,90 (ESTIMÉ : sous son zéro de poussée, J = 0,954).

### 2.5 Sillage et succion hors du 1er quadrant
- **KVLCC2 (une hélice) : Kitagawa et Tsukada 2024 (LU)**, avec J_P = u/(n·P), P pas en mètres :
  - n < 0 : 1 − t_P = 0,8461 si J_P ≤ −1 ; 1,749 + 0,9035·J_P jusqu'à −0,4599 ; 0,9322 − 0,8740·J_P au-delà. J_P borné à [−5 ; 1], domaine recommandé par les auteurs.
  - n < 0 : 1 − w_P = 0,7730 + 0,05381·J_P (KVLCC1, même hélice). Navire culant, hélice en arrière : 0,771 (navire E, seule mesure).
  - n ≥ 0 et u < 0 (4e quadrant) : 1 − w_P = 1 (Takashina 2024, LU).
- **Ferries bi-hélice (ESTIMÉ)** : forme simple de Takashina, faute de mesure bi-hélice. 1 − t_P constant (valeur MMG) ; 1 − w_P = 1 si u < 0 ; sillage gaussien actuel si u ≥ 0.
- **Continuité.** u_P = u·(1 − w_P) reste continu en u = 0. En n = 0, le passage de t_P (MMG) à la loi de Kitagawa ferait un saut de l'effort de l'hélice bloquée (0,78 contre 0,85). Transition linéaire en β de 90 à 100° (ESTIMÉ).

### 2.6 Efforts déséquilibrés (hélice en arrière)
```
n < 0 :  Y_P = ρ·n²·D⁴·Y*        N_P = ρ·n²·D⁴·L·N*        (forme de Kitagawa et Tsukada 2024)
```
- Y* et N* constants, ce qui donne Y_P → 0 quand n → 0 : continuité assurée (ESTIMÉ). On ignore la croissance pour J_P < −2 vue sur le KVLCC1 : son signe change d'un navire à l'autre, selon les auteurs.
- Hélice à droite (KVLCC2) : force vers bâbord, moment vers tribord, donc abattée sur tribord (Tanaka 2015, Wang 2018, Kitagawa 2015). Hélice à gauche : signes opposés.
- Valeurs : KVLCC2, Y* = −0,032 et N* = +0,019 (moyennes des lectures de Tanaka, ESTIMÉ). Autres navires : moyennes de Kitagawa 2024, Y* = −0,048 et N* = +0,0166, avec le signe selon la main de l'hélice.
- Ferry d'Hiroshima (rotation vers l'extérieur) : hélice tribord à droite, bâbord à gauche. Les deux efforts s'annulent quand les régimes sont égaux, ce qui est cohérent avec y_s/L = −0,07 (Okuda 2019S).

### 2.7 Safran : vitesse d'entrée et effort en 4 quadrants
- n ≥ 0 : éq. 25 du MMG (code actuel) ; seul ajout, u < 0 (§ 3.5).
- n < 0 : modèle de Kitagawa et Tsukada 2024 (LU, éq. 7 à 11) :
```
u_R1 = k_xPR·n·D·√(8·|K_T|/π)                    si u > 0
u_R1 = u·(1 − w_R) + k_xPR·n·D·√(8·|K_T|/π)      si u ≤ 0
u_R2 = u·(1 − w_R)
S    = η·u_R1·|u_R1| + (1 − η)·u_R2·|u_R2| ;   u_R = signe(S)·√|S|
```
  KVLCC2 : k_xPR = 0,15 (ESTIMÉ, entre 0,125 de Kitagawa 2015 et environ 0,20 lu en 2024) ; 1 − w_R = 0,46 en avant et 0,80 en culant (lectures de 2024).
- Transition entre les deux modèles : linéaire en β de 90 à 100° (ESTIMÉ).
- Effort : forme 4 quadrants de Takashina (éq. 33), où u_R·|u_R| remplace u_R². Plafond de décrochage : C_N = f_α·sin α_R pour |α_R| ≤ α_stl, puis constant (forme de Kitagawa 2015, éq. 5). α_stl NON TROUVÉ : 35° par défaut (ESTIMÉ, borne des essais MMG). Safran à volet de l'E-Flexer : valeur propre, à fixer avec son modèle de volet.
- Interactions hélice en arrière (KVLCC1, Kitagawa 2015, LU) : pour J_P < −1, t_R = 0,274, a_H = 1,213, x_H/L = −0,480. Pour −1 ≤ J_P ≤ 0, t_R = a_H = 0 (ESTIMÉ : mesures faibles, parfois de signe inverse selon Kitagawa 2024). Transition linéaire entre les deux.

### 2.8 Hélice à pas variable : pas inversé et navire culant (ESTIMÉ, méthode)
Le moteur n'est pas réversible : n ≥ 0 toujours. Il faut K_T(J, p) pour J < 0 (navire culant) et pour p < 0 (pas inversé). p est le pas en fraction de P_D_max.

1. **Symétrie (DÉDUIT, théorie de l'élément de pale à profil symétrique).** Changer le signe du pas et de la vitesse d'avance change le signe de la poussée sans changer le couple : T(−P, −V_a) = −T(P, V_a) et Q(−P, −V_a) = Q(P, V_a).
2. **Pas nul prolongé à J < 0** : K_T(J, 0) impair, K_Q(J, 0) pair (conséquence du point 1).
3. **Pas avant, navire culant (J < 0)** : 4e quadrant de la série B4-70 (P/D interpolé), mis à l'échelle pour coïncider en J = 0 avec la série B d'Oosterveld déjà codée.
4. **Pas inversé**, interpolation linéaire en p, comme le code actuel entre 0 et 0,6 :
```
K_T(J, p) = K_T(J, 0) + (p / p_AR)·[K_T,AR(J) − K_T(J, 0)]        pour p_AR ≤ p < 0
K_T,AR(J) = −α_T · K_T(−J, P_eff/D)       K_Q,AR(J) = α_Q · K_Q(−J, P_eff/D)
P_eff/D   = 0,93 · |p_AR| · P_D_max
```
   - 0,93 : rapport du pas effectif au pas géométrique à 0,7 R, à −18° (Yabuki 1999 : −0,661 contre −0,715, DÉDUIT). Les pieds de pale gardent un pas avant.
   - α_T = 0,74 et α_Q = 0,92 : rapports arrière / avant au point fixe de la B4-70 à P/D 0,8. Le profil inversé est pénalisé comme pour une hélice fixe en rotation inverse (ESTIMÉ ; à caler sur une traction au point fixe en arrière si ETDEL la connaît).
5. **Effort latéral en pas inversé** : forme de Koike et al. (2024) en (θ − θ0)², nulle au pas de poussée nulle. Coefficient calé pour qu'au pas arrière maximal Y* = −0,048 et N* = +0,0166 (Kitagawa 2024), signe selon la main de l'hélice (ESTIMÉ ; C_Y de Koike NON TROUVÉ). Yabuki (1999) observe une abattée de sens variable sur un navire à pas variable : la valeur moyenne reste faible.
6. **Succion et sillage** : forme simple de Takashina (§ 2.5), le pas inversé jouant le rôle de n < 0 (lecture déjà proposée par `ferry_cote_d_opale_estime.md` § 4.2).

### 2.9 Contrôle par la forme de Takashina
Le modèle 2 de Takashina (LU), avec les k du KVLCC2, sert de contrôle d'ordre de grandeur au banc. Au 2e quadrant, il s'écrit K_T = −α_k·k0 + k2·J². Avec k2 = −0,1385, il sous-estime la poussée arrière dès |J| > 0,6 (DÉDUIT) :

| \|J\| | Mesure (Tanaka ou Kitagawa) | Takashina, k2 = −0,1385 | Table du § 2.3 |
|---|---|---|---|
| 0 | −0,173 à −0,19 | −0,176 | −0,179 |
| 0,8 | −0,365 | −0,265 | −0,380 |
| 1,03 | −0,54 | −0,32 | −0,544 |
| 1,82 | −1,51 | −0,635 | −1,468 |

---

## 3. Coque basse vitesse

### 3.1 Défaut constaté et causes
- **MMG hors domaine.** KVLCC2 identifié pour |β| ≤ 20° et |r′| ≤ 0,8 (Yasukawa & Yoshimura 2015, § 3.3.2). À β = 90°, le polynôme donne X′ = +0,709, Y′ = 1,922, N′ = 0,167 (DÉDUIT, recherche « coque »). Mesure de l'Esso Osaka, VLCC voisin : Y′ ≈ 0,9 et N′ ≈ 0 (Yoshimura 2009, fig. 3, lecture). Le MMG double l'effort latéral et invente un moment et une poussée.
- **Pas d'amortissement de lacet à U = 0.** Les termes en r′ sont adimensionnés par U.
- **Safran à grande dérive.** v_R utilise β en radians (§ 1.1, n° 12) et l'effort normal n'a pas de décrochage. À β = 90°, l'entrée transversale est surestimée de 57 %, avec la pente de portance appliquée à 90° d'incidence.
- Simulation de contrôle (coque seule, KVLCC2, 1 nœud de courant par le travers) : MMG 2,4 °/min, −19,5° en 10 min ; modèle unifié 0,37 à 0,45 °/min (DÉDUIT, recherche « coque »). La coque seule n'explique pas les 19 °/min observés dans Pytheas. Le safran (point précédent) et l'hélice stoppée y contribuent : l'essai E4-3 doit mesurer chaque part.

### 3.2 Modèle retenu : Yoshimura, Nakao et Ishibashi 2009, écrit pour Pytheas
Vitesses relatives à l'eau, au milieu (v_m) ; U = √(u² + v_m²) ; L = Lpp ; dérivées **pures** du MMG de chaque navire (§ 1.2).
```
X_H,U = ½ρ·L·d·X′₀(β)·u·U + ½ρ·L²·d·X′vr·v_m·r
X′₀(β) = −R′(U)·[1 + (k_A − 1)·|β|/π]                         k_A = X′₀(A)/X′₀(F)
Y_H,U = ½ρ·L·d·Y′v·v_m·|u| + ½ρ·L²·d·Y′r·r·u − ½ρ·d·C_D·∫ |v_m + C_rY·r·x|·(v_m + C_rY·r·x) dx
N_H,U = ½ρ·L²·d·N′v·v_m·u + ½ρ·L³·d·N′r·r·|u| − ½ρ·d·C_D·∫ |v_m + C_rN·r·x|·(v_m + C_rN·r·x)·x dx
```
- Intégrales de −L/2 à +L/2. C_rY dans Y, C_rN dans N (coquille des éq. 7 et 9 de l'article, déjà relevée par la recherche).
- β = atan2(−v_m, u) sur 360°. La résistance s'oppose toujours à u : le terme −R′₀ « moteur » en marche arrière disparaît.
- Termes linéaires en |u| ou u (et non en U) : à 90° de dérive, seuls restent la traînée transversale et ses moments.
- À u = v = 0 : X = Y = 0 et N = −½ρ·L⁴·d·C_D·C_rN²·r·|r|/32 (éq. 10). C'est l'amortissement qui manquait.
- **Intégrales en forme fermée (DÉDUIT)**, sans quadrature dans le RK4. Avec s = v_m + b·x et b = C·r :
```
∫ s·|s| dx   = [ s²·|s| / (3b) ]                      entre x = −L/2 et +L/2 (b ≠ 0) ; v_m·|v_m|·L si b = 0
∫ x·s·|s| dx = [ (s³·|s|/4 − v_m·s²·|s|/3) / b² ]     (b ≠ 0) ; 0 si b = 0
```
  Pour |b|·L petit devant |v_m|, les différences s'annulent mal. Il faut une branche de remplacement déterministe, par exemple une quadrature de Gauss à nombre de points fixe.

### 3.3 Raccord avec le MMG de route (ESTIMÉ)
```
F_H = w·F_MMG + (1 − w)·F_U          w = w_β · w_r          S(x) = 3x² − 2x³
w_β : 1 si |v_m| ≤ u·tan β1 ; 0 si |v_m| ≥ u·tan β2 ou u ≤ 0 ; sinon S((u·tan β2 − |v_m|) / (u·(tan β2 − tan β1)))
w_r : 1 si |r|·L ≤ r1·U ;     0 si |r|·L ≥ r2·U ;            sinon S((r2·U − |r|·L) / ((r2 − r1)·U))
```
- Défauts : β1 = 20°, β2 = 40°, r1 = 0,8, r2 = 1,2. Ce sont les bornes du domaine d'identification du MMG du KVLCC2 et une transition de 20° et 0,4.
- Ce poids ne divise ni par u ni par U hors des branches. À U → 0 avec r ≠ 0, w_r = 0 : le modèle unifié prend la main, avec son amortissement. À U = 0 et r = 0, les deux modèles donnent zéro.
- Saut évité : basculer en β = 20° ferait +19 à +23 % sur Y′ et −8 % sur N′ (recherche « coque », DÉDUIT).
- Garde-fou J1 : relever le maximum de |β| et de |r′| atteint dans chaque essai J1. Si β1 ou r1 sont dépassés, les relever au maximum mesuré plus une marge ; le poids vaut alors 1 dans tous les essais J1.

### 3.4 Coefficients par navire
| Navire | C_D | C_rY | C_rN | k_A | Méthode |
|---|---|---|---|---|---|
| KVLCC2 | 0,854 | 1,749 | 0,566 | 1,316 | Esso Osaka mesuré × rapport des régressions KVLCC2 / Esso. C_rN recoupé par le N′rrr du MMG : 0,570. k_A : KVLCC1 mesuré (Kitagawa 2024, tableau 2). |
| Ferry d'Hiroshima | 0,74 | 1,72 | 1,01 | 1,09 | C_D et C_rY : PCC mesuré × rapport des régressions (navire dans le domaine des régressions : 0,629 / 1,827 / 1,233). C_rN calé sur le N′rrr du MMG (continuité) ; fourchette 1,01 à 1,23. k_A : moyenne des carènes fines (Kitagawa 2024). |
| E-Flexer | 0,64 | 2,53 | 1,08 | 1,09 | Hors domaine des régressions (L/d 31,6 : C_D négatif). C_D : Hoerner 2D à B/2T = 2,17 (0,639), proche du PCC mesuré (0,648). C_rY : régression bornée à L/B = 6,9, proche du SR108 mesuré (2,590). C_rN calé sur le N′rrr (lui-même ESTIMÉ) ; fourchette 1,08 à 1,34. |

Tous ces coefficients sont ESTIMÉS et peuvent être calés sur l'évitage (E4-9), un seul à la fois, avec l'essai cible noté.

Ordres de grandeur (DÉDUIT, KVLCC2) : à U = 0, N = −8,2 MN·m pour 10 °/min. Inertie en lacet 3,32E12 kg·m² : une giration de 10 °/min est divisée par deux en 20 min environ, sans safran ni hélice.

### 3.5 Safran à grande dérive (même poids w)
- v_R : la forme MMG (β·U) devient U·sin β = −v_m (Okuda et al. 2023, diaporama p. 13) : v_R = γ_R·(−v_m − ℓ′_R·r·L). Mélange avec w pour garder J1 au bit près ; à 20°, l'écart entre β et sin β est de 2 %.
- a_H : constant jusqu'à 60° de dérive, linéaire jusqu'à 0 à 90°, nul au-delà (Okuda 2023). Yoshimura (2009) propose des interactions nulles dès 30° : écart entre deux sources, on retient la plus récente.
- u_R < 0 (navire culant) : α_R par atan2, effort en u_R·|u_R| (§ 2.7), plafond de décrochage.
- Validité du modèle de safran MMG : |β| < 45° (Yasukawa, Ishikawa & Yoshimura 2021, résumé). Au-delà, le safran n'est qu'un ordre de grandeur.

---

## 4. Machine

### 4.1 Structure commune (LU : Theotokatos 2008 ; Mournianakis 2015, éq. 6.2.1)
```
(I_moteur + I_arbre + I_hélice + I_eau)·dω/dt = Q_moteur − Q_hélice − Q_frottement
```
- Q_hélice : couple 4 quadrants (§ 2), donc moulinet et freinage par l'eau compris. Eau entraînée : 5 à 30 % de l'hélice sèche (Mournianakis, § 6.2.2).
- Q_moteur = 0 combustible coupé ; Q_air pendant le lancement et le freinage à l'air ; sinon sortie d'un régulateur PI sur le régime, bornée par :
  - un limiteur de couple fonction du régime (forme ESTIMÉE ; contrôle : au moins 1,1 fois le couple de l'hélice au point fixe sous 60 % du régime, marge exigée par Everllence pour franchir une plage critique) ;
  - un programme de charge (§ 4.2 à 4.4).
- Ordre du poste → consigne de régime ou de pas → programme (normal ou urgence) → régulateur. L'urgence est reconnue sur un grand déplacement du levier de l'avant vers l'arrière (W46F, LU), ou sur un bouton.
- Le type `regime_constant` actuel reste pour le banc J1 et les essais publiés à régime imposé. Le nouveau type (`regime_dynamique` pour un pas fixe, `pas_variable_dynamique`) sert au jeu.
- État dans `EtatNavire` : ω par ligne (actionneur intégré), pression des bouteilles (actionneur), états discrets de la séquence (`discrets`). Fonctions pures, comme le contrat § 4.5.

### 4.2 KVLCC2 : deux-temps lent réversible, prise directe

**Moteur.** 6S80MC-C8.2 plausible (§ 1.2). Le moteur réel du KVLCC2 n'est pas publié.

**Séquence d'inversion (LU : MAN fig. 16.01.08a ; ordre de grandeur des durées : Mournianakis § 7.4)**
1. Ordre Stop ou arrière : combustible coupé. Le régime tombe vers le moulinet en quelques secondes (6S70MC : de 91 à 43 tr/min en 6 s environ).
2. Moulinet : l'eau entraîne l'hélice. Le régime suit la vitesse (J ≈ 0,85, K_Q = 0, moins le frottement).
3. Air de freinage admis, calage arrière, quand le régime passe sous n_frein (15 à 30 % du régime MCR nominal). L'air freine l'arbre, puis le lance en arrière.
4. Combustible injecté au-delà du niveau combustible (8 à 12 %) dans le nouveau sens. Stabilisation de 6 à 8 s.
5. Échec si la pression est trop basse ou le couple d'hélice trop fort : relance, qui consomme de l'air.
6. Manœuvre regrettée : si le régime avant est encore au-dessus du niveau de démarrage, relance en avant en 2 à 3 s.
7. Arrière maximal : 90 % du régime MCR spécifié.

**Conséquence nautique (DÉDUIT).** À 15,5 nœuds, le moulinet tourne vers 37 tr/min. Pour descendre au niveau d'air de freinage, il faut que la vitesse tombe : vers 9,7 nœuds pour 30 % (23,4 tr/min), 8,1 nœuds pour 25 %, 6,5 nœuds pour 20 %. Sur résistance seule, de 15,5 à 9,7 nœuds, il faut environ 16 min et près de 19 L (DÉDUIT grossier : R′ d'autopropulsion 0,0079, masse ajoutée m_x ; moulinet négligé). Le niveau d'air de freinage pèse donc plus lourd que tout le reste sur la distance d'arrêt. Valeur par défaut : 30 %, le haut de la plage MAN (ESTIMÉ). Question 1 à ETDEL.

**Air de lancement**

| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Bouteilles | 2 × 12,0 m³, 30 bar | LU | MAN S80MC-C8.2, § 6.03 (6S et 7S) |
| Compresseurs | 720 m³/h au total, 2 × 360 m³/h | LU / ESTIMÉ | MAN ; partage égal (UR M61.1.3) |
| Recharge | +0,50 bar/min (deux), +0,25 bar/min (un seul) ; 15 → 30 bar en 30 ou 60 min | DÉDUIT | 720 m³/h pour 24 m³ |
| Démarrages exigés | 12 consécutifs, alternés avant et arrière | LU | IACS UR M61.1.5 |
| Chute par démarrage | 1,67 bar (≈ 40 Nm³) | ESTIMÉ | 12 démarrages de 30 à 10 bar |
| Démarrage impossible | sous 10 bar | ESTIMÉ | 6S70MC : succès dès 9 bar, échec à 7 bar ; 48/60CR et MaK : démarrage jusqu'à 10 bar |
| Alarme de basse pression | 15 bar | ESTIMÉ | 48/60CR (15 bar) ; MaK (14 bar) ; SOLAS exige une alarme qui laisse démarrer |
| Consommation | débit proportionnel à la pression, vanne ouverte : 1,67 bar pour 5 s à 30 bar | ESTIMÉ | Palier de 5 s du diagramme MAN ; le freinage coûte en plus le temps d'arrêt de l'arbre |
| Couple de l'air | 0,2 × Q_SMCR à 30 bar, proportionnel à (p − 1) | ESTIMÉ | Atteindre le niveau combustible (10 %) en 5 s depuis l'arrêt, avec l'inertie ci-dessous |
| Compresseurs automatiques | marche à 25 bar, arrêt à 30 bar | ESTIMÉ | Seuils arbitraires, sans effet sur les essais |

Les autres usagers (air de commande, sifflet) ne sont pas modélisés. MAN les inclut dans ses volumes : environ 2 m³ de volume fixe (DÉDUIT, § 6.03).

Affichage au poste (pour l'agent principal, changement de protocole) : pression des bouteilles, compresseurs en marche, alarme de basse pression, échec de lancement. Le nombre de lancements restants découle de la pression.

**Régimes, plage de manœuvre, montée en charge**

| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Régime MCR spécifié | 76,3 tr/min | ESTIMÉ | `navire.toml` |
| Régime MCR nominal (référence des %) | 78 tr/min | DÉDUIT | L1 du S80MC-C8.2 |
| Puissance, couple MCR | 23,4 MW ; 2,93 MN·m | DÉDUIT | § 1.2 |
| Régime minimal stable | 18 tr/min | ESTIMÉ | 20 à 25 % du nominal (MAN, MC à régulateur électronique) |
| Air de freinage, niveau combustible | 30 % (23,4 tr/min) ; 10 % (7,8 tr/min) | ESTIMÉ dans une plage LUE | MAN : 15-30 % et 8-12 % |
| Arrière maximal | 68,7 tr/min | DÉDUIT | 90 % de 76,3 (MAN) ; au moins 70 % (53,4) en route libre selon UR M25 Rev.3 |
| Plage de manœuvre | consigne filtrée au 1er ordre, τ = 50 s | ESTIMÉ | Constante de temps du pétrolier de MSS (`tanker.m`, Van Berlekom & Goddard 1972) ; rien de chiffré chez MAN |
| Au-dessus de 90 % du régime MCR | environ 30 min jusqu'à 100 % | LU | MAN, fig. 16.01.08a (MC/MC-C) ; G80ME-C10.7 : 80 → 90 % en 60 min, 90 → 100 % en 90 min |
| Inertie totale | 3E6 kg·m² | ESTIMÉ | Calée pour une chute au moulinet en 6 s environ (6S70MC, Mournianakis). Elle ne règle que la dynamique de quelques secondes. |
| Frottement | 8 % du couple nominal, en sens opposé à n | ESTIMÉ | Rapport de Smogeli (2006, tableau A.1) pour un propulseur, par analogie |
| Régulateur | retour au régime en moins de 5 s après une prise de charge de 50 % | ESTIMÉ | UR M3 (moteurs d'alternateur) prise comme cible de réglage |
| Plage critique | aucune | ESTIMÉ | Non publiée ; question 4 |

### 4.3 Ferry d'Hiroshima (deux hélices à pas fixe)
- Machine NON TROUVÉE (type, réversible ou à inverseur, puissance).
- Loi d'inversion **LUE** sur Okuda 2019S, fig. 6 (essai, moteurs de maquette) : régime constant jusqu'à 0,7 s environ, puis décroissance linéaire. Zéro vers 8,3 s, −15,2 tr/s (80 %) atteint vers 14,5 s. Pente : 2,5 tr/s par seconde (lecture ±0,3 s).
- Au réel, en similitude de Froude (λ = 33,3 ; temps × 5,77, DÉDUIT) : délai de 4 s, puis de +100 % à −80 % du régime en 80 s environ, soit 2,3 % du régime par seconde.
- Proposition (ESTIMÉ) : régime imposé suivant cette pente pour tout changement d'ordre, sans moulinet ni air. C'est la loi de l'essai publié, pas celle d'un moteur réel. Question 6.
- Crans arrière (ESTIMÉ) : mêmes régimes qu'en avant (43, 65, 86 tr/min). En arrière toute : 80 % d'En avant toute, soit 134,7 tr/min (protocole d'Okuda 2019S).

### 4.4 E-Flexer : deux MaK 12M43C, réducteur, hélices à pas variable
| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Puissance par ligne | 12 600 kW | LU | Fiche E-Flexer (CSI) |
| Régime moteur nominal | 500 ou 514 tr/min | LU | MaK VM 43 C (2008) |
| Rapport du réducteur | 2,89 à 2,98 | DÉDUIT | 500 ou 514 / 172,75 |
| Inertie moteur et volant ramenée à l'arbre | 44 800 à 47 300 kg·m² | DÉDUIT | 5 344 kg·m² × rapport² (MaK § 20) ; hélice, arbres et eau en plus, ESTIMÉS |
| Régime minimal du moteur | 165 tr/min (57 tr/min d'arbre) | LU / DÉDUIT | MaK |
| Régime minimal en combinateur | 70 % (121 tr/min d'arbre) | LU / DÉDUIT | MaK VM 43 C, § 4 |
| Air de lancement | 2 × 1 500 l, 30 bar ; minimum 14 bar ; 3,0 Nm³ par démarrage | LU | MaK, § 5 et 14 |
| Démarrages | environ 16 au total (8 par moteur) ; 1,0 bar par démarrage | DÉDUIT | 48 Nm³ utiles ; cohérent avec ABS (8 par moteur, hélices multiples, non réversible) |
| Compresseurs | 2 × 45 m³/h ; +0,50 bar/min (deux), +0,25 bar/min (un) | DÉDUIT | Capacité = volume × 30 (MaK) |
| Démarrage d'un moteur chaud | 50 s jusqu'au régime, puis 70 à 95 s de prise de charge | ESTIMÉ | Valeurs du MAN 48/60CR, moteur de même classe ; diagramme MaK illisible |
| Prise de charge normale | 10 → 60 % en 45 s environ, puis 5 à 10 min jusqu'à 100 % | ESTIMÉ | MAN 48/60CR, fig. 16 (lecture) |
| Prise de charge d'urgence | 10 → 100 % en 1 min environ | ESTIMÉ | Idem |
| Décharge | au moins 15 s de 100 à 0 % en service normal ; immédiate en urgence | ESTIMÉ | Wärtsilä 46F, § 2.2.1 |
| Charge maximale en arrière | 70 % | ESTIMÉ | MAN 48/60CR, fig. 16 |
| Moulinet combustible coupé | moins de 40 s | ESTIMÉ | MAN 48/60CR, § 2.12.3 |
| Prises de force | 2 × 2 600 kW, hors service par défaut | LU / ESTIMÉ | Le variateur permet un régime variable (WE Tech) ; question 10 |

---

## 5. Pas variable

### 5.1 Modes (LU)
- **Mode combiné** : un levier commande pas et régime par deux courbes (Berg ERC3000 : courbes à 9 points ; Wärtsilä ; MAN). La poussée maximale vient moins vite, car le moteur doit prendre ses tours (support ERSIM).
- **Mode manœuvre** (régime constant) : le levier ne commande que le pas. La poussée monte plus vite, mais les petites poussées sont moins fines et la consommation plus forte (ERSIM ; van Beek 2004). Mode imposé chez Berg quand l'alternateur attelé est couplé.
- **Régulation de charge** (Berg, W46F, MAN 48/60CR) : un PI réduit le pas quand la charge dépasse la limite fonction du régime. Le limiteur actuel de Pytheas en est la version instantanée.

### 5.2 Combinateur proposé pour l'E-Flexer (ESTIMÉ)
Levier x de −1 (arrière toute) à +1 (avant toute) ; crans 1 à 10 de chaque bord, comme sur *Sirena Seaways* (MAIB 06/2014).

| Levier | Régime d'arbre | Pas | Origine |
|---|---|---|---|
| 0 (Stop) | 70 % | 0 (poussée nulle au point fixe) | Régime minimal MaK en combinateur |
| 0 → +0,3 | 70 % | 0 → pas donnant 14,3 % de puissance | « Pas d'abord » (*Isle of Arran*, MAIB 13/2010) ; 14,3 % à 70 % de régime (MAN 48/60CR, tableau 21) |
| +0,3 → +0,9 | 70 → 100 % | puissance visée selon la courbe MAN : 27,9 % à 80 %, 50,2 % à 90 %, 65,8 % à 95 %, 76,8 % à 98 %, 85 % à 100 % | MAN 48/60CR, tableau 21 |
| +0,9 → +1 | 100 % | jusqu'à 100 % de puissance | Hausse du pas à forte charge (MAN 2018, derniers 10 à 15 %) |
| 0 → −0,4 | 70 % | 0 → pas arrière maximal | ESTIMÉ, symétrique |
| −0,4 → −1 | 70 → 100 % | pas arrière maximal, puissance bornée à 70 % | Charge maximale en arrière (MAN 48/60CR) |

Les pas de chaque point se calculent au banc en route libre, comme les crans actuels du transmetteur (CALCULÉ). La régulation de charge reste active.

### 5.3 Mode manœuvre proposé (ESTIMÉ)
- Régime d'arbre constant : 100 % (172,75 tr/min), comme le CRPM de Berg et *Coastal Inspiration*. Variante à 87 % : rapport 650/750 de l'*Isle of Arran*.
- Levier → pas, linéaire de −0,62 (arrière toute) à +1,0. Stop = pas de poussée nulle (définition actuelle de Pytheas). Sur un navire réel, le cran Stop est un pas géométrique légèrement positif (+3° sur *Coastal Inspiration*), ce que la définition de Pytheas absorbe déjà.

### 5.4 Pas inversé et temps de pas
| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Pas arrière maximal | −0,62 × P_D_max (P/D −0,706 ; −17,8° à 0,7 R) | ESTIMÉ | 0,65 × l'angle avant maximal (27,4°) ; sources de 0,51 à 0,78 (TSB, Lips, Nautical Institute) |
| Vitesse maximale du pas (hydraulique) | 0,08 P/D par seconde | ESTIMÉ | 1,8 °/s mesuré (*Coastal Inspiration*, TSB) : 0,069 à 0,088 P/D/s selon le pas. Remplace 0,10 (Hawdon, tableau III), à confirmer. |
| Butée avant → butée arrière | 23 s | DÉDUIT | Course de 1,846 P/D à 0,08 (22 s depuis le cran En avant toute, pas 0,942). Références : 25 s (Nautical Institute), 21,7 à 27 s (TSB, DÉDUIT), 32 s (Lips) |
| Programme normal en avant | 0 → 50 % de pas en 8 s, 80 % en 16 s, 95 % en 25 s, 100 % en 40 s | ESTIMÉ | Exemple de réglage Berg ERC3000 |
| Décharge normale | au moins 15 s | ESTIMÉ | W46F |
| Urgence | sans rampe logicielle, vitesse hydraulique seule | ESTIMÉ | Réglage « emergency manoeuvre » (*Coastal Inspiration*) |
| Mise en drapeau ou sortie du drapeau | 90 s | ESTIMÉ | *Queen of Coquitlam* : environ 90 s du drapeau à l'embrayage (TSB) |
| Pas en panne de commande | maintenu | ESTIMÉ | La plupart des hélices modernes gardent leur pas (Verbeek 2022) |

---

## 6. Valeurs proposées par navire

### 6.1 KVLCC2
| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Hélice : D, P/D, A_E/A_0, Z, main | 9,86 m ; 0,721 ; 0,431 ; 4 ; à droite | LU | SIMMAN 2008 |
| Forme 4 quadrants | B4-70, P/D 0,8 | LU | Mournianakis 2015, tableau 7.5 (Roddy 2006) |
| Ancres s_T, δ | § 2.3 | DÉDUIT / ESTIMÉ | `kvlcc2_table.py` |
| K_Q au 1er quadrant | 0,03071 − 0,01856·J − 0,02045·J² | DÉDUIT | Ajustement NMRI |
| J_lim | 0,80 | LU | Fin des essais NMRI |
| Point fixe arrière K_T0r | −0,179 | ESTIMÉ | Entre Kitagawa (0,173) et Tanaka (0,19) |
| 1 − t_P, 1 − w_P (n < 0) | formules du § 2.5 | LU | Kitagawa et Tsukada 2024 |
| Y*, N* (n < 0) | −0,032 ; +0,019 | ESTIMÉ | Moyennes des lectures de Tanaka 2015 |
| k_xPR ; 1 − w_R avant / culant | 0,15 ; 0,46 / 0,80 | ESTIMÉ | Kitagawa 2015 et 2024 |
| t_R, a_H, x_H/L (J_P < −1) | 0,274 ; 1,213 ; −0,480 | LU | Kitagawa 2015 (KVLCC1) |
| Coque : C_D, C_rY, C_rN, k_A | 0,854 ; 1,749 ; 0,566 ; 1,316 | ESTIMÉ | § 3.4 |
| Poids de raccord β1, β2, r1, r2 | 20°, 40°, 0,8, 1,2 | ESTIMÉ | § 3.3 |
| Machine, air, régimes | § 4.2 | — | — |
| Crans arrière | 26 / 38 / 52 tr/min ; En arrière toute 68,7 | ESTIMÉ | Symétriques des crans avant ; arrière maximal MAN. Question 2. |

### 6.2 Ferry d'Hiroshima
| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Forme 4 quadrants | B4-70 interpolée à P/D 0,9 | ESTIMÉ | Moyenne des deux jeux |
| s_T(0) | 1,07 (bâbord), 1,05 (tribord) | DÉDUIT | k0 / K_T0 de la série à P/D 0,9 (0,396) |
| s_T(180°) | 0,85 / 0,83 | ESTIMÉ | K_T0r = 0,60 × k0 ; à caler sur E4-4 |
| s_T(±90°) | moyenne des deux précédentes | ESTIMÉ | A_E/A_0 NON TROUVÉ |
| J_lim | 0,90 | ESTIMÉ | Sous le zéro de poussée (0,954) |
| Succion, sillage hors du 1er quadrant | forme simple de Takashina | ESTIMÉ | § 2.5 |
| Y*, N* par hélice | −0,048 ; +0,0166, signe selon la main | ESTIMÉ | Kitagawa 2024 ; rotation vers l'extérieur |
| Coque : C_D, C_rY, C_rN, k_A | 0,74 ; 1,72 ; 1,01 ; 1,09 | ESTIMÉ | § 3.4 |
| Loi d'inversion | délai 4 s, puis 2,3 % du régime par seconde | DÉDUIT | Okuda 2019S, fig. 6 |
| En arrière toute | 134,7 tr/min | DÉDUIT | 80 % de 168,37 |

### 6.3 E-Flexer
| Grandeur | Valeur | Statut | Source ou méthode |
|---|---|---|---|
| Pas variable, 4e quadrant | B4-70 (P/D interpolé), raccordée à la série B en J = 0 | ESTIMÉ | § 2.8 |
| Pas arrière maximal p_AR | −0,62 | ESTIMÉ | § 5.4 |
| P_eff/D au pas arrière maximal | 0,657 | DÉDUIT | 0,93 × 0,706 |
| α_T, α_Q | 0,74 ; 0,92 | ESTIMÉ | B4-70, P/D 0,8 |
| Effort latéral en pas inversé | Y* −0,048, N* +0,0166 au pas arrière maximal, en (θ − θ0)² | ESTIMÉ | Koike 2024 (forme), Kitagawa 2024 (valeurs) |
| Sens de rotation | vers l'extérieur | ESTIMÉ | Comme le ferry de référence ; question 9 |
| Vitesse du pas | 0,08 P/D/s | ESTIMÉ | § 5.4 |
| Modes | combiné (§ 5.2) et manœuvre à 100 % (§ 5.3) | ESTIMÉ | Question 7 |
| Coque : C_D, C_rY, C_rN, k_A | 0,64 ; 2,53 ; 1,08 ; 1,09 | ESTIMÉ | § 3.4 |
| Machine | § 4.4 | — | — |

---

## 7. Essais de J4 proposés

| N° | Essai | Cible chiffrée | Source | Tolérance proposée |
|---|---|---|---|---|
| E4-1 | Continuité : balayages de n de +n0 à −n0 à u fixé, de u de +U à −U à n fixé, de β sur 360° à U fixé, de U vers 0 | Aucun saut d'effort ; aucun NaN ; efforts finis à U = 0 | Critère J4 (`docs/90` § 15) | Saut entre deux pas de balayage fins borné par la pente locale (règle de l'agent validation) |
| E4-2 | Non-régression J1 | Essais J1 identiques au bit près (poids w = 1, J ≤ J_lim) | Règle § 2.4 et § 3.3 | Égalité exacte |
| E4-3 | Navire stoppé dans un courant de travers de 1, 2, 3 nœuds (KVLCC2) : coque seule, puis avec safran, puis complet | Coque seule : 0,4 °/min au plus, moins de 5° en 10 min (modèle unifié : 0,37 à 0,45 °/min, +2,9 à +3,6°). Avec x_G = 0 : rotation nulle. Part de chaque module relevée. | Recherche « coque » (DÉDUIT) ; symétrie | Cibles indicatives ; jugement d'ETDEL sur le complet |
| E4-4 | Arrêt du ferry de 100 m, maquette (`ferry_hiroshima_maquette`), eau profonde h/d = 23,3, barre 0 | Rotation extérieure : approche 1,39 m/s, 19,0 tr/s, loi de la fig. 6 jusqu'à −15,2 tr/s : x_s/L = 5,28, y_s/L = −0,07, t_s = 18,7 s. Intérieure : 1,44 m/s : 5,93 ; −0,21 ; 20,1 s | Okuda et al. 2019S, tableau 6, fig. 6 | ±10 % sur x_s et t_s ; \|y_s/L\| ≤ 0,3 (ESTIMÉ) |
| E4-5 | Arrêt d'urgence du KVLCC2 au réel depuis 15,5 nœuds, barre 0 | Course ≤ 15 L, au plus 20 L (grand navire). Fourchette MSC/Circ.1053 avec C = V·t/(2L) et le délai t simulé : 7,3 à 11,8 L pour 60 s ; 10,3 à 14,8 L pour 300 s ; 11,8 à 16,3 L pour 420 s. Abattée sur tribord. | MSC.137(76) § 5.2 ; MSC/Circ.1053, appendice 3 ; Tanaka 2015, Wang 2018 | Critère OMI strict ; fourchette indicative |
| E4-6 | Arrêt du KVLCC2 en maquette, comparaison qualitative avec l'essai libre du NMRI | Maquette de 2,91 m, 0,4905 m/s, −10,36 tr/s : X/L ≈ 4,05, Y/L ≈ +0,70 (lecture de figure). Avec `kvlcc2_l7` en similitude de Froude : 0,761 m/s, −6,68 tr/s. | Wang et al. 2018 (essai de Tsukada et al. 2017) | ±15 % (lecture de figure, effet d'échelle de la résistance non corrigé) |
| E4-7 | Arrêt d'urgence de l'E-Flexer à la vitesse d'essai | Course ≤ 15 L ; fourchette 5,5 à 7,9 L (60 s) ou 7,2 à 9,7 L (120 s) ; déviation latérale faible (symétrie) | MSC.137(76) ; MSC/Circ.1053 | Critère OMI strict |
| E4-8 | Machine du KVLCC2 : coupure, moulinet, freinage, lancement arrière ; air | Chute au moulinet en 6 s environ ; moulinet ≈ 37 tr/min à 15,5 nœuds ; au moins 12 lancements alternés depuis 30 bar (le nombre exact découle des valeurs ESTIMÉES) ; alarme à 15 bar ; recharge de 15 à 30 bar en 30 min (deux compresseurs) ou 60 min (un) ; arrière ≤ 68,7 tr/min ; 30 min environ au-dessus de 90 % | MAN, IACS UR M61, Mournianakis (DÉDUIT et ESTIMÉ) | ±10 % sur les durées |
| E4-9 | Évitage sur place : ferry d'Hiroshima au propulseur d'étrave ; E-Flexer, propulseurs et hélices opposées | Pas de divergence à U → 0 ; vitesse de giration et dérive relevées ; plausibilité selon ETDEL | Critère J4 | Jugement d'ETDEL ; un seul coefficient ESTIMÉ calé à la fois |
| E4-10 | Pas variable de l'E-Flexer | Avant toute → arrière toute en 23 s (normal) ; décharge ≥ 15 s hors urgence ; régime en combinateur ≥ 70 % ; régime tenu en mode manœuvre (écart transitoire ≤ 10 %, retour en 5 s) | § 5.4 ; UR M3 | ±10 % |
| E4-11 | Marche arrière en route libre (trois navires) | Vitesse établie à En arrière toute relevée ; abattée de l'hélice relevée ; KVLCC2 : régime arrière tenu ≥ 70 % du régime MCR (53,4 tr/min) | IACS UR M25 Rev.3 | Valeurs relevées, plausibilité ETDEL |
| E4-12 | Taux de rotation après Stop (KVLCC2, U ≈ 0, r = 10 °/min) | Moment de −8,2 MN·m ; division par deux en 20 min environ (coque seule) | § 3.4 (DÉDUIT) | ±20 % ; plausibilité ETDEL |

Situation de référence du § 15 (`essai_arret_rade`, KVLCC2) : casser l'erre et s'arrêter sur un point. À reprendre à l'oral par l'instructeur.

---

## 8. Limites

### 8.1 Limites des modèles et des données
1. **Hélice du KVLCC2 en arrière** : 2e quadrant seulement, et en figures. Rien aux 3e et 4e quadrants. Le couple arrière repose sur une lecture qualitative de Tanaka.
2. **Formes 4 quadrants** : deux B4-70 seulement (P/D 0,8 et 1,0). Le jeu à P/D 0,8 vient d'un réseau de neurones (Roddy 2006), lu dans une thèse et non dans le rapport original (DTIC refuse le téléchargement).
3. **Pas variable** : aucune série ouverte en pas inversé. La symétrie de profil, α_T et α_Q sont des estimations. Vitesse de pas, pas arrière, combinateur et programmes de l'E-Flexer sont inconnus.
4. **Coque** : aucune mesure du KVLCC2, du ferry ou de l'E-Flexer au-delà de 30° de dérive. Coefficients transposés de l'Esso Osaka et du PCC. Le modèle unifié néglige X à 90° (Karasuno, Eloot) et l'asymétrie avant-arrière (PCC : moment de giration pure 20 à 30 % trop faible).
5. **Safran** : décrochage et interactions à grande dérive mal connus ; modèle MMG valable sous 45° de dérive.
6. **Machine** : ni gains du régulateur, ni limiteurs, ni consommation d'air par démarrage, ni pression minimale publiés pour un deux-temps MAN. Le niveau d'air de freinage domine la distance d'arrêt du KVLCC2. Le moteur du ferry d'Hiroshima est inconnu.
7. **Validation libre** : un seul essai libre de référence à l'arrêt par navire (ferry, KVLCC2 en maquette). Aucun essai au réel en accès libre.
8. **Calage** : seuls des paramètres ESTIMÉS et nommés sont calés, un essai cible chacun (règle de `ferry_cote_d_opale_estime.md` § 6.7). Aucune valeur LUE n'est retouchée.

### 8.2 Questions regroupées pour ETDEL (à verser au fichier des questions en attente par l'agent principal)
Chaque question a une valeur par défaut, appliquée en attendant la réponse.
1. **KVLCC2, arrêt d'urgence à la machine** : à quel régime admet-on l'air de freinage sur un deux-temps lent ? Peut-on freiner plus tôt en urgence ? *Défaut : 30 % du régime nominal (haut de la plage MAN).*
2. **KVLCC2, crans arrière** et régime d'En arrière toute. *Défaut : 26 / 38 / 52 tr/min, 68,7 tr/min.*
3. **KVLCC2, avant toute de manœuvre et régime de route** : faut-il deux crans, le programme de charge ne jouant qu'au-delà ? *Défaut : programme appliqué au-dessus de 68,7 tr/min.*
4. **Plage critique** du KVLCC2 (et des autres). *Défaut : aucune.*
5. **Air de lancement** : seuil d'alarme, pression minimale de démarrage, seuils des compresseurs. *Défaut : 15 bar ; 10 bar ; 25 et 30 bar.*
6. **Ferry de 100 m** : machine réversible ou à inverseur ? Temps d'inversion ? *Défaut : loi de l'essai d'Okuda (80 s de +100 % à −80 %).*
7. **E-Flexer, modes** : mode par défaut, régime en mode manœuvre, régime minimal du combinateur. *Défaut : manœuvre à 100 % au port, combiné en route, 70 %.*
8. **E-Flexer, pas** : pas arrière maximal, temps d'avant toute à arrière toute, existence d'un bouton d'urgence. *Défaut : −17,8° à 0,7 R ; 23 s ; urgence sans rampe.*
9. **E-Flexer, sens de rotation** des hélices. *Défaut : vers l'extérieur.*
10. **E-Flexer, prises de force** en manœuvre. *Défaut : hors service.*
11. **Temps de mise en drapeau** et d'embrayage d'une ligne. *Défaut : 90 s.*

---

## 9. Références

### 9.1 Documents utilisés
**Hélices et efforts en 4 quadrants**
- Smogeli Ø.N. (2006). *Control of Marine Propellers: from Normal to Extreme Conditions*. Thèse, NTNU, § 2.1, éq. 2.29 à 2.40, tableau 2.2, tableaux A.1 et A.3. https://hdl.handle.net/11250/237615
- Mournianakis K. (2015). *Modeling and simulation of the starting procedure of a large two-stroke marine diesel engine*. Thèse de diplôme, NTUA, § 2.3, 6.1, 6.2, 7.1 à 7.4, tableaux 7.1, 7.4 et 7.5. https://dspace.lib.ntua.gr/xmlui/bitstream/handle/123456789/42256/Mournianakis_Diploma_Thesis.pdf
- Takashina J., Yasukawa H., Ito M. (2024). Proposal for a simplified mathematical model of hydrodynamic force and moment at the low-speed manoeuvring (2nd report). Conf. Proc. JASNAOE 39, p. 245-254, éq. 8 à 12, 32 à 34, tableaux 2 et 4 à 7, fig. 11 et 12. https://www.jstage.jst.go.jp/article/conf/39/0/39_245/_article/-char/en
- Kitagawa Y., Tsukada Y., Miyazaki H. (2015). A study on mathematical models of propeller and rudder under maneuvering with propeller reverse rotation. Conf. Proc. JASNAOE 20, p. 117-120. https://www.jstage.jst.go.jp/article/conf/20/0/20_117/_article/-char/ja/
- Kitagawa Y., Tsukada Y. (2024). An experimental study for constructing a simple prediction method of a ship's hydrodynamic characteristics in a propeller reverse operation. Conf. Proc. JASNAOE 38, p. 413-420, tableaux 2 à 5. https://www.jstage.jst.go.jp/article/conf/38/0/38_413/_article/-char/ja/
- Kitagawa Y., Tsukada Y., Sawada R., Hirata K. (2024). An experimental study on a rudder force model in operations with propeller neutral rotation. Conf. Proc. JASNAOE 39, p. 269-275. https://www.jstage.jst.go.jp/article/conf/39/0/39_269/_article/-char/ja/
- Tanaka S., Hori S. (2015). Model test and CFD analysis of maneuvering forces on a ship under reverse rotations of propeller. Conf. Proc. JASNAOE 21, p. 511-514. https://www.jstage.jst.go.jp/article/conf/21/0/21_511/_article/-char/ja/
- Wang J., Sun C., Wan D. (2018). CFD simulations of ship stopping maneuver with reversing propeller. Conf. Proc. JASNAOE 27, p. 27-30. https://www.jstage.jst.go.jp/article/conf/27/0/27_27/_article/-char/ja/
- Häusler A.J., Saccon A., Hauser J., Pascoal A.M., Aguiar A.P. *Four-quadrant propeller modeling: a low-order harmonic approximation*. IST Lisbonne. https://isr.tecnico.ulisboa.pt/wp-content/uploads/2015/05/3233_C1-1.pdf
- SIMMAN 2008, KVLCC2, géométrie et essais NMRI en eau libre (`KVLCC_POT_NMRI.txt`, 21/09/2006). http://www.simman2008.dk/KVLCC/KVLCC2/kvlcc2_geometry.html ; http://www.simman2008.dk/PDF/KVLCC_POT_NMRI.zip
- Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Effect of propeller rotation direction on maneuverability of a twin-propeller and twin-rudder ship. Conf. Proc. JASNAOE 28, p. 511-516, tableaux 1 et 6, fig. 6, 12 et 13, doi:10.14856/conf.28.0_511. https://www.jstage.jst.go.jp/article/conf/28/0/28_511/_pdf/-char/ja
- Yabuki H., Sasaki N., Yoshimura Y. (1999). Stopping ability of a ship with single CPP and single rudder. J. Japan Inst. Navigation 101, p. 95-102. https://www.jstage.jst.go.jp/article/jin/101/0/101_KJ00004696350/_article/-char/ja/
- Koike H., Noborio Y., Maki A. (2024). Simplified model of CPP and its estimation considering unbalanced hydrodynamic force during low-speed maneuvering. Conf. Proc. JASNAOE 39, p. 263-267. https://www.jstage.jst.go.jp/article/conf/39/0/39_263/_article/-char/en
- Hawdon L., Carlton J.S., Leathard F.I. (1976). The analysis of controllable pitch propeller characteristics at off-design conditions. Trans. IMarE 88, p. 162-180. https://library.imarest.org/record/2097/files/2124.pdf

**Coque et safran**
- Yoshimura Y., Nakao I., Ishibashi A. (2009). Unified mathematical model for ocean and harbour manoeuvring. MARSIM 2009, éq. 1 à 21, tableaux 1 et 2, fig. 3 à 10. <https://eprints.lib.hokudai.ac.jp/repo/huscap/all/42969/MARSIM09(Yoshimura)auther.pdf>
- Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering predictions. J Mar Sci Technol 20:37-52, § 3.3.2, tableau 3. https://link.springer.com/content/pdf/10.1007/s00773-014-0293-y.pdf
- Okuda R., Yasukawa H., Yamashita T., Matsuda A. (2023). Diaporama du 01/06/2023, Université d'Hiroshima, p. 9, 13 et 15 (résumé d'Applied Ocean Research 135:103567). https://naoe.hiroshima-u.ac.jp/3koza/topics/2023/20230601-slide.pdf
- Yasukawa H., Ishikawa T., Yoshimura Y. (2021). Investigation on the rudder force of a ship in large drifting conditions with the MMG model. J Mar Sci Technol 26(4):1078-1095 (résumé). https://link.springer.com/article/10.1007/s00773-020-00789-4
- Miyauchi Y., Maki A., Umeda N., Rachman D.M., Akimoto Y. (2021). System parameter exploration of ship maneuvering model for automatic docking/berthing using CMA-ES. arXiv 2111.06124, éq. 4. https://arxiv.org/pdf/2111.06124
- Eloot K. (2006). *Selection, experimental determination and evaluation of a mathematical model for ship manoeuvring in shallow water*. Thèse, Universiteit Gent, § 2.1, 2.3, 4.2. https://www.vliz.be/imisdocs/publications/ocrd/69/139169.pdf
- Fossen T.I. MSS (Marine Systems Simulator) : `Hoerner.m`, `crossFlowDrag.m`, `tanker.m`. https://github.com/cybergalactic/MSS

**Critères et règles**
- OMI, résolution MSC.137(76), *Standards for ship manoeuvrability*, § 3.1, 4.2, 5.2. https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/MSCResolutions/MSC.137(76).pdf
- OMI, MSC/Circ.1053, *Explanatory notes to the standards for ship manoeuvrability*, appendice 3. https://www.traficom.fi/files/media/regulation/22701-MSC_1-Circ_1053_-_tulkinta_ship_manoeuvrability.pdf
- IACS UR M61 Rev.3 (février 2024), *Starting arrangements of internal combustion engines*. https://www.classnk.or.jp/hp/pdf/info_service/iacs_ur_and_ui/ur_m61_rev.3_feb_2024ul.pdf
- IACS, *Requirements concerning machinery installations* (recueil 2006 : UR M3 Rev.5, M25 Rev.3). https://maritimeexpert.wordpress.com/wp-content/uploads/2016/08/machinary.pdf
- SOLAS II-1/28, lu dans UK SI 1998/2514, règle 64. https://www.legislation.gov.uk/uksi/1998/2514/regulation/64/2018-12-20
- SOLAS 1974, texte néerlandais, article 49 (commande depuis la passerelle, alarme d'air de lancement). https://wetten-overheid.nl/wet/BWBV0003264/artikel/49

**Machines**
- MAN Diesel & Turbo (2014). *MAN B&W S80MC-C8.2-TII Project Guide*, § 1.04, 1.06, 2.04, 6.03, 16.01 (fig. 16.01.08a). https://www.everllence.com/applications/projectguides/2stroke/content/printed/replaced/S80MC-C8_2.pdf
- Everllence. *G80ME-C10.7 Project Guide*, § 1.06, 2.03, 12.01, 13.01. https://www.everllence.com/applications/projectguides/2stroke/content/printed/G80ME-C10_7.pdf
- Everllence (2026). *48/60CR IMO Tier II Project Guide – Marine*, § 2.6.3, 2.6.5, 2.12, 2.13.3, tableau 21. https://www.everllence.com/applications/projectguides/4stroke/Propulsion/PG_P-II_4860CR.pdf
- Caterpillar Motoren / MaK (2008). *Project Guide VM 43 C Propulsion*, § 4, 5, 14, 20 (hébergeur tiers). https://pdfcoffee.com/project-guide-mak-vm-43-c-propulsion-pdf-free.html
- Wärtsilä (2020). *Wärtsilä 46F Product Guide*, § 2.2. https://brandhub.wartsila.com/m/39438d6bb2d10bd3/original/Wartsila-46F-Product-guide.pdf
- Theotokatos G.P. (2008). Ship propulsion plant transient response investigation using a mean value engine model. Int. J. Energy 2(4):66-74. http://www.naun.org/multimedia/NAUN/energy/19-162.pdf

**Pas variable**
- MAN Energy Solutions (2018). *Basic principles of ship propulsion*, 5510-0004-04, ch. 3 et 5. https://www.man-es.com/docs/default-source/document-sync-archive/basic-principles-of-ship-propulsion-eng.pdf
- Berg Propulsion. *ERC 3000 Single B3 CCS, Operation & Service Manual*, issue 1.1. https://maritimeexpert.wordpress.com/wp-content/uploads/2017/12/berg-manual-cpp-contr-pitch-propeller.pdf
- John Crane-Lips (2000). *Instruction handbook, controllable pitch propeller installation*. https://maritimeexpert.wordpress.com/wp-content/uploads/2018/01/0615-230-01-01-3.pdf
- TSB Canada, rapports M11W0211 (*Coastal Inspiration*), M05W0111 (*Queen of Oak Bay*), M11W0199 (*Queen of Coquitlam*). https://www.tsb.gc.ca/eng/rapports-reports/marine/2011/M11W0211/m11w0211.html
- MAIB, rapports 13/2010 (*Isle of Arran*) et 06/2014 (*Sirena Seaways*). https://assets.publishing.service.gov.uk/media/547c6fc0ed915d4c1000003d/IsleofArranReport.pdf ; https://assets.publishing.service.gov.uk/media/547c6f2ce5274a429000000f/SirenaSeaways.pdf
- Verbeek E. (2022). MPX – beyond the basics. *Seaways*, The Nautical Institute. https://www.nautinst.org/resources-page/free-seaways-article-mpx-beyond-the-basics.html
- van Beek T. (2004). Technology guidelines for efficient design and operation of ship propulsors. Wärtsilä Marine News 1-2004. https://propellerpages.com/downloads/Technology_guidelines_for_efficient_design_and_operation_of_ship_propulsors.pdf
- *Engine Room Simulator (ERSIM), Lesson : CPP propulsion* (éditeur et date non indiqués). https://www.hrm1991.com/gallery/CPP%20propulsion%20trainer%20lesson%20tci.pdf
- The Maritime Executive (16/04/2019). WE Tech boost the power for E-Flexer. https://maritime-executive.com/article/we-tech-boost-the-power-for-e-flexer

**Projet**
- `docs/10_PHYSIQUE.md` (§ 5.2 à 5.6, annexe A) ; `docs/90_ORGANISATION_ET_FEUILLE_DE_ROUTE.md` (§ 15, J4) ; `docs/recherches/ferry_cote_d_opale_estime.md` ; `docs/recherches/navire_bihelice.md`.
- `pytheas/serveur/physique/helices.py`, `machine.py`, `coque_mmg.py`, `safrans.py` ; `bibliotheque/navires/kvlcc2`, `ferry_hiroshima`, `ferry_cote_d_opale` (`navire.toml`).

### 9.2 Documents utiles (non lus, payants ou inaccessibles)
- van Lammeren W.P.A., van Manen J.D., Oosterveld M.W.C. (1969). The Wageningen B-screw series. SNAME Trans. 77 (séries de Fourier 4 quadrants d'origine).
- Roddy R.F., Hess D.E., Faller W. (2006). *Neural network predictions of the 4-quadrant Wageningen propeller series*. NSWCCD-50-TR-2006/004 (DTIC : téléchargement refusé). https://apps.dtic.mil/sti/pdfs/ADA455497.pdf
- Oosterveld M.W.C. (1970). *Wake adapted ducted propellers* (séries 4 quadrants Ka) ; Gutsche F., Schroeder G. (1963) et Strom-Tejsen J., Porter R.R. (1972) (pas variable en 4 quadrants).
- Ueno M., Suzuki R., Tsukada Y. (2017). Estimation of stopping ability of full-scale ship using free-running model. Ocean Engineering 130:260-273 (payant).
- Koike H., Noborio Y., Wada, Maki A. (2024). Ocean Engineering 298, 117134 (article complet, valeur de C_Y).
- Yoshimura Y., Nomoto K. (1978). Modeling of manoeuvring behaviour of ships with a propeller idling, boosting and reversing. J. SNAJ 144:57-69 (constantes C1 à C5 à relire sur les pages).
- Oltmann P., Sharma S.D. (1984). 15th ONR Symposium on Naval Hydrodynamics (C_D(x) et bornes d'intégration).
- Hooft J.P. (1994). The cross-flow drag on a manoeuvring ship. Ocean Engineering 21(3):329-342.
- Sutulo S., Guedes Soares C. (2015). Applied Ocean Research 51:293-308 (seuils de raccord).
- Okuda R. et al. (2023). Applied Ocean Research 135:103567 (article complet, tables C_HX, C_HY, C_HN).
- Yoshimura Y., Masumoto Y. (2012). J. JASNAOE 14:63-73 (régressions mises à jour).
- Geertsma R.D. et al. (2017). Pitch control for ships with diesel mechanical and hybrid propulsion. Applied Energy 206.
- Sui C. et al. (2022). IJNAOE 14:100432 (arrêt d'urgence d'un deux-temps).
- Biwa T., Fukuda T., Oshida T. (1976). Simulation for crash astern of marine diesel engine. JIME 11(3):246-251 (résumé seul).
- IACS UR M25 Rev.5 (décembre 2024) ; règles DNV Pt.4 Ch.6 ; ABS (démarrages en installation multiple, texte d'origine).
