# ETDEL © 2026 — outil : résistance et facteurs de propulsion de Holtrop & Mennen (1982, 1984), une ou deux hélices
"""Résistance à l'avancement en eau calme et profonde, et facteurs de propulsion, par la méthode statistique de
Holtrop & Mennen ; courbe R′(U) d'un navire pour le module coque (`pytheas.serveur.physique.coque_mmg`).

    python -m pytheas.outils.holtrop exemple_1982               # contrôle : exemple numérique publié (p. 170)
    python -m pytheas.outils.holtrop ferry_cote_d_opale [--de 4 --a 24 --pas 1] [--delta-C-A 0]

Outil hors exécution (bibliothèque standard seule) : il prépare des données de navire.toml, il ne tourne jamais
dans le serveur. Le résultat ne dépend que des entrées : deux exécutions donnent le même texte.

Sources, formules relues sur le scan des articles (pages de l'International Shipbuilding Progress) :
- [HM82] Holtrop J., Mennen G.G.J. (1982). An approximate power prediction method. ISP 29(335):166–170.
  p. 166 : R_total = R_F(1 + k1) + R_APP + R_W + R_B + R_TR + R_A ; facteur de forme 1 + k1, L_R, c12, c13, C_stern ;
  surface mouillée S. p. 167 : R_APP et tableau des 1 + k2, (1 + k2)_eq, tunnels de propulseurs ; R_W, c1, c2, c5,
  c7, λ, m1, c16, m2, c15, d, i_E, c3. p. 168 : R_B, P_B, F_ni, R_TR, c6, F_nT, R_A, C_A, c4 ; majoration de C_A
  pour la rugosité ; facteurs de propulsion d'un navire à une hélice (w, c8, c9, c11, C_P1, t, c10). p. 169 : η_R à
  une hélice ; **formules bi-hélice d'origine** w, t, η_R ; c_0,75, (t/c)_0,75, ΔC_D ; formule de Keller ;
  η_S = 0,99. p. 170 : exemple numérique (navire à une hélice à 25 nœuds), contrôle de cet outil.
- [H84] Holtrop J. (1984). A statistical re-analysis of resistance and propulsion data. ISP 31(363):272–276 (tiré
  à part, p. 3 à 5). p. 3 : facteur de forme réanalysé (c14). p. 4 : résistance de vagues R_W-A pour Fn ≤ 0,4 (m4),
  h_B ≤ 0,6·T_F dans le calcul de R_B. p. 5 : « For multiple-screw ships [...] the formulae of [1] were maintained »
  (facteurs de propulsion bi-hélice de [HM82]) ; C_A : « for practical purposes the original formula is used ».
- [C] Chalfant J.S., Bonfiglio L., Chryssostomidis C. Decarbonization of the Cargo Shipping Fleet. MIT Sea Grant,
  dépôt NOAA n° 38565. § IV : domaine d'emploi d'après Birk (2019), C_P de 0,55 à 0,85 et L/B de 3,9 à 9,5 ;
  § IX-L, M, N : mêmes formules bi-hélice w, t, η_R, écrites en C_B (lecture du scan confirmée) ; § IX-H : position
  du centre de carène de Guldhammer & Harvald, lcb = 9,4 − 43,8·Fn (en % de L, sur l'avant de ½L).

Conventions : L = longueur à la flottaison, base de C_B, C_P, Fn et du nombre de Reynolds ([HM82] p. 166–167) ;
lcb en pour cent de L, positif sur l'avant de ½L ; T = tirant d'eau moyen moulé ; frottement ITTC-1957,
C_F = 0,075/(log₁₀ Re − 2)². Le nombre de Froude est limité à 0,40 (au-delà, [H84] change de formule de vagues :
non programmé, inutile aux navires de Pytheas).

Choix programmés (tous écrits dans `Carene`) :
- facteur de forme et résistance de vagues : version 1984 par défaut (réanalyse de 334 maquettes ; R_W-A
  « slightly more accurate than the original one ») ; version 1982 au choix (elle seule a un exemple numérique) ;
- R_A = ½ρV²·(S + S_APP)·C_A et c8 = B·(S + S_APP)/(L·D·T_A) : [HM82] p. 168 écrit S, mais l'exemple imprimé
  n'est retrouvé qu'avec la surface mouillée totale, appendices compris (R_A 221,98 kN imprimé : 222,07 kN ainsi,
  220,57 kN avec S seul ; c9 14,500 imprimé : 14,500 ainsi, 14,403 avec S seul) ; [C] § IV-F fait de même pour R_A.
  C_A par la formule de [HM82] (option : majoration de rugosité ; `delta_C_A` est le **paramètre de calage** de la
  règle du projet). Selon [HM82] p. 168, R_A décrit « primarily the effect of the hull roughness and the still-air
  resistance » : dans Pytheas la résistance de l'air est aussi calculée par le module vent (vent apparent debout) ;
  le calage sur l'essai de vitesse, fait avec le module vent actif, absorbe ce double compte ;
- C_V = (1 + k)·C_F + C_A ([HM82] p. 168), avec 1 + k le facteur de forme global, appendices compris :
  (1 + k) = (1 + k1) + [(1 + k2)_eq − (1 + k1)]·S_APP/(S + S_APP) ; c'est ce qui redonne le C_V imprimé de
  l'exemple (0,001963 ; 0,001960 avec 1 + k1 seul).
Écart connu de l'exemple imprimé (p. 170), consigné dans les essais : c15 imprimé +1,69385 (signe perdu : m2 = −0,17087
n'est retrouvé qu'avec −1,69385, valeur de la formule pour L³/∇ = 229,6 < 512).
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field, replace

NOEUD = 1852.0 / 3600.0          # m/s, nœud international
G_NORMALE = 9.80665              # m/s², pesanteur normale (CGPM 1901)
FN_MAX = 0.40                    # [H84] p. 4 : R_W-A jusqu'à Fn = 0,4

# Domaine d'emploi de la méthode d'après Birk (2019), cité par [C] § IV.
DOMAINE_C_P = (0.55, 0.85)
DOMAINE_L_B = (3.9, 9.5)

# [HM82] p. 167, « Approximate 1 + k2 values » (appendices profilés, orientés dans l'écoulement), (bas, haut) de la
# plage imprimée ; une seule valeur imprimée : bas = haut.
UN_PLUS_K2 = {
    "safran derriere skeg": (1.5, 2.0),
    "safran derriere l'arriere": (1.3, 1.5),
    "safrans compenses bi-helice": (2.8, 2.8),
    "chaises d'arbres": (3.0, 3.0),
    "skeg": (1.5, 2.0),
    "bossages a bras": (3.0, 3.0),
    "bossages de coque": (2.0, 2.0),
    "arbres": (2.0, 4.0),
    "ailerons stabilisateurs": (2.8, 2.8),
    "dome": (2.7, 2.7),
    "quilles de roulis": (1.4, 1.4),
}

# [HM82] p. 169 : eau de mer à 15 °C, p_0 − p_v = 99 047 N/m² (formule de Keller).
P0_MOINS_PV = 99047.0
# [HM82] p. 169 : rugosité standard d'une hélice neuve (m).
K_P_HELICE = 0.00003


@dataclass(frozen=True)
class Appendice:
    """Appendice : surface mouillée S (m², toutes faces) et facteur 1 + k2 ([HM82] p. 167)."""
    nom: str
    S: float
    un_plus_k2: float


@dataclass(frozen=True)
class Tunnel:
    """Ouverture de tunnel de propulseur transversal : ΔR = ρV²·π·d²·C_BTO ([HM82] p. 167), C_BTO de 0,003 à 0,012."""
    nom: str
    d: float
    C_BTO: float


@dataclass(frozen=True)
class Carene:
    """Données d'entrée de la méthode (SI ; lcb en % de L, positif sur l'avant de ½L)."""
    L: float                     # m, longueur à la flottaison
    B: float                     # m
    T_F: float                   # m, tirant d'eau avant
    T_A: float                   # m, tirant d'eau arrière
    volume: float                # m³, déplacement moulé ∇
    lcb: float                   # % de L
    C_M: float                   # coefficient de maître-couple
    C_WP: float                  # coefficient de flottaison
    A_BT: float = 0.0            # m², section transversale du bulbe à l'étrave
    h_B: float = 0.0             # m, hauteur du centre de A_BT au-dessus de la quille
    A_T: float = 0.0             # m², section immergée du tableau au repos
    C_stern: float = 0.0         # forme de l'arrière : −25 nacelle, −10 en V, 0 normal, +10 en U (Hogner)
    appendices: tuple[Appendice, ...] = ()
    tunnels: tuple[Tunnel, ...] = ()
    S: float | None = None       # m², surface mouillée de la carène nue ; None : formule de [HM82] p. 166
    i_E: float | None = None     # degrés, demi-angle d'entrée ; None : formule de [HM82] p. 167
    rho: float = 1025.0          # kg/m³
    nu: float = 1.188e-6         # m²/s
    g: float = G_NORMALE         # m/s²
    version_forme: int = 1984    # 1982 ([HM82] p. 166) ou 1984 ([H84] p. 3)
    version_vagues: int = 1984   # 1982 ([HM82] p. 167) ou 1984 ([H84] p. 4, Fn ≤ 0,4)
    C_A: float | None = None     # None : formule de [HM82] p. 168
    k_s: float | None = None     # m, rugosité de coque si > 150 µm (majoration de C_A, [HM82] p. 168)
    delta_C_A: float = 0.0       # calage : ajouté à C_A
    un_plus_k1: float | None = None  # None : formule ; sinon valeur imposée (calage par le facteur de forme)

    @property
    def T(self) -> float:
        return 0.5 * (self.T_F + self.T_A)

    @property
    def C_B(self) -> float:
        return self.volume / (self.L * self.B * self.T)

    @property
    def C_P(self) -> float:
        return self.C_B / self.C_M

    @property
    def S_APP(self) -> float:
        return sum(a.S for a in self.appendices)


def coefficient_frottement_ittc57(Re: float) -> float:
    """C_F = 0,075/(log₁₀ Re − 2)², ligne de corrélation ITTC-1957 ([HM82] p. 166-167)."""
    if not Re > 1.0e5:
        raise ValueError(f"ITTC-1957 : nombre de Reynolds hors domaine ({Re})")
    return 0.075 / (math.log10(Re) - 2.0) ** 2


def avertissements_domaine(c: Carene) -> list[str]:
    """Écarts au domaine d'emploi (Birk 2019 via [C] § IV) ; liste vide si la carène est dans le domaine."""
    messages = []
    if not DOMAINE_C_P[0] <= c.C_P <= DOMAINE_C_P[1]:
        messages.append(f"C_P = {c.C_P:.4f} hors de {DOMAINE_C_P}")
    if not DOMAINE_L_B[0] <= c.L / c.B <= DOMAINE_L_B[1]:
        messages.append(f"L/B = {c.L / c.B:.3f} hors de {DOMAINE_L_B}")
    return messages


