# ETDEL © 2026 — banc d'essais : valeurs cibles KVLCC2 (annexe A) et critères OMI MSC.137(76)
"""Valeurs de référence et critères de conformité, recopiés du cahier des charges (annexe A, § 5.13) et, pour le
ferry bi-hélice de 100 m de l'université d'Hiroshima (étape bi-hélice, 0.5.0), des publications de ses auteurs
(Okuda et al. 2019A, 2019S, 2021 ; détail plus bas, avec la page, le tableau ou la figure de chaque valeur).

Sources (KVLCC2) :
- Yasukawa H., Yoshimura Y. (2015), *Introduction of MMG standard method for ship maneuvering predictions*,
  J Mar Sci Technol 20:37–52, tableaux 4 à 7 (valeurs calculées), reprises à l'annexe A du cahier des charges.
- OMI, résolution MSC.137(76), *Standards for ship manoeuvrability* (2002), critères repris au § 5.13 ;
  notes explicatives MSC/Circ.1053.

Convention de signe (§ 4.7) : δ > 0 = barre à tribord. L'article place l'axe y sur tribord et z vers le bas ;
ses équations du safran (Y_R = −(1 + a_H)·F_N·cos δ, N_R = −(x_R + a_H·x_H)·F_N·cos δ, x_R et x_H < 0) donnent
N_R > 0, donc une abattée sur tribord, pour δ > 0 : même convention que la nôtre. « +10/+10 » désigne le zig-zag
dont la première barre est à tribord (+10°), « −10/−10 » celui dont la première barre est à bâbord.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Tolérances de reproduction des valeurs calculées publiées (§ 5.13, annexe A).
TOLERANCE_RELATIVE_INDICES = 0.03   # ±3 % sur A′_D et D′_T
TOLERANCE_ANGLES_DEG = 1.0          # ±1° sur les dépassements

# Annexe A (Yasukawa & Yoshimura 2015, tableaux 4 à 7). Clés : (essai, sens de la première barre).
#   essai : "avance" (A_D/Lpp), "diametre_tactique" (D_T/Lpp) pour la giration 35° ;
#           "zz10_1", "zz10_2", "zz20_1" : 1er et 2e dépassements (degrés) des zig-zag 10/10 et 20/20.
VALEURS_CIBLES: dict[str, dict[tuple[str, int], float]] = {
    "kvlcc2_l7": {
        ("avance", +1): 3.31, ("avance", -1): 3.26,
        ("diametre_tactique", +1): 3.36, ("diametre_tactique", -1): 3.26,
        ("zz10_1", +1): 5.2, ("zz10_2", +1): 15.8, ("zz20_1", +1): 10.9,
        ("zz10_1", -1): 7.6, ("zz10_2", -1): 10.2, ("zz20_1", -1): 14.5,
    },
    "kvlcc2": {
        ("avance", +1): 3.62, ("avance", -1): 3.56,
        ("diametre_tactique", +1): 3.71, ("diametre_tactique", -1): 3.59,
        ("zz10_1", +1): 5.8, ("zz10_2", +1): 20.5, ("zz20_1", +1): 11.8,
        ("zz10_1", -1): 8.8, ("zz10_2", -1): 12.6, ("zz20_1", -1): 16.1,
    },
}

# Essais libres de maquette, à titre d'information (annexe A) : l'écart est consigné, jamais corrigé.
ESSAIS_LIBRES: dict[str, dict[tuple[str, int], float]] = {
    "kvlcc2_l7": {("zz10_1", +1): 8.2, ("zz10_2", +1): 21.9},
}

# Remarques consignées avec les résultats (constats sur les conditions de l'article, sans retouche du modèle).
REMARQUES: dict[str, tuple[str, ...]] = {
    "kvlcc2": (
        "Article, sect. 5.1 et 5.3 : à l'échelle réelle, la résistance de coque est extrapolée en 3 dimensions à "
        "partir de la formule de frottement de Schoenherr, et le sillage en route droite vaut 0,35 ; les autres "
        "coefficients sont ceux de la maquette. La valeur de R′₀ à l'échelle réelle n'est pas chiffrée dans le texte.",
    ),
}


# --- Ferry bi-hélice de 100 m de l'université d'Hiroshima (étape bi-hélice, 0.5.0) --------------------------
# Sources (relues sur les PDF de J-STAGE, rendus en image le 27/10/2026) :
# - Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow Water Maneuvering
#   Simulation of a Twin-Screw Ship by the MMG-Based Equivalent Single Rudder Model. Conf. Proc. JASNAOE
#   32:479-484, DOI 10.14856/conf.32.0_479 : « 2021 » ci-dessous.
# - Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Effect of Propeller Rotation
#   Direction on Maneuverability of a Twin-Propeller and Twin-Rudder Ship. Conf. Proc. JASNAOE 28:511-516,
#   DOI 10.14856/conf.28.0_511 : « 2019S ».
# - Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Conf. Proc. JASNAOE 29:477-482,
#   DOI 10.14856/conf.29.0_477 : « 2019A » (K_T par bord, R′₀).
# - Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). J. Japan Inst. Navig. 125:209-219, texte p. 214 (courbes
#   du propulseur d'étrave d'un ferry de 155 m) : « Yasukawa 2011 ».
#
# Variantes du calcul des auteurs (2021, § 5.2) : « Cal.(1) » ne tient pas compte de la variation de a_H et x′_H
# avec l'angle de dérive ; « Cal.(2) » en tient compte (éq. 21 et 22). Pour les zig-zag, seul Cal.(2) est tracé
# (2021, § 5.3 : seuls les résultats avec la variation sont portés sur les figures). Le banc force la variante par
# la clé `variation_beta` du safran équivalent (contrat 0.5.0, § 1), sans toucher aux coefficients : `surcharges`
# ci-dessous.
#
# Les valeurs publiées ne portent que sur la première barre à tribord (+35°, +10/+10, +20/+20 : Fig. 7, 9 et 10,
# giration et premières embardées vers les y₀ > 0 et ψ > 0) ; les essais à bâbord sont faits sans cible.

@dataclass(frozen=True)
class ConditionsEssai:
    """Conditions d'essai publiées, imposées par le banc indépendamment de [essais] du navire.toml."""

    U0: float                   # m/s, vitesse d'approche (route droite établie, régime au point d'autopropulsion)
    source: str


NOEUD = 1852.0 / 3600.0         # m/s, exact

CONDITIONS_ESSAI: dict[str, ConditionsEssai] = {
    # 2021, § 4.2, p. 481 : en eau profonde, essais à U = 0,713 m/s, point de maquette de l'essai de vitesse à
    # n_P = 9,9 tr/s (8 nœuds au réel : 0,713·√33,333 = 4,116 m/s = 8,00 nœuds) ; essais libres à régime constant.
    "ferry_hiroshima_maquette": ConditionsEssai(
        0.713, "Okuda et al. 2021, § 4.2 (p. 481) : U = 0,713 m/s, n_P = 9,9 tr/s, eau profonde (8 nœuds au réel)"),
    # 2019S, § 3.2, p. 512 : vitesse de service de 15,6 nœuds au réel (1,39 m/s maquette, 19,0 tr/s en rotation
    # extérieure, h/d = 23,3).
    "ferry_hiroshima": ConditionsEssai(
        15.6 * NOEUD, "Okuda et al. 2019S, § 3.2 (p. 512) : vitesse de service 15,6 nœuds (maquette 1,39 m/s)"),
}

# Régime d'hélice publié au point d'essai (tr/s) : 2021, § 4.2 (p. 481) et Fig. 4 (n_P = 9,9 rps).
REGIME_PUBLIE: dict[str, float] = {"ferry_hiroshima_maquette": 9.9}


