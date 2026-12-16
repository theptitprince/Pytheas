# ETDEL © 2026 — efforts de coque du modèle MMG standard (Yasukawa & Yoshimura 2015), plan horizontal 3DDL (§ 5.3)
"""Efforts hydrodynamiques de coque X_H, Y_H, N_H du MMG standard.

Source : Yasukawa H., Yoshimura Y. (2015), *Introduction of MMG standard method for ship maneuvering
predictions*, J Mar Sci Technol 20:37–52, § 2.3 « Hydrodynamic forces acting on ship hull » : efforts de
coque éq. (6) (forme dimensionnelle ci-dessous) et éq. (7) (polynômes X′_H, Y′_H, N′_H) ; repères, U, β, v′_m
et r′ définis avec la fig. 1, vitesse latérale au centre de gravité v = v_m + x_G·r à l'éq. (1) ; coefficients
du KVLCC2 au tableau 3, sauf R′₀ pris au tableau 2 (annexe A du cahier).

    X_H = ½ρ·Lpp·d·U²·X′_H(v′_m, r′)
    Y_H = ½ρ·Lpp·d·U²·Y′_H(v′_m, r′)
    N_H = ½ρ·Lpp²·d·U²·N′_H(v′_m, r′)

    X′_H = −R′₀ + X′_vv·v′² + X′_vr·v′·r′ + X′_rr·r′² + X′_vvvv·v′⁴
    Y′_H = Y′_v·v′ + Y′_R·r′ + Y′_vvv·v′³ + Y′_vvr·v′²·r′ + Y′_vrr·v′·r′² + Y′_rrr·r′³
    N′_H = N′_v·v′ + N′_R·r′ + N′_vvv·v′³ + N′_vvr·v′²·r′ + N′_vrr·v′·r′² + N′_rrr·r′³

    U = √(u² + v_m²) ; v′_m = v_m/U ; r′ = r·Lpp/U ; β = atan(−v_m/u)

Vitesses : relatives à l'eau, au milieu de Lpp (origine O = point « m » de l'article), ctx["nu_r"] (§ 5.2).
Les termes de masse ajoutée (m_x, m_y, J_z et C_A*) sont dans l'intégrateur, pas ici. Pas de moment de Munk
explicite : il est contenu dans N′_v (§ 5.2).

Convention de signe : celle de l'article (fig. 1 : x avant, y tribord, z bas ; r > 0 abattée sur tribord ;
β = atan(−v_m/u), positif quand l'eau arrive par bâbord, ce qui est le cas en giration sur tribord) est
identique à celle de Pytheas (§ 4.7). Les coefficients des tableaux 2 (R′₀) et 3 s'emploient donc sans
changement de signe.

Domaine : le MMG standard vaut pour la marche avant à vitesse de manœuvre. Deux limites, levées par le modèle
basse vitesse et 360° facultatif décrit plus bas (J4) ; sans lui (navire sans section [coque.basse_vitesse]), elles
restent :
- **U → 0** : v′ et r′ divergent. Sous la vitesse de seuil U_s = Fn_s·√(g·Lpp), v′ et r′ sont calculés
  avec U_s au lieu de U, l'adimensionnement restant en U² : les efforts restent finis, tendent vers zéro
  avec U, sont continus au seuil (identiques au MMG au-dessus) et ne produisent jamais de NaN.
  Défaut connu : à U = 0 en giration pure (u = v = 0, r ≠ 0), aucun amortissement de lacet.
- **u_r < 0** (marche arrière dans l'eau) : hors domaine de l'article ; la formule est appliquée telle quelle
  et le terme −R′₀ y devient moteur. Les essais J1 et J2 ne sortent pas de la marche avant.

Résistance (clé [coque] resistance = "extrapolation_schoenherr") : R′₀ = 0,022 figure au tableau 2 de
l'article (« Resistance coefficient and hydrodynamic derivatives on maneuvering », analyse des essais captifs
sur la maquette L3, § 3.2.1 ; maquette décrite au tableau 1) et non au tableau 3, qui ne le contient pas. Il est
donc mesuré sur la maquette L3 (Lpp = 2,902 m). L'article calcule la résistance de la maquette
L7 et du navire par « a 3-dimensional extrapolation method based on Schoenherr's frictional resistance
coefficient formula » (§ 5.1 ; § 5.3 pour l'échelle réelle), sans publier surface mouillée, coefficient de forme
ni R′₀ extrapolé. Méthode retenue (fixée par l'agent principal, a priori) : C_T = (1 + k)·C_F + C_W avec C_W
négligé à Fn = 0,142 (ESTIME), (1 + k) déduit de la maquette L3 ; la surface mouillée s'élimine et
R′₀ = R′₀,L3 · C_F(Re)/C_F(Re_L3), avec Re = U_essai·Lpp/ν calculé une fois à la création du module, à la
vitesse d'essai de [essais]. Pas d'allocation de rugosité (l'article n'en parle pas). Sans clé resistance,
R′₀ est pris tel quel.

Courbe de résistance R′(U), facultative (0.6.0) : [coque] resistance = { U_noeuds = [...], R_prime = [...] }, ou
la table [coque.resistance] qui lui est identique. Elle sert aux navires dont la résistance de vagues fait varier R′
avec la vitesse (Fn de 0,2 à 0,3 : ferry classe E-Flexer) ; elle est calculée hors exécution, par exemple par la
méthode de Holtrop & Mennen (`pytheas.outils.holtrop`). Définition : R′ = R/(½ρ·Lpp·d·U²), résistance en route
droite à la vitesse U adimensionnée comme X_H (sans dimension, indépendante de ρ). Dans X′_H, −R′₀ est remplacé par
−R′(U), U étant la vitesse relative à l'eau de l'adimensionnement (√(u² + v_m²)) ; le reste du polynôme est
inchangé. Interpolation (ESTIME, méthode) : linéaire en U entre les points de la table (U_noeuds strictement
croissants, convertis en m/s au nœud international ; R′ > 0) ; hors de la table, R′ est tenu à la valeur du premier
ou du dernier point (aucune extrapolation). R′(U) est continue en U et en β : les efforts restent continus, y compris
au seuil basse vitesse. Avec une courbe, la clé R_0_prime est refusée (deux résistances contradictoires) et
ctx["coque"]["R_0_prime"] publie la valeur R′(U) du moment. Sans courbe, le calcul est celui de la 0.5.0, opération
pour opération (KVLCC2 et ferry d'Hiroshima identiques au bit près).

Modèle basse vitesse et 360°, facultatif (J4) : section [coque.basse_vitesse], modele = "yoshimura_2009".
Source : Yoshimura Y., Nakao I., Ishibashi A. (2009), *Unified mathematical model for ocean and harbour
manoeuvring*, MARSIM 2009, éq. 11 à 13 (forme ci-dessous ; C_rY dans Y, C_rN dans N : les éq. 7 et 9 de l'article
portent une coquille sur l'indice). Vitesses relatives à l'eau au milieu (u, v_m, r) ; U = √(u² + v_m²) ; L = Lpp ;
dérivées PURES du MMG du navire (X′_vr, Y′_v, Y′_r, N′_v, N′_r de [coque]) : les masses ajoutées restent dans
l'intégrateur (chez Yoshimura, les termes croisés de masse ajoutée sont dans « m′_y + X′_vr » et « Y′_r − m′_x »).

    X_U = ½ρ·L·d·X′₀(β)·u·U + ½ρ·L²·d·X′_vr·v_m·r          X′₀(β) = −R′(U)·[1 + (k_A − 1)·|β|/π]
    Y_U = ½ρ·L·d·Y′_v·v_m·|u| + ½ρ·L²·d·Y′_r·r·u − ½ρ·d·C_D·∫ |v_m + C_rY·r·x|·(v_m + C_rY·r·x) dx
    N_U = ½ρ·L²·d·N′_v·v_m·u + ½ρ·L³·d·N′_r·r·|u| − ½ρ·d·C_D·∫ |v_m + C_rN·r·x|·(v_m + C_rN·r·x)·x dx

β = atan2(−v_m, u) sur 360° ; R′(U) = R′₀ effectif du navire, ou la courbe R′(U). Intégrales de −L/2 à +L/2, en forme
fermée, par Gauss-Legendre à 2 points là où la différence des primitives s'annule mal (DÉDUIT, voir
integrales_flux_transversal) : nombre de points fixe, aucune division par U. À u = v = 0 :
X = Y = 0 et N = −½ρ·L⁴·d·C_D·C_rN²·r·|r|/32 (amortissement de lacet sur place).

Raccord avec le MMG (ESTIME, méthode de la note de construction J4, § 3.3) : F = w·F_MMG + (1 − w)·F_U, w = w_β·w_r,
S(x) = 3x² − 2x³ :
    w_β = 1 si |v_m| ≤ u·tan β1 ; 0 si |v_m| ≥ u·tan β2 ou u ≤ 0 ; sinon S((u·tan β2 − |v_m|)/(u·(tan β2 − tan β1)))
    w_r = 1 si |r|·L ≤ r1·U ;     0 si |r|·L ≥ r2·U ;            sinon S((r2·U − |r|·L)/((r2 − r1)·U))
Les divisions n'ont lieu que dans la branche de transition, où leur dénominateur est strictement positif. Quand w = 1
(tout le domaine d'identification du MMG), les efforts sont ceux du MMG seul, calculés par les mêmes opérations : la
section ne change rien au bit près au-dessus du raccord (essais J1). Bornes par défaut : β1 = 25°, β2 = 45°,
r1 = 1,0, r2 = 1,4 (ESTIME : domaine d'identification du MMG du KVLCC2, relevé au-dessus des maxima atteints dans les
essais J1 ; voir RACCORD_DEFAUT). Le poids est publié dans ctx["coque"]["poids_mmg"] ; poids_raccord() et
parametres_raccord() sont publics pour que les safrans emploient le même (ils sont évalués avant la coque).
Clés : modele, C_D, C_rY, C_rN, k_A (obligatoires) ; beta1_deg, beta2_deg, r1_prime, r2_prime (facultatives).

Effet de la gîte sur la manœuvre, facultatif (J3, 4DDL) : section [coque.gite]. Source : Okuda R., Yasukawa H.,
Sano M., Hirata N., Matsuda A. (2019), Conf. Proc. JASNAOE 29:477-482, doi:10.14856/conf.29.0_477, éq. (9) et
tableau 4 (dérivées estimées par les auteurs par la méthode de Yasukawa, Sakuno et Yoshimura 2019, JMST 24:1280) :
termes en φ (rad, gîte, > 0 sur tribord) ajoutés aux polynômes du MMG (partie MMG seule, avant le raccord basse
vitesse) :

    X′_H += X′_vφ·v′·φ + X′_rφ·r′·φ + X′_φφ·φ²
    Y′_H += Y′_φ·φ + Y′_vvφ·v′²·φ + Y′_vφφ·v′·φ² + Y′_rrφ·r′²·φ + Y′_rφφ·r′·φ²
    N′_H += N′_φ·φ + N′_vvφ·v′²·φ + N′_vφφ·v′·φ² + N′_rrφ·r′²·φ + N′_rφφ·r′·φ²

Clés (toutes facultatives, 0 si absentes ; une clé inconnue est refusée) : COEFFICIENTS_GITE. Sans la section, ou à
φ = 0 exactement (3DDL : roulis gelé), aucun terme n'est calculé : efforts identiques au bit près à la 0.8.0. Un
navire sans dérivées publiées n'a pas de section : l'effet de la gîte sur la manœuvre n'y est pas modélisé.

Petits fonds (J5, 0.10.0) : quand le module petits_fonds publie des facteurs (ctx["petits_fonds"]["coque"], poids > 0),
les dérivées du polynôme sont multipliées par leur facteur, R′₀ (ou R′(U)) par le facteur de résistance
(ctx["petits_fonds"]["resistance"], Lackenby), et C_D du modèle basse vitesse par celui de Y′_v (méthode et sources : `pytheas.serveur.physique.petits_fonds`, note `docs/recherches/j5_petits_fonds_squat.md`).
Les termes en φ ne sont pas corrigés. Sans facteur (eau profonde), le calcul est celui de la 0.9.0, au bit près.
"""

