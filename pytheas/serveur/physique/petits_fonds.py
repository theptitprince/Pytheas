# ETDEL © 2026 — module petits fonds (J5) : facteurs de correction h/d de la coque et de l'hélice, squat de Barrass
"""Petits fonds (§ 5.9) : facteurs de correction des dérivées de coque, du sillage et de la succion, et squat.

Premier module du registre (§ 4.5) : il ne rend aucun effort, il publie dans ctx["petits_fonds"] les facteurs que lisent
ensuite les hélices (sillage, succion) et la coque (dérivées). Méthode retenue et sources : note
`docs/recherches/j5_petits_fonds_squat.md`.

Profondeur sous le navire : h = moyenne des hauteurs d'eau aux cinq points de carène d'EnvironnementLocal (avant,
milieu, arrière, bâbord, tribord : poids 1/5 à l'avant, 3/5 au milieu, 1/5 à l'arrière), rapportée au tirant d'eau
statique d de navire.toml : h/T = h/d, T/H = d/h dans les formules. Le squat n'entre pas dans h/T (les formules de
correction sont établies en fonction du tirant d'eau statique des essais captifs, faits à enfoncement libre : l'y
ajouter compterait deux fois l'enfoncement) ; il est calculé et publié pour l'affichage et la hauteur sous quille.

Eau profonde exacte : une hauteur d'eau infinie en un point (zone sans bathymétrie, banc d'essais) → aucune
publication dans ctx, aucun calcul : les autres modules font exactement les opérations de la 0.9.0 (identité au bit
près des essais J1 à J4). Profondeur finie mais h/T ≥ H_T_PROFOND : ctx["petits_fonds"] est publié avec poids = 0 et
les modules n'appliquent rien (même identité, par exemple dans le large de la zone d'essai).

Facteurs (formules de Kijima & Nakiri 1990 et d'Ankudinov et al. 1990 combinées par Taimuri et al. 2020, tableau 7 ;
sillage et succion d'Amin & Hasegawa 2010 ; originaux non relus, note § 1) — h = T/H :

    Y′_v : f = 1/(1 − h)^n − h,  n = 0,4·C_b·B/T                                 (Kijima & Nakiri)
    N′_r : f = 1/(1 − h)^m − h,  m = 1,5 − 14,28·T/Lpp                            (Kijima & Nakiri)
    N′_v : f_nv = K0 + K1·B1/T + K2·(B1/T)² ; Y′_r : f_yr ; dérivées non linéaires : f_yv, f_yr, f_nr, g_nr
    (Ankudinov ; affectation : FACTEURS_COQUE). Les polynômes de Kijima pour Y′_r, N′_vvr et N′_vrr sont écartés :
    hors de leur domaine pour les ferries (changement de signe, non-retour à 1 en eau profonde : note § 2.2, CALCULÉ).
    K0 = 1 + 0,0775/F² − 0,011/F³ + 0,000068/F⁵,  K1 = −0,0643/F + 0,0724/F² − 0,0113/F³ + 0,0000767/F⁵,
    K2 = 0,0342/F (B/T ≤ 4) ou 0,137·(T/B)/F (B/T > 4, lecture DÉDUITE, note § 2.3),  F = H/T − 1,
    B1 = C_b·B·(1 + B/Lpp)²
    w_P : w_P·[1 + (−4,932 + 0,6425·C_b·L/T − 0,0165·(C_b·L/T)²)·h^1,655]         (Amin & Hasegawa)
    1 − t_P : c·(1 − t_P), c = [1 + p·(1/250 − 7h/200 − 13h²/125)]/(1 + p/250),
              p = 29,495 − 14,089·C_b·L/B + 1,6486·(C_b·L/B)²                        (Amin & Hasegawa)
    R′ : R′·1/(1 − ΔV/V)², ΔV/V = 0,1242·(A_M/H² − 0,05) + 1 − √tanh(g·H/V²)   (Lackenby 1963, forme de l'ITTC)

Résistance (note § 2.5) : perte de vitesse de Lackenby, dans la forme des procédures de l'ITTC pour la correction des
essais de vitesse en eau peu profonde (domaine A_M/H² ≥ 0,05 ; terme en A_M/H² tenu à 0 au-dessous) : la résistance en
petits fonds à la vitesse V est celle de l'eau profonde à V/(1 − ΔV/V), d'où, pour R′ adimensionné par V², le facteur
1/(1 − ΔV/V)² (DÉDUIT : R′ pris constant entre V et V/(1 − ΔV/V) ; pour une courbe R′(U), la valeur à U). A_M = B·d
(ESTIME : coefficient de maître-couple pris égal à 1, C_m n'est pas dans navire.toml ; 0,98 à 1 pour ces carènes, effet
de moins de 1 % sur ΔV/V). ΔV/V est borné à DV_V_MAX (ESTIME : garde-fou numérique, atteint seulement au-delà de
Fn_h ≈ 0,8). V = vitesse relative à l'eau (√(u² + v²)) ; à V = 0, √tanh = 1.

Domaine (ESTIME, note § 2.4) :
- sous h/T = H_T_MIN = 1,2, les facteurs sont tenus à leur valeur de h/T = 1,2 (les formules divergent quand h → 1 ;
  Paulig et al. 2023 signalent un comportement irréaliste en dessous) ; le navire touche d'ailleurs vers h/T ≈ 1,1 ;
- au-dessus de h/T = H_T_PLEIN = 3 (eau profonde dans la classification usuelle), raccord progressif vers l'eau
  profonde : f_eff = 1 + (f − 1)·w, w = S((H_T_PROFOND − h/T)/(H_T_PROFOND − H_T_PLEIN)), S(x) = 3x² − 2x³, w = 0 à
  partir de H_T_PROFOND = 4 ; entre 1,2 et 3, les formules publiées sont prises telles quelles (w = 1).
- paramètres de forme (T/Lpp, C_b·B/T, C_b·L/T, C_b·L/B) tenus au domaine de leur formule (bornes *_DOMAINE) ;
- facteur de 1 − t_P divisé par sa valeur à T/H = 0, que la régression laisse à 1 + p/250 (ESTIME) ;
- non corrigés (note § 2.5) : masses ajoutées (constantes dans l'intégrateur), γ_R et interactions coque-safran (la
  correction transcrite de γ_R ne tend pas vers 1 en eau profonde : écartée).
- coque basse vitesse (Yoshimura 2009) : ses dérivées du MMG sont corrigées comme celles du MMG ; le coefficient de
  traînée transversale C_D l'est par le facteur de Y′_v (ESTIME, note § 2.6).

Squat (Barrass 2004, note § 3) : S_max = K·C_b·V²/100 (m, V vitesse surface en nœuds), K = 5,74·S^0,76 borné à
[1, 2] (S = A_s/A_c, facteur de blocage ; A_s = B·T, A_c = 8·B·h : chenal non restreint, largeur d'influence 8·B ;
largeur du chenal dragué prise en compte avec les berges, J7). Au plus fort à l'avant si C_b > 0,7, à l'arrière si
C_b < 0,7. Domaine de Barrass : 1,1 ≤ h/T ≤ 1,4 ; au-delà, valeur atténuée (ESTIME) par S((H_T_PLEIN − h/T)/(H_T_PLEIN
− 1,4)), nulle à partir de h/T = 3. Le squat est une grandeur publiée : aucun pilonnement réel avant J13. Nombre de
Froude de profondeur Fn_h = V/√(g·h) publié : au-delà d'environ 0,7, les formules de squat sortent de leur domaine
(écoulement transcritique), la valeur n'est qu'une indication.
Hauteur sous quille : min des hauteurs d'eau aux points de carène − d − squat (la gîte n'y entre pas).
"""