def longueur_arriere(c: Carene) -> float:
    """L_R ([HM82] p. 166) : L_R/L = 1 − C_P + 0,06·C_P·lcb/(4·C_P − 1)."""
    return c.L * (1.0 - c.C_P + 0.06 * c.C_P * c.lcb / (4.0 * c.C_P - 1.0))


def facteur_forme(c: Carene) -> float:
    """1 + k1 de la carène nue, version 1982 ([HM82] p. 166) ou 1984 ([H84] p. 3)."""
    if c.un_plus_k1 is not None:
        return float(c.un_plus_k1)
    L, B, T, C_P, lcb = c.L, c.B, c.T, c.C_P, c.lcb
    L_R = longueur_arriere(c)
    if c.version_forme == 1982:
        T_L = T / L
        if T_L > 0.05:
            c12 = T_L ** 0.2228446
        elif T_L > 0.02:
            c12 = 48.20 * (T_L - 0.02) ** 2.078 + 0.479948
        else:
            c12 = 0.479948
        c13 = 1.0 + 0.003 * c.C_stern
        return c13 * (0.93 + c12 * (B / L_R) ** 0.92497 * (0.95 - C_P) ** -0.521448
                      * (1.0 - C_P + 0.0225 * lcb) ** 0.6906)
    if c.version_forme == 1984:
        c14 = 1.0 + 0.011 * c.C_stern
        return (0.93 + 0.487118 * c14 * (B / L) ** 1.06806 * (T / L) ** 0.46106 * (L / L_R) ** 0.121563
                * (L ** 3 / c.volume) ** 0.36486 * (1.0 - C_P) ** -0.604247)
    raise ValueError(f"facteur de forme : version {c.version_forme} inconnue (1982 ou 1984)")