from __future__ import annotations

import bisect
import math

from pytheas.commun.types import (
    Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase,
)

# Accélération de la pesanteur normale (CGPM 1901), pour le nombre de Froude du seuil basse vitesse.
G_PESANTEUR = 9.80665  # m/s²

# ESTIME : seuil de validité basse vitesse, en nombre de Froude, choisi pour rester très en dessous des
# vitesses des essais J1–J2 (Fn = 0,142 ; perte de vitesse en giration jusqu'à environ 0,4·U₀) et borner v′ et r′.
# KVLCC2 : U_s = 0,56 m/s (1,1 nœud) ; maquette L7 : 0,083 m/s. Provisoire jusqu'au modèle unifié (J4).
FN_SEUIL_DEFAUT = 0.01

# Coefficients sans dimension lus dans [coque] (clés de navire.toml → notations de l'article : tableau 3,
# sauf R_0_prime → R′₀ du tableau 2).
COEFFICIENTS = (
    "R_0_prime", "X_vv_prime", "X_vr_prime", "X_rr_prime", "X_vvvv_prime",
    "Y_v_prime", "Y_r_prime", "Y_vvv_prime", "Y_vvr_prime", "Y_vrr_prime", "Y_rrr_prime",
    "N_v_prime", "N_r_prime", "N_vvv_prime", "N_vvr_prime", "N_vrr_prime", "N_rrr_prime",
)