@dataclass(frozen=True)
class Variante:
    """Variante d'un calcul publié : réglages du modèle (sans toucher aux coefficients) et essais à faire."""

    libelle: str
    surcharges: tuple[tuple[str, object], ...]     # (clé de navire.toml, valeur), clé unique dans le fichier
    essais: tuple[str, ...]


VARIANTES: dict[str, dict[str, Variante]] = {
    "ferry_hiroshima_maquette": {
        "cal1": Variante("Cal.(1) : a_H et x′_H constants (2021, § 5.2)", (("variation_beta", False),),
                         ("autopropulsion", "giration")),
        "cal2": Variante("Cal.(2) : a_H et x′_H fonctions de |β| (2021, éq. 21 et 22)", (("variation_beta", True),),
                         ("autopropulsion", "giration", "zigzag", "lignes", "cout")),
    },
}

# 2021, Fig. 8 (A_D/L et D_T/L, eau profonde) et Fig. 11 (dépassements, eau profonde), relues sur l'image de la
# page 483 et 484 : barres noires Cal.(1), blanches Cal.(2), rouges Exp. (Fig. 8) ; noires Cal. = Cal.(2), rouges
# Exp. (Fig. 11). Tolérances : celles du critère J1 (±3 % et ±1°, contrat 0.5.0 § 3, lot V).
VALEURS_CIBLES["ferry_hiroshima_maquette/cal1"] = {
    ("avance", +1): 2.96, ("diametre_tactique", +1): 3.05,
}
VALEURS_CIBLES["ferry_hiroshima_maquette/cal2"] = {
    ("avance", +1): 2.98, ("diametre_tactique", +1): 3.11,
    ("zz10_1", +1): 3.5, ("zz10_2", +1): 4.5, ("zz20_1", +1): 9.6,
}
# Mesures (Exp.) des mêmes figures, faites dans le bassin à houle du FTI de 0,8 m de profondeur au plus
# (2021, § 4.1 : h/d ≤ 5,5), alors que les coefficients « eau profonde » viennent d'essais captifs à h/d = 23,3 :
# écarts consignés sans critère.
ESSAIS_LIBRES["ferry_hiroshima_maquette"] = {
    ("avance", +1): 3.05, ("diametre_tactique", +1): 2.96,
    ("zz10_1", +1): 5.5, ("zz10_2", +1): 7.9, ("zz20_1", +1): 12.1,
}
# 2019S, Tableaux 4 et 5 (p. 513 et 514), rotation extérieure des hélices (celle des essais de 2021, § 3),
# essais libres de maquette à 1,39 m/s et 19,0 tr/s, h/d = 23,3 : pour mémoire, comparés à l'échelle réelle à
# 15,6 nœuds (même nombre de Froude, Fn = 0,256 ; coefficients identifiés à Fn = 0,131).
ESSAIS_LIBRES["ferry_hiroshima"] = {
    ("avance", +1): 3.27, ("diametre_tactique", +1): 2.90,
    ("avance", -1): 3.23, ("diametre_tactique", -1): 2.80,
    ("zz10_1", +1): 8.6, ("zz10_1", -1): 8.7, ("zz20_1", +1): 20.1, ("zz20_1", -1): 19.2,
    ("zz10_2", +1): 11.0, ("zz10_2", -1): 10.7,
}
# Rotation intérieure, même tableau (approche à 1,44 m/s au même régime) : information seulement.
ESSAIS_LIBRES_ROTATION_INTERIEURE: dict[tuple[str, int], float] = {
    ("avance", +1): 3.32, ("diametre_tactique", +1): 2.91,
    ("avance", -1): 3.27, ("diametre_tactique", -1): 2.89,
    ("zz10_1", +1): 9.0, ("zz10_1", -1): 9.3, ("zz20_1", +1): 20.8, ("zz20_1", -1): 21.9,
    ("zz10_2", +1): 11.8, ("zz10_2", -1): 11.5,
}
SOURCES_ESSAIS_LIBRES: dict[str, str] = {
    "ferry_hiroshima_maquette": "Mesures Exp. d'Okuda et al. 2021, Fig. 8 et 11 (bassin de 0,8 m au plus, h/d ≤ 5,5)",
    "ferry_hiroshima": ("Essais libres de maquette d'Okuda et al. 2019S, Tableaux 4 et 5, rotation extérieure, "
                        "1,39 m/s (pour mémoire, même Fn)"),
}

REMARQUES["ferry_hiroshima_maquette"] = (
    "Jeu de coefficients B (Okuda et al. 2021, Tableau 3), complété selon le contrat 0.5.0 § 1 (R′₀ et K_T du jeu A, "
    "x′_P et x′_R estimés, l′_R = −0,800 estimé par les auteurs). Vitesse de barre 13,35 °/s : publiée pour les "
    "essais de 2019S seulement (§ 3.2), ESTIME pour ceux de 2021 ; les rampes de barre de la Fig. 9 de 2021 "
    "(≈ 0,75 s pour 10°) lui sont cohérentes.",
    "Les mesures Exp. de 2021 ont été faites à h/d ≤ 5,5 (bassin de 0,8 m), les coefficients en eau profonde à "
    "h/d = 23,3 : les auteurs sous-estiment eux-mêmes les dépassements de 2,0° à 3,4°.",
    "Valeurs imprimées contradictoires dans 2021, tranchées le 27/10/2026 par ce banc (giration +35°, Cal.(1) et "
    "Cal.(2)) : x′_Hβ = −0,1021 (Tableau 3) retenue plutôt que −1,021 (équation tracée sur la Fig. 4), car elle "
    "seule redonne l'écart Cal.(2) − Cal.(1) publié (Fig. 8 : +0,02 sur A_D/L et +0,06 sur D_T/L ; calculé +0,020 et "
    "+0,051, contre −0,016 et −0,021 avec −1,021), alors que la droite tracée et les points mesurés de la Fig. 4 "
    "passent par −0,69 à |β| = 10°, soit −1,021 par radian : le modèle reproduit le calcul des auteurs, pas "
    "forcément leur mesure. Y′_vvv = −1,712 retenue (ESTIME, faute de frappe probable pour le −0,1712 du Tableau 3, au "
    "vu du jeu A, −1,702, et de la Fig. 5 a) : D_T/L Cal.(2) +0,5 % contre −1,9 % avec −0,1712.",
)
REMARQUES["ferry_hiroshima"] = (
    "Échelle réelle (100 m) : R′₀ extrapolé par Schoenherr (ESTIME du navire.toml). Les essais de 2019S sont des "
    "essais libres de maquette, à 1,39 m/s (Fn = 0,256) alors que les coefficients sont identifiés à Fn = 0,131 : "
    "comparaison pour mémoire, sans critère.",
    "L'écart de D_T/L avec 2019S (+25 à +30 %) vient surtout de l'échelle, pas du nombre de Froude. À l'échelle "
    "réelle, R′₀ extrapolé par Schoenherr (0,0114 contre 0,0256) et sillage de la maquette conservé (ESTIME du "
    "navire.toml) allègent la charge des hélices (U/(n·D) = 0,859 contre 0,722) et le jet sur les safrans faiblit : "
    "à Fn égal, giration 35°, D_T/L = 3,64 au réel contre 3,16 sur la maquette (+15 %). Le nombre de Froude seul n'y "
    "est que pour +1 % (maquette : D_T/L = 3,13 à Fn = 0,131, 3,16 à Fn = 0,256) ; le reste est l'écart de la "
    "maquette du modèle aux essais libres à Fn = 0,256 (3,16 contre 2,90 tribord, +9 %). Calcul du 27/10/2026, modèle "
    "sans vent.",
)