def surface_mouillee(c: Carene) -> float:
    """S de la carène nue ([HM82] p. 166), sauf si elle est donnée."""
    if c.S is not None:
        return float(c.S)
    return (c.L * (2.0 * c.T + c.B) * math.sqrt(c.C_M)
            * (0.453 + 0.4425 * c.C_B - 0.2862 * c.C_M - 0.003467 * c.B / c.T + 0.3696 * c.C_WP)
            + 2.38 * c.A_BT / c.C_B)


def demi_angle_entree(c: Carene) -> float:
    """i_E en degrés ([HM82] p. 167), sauf s'il est donné."""
    if c.i_E is not None:
        return float(c.i_E)
    L_R = longueur_arriere(c)
    a = ((c.L / c.B) ** 0.80856 * (1.0 - c.C_WP) ** 0.30484 * (1.0 - c.C_P - 0.0225 * c.lcb) ** 0.6367
         * (L_R / c.B) ** 0.34574 * (100.0 * c.volume / c.L ** 3) ** 0.16302)
    return 1.0 + 89.0 * math.exp(-a)


@dataclass
class Resistance:
    """Résultat à une vitesse : composantes (N) et coefficients intermédiaires (noms de [HM82])."""
    V: float
    Fn: float
    Re: float
    C_F: float
    un_plus_k1: float
    S: float
    R_F: float
    un_plus_k2_eq: float
    R_APP: float
    R_W: float
    R_B: float
    R_TR: float
    C_A: float
    R_A: float
    R_total: float
    coefficients: dict = field(default_factory=dict)

    @property
    def P_E(self) -> float:
        """Puissance effective (W)."""
        return self.R_total * self.V

    @property
    def un_plus_k(self) -> float:
        """Facteur de forme global, appendices compris (voir l'en-tête)."""
        S_tot = self.S + self.coefficients["S_APP"]
        return self.un_plus_k1 + (self.un_plus_k2_eq - self.un_plus_k1) * self.coefficients["S_APP"] / S_tot

    @property
    def C_V(self) -> float:
        """Coefficient de résistance visqueuse C_V = (1 + k)·C_F + C_A ([HM82] p. 168)."""
        return self.un_plus_k * self.C_F + self.C_A