# Modèle basse vitesse (section [coque.basse_vitesse]) : nom du modèle, clés obligatoires.
MODELE_BASSE_VITESSE = "yoshimura_2009"
COEFFICIENTS_BASSE_VITESSE = ("C_D", "C_rY", "C_rN", "k_A")
# ESTIME (note de construction J4, § 3.3) : bornes du raccord MMG / modèle unifié. Point de départ de la note : domaine
# d'identification du MMG du KVLCC2 (|β| ≤ 20°, |r′| ≤ 0,8 ; Yasukawa & Yoshimura 2015, § 3.3.2), transition de 20° et
# de 0,4. Garde-fou J1 de la note appliqué (CALCULÉ le 27/10/2026, giration ±35° sur 360° et zig-zag 10/10 et 20/20,
# toutes évaluations du RK4) : maxima de |β| et de |r|·L/U atteints : kvlcc2 18,97° et 0,838 ; kvlcc2_l7 19,03° et
# 0,860 ; ferry_hiroshima 13,60° et 0,678 ; ferry_hiroshima_maquette 14,56° et 0,745 ; ferry_cote_d_opale 15,89° et 0,876.
# r1 = 0,8 est dépassé : bornes relevées au maximum mesuré plus une marge (β1 = 25°, r1 = 1,0), transitions de la note
# gardées (20° et 0,4) ; le poids vaut alors 1 dans tous les essais J1.
RACCORD_DEFAUT = {"beta1_deg": 25.0, "beta2_deg": 45.0, "r1_prime": 1.0, "r2_prime": 1.4}

