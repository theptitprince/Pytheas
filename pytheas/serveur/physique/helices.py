# ETDEL © 2026 — module hélices : hélices à pas fixe (FPP), sillage en giration, poussée, effort X_P (MMG)
"""Hélices à pas fixe, modèle MMG (§ 5.4), une ou plusieurs lignes d'arbres.

Source : Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering
predictions. J Mar Sci Technol 20:37–52, § 2.4, éq. (8) à (11), (15) et (16) ; paramètres KVLCC2 en
section 5.1 et tableau 3 (annexe A du cahier des charges).

Notations de l'article (origine au milieu du navire, x avant, y tribord, z bas, comme au § 4.7) :
    β    = tan⁻¹(−v_m/u)                 angle de dérive au milieu ; U = √(u² + v_m²) ; r′ = r·Lpp/U
    β_P  = β − x′_P·r′                   (15) angle d'incidence géométrique à l'hélice
    (1 − w_P)/(1 − w_P0) = 1 + [1 − exp(−C_1·|β_P|)]·(C_2 − 1)      (16), C_2 selon le signe de β_P
    J_P  = u·(1 − w_P)/(n_P·D_P)         (11)
    K_T  = k_0 + k_1·J_P + k_2·J_P²      (10)
    T    = ρ·n_P²·D_P⁴·K_T(J_P)          (9)
    X_P  = (1 − t_P)·T                   (8)
Les vitesses sont relatives à l'eau (ctx["nu_r"], § 5.2). Une hélice hors de l'axe (y_P ≠ 0, lignes d'arbres
multiples, § 5.4) donne en plus N_P = −y_P·X_P (moment de la poussée en O) ; nul pour le KVLCC2 (y_P = 0). Pour deux
hélices symétriques (y_P = ±y, indice 1 à tribord, 2 à bâbord), la somme redonne N_P = (1 − t_P)·(T_2 − T_1)·y_P,
éq. (11) d'Okuda et al. (2021) ci-dessous.

Lignes d'arbres multiples (0.5.0, navire bi-hélice) : chaque [[helices]] de navire.toml est une hélice
indépendante, avec ses propres K_T, t_P, sillage, position et régime (ctx["n_P"][i], module machine). Clés propres
au modèle de sillage, au choix de chaque [[helices]] :

- `sillage = "mmg_standard"` (défaut ; KVLCC2) : éq. (16) ci-dessus, clés w_P0, C_1, C_2_beta_P_positif,
  C_2_beta_P_negatif.
- `sillage = "gaussien"` (ferry bi-hélice d'Hiroshima, jeu de coefficients B) : Okuda R., Yasukawa H., Sano M.,
  Hirata N., Furukawa Y., Matsuda A. (2021). Shallow Water Maneuvering Simulation of a Twin-Screw Ship by the
  MMG-Based Equivalent Single Rudder Model. Conf. Proc. JASNAOE 32:479–484, doi:10.14856/conf.32.0_479, éq. (15) :
      w_P = w_Pmin + (w_Pmax − w_Pmin)·exp{C_0·(β_P − β_Pmax)²}
  clés w_P_max, beta_P_max (rad, signé : l'angle β_P où le sillage de CETTE hélice est maximal), C_0 (< 0),
  w_P_min (facultative, 0 par défaut). L'éq. (15) de 2021 n'a pas de w_Pmin (jeu B) ; la forme avec w_Pmin est
  celle d'Okuda et al. (2019, Conf. Proc. JASNAOE 29:477–482, doi:10.14856/conf.29.0_477, éq. 15, jeu A). L'article
  de 2021 imprime la même expression (β_P − β_Pmax)² pour les deux bords : celle de l'hélice tribord (indice 1) ; le
  bord bâbord est déclaré dans navire.toml avec β_Pmax de signe opposé (complété par symétrie, ESTIME, voir le
  navire.toml du ferry). À U = 0 avec r ≠ 0, |β_P| → ∞ et w_P → w_Pmin, limite prise sans division par zéro.

Vitesse axiale locale (clé `vitesse_axiale_locale = true`, défaut false) : Okuda et al. (2021), éq. (14),
J_Pi = (u − y_Pi·r)·(1 − w_Pi)/(n_P·D_P) : la vitesse d'avance de chaque hélice tient compte du lacet (l'hélice
extérieure avance plus vite en giration). u_P = (u − y_P·r)·(1 − w_P) est alors la vitesse publiée et lue par le
safran. Sans la clé (KVLCC2, y_P = 0 de toute façon), u_P = u·(1 − w_P) comme dans l'article de 2015.

Nom (clé `nom`, chaîne de lettres minuscules et « _ ») : obligatoire sur toutes les hélices dès qu'il y en a plus
d'une, unique ; il donne l'ordre regime_<nom> (module machine). Le KVLCC2 n'en a pas.

Domaine : premier quadrant seulement (n_P > 0, marche avant ; u_P ≥ 0, hélice avançant).
La poussée est écrite sous la forme développée T = ρ·D_P²·[k_0·(n_P·D_P)² + k_1·(n_P·D_P)·u_P + k_2·u_P²],
identique à (9)–(11) pour n_P > 0 et définie aussi en n_P = 0 (pas de division par n_P).
Hors domaine (en attendant les 4 quadrants de J4), la même loi est évaluée sur n_P⁺ = max(n_P, 0) et
u_P⁺ = max(u_P, 0) : effort continu en (n_P, u), borné, jamais NaN, mais NON REPRÉSENTATIF de la physique
(en n_P ≤ 0 à l'avant, il reste la traînée −ρ·|k_2|·D_P²·u_P² extrapolée du polynôme ; en marche arrière
du navire, la poussée au point fixe). Le drapeau ctx["helices"][i]["hors_domaine"] le signale.

Publie ctx["helices"] : une entrée par hélice (indexée comme [[helices]]) avec n_P, J_P, K_T, w_P, T, u_P,
X_P, beta_P, hors_domaine. Lorsque n_P⁺ = 0, J_P et K_T n'ont pas de valeur finie : J_P = +∞ et K_T est sa
limite (signe de k_2 × ∞) si u_P⁺ > 0, sinon J_P = 0 et K_T = k_0. Le safran ne s'en sert donc pas
directement : il utilise T, identiquement égal à ρ·n_P²·D_P⁴·K_T.

Hélices à pas variable (`type = "CPP"`, § 5.4) — classe HelicesCPP ;
toutes les hélices d'un navire sont du même type. La ligne d'arbres tourne à régime constant (module machine,
`regime_constant_pas_variable`) et le pas est commandé. Clés propres : D_P, Z, AE_A0 (A_E/A_0), P_D_max (pas maximal
en avant, rapport pas/diamètre), regime_tr_min (régime constant de la ligne embrayée), vitesse_pas_P_D_s (vitesse de
variation du pas, P/D par seconde) et zone_lineaire_pas (facultative), lues par le module machine ; eta_R
(facultative, rendement relatif d'adaptation, 1 par défaut) ; sillage, succion et position comme une hélice FPP (pas de
k_0, k_1, k_2). Le pas réel (fraction de P_D_max) est l'actionneur « pas_<nom> » du module machine, publié dans
ctx["pas"] ; la ligne débrayée en drapeau (ctx["drapeaux"]) ne tourne pas (ctx["n_P"] = 0).

    T = ρ·n²·D⁴·K_T(J, P/D) ;  Q = ρ·n²·D⁵·K_Q(J, P/D)/η_R ;  puissance = 2π·n·Q ;  X_P = (1 − t_P)·T
    J = u_P⁺/(n·D),  u_P comme pour une hélice FPP (sillage, vitesse axiale locale)

K_T et K_Q (CourbesCPP) :
- P/D de 0,6 à P_D_max (≤ 1,4) : série B de Wageningen (`wageningen_b`, Oosterveld & van Oossanen 1975), en eau
  libre ; une hélice à pas variable réglée hors de son pas de projet n'est pas exactement une hélice de la série au
  même pas (Smogeli 2006, remarque 2.3) : ESTIME, faute de série à pas variable ouverte (fiche § 4.2).
- Petits pas, de 0 à 0,6 (ESTIME, méthode) : interpolation linéaire en P/D entre la série B à P/D = 0,6 et la courbe
  à pas nul, définie par
      K_T(J, 0) = K_T,B(J, 0,6) − K_T,B(0, 0,6)
      K_Q(J, 0) = K_Q0
  soit K_T(J, P/D) = K_T,B(J, 0,6) − (1 − P/D/0,6)·K_T,B(0, 0,6) et K_Q(J, P/D) = K_Q0 + P/D/0,6·(K_Q,B(J, 0,6) − K_Q0).
  Au point fixe (J = 0), le pas nul ne donne aucune poussée (c'est la définition du « pas nul » du transmetteur :
  Stop = poussée nulle) et seule la traînée des pales, tangentielle, demande un couple K_Q0 ; K_Q0 = 10 % de
  K_Q,B(0, 1,2), hypothèse de Smogeli (2006, § 8.1.2) pour une B4-70 (« a propeller power consumption of 10 % of the
  value at about P/D = 1.2 »). En route (J > 0), la poussée à pas nul garde la pente en J de la série à P/D = 0,6 :
  la pale à incidence négative freine (K_T < 0). Le couple à pas nul reste K_Q0, positif, quel que soit J : essais
  d'hélices à pas variable hors projet de Hawdon, Carlton & Leathard (1976, fig. 4 et 12, maquette n° 120, 4 pales,
  A_E/A_0 = 0,665) : aux deux calages qui encadrent le pas nul (projet −20° et −30,87°, P/D ≈ +0,22 et −0,19 en
  0,7R), lus sur les figures à ±0,002 près : K_Q ≈ 0,008 à J = 0, puis −0,005 et +0,020 à J = 0,8, soit ≈ 0,008
  interpolé au pas nul ; la traînée y fait l'essentiel de la force tangentielle (p. 165) ; leur poussée à J = 0,8
  (≈ −0,2 et −0,5) encadre K_T(0,8, 0) ≈ −0,3 ci-dessus. K_T croît avec le pas à J fixé ; K_Q, linéaire en pas de 0 à 0,6, décroît avec le pas en route quand
  K_Q,B(J, 0,6) < K_Q0 (au-delà de J ≈ 0,5 pour l'hélice du ferry E-Flexer) ; tous deux sont continus en P/D = 0,6.
  Écart connu : aux pas intermédiaires, Hawdon mesure un couple de turbine (K_Q ≈ −0,005 à J = 0,8 au calage
  projet −20°) que l'interpolation linéaire ne rend pas (K_Q > 0). Une courbe à pas nul « traînée seulement » à
  J > 0 pour la poussée (sans la portance négative)
  donnerait une poussée qui DIMINUE quand le pas augmente de 0 à 0,6 en route (la série B est déjà en poussée
  négative à P/D = 0,6 au-delà de J = 0,66) : rejetée.
- J : premier quadrant ; J borné à J_MAX_SERIE (1,00 : K_T et K_Q de la série croissent avec le pas jusqu'à
  J = 1,05 pour l'hélice du ferry E-Flexer, contrôle de wageningen_b), drapeau hors_domaine au-delà (J = 1 : 29 nœuds
  pour cette hélice à son régime constant) ; u_P < 0 (navire culant) : u_P⁺ = 0, drapeau hors_domaine. Pas inversé,
  quatre quadrants : J4.
- Hélice en drapeau (ligne débrayée) : K_T = K_Q = 0, n = 0, traînée négligée (fiche § 4.2, ESTIME : cela
  avantage un peu la vitesse sur une seule ligne). De même quand n³ ne dépasse pas 0 : le régime d'un arbre débrayé
  (machine dynamique, ṅ = −n/τ) décroît sans jamais s'annuler, et le limiteur de charge divise par n³.

Limiteur de charge (`machine.pas_limite_charge`, ESTIME, méthode) : le pas effectif est réduit pour que la
puissance absorbée 2π·n·Q ne dépasse pas la puissance maximale de la ligne (ctx["puissance_max"], [machine]
puissance_max_kW). Au coefficient d'avance J du moment, {pas : K_Q ≤ K_Q,max} est un intervalle [0, pas_limite]
dès que le pas nul ne surcharge pas (K_Q linéaire en pas sous 0,6, croissant au-dessus) : le plus grand pas admissible
`pas_limite` (fraction) est la racine de K_Q(J, pas) = K_Q,max, avec K_Q,max = P_max·η_R/(2π·ρ·n³·D⁵), cherchée
par dichotomie sur [0, max(pas réel, pas ordonné)] seulement quand ce pas surcharge la machine ; à grand J, où le
pas nul surcharge aussi, plus grand pas admis sous ce pas, ou pas de moindre couple si aucun ne l'est (docstring de
`pas_limite_charge`). Pas effectif =
min(pas réel, pas_limite) : la puissance n'excède jamais P_max ; le module machine ramène aussi le pas réel vers
min(ordre, pas_limite) (servomoteur de pas), de sorte que pas réel et pas effectif ne diffèrent que le temps de ce
retour. Publié : limite_charge = vrai quand le pas effectif ou l'ordre sont rognés.

Publie ctx["helices"] pour un navire CPP : n_P, J_P, K_T, K_Q, w_P, T, Q (N·m, sur l'arbre : K_Q/η_R),
puissance (W), u_P, X_P, beta_P, P_D (pas effectif, rapport pas/diamètre), pas (pas effectif, fraction de
P_D_max), pas_limite (fraction), limite_charge, drapeau, hors_domaine.

QUATRE QUADRANTS (J4, note `docs/recherches/j4_arriere_basse_vitesse.md` § 2) — hélices à pas fixe
-------------------------------------------------------------------------------------------------
Sous-table facultative `[helices.quatre_quadrants]` de chaque [[helices]] FPP (sans elle : comportement de J1
ci-dessus, inchangé). Clés :
    serie_P_D          rapport de pas de la série B4-70 de forme (0,8 à 1,0 ; `quatre_quadrants.SerieB4_70`)
    J_lim              fin du domaine du polynôme K_T du navire au 1er quadrant
    ancres_beta_deg, ancres_s_T   ancres de la poussée (de −180 à 180°, hors de [0, β_lim]) ; s(0) et s(β_lim)
                       sont calculés par continuité avec le polynôme (`quatre_quadrants.construire_courbe`)
    K_Q                facultatif, [q_0, q_1, q_2] : K_Q(J) du navire au 1er quadrant (couple, pour la machine)
    ancres_s_Q         facultatif (avec K_Q : hors de [0, β_lim]) ; sans K_Q ni ancres_s_Q, le couple prend les
                       mêmes facteurs que la poussée (ESTIME)
    succion            "kitagawa_2024" (une hélice, KVLCC2) ou "takashina" (forme simple, ferries)
    P_D                rapport de pas de l'hélice réelle (J_P de Kitagawa = u/(n·P), P en mètres)
    main               "droite" ou "gauche" (vue de l'arrière, en marche avant)
    Y_etoile_arriere, N_etoile_arriere   efforts déséquilibrés en marche arrière d'une hélice À DROITE ; signes
                       opposés pour une hélice à gauche
Calcul :
- Domaine du polynôme (n > 0 et 0 ≤ u_P ≤ J_lim·n·D) : MÊMES OPÉRATIONS QU'EN J1 (T développé ci-dessus), plus le
  couple Q = ρ·D³·[q_0·(nD)² + q_1·(nD)·u_P + q_2·u_P²] (publié, sans effet sur les efforts) : banc J1 au bit près.
- Ailleurs : T = C_T(β)·½ρ·V²·(π/4)·D², Q = C_Q(β)·½ρ·V²·(π/4)·D³, β = atan2(u_P, 0,7π·n·D) (Smogeli 2006) ;
  défini en n = 0 (hélice bloquée) et continu aux bords du domaine.
- Sillage et succion hors du 1er quadrant (note § 2.5) :
  - u_ax < 0 et n ≥ 0 (4e quadrant) : 1 − w_P = 1 (Takashina et al. 2024, LU) ;
  - n < 0, succion « kitagawa_2024 » (KVLCC2 ; Kitagawa & Tsukada 2024, tableaux 3 à 5, LU, KVLCC1) :
    J_K = u_ax/(n·P) borné à [−5 ; 1] ; 1 − t_P = 0,8461 (J_K ≤ −1), 1,749 + 0,9035·J_K (jusqu'à −0,4599),
    0,9322 − 0,8740·J_K (au-delà) ; 1 − w_P = 0,7730 + 0,05381·J_K (u_ax ≥ 0), 0,771 (u_ax < 0, navire E) ;
    passage du modèle de marche avant à celui-ci linéaire en |β_g| de 90 à 100° (β_g = atan2(u_ax, 0,7π·n·D),
    ESTIME, note § 2.5 : évite le saut de l'effort de l'hélice bloquée) ;
  - succion « takashina » (ferries, ESTIME) : 1 − t_P constant, sillage de marche avant si u_ax ≥ 0.
  u_ax : vitesse axiale avant sillage, u (ou u − y_P·r avec vitesse_axiale_locale).
- Efforts déséquilibrés hélice en arrière (n < 0, note § 2.6, forme de Kitagawa & Tsukada 2024) :
  Y_P = ρ·n²·D⁴·Y*, N_P = ρ·n²·D⁴·Lpp·N*, signe de la main (nuls en n = 0 : continus).
Publie en plus dans ctx["helices"][i] : K_Q, Q (N·m, couple absorbé, > 0 s'oppose à n > 0), puissance (W, 2π·n·Q,
absorbée par l'hélice ; jauge de charge du conning, sans effet sur les efforts), beta_4q (rad, β), quadrant (1 à 4) ;
en n = 0 avec u_P ≠ 0, J_P = +∞ et K_T = K_Q = 0 (sans valeur : T et Q font foi) ; un_moins_t_P, Y_P, N_P ;
hors_domaine = hors du domaine du polynôme (information).

QUATRE QUADRANTS — hélices à pas variable (note § 2.8, ESTIME)
------------------------------------------------------------
Clés facultatives de [[helices]] CPP : pas_arriere_max (p_AR, fraction de P_D_max, < 0 ; sans elle, pas ≥ 0 comme en
0.6.0), rapport_pas_effectif (0,93), alpha_T_arriere (0,74), alpha_Q_arriere (0,92), main, Y_etoile_arriere,
N_etoile_arriere (comme ci-dessus), fraction_puissance_arriere (charge maximale en arrière, 0,70).
- Pas avant, navire avançant (p ≥ 0, J ≥ 0) : série B de la 0.6.0, INCHANGÉE.
- Pas avant, navire culant (J < 0) : 4e quadrant de la B4-70 (P/D borné à [0,8 ; 1,0]) mis à l'échelle pour
  coïncider en J = 0 avec la série B au même pas ; sous P/D 0,6, interpolation linéaire en P/D avec la courbe à pas
  nul prolongée par symétrie (K_T impair, K_Q pair en J).
- Pas inversé (p_AR ≤ p < 0) : K(J, p) = K(J, 0) + (p/p_AR)·[K_AR(J) − K(J, 0)],
  K_T,AR(J) = −α_T·K_T(−J, P_eff/D), K_Q,AR(J) = α_Q·K_Q(−J, P_eff/D), P_eff/D = 0,93·|p_AR|·P_D_max.
- Loi du pas inversé, clé facultative loi_pas_arriere (0.13.1) : « lineaire » (défaut, ci-dessus, J4) ou « symetrie »
  (E-Flexer, note `docs/recherches/eflexer_pas_symetrique.md`) : le principe de symétrie de la note J4 § 2.8 (1) est
  appliqué à CHAQUE pas inversé, pas seulement au pas arrière maximal :
      K_T(J, p) = K_T(J, 0) + α_T·[−K_T,av(−J, r·|p|·P_D_max) − K_T(J, 0)]
      K_Q(J, p) = K_Q(J, 0) + α_Q·[K_Q,av(−J, r·|p|·P_D_max) − K_Q(J, 0)]          (p_AR ≤ p < 0)
  K_av : courbes du pas avant (série B, 4e quadrant de la B4-70 en J < 0, linéaires sous P/D 0,6) ; r :
  rapport_pas_effectif. Continue en p = 0 ; avec α_T = α_Q = r = 1, K(J, −p) = (−K_T,av(−J, p), K_Q,av(−J, p))
  exactement. Corrige le défaut de la loi linéaire quand |p_AR| est grand : la corde de 0 à p_AR surestime le couple
  aux pas intermédiaires (K_Q convexe en pas). Limiteur de charge en arrière : dichotomie (comme en avant).
- Effort latéral en pas inversé : ρ·n²·D⁴·Y*·(p/p_AR)² (et N), signe de la main (forme de Koike et al. 2024).
- Sillage : 1 − w_P = 1 quand la vitesse axiale est négative (Takashina) ; succion constante.
- Limiteur de charge en arrière : K_Q est linéaire en p sur [p_AR, 0] : le pas le plus arrière admissible
  (pas_limite_arriere) est la racine exacte de K_Q(J, p) = K_Q,max(arrière), K_Q,max(arrière) calculé sur
  fraction_puissance_arriere × la puissance admise.
- Pas consigne : ctx["pas_consigne"][i] s'il existe (machine dynamique : combinateur), sinon l'ordre « pas_<nom> »
  (0.6.0). Publie en plus pas_limite_arriere, Y_P, N_P.

Petits fonds (J5, 0.10.0) : quand le module petits_fonds publie ses facteurs (ctx["petits_fonds"]["facteurs"], poids
> 0), le sillage w_P de chaque hélice (après la correction de giration ou le modèle gaussien) est multiplié par le
facteur « sillage » et 1 − t_P (marche avant comme quatre quadrants) par le facteur « succion » (Amin & Hasegawa 2010 ;
`pytheas.serveur.physique.petits_fonds`). Sans facteur (eau profonde), le calcul est celui de la 0.9.0, au bit près.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase
from pytheas.serveur.physique import quatre_quadrants as qq
from pytheas.serveur.physique import wageningen_b
from pytheas.serveur.physique.machine import ordre_pas, pas_limite_charge

TYPES_PRIS_EN_CHARGE = ("FPP",)
TYPE_CPP = "CPP"
# Petits pas (ESTIME, voir l'en-tête) : couple à pas nul au point fixe, fraction du couple au point fixe à P/D = 1,2
# (Smogeli 2006, § 8.1.2).
FRACTION_COUPLE_PAS_NUL = 0.10
P_D_REFERENCE_COUPLE_PAS_NUL = 1.2
# Borne du coefficient d'avance pour la série B (voir l'en-tête).
J_MAX_SERIE = 1.00
SILLAGE_MMG = "mmg_standard"
SILLAGE_GAUSSIEN = "gaussien"
SILLAGES = (SILLAGE_MMG, SILLAGE_GAUSSIEN)
CLES_SILLAGE = {
    SILLAGE_MMG: ("w_P0", "C_1", "C_2_beta_P_positif", "C_2_beta_P_negatif"),
    SILLAGE_GAUSSIEN: ("w_P_max", "beta_P_max", "C_0"),
}
# Nom d'une ligne d'arbres (ou d'un safran) : il entre dans le nom des ordres regime_<nom>, pas_<nom>, barre_<nom>…
# (chiffres admis hors de la tête, comme pytheas.commun.bibliotheque).
MOTIF_NOM = re.compile(r"[a-z_][a-z0-9_]*")

# --- Quatre quadrants (J4) ---------------------------------------------------------------------------------------
SUCCION_KITAGAWA = "kitagawa_2024"
SUCCION_TAKASHINA = "takashina"
SUCCIONS = (SUCCION_KITAGAWA, SUCCION_TAKASHINA)
MAINS = {"droite": 1.0, "gauche": -1.0}
# Kitagawa Y., Tsukada Y. (2024), Conf. Proc. JASNAOE 38:413-420, tableaux 3 à 5 (KVLCC1, hélice en arrière, n < 0),
# LU (note J4 § 1.1 n° 3 et § 2.5) : succion et sillage en fonction de J_K = u/(n·P), domaine [−5 ; 1].
KITAGAWA_J_MIN, KITAGAWA_J_MAX = -5.0, 1.0
KITAGAWA_1_MOINS_T_BAS = 0.8461                      # J_K ≤ −1
KITAGAWA_1_MOINS_T_MILIEU = (1.749, 0.9035)          # −1 < J_K ≤ −0,4599 : a + b·J_K
KITAGAWA_SEUIL_HAUT = -0.4599
KITAGAWA_1_MOINS_T_HAUT = (0.9322, -0.8740)          # J_K > −0,4599
KITAGAWA_1_MOINS_W_AVANCANT = (0.7730, 0.05381)      # u ≥ 0 : a + b·J_K
KITAGAWA_1_MOINS_W_CULANT = 0.771                    # u < 0 (navire E, seule mesure)
# ESTIME (note J4 § 2.5 et § 2.7) : transition linéaire en |β_g| de 90 à 100° entre les modèles de marche avant et
# de marche arrière de l'hélice (succion, sillage, vitesse d'entrée du safran).
LARGEUR_TRANSITION_ARRIERE = math.radians(10.0)
# Pas variable inversé (note J4 § 2.8, ESTIME) : valeurs par défaut des clés facultatives.
RAPPORT_PAS_EFFECTIF = 0.93       # Yabuki 1999 : −0,661 contre −0,715 à −18° (DÉDUIT)
ALPHA_T_ARRIERE = 0.74            # B4-70 P/D 0,8 : point fixe arrière / avant (poussée)
ALPHA_Q_ARRIERE = 0.92            # idem (couple)
FRACTION_PUISSANCE_ARRIERE = 0.70  # charge maximale en arrière (MAN 48/60CR, fig. 16, ESTIME)
# Loi du pas inversé (clé loi_pas_arriere, 0.13.1) : « lineaire » (J4, défaut) ou « symetrie » (voir l'en-tête).
LOI_ARRIERE_LINEAIRE = "lineaire"
LOI_ARRIERE_SYMETRIE = "symetrie"
LOIS_ARRIERE = (LOI_ARRIERE_LINEAIRE, LOI_ARRIERE_SYMETRIE)


def poids_transition_arriere(u_ax: float, nD: float) -> float:
    """λ dans [0, 1] : 0 en marche avant de l'hélice (|β_g| ≤ 90°), 1 au-delà de 100° (ESTIME, voir l'en-tête)."""
    beta_g = math.atan2(u_ax, qq.FACTEUR_07PI * nD)
    return min(max((abs(beta_g) - 0.5 * math.pi) / LARGEUR_TRANSITION_ARRIERE, 0.0), 1.0)


def kitagawa_succion_sillage(u_ax: float, n: float, pas_m: float) -> tuple[float, float]:
    """(1 − t_P, 1 − w_P) de Kitagawa & Tsukada (2024) pour une hélice en arrière (voir les constantes)."""
    if n != 0.0:
        J = min(max(u_ax / (n * pas_m), KITAGAWA_J_MIN), KITAGAWA_J_MAX)
    else:   # limite n → 0⁻ (u/(n·P) → ∓∞)
        J = KITAGAWA_J_MIN if u_ax > 0.0 else (KITAGAWA_J_MAX if u_ax < 0.0 else 0.0)
    if J <= -1.0:
        un_moins_t = KITAGAWA_1_MOINS_T_BAS
    elif J <= KITAGAWA_SEUIL_HAUT:
        un_moins_t = KITAGAWA_1_MOINS_T_MILIEU[0] + KITAGAWA_1_MOINS_T_MILIEU[1] * J
    else:
        un_moins_t = KITAGAWA_1_MOINS_T_HAUT[0] + KITAGAWA_1_MOINS_T_HAUT[1] * J
    if u_ax >= 0.0:
        un_moins_w = KITAGAWA_1_MOINS_W_AVANCANT[0] + KITAGAWA_1_MOINS_W_AVANCANT[1] * J
    else:
        un_moins_w = KITAGAWA_1_MOINS_W_CULANT
    return un_moins_t, un_moins_w


def lire_main(section: dict, lieu: str) -> float:
    """+1 pour une hélice à droite (défaut), −1 à gauche (clé « main »)."""
    main = section.get("main", "droite")
    if main not in MAINS:
        raise ValueError(f"{lieu} main = {main!r} : « droite » ou « gauche » attendu")
    return MAINS[main]


@dataclass(frozen=True)
class QuatreQuadrantsFPP:
    """Données [helices.quatre_quadrants] d'une hélice à pas fixe (voir l'en-tête)."""

    courbe_T: qq.CourbeAncree
    courbe_Q: qq.CourbeAncree
    J_lim: float
    K_Q: tuple[float, float, float] | None
    succion: str
    pas_m: float              # pas de l'hélice (m) : P/D·D
    main: float               # +1 à droite, −1 à gauche
    Y_etoile: float           # pour une hélice à droite
    N_etoile: float

    @classmethod
    def depuis_toml(cls, section: dict, k: tuple[float, float, float], D_P: float) -> QuatreQuadrantsFPP:
        lieu = "[helices.quatre_quadrants]"
        exigees = ("serie_P_D", "J_lim", "ancres_beta_deg", "ancres_s_T", "succion", "P_D",
                   "Y_etoile_arriere", "N_etoile_arriere")
        manquantes = [cle for cle in exigees if cle not in section]
        if manquantes:
            raise ValueError(f"{lieu} : il manque {manquantes}")
        inconnues = sorted(set(section) - set(exigees) - {"K_Q", "ancres_s_Q", "main"})
        if inconnues:
            raise ValueError(f"{lieu} : clé(s) inconnue(s) {inconnues}")
        succion = section["succion"]
        if succion not in SUCCIONS:
            raise ValueError(f"{lieu} succion = {succion!r} : {SUCCIONS} attendu")
        J_lim, P_D = float(section["J_lim"]), float(section["P_D"])
        if not (J_lim > 0.0 and P_D > 0.0):
            raise ValueError(f"{lieu} : J_lim et P_D > 0 attendus")
        serie = qq.SerieB4_70(float(section["serie_P_D"]))
        ancres_deg = [float(b) for b in section["ancres_beta_deg"]]
        courbe_T = qq.construire_courbe(serie, False, k, J_lim, ancres_deg, [float(x) for x in section["ancres_s_T"]])
        K_Q = None
        if "K_Q" in section:
            K_Q = tuple(float(c) for c in section["K_Q"])
            if len(K_Q) != 3:
                raise ValueError(f"{lieu} K_Q : trois coefficients [q_0, q_1, q_2] attendus")
            if "ancres_s_Q" not in section:
                raise ValueError(f"{lieu} : K_Q donné sans ancres_s_Q")
            courbe_Q = qq.construire_courbe(serie, True, K_Q, J_lim, ancres_deg,
                                            [float(x) for x in section["ancres_s_Q"]])
        elif "ancres_s_Q" in section:
            raise ValueError(f"{lieu} : ancres_s_Q sans K_Q (sans K_Q, le couple prend les facteurs de la poussée)")
        else:
            # ESTIME : couple ancré par les mêmes facteurs que la poussée (ancres calculées comprises).
            courbe_Q = qq.CourbeAncree(serie, True, None, courbe_T.beta_lim, 0.0, 0.0, courbe_T.ancres)
        return cls(courbe_T=courbe_T, courbe_Q=courbe_Q, J_lim=J_lim, K_Q=K_Q, succion=succion, pas_m=P_D * D_P,
                   main=lire_main(section, lieu), Y_etoile=float(section["Y_etoile_arriere"]),
                   N_etoile=float(section["N_etoile_arriere"]))


@dataclass(frozen=True)
class ParametresHelice:
    """Paramètres d'une hélice FPP, en SI (positions en m dans le repère O)."""

    D_P: float          # diamètre (m)
    x_P: float          # position longitudinale (m) = x′_P·Lpp
    x_P_prime: float    # position longitudinale sans dimension (β_P, éq. 15)
    y_P: float          # position transversale (m), > 0 à tribord
    t_P: float          # coefficient de succion
    w_P0: float         # sillage effectif en route droite (modèle gaussien : w_P(β_P = 0), pour information)
    k_0: float          # K_T(J) = k_0 + k_1·J + k_2·J²
    k_1: float
    k_2: float
    C_1: float = math.nan          # correction de sillage en giration (éq. 16, modèle MMG standard)
    C_2_positif: float = math.nan  # C_2 pour β_P > 0
    C_2_negatif: float = math.nan  # C_2 pour β_P < 0
    nom: str | None = None         # ligne d'arbres (ordre regime_<nom>), None pour une hélice sans nom
    sillage: str = SILLAGE_MMG
    w_P_max: float = math.nan      # modèle gaussien (Okuda et al. 2021, éq. 15)
    w_P_min: float = 0.0
    beta_P_max: float = math.nan   # rad, signé
    C_0: float = math.nan
    vitesse_axiale_locale: bool = False   # u_P = (u − y_P·r)·(1 − w_P) (Okuda et al. 2021, éq. 14)
    quatre_q: QuatreQuadrantsFPP | None = None   # J4 : [helices.quatre_quadrants] ; None : J1

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresHelice:
        type_helice = section.get("type")
        if type_helice not in TYPES_PRIS_EN_CHARGE:
            raise ValueError(f"[[helices]] type « {type_helice} » non pris en charge en J1 "
                             f"(attendu : {TYPES_PRIS_EN_CHARGE})")
        k = (float(section["k_0"]), float(section["k_1"]), float(section["k_2"]))
        quatre_q = None
        if "quatre_quadrants" in section:
            quatre_q = QuatreQuadrantsFPP.depuis_toml(section["quatre_quadrants"], k, float(section["D_P"]))
        return cls(k_0=k[0], k_1=k[1], k_2=k[2], quatre_q=quatre_q, **_geometrie_et_sillage(section, Lpp))

    def K_T(self, J_P: float) -> float:
        """K_T(J_P) = k_0 + k_1·J_P + k_2·J_P² (éq. 10)."""
        return self.k_0 + (self.k_1 + self.k_2 * J_P) * J_P


