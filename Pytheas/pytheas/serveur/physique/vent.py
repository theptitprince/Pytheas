# ETDEL © 2026 — efforts du vent sur le navire : vent apparent, méthode de Fujiwara, Ueno et Ikeda (2005) (§ 5.7)
"""Efforts du vent X_W, Y_W, N_W et moment de gîte K_W, par la méthode de Fujiwara et al. (2005).

Source primaire : Fujiwara T., Ueno M., Ikeda Y. (2005), 成分分離型モデルを利用した新しい風圧力推定法 (*A new
estimation method of wind forces and moments acting on ships on the basis of physical component models*),
Journal of the Japan Society of Naval Architects and Ocean Engineers, vol. 2, p. 243–255, doi:10.2534/jjasnaoe.2.243,
https://www.jstage.jst.go.jp/article/jjasnaoe/2/0/2_0_243/_pdf (consulté le 27/10/2026). Repère et coefficients :
fig. 1, éq. (1) et (2) ; paramètres de forme : fig. 2 ; efforts : éq. (7) et (8), (12), (14) à (22), (25) et (26) ;
coefficients : tableau 3. Recopié ci-dessous depuis le PDF de l'article :

    Tableau 3   j :    0        1        2        3        4
    α_j               0,404    0,368    0,902
    β_1j             −0,922    0,507    1,162
    β_2j              0,018   −5,091   10,367   −3,011   −0,341
    γ_1j              0,116    3,345
    γ_2j              0,446    2,192
    δ_1j              0,458    3,245   −2,313
    δ_2j             −1,901   12,727   24,407  −40,310   −5,481
    ε_1j             −0,585   −0,906    3,239
    ε_2j             −0,314   −1,117

Relecture : ITTC (2021), procédure 7.5-04-01-01.1 rév. 06, annexe F.4, tableau F-2, reprend les mêmes β, δ et ε au
signe près (son C_DA est le coefficient de résistance, −C_X), https://www.ittc.info/media/9874/75-04-01-011.pdf.

Définitions de l'article (éq. 1 et 2) : C_X = X_A/(q_A·A_F), C_Y = Y_A/(q_A·A_L), C_N = N_A/(q_A·A_L·L_OA),
C_K = K_A/(q_A·A_L·H_L), q_A = ½ρ_A·U_A², H_L = A_L/L_OA. Paramètres de forme (fig. 2) : L_OA longueur hors tout,
B largeur, A_F et A_L surfaces frontale et latérale au-dessus de la flottaison, A_OD surface latérale des
superstructures sur le pont, C abscisse du centre de A_L comptée depuis le milieu de L_OA (positive vers l'avant),
H_C hauteur de ce centre au-dessus de la flottaison, H_BR hauteur du sommet de la passerelle (structure principale).

Coefficients, pour l'angle ψ_A du vent apparent compté depuis l'avant, dans [0, π] :

    C_X = C_LF·cos ψ + C_XLI·(sin ψ − ½ sin ψ cos² ψ)·sin ψ cos ψ + C_ALF·sin ψ cos³ ψ           (7)
    C_Y = C_CF·sin² ψ + C_YLI·(cos ψ + ½ sin² ψ cos ψ)·sin ψ cos ψ                                (8)
    C_CF = α₀ + α₁·A_F/(B·H_BR) + α₂·H_BR/L_OA                                                    (12)
    C_LF1 = β₁₀ + β₁₁·A_L/(L_OA·B) + β₁₂·C/L_OA                                       ψ ≤ 90°     (14)
    C_LF2 = β₂₀ + β₂₁·B/L_OA + β₂₂·H_C/L_OA + β₂₃·A_OD/L_OA² + β₂₄·A_F/B²               ψ > 90°     (15)
    C_YLI = π·A_L/L_OA² + C_YM                                                                     (16)
    C_YM1 = γ₁₀ + γ₁₁·A_F/(L_OA·B)  ;  C_YM2 = γ₂₀ + γ₂₁·A_OD/L_OA²                            (17)(18)
    C_XLI1 = δ₁₀ + δ₁₁·A_L/(L_OA·H_BR) + δ₁₂·A_F/(B·H_BR)                                          (19)
    C_XLI2 = δ₂₀ + δ₂₁·A_L/(L_OA·H_BR) + δ₂₂·A_F/A_L + δ₂₃·B/L_OA + δ₂₄·A_F/(B·H_BR)              (20)
    C_ALF1 = ε₁₀ + ε₁₁·A_OD/A_L + ε₁₂·B/L_OA  ;  C_ALF2 = ε₂₀ + ε₂₁·A_OD/A_L                    (21)(22)
    C_N = C_Y·[0,927·C/L_OA − 0,149·(ψ − π/2)]                                                     (25)
    C_K = C_Y·0,0737·(H_C/L_OA)^−0,821 si H_C/L_OA ≤ 0,097, sinon C_Y·0,500                        (26)

Indices 1 pour 0 ≤ ψ ≤ 90°, 2 pour 90° < ψ ≤ 180° (§ 4.1). Raccordement à 90° (§ 4.5, après l'éq. 22) : l'article
ne ramène pas C_X à 0 en travers mais raccorde « de façon continue » les valeurs de 80° et de 100°, sans donner la
forme du raccord ; ITTC (2021, annexe F.4) prend la moyenne des valeurs à 90° ± 10° en travers, entre lesquelles
il interpole linéairement. Retenu : C_X interpolé linéairement entre C_X(80°) (indices 1) et C_X(100°) (indices 2)
pour 80° < ψ < 100°, ce qui donne la moyenne en travers. C_Y, C_N et C_K sont continus à 90° sans raccord (le terme
en C_YLI s'y annule).

Repère de l'article (fig. 1) : x vers l'avant, y vers tribord, origine au milieu de L_OA, hauteurs comptées depuis
la flottaison ; ψ_A > 0 pour un vent venant de bâbord, qui pousse vers tribord (Y_A > 0), gîte sur tribord
(K_A > 0) et, de l'avant, fait abattre l'avant sur tribord (N_A > 0). Ce sont les signes de Pytheas (§ 4.7). Un vent
venant de tribord se traite par symétrie : mêmes coefficients pour |ψ_A|, Y, N et K changés de signe, X inchangé.

Vent apparent (§ 5.7) : vent vrai moins vitesse fond du navire, au point O, dans le repère navire (rotation de lacet
seule : navire droit, comme dans les essais de l'article ; roulis et assiette négligés). Vent vrai = vent moyen à
10 m + rafale de l'environnement local (rafale nulle jusqu'à J7). Les coefficients de l'article sont rapportés à un
écoulement uniforme (§ 3 : les données d'essai sont ramenées à la pression dynamique moyenne sur la hauteur H_L) ;
le vent à 10 m est appliqué tel quel sur toute la hauteur du navire, sans profil vertical (ESTIME ; pour un VLCC
chargé H_L ≈ 11,5 m, voisine de 10 m). Effet de la vitesse de lacet le long du navire négligé (coefficients
statiques). Sans vent vrai, le navire en route subit sa propre résistance de l'air (vent apparent debout).

Moments ramenés à O : N_A est donné au milieu de L_OA, d'abscisse x_milieu_L_OA dans le repère du navire,
d'où N_W = N_A + x_milieu_L_OA·Y_W ; K_A est donné à la flottaison, comme O (§ 4.7). Le moment de tangage n'est pas
donné par l'article (M_W = 0 ; tangage : J13). K_W est rendu dans les efforts, sans effet en 3DDL où le roulis est
gelé (§ 5.1), et publié dans ctx.

Masse volumique de l'air : 1,225 kg/m³, atmosphère type au niveau de la mer (OACI ; ISO 2533:1975, 15 °C,
1013,25 hPa). Variations avec la température et la pression non modélisées.

Paramètres du navire (navire.toml, section [vent]) : methode = "fujiwara_2005", L_OA, A_F, A_L, A_OD, C, H_C, H_BR,
x_milieu_L_OA ; B est celle de [dimensions].

Publié dans ctx["vent"] : X_W, Y_W, N_W, K_W (N, N·m), vitesse_apparente U_A (m/s), angle_apparent (rad, d'où vient
le vent apparent, compté depuis l'avant, > 0 sur tribord, dans ]−π, π]), C_X, C_Y, C_N, C_K (signés comme les
efforts, convention de Pytheas).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pytheas.commun.types import (
    EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase,
)

# Atmosphère type au niveau de la mer : OACI, ISO 2533:1975 (15 °C, 1013,25 hPa).
MASSE_VOLUMIQUE_AIR = 1.225  # kg/m³

METHODE = "fujiwara_2005"

# Fujiwara et al. (2005), tableau 3 (indices j = 0, 1, 2…).
ALPHA = (0.404, 0.368, 0.902)
BETA_1 = (-0.922, 0.507, 1.162)
BETA_2 = (0.018, -5.091, 10.367, -3.011, -0.341)
GAMMA_1 = (0.116, 3.345)
GAMMA_2 = (0.446, 2.192)
DELTA_1 = (0.458, 3.245, -2.313)
DELTA_2 = (-1.901, 12.727, 24.407, -40.310, -5.481)
EPSILON_1 = (-0.585, -0.906, 3.239)
EPSILON_2 = (-0.314, -1.117)

# Bras de levier des moments : éq. (25) (lacet) et (26) (gîte).
L_N_C = 0.927            # coefficient de C/L_OA
L_N_PENTE = -0.149       # par radian de ψ_A − π/2
L_K_FACTEUR = 0.0737
L_K_EXPOSANT = -0.821
L_K_SEUIL = 0.097        # H_C/L_OA
L_K_CONSTANT = 0.500

# Raccordement de C_X en travers : de 90° − 10° à 90° + 10° (§ 4.5 de l'article ; ITTC 2021, F.4, μ = 10°).
DEMI_RACCORD = math.radians(10.0)
PSI_RACCORD_1 = 0.5 * math.pi - DEMI_RACCORD
PSI_RACCORD_2 = 0.5 * math.pi + DEMI_RACCORD

CLES_VENT = ("L_OA", "A_F", "A_L", "A_OD", "C", "H_C", "H_BR", "x_milieu_L_OA")


@dataclass(frozen=True)
class GeometrieVent:
    """Paramètres de forme de Fujiwara et al. (2005, fig. 2), en m et m²."""

    L_OA: float
    B: float
    A_F: float
    A_L: float
    A_OD: float
    C: float
    H_C: float
    H_BR: float

    def __post_init__(self) -> None:
        for nom in ("L_OA", "B", "A_F", "A_L", "H_C", "H_BR"):
            valeur = getattr(self, nom)
            if not (math.isfinite(valeur) and valeur > 0.0):
                raise ValueError(f"[vent] {nom} = {valeur} : valeur strictement positive attendue")
        if not (math.isfinite(self.A_OD) and 0.0 <= self.A_OD <= self.A_L):
            raise ValueError(f"[vent] A_OD = {self.A_OD} : attendue dans [0, A_L = {self.A_L}]")
        if not (math.isfinite(self.C) and abs(self.C) < 0.5 * self.L_OA):
            raise ValueError(f"[vent] C = {self.C} : le centre de A_L doit être dans la longueur hors tout")
        if self.H_C >= self.H_BR:
            raise ValueError(f"[vent] H_C = {self.H_C} : le centre de A_L doit être sous le sommet H_BR = {self.H_BR}")


@dataclass(frozen=True)
class CoefficientsVent:
    """Coefficients de la méthode de Fujiwara et al. (2005) pour un navire, calculés une fois (éq. 12 à 22, 26)."""

    C_CF: float
    C_LF1: float
    C_LF2: float
    C_XLI1: float
    C_XLI2: float
    C_ALF1: float
    C_ALF2: float
    C_YLI1: float
    C_YLI2: float
    C_sur_L_OA: float
    L_K: float
    C_X_raccord_1: float     # C_X à 80° (indices 1) et à 100° (indices 2) : bornes du raccord en travers
    C_X_raccord_2: float

    @classmethod
    def depuis(cls, g: GeometrieVent) -> CoefficientsVent:
        L, B = g.L_OA, g.B
        C_YM1 = GAMMA_1[0] + GAMMA_1[1] * g.A_F / (L * B)                                  # (17)
        C_YM2 = GAMMA_2[0] + GAMMA_2[1] * g.A_OD / L**2                                     # (18)
        H_C_sur_L = g.H_C / L
        if H_C_sur_L <= L_K_SEUIL:                                                          # (26)
            L_K = L_K_FACTEUR * H_C_sur_L ** L_K_EXPOSANT
        else:
            L_K = L_K_CONSTANT
        C_LF1 = BETA_1[0] + BETA_1[1] * g.A_L / (L * B) + BETA_1[2] * g.C / L               # (14)
        C_LF2 = (BETA_2[0] + BETA_2[1] * B / L + BETA_2[2] * g.H_C / L                      # (15)
                 + BETA_2[3] * g.A_OD / L**2 + BETA_2[4] * g.A_F / B**2)
        C_XLI1 = DELTA_1[0] + DELTA_1[1] * g.A_L / (L * g.H_BR) + DELTA_1[2] * g.A_F / (B * g.H_BR)  # (19)
        C_XLI2 = (DELTA_2[0] + DELTA_2[1] * g.A_L / (L * g.H_BR) + DELTA_2[2] * g.A_F / g.A_L       # (20)
                  + DELTA_2[3] * B / L + DELTA_2[4] * g.A_F / (B * g.H_BR))
        C_ALF1 = EPSILON_1[0] + EPSILON_1[1] * g.A_OD / g.A_L + EPSILON_1[2] * B / L        # (21)
        C_ALF2 = EPSILON_2[0] + EPSILON_2[1] * g.A_OD / g.A_L                               # (22)
        return cls(
            C_CF=ALPHA[0] + ALPHA[1] * g.A_F / (B * g.H_BR) + ALPHA[2] * g.H_BR / L,         # (12)
            C_LF1=C_LF1, C_LF2=C_LF2, C_XLI1=C_XLI1, C_XLI2=C_XLI2, C_ALF1=C_ALF1, C_ALF2=C_ALF2,
            C_YLI1=math.pi * g.A_L / L**2 + C_YM1,                                            # (16)
            C_YLI2=math.pi * g.A_L / L**2 + C_YM2,
            C_sur_L_OA=g.C / L,
            L_K=L_K,
            C_X_raccord_1=_C_X(math.sin(PSI_RACCORD_1), math.cos(PSI_RACCORD_1), C_LF1, C_XLI1, C_ALF1),
            C_X_raccord_2=_C_X(math.sin(PSI_RACCORD_2), math.cos(PSI_RACCORD_2), C_LF2, C_XLI2, C_ALF2),
        )

    def coefficients(self, psi: float) -> tuple[float, float, float, float]:
        """(C_X, C_Y, C_N, C_K) pour ψ_A dans [0, π] (vent venant de bâbord, convention de l'article)."""
        return self.coefficients_sc(psi, math.sin(psi), math.cos(psi))

    def coefficients_sc(self, psi: float, s: float, c: float) -> tuple[float, float, float, float]:
        """Comme `coefficients`, avec s = sin ψ_A et c = cos ψ_A déjà connus (efforts : tirés du vent apparent)."""
        # C_X, éq. (7) ; raccord linéaire entre 80° et 100°.
        if psi <= PSI_RACCORD_1:
            C_X = _C_X(s, c, self.C_LF1, self.C_XLI1, self.C_ALF1)
        elif psi >= PSI_RACCORD_2:
            C_X = _C_X(s, c, self.C_LF2, self.C_XLI2, self.C_ALF2)
        else:
            C_X = self.C_X_raccord_1 + ((self.C_X_raccord_2 - self.C_X_raccord_1) * (psi - PSI_RACCORD_1)
                                        / (PSI_RACCORD_2 - PSI_RACCORD_1))
        # C_Y, éq. (8).
        C_YLI = self.C_YLI1 if psi <= 0.5 * math.pi else self.C_YLI2
        C_Y = self.C_CF * s * s + C_YLI * (c + 0.5 * s * s * c) * s * c
        # Bras de levier du lacet rapporté à L_OA, éq. (25) ; de la gîte, éq. (26).
        L_N = L_N_C * self.C_sur_L_OA + L_N_PENTE * (psi - 0.5 * math.pi)
        return C_X, C_Y, C_Y * L_N, C_Y * self.L_K

    def C_X(self, psi: float) -> float:
        return self.coefficients(psi)[0]

    def C_Y(self, psi: float) -> float:
        return self.coefficients(psi)[1]


def _C_X(s: float, c: float, C_LF: float, C_XLI: float, C_ALF: float) -> float:
    """Éq. (7) avec un jeu de coefficients (1 de l'avant, 2 de l'arrière), s = sin ψ_A, c = cos ψ_A."""
    return C_LF * c + C_XLI * (s - 0.5 * s * c * c) * s * c + C_ALF * s * c * c * c


class VentFujiwara(ModuleBase):
    """Module « vent » : efforts du vent apparent, méthode de Fujiwara et al. (2005). Paramètres seulement dans self."""

    nom = "vent"
    variables = ()
    a_des_discrets = False

    def __init__(self, geometrie: GeometrieVent, x_milieu_L_OA: float,
                 masse_volumique_air: float = MASSE_VOLUMIQUE_AIR) -> None:
        if not (math.isfinite(x_milieu_L_OA) and abs(x_milieu_L_OA) < 0.5 * geometrie.L_OA):
            raise ValueError(f"[vent] x_milieu_L_OA = {x_milieu_L_OA} : attendu dans la longueur hors tout")
        if not masse_volumique_air > 0.0:
            raise ValueError(f"masse volumique de l'air {masse_volumique_air} : valeur strictement positive attendue")
        self.geometrie = geometrie
        self.coefficients_vent = CoefficientsVent.depuis(geometrie)
        self.x_milieu_L_OA = float(x_milieu_L_OA)
        self.masse_volumique_air = float(masse_volumique_air)
        # Facteurs des efforts, à multiplier par ½ρ_A·U_A² : A_F, A_L, A_L·L_OA et A_L·H_L = A_L²/L_OA.
        self._A_F = geometrie.A_F
        self._A_L = geometrie.A_L
        self._A_L_L = geometrie.A_L * geometrie.L_OA
        self._A_L_H_L = geometrie.A_L ** 2 / geometrie.L_OA

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        # Vent vrai (n, e), vers où va l'air, exprimé dans le repère navire par le cap grille seul (navire droit).
        w_n, w_e = env.vent_vrai_10m.tolist()
        r_n, r_e = env.rafale.tolist()
        w_n += r_n
        w_e += r_e
        psi_g = float(etat.eta[5])
        cos_psi, sin_psi = math.cos(psi_g), math.sin(psi_g)
        # Vent apparent : air relatif au navire = vent vrai − vitesse fond (u, v).
        u, v = etat.nu[0:2].tolist()
        a_x = cos_psi * w_n + sin_psi * w_e - u
        a_y = -sin_psi * w_n + cos_psi * w_e - v
        U2 = a_x * a_x + a_y * a_y
        if U2 == 0.0:
            ctx["vent"] = {"X_W": 0.0, "Y_W": 0.0, "N_W": 0.0, "K_W": 0.0, "vitesse_apparente": 0.0,
                           "angle_apparent": 0.0, "C_X": 0.0, "C_Y": 0.0, "C_N": 0.0, "C_K": 0.0}
            return EFFORTS_NULS
        # ψ_A de l'article : angle entre l'avant et la direction d'où vient le vent apparent, dans [0, π] ; le côté
        # d'où il vient fixe le signe de Y, N et K (air allant vers tribord, a_y > 0 : vent de bâbord, signe +).
        U = math.sqrt(U2)
        psi_A = math.atan2(abs(a_y), -a_x)
        cote = math.copysign(1.0, a_y)
        C_X, C_Y, C_N, C_K = self.coefficients_vent.coefficients_sc(psi_A, abs(a_y) / U, -a_x / U)
        q = 0.5 * self.masse_volumique_air * U2
        X_W = q * self._A_F * C_X
        Y_W = cote * q * self._A_L * C_Y
        N_W = cote * q * self._A_L_L * C_N + self.x_milieu_L_OA * Y_W   # moment ramené du milieu de L_OA à O
        K_W = cote * q * self._A_L_H_L * C_K
        ctx["vent"] = {
            "X_W": X_W, "Y_W": Y_W, "N_W": N_W, "K_W": K_W,
            "vitesse_apparente": U,
            "angle_apparent": math.atan2(-a_y, -a_x),
            "C_X": C_X, "C_Y": cote * C_Y, "C_N": cote * C_N, "C_K": cote * C_K,
        }
        return Efforts(X=X_W, Y=Y_W, K=K_W, N=N_W)


def creer(donnees: dict) -> VentFujiwara | None:
    """Module vent à partir d'un navire.toml lu ; None si le navire n'a pas de section [vent].

    [vent] : methode = "fujiwara_2005" et les clés de CLES_VENT (voir l'en-tête du module) ; B vient de [dimensions].
    """
    vent = donnees.get("vent")
    if not vent:
        return None
    methode = vent.get("methode")
    if methode != METHODE:
        raise ValueError(f"[vent] methode = « {methode} » inconnue (seule « {METHODE} » est disponible)")
    manquantes = [cle for cle in CLES_VENT if cle not in vent]
    if manquantes:
        raise ValueError(f"[vent] incomplète, il manque {manquantes}")
    geometrie = GeometrieVent(
        L_OA=float(vent["L_OA"]), B=float(donnees["dimensions"]["B"]), A_F=float(vent["A_F"]),
        A_L=float(vent["A_L"]), A_OD=float(vent["A_OD"]), C=float(vent["C"]), H_C=float(vent["H_C"]),
        H_BR=float(vent["H_BR"]),
    )
    return VentFujiwara(geometrie, float(vent["x_milieu_L_OA"]))