def resistance(c: Carene, V: float) -> Resistance:
    """Résistance totale en eau calme et profonde à la vitesse V (m/s), toutes composantes ([HM82], [H84])."""
    L, B, T, C_P, C_M = c.L, c.B, c.T, c.C_P, c.C_M
    rho, g = c.rho, c.g
    if not V > 0.0:
        raise ValueError("Holtrop & Mennen : vitesse strictement positive exigée")
    Fn = V / math.sqrt(g * L)
    if Fn > FN_MAX:
        raise ValueError(f"Holtrop & Mennen : Fn = {Fn:.3f} au-delà de {FN_MAX} (formule de vagues non programmée)")
    q = 0.5 * rho * V * V
    Re = V * L / c.nu
    C_F = coefficient_frottement_ittc57(Re)
    S = surface_mouillee(c)
    k1 = facteur_forme(c)
    R_F = q * S * C_F

    # Appendices et tunnels ([HM82] p. 167).
    S_APP = c.S_APP
    k2_eq = sum(a.un_plus_k2 * a.S for a in c.appendices) / S_APP if S_APP > 0.0 else 0.0
    R_APP = q * S_APP * k2_eq * C_F + sum(rho * V * V * math.pi * t.d ** 2 * t.C_BTO for t in c.tunnels)

    # Résistance de vagues ([HM82] p. 167 ; [H84] p. 4 pour Fn ≤ 0,4).
    i_E = demi_angle_entree(c)
    B_L = B / L
    if B_L < 0.11:
        c7 = 0.229577 * B_L ** 0.33333
    elif B_L < 0.25:
        c7 = B_L
    else:
        c7 = 0.5 - 0.0625 / B_L
    c1 = 2223105.0 * c7 ** 3.78613 * (T / B) ** 1.07961 * (90.0 - i_E) ** -1.37565
    if c.A_BT > 0.0:
        c3 = 0.56 * c.A_BT ** 1.5 / (B * T * (0.31 * math.sqrt(c.A_BT) + c.T_F - c.h_B))
    else:
        c3 = 0.0
    c2 = math.exp(-1.89 * math.sqrt(c3))
    c5 = 1.0 - 0.8 * c.A_T / (B * T * C_M)
    lam = 1.446 * C_P - 0.03 * L / B if L / B < 12.0 else 1.446 * C_P - 0.36
    c16 = (8.07981 * C_P - 13.8673 * C_P ** 2 + 6.984388 * C_P ** 3) if C_P < 0.80 else 1.73014 - 0.7067 * C_P
    m1 = 0.0140407 * L / T - 1.75254 * c.volume ** (1.0 / 3.0) / L - 4.79323 * B / L - c16
    L3_V = L ** 3 / c.volume
    limite_c15 = 1727.0 if c.version_vagues == 1982 else 1726.91
    if L3_V < 512.0:
        c15 = -1.69385
    elif L3_V < limite_c15:
        c15 = -1.69385 + (L / c.volume ** (1.0 / 3.0) - 8.0) / 2.36
    else:
        c15 = 0.0
    d = -0.9
    if c.version_vagues == 1982:
        m2 = c15 * C_P ** 2 * math.exp(-0.1 * Fn ** -2)
    elif c.version_vagues == 1984:
        m2 = c15 * 0.4 * math.exp(-0.034 * Fn ** -3.29)      # m4 de [H84]
    else:
        raise ValueError(f"résistance de vagues : version {c.version_vagues} inconnue (1982 ou 1984)")
    R_W = c1 * c2 * c5 * c.volume * rho * g * math.exp(m1 * Fn ** d + m2 * math.cos(lam * Fn ** -2))

    # Bulbe près de la surface ([HM82] p. 168 ; h_B ≤ 0,6·T_F en version 1984, [H84] p. 4).
    if c.A_BT > 0.0:
        h_B = min(c.h_B, 0.6 * c.T_F) if c.version_vagues == 1984 else c.h_B
        P_B = 0.56 * math.sqrt(c.A_BT) / (c.T_F - 1.5 * h_B)
        F_ni = V / math.sqrt(g * (c.T_F - h_B - 0.25 * math.sqrt(c.A_BT)) + 0.15 * V * V)
        R_B = 0.11 * math.exp(-3.0 * P_B ** -2) * F_ni ** 3 * c.A_BT ** 1.5 * rho * g / (1.0 + F_ni ** 2)
    else:
        P_B = F_ni = 0.0
        R_B = 0.0

    # Tableau immergé ([HM82] p. 168).
    if c.A_T > 0.0:
        F_nT = V / math.sqrt(2.0 * g * c.A_T / (B + B * c.C_WP))
        c6 = 0.2 * (1.0 - 0.2 * F_nT) if F_nT < 5.0 else 0.0
        R_TR = q * c.A_T * c6
    else:
        F_nT, c6, R_TR = math.inf, 0.0, 0.0

    # Corrélation maquette-navire ([HM82] p. 168).
    c4 = min(c.T_F / L, 0.04)
    if c.C_A is None:
        C_A = (0.006 * (L + 100.0) ** -0.16 - 0.00205
               + 0.003 * math.sqrt(L / 7.5) * c.C_B ** 4 * c2 * (0.04 - c4))
        if c.k_s is not None:
            C_A += (0.105 * c.k_s ** (1.0 / 3.0) - 0.005579) / L ** (1.0 / 3.0)
    else:
        C_A = float(c.C_A)
    C_A += c.delta_C_A
    R_A = q * (S + S_APP) * C_A       # surface totale : voir l'en-tête (exemple de [HM82] p. 170)

    R_total = R_F * k1 + R_APP + R_W + R_B + R_TR + R_A
    coefficients = {
        "C_B": c.C_B, "C_P": C_P, "L_R": longueur_arriere(c), "S_APP": S_APP, "i_E": i_E, "c1": c1, "c2": c2,
        "c3": c3, "c4": c4, "c5": c5, "c6": c6, "c7": c7, "c15": c15, "c16": c16, "m1": m1, "m2": m2,
        "lambda": lam, "P_B": P_B, "F_ni": F_ni, "F_nT": F_nT,
    }
    return Resistance(V=V, Fn=Fn, Re=Re, C_F=C_F, un_plus_k1=k1, S=S, R_F=R_F, un_plus_k2_eq=k2_eq,
                      R_APP=R_APP, R_W=R_W, R_B=R_B, R_TR=R_TR, C_A=C_A, R_A=R_A, R_total=R_total,
                      coefficients=coefficients)