from __future__ import annotations

import math

from pytheas.commun.types import (
    EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase, POINTS_CARENE,
)

NOEUD = 1852.0 / 3600.0          # m/s, nœud international

# ESTIME (note § 2.4) : bornes du domaine d'application des corrections, en h/T.
H_T_MIN = 1.2          # Paulig et al. (2023), arXiv:2303.15178 : borne basse retenue pour ces mêmes formules
H_T_PLEIN = 3.0        # eau profonde au-delà de h/T = 3 dans la classification usuelle (note § 2.4)
H_T_PROFOND = 4.0      # fin du raccord : aucune correction à partir d'ici

# Barrass (2004), rapporté par Serban & Panaitescu (2016), éq. (2) et (3) et tableau 1 (note § 3).
BARRASS_DIVISEUR = 100.0          # S_max = K·C_b·V²/100, V en nœuds, S_max en m
BARRASS_K_COEFFICIENT = 5.74      # K = 5,74·S^0,76 (K = 1 à S = 0,10 et K = 2 à S = 0,25, points cités par la source)
BARRASS_K_EXPOSANT = 0.76
BARRASS_K_MIN, BARRASS_K_MAX = 1.0, 2.0       # S ≤ 0,10 : K = 1 ; domaine S ≤ 0,25 (K = 2)
BARRASS_LARGEUR_INFLUENCE = 8.0   # chenal non restreint : largeur au-delà de 8·B (Barrass, cité par Serban 2016)
BARRASS_H_T_MAX = 1.4             # domaine de la formule : 1,1 ≤ h/T ≤ 1,4
BARRASS_C_B_EGAL = 0.7            # C_b = 0,7 : squat égal à l'avant et à l'arrière