# Données publiées du ferry dont se servent les contrôles bi-hélice (équilibre, N_P, propulseur d'étrave).
@dataclass(frozen=True)
class DonneesFerry:
    Lpp: float                  # m
    d: float                    # m
    volume: float               # m³, ∇
    x_G: float                  # m
    D_P: float                  # m
    y_P: float                  # m, ligne d'arbres tribord (> 0) ; bâbord en −y_P


DONNEES_FERRY: dict[str, DonneesFerry] = {
    # 2021, Tableau 1 et § 3 (entraxe des arbres 180 mm sur la maquette, y_P = 90 mm) ; réel = maquette × 33,333.
    "ferry_hiroshima_maquette": DonneesFerry(3.00, 0.1455, 0.1295, -0.071, 0.100, 0.090),
    "ferry_hiroshima": DonneesFerry(100.00, 4.85, 4796.5, -2.36, 3.33, 3.0),
}
T_P_FERRY = 0.105                        # 2021, Tableau 3, eau profonde
M_Y_PRIME_FERRY = 0.134                  # 2021, Tableau 3 (BEM, § 5.1)
J_Z_PRIME_FERRY = 0.008                  # 2021, Tableau 3 (BEM, § 5.1)
K_ZZ_FERRY = 0.25                        # 2021, § 5.1 : k_zz/L = 0,25
R0_PRIME_FERRY = 0.0256                  # 2019A, Tableau 3 (8 nœuds), repris par le contrat 0.5.0 § 1
K_T_TRIBORD = (0.4140, -0.3302, -0.1172)  # 2019A, à côté de la Fig. 4 : K_T1 = k0 + k1·J + k2·J²
K_T_BABORD = (0.4244, -0.3341, -0.1164)   # 2019A : K_T2
SILLAGE_JEU_B = (0.330, 0.350, -8.0)      # 2021, Tableau 3 : w_Pmax, β_Pmax, C0 (éq. 15)

# Propulseur d'étrave (contrat 0.5.0 § 1, note de recherche § 5).
# Choix d'ETDEL du 27/10/2026 (pas une valeur publiée) : 100 kN, ordre de grandeur de l'estimation (c) de navire.toml
# (102 à 117 kN) ; remplace 2,25 t = 22,06 kN (hypothèse (a) de la note, mise à l'échelle de la roue de maquette).
POUSSEE_ETRAVE_N = 100000.0
X_PRIME_ETRAVE = 0.40                    # CALCULÉ : S.S.9 (2019S, § 2) avec S.S.0 en PP arrière, S.S.10 en PP avant
# Yasukawa 2011, texte p. 214 : f_y = 0,25 et f_n = 0,55 à Fn = 0,1 ; −f_x ≈ 1,0 à Fn = 0,2 ; f_y = f_n = 1 et
# f_x = 0 à l'arrêt. Courbe complète ESTIME (contrat) : interpolation linéaire par morceaux entre ces points.
REDUCTION_ETRAVE = {"f_Y": ((0.0, 1.0), (0.1, 0.25)), "f_N": ((0.0, 1.0), (0.1, 0.55)),
                    "f_X": ((0.0, 0.0), (0.2, -1.0))}


def regime_equilibre_publie(U0: float, Lpp: float = 3.0, d: float = 0.1455, D_P: float = 0.100) -> float:
    """Régime n (tr/s) tel que (1 − t_P)·(T_bâbord + T_tribord) = R₀ à U₀, en route droite, d'après les seules
    valeurs publiées (contrat 0.5.0 § 1 : R′₀ et K_T par bord du jeu A, sillage du jeu B, t_P du jeu B).

    Route droite : β_P = 0, donc w_P = w_Pmax·exp(C0·β_Pmax²) = 0,1239 sur les deux bords (éq. 15 de 2021) ;
    J = U₀(1 − w_P)/(n·D_P) ; T_i = ρ·n²·D_P⁴·K_Ti(J) ; R₀ = ½ρ·Lpp·d·U₀²·R′₀ (ρ s'élimine). Racine par dichotomie.
    """
    w_max, beta_max, C0 = SILLAGE_JEU_B
    w = w_max * math.exp(C0 * beta_max ** 2)

    def residu(n: float) -> float:
        J = U0 * (1.0 - w) / (n * D_P)
        kt = sum(k[0] + k[1] * J + k[2] * J * J for k in (K_T_TRIBORD, K_T_BABORD))
        return (1.0 - T_P_FERRY) * n * n * D_P ** 4 * kt - 0.5 * Lpp * d * U0 * U0 * R0_PRIME_FERRY

    bas, haut = 0.2 * U0 / D_P, 50.0 * U0 / D_P
    for _ in range(200):
        milieu = 0.5 * (bas + haut)
        if residu(milieu) < 0.0:
            bas = milieu
        else:
            haut = milieu
    return 0.5 * (bas + haut)


def interpoler_reduction(courbe: str, Fn: float) -> float:
    """f_X, f_Y ou f_N du propulseur d'étrave à Fn, par interpolation linéaire entre les points de REDUCTION_ETRAVE
    (hors de l'intervalle publié : ValueError, le banc ne compare pas d'extrapolation)."""
    points = REDUCTION_ETRAVE[courbe]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= Fn <= x1:
            return y0 + (y1 - y0) * (Fn - x0) / (x1 - x0)
    raise ValueError(f"Fn = {Fn} hors des points publiés de {courbe}")

# Nom lisible de chaque grandeur.
LIBELLES = {
    "avance": "Avance A′_D = A/Lpp (giration 35°)",
    "diametre_tactique": "Diamètre tactique D′_T = D_T/Lpp (giration 35°)",
    "giration_initiale": "Giration initiale : distance pour 10° de cap (barre 10°), en Lpp",
    "zz10_1": "Zig-zag 10/10 : 1er dépassement (°)",
    "zz10_2": "Zig-zag 10/10 : 2e dépassement (°)",
    "zz20_1": "Zig-zag 20/20 : 1er dépassement (°)",
}

EST_UN_ANGLE = {"avance": False, "diametre_tactique": False, "giration_initiale": False,
                "zz10_1": True, "zz10_2": True, "zz20_1": True}


@dataclass(frozen=True)
class Verdict:
    """Résultat d'une comparaison : valeur obtenue, référence, écart, tolérance, conformité."""

    valeur: float | None
    reference: float
    ecart: float | None        # relatif (sans dimension) pour les indices, en degrés pour les angles
    tolerance: float
    angle: bool
    conforme: bool | None      # None : valeur non obtenue (essai interrompu, grandeur non atteinte)


def comparer_a_la_cible(grandeur: str, valeur: float | None, reference: float) -> Verdict:
    """Compare une valeur calculée à la valeur publiée : ±3 % pour les indices, ±1° pour les angles."""
    angle = EST_UN_ANGLE[grandeur]
    tolerance = TOLERANCE_ANGLES_DEG if angle else TOLERANCE_RELATIVE_INDICES
    if valeur is None:
        return Verdict(None, reference, None, tolerance, angle, None)
    ecart = valeur - reference if angle else (valeur - reference) / reference
    # Petite marge d'arrondi : une valeur publiée à 2 chiffres ne départage pas 3,0000 % de 3,0001 %.
    return Verdict(valeur, reference, ecart, tolerance, angle, abs(ecart) <= tolerance + 1e-12)


# --- Critères OMI MSC.137(76) (§ 5.13) ---------------------------------------------------------
def critere_omi(grandeur: str, L_sur_V: float) -> float:
    """Valeur maximale admise par MSC.137(76) ; L/V en secondes (L = Lpp en m, V = vitesse d'essai en m/s).

    Indices de giration et giration initiale en Lpp ; dépassements en degrés.
    """
    if grandeur == "avance":
        return 4.5
    if grandeur == "diametre_tactique":
        return 5.0
    if grandeur == "giration_initiale":
        return 2.5
    if grandeur == "zz10_1":
        if L_sur_V < 10.0:
            return 10.0
        if L_sur_V >= 30.0:
            return 20.0
        return 5.0 + 0.5 * L_sur_V
    if grandeur == "zz10_2":
        if L_sur_V < 10.0:
            return 25.0
        if L_sur_V >= 30.0:
            return 40.0
        return 17.5 + 0.75 * L_sur_V
    if grandeur == "zz20_1":
        return 25.0
    raise KeyError(grandeur)