# Dérivées en φ de la section [coque.gite] (J3) : notations de Okuda et al. 2019, éq. (9) (phi pour φ).
COEFFICIENTS_GITE = (
    "X_vphi_prime", "X_rphi_prime", "X_phiphi_prime",
    "Y_phi_prime", "Y_vvphi_prime", "Y_vphiphi_prime", "Y_rrphi_prime", "Y_rphiphi_prime",
    "N_phi_prime", "N_vvphi_prime", "N_vphiphi_prime", "N_rrphi_prime", "N_rphiphi_prime",
)


# Abscisse de la quadrature de Gauss-Legendre à 2 points sur [−1, 1] (poids 1 et 1), exacte jusqu'au degré 3
# (Abramowitz & Stegun 1964, table 25.4).
GAUSS_2 = 1.0 / math.sqrt(3.0)


def lissage(x: float) -> float:
    """S(x) = 3x² − 2x³ (pas lissé), x supposé dans [0, 1] : S(0) = 0, S(1) = 1, pentes nulles aux deux bouts."""
    return x * x * (3.0 - 2.0 * x)


def poids_raccord(u: float, v_m: float, r: float, Lpp: float, tan_beta1: float, tan_beta2: float,
                  r1: float, r2: float) -> float:
    """Poids w du MMG dans F = w·F_MMG + (1 − w)·F_U (voir l'en-tête), dans [0, 1].

    Aucune division par u ni par U hors des branches de transition (dénominateur strictement positif). À u = v_m = 0 :
    w = 0 (modèle unifié), quel que soit r.
    """
    a = abs(v_m)
    if u <= 0.0 or a >= u * tan_beta2:
        return 0.0
    if a <= u * tan_beta1:
        w_beta = 1.0
    else:
        w_beta = lissage((u * tan_beta2 - a) / (u * (tan_beta2 - tan_beta1)))
    U = math.sqrt(u * u + v_m * v_m)
    rL = abs(r) * Lpp
    if rL <= r1 * U:
        return w_beta
    if rL >= r2 * U:
        return 0.0
    return w_beta * lissage((r2 * U - rL) / ((r2 - r1) * U))


def parametres_raccord(donnees: dict) -> tuple[float, float, float, float] | None:
    """(tan β1, tan β2, r1, r2) de [coque.basse_vitesse], valeurs par défaut comprises ; None sans section."""
    section = donnees.get("coque", {}).get("basse_vitesse")
    if section is None:
        return None
    p = {cle: float(section.get(cle, defaut)) for cle, defaut in RACCORD_DEFAUT.items()}
    if not 0.0 < p["beta1_deg"] < p["beta2_deg"] < 90.0:
        raise ValueError("[coque.basse_vitesse] : 0 < beta1_deg < beta2_deg < 90 exigé")
    if not 0.0 < p["r1_prime"] < p["r2_prime"]:
        raise ValueError("[coque.basse_vitesse] : 0 < r1_prime < r2_prime exigé")
    return (math.tan(math.radians(p["beta1_deg"])), math.tan(math.radians(p["beta2_deg"])),
            p["r1_prime"], p["r2_prime"])


def integrales_flux_transversal(v: float, b: float, L: float) -> tuple[float, float]:
    """I0 = ∫ s·|s| dx et I1 = ∫ x·s·|s| dx, s = v + b·x, x de −L/2 à +L/2, exactes à l'arrondi près (DÉDUIT).

    - s de signe constant sur la longueur (|b|·L/2 ≤ |v|, b = 0 compris) : s·|s| = signe(v)·s², polynôme exact,
      I0 = signe(v)·(v²·L + b²·L³/12), I1 = signe(v)·v·b·L³/6 ; aucune soustraction de grands nombres voisins.
    - s change de signe (|v| < |b|·L/2, donc b ≠ 0) : I1 par la primitive [(s³·|s|/4 − v·s²·|s|/3)/b²], dont les
      termes dominants s'ajoutent (bornes de signes opposés). Pour I0, la primitive [s²·|s|/(3b)] retranche deux
      nombres voisins quand |v| ≪ |b|·L/2 (erreur relative de 10⁻⁸ à |v| = 10⁻⁸·|b|·L/2, mesurée contre le calcul
      exact en fractions) : s·|s| étant impair autour de sa racine, seul compte le bout de longueur 2|v|/|b| où s a le
      signe de v, et s² y est intégré par Gauss-Legendre à 2 points : I0 = (v/|b|)·[(c + g)² + (c − g)²],
      c = |b|·L/2, g = |v|/√3, somme de deux carrés.
    Les deux branches sont la même fonction exacte : continuité à la frontière à l'arrondi près.
    """
    demi = 0.5 * L
    if abs(b) * demi <= abs(v):
        signe = 1.0 if v >= 0.0 else -1.0
        L3 = L * L * L
        return signe * (v * v * L + b * b * L3 / 12.0), signe * v * b * L3 / 6.0
    s_p, s_m = v + b * demi, v - b * demi
    a_p, a_m = s_p * s_p * abs(s_p), s_m * s_m * abs(s_m)            # s²·|s| aux deux bornes
    c, g = abs(b) * demi, abs(v) * GAUSS_2
    I0 = v / abs(b) * ((c + g) * (c + g) + (c - g) * (c - g))
    I1 = ((s_p * a_p - s_m * a_m) / 4.0 - v * (a_p - a_m) / 3.0) / (b * b)
    return I0, I1