G_PESANTEUR = 9.80665             # m/s², pesanteur normale (CGPM 1901)
# Lackenby (1963), forme de l'ITTC (procédure 7.5-04-01-01.2, correction des essais de vitesse en eau peu profonde).
LACKENBY_COEFFICIENT = 0.1242
LACKENBY_SEUIL = 0.05             # A_M/H² : domaine de la formule au-dessus
DV_V_MAX = 0.5                    # ESTIME : garde-fou numérique (voir l'en-tête)

# ESTIME : domaine de chaque formule, sur le paramètre de forme qui y entre. Le domaine publié est introuvable :
# Taimuri et al. (2020, tableau 7) donnent les formules sans domaine, Kijima et al. (1990) et Amin & Hasegawa (2010)
# sont inaccessibles. Méthode : étendue des carènes de commerce conventionnelles (L/B de 5 à 8) des fiches MMG de la
# bibliothèque, dont le KVLCC2 et le ferry d'Hiroshima validés en petits fonds (§ 5.9), arrondie vers l'extérieur.
# Hors de ces bornes (chalutiers, porte-conteneurs élancé), le paramètre est tenu à la borne.
T_LPP_DOMAINE = (0.03, 0.07)          # Kijima, N′_r (exposant 1,5 − 14,28·T/Lpp) : bibliothèque 0,0316 à 0,0677
CB_B_T_DOMAINE = (2.0, 2.7)           # Kijima, Y′_v (exposant 0,4·C_b·B/T) : bibliothèque 2,04 à 2,67
CB_L_T_DOMAINE = (11.0, 21.0)         # Amin & Hasegawa, sillage : bibliothèque 11,3 à 20,7
CB_L_B_DOMAINE = (3.0, 6.5)           # Amin & Hasegawa, succion : bibliothèque 3,05 à 6,34