def conforme_omi(grandeur: str, valeur: float | None, L_sur_V: float) -> bool | None:
    if valeur is None:
        return None
    return valeur <= critere_omi(grandeur, L_sur_V)


# Les critères OMI s'appliquent aux navires de 100 m et plus (MSC.137(76), application ; § 5.13).
LONGUEUR_MIN_OMI = 100.0


# --- Ferry classe E-Flexer, construit par estimation (étape 0.6.0) -------------------------------------------------
# Sources : fiche de construction du projet (document de travail, non publié ; « fiche » ci-dessous), qui cite et date
# ses sources ouvertes, et le contrat de l'étape (§ 3, lot V). Navire réel de référence : la version de 214,5 m de la
# ligne Calais–Douvres (Stena Estrid pour les essais, Côte d'Opale pour les trois propulseurs d'étrave) ; ces noms ne
# figurent qu'ici, en commentaire. Aucune valeur calculée publiée n'existe pour ce navire : les essais E1 à E8 sont des
# essais de plausibilité, et seuls les critères OMI MSC.137(76) sont des critères réglementaires.
#
# Vitesse d'essai : 22,4 nœuds au tirant d'eau de conception de 6,4 m (site NI Ferry, fiche de Stena Estrid ; fiche
# § 1.1 et § 3.9, statut S).
CONDITIONS_ESSAI["ferry_eflexer"] = ConditionsEssai(
    22.4 * NOEUD, "22,4 nœuds aux essais au tirant d'eau de conception de 6,4 m (site NI Ferry ; fiche de construction "
                  "§ 3.9)")

# Navires essayés sur le modèle complet (vent compris, air calme) : aucune valeur calculée publiée à reproduire, les
# critères portent sur le navire réel (OMI, vitesse aux essais en mer).
MODELE_COMPLET: set[str] = {"ferry_eflexer"}

# Puissance : 2 moteurs de 12 600 kW, 25 200 kW au total (fiche § 3.6, S : Cruise Ship Industry 13/01/2020, Riviera
# 21/02/2020 ; NI Ferry pour le total). Comparée à la puissance absorbée par l'hélice, 2π·n·Q, que le modèle prend égale
# à celle du moteur (rendement de la transmission égal à 1, ESTIME du navire.toml, [machine]) : la puissance du moteur
# est sous-estimée d'au moins 1 % (η_S = 0,99 de la ligne d'arbres, Holtrop & Mennen 1982, p. 169 ; réducteur non
# compté).
PUISSANCE_MAX_LIGNE_EFLEXER = 12_600e3      # W
PUISSANCE_MAX_TOTALE_EFLEXER = 25_200e3     # W
# E1 (contrat § 3) : 22,4 nœuds à 85–90 % de 25 200 kW sur deux lignes (fraction ESTIME, doc 90 § 15, J5 : « à défaut
# 85 à 90 % de la puissance maximale continue »), tolérance ±0,3 nœud sur la vitesse.
E1_VITESSE_NOEUDS = 22.4
E1_FRACTIONS_PUISSANCE = (0.85, 0.90)
E1_TOLERANCE_NOEUDS = 0.3
# E2 (contrat § 3 ; fiche § 1.1 et § 5) : une ligne, l'autre en drapeau : 18 nœuds en exploitation (NI Ferry, page de
# synthèse de la classe) et 18,5 nœuds atteints aux essais sur un moteur (Cruise Ship Industry, 13/01/2020, propos du
# chef de projet de l'armateur) ; sans dépasser 12 600 kW. Hélice en drapeau sans traînée (ESTIME de la fiche § 4.2) :
# biais vers le haut de la vitesse, à garder en tête devant le haut de la fourchette.
E2_VITESSE_NOEUDS = (18.0, 18.5)
# E3 (fiche § 5) : bande plausible A_D/L et D_T/L ≈ 3 à 3,5 (ESTIME d'après les ferries bi-hélice publiés : Okuda et al.
# 2021, Fig. 8), consignée, pas un critère dur.
E3_BANDE_GIRATION = (3.0, 3.5)
# E8 (contrat § 3 ; fiche § 3.8 et § 5) : Y/Y₀ ≈ 0,25 et N/N₀ ≈ 0,55 à Fn = 0,1 (Yasukawa et al. 2011, texte p. 214,
# ferry bi-hélice de 155 m) : mêmes points que REDUCTION_ETRAVE.
E8_FROUDE = 0.1
E8_TOLERANCE = 0.01
# Vitesses de la fiche (§ 5, E8) pour la consignation : 4, 6 et 8,7 nœuds.
E8_VITESSES_NOEUDS = (4.0, 6.0)

REMARQUES["ferry_eflexer"] = (
    "Navire construit par estimation (fiche de construction du projet) : aucun essai de manœuvre publié ; les essais "
    "sont des essais de plausibilité, les critères OMI MSC.137(76) seuls sont réglementaires. Calage permis sur les "
    "seuls paramètres ESTIME nommés (fiche § 6.7 : R(U), τ_eff du volet, T_B0 des propulseurs, C_D, α_s), consigné "
    "avec l'essai cible ; jamais sur une valeur publiée du ferry de référence.",
    "Hélice en drapeau : K_T = K_Q = 0, traînée négligée (ESTIME, fiche § 4.2) : la vitesse sur une seule ligne est "
    "biaisée vers le haut.",
    "E7 (évitage sur place) : les modèles de ce type surestiment le pivotement (Takenaka et al. 2024 : vitesse de "
    "giration calculée environ deux fois la mesure, pivotement de 0,5 à 1 L mesuré contre près de 2 L calculé) ; "
    "grandeurs consignées pour le jugement d'ETDEL.",
)

# --- Série B de Wageningen : valeurs publiées (contrôle du module de l'hélice à pas variable) ---------------------
# Retrouvées par l'agent validation dans des documents ouverts, indépendamment des coefficients transcrits par le module
# (Oosterveld & van Oossanen 1975, coefficients de Barnitsas et al. 1981, Re = 2·10⁶).
#
# (a) Triet P.M., Thien P.Q., Hieu N.K. (2018). CFD simulation for the Wageningen B-Series propeller characteristics in
#     open-water condition using k-epsilon turbulence model. Science & Technology Development Journal – Engineering
#     and Technology 1(1):35-42 (VNU-HCM, accès libre). Tableaux VI et VII, colonnes « KT (exp) » et « KQ (exp) » :
#     valeurs de la série B tirées de Barnitsas et al. 1981 (leur réf. [7]) pour l'hélice B3-45 de l'article (Z = 3,
#     AE/A0 = 0,45, § 2.2). Le texte annonce P/D = 0,70 « at r/R = 0,75 » ; les valeurs tabulées sont celles de la série
#     à P/D = 0,68 (identification de l'agent validation, 27/10/2026 : à P/D = 0,68, écart quadratique moyen 0,01 % sur
#     K_T de J = 0,1 à 0,6 et K_Q à l'arrondi près ; à P/D = 0,70, +3,5 % à +12,6 % sur K_T). Points retenus : J ≤ 0,6
#     (K_T ≥ 0,068 ; au-delà, K_T tend vers 0 et l'arrondi à 4 décimales dépasse 1 %).
SERIE_B_TRIET_2018 = {
    "Z": 3, "AE_A0": 0.45, "P_D": 0.68,
    "K_T": {0.1: 0.2390, 0.2: 0.2101, 0.3: 0.1782, 0.4: 0.1437, 0.5: 0.1069, 0.6: 0.0682},
    "K_Q": {0.1: 0.0254, 0.2: 0.0228, 0.3: 0.0201, 0.4: 0.0170, 0.5: 0.0138, 0.6: 0.0102},
}
# (b) MIT OpenCourseWare 2.611 Marine Power and Propulsion (automne 2006), notes « Using KT and KQ for design »
#     (12/09/2006), p. 1 à 7, B5-75 (Z = 5, AE/A0 = 0,75), P/D = 1,0, polynômes à Re = 2·10⁶ : la charge
#     K_T/J² = 0,544 (diamètre donné) coupe la courbe K_T(J) à J = 0,64, rendement η₀ = 0,61 (p. 2 et 5) ; la charge
#     K_T/J⁴ = 0,544 (régime donné) la coupe à J = 0,74, η₀ = 0,67 (p. 7). Valeurs imprimées à deux décimales.
SERIE_B_MIT_2006 = {
    "Z": 5, "AE_A0": 0.75, "P_D": 1.0,
    "intersections": ((0.544, 2, 0.64, 0.61), (0.544, 4, 0.74, 0.67)),   # (constante, puissance de J, J, η₀)
}
SERIE_B_TOLERANCE_RELATIVE = 0.01      # contrat § 3 : « à 1 % près »
SERIE_B_TOLERANCE_DEUX_DECIMALES = 0.005 + 1e-9   # valeur imprimée à deux décimales : arrondi