def _geometrie_et_sillage(section: dict, Lpp: float) -> dict:
    """Clés communes aux hélices FPP et CPP : nom, diamètre, position, succion, modèle de sillage (champs de
    ParametresHelice hors k_0, k_1, k_2), sous forme d'arguments nommés."""
    nom = section.get("nom")
    if nom is not None and not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
        raise ValueError(f"[[helices]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                         "attendus (pas de chiffre en tête)")
    sillage = section.get("sillage", SILLAGE_MMG)
    if sillage not in SILLAGES:
        raise ValueError(f"[[helices]] sillage = « {sillage} » inconnu (attendu : {SILLAGES})")
    interdites = (CLES_SILLAGE[SILLAGE_GAUSSIEN] + ("w_P_min",) if sillage == SILLAGE_MMG
                  else CLES_SILLAGE[SILLAGE_MMG])
    melangees = [cle for cle in interdites if cle in section]
    if melangees:
        raise ValueError(f"[[helices]] sillage « {sillage} » : clés d'un autre modèle de sillage {melangees}")
    manquantes = [cle for cle in CLES_SILLAGE[sillage] if cle not in section]
    if manquantes:
        raise ValueError(f"[[helices]] sillage « {sillage} » : il manque {manquantes}")
    locale = section.get("vitesse_axiale_locale", False)
    if not isinstance(locale, bool):
        raise ValueError(f"[[helices]] vitesse_axiale_locale = {locale!r} : true ou false attendu")
    communs = dict(
        D_P=float(section["D_P"]),
        x_P=float(section["x_P_prime"]) * Lpp,
        x_P_prime=float(section["x_P_prime"]),
        y_P=float(section["y_P"]),
        t_P=float(section["t_P"]),
        nom=nom,
        sillage=sillage,
        vitesse_axiale_locale=locale,
    )
    if sillage == SILLAGE_MMG:
        return dict(
            w_P0=float(section["w_P0"]),
            C_1=float(section["C_1"]),
            C_2_positif=float(section["C_2_beta_P_positif"]),
            C_2_negatif=float(section["C_2_beta_P_negatif"]),
            **communs,
        )
    w_P_max, w_P_min = float(section["w_P_max"]), float(section.get("w_P_min", 0.0))
    beta_P_max, C_0 = float(section["beta_P_max"]), float(section["C_0"])
    if not (0.0 <= w_P_min <= w_P_max < 1.0):
        raise ValueError(f"[[helices]] sillage gaussien : 0 ≤ w_P_min ≤ w_P_max < 1 attendu "
                         f"(lus {w_P_min}, {w_P_max})")
    if not (C_0 < 0.0 and math.isfinite(beta_P_max)):
        raise ValueError(f"[[helices]] sillage gaussien : C_0 < 0 et beta_P_max fini attendus (lus {C_0}, "
                         f"{beta_P_max})")
    return dict(
        w_P0=w_P_min + (w_P_max - w_P_min) * math.exp(C_0 * beta_P_max * beta_P_max),
        w_P_max=w_P_max, w_P_min=w_P_min, beta_P_max=beta_P_max, C_0=C_0,
        **communs,
    )


def angle_derive(u: float, v_m: float) -> float:
    """β = tan⁻¹(−v_m/u) (article, § 2.1), étendu par atan2 sur u⁺ = max(u, 0) : borné à ±π/2, nul à l'arrêt."""
    return math.atan2(-v_m, max(u, 0.0))


def angle_helice(p: ParametresHelice, beta: float, U: float, r: float, Lpp: float) -> float:
    """β_P = β − x′_P·r′ (éq. 15), r′ = r·Lpp/U ; ±∞ à U = 0 avec r ≠ 0 (giration sur place), 0 à l'arrêt."""
    numerateur = beta * U - p.x_P_prime * r * Lpp      # β_P·U
    if U > 0.0:
        return numerateur / U
    return math.copysign(math.inf, numerateur) if numerateur != 0.0 else 0.0


def rapport_sillage(p: ParametresHelice, beta: float, U: float, r: float, Lpp: float) -> tuple[float, float]:
    """(1 − w_P)/(1 − w_P0) (éq. 16) et β_P = β − x′_P·r′ (éq. 15), avec r′ = r·Lpp/U.

    À U = 0 avec r ≠ 0, |β_P| → ∞ et le rapport tend vers C_2 (éq. 17) : limite prise sans division par zéro.
    """
    beta_P = angle_helice(p, beta, U, r, Lpp)
    C_2 = p.C_2_positif if beta_P > 0.0 else p.C_2_negatif
    return 1.0 + (1.0 - math.exp(-p.C_1 * abs(beta_P))) * (C_2 - 1.0), beta_P


def sillage_gaussien(p: ParametresHelice, beta_P: float) -> float:
    """w_P = w_Pmin + (w_Pmax − w_Pmin)·exp{C_0·(β_P − β_Pmax)²} (Okuda et al. 2021, éq. 15 ; 2019, éq. 15)."""
    ecart = beta_P - p.beta_P_max
    return p.w_P_min + (p.w_P_max - p.w_P_min) * math.exp(p.C_0 * ecart * ecart)


def facteurs_petits_fonds(ctx: Contexte) -> tuple[float | None, float | None]:
    """(facteur du sillage w_P, facteur de 1 − t_P) publiés par le module petits_fonds (J5) ; (None, None) en eau
    profonde ou sans correction (poids nul) : calcul de la 0.9.0, au bit près."""
    petits_fonds = ctx.get("petits_fonds")
    if petits_fonds is None or "facteurs" not in petits_fonds:
        return None, None
    facteurs = petits_fonds["facteurs"]
    return facteurs["sillage"], facteurs["succion"]


class HelicesFPP(ModuleBase):
    """Hélices FPP du MMG ; lit ctx["n_P"] (machine), publie ctx["helices"]."""

    nom = "helices"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, helices: tuple[ParametresHelice, ...], Lpp: float) -> None:
        noms = [p.nom for p in helices]
        if len(helices) > 1 and any(nom is None for nom in noms):
            raise ValueError("[[helices]] : chaque ligne d'arbres doit avoir un nom dès qu'il y en a plus d'une")
        if any(nom is not None for nom in noms) and len(set(noms)) != len(noms):
            raise ValueError(f"[[helices]] : noms en double {noms}")
        self.helices = helices
        self.Lpp = Lpp

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if "n_P" not in ctx:
            raise KeyError("ctx['n_P'] absent : le module machine doit précéder les hélices (registre)")
        regimes = ctx["n_P"]
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        f_w, c_t = facteurs_petits_fonds(ctx)
        publication = []
        X = N = 0.0
        Y = 0.0
        for p, n_P in zip(self.helices, regimes):
            if p.sillage == SILLAGE_MMG:
                rapport, beta_P = rapport_sillage(p, beta, U, r, self.Lpp)
                w_P = 1.0 - (1.0 - p.w_P0) * rapport
            else:
                beta_P = angle_helice(p, beta, U, r, self.Lpp)
                w_P = sillage_gaussien(p, beta_P)
            if f_w is not None:                          # J5 : sillage en petits fonds
                w_P = w_P * f_w
            if p.quatre_q is not None:
                entree = helice_quatre_quadrants(p, rho, n_P, u, r, w_P, beta_P, self.Lpp, c_t)
                X += entree["X_P"]
                Y += entree["Y_P"]
                N += entree.pop("N_total")
                publication.append(entree)
                continue
            if p.vitesse_axiale_locale:
                u_P = (u - p.y_P * r) * (1.0 - w_P)                       # Okuda et al. (2021), éq. (14)
            else:
                u_P = u * (1.0 - w_P)
            n_plus, u_plus = max(n_P, 0.0), max(u_P, 0.0)
            nD = n_plus * p.D_P
            # Forme développée de (9)–(11), définie aussi en n_P = 0.
            T = rho * p.D_P**2 * (p.k_0 * nD * nD + p.k_1 * nD * u_plus + p.k_2 * u_plus * u_plus)
            if nD > 0.0:
                J_P = u_plus / nD
                K_T = p.K_T(J_P)
            elif u_plus > 0.0:
                J_P, K_T = math.inf, math.copysign(math.inf, p.k_2)
            else:
                J_P, K_T = 0.0, p.k_0
            un_moins_t = 1.0 - p.t_P
            if c_t is not None:                          # J5 : succion en petits fonds
                un_moins_t = un_moins_t * c_t
            X_P = un_moins_t * T
            X += X_P
            N += -p.y_P * X_P
            publication.append({
                "n_P": n_P, "J_P": J_P, "K_T": K_T, "w_P": w_P, "T": T, "u_P": u_P, "X_P": X_P,
                "beta_P": beta_P, "hors_domaine": n_P <= 0.0 or u_P < 0.0,
            })
        ctx["helices"] = publication
        if Y == 0.0:
            return Efforts(X=X, N=N)
        return Efforts(X=X, Y=Y, N=N)