# --- Facteurs de propulsion -------------------------------------------------------------------------------------
@dataclass(frozen=True)
class FacteursPropulsion:
    w: float        # coefficient de sillage effectif (Taylor)
    t: float        # coefficient de succion
    eta_R: float    # rendement d'adaptation (relative-rotative)

    @property
    def eta_H(self) -> float:
        """Rendement de carène (1 − t)/(1 − w)."""
        return (1.0 - self.t) / (1.0 - self.w)


def facteurs_bihelice(c: Carene, res: Resistance, D: float, P_D: float) -> FacteursPropulsion:
    """Navire à deux hélices, formules d'origine de [HM82] p. 169 (conservées par [H84] p. 5 ; en C_B selon [C]) :
    w = 0,3095·C_B + 10·C_V·C_B − 0,23·D/√(BT) ; t = 0,325·C_B − 0,1885·D/√(BT) ;
    η_R = 0,9737 + 0,111·(C_P − 0,0225·lcb) − 0,06325·P/D."""
    D_BT = D / math.sqrt(c.B * c.T)
    C_B = c.C_B
    w = 0.3095 * C_B + 10.0 * res.C_V * C_B - 0.23 * D_BT
    t = 0.325 * C_B - 0.1885 * D_BT
    eta_R = 0.9737 + 0.111 * (c.C_P - 0.0225 * c.lcb) - 0.06325 * P_D
    return FacteursPropulsion(w=w, t=t, eta_R=eta_R)


def facteurs_une_helice(c: Carene, res: Resistance, D: float, AE_A0: float) -> FacteursPropulsion:
    """Navire à une hélice et arrière classique, formules de [HM82] p. 168-169 (servent au contrôle sur l'exemple)."""
    L, B, T_A, C_P, C_B = c.L, c.B, c.T_A, c.C_P, c.C_B
    C_V = res.C_V
    B_TA = B / T_A
    S_tot = res.S + res.coefficients["S_APP"]       # surface totale : voir l'en-tête (exemple de [HM82] p. 170)
    c8 = B * S_tot / (L * D * T_A) if B_TA < 5.0 else S_tot * (7.0 * B_TA - 25.0) / (L * D * (B_TA - 3.0))
    c9 = c8 if c8 < 28.0 else 32.0 - 16.0 / (c8 - 24.0)
    c11 = T_A / D if T_A / D < 2.0 else 0.0833333 * (T_A / D) ** 3 + 1.33333
    C_P1 = 1.45 * C_P - 0.315 - 0.0225 * c.lcb
    w = (c9 * C_V * L / T_A * (0.0661875 + 1.21756 * c11 * C_V / (1.0 - C_P1))
         + 0.24558 * math.sqrt(B / (L * (1.0 - C_P1))) - 0.09726 / (0.95 - C_P) + 0.11434 / (0.95 - C_B)
         + 0.75 * c.C_stern * C_V + 0.002 * c.C_stern)
    c10 = B / L if L / B > 5.2 else 0.25 - 0.003328402 / (B / L - 0.134615385)
    t = (0.001979 * L / (B - B * C_P1) + 1.0585 * c10 - 0.00524 - 0.1418 * D ** 2 / (B * c.T)
         + 0.0015 * c.C_stern)
    eta_R = 0.9922 - 0.05908 * AE_A0 + 0.07424 * (C_P - 0.0225 * c.lcb)
    return FacteursPropulsion(w=w, t=t, eta_R=eta_R)


def keller(poussee: float, D: float, Z: int, immersion_axe: float, K: float, rho: float = 1025.0,
           g: float = G_NORMALE) -> float:
    """Fraction de surface développée A_E/A_0 de Keller ([HM82] p. 169) :
    A_E/A_0 = K + (1,3 + 0,3·Z)·T/(D²·(p_0 + ρgh − p_v)), p_0 − p_v = 99 047 N/m² (eau de mer à 15 °C) ;
    K de 0 à 0,1 en bi-hélice, 0,2 en mono-hélice ; poussée T d'une hélice (N), h immersion de l'axe (m)."""
    return K + (1.3 + 0.3 * Z) * poussee / (D * D * (P0_MOINS_PV + rho * g * immersion_axe))