def efforts_unifies(u: float, v_m: float, r: float, rho: float, Lpp: float, d: float, c: dict[str, float],
                    R_prime: float, C_D: float, C_rY: float, C_rN: float, k_A: float) -> tuple[float, float, float]:
    """X_U, Y_U, N_U du modèle unifié de Yoshimura, Nakao & Ishibashi (2009), écrit en tête du module ; c : dérivées
    pures du MMG du navire (X_vr_prime, Y_v_prime, Y_r_prime, N_v_prime, N_r_prime) ; R_prime : R′(U) du navire."""
    U = math.sqrt(u * u + v_m * v_m)
    beta = math.atan2(-v_m, u)
    q = 0.5 * rho * d                                    # ½ρ·d
    qL = q * Lpp
    qL2 = qL * Lpp
    X0 = -R_prime * (1.0 + (k_A - 1.0) * abs(beta) / math.pi)
    I0, _ = integrales_flux_transversal(v_m, C_rY * r, Lpp)
    _, I1 = integrales_flux_transversal(v_m, C_rN * r, Lpp)
    X = qL * X0 * u * U + qL2 * c["X_vr_prime"] * v_m * r
    Y = qL * c["Y_v_prime"] * v_m * abs(u) + qL2 * c["Y_r_prime"] * r * u - q * C_D * I0
    N = qL2 * c["N_v_prime"] * v_m * u + qL2 * Lpp * c["N_r_prime"] * r * abs(u) - q * C_D * I1
    return X, Y, N


def lire_basse_vitesse(donnees: dict) -> dict[str, float] | None:
    """Coefficients de [coque.basse_vitesse] (C_D, C_rY, C_rN, k_A), vérifiés ; None sans section."""
    section = donnees.get("coque", {}).get("basse_vitesse")
    if section is None:
        return None
    if not isinstance(section, dict) or section.get("modele") != MODELE_BASSE_VITESSE:
        raise ValueError(f"[coque.basse_vitesse] : modele = « {MODELE_BASSE_VITESSE} » exigé")
    manquants = [cle for cle in COEFFICIENTS_BASSE_VITESSE if cle not in section]
    if manquants:
        raise ValueError(f"[coque.basse_vitesse] incomplète, il manque {manquants}")
    inconnues = sorted(set(section) - set(COEFFICIENTS_BASSE_VITESSE) - set(RACCORD_DEFAUT) - {"modele"})
    if inconnues:
        raise ValueError(f"[coque.basse_vitesse] : clés inconnues {inconnues}")
    coeffs = {cle: float(section[cle]) for cle in COEFFICIENTS_BASSE_VITESSE}
    if not (coeffs["C_D"] > 0.0 and coeffs["k_A"] > 0.0 and coeffs["C_rY"] >= 0.0 and coeffs["C_rN"] >= 0.0):
        raise ValueError("[coque.basse_vitesse] : C_D et k_A > 0, C_rY et C_rN ≥ 0 exigés")
    return coeffs


def coefficient_frottement_schoenherr(Re: float) -> float:
    """C_F de Schoenherr (1932) : 0,242/√C_F = log₁₀(Re·C_F), résolu par la méthode de Newton.

    Inconnue x = 1/√C_F : f(x) = 0,242·x + 2·log₁₀(x) − log₁₀(Re) = 0, f croissante et concave pour x > 0 ;
    départ x = 10 (C_F = 0,01), au-dessous de la racine pour Re > 10⁴ : la suite de Newton croît vers la racine.
    """
    if not Re > 1.0e4:
        raise ValueError(f"Schoenherr : nombre de Reynolds hors domaine turbulent ({Re})")
    log_Re = math.log10(Re)
    x = 10.0
    for _ in range(50):
        f = 0.242 * x + 2.0 * math.log10(x) - log_Re
        dx = f / (0.242 + 2.0 / (x * math.log(10.0)))
        x -= dx
        if abs(dx) <= 1.0e-15 * x:
            break
    return 1.0 / (x * x)


def vitesse_essai(donnees: dict) -> float:
    """Vitesse d'essai du navire (m/s), lue dans [essais] : vitesse_essai_noeuds, sinon nombre_de_Froude."""
    essais = donnees.get("essais", {})
    if "vitesse_essai_noeuds" in essais:
        return essais["vitesse_essai_noeuds"] * 1852.0 / 3600.0       # nœud international : 1852 m/h
    if "nombre_de_Froude" in essais:
        return essais["nombre_de_Froude"] * math.sqrt(G_PESANTEUR * donnees["dimensions"]["Lpp"])
    raise ValueError("[essais] : vitesse_essai_noeuds ou nombre_de_Froude exigé par l'extrapolation de la résistance")