# --- Jalon J4 : marche arrière, quatre quadrants, basse vitesse, machine (essais E4-1 à E4-12) ----------------------
# Source de travail : note de construction du jalon (document non publié, « note J4 » ci-dessous), § 4 à 7, qui cite et
# date ses sources ; les valeurs reprises ici sont celles que la note a LUES ou DÉDUITES de sources ouvertes (page,
# tableau ou figure rappelés), et les tolérances qu'elle propose. Les valeurs ESTIMÉES par la note sont marquées ESTIME.
#
# Critère OMI (MSC.137(76), § 5.2.3) : course de l'arrêt « en arrière toute » (track reach) au plus 15 L ;
# l'Administration peut l'étendre pour un navire de grand déplacement, sans jamais dépasser 20 L.
COURSE_ARRET_MAX_L = 15.0
COURSE_ARRET_MAX_GRAND_DEPLACEMENT_L = 20.0
# ESTIME du banc, sans source : ni MSC.137(76) ni le § 5.13 ne chiffrent le « grand déplacement » (laissé à
# l'Administration) ; seuil des navires estimés (E4-15), en tonnes.
GRAND_DEPLACEMENT_T = 100_000.0
# MSC/Circ.1053, appendice 3 : course S/L = A·ln(1 + B) + C ; A (tableau A3-1) : ferry 8 à 9, VLCC 14 à 16 ; B
# (tableau A3-2), diesel : 0,6 à 1,0 ; C = V·t/(2L), moitié de la distance parcourue pendant l'établissement de la
# poussée arrière (définition retrouvée par la note J4, § 1.2 : elle redonne le tableau A3-3, 2,31 / 1,16 / 0,77).
CIRC1053_A = {"ferry": (8.0, 9.0), "vlcc": (14.0, 16.0)}
CIRC1053_B_DIESEL = (0.6, 1.0)


def fourchette_circ1053(type_navire: str, V: float, t: float, L: float) -> tuple[float, float]:
    """Course d'arrêt indicative (en L) de MSC/Circ.1053, appendice 3, pour une vitesse d'approche V (m/s) et un délai
    d'établissement de la poussée arrière t (s)."""
    C = V * t / (2.0 * L)
    (a_bas, a_haut), (b_bas, b_haut) = CIRC1053_A[type_navire], CIRC1053_B_DIESEL
    return a_bas * math.log(1.0 + b_bas) + C, a_haut * math.log(1.0 + b_haut) + C


# E4-4 : arrêt en crash du ferry de 100 m, maquette 1/33,333 en eau profonde h/d = 23,3, barre 0 (Okuda et al. 2019S,
# Tableau 6 et Fig. 6, p. 515). Rotation extérieure : approche 1,39 m/s à 19,0 tr/s, hélices à −15,2 tr/s (80 %) ;
# x_s/L = 5,28 ; y_s/L = −0,07 ; t_s = 18,7 s. Rotation intérieure (information : le modèle n'en a pas de variante) :
# 1,44 m/s ; 5,93 ; −0,21 ; 20,1 s. Loi de régime lue sur la Fig. 6 (note J4 § 4.3) : régime constant jusqu'à 0,7 s,
# puis décroissance linéaire de 2,5 tr/s par seconde jusqu'à −15,2 tr/s (zéro vers 8,3 s, −15,2 vers 14,5 s ; lecture
# ±0,3 s). Tolérance (§ 5.13) : ±10 % sur x_s, y_s et t_s.
E4_4_APPROCHE = 1.39            # m/s
E4_4_REGIME_AVANT = 19.0        # tr/s
E4_4_REGIME_ARRIERE = -15.2     # tr/s
E4_4_DELAI = 0.7                # s
E4_4_PENTE = -2.5               # tr/s par seconde
E4_4_CIBLES = {"x_s/L": 5.28, "y_s/L": -0.07, "t_s": 18.7}
E4_4_CIBLES_INTERIEURE = {"approche": 1.44, "x_s/L": 5.93, "y_s/L": -0.21, "t_s": 20.1}
E4_4_TOLERANCE = 0.10


def regime_okuda(t: float, n_avant: float = E4_4_REGIME_AVANT, n_arriere: float = E4_4_REGIME_ARRIERE,
                 delai: float = E4_4_DELAI, pente: float = E4_4_PENTE) -> float:
    """Régime d'hélice (tr/s) de l'essai d'arrêt d'Okuda et al. 2019S (Fig. 6), t en s depuis l'ordre."""
    if t <= delai:
        return n_avant
    return max(n_arriere, n_avant + pente * (t - delai))


# E4-5 : arrêt d'urgence du KVLCC2 au réel depuis 15,5 nœuds (vitesse d'essai de l'annexe A), barre 0, ordre « En arrière
# toute » : 68,7 tr/min (note J4 § 4.2, DÉDUIT : 90 % du régime MCR spécifié de 76,3 tr/min, MAN fig. 16.01.08a).
# Abattée sur tribord en arrière (hélice à droite : Tanaka et Hori 2015, Wang et al. 2018, Kitagawa et al. 2015).
E4_5_VITESSE_NOEUDS = 15.5
KVLCC2_REGIME_MCR_TR_MIN = 76.3           # ESTIME (navire.toml du KVLCC2, repris par la note J4 § 4.2)
KVLCC2_ARRIERE_TOUTE_TR_MIN = 68.7        # DÉDUIT, note J4 § 4.2 et § 6.1
KVLCC2_CRANS_ARRIERE_TR_MIN = (26.0, 38.0, 52.0, 68.7)   # ESTIME, note J4 § 6.1 (défaut de la question 2)
# Délai t de la formule de Circ.1053 : temps de l'ordre jusqu'à ce que le régime réel atteigne cette fraction du régime
# arrière ordonné (convention du banc, ESTIME : poussée arrière « établie »).
FRACTION_ARRIERE_ETABLIE = 0.9