def profil_pale(AE_A0: float, D: float, Z: int, k_p: float = K_P_HELICE) -> tuple[float, float, float]:
    """c_0,75 (m), (t/c)_0,75 et ΔC_D de la correction d'échelle ITTC-1978 de l'hélice ([HM82] p. 169)."""
    c075 = 2.073 * AE_A0 * D / Z
    t_c = (0.0185 - 0.00125 * Z) * D / c075
    delta_C_D = (2.0 + 4.0 * t_c) * (0.003605 - (1.89 + 1.62 * math.log10(c075 / k_p)) ** -2.5)
    return c075, t_c, delta_C_D


# --- Courbe R′(U) pour le module coque ---------------------------------------------------------------------------
def R_prime(R: float, rho: float, Lpp: float, d: float, V: float) -> float:
    """R′ = R/(½ρ·Lpp·d·V²), adimensionnement du MMG (celui de X_H dans coque_mmg)."""
    return R / (0.5 * rho * Lpp * d * V * V)


def courbe_R_prime(c: Carene, Lpp: float, d: float, vitesses_noeuds) -> list[tuple[float, Resistance, float]]:
    """(U en nœuds, résultat, R′) aux vitesses données. R′ ne dépend pas de ρ : toutes les composantes de la méthode
    lui sont proportionnelles (R_W et R_B par ρg, les autres par ½ρV²)."""
    sortie = []
    for U in vitesses_noeuds:
        res = resistance(c, U * NOEUD)
        sortie.append((float(U), res, R_prime(res.R_total, c.rho, Lpp, d, res.V)))
    return sortie


def delta_C_A_pour(c: Carene, V: float, R_cible: float) -> float:
    """Calage : ΔC_A qui donne R_total(V) = R_cible. Exact, car C_A n'entre que dans R_A = ½ρV²·(S + S_APP)·C_A."""
    res = resistance(c, V)
    return c.delta_C_A + (R_cible - res.R_total) / (0.5 * c.rho * V * V * (res.S + res.coefficients["S_APP"]))


# --- Cas publiés et navires de la bibliothèque ------------------------------------------------------------------
def carene_exemple_1982() -> Carene:
    """Exemple numérique de [HM82] p. 170 (navire hypothétique à une hélice), formules de 1982, g = 9,81 m/s²
    (valeur qui redonne l'A_E/A_0 de Keller imprimé, 0,7393 ; 0,7394 avec 9,80665)."""
    return Carene(
        L=205.0, B=32.0, T_F=10.0, T_A=10.0, volume=37500.0,
        lcb=-0.75,                 # % de L, imprimé « −0,75 % (relative to ½L) » ; 2,02 % sur l'arrière de ½Lpp
        C_M=0.980, C_WP=0.750, A_BT=20.0, h_B=4.0, A_T=16.0, C_stern=10.0,
        appendices=(Appendice("appendices de l'exemple", 50.0, 1.50),),
        rho=1025.0, nu=1.1883e-6,  # eau de mer à 15 °C ([HM82] p. 169, conditions d'essai idéales)
        g=9.81, version_forme=1982, version_vagues=1982,
    )


# Exemple de [HM82] p. 170 : grandeurs hors des formules de résistance.
EXEMPLE_1982_HELICE = {"D": 8.0, "Z": 4, "jeu_quille": 0.20, "V_noeuds": 25.0, "K_keller": 0.2}


@dataclass(frozen=True)
class NavirePourCourbe:
    """Navire de la bibliothèque : carène de Holtrop & Mennen et grandeurs de l'adimensionnement MMG."""
    nom: str
    carene: Carene
    Lpp: float
    d: float
    D_P: float
    P_D: float
    notes: tuple[str, ...]


