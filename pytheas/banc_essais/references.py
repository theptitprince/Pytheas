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
# 2019S, Tableau 6 (p. 515) : arrêt en crash (hélices à −15,2 tr/s, 80 % du régime avant), rotation extérieure
# puis intérieure. Demande l'hélice 4 quadrants (J4) : non fait, consigné.
ARRET_CRASH_2019S = {"x_s/L": (5.28, 5.93), "y_s/L": (-0.07, -0.21), "t_s (s, maquette)": (18.7, 20.1)}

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
    "Arrêt en crash de 2019S (Tableau 6 : x_s/L = 5,28, y_s/L = −0,07, t_s = 18,7 s maquette en rotation "
    "extérieure) : non fait, il demande l'hélice 4 quadrants (J4).",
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
    "E6 (arrêt d'urgence, pas tout en arrière depuis 22 nœuds, ≤ 15 L) : hors portée, le pas inversé vient avec J4 "
    "(décision d'ETDEL, valable pour tous les navires).",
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