# E4-6 : arrêt de la maquette du KVLCC2 (essai libre du NMRI, Tsukada et al. 2017, repris par Wang et al. 2018, figure
# de trajectoire lue par la note J4 § 7) : maquette de 2,91 m, 0,4905 m/s, hélice à −10,36 tr/s : X/L ≈ 4,05,
# Y/L ≈ +0,70. Transposé à la maquette L7 en similitude de Froude (0,761 m/s, −6,68 tr/s pour 7 m). Tolérance ±15 %
# (lecture de figure ; effet d'échelle de la résistance non corrigé). Inversion du régime immédiate (ESTIME du banc :
# loi de régime de l'essai libre non publiée dans la note).
E4_6_LONGUEUR_ESSAI = 2.91
E4_6_VITESSE_ESSAI = 0.4905
E4_6_REGIME_ESSAI = -10.36
E4_6_CIBLES = {"X/L": 4.05, "Y/L": 0.70}
E4_6_TOLERANCE = 0.15

# E4-7 : arrêt d'urgence de l'E-Flexer, pas tout en arrière : −1,0 × P_D_max (0.13.1, observation ETDEL : pas de 0 à
# 100 % dans les deux sens en mode manœuvre ; −0,62 en J4), depuis la vitesse d'essai ; fourchette Circ.1053 « ferry ».
EFLEXER_PAS_ARRIERE = -1.0
E4_7_Y_MAX = 0.3                # |y_s|/L, ESTIME du banc (symétrie : déviation faible)

# E4-8 : machine du KVLCC2 (note J4 § 4.2 et § 7). Tolérance ±10 % sur les durées.
E4_8_TOLERANCE = 0.10
E4_8_CHUTE_MOULINET_S = 6.0     # ESTIME (6S70MC de Mournianakis 2015 : 91 → 43 tr/min en 6 s environ)
E4_8_FRACTION_CHUTE = 0.9       # convention du banc : 90 % de la chute du régime vers le moulinet
E4_8_MOULINET_TR_MIN = 37.0     # DÉDUIT (note J4 § 1.2 : K_Q = 0 vers J = 0,85 à 15,5 nœuds)
E4_8_LANCEMENTS_MIN = 12        # IACS UR M61 Rev.3, § M61.1.5 (moteur réversible), alternés avant et arrière
E4_8_PRESSION_MAX_BAR = 30.0    # LU : MAN S80MC-C8.2, § 6.03
E4_8_PRESSION_MIN_BAR = 10.0    # ESTIME (note J4 § 4.2) : lancement refusé dessous
E4_8_ALARME_BAR = 15.0          # ESTIME (note J4 § 4.2)
E4_8_COMPRESSEURS_BAR = (25.0, 30.0)   # ESTIME : marche, arrêt
E4_8_RECHARGE_S = {2: 30.0 * 60.0, 1: 60.0 * 60.0}   # DÉDUIT : 15 → 30 bar, 720 m³/h pour 24 m³ (deux, un)
E4_8_ARRIERE_MIN_TR_MIN = 0.70 * KVLCC2_REGIME_MCR_TR_MIN   # IACS UR M25 Rev.3 : 53,4 tr/min
E4_8_MONTEE_90_100_S = 30.0 * 60.0     # LU : MAN fig. 16.01.08a, environ 30 min de 90 à 100 % du régime
E4_8_FRACTION_MONTEE = 0.995           # convention du banc : 100 % « atteint » à 0,5 % près
E4_8_REGIME_LANCEMENT_TR_MIN = 26.0    # cran le plus lent (note J4 § 6.1, symétrique des crans avant)

# E4-17 : deux-temps réversible à hélice à pas fixe, consigne de régime par plage (décisions d'ETDEL du 17/11/2026,
# docs/10_physique.md, question ouverte 8), d'après WinGD, Marine Installation Manual RT-flex58T-E (2020-06) et
# RT-flex50DF (2020-07), § 5.4.2, tableau 5-2 (pas fixe) et figure 5-5 (mêmes crans en arrière) ; note
# docs/recherches/rtflex_manoeuvre.md. Fractions du régime MCR spécifié (CMCR du manuel, défaut de la question 8).
# Plages de montée (bas, haut, temps en s, nom) : LU, Half 45–55 % en 0,1 min ; Full de manœuvre 60–70 % en 0,5 min ;
# 55–60 %, que le tableau ne couvre pas : pente de Full, soit 15 s (défaut de la question 8).
E4_17_PLAGES = ((0.45, 0.55, 6.0, "Half"), (0.55, 0.60, 15.0, "hors tableau, pente de Full"),
                (0.60, 0.70, 30.0, "Full de manœuvre"))
# LU : Dead slow 25–35 % et Slow 35–45 %, temps 0. Le tableau donne ses temps à 0,1 min près : « 0 » veut dire moins de
# 0,05 min, soit 3 s. En descente vers le cran le plus lent (34,1 % sur les sept navires), plage 45 → 35 %.
E4_17_SANS_ATTENTE = (0.25, 0.45)
E4_17_SANS_ATTENTE_DESCENTE = (0.35, 0.45)
E4_17_SANS_ATTENTE_MAX_S = 3.0
E4_17_RAPPORT_DESCENTE = 0.5     # LU (§ 5.4.2) : une baisse de charge peut se faire en moitié moins de temps
E4_17_DEBUT_PROGRAMME = 0.70     # décision d'ETDEL du 17/11/2026 (question 8) ; manuel : au-dessus de Full de manœuvre
# Programme de charge (décision d'ETDEL du 17/11/2026, question 8) : celui du RT-flex58T-E, tableau 5-2, LU : Full
# (70 %) → Full sea 1 (92 %) en 15 min, puis → Full sea 2 (100 %) en 32 min ; en baisse au-dessus de 70 %, le même à
# l'envers en moitié moins de temps (E4_17_RAPPORT_DESCENTE). Cran : (bas, haut, temps en s, nom).
E4_17_PROGRAMME = ((0.70, 0.92, 900.0, "Full → Full sea 1"), (0.92, 1.00, 1920.0, "Full sea 1 → Full sea 2"))
# Part mesurée de chaque cran, (bas, haut) en montée (True) et en descente (False), temps attendu au prorata (programme
# linéaire en régime dans un cran, ESTIME du banc) : en montée, 100 % « atteint » à 0,5 % près (convention d'E4-8) ;
# en descente, depuis 96 %, sous le départ des sept navires établis à la vitesse d'essai (96,8 à 97,6 %, relevé E4-17).
E4_17_PROGRAMME_MESURE = {True: ((0.70, 0.92), (0.92, E4_8_FRACTION_MONTEE)), False: ((0.70, 0.92), (0.92, 0.96))}
E4_17_ECART_FIN = 1.0 - E4_8_FRACTION_MONTEE   # arrière : sommet de la consigne « atteint » à 0,5 point près
E4_17_TOLERANCE = E4_8_TOLERANCE  # ±10 % sur les durées, convention du banc pour la machine (E4-8)
E4_17_NIVEAUX_SUIVI = (0.55, 0.70)   # relevés du retard du régime réel (haut de Half et de Full de manœuvre)
# Durées des manœuvres (ESTIME du banc) : montée, lancement et plages de manœuvre (environ 1 min) plus le programme
# (47 min) et 2 min de marge ; descente, programme à l'envers depuis 97,6 % au plus (environ 19 min) plus les plages
# et 3 min de marge, aussi en arrière si la règle y joue ; arrière tenu 5 min avant la descente.
E4_17_MONTEE_DUREE_S = 50 * 60.0
E4_17_DESCENTE_DUREE_S = 22 * 60.0
E4_17_ARRIERE_TENUE_S = 300.0