def ferry_cote_d_opale(**variantes) -> NavirePourCourbe:
    """Ferry classe E-Flexer (estimé), version de 214,5 m au tirant d'eau de conception de 6,4 m.

    Sources : fiche de construction du projet (§ 3) ; S = sourcé, E = ESTIME (méthode en commentaire). `variantes`
    remplace des champs de `Carene` (essais de sensibilité). Aucune donnée de formes n'est publiée : la courbe sert
    d'abord par sa forme (variation de R′ avec Fn), son niveau se cale sur l'essai E1 par `delta_C_A`.
    """
    Lpp = 202.5        # m, S : Lpp publiée (fiches NI Ferry et forum, navires de la classe)
    B = 27.8           # m, S : largeur moulée (Deltamarin, NI Ferry, DFDS)
    d = 6.4            # m, S : tirant d'eau de conception, celui des 22,4 nœuds d'essais (Deltamarin, NI Ferry)
    C_B_pp = 0.60      # E : fiche § 3.1 (Townsin 0,633, Schneekluth & Bertram 0,623, ferries publiés 0,53-0,66)
    volume = Lpp * B * d * C_B_pp          # m³, E : fiche § 3.1, 21 617 m³
    x_G = -4.8         # m, E : fiche § 3.2, même x_G/L que le ferry d'Okuda 2021 (−0,0236)
    # E : flottaison prolongée en arrière de la perpendiculaire arrière jusqu'au tableau immergé (la perpendiculaire
    # avant est par définition à l'étrave sur la flottaison) ; même rapport que l'exemple de [HM82] p. 170
    # (L = 205 m pour Lpp = 200 m, arrière à tableau immergé), soit L = 1,025·Lpp = 207,56 m.
    L = 1.025 * Lpp
    # E : C_M de Kerlen, 1,006 − 0,0056·C_B^−3,56 = 0,9715 avec C_B = 0,60 ; formules lues sur la page MNV Det
    # « Initial Hullform Definition » (source web secondaire) : Benford (série 60) 0,977, Watson (faible
    # acculement) 0,965, série HSVA 0,961 ; exemple de [HM82] 0,980.
    C_M = 1.006 - 0.0056 * C_B_pp ** -3.56
    # E : C_WP = 0,73·C_P + 0,29, régression « carènes conventionnelles » de la même page (0,730 ; plage des autres
    # régressions de la page pour ce C_P : 0,70 série 60 à 0,76 « carènes allongées rapides » et petits tableaux).
    C_P = volume / (L * B * d) / C_M
    C_WP = 0.73 * C_P + 0.29
    # E : lcb = x_B ; navire sans assiette (T_F = T_A, condition d'essai), donc x_B = x_G = −4,8 m depuis ½Lpp ;
    # ½L est (L − Lpp)/2 = 2,53 m sur l'arrière de ½Lpp, d'où lcb = −1,09 % de L. Recoupement : Guldhammer & Harvald
    # (via [C] § IX-H) donnent −1,59 % à 22 nœuds (Fn = 0,251 sur L).
    lcb = 100.0 * (x_G + 0.5 * (L - Lpp)) / L
    # E : bulbe d'étrave supposé présent (usage des rouliers à passagers de cette taille et de cette vitesse ; aucune
    # source ouverte ne le décrit) ; A_BT et h_B dans les rapports de l'exemple de [HM82] (A_BT/(B·T·C_M) = 0,0638 ;
    # h_B/T_F = 0,40). Variante « sans bulbe » dans les essais de sensibilité.
    A_BT = 20.0 / (32.0 * 10.0 * 0.98) * B * d * C_M
    h_B = 0.40 * d
    # E : tableau immergé dans le rapport de l'exemple de [HM82] (A_T/(B·T·C_M) = 0,0510).
    A_T = 16.0 / (32.0 * 10.0 * 0.98) * B * d * C_M
    # E : arrière bi-hélice à lignes d'arbres sur chaises, sections « normales » (C_stern = 0) ; −10 (en V) en variante.
    C_stern = 0.0
    # Appendices bi-hélice (1 + k2 : [HM82] p. 167). Dimensions de la fiche § 3.5 et 3.7 : D_P = 4,6 m (E),
    # A_R = 16,6 m² par safran (E). Géométrie simple, proportions supposées (E) :
    D_P = 4.6
    A_R = 16.6
    appendices = (
        # deux safrans à volet dans l'axe des lignes d'arbres, deux faces chacun
        Appendice("safrans compenses bi-helice", 2 * 2 * A_R, UN_PLUS_K2["safrans compenses bi-helice"][0]),
        # deux chaises en V (deux bras par ligne) ; bras de 0,75·D (rayon d'hélice plus un jeu de 0,25·D jusqu'à la
        # coque) sur une corde de 0,2·D, deux faces
        Appendice("chaises d'arbres", 2 * 2 * 2 * (0.75 * D_P) * (0.2 * D_P), UN_PLUS_K2["chaises d'arbres"][0]),
        # deux arbres apparents de 3·D de long et de 0,15·D de diamètre (manchon compris) ; 1 + k2 au milieu de la
        # plage 2,0-4,0 de [HM82]
        Appendice("arbres", 2 * math.pi * (0.15 * D_P) * (3.0 * D_P), sum(UN_PLUS_K2["arbres"]) / 2.0),
    )
    # Ailerons stabilisateurs rétractables (S, fiche § 3.8) : rentrés aux essais (E), non comptés. Tunnels des trois
    # propulseurs d'étrave : diamètre non publié, terme laissé en variante (essais de sensibilité). Avec le diamètre
    # ESTIME du navire.toml (D_B = 3,44 m) et C_BTO de 0,003 à 0,012 ([HM82] p. 167) : +4,5 à +18 % de la résistance
    # à 22,4 nœuds, soit 21 à 84 % du calage delta_C_A = 0,00054 (le terme est en V² comme C_A : la courbe R′(U) calée
    # n'en dépend pas, seule l'attribution du calage en dépend).
    carene = Carene(
        L=L, B=B, T_F=d, T_A=d, volume=volume, lcb=lcb, C_M=C_M, C_WP=C_WP, A_BT=A_BT, h_B=h_B, A_T=A_T,
        C_stern=C_stern, appendices=appendices,
        rho=1025.0,      # kg/m³, E : même hypothèse que le KVLCC2 et les conditions d'essai idéales de [HM82] p. 169
        nu=1.188e-6,     # m²/s, E : eau de mer à 15 °C, tables ITTC (même valeur que les autres navires)
        g=G_NORMALE, version_forme=1984, version_vagues=1984,
    )
    carene = replace(carene, **variantes)
    notes = (
        "Lpp, B, d : S ; C_B (Lpp) 0,60 et deplacement : E (fiche § 3.1) ; tout le reste : E (commentaires).",
        "Facteur de forme et resistance de vagues : Holtrop 1984 ; appendices, R_B, R_TR, C_A : Holtrop & Mennen 1982.",
    )
    return NavirePourCourbe(nom="ferry_cote_d_opale", carene=carene, Lpp=Lpp, d=d, D_P=D_P, P_D=1.1, notes=notes)


