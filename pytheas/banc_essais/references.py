# ETDEL © 2026 — banc d'essais : valeurs cibles KVLCC2 (annexe A) et critères OMI MSC.137(76)
"""Valeurs de référence et critères de conformité, recopiés du cahier des charges (annexe A, § 5.13).

Sources :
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