# E4-18 : quatre-temps à pas variable, mode combiné, programme de charge. Caterpillar/MaK, VM 43 C Project Guide –
# Propulsion, 08.2012, § 2.4 (tableau, exemple 16 M 43 C, combinateur, LU par la recherche du 23/11/2026, journal
# mak_courbe_charge ; unité non imprimée, secondes supposées) : montée normale 1 → 2 en 50 s, 2 → 5 en 180 s ; urgence
# 1 → 5 en 50 s ; descente normale 5 → 1 en 30 s. Charges des points (fractions de la puissance maximale), ESTIME de la
# recherche (étiquettes lues contre les graduations, ± 5 %) : point 1 ≈ 10 % (guide M 43 C 08.2012, même tableau),
# point 2 ≈ 52 %, point 5 = 100 %. Entre deux points, programme supposé linéaire en charge (ESTIME du banc).
E4_18_POINTS = (0.10, 0.52, 1.0)
E4_18_MONTEE_S = (50.0, 180.0)
# Premier palier (point 2) : temps de l'ordre au Stop jusqu'à la puissance réelle ≥ palier du programme de la fiche (0,50).
# Source du temps : Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 p. 10, combinateur 1 → 2 en 50
# (unité non imprimée, secondes supposées). Points 1 (≈ 60 % du régime, ≈ 5 % de puissance) et 2 (≈ 95 %, 51–53 %) :
# ESTIME, lus sur la figure, non cotés (journal mak_relecture). Bande ±10 % (E4-8), à confirmer par ETDEL :
# ESTIME : ±10 % = écart relatif entre les 45 s du guide M 43 C et les 50 s du guide VM 43 C 08.2012 § 2.4 (même famille de
# moteurs) ; aucune tolérance publiée par MaK.
E4_18_PALIER = 0.50
E4_18_PALIER_S = 50.0
E4_18_URGENCE_S = 50.0
E4_18_DESCENTE_S = 30.0
# Parts mesurées, strictement dans un segment (ESTIME du banc) : l'enveloppe part au-dessus du point 1 (relevé : 0,24 à
# 0,27 au Stop, 0,18 au-dessus de la charge réelle, cause non établie) et n'atteint le point 5 qu'à la fin ; temps au
# prorata. Le temps de bout en bout depuis le Stop n'est pas jugé ici (journal de validation du 23/11/2026).
E4_18_MESURE_MONTEE = ((0.35, 0.48), (0.60, 0.90))
E4_18_MESURE_URGENCE = (0.70, 0.95)   # haut ramené sous l'enveloppe au lâcher du limiteur (−0,02), voir quatre_temps
# Descente 5 → 1 appliquée à la course du pas (ESTIME du banc : les points 5 et 1 sont le pas maximal et le pas nul du
# combinateur) ; part mesurée de 0,9 à 0,1 de P_D_max (approche des butées écartée).
E4_18_MESURE_DESCENTE = (0.90, 0.10)
E4_18_TOLERANCE = E4_8_TOLERANCE   # ±10 % sur les durées, convention du banc pour la machine (E4-8) ; ESTIME, méthode ci-dessus (45 s contre 50 s)
# « Le pas ne recule pas » (défaut relevé le 17/11/2026 : 0,40 → 0,28 en 5 s, coup de fouet Stop → En avant toute) :
# plus grande baisse du pas sous son maximum atteint, au plus 0,01 de P_D_max (ESTIME du banc : l'écart transitoire de
# 1 % admis pour le combinateur, E4_10_ECART_TRANSITOIRE_COMBINE).
E4_18_RECUL_MAX = 0.01
E4_18_DUREE_MONTEE_S = 400.0    # ESTIME du banc : 50 + 180 s de programme, plus la fin de la course du pas

# E4-19 : limiteur de charge à grand J (§ 5.4), E-Flexer en mode combiné, navire libre. Séquence de la recette A1 du
# 28/11/2026, point 5 (défaut 5-a, journal recette_a1) : depuis le Stop établi, En avant toute (cran 0,942 du
# [transmetteur]) à t = 0, Demi en avant (cran 0,381) à 360 s, Stop à 480 s, fin à 560 s (ordres de la recette à 40,28 ;
# 400,3 ; 520,3 s, fin à 600 s).
E4_19_INSTANTS_S = (360.0, 480.0, 560.0)
# Grille propre au banc pour dire si un pas de [0, pas visé] est admis (2π·n·Q ≤ puissance admise, § 5.4) : 201 points,
# pas de grille ≤ 0,005 de P_D_max (ESTIME du banc : plus fine que tout intervalle admis observé, 0,31 à 0,71 au p5).
E4_19_POINTS_GRILLE = 201
# Égalité du pas limite et du pas réel quand aucun pas n'est admis (critère 2) : 1e-9 de P_D_max (ESTIME du banc :
# arrondi de calcul, la loi demande l'égalité).
E4_19_EGALITE_PAS = 1e-9
E4_18_DUREE_URGENCE_S = 120.0   # ESTIME du banc : urgence en 50 s, inversion du pas comprise
E4_18_DUREE_DESCENTE_S = 60.0   # ESTIME du banc : descente en 30 s, deux fois

# E4-10 : pas variable de l'E-Flexer. Tolérance ±10 %.
# § 5.13 et § 5.4 (décision ETDEL du 11/11/2026 : c'est le pas qui cède à la charge, le régime reste ; mêmes règles en avant
# et en arrière) : navire libre, mode manœuvre, En avant toute établi → En arrière toute, puis En arrière toute établi →
# En avant toute ; le pas suit l'ordre à la vitesse de la fiche tant que le limiteur de charge ne le borne pas, et atteint
# ±P_D_max en marche établie à 0,98 près (pas arrière −1,0 : mesure ETDEL ; +0,986 en avant admis, décision d'ETDEL du 11/11/2026).
EFLEXER_VITESSE_PAS_P_D_S = 0.08       # § 5.4 : vitesse de variation du pas de l'E-Flexer (ESTIME de la fiche)
FRACTION_BUTEE = 0.98                  # § 5.13 : pas en marche établie, |pas| ≥ 0,98 de P_D_max (« environ 100 % », ETDEL)
E4_10_ETABLISSEMENT_S = 900.0          # ESTIME du banc : chaque marche (avant toute, arrière toute, avant toute) tenue 15 min
# ESTIME du banc : le pas est « borné » quand il est à moins de 0,05 (fraction de P_D_max) de la borne du limiteur vers
# laquelle il va ; la même marge écarte l'approche de l'ordre, où le servomoteur ralentit (fin de rampe).
E4_10_MARGE_BORNE = 0.05
# Symétrie des deux sens (temps du pas et bornes atteintes) : ±10 %, la tolérance d'E4-10. Le limiteur borne le pas selon
# le coefficient d'avance, donc selon la vitesse du navire, qui n'évolue pas de même en avant et en arrière : la résistance
# de coque en arrière diffère (§ 5.3, k_A ESTIME) et aucune mesure ne la fixe (ESTIME du banc).
E4_10_SYMETRIE = 0.10
# Décharge normale du mode combiné : MaK VM 43 C Propulsion 08.2012 § 2.4, descente normale 5 → 1 en 30 s (LU), le
# moteur de l'E-Flexer, à la place des 15 s de Wärtsilä 46F § 2.2.1 ; appliquée à la course du pas (ESTIME du banc).
E4_10_DECHARGE_MIN_S = 30.0
E4_10_REGIME_MIN_COMBINE = 0.70        # LU : MaK VM 43 C, § 4
E4_10_ECART_MANOEUVRE = 0.10           # IACS UR M3, prise comme cible de réglage (note J4 § 4.2)
E4_10_RETOUR_MANOEUVRE_S = 5.0
E4_10_TOLERANCE = 0.10
# Vitesse imposée de la décharge normale (E4-10, modes) : au-dessus de la vitesse d'essai (22,4 nœuds), où la régulation de charge
# laisse le pas à la butée avant (à 22,4 nœuds le pas établi est 0,973 : P_D_max absorbe 100 % de la puissance vers
# 23,4 nœuds, la ligne n'en rend que 98 %, frottement compris). Relevé du 28/10/2026.
E4_10_VITESSE_EN_ROUTE_NOEUDS = 24.0
# Écart transitoire admis sous le régime minimal du combinateur : 1 % du nominal (bande de retour de l'essai du mode
# manœuvre, IACS UR M3 prise comme cible). Relevé du 28/10/2026 : 69,15 % pendant la montée du pas de 0 à 0,671 au
# levier 0,3 (transitoire du régulateur de régime, non une surcharge) ; retour à 70,00 % ensuite.
E4_10_ECART_TRANSITOIRE_COMBINE = 0.01