NAVIRES = {"ferry_cote_d_opale": ferry_cote_d_opale}


# --- Sorties texte ----------------------------------------------------------------------------------------------
def texte_courbe_toml(navire: NavirePourCourbe, vitesses_noeuds) -> str:
    """Bloc TOML [coque.resistance] (équivalent de « resistance = { U_noeuds = [...], R_prime = [...] } »)."""
    points = courbe_R_prime(navire.carene, navire.Lpp, navire.d, vitesses_noeuds)
    U = ", ".join(f"{u:.1f}" for u, _, _ in points)
    R = ", ".join(f"{rp:.6f}" for _, _, rp in points)
    return f"[coque.resistance]\nU_noeuds = [{U}]\nR_prime = [{R}]\n"


def texte_tableau(navire: NavirePourCourbe, vitesses_noeuds) -> str:
    c = navire.carene
    lignes = [f"{'U (nd)':>7} {'Fn':>7} {'C_F':>9} {'R_F(1+k1)':>10} {'R_APP':>8} {'R_W':>8} {'R_B':>7} {'R_TR':>7} "
              f"{'R_A':>8} {'R_tot':>9} {'P_E':>8} {'R_prime':>9}",
              f"{'':>7} {'':>7} {'':>9} {'kN':>10} {'kN':>8} {'kN':>8} {'kN':>7} {'kN':>7} {'kN':>8} {'kN':>9} "
              f"{'kW':>8} {'':>9}"]
    for U, r, rp in courbe_R_prime(c, navire.Lpp, navire.d, vitesses_noeuds):
        lignes.append(f"{U:7.1f} {r.Fn:7.4f} {r.C_F:9.6f} {r.R_F * r.un_plus_k1 / 1e3:10.1f} {r.R_APP / 1e3:8.1f} "
                      f"{r.R_W / 1e3:8.1f} {r.R_B / 1e3:7.2f} {r.R_TR / 1e3:7.1f} {r.R_A / 1e3:8.1f} "
                      f"{r.R_total / 1e3:9.1f} {r.P_E / 1e3:8.0f} {rp:9.6f}")
    return "\n".join(lignes)


def _principal(arguments: list[str] | None = None) -> int:
    parseur = argparse.ArgumentParser(prog="python -m pytheas.outils.holtrop",
                                      description="Résistance de Holtrop & Mennen (1982, 1984) et courbe R′(U).")
    parseur.add_argument("cas", choices=["exemple_1982", *NAVIRES])
    parseur.add_argument("--de", type=float, default=4.0, help="première vitesse (nœuds)")
    parseur.add_argument("--a", type=float, default=24.0, help="dernière vitesse (nœuds)")
    parseur.add_argument("--pas", type=float, default=1.0, help="pas de vitesse (nœuds)")
    parseur.add_argument("--delta-C-A", type=float, default=0.0, help="calage : ΔC_A ajouté à C_A")
    args = parseur.parse_args(arguments)
    if args.cas == "exemple_1982":
        c = carene_exemple_1982()
        r = resistance(c, EXEMPLE_1982_HELICE["V_noeuds"] * NOEUD)
        print(f"Fn {r.Fn:.4f}  C_P {c.C_P:.4f}  L_R {r.coefficients['L_R']:.3f} m  1+k1 {r.un_plus_k1:.4f}  "
              f"S {r.S:.2f} m²  C_F {r.C_F:.6f}  R_F {r.R_F / 1e3:.2f} kN  R_APP {r.R_APP / 1e3:.2f} kN")
        print(f"i_E {r.coefficients['i_E']:.2f}°  c1 {r.coefficients['c1']:.4f}  c2 {r.coefficients['c2']:.4f}  "
              f"m1 {r.coefficients['m1']:.4f}  m2 {r.coefficients['m2']:.5f}  R_W {r.R_W / 1e3:.2f} kN  "
              f"R_B {r.R_B / 1e3:.3f} kN  C_A {r.C_A:.6f}  R_A {r.R_A / 1e3:.2f} kN  R_total {r.R_total / 1e3:.2f} kN  "
              f"P_E {r.P_E / 1e3:.0f} kW")
        return 0
    navire = NAVIRES[args.cas](delta_C_A=args.delta_C_A)
    n = int(round((args.a - args.de) / args.pas))
    vitesses = [args.de + i * args.pas for i in range(n + 1)]
    for message in avertissements_domaine(navire.carene):
        print("hors domaine :", message)
    print(texte_tableau(navire, vitesses))
    print()
    print(texte_courbe_toml(navire, vitesses))
    return 0


if __name__ == "__main__":
    raise SystemExit(_principal())