# Dérivées de coque corrigées (clés de [coque] du MMG) et nom du facteur appliqué (note § 2.2).
FACTEURS_COQUE = {
    "Y_v_prime": "kijima_Yv", "Y_r_prime": "ankudinov_yr", "N_v_prime": "ankudinov_nv", "N_r_prime": "kijima_Nr",
    "X_vv_prime": "ankudinov_yv", "X_vvvv_prime": "ankudinov_yv", "X_rr_prime": "ankudinov_nr",
    "X_vr_prime": "ankudinov_yr", "Y_vvv_prime": "ankudinov_yv", "N_vvv_prime": "ankudinov_yv",
    "Y_rrr_prime": "ankudinov_gnr", "N_rrr_prime": "ankudinov_gnr", "Y_vvr_prime": "ankudinov_yv",
    "Y_vrr_prime": "ankudinov_yv", "N_vvr_prime": "ankudinov_yv", "N_vrr_prime": "ankudinov_yv",
}


def lissage(x: float) -> float:
    """S(x) = 3x² − 2x³ pour x dans [0, 1] (0 et 1 hors de l'intervalle)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return x * x * (3.0 - 2.0 * x)


def poids_correction(h_T: float) -> float:
    """Poids w du raccord vers l'eau profonde : 1 jusqu'à H_T_PLEIN, 0 à partir de H_T_PROFOND."""
    if h_T <= H_T_PLEIN:
        return 1.0
    return lissage((H_T_PROFOND - h_T) / (H_T_PROFOND - H_T_PLEIN))


def borner(x: float, domaine: tuple[float, float]) -> float:
    """x tenu dans [domaine[0], domaine[1]]."""
    return min(max(x, domaine[0]), domaine[1])


def facteurs_bruts(h: float, Lpp: float, B: float, T: float, C_b: float) -> dict[str, float]:
    """Facteurs publiés (avant raccord) pour h = T/H dans [0, 1/H_T_MIN] : voir l'en-tête du module."""
    cbt = borner(C_b * B / T, CB_B_T_DOMAINE)
    h2 = h * h
    # Kijima & Nakiri (1990) : Y′_v et N′_r seulement (note § 2.2)
    f_Yv = 1.0 / (1.0 - h) ** (0.4 * cbt) - h
    f_Nr = 1.0 / (1.0 - h) ** (1.5 - 14.28 * borner(T / Lpp, T_LPP_DOMAINE)) - h
    # Ankudinov et al. (1990)
    if h > 0.0:
        F = 1.0 / h - 1.0                  # H/T − 1
        K0 = 1.0 + 0.0775 / F ** 2 - 0.011 / F ** 3 + 0.000068 / F ** 5
        K1 = -0.0643 / F + 0.0724 / F ** 2 - 0.0113 / F ** 3 + 0.0000767 / F ** 5
        K2 = 0.0342 / F if B / T <= 4.0 else 0.137 * (T / B) / F
    else:
        K0, K1, K2 = 1.0, 0.0, 0.0
    b1 = C_b * B * (1.0 + B / Lpp) ** 2 / T          # B1/T
    f_nr = K0 + 0.5 * K1 * b1 + K2 * b1 * b1 / 3.0
    f_yr = K0 + 0.4 * K1 * b1 + 24.0 / 105.0 * K2 * b1 * b1
    g_nr = K0 + 8.0 / 15.0 * K1 * b1 + 40.0 / 105.0 * K2 * b1 * b1
    f_nv = K0 + K1 * b1 + K2 * b1 * b1
    f_yv = 1.5 * f_nr - 0.5
    # Amin & Hasegawa (2010)
    cl_t = borner(C_b * Lpp / T, CB_L_T_DOMAINE)
    f_wP = 1.0 + (-4.932 + 0.6425 * cl_t - 0.0165 * cl_t * cl_t) * h ** 1.655
    cl_b = borner(C_b * Lpp / B, CB_L_B_DOMAINE)
    p_tP = 29.495 - 14.089 * cl_b + 1.6486 * cl_b * cl_b
    # Rapporté à sa valeur à T/H = 0 (1 + p/250), pour que l'effet soit nul en eau profonde (ESTIME, § 5.9)
    c_tP = (1.0 + p_tP * (1.0 / 250.0 - 7.0 * h / 200.0 - 13.0 * h2 / 125.0)) / (1.0 + p_tP / 250.0)
    return {
        "kijima_Yv": f_Yv, "kijima_Nr": f_Nr,
        "ankudinov_nv": f_nv, "ankudinov_yv": f_yv, "ankudinov_yr": f_yr, "ankudinov_nr": f_nr,
        "ankudinov_gnr": g_nr, "sillage": f_wP, "succion": c_tP,
    }