def R_0_prime_effectif(donnees: dict) -> float:
    """R′₀ du navire selon la méthode déclarée dans [coque] (voir l'en-tête du module)."""
    coque = donnees["coque"]
    methode = coque.get("resistance")
    if methode is None:
        return float(coque["R_0_prime"])
    if isinstance(methode, dict):
        raise ValueError("[coque] resistance : courbe R′(U), pas de R′₀ unique (voir courbe_resistance)")
    if methode != "extrapolation_schoenherr":
        raise ValueError(f"[coque] resistance = « {methode} » inconnue")
    manquantes = [cle for cle in ("Lpp_essais_resistance", "vitesse_essais_resistance",
                                  "viscosite_essais_resistance", "viscosite_eau") if cle not in coque]
    if manquantes:
        raise ValueError(f"[coque] extrapolation de Schoenherr : il manque {manquantes}")
    Re_essais = (coque["vitesse_essais_resistance"] * coque["Lpp_essais_resistance"]
                 / coque["viscosite_essais_resistance"])
    Re = vitesse_essai(donnees) * donnees["dimensions"]["Lpp"] / coque["viscosite_eau"]
    return float(coque["R_0_prime"]) * coefficient_frottement_schoenherr(Re) / coefficient_frottement_schoenherr(Re_essais)


def courbe_resistance(donnees: dict) -> tuple[tuple[float, ...], tuple[float, ...]] | None:
    """Courbe R′(U) de [coque] resistance (voir l'en-tête du module) : (U en m/s, R′), vérifiée ; None sans courbe."""
    coque = donnees["coque"]
    courbe = coque.get("resistance")
    if not isinstance(courbe, dict):
        return None
    if set(courbe) != {"U_noeuds", "R_prime"}:
        raise ValueError(f"[coque] resistance : clés attendues U_noeuds et R_prime, lues {sorted(courbe)}")
    if "R_0_prime" in coque:
        raise ValueError("[coque] : R_0_prime et une courbe resistance ensemble ; garder la seule courbe R′(U)")
    U_noeuds, R_p = courbe["U_noeuds"], courbe["R_prime"]
    if not isinstance(U_noeuds, list) or not isinstance(R_p, list) or len(U_noeuds) != len(R_p) or len(R_p) < 2:
        raise ValueError("[coque] resistance : U_noeuds et R_prime, deux listes de même longueur, deux points au moins")
    U = tuple(float(x) * 1852.0 / 3600.0 for x in U_noeuds)       # nœud international : 1852 m/h
    R = tuple(float(x) for x in R_p)
    if not all(math.isfinite(x) for x in U + R) or not U[0] >= 0.0:
        raise ValueError("[coque] resistance : valeurs finies, vitesses positives ou nulles")
    if any(b <= a for a, b in zip(U, U[1:])):
        raise ValueError("[coque] resistance : U_noeuds doit être strictement croissant")
    if not all(x > 0.0 for x in R):
        raise ValueError("[coque] resistance : R_prime doit être strictement positif")
    return U, R


def interpoler_R_prime(U: float, U_table: tuple[float, ...], R_table: tuple[float, ...]) -> float:
    """R′(U) : linéaire entre les points, tenue aux valeurs extrêmes hors de la table ; un point de la table rend
    exactement sa valeur."""
    i = bisect.bisect_right(U_table, U)
    if i == 0:
        return R_table[0]
    if i == len(U_table):
        return R_table[-1]
    U0, U1 = U_table[i - 1], U_table[i]
    R0 = R_table[i - 1]
    return R0 + (U - U0) / (U1 - U0) * (R_table[i] - R0)


def lire_gite(donnees: dict) -> dict[str, float] | None:
    """Dérivées en φ de [coque.gite] (complétées de 0), ou None sans la section."""
    gite = donnees.get("coque", {}).get("gite")
    if gite is None:
        return None
    inconnues = sorted(set(gite) - set(COEFFICIENTS_GITE))
    if inconnues:
        raise ValueError(f"[coque.gite] : clé(s) inconnue(s) {inconnues} (clés permises : {list(COEFFICIENTS_GITE)})")
    return {cle: float(gite.get(cle, 0.0)) for cle in COEFFICIENTS_GITE}


def termes_gite(g: dict[str, float], v_p: float, r_p: float, phi: float) -> tuple[float, float, float]:
    """Termes en φ ajoutés à X′_H, Y′_H, N′_H (Okuda et al. 2019, éq. 9)."""
    p2 = phi * phi
    X = g["X_vphi_prime"] * v_p * phi + g["X_rphi_prime"] * r_p * phi + g["X_phiphi_prime"] * p2
    Y = (g["Y_phi_prime"] * phi + g["Y_vvphi_prime"] * v_p * v_p * phi + g["Y_vphiphi_prime"] * v_p * p2
         + g["Y_rrphi_prime"] * r_p * r_p * phi + g["Y_rphiphi_prime"] * r_p * p2)
    N = (g["N_phi_prime"] * phi + g["N_vvphi_prime"] * v_p * v_p * phi + g["N_vphiphi_prime"] * v_p * p2
         + g["N_rrphi_prime"] * r_p * r_p * phi + g["N_rphiphi_prime"] * r_p * p2)
    return X, Y, N