# E4-11 : marche arrière en route libre ; ferry d'Hiroshima en arrière toute : 80 % d'En avant toute (168,37 tr/min),
# soit 134,7 tr/min (note J4 § 4.3 et § 6.2, DÉDUIT du protocole d'Okuda et al. 2019S).
FERRY_ARRIERE_TOUTE_TR_MIN = 134.7

# E4-3 : navire stoppé dans un courant de travers (KVLCC2) : coque seule, 1 nœud, au plus 5° en 10 min (modèle unifié :
# 0,37 à 0,45 °/min, 2,9 à 3,6° ; note J4 § 3.1 et § 7, DÉDUIT de la recherche « coque » ; la note ne dit pas de quel
# bord vient son courant : valeurs absolues) ; avec x_G = 0, rotation nulle (symétrie). Courants de 1, 2 et 3 nœuds.
E4_3_COURANTS_NOEUDS = (1.0, 2.0, 3.0)
E4_3_DUREE_S = 600.0
E4_3_ECART_CAP_MAX_DEG = 5.0
E4_3_TAUX_COQUE_DEG_MIN = (0.37, 0.45)

# E4-12 : KVLCC2 au repos (u = v = 0) tournant à 10 °/min, coque seule : N = −8,2 MN·m ; vitesse de giration divisée
# par deux en 20 min environ (note J4 § 3.4, DÉDUIT : N = −½ρ·L⁴·d·C_D·C_rN²·r·|r|/32, inertie 3,32E12 kg·m²).
# Tolérance ±20 %.
E4_12_TAUX_DEG_MIN = 10.0
E4_12_MOMENT = -8.2e6
E4_12_DEMI_VIE_S = 20.0 * 60.0
E4_12_TOLERANCE = 0.20

# E4-13 : crabe de l'E-Flexer en lignes opposées (0.13.1, observation ETDEL du 28/10/2026, mode manœuvre : « mettre 20%
# en avant fait avancer. Mais si sur l'autre ligne d'arbre on met 20% en arrière, on avance pas, juste on fait
# craber »). Navire stoppé en eau profonde, sans vent ni courant, barre 0, propulseurs à 0, ordres donnés à t = 0.
# Critère (ESTIME du banc, chiffré pour l'observation d'ETDEL) : |u| < 0,3 nœud de 3 à 10 min après l'ordre. 0,3 nœud
# = 0,15 m/s, soit 28 m en 3 min (0,13 L) : sous le dixième de l'erre d'une ligne seule à +20 % (4 nœuds), au niveau de
# la résolution d'un loch Doppler en manœuvre (0,1 nœud) multipliée par trois. Une ligne seule à +20 % doit avancer :
# u > 1 nœud à 10 min (ESTIME, net au loch).
E4_13_LEVIERS = (0.2, 0.5, 1.0)
E4_13_U_MAX_NOEUDS = 0.3
E4_13_DEBUT_S = 180.0
E4_13_DUREE_S = 600.0
E4_13_U_MIN_LIGNE_SEULE_NOEUDS = 1.0

# E4-9 : évitage sur place ; critère de non-divergence du banc (ESTIME) : la vitesse de giration se stabilise (écart
# relatif sur la dernière minute au plus 5 %).
E4_9_STABILITE = 0.05


# --- Écarts consignés (§ 5.13) ------------------------------------------------------------------------------------
# Un essai hors tolérance dont la cause est établie, ou qui est une limite connue du modèle, est rapporté « écart
# consigné » tant que le banc retrouve la valeur que consigne le § 5.13 (ou l'annexe A) ; sorti de sa bande, c'est une
# non-conformité. Bande : l'arrondi de la valeur telle que la consigne l'écrit (demi-unité de son dernier chiffre),
# sans autre marge, le calcul étant déterministe (§ 4.8).
@dataclass(frozen=True)
class EcartConsigne:
    valeur: float               # valeur consignée, dans l'unité de la mesure
    bande: float                # demi-largeur admise autour d'elle
    source: str                 # ce qu'écrit la consigne


ECARTS_CONSIGNES: dict[object, EcartConsigne] = {
    # Giration sur tribord du KVLCC2 à l'échelle réelle ; clé : (clé de la campagne, grandeur, sens).
    ("kvlcc2", "avance", +1): EcartConsigne(3.506, 0.0005, "annexe A : A′_D = 3,506 (−3,1 %)"),
    ("kvlcc2", "diametre_tactique", +1): EcartConsigne(3.544, 0.0005, "annexe A : D′_T = 3,544 (−4,5 %)"),
    "E4-4 t_s": EcartConsigne(1.15 * E4_4_CIBLES["t_s"], 0.005 * E4_4_CIBLES["t_s"], "§ 5.13 : t_s +15 %"),   # s
    "E4-4 y_s/L": EcartConsigne(0.0, 0.005, "§ 5.13 : y_s/L 0,00 (modèle symétrique à barre 0)"),
    # E4-5 et E4-8 « possibles » : valeurs relevées avec la loi du deux-temps du 17/11/2026 (question ouverte 8 ; 18,19 L
    # et 4,96 ; 18,42 L et 5,08 avant), même bande, reportées au § 5.13 par l'agent principal.
    "E4-5 course": EcartConsigne(18.2, 0.05, "§ 5.13 : 18,2 L"),
    "E4-6 X/L": EcartConsigne(4.67, 0.005, "§ 5.13 : X/L 4,67"),
    "E4-6 Y/L": EcartConsigne(0.99, 0.005, "§ 5.13 : Y/L 0,99"),
    "E4-8 moulinet": EcartConsigne(13.7, 0.05, "§ 5.13 : chute au moulinet en 13,7 s"),
    "E4-8 lancements": EcartConsigne(5.0, 0.0, "§ 5.13 : 5 lancements sur 12"),
    "E4-8 possibles": EcartConsigne(5.0, 0.05, "§ 5.13 : 5,0 lancements possibles de 30 à 10 bar"),
    "E4-8 montee": EcartConsigne(72.1, 0.05, "§ 5.13 : montée en charge plafonnée à 72,1 tr/min"),
    # E5-5 : le § 5.13 consigne l'écart sans le chiffrer ; valeurs relevées au banc le 12/11/2026, après le facteur de
    # 1 − t_P d'Amin & Hasegawa rapporté à l'eau profonde (÷ 1,0074 pour la maquette : vitesse −0,37 %).
    "E5-5 vitesse 1,5": EcartConsigne(0.608, 0.0005, "§ 5.13, non chiffré ; relevé du banc : 0,608 m/s"),
    "E5-5 vitesse 1,2": EcartConsigne(0.537, 0.0005, "§ 5.13, non chiffré ; relevé du banc : 0,537 m/s"),
}


def statut(conforme: bool | None, cle: object = None, valeur: float | None = None) -> str:
    """Verdict d'une mesure : « relevé » (sans critère), « conforme », « écart consigné » (hors tolérance, à la valeur
    consignée sous `cle`, dans sa bande) ou « NON CONFORME »."""
    if conforme is None:
        return "relevé"
    consigne = ECARTS_CONSIGNES.get(cle)
    if conforme:
        return "conforme (écart consigné résorbé)" if consigne else "conforme"
    if consigne is not None and valeur is not None and abs(valeur - consigne.valeur) <= consigne.bande:
        return "écart consigné"
    return "NON CONFORME"