def helice_quatre_quadrants(p: ParametresHelice, rho: float, n_P: float, u: float, r: float, w_P: float,
                            beta_P: float, Lpp: float, c_t: float | None = None) -> dict:
    """Efforts et publication d'une hélice FPP en quatre quadrants (voir l'en-tête) ; « N_total » : moment en O.
    c_t (J5) : facteur de petits fonds de 1 − t_P (None : aucun)."""
    q = p.quatre_q
    u_ax = (u - p.y_P * r) if p.vitesse_axiale_locale else u
    nD = n_P * p.D_P
    lam = poids_transition_arriere(u_ax, nD)
    f_avant = (1.0 - w_P) if u_ax >= 0.0 else 1.0           # 4e quadrant : 1 − w_P = 1 (Takashina 2024)
    if q.succion == SUCCION_KITAGAWA and lam > 0.0:
        un_moins_t_K, un_moins_w_K = kitagawa_succion_sillage(u_ax, n_P, q.pas_m)
        facteur = (1.0 - lam) * f_avant + lam * un_moins_w_K
        un_moins_t = (1.0 - lam) * (1.0 - p.t_P) + lam * un_moins_t_K
    else:
        facteur = f_avant
        un_moins_t = 1.0 - p.t_P
    if c_t is not None:
        un_moins_t = un_moins_t * c_t
    u_P = u_ax * facteur
    w_publie = w_P if (lam == 0.0 and u_ax >= 0.0) else 1.0 - facteur
    D2 = p.D_P * p.D_P
    beta_4q = math.atan2(u_P, qq.FACTEUR_07PI * nD)
    if n_P > 0.0 and 0.0 <= u_P <= q.J_lim * nD:
        # Domaine du polynôme : opérations de J1 (HelicesFPP.efforts, branche sans quatre quadrants).
        T = rho * D2 * (p.k_0 * nD * nD + p.k_1 * nD * u_P + p.k_2 * u_P * u_P)
        J_P = u_P / nD
        K_T = p.K_T(J_P)
        if q.K_Q is not None:
            q0, q1, q2 = q.K_Q
            Q = rho * D2 * p.D_P * (q0 * nD * nD + q1 * nD * u_P + q2 * u_P * u_P)
            K_Q = q0 + (q1 + q2 * J_P) * J_P
        else:
            K_Q = q.courbe_Q.valeur(beta_4q) * qq.facteur_K(J_P)
            Q = rho * nD * nD * D2 * p.D_P * K_Q
        dans_domaine = True
    else:
        v_07 = qq.FACTEUR_07PI * nD                     # produit, pas « ** 2 » : un calcul divergent donne inf
        V2 = u_P * u_P + v_07 * v_07                    # (publié null), pas une OverflowError qui arrête la boucle
        pression = 0.5 * rho * V2 * 0.25 * math.pi * D2
        T = q.courbe_T.valeur(beta_4q) * pression
        Q = q.courbe_Q.valeur(beta_4q) * pression * p.D_P
        # nD·nD et non nD : un régime qui tend vers zéro sans l'atteindre (fin de rampe arrondie de la loi
        # d'inversion, ordre Stop) finit par un nD de l'ordre de 1e−170, dont le carré est nul (ZeroDivisionError).
        if nD * nD != 0.0:
            J_P = u_P / nD
            K_T = T / (rho * nD * nD * D2)
            K_Q = Q / (rho * nD * nD * D2 * p.D_P)
        elif u_P != 0.0:   # n = 0 : J_P infini, K_T et K_Q sans valeur (0 publié ; T et Q font foi)
            J_P, K_T, K_Q = math.inf, 0.0, 0.0
        else:
            J_P, K_T, K_Q = 0.0, 0.0, 0.0
        dans_domaine = False
    X_P = un_moins_t * T
    Y_P = N_P = 0.0
    if n_P < 0.0:
        echelle = rho * nD * nD * D2 * q.main
        Y_P = echelle * q.Y_etoile
        N_P = echelle * Lpp * q.N_etoile
    if beta_4q >= 0.0:
        quadrant = 1 if beta_4q <= 0.5 * math.pi else 2
    else:
        quadrant = 4 if beta_4q >= -0.5 * math.pi else 3
    return {
        "n_P": n_P, "J_P": J_P, "K_T": K_T, "K_Q": K_Q, "w_P": w_publie, "T": T, "Q": Q,
        "puissance": 2.0 * math.pi * n_P * Q, "u_P": u_P, "X_P": X_P, "Y_P": Y_P, "N_P": N_P, "beta_P": beta_P,
        "beta_4q": beta_4q, "quadrant": quadrant,
        "un_moins_t_P": un_moins_t, "hors_domaine": not dans_domaine, "N_total": -p.y_P * X_P + N_P,
    }