def facteurs(h_T: float, Lpp: float, B: float, T: float, C_b: float) -> tuple[float, dict[str, float]]:
    """(poids w, facteurs effectifs 1 + (f − 1)·w) à h/T, h/T tenu à H_T_MIN au-dessous (voir l'en-tête)."""
    w = poids_correction(h_T)
    if w == 0.0:
        return 0.0, {}
    h = 1.0 / max(h_T, H_T_MIN)
    bruts = facteurs_bruts(h, Lpp, B, T, C_b)
    if w == 1.0:
        return 1.0, bruts
    return w, {cle: 1.0 + (f - 1.0) * w for cle, f in bruts.items()}


def facteur_resistance(V: float, h: float, B: float, T: float) -> float:
    """Facteur de R′ en petits fonds (Lackenby, voir l'en-tête), sans le raccord vers l'eau profonde."""
    A_M = B * T
    terme_section = LACKENBY_COEFFICIENT * max(A_M / (h * h) - LACKENBY_SEUIL, 0.0)
    if V > 0.0:
        terme_vitesse = 1.0 - math.sqrt(math.tanh(G_PESANTEUR * h / (V * V)))
    else:
        terme_vitesse = 0.0
    dv_v = min(terme_section + terme_vitesse, DV_V_MAX)
    return 1.0 / ((1.0 - dv_v) * (1.0 - dv_v))


def facteurs_coque(f: dict[str, float]) -> dict[str, float]:
    """Facteur de chaque dérivée de [coque] (clés de FACTEURS_COQUE) et de C_D (clé "C_D")."""
    corriges = {cle: f[nom] for cle, nom in FACTEURS_COQUE.items()}
    corriges["C_D"] = f["kijima_Yv"]
    return corriges


def squat_barrass(C_b: float, V_noeuds: float, h: float, T: float) -> dict:
    """Squat maximal de Barrass (m) et ses grandeurs : facteur de blocage S, K, extrémité où il se produit, h/T,
    atténuation hors domaine (voir l'en-tête). h fini, h > 0."""
    h_T = h / T
    S = T / (BARRASS_LARGEUR_INFLUENCE * h)          # A_s/A_c = B·T/(8·B·h)
    K = min(max(BARRASS_K_COEFFICIENT * S ** BARRASS_K_EXPOSANT, BARRASS_K_MIN), BARRASS_K_MAX)
    S_max = K * C_b * V_noeuds * V_noeuds / BARRASS_DIVISEUR
    if h_T <= BARRASS_H_T_MAX:
        attenuation = 1.0
    else:
        attenuation = lissage((H_T_PLEIN - h_T) / (H_T_PLEIN - BARRASS_H_T_MAX))
    if C_b > BARRASS_C_B_EGAL:
        extremite = "avant"
    elif C_b < BARRASS_C_B_EGAL:
        extremite = "arriere"
    else:
        extremite = "egal"
    Fn_h = V_noeuds * NOEUD / math.sqrt(G_PESANTEUR * h)
    return {"squat": S_max * attenuation, "squat_barrass": S_max, "attenuation": attenuation, "S": S, "K": K,
            "extremite": extremite, "h_T": h_T, "Fn_h": Fn_h, "dans_domaine": 1.1 <= h_T <= BARRASS_H_T_MAX}