def coefficients_sans_dimension(c: dict[str, float], v_p: float, r_p: float,
                                R_0_prime: float | None = None) -> tuple[float, float, float]:
    """X′_H, Y′_H, N′_H du polynôme de l'article, pour v′_m = v_p et r′ = r_p ; R_0_prime, s'il est donné, remplace
    c["R_0_prime"] (courbe R′(U))."""
    R0 = c["R_0_prime"] if R_0_prime is None else R_0_prime
    v2, r2 = v_p * v_p, r_p * r_p
    X = (-R0 + c["X_vv_prime"] * v2 + c["X_vr_prime"] * v_p * r_p + c["X_rr_prime"] * r2
         + c["X_vvvv_prime"] * v2 * v2)
    Y = (c["Y_v_prime"] * v_p + c["Y_r_prime"] * r_p + c["Y_vvv_prime"] * v2 * v_p
         + c["Y_vvr_prime"] * v2 * r_p + c["Y_vrr_prime"] * v_p * r2 + c["Y_rrr_prime"] * r2 * r_p)
    N = (c["N_v_prime"] * v_p + c["N_r_prime"] * r_p + c["N_vvv_prime"] * v2 * v_p
         + c["N_vvr_prime"] * v2 * r_p + c["N_vrr_prime"] * v_p * r2 + c["N_rrr_prime"] * r2 * r_p)
    return X, Y, N


def corriger_petits_fonds(coefficients: dict[str, float], petits_fonds: dict | None
                          ) -> tuple[dict[str, float], float | None]:
    """(dérivées corrigées, facteur de C_D) d'après ctx["petits_fonds"] (J5, module petits_fonds) ; sans correction
    (eau profonde, poids nul) : le dictionnaire lui-même et None, aucune opération."""
    if petits_fonds is None or "coque" not in petits_fonds:
        return coefficients, None
    facteurs = petits_fonds["coque"]
    return ({cle: valeur * facteurs[cle] if cle in facteurs else valeur for cle, valeur in coefficients.items()},
            facteurs["C_D"])


class CoqueMMG(ModuleBase):
    """Module « coque » : efforts X_H, Y_H, N_H du MMG standard. Paramètres seulement dans `self` (§ 4.5)."""

    nom = "coque"
    variables = ()
    a_des_discrets = False

    def __init__(self, Lpp: float, d: float, coefficients: dict[str, float],
                 Fn_seuil: float = FN_SEUIL_DEFAUT, R_0_prime: float | None = None,
                 courbe_resistance: tuple[tuple[float, ...], tuple[float, ...]] | None = None,
                 basse_vitesse: dict[str, float] | None = None,
                 raccord: tuple[float, float, float, float] | None = None,
                 gite: dict[str, float] | None = None) -> None:
        """R_0_prime, s'il est donné, remplace celui de `coefficients` (R′₀ extrapolé au navire) ;
        courbe_resistance (U en m/s, R′), si elle est donnée, remplace R′₀ (alors ni lu ni exigé) ;
        basse_vitesse (C_D, C_rY, C_rN, k_A), s'il est donné, active le modèle unifié raccordé au MMG, avec
        raccord = (tan β1, tan β2, r1, r2) (défauts de RACCORD_DEFAUT si absent)."""
        if Lpp <= 0.0 or d <= 0.0 or Fn_seuil <= 0.0:
            raise ValueError("coque MMG : Lpp, d et Fn_seuil doivent être strictement positifs")
        if courbe_resistance is not None and R_0_prime is not None:
            raise ValueError("coque MMG : R_0_prime et courbe_resistance s'excluent")
        self.Lpp = float(Lpp)
        self.d = float(d)
        cles = COEFFICIENTS if courbe_resistance is None else tuple(c for c in COEFFICIENTS if c != "R_0_prime")
        self.coefficients = {cle: float(coefficients[cle]) for cle in cles}
        if R_0_prime is not None:
            self.coefficients["R_0_prime"] = float(R_0_prime)
        self.courbe_resistance = None
        if courbe_resistance is not None:
            U_table, R_table = (tuple(float(x) for x in t) for t in courbe_resistance)
            self.courbe_resistance = (U_table, R_table)
        self.U_seuil = Fn_seuil * math.sqrt(G_PESANTEUR * self.Lpp)
        # ½·Lpp·d : facteur commun des efforts, à multiplier par ρ (le moment prend un Lpp de plus).
        self._demi_L_d = 0.5 * self.Lpp * self.d
        self.basse_vitesse = None
        self.raccord = None
        if basse_vitesse is not None:
            self.basse_vitesse = {cle: float(basse_vitesse[cle]) for cle in COEFFICIENTS_BASSE_VITESSE}
            if raccord is None:
                raccord = (math.tan(math.radians(RACCORD_DEFAUT["beta1_deg"])),
                           math.tan(math.radians(RACCORD_DEFAUT["beta2_deg"])),
                           RACCORD_DEFAUT["r1_prime"], RACCORD_DEFAUT["r2_prime"])
            self.raccord = tuple(float(x) for x in raccord)
        self.gite = None if gite is None else {cle: float(gite.get(cle, 0.0)) for cle in COEFFICIENTS_GITE}

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        # ρ : celle de l'eau où se trouve le navire (env), comme pour tous les efforts. La masse et les masses
        # ajoutées restent calculées avec la ρ de navire.toml (navire.py) ; le banc d'essais passe un env de même ρ
        # que le navire pour retrouver exactement l'article.
        u_r, v_r, r = float(ctx["nu_r"][0]), float(ctx["nu_r"][1]), float(ctx["nu_r"][5])
        U2 = u_r * u_r + v_r * v_r
        U_ref = max(math.sqrt(U2), self.U_seuil)       # = U au-dessus du seuil basse vitesse
        v_p = v_r / U_ref
        r_p = r * self.Lpp / U_ref
        # J5 : petits fonds (facteurs publiés par le module petits_fonds, poids > 0 seulement) ; sinon les coefficients
        # eux-mêmes, mêmes opérations qu'en 0.9.0.
        petits_fonds = ctx.get("petits_fonds")
        coefficients, facteur_C_D = corriger_petits_fonds(self.coefficients, petits_fonds)
        if self.courbe_resistance is None:
            R_0 = self.coefficients["R_0_prime"]          # R′₀ effectif du navire (après extrapolation)
            if facteur_C_D is None:
                Xp, Yp, Np = coefficients_sans_dimension(coefficients, v_p, r_p)
            else:                                        # J5 : résistance en petits fonds (Lackenby)
                R_0 = R_0 * petits_fonds["resistance"]
                Xp, Yp, Np = coefficients_sans_dimension(coefficients, v_p, r_p, R_0)
        else:
            R_0 = interpoler_R_prime(math.sqrt(U2), *self.courbe_resistance)   # R′(U) de la courbe
            if facteur_C_D is not None:
                R_0 = R_0 * petits_fonds["resistance"]
            Xp, Yp, Np = coefficients_sans_dimension(coefficients, v_p, r_p, R_0)
        if self.gite is not None:                        # J3 : effet de la gîte (φ gelé à 0 en 3DDL : sauté)
            phi = 0.0 if etat is None else float(etat.eta[3])      # etat absent : efforts d'un navire droit
            if phi != 0.0:
                dX, dY, dN = termes_gite(self.gite, v_p, r_p, phi)
                Xp, Yp, Np = Xp + dX, Yp + dY, Np + dN
        q = env.masse_volumique_eau * self._demi_L_d * U2
        X_H, Y_H, N_H = q * Xp, q * Yp, q * self.Lpp * Np
        publication = {
            "X_H": X_H, "Y_H": Y_H, "N_H": N_H,
            "beta": math.atan2(-v_r, u_r),               # β = atan(−v_m/u), étendu à 360° par atan2
            "r_prime": r_p,
            "R_0_prime": R_0,
        }
        if self.basse_vitesse is not None:
            w = poids_raccord(u_r, v_r, r, self.Lpp, *self.raccord)
            publication["poids_mmg"] = w
            if w < 1.0:                                  # w = 1 : MMG seul, mêmes opérations que sans la section
                bv = self.basse_vitesse
                C_D = bv["C_D"] if facteur_C_D is None else bv["C_D"] * facteur_C_D
                X_U, Y_U, N_U = efforts_unifies(u_r, v_r, r, env.masse_volumique_eau, self.Lpp, self.d,
                                                coefficients, R_0, C_D, bv["C_rY"], bv["C_rN"], bv["k_A"])
                X_H = w * X_H + (1.0 - w) * X_U
                Y_H = w * Y_H + (1.0 - w) * Y_U
                N_H = w * N_H + (1.0 - w) * N_U
                publication.update(X_H=X_H, Y_H=Y_H, N_H=N_H, X_U=X_U, Y_U=Y_U, N_U=N_U)
        ctx["coque"] = publication
        return Efforts(X=X_H, Y=Y_H, N=N_H)