# --- Hélices à pas variable (0.6.0) ----------------------------------------------------------------------
@dataclass(frozen=True)
class CourbesCPP:
    """K_T(J, P/D) et K_Q(J, P/D) d'une hélice à pas variable : série B au-dessus de P/D = 0,6, petits pas ESTIME
    au-dessous (voir l'en-tête du module)."""

    serie: wageningen_b.PolynomesSerieB
    K_T_serie_0: float      # K_T,B(0, 0,6) : poussée au point fixe au plus petit pas de la série
    K_Q_pas_nul: float      # K_Q0 = K_Q(J, 0), ESTIME (Smogeli 2006, § 8.1.2 ; Hawdon et al. 1976)

    @classmethod
    def creer(cls, AE_A0: float, Z: int) -> CourbesCPP:
        serie = wageningen_b.PolynomesSerieB.creer(AE_A0, Z)
        return cls(serie=serie, K_T_serie_0=serie.K_T(0.0, wageningen_b.P_D_MIN),
                   K_Q_pas_nul=FRACTION_COUPLE_PAS_NUL * serie.K_Q(0.0, P_D_REFERENCE_COUPLE_PAS_NUL))

    def en_pas(self, J: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
        """Polynômes en P/D de la série B au coefficient d'avance J (à passer à K_T et K_Q)."""
        return self.serie.coefficients_en_pas(J)

    def K_T(self, c_T: tuple[float, ...], P_D: float) -> float:
        if P_D >= wageningen_b.P_D_MIN:
            return self.serie.valeur_en_pas(c_T, P_D)
        manque = 1.0 - P_D / wageningen_b.P_D_MIN
        return self.serie.valeur_en_pas(c_T, wageningen_b.P_D_MIN) - manque * self.K_T_serie_0

    def K_Q(self, c_Q: tuple[float, ...], P_D: float) -> float:
        if P_D >= wageningen_b.P_D_MIN:
            return self.serie.valeur_en_pas(c_Q, P_D)
        manque = 1.0 - P_D / wageningen_b.P_D_MIN
        K_Q_serie = self.serie.valeur_en_pas(c_Q, wageningen_b.P_D_MIN)
        return K_Q_serie - manque * (K_Q_serie - self.K_Q_pas_nul)

    # --- Quatre quadrants (J4, ESTIME : voir l'en-tête du module) ---
    def avant(self, J: float, P_D: float) -> tuple[float, float]:
        """(K_T, K_Q) au 1er quadrant (J ≥ 0, borné à J_MAX_SERIE), pas avant P_D ≥ 0 : courbes de la 0.6.0."""
        c_T, c_Q = self.en_pas(min(J, J_MAX_SERIE))
        return self.K_T(c_T, P_D), self.K_Q(c_Q, P_D)

    def pas_nul(self, J: float) -> tuple[float, float]:
        """(K_T, K_Q) à pas nul pour J de signe quelconque : K_T impair, K_Q pair (symétrie du profil, note § 2.8)."""
        if J >= 0.0:
            return self.avant(J, 0.0)
        K_T, K_Q = self.avant(-J, 0.0)
        return -K_T, K_Q

    def culant_serie(self, J: float, P_D: float) -> tuple[float, float]:
        """(K_T, K_Q) navire culant (J < 0), P_D ≥ 0,6 : B4-70 au 4e quadrant, mise à l'échelle en J = 0 sur la série B."""
        forme = qq.SerieB4_70(P_D)
        K_T0, K_Q0 = self.avant(0.0, P_D)
        return forme.K_T(J) * K_T0 / forme.K_T(0.0), forme.K_Q(J) * K_Q0 / forme.K_Q(0.0)

    def pas_avant(self, J: float, P_D: float) -> tuple[float, float]:
        """(K_T, K_Q) pour un pas avant P_D ≥ 0 et J de signe quelconque."""
        if J >= 0.0:
            return self.avant(J, P_D)
        if P_D >= wageningen_b.P_D_MIN:
            return self.culant_serie(J, P_D)
        T0, Q0 = self.pas_nul(J)
        T6, Q6 = self.culant_serie(J, wageningen_b.P_D_MIN)
        f = P_D / wageningen_b.P_D_MIN
        return T0 + f * (T6 - T0), Q0 + f * (Q6 - Q0)

    def K_Q_pas_avant_a_J(self, J: float) -> Callable[[float], float]:
        """P_D ↦ K_Q de `pas_avant(J, P_D)` à J fixé, les parties qui ne dépendent que de J calculées une seule fois
        (limiteur de charge de la loi « symetrie » : dichotomie en pas). Mêmes formules que pas_avant ; l'interpolation
        de la B4-70 entre P/D 0,8 et 1,0 est développée (w·K_0,8 + (1 − w)·K_1,0), égale à 10⁻¹⁵ près."""
        if J >= 0.0:
            _, c_Q = self.en_pas(min(J, J_MAX_SERIE))
            return lambda P_D: self.K_Q(c_Q, P_D)
        _, c_Q0 = self.en_pas(0.0)
        b08, b10 = qq.SerieB4_70(qq.P_D_SERIE_MIN), qq.SerieB4_70(qq.P_D_SERIE_MAX)
        q08, q10, q08_0, q10_0 = b08.K_Q(J), b10.K_Q(J), b08.K_Q(0.0), b10.K_Q(0.0)

        def culant(P_D: float) -> float:
            w = qq.SerieB4_70(P_D).poids_08
            return (w * q08 + (1.0 - w) * q10) * self.K_Q(c_Q0, P_D) / (w * q08_0 + (1.0 - w) * q10_0)

        Q_nul = self.pas_nul(J)[1]
        Q_06 = culant(wageningen_b.P_D_MIN)

        def K_Q(P_D: float) -> float:
            if P_D >= wageningen_b.P_D_MIN:
                return culant(P_D)
            return Q_nul + P_D / wageningen_b.P_D_MIN * (Q_06 - Q_nul)
        return K_Q

    def arriere(self, J: float, P_eff_D: float, alpha_T: float, alpha_Q: float) -> tuple[float, float]:
        """(K_T, K_Q) au pas arrière maximal : −α_T·K_T(−J, P_eff/D), α_Q·K_Q(−J, P_eff/D)."""
        K_T, K_Q = self.pas_avant(-J, P_eff_D)
        return -alpha_T * K_T, alpha_Q * K_Q


@dataclass(frozen=True)
class ParametresHeliceCPP:
    """Hélice à pas variable : géométrie, sillage et succion comme ParametresHelice, plus la série B (SI)."""

    D_P: float
    x_P: float
    x_P_prime: float
    y_P: float
    t_P: float
    w_P0: float
    nom: str
    Z: int
    AE_A0: float
    P_D_max: float           # pas maximal en avant (rapport pas/diamètre)
    eta_R: float             # rendement relatif d'adaptation (couple sur l'arbre = couple en eau libre / η_R)
    courbes: CourbesCPP
    C_1: float = math.nan
    C_2_positif: float = math.nan
    C_2_negatif: float = math.nan
    sillage: str = SILLAGE_MMG
    w_P_max: float = math.nan
    w_P_min: float = 0.0
    beta_P_max: float = math.nan
    C_0: float = math.nan
    vitesse_axiale_locale: bool = False
    # J4 (pas inversé, ESTIME : voir l'en-tête) ; pas_arriere = 0 : pas ≥ 0 comme en 0.6.0.
    pas_arriere: float = 0.0
    P_eff_D: float = 0.0
    alpha_T: float = ALPHA_T_ARRIERE
    alpha_Q: float = ALPHA_Q_ARRIERE
    main: float = 1.0
    Y_etoile: float = 0.0
    N_etoile: float = 0.0
    fraction_puissance_arriere: float = FRACTION_PUISSANCE_ARRIERE
    rapport_pas: float = RAPPORT_PAS_EFFECTIF        # loi « symetrie » : pas effectif / pas géométrique
    loi_arriere: str = LOI_ARRIERE_LINEAIRE

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresHeliceCPP:
        if section.get("type") != TYPE_CPP:
            raise ValueError(f"[[helices]] type « {section.get('type')} » : « {TYPE_CPP} » attendu")
        interdites = [cle for cle in ("k_0", "k_1", "k_2") if cle in section]
        if interdites:
            raise ValueError(f"[[helices]] type « {TYPE_CPP} » : {interdites} sans objet (K_T et K_Q de la série B)")
        manquantes = [cle for cle in ("nom", "Z", "AE_A0", "P_D_max") if cle not in section]
        if manquantes:
            raise ValueError(f"[[helices]] type « {TYPE_CPP} » : il manque {manquantes}")
        Z, AE_A0, P_D_max = section["Z"], float(section["AE_A0"]), float(section["P_D_max"])
        if not (isinstance(Z, int) and not isinstance(Z, bool)):
            raise ValueError(f"[[helices]] Z = {Z!r} : nombre entier de pales attendu")
        if not wageningen_b.dans_le_domaine(P_D_max, AE_A0, Z):
            raise ValueError(f"[[helices]] {section['nom']} : P_D_max = {P_D_max}, AE_A0 = {AE_A0}, Z = {Z} hors du "
                             f"domaine de la série B (P/D {wageningen_b.P_D_MIN}–{wageningen_b.P_D_MAX}, A_E/A_0 "
                             f"{wageningen_b.AE_A0_MIN}–{wageningen_b.AE_A0_MAX}, Z {wageningen_b.Z_MIN}–"
                             f"{wageningen_b.Z_MAX})")
        eta_R = float(section.get("eta_R", 1.0))
        if not 0.0 < eta_R <= 1.5:
            raise ValueError(f"[[helices]] eta_R = {eta_R} : rendement relatif d'adaptation attendu dans ]0 ; 1,5]")
        lieu = f"[[helices]] {section['nom']}"
        arriere = {}
        if "pas_arriere_max" in section:
            p_AR = float(section["pas_arriere_max"])
            if not -1.0 <= p_AR < 0.0:
                raise ValueError(f"{lieu} pas_arriere_max = {p_AR} : fraction de P_D_max dans [−1, 0[ attendue")
            rapport = float(section.get("rapport_pas_effectif", RAPPORT_PAS_EFFECTIF))
            fraction = float(section.get("fraction_puissance_arriere", FRACTION_PUISSANCE_ARRIERE))
            if not (0.0 < rapport <= 1.0 and 0.0 < fraction <= 1.0):
                raise ValueError(f"{lieu} : rapport_pas_effectif et fraction_puissance_arriere dans ]0, 1] attendus")
            loi = section.get("loi_pas_arriere", LOI_ARRIERE_LINEAIRE)
            if loi not in LOIS_ARRIERE:
                raise ValueError(f"{lieu} loi_pas_arriere = {loi!r} : {' ou '.join(map(repr, LOIS_ARRIERE))} attendu")
            if loi == LOI_ARRIERE_SYMETRIE:   # champs propres à la loi : absents (défauts) avec la loi linéaire
                arriere.update(rapport_pas=rapport, loi_arriere=loi)
            arriere.update(
                pas_arriere=p_AR, P_eff_D=rapport * abs(p_AR) * P_D_max,
                alpha_T=float(section.get("alpha_T_arriere", ALPHA_T_ARRIERE)),
                alpha_Q=float(section.get("alpha_Q_arriere", ALPHA_Q_ARRIERE)),
                main=lire_main(section, lieu), Y_etoile=float(section.get("Y_etoile_arriere", 0.0)),
                N_etoile=float(section.get("N_etoile_arriere", 0.0)), fraction_puissance_arriere=fraction,
            )
        return cls(Z=Z, AE_A0=AE_A0, P_D_max=P_D_max, eta_R=eta_R, courbes=CourbesCPP.creer(AE_A0, Z),
                   **arriere, **_geometrie_et_sillage(section, Lpp))

    def coefficients(self, J: float, pas: float) -> tuple[float, float]:
        """(K_T, K_Q) en quatre quadrants au pas `pas` (fraction de P_D_max, de pas_arriere à 1) et à J."""
        c = self.courbes
        if pas >= 0.0:
            return c.pas_avant(J, pas * self.P_D_max)
        T0, Q0 = c.pas_nul(J)
        if self.loi_arriere == LOI_ARRIERE_SYMETRIE:      # symétrie à chaque pas (voir l'en-tête)
            T_m, Q_m = c.pas_avant(-J, -pas * self.rapport_pas * self.P_D_max)
            return T0 + self.alpha_T * (-T_m - T0), Q0 + self.alpha_Q * (Q_m - Q0)
        T_AR, Q_AR = c.arriere(J, self.P_eff_D, self.alpha_T, self.alpha_Q)
        f = pas / self.pas_arriere
        return T0 + f * (T_AR - T0), Q0 + f * (Q_AR - Q0)


def vitesse_axiale_helice(p, u: float, beta: float, U: float, r: float, Lpp: float,
                          f_w: float | None = None) -> tuple[float, float, float]:
    """(w_P, β_P, u_P) d'une hélice, comme dans HelicesFPP.efforts (même modèle de sillage, même vitesse axiale) ;
    f_w (J5) : facteur de petits fonds du sillage (None : aucun)."""
    if p.sillage == SILLAGE_MMG:
        rapport, beta_P = rapport_sillage(p, beta, U, r, Lpp)
        w_P = 1.0 - (1.0 - p.w_P0) * rapport
    else:
        beta_P = angle_helice(p, beta, U, r, Lpp)
        w_P = sillage_gaussien(p, beta_P)
    if f_w is not None:
        w_P = w_P * f_w
    if p.vitesse_axiale_locale:
        u_P = (u - p.y_P * r) * (1.0 - w_P)                       # Okuda et al. (2021), éq. (14)
    else:
        u_P = u * (1.0 - w_P)
    return w_P, beta_P, u_P


class HelicesCPP(ModuleBase):
    """Hélices à pas variable ; lit ctx["n_P"], ctx["pas"], ctx["drapeaux"] et ctx["puissance_max"] (machine),
    publie ctx["helices"] (voir l'en-tête)."""

    nom = "helices"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, helices: tuple[ParametresHeliceCPP, ...], Lpp: float) -> None:
        noms = [p.nom for p in helices]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[helices]] : noms en double {noms}")
        self.helices = helices
        self.Lpp = Lpp

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        for cle in ("n_P", "pas", "drapeaux", "puissance_max"):
            if cle not in ctx:
                raise KeyError(f"ctx['{cle}'] absent : le module machine à pas variable doit précéder les hélices")
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        f_w, c_t = facteurs_petits_fonds(ctx)
        publication = []
        X = Y = N = 0.0
        consignes = ctx.get("pas_consigne")
        for i, (p, n_P, pas_reel, drapeau, P_max) in enumerate(zip(self.helices, ctx["n_P"], ctx["pas"],
                                                                   ctx["drapeaux"], ctx["puissance_max"])):
            w_P, beta_P, u_P = vitesse_axiale_helice(p, u, beta, U, r, self.Lpp, f_w)
            ordre = consignes[i] if consignes is not None else ordre_pas(cmd, p.nom)
            n3 = n_P**3      # diviseur de K_Q,max : la ligne tourne si n³ > 0, pas si n_P > 0 (voir l'en-tête, drapeau)
            if p.pas_arriere < 0.0 and not drapeau and n3 > 0.0 and (pas_reel < 0.0 or ordre < 0.0 or u_P < 0.0):
                entree = self._quatre_quadrants(p, rho, n_P, pas_reel, ordre, P_max, u, r, w_P, beta_P, c_t)
                X += entree["X_P"]
                Y += entree["Y_P"]
                N += entree.pop("N_total")
                publication.append(entree)
                continue
            pas_reel = min(max(pas_reel, 0.0), 1.0)
            if drapeau or n3 <= 0.0:
                # Ligne débrayée, hélice en drapeau : ni poussée ni couple (ESTIME, voir l'en-tête).
                J_P, K_T, K_Q, T, Q, pas, pas_limite, limite = 0.0, 0.0, 0.0, 0.0, 0.0, pas_reel, 1.0, False
                hors_domaine = (not drapeau) or u_P < 0.0
            else:
                u_plus = max(u_P, 0.0)
                J_P = u_plus / (n_P * p.D_P)
                J_serie = min(J_P, J_MAX_SERIE)
                c_T, c_Q = p.courbes.en_pas(J_serie)
                # Limiteur de charge : plus grand pas où 2π·n·Q ≤ P_max (machine.pas_limite_charge).
                K_Q_max = P_max * p.eta_R / (2.0 * math.pi * rho * n_P**3 * p.D_P**5)
                haut = max(pas_reel, min(max(ordre, 0.0), 1.0))
                pas_limite = pas_limite_charge(lambda x: p.courbes.K_Q(c_Q, x * p.P_D_max), K_Q_max, haut)
                pas = min(pas_reel, pas_limite)
                limite = pas_limite < haut
                K_T = p.courbes.K_T(c_T, pas * p.P_D_max)
                K_Q = p.courbes.K_Q(c_Q, pas * p.P_D_max)
                T = rho * n_P * n_P * p.D_P**4 * K_T
                Q = rho * n_P * n_P * p.D_P**5 * K_Q / p.eta_R
                hors_domaine = u_P < 0.0 or J_P > J_MAX_SERIE
            un_moins_t = 1.0 - p.t_P
            if c_t is not None:                          # J5 : succion en petits fonds
                un_moins_t = un_moins_t * c_t
            X_P = un_moins_t * T
            X += X_P
            N += -p.y_P * X_P
            publication.append({
                "n_P": n_P, "J_P": J_P, "K_T": K_T, "K_Q": K_Q, "w_P": w_P, "T": T, "Q": Q,
                "puissance": 2.0 * math.pi * n_P * Q, "u_P": u_P, "X_P": X_P, "beta_P": beta_P,
                "P_D": pas * p.P_D_max, "pas": pas, "pas_limite": pas_limite, "limite_charge": limite,
                "drapeau": bool(drapeau), "hors_domaine": hors_domaine,
                "pas_limite_arriere": p.pas_arriere, "Y_P": 0.0, "N_P": 0.0,
            })
        ctx["helices"] = publication
        if Y == 0.0:
            return Efforts(X=X, N=N)
        return Efforts(X=X, Y=Y, N=N)

    def _quatre_quadrants(self, p: ParametresHeliceCPP, rho: float, n_P: float, pas_reel: float, ordre: float,
                          P_max: float, u: float, r: float, w_P: float, beta_P: float,
                          c_t: float | None = None) -> dict:
        """Hélice à pas variable hors du 1er quadrant de la 0.6.0 : pas inversé ou navire culant (voir l'en-tête)."""
        u_ax = (u - p.y_P * r) if p.vitesse_axiale_locale else u
        u_P = u_ax * (1.0 - w_P) if u_ax >= 0.0 else u_ax        # 1 − w_P = 1 en culant (Takashina 2024)
        nD = n_P * p.D_P
        J_P = u_P / nD
        pas_reel = min(max(pas_reel, p.pas_arriere), 1.0)
        ordre = min(max(ordre, p.pas_arriere), 1.0)
        # Limiteur de charge : en avant (dichotomie, comme la 0.6.0) et en arrière (K_Q linéaire en p, racine exacte).
        K_Q_max = P_max * p.eta_R / (2.0 * math.pi * rho * n_P**3 * p.D_P**5)
        haut = max(pas_reel, ordre, 0.0)
        pas_limite = pas_limite_charge(lambda x: p.coefficients(J_P, x)[1], K_Q_max, haut) if haut > 0.0 else 0.0
        bas = min(pas_reel, ordre, 0.0)
        pas_limite_arriere = p.pas_arriere
        _, K_Q0 = p.courbes.pas_nul(J_P)
        _, K_Q_AR = p.coefficients(J_P, p.pas_arriere)
        K_Q_max_AR = p.fraction_puissance_arriere * K_Q_max
        if p.loi_arriere == LOI_ARRIERE_SYMETRIE:
            # K_Q non linéaire en p : plus grand |p| de [0, |p_AR|] où K_Q ≤ K_Q,max(arrière), par dichotomie.
            if K_Q_AR > K_Q_max_AR:
                K_Q_miroir = p.courbes.K_Q_pas_avant_a_J(-J_P)
                echelle = p.rapport_pas * p.P_D_max
                pas_limite_arriere = -pas_limite_charge(
                    lambda x: K_Q0 + p.alpha_Q * (K_Q_miroir(x * echelle) - K_Q0), K_Q_max_AR, -p.pas_arriere)
        elif K_Q_AR > K_Q_max_AR and K_Q_AR > K_Q0:
            pas_limite_arriere = p.pas_arriere * max(K_Q_max_AR - K_Q0, 0.0) / (K_Q_AR - K_Q0)
        pas = min(max(pas_reel, pas_limite_arriere), pas_limite)
        limite = pas_limite < haut or pas_limite_arriere > bas
        K_T, K_Q = p.coefficients(J_P, pas)
        T = rho * n_P * n_P * p.D_P**4 * K_T
        Q = rho * n_P * n_P * p.D_P**5 * K_Q / p.eta_R
        X_P = (1.0 - p.t_P) * T if c_t is None else (1.0 - p.t_P) * c_t * T
        Y_P = N_P = 0.0
        if pas < 0.0:
            echelle = rho * n_P * n_P * p.D_P**4 * p.main * (pas / p.pas_arriere) ** 2
            Y_P = echelle * p.Y_etoile
            N_P = echelle * self.Lpp * p.N_etoile
        return {
            "n_P": n_P, "J_P": J_P, "K_T": K_T, "K_Q": K_Q, "w_P": w_P if u_ax >= 0.0 else 0.0, "T": T, "Q": Q,
            "puissance": 2.0 * math.pi * n_P * Q, "u_P": u_P, "X_P": X_P, "beta_P": beta_P,
            "P_D": pas * p.P_D_max, "pas": pas, "pas_limite": pas_limite, "limite_charge": limite,
            "drapeau": False, "hors_domaine": True, "pas_limite_arriere": pas_limite_arriere, "Y_P": Y_P, "N_P": N_P,
            "N_total": -p.y_P * X_P + N_P,
        }


def creer(donnees: dict) -> HelicesFPP | HelicesCPP | None:
    """Module hélices du navire, ou None si navire.toml n'a pas de [[helices]] : HelicesFPP si toutes les hélices
    sont à pas fixe (type « FPP »), HelicesCPP si toutes sont à pas variable (type « CPP ») ; pas de navire mixte."""
    sections = donnees.get("helices")
    if not sections:
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    types = {s.get("type") for s in sections}
    if types == {TYPE_CPP}:
        return HelicesCPP(tuple(ParametresHeliceCPP.depuis_toml(s, Lpp) for s in sections), Lpp)
    if TYPE_CPP in types:
        raise ValueError(f"[[helices]] : types {sorted(map(str, types))} mêlés ; toutes FPP ou toutes CPP")
    return HelicesFPP(tuple(ParametresHelice.depuis_toml(s, Lpp) for s in sections), Lpp)