def profondeur_sous_navire(hauteurs) -> tuple[float, float, float] | None:
    """(moyenne des cinq points, hauteur au milieu, plus petite) ; None si une hauteur n'est pas finie (eau profonde)."""
    valeurs = [float(x) for x in hauteurs]
    if len(valeurs) != len(POINTS_CARENE) or not all(math.isfinite(x) for x in valeurs):
        return None
    return sum(valeurs) / len(valeurs), valeurs[POINTS_CARENE.index("milieu")], min(valeurs)


def grandeurs_fond(hauteurs, u_r: float, v_r: float, d: float, C_b: float) -> dict | None:
    """Sonde (hauteur d'eau au milieu), squat et hauteur sous quille d'un navire ; None en eau profonde.

    Fonction pure, appelée par le module et par la publication de l'état (sans évaluation des modules)."""
    profondeurs = profondeur_sous_navire(hauteurs)
    if profondeurs is None:
        return None
    moyenne, milieu, minimum = profondeurs
    V_noeuds = math.hypot(u_r, v_r) / NOEUD
    if moyenne > 0.0 and math.isfinite(V_noeuds):
        squat = squat_barrass(C_b, V_noeuds, moyenne, d)
    else:
        squat = {"squat": 0.0}
    return {"h": moyenne, "h_T": moyenne / d, "sonde": milieu, "h_min": minimum,
            "hsq": minimum - d - squat["squat"], "echouage": minimum - d - squat["squat"] < 0.0, **squat}


class PetitsFonds(ModuleBase):
    """Module « petits_fonds » : publie ctx["petits_fonds"], aucun effort. Paramètres seulement dans `self`."""

    nom = "petits_fonds"
    variables = ()
    a_des_discrets = False

    def __init__(self, Lpp: float, B: float, d: float, C_b: float) -> None:
        if not (Lpp > 0.0 and B > 0.0 and d > 0.0 and 0.0 < C_b < 1.0):
            raise ValueError("petits fonds : Lpp, B, d > 0 et 0 < C_b < 1 exigés")
        self.Lpp, self.B, self.d, self.C_b = float(Lpp), float(B), float(d), float(C_b)

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        hauteurs = env.hauteurs_eau
        if not all(math.isfinite(x) for x in hauteurs.tolist()):
            return EFFORTS_NULS                 # eau profonde : rien de publié, calcul de la 0.9.0
        nu_r = ctx["nu_r"]
        fond = grandeurs_fond(hauteurs, float(nu_r[0]), float(nu_r[1]), self.d, self.C_b)
        poids, f = facteurs(fond["h_T"], self.Lpp, self.B, self.d, self.C_b) if fond["h"] > 0.0 else (0.0, {})
        publication = dict(fond, poids=poids)
        if poids > 0.0:
            publication["facteurs"] = f
            publication["coque"] = facteurs_coque(f)
            h = max(fond["h"], H_T_MIN * self.d)
            f_R = facteur_resistance(math.hypot(float(nu_r[0]), float(nu_r[1])), h, self.B, self.d)
            publication["resistance"] = 1.0 + (f_R - 1.0) * poids
        ctx["petits_fonds"] = publication
        return EFFORTS_NULS


def coefficient_bloc(donnees: dict) -> float:
    """C_b de [dimensions], sinon ∇/(Lpp·B·d)."""
    dimensions = donnees["dimensions"]
    if "C_b" in dimensions:
        return float(dimensions["C_b"])
    return float(dimensions["deplacement_volume"]) / (float(dimensions["Lpp"]) * float(dimensions["B"])
                                                       * float(dimensions["d"]))


def creer(donnees: dict) -> PetitsFonds | None:
    """Module petits fonds de tout navire qui a une coque MMG ([coque] modele = "MMG") ; None sinon."""
    if donnees.get("coque", {}).get("modele") != "MMG":
        return None
    dimensions = donnees["dimensions"]
    return PetitsFonds(dimensions["Lpp"], dimensions["B"], dimensions["d"], coefficient_bloc(donnees))