def creer(donnees: dict) -> CoqueMMG | None:
    """Module coque à partir d'un navire.toml lu ; None si [coque] est absente ou d'un autre modèle que le MMG.

    [coque] doit contenir les 17 coefficients de COEFFICIENTS (un coefficient non publié s'écrit
    explicitement, avec sa source ou la mention ESTIME). Clés facultatives : Fn_seuil_basse_vitesse ;
    resistance = "extrapolation_schoenherr" avec Lpp_essais_resistance, vitesse_essais_resistance,
    viscosite_essais_resistance et viscosite_eau (R′₀ alors extrapolé, voir l'en-tête du module) ;
    ou resistance = { U_noeuds = [...], R_prime = [...] } (courbe R′(U), qui remplace R_0_prime : 16 coefficients) ;
    section [coque.basse_vitesse] (modèle unifié raccordé, voir l'en-tête du module).
    """
    coque = donnees.get("coque")
    if not coque or coque.get("modele") != "MMG":
        return None
    courbe = courbe_resistance(donnees)
    exigees = COEFFICIENTS if courbe is None else tuple(c for c in COEFFICIENTS if c != "R_0_prime")
    manquants = [cle for cle in exigees if cle not in coque]
    if manquants:
        raise ValueError(f"[coque] MMG incomplète, il manque {manquants}")
    return CoqueMMG(
        Lpp=donnees["dimensions"]["Lpp"],
        d=donnees["dimensions"]["d"],
        coefficients=coque,
        Fn_seuil=coque.get("Fn_seuil_basse_vitesse", FN_SEUIL_DEFAUT),
        R_0_prime=R_0_prime_effectif(donnees) if courbe is None else None,
        courbe_resistance=courbe,
        basse_vitesse=lire_basse_vitesse(donnees),
        raccord=parametres_raccord(donnees),
        gite=lire_gite(donnees),
    )
