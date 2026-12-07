# ETDEL © 2026 — hélices en quatre quadrants : séries de Fourier de la B4-70 et ancrage sur l'hélice de chaque navire
"""Courbes d'hélice en quatre quadrants (J4), outil des modules hélices et machine (pas un module de forces).

Formulation (Smogeli Ø.N. (2006), *Control of Marine Propellers: from Normal to Extreme Conditions*, thèse NTNU,
§ 2.1.2, éq. 2.29 à 2.38) : angle d'avance β défini partout, y compris en n = 0,

    β  = atan2(u_P, 0,7·π·n·D)            V² = u_P² + (0,7·π·n·D)²
    T  = C_T(β)·½ρ·V²·(π/4)·D²            Q = C_Q(β)·½ρ·V²·(π/4)·D³
    K_T = C_T·(π/8)·(J² + (0,7π)²)        (même relation pour K_Q)

n est compté positif dans le sens qui pousse en avant, pour chaque hélice (la main n'agit que sur les efforts
latéraux). Quadrants : 1er 0 à 90° (u_P ≥ 0, n ≥ 0), 2e 90 à 180° (u_P ≥ 0, n < 0), 3e −180 à −90° (u_P < 0, n < 0),
4e −90 à 0° (u_P < 0, n ≥ 0).

Séries de forme (série B de Wageningen, Z = 4, A_E/A_0 = 0,70), C(β) = Σ A_k·cos(kβ) + B_k·sin(kβ) :
- P/D 1,0 : Smogeli (2006), tableau A.3 (ordre 20) ; contrôles de la note J4 (§ 1.1, n° 1) : K_T0 0,4451,
  K_Q0 0,06660, K_T0r −0,3471, K_Q0r −0,06280.
- P/D 0,8 : Mournianakis K. (2015), *Modeling and simulation of the starting procedure of a large two-stroke marine
  diesel engine*, thèse NTUA, tableau 7.5 (ordre 30, tiré de Roddy R.F., Hess D.E., Faller W. (2006),
  NSWCCD-50-TR-2006/004). Convention du tableau, lue par contrôle au 1er quadrant contre les polynômes d'Oosterveld
  (note J4 § 1.2) : poussée × 100, couple × 1 000 avec le signe inversé ; colonnes A_Q, B_Q, A_T, B_T.
- Autre P/D : interpolation linéaire entre les deux jeux, bornée à [0,8 ; 1,0] (ESTIME, note J4 § 2.2).

Ancrage sur une hélice donnée (ESTIME, méthode de la note J4 § 2.3) :

    C_navire(β) = s(β)·C_série(β + δ(β))

- s(β) linéaire par morceaux en β entre des ancres (β, s), périodique ; les ancres à β = 0 et β = β_lim (fin du
  domaine des mesures du navire au 1er quadrant, J = J_lim) sont CALCULÉES pour la continuité avec le polynôme du
  navire (K_T, K_Q) ; les autres viennent du navire.toml (point fixe arrière, hélice bloquée, mesures du 2e quadrant).
- δ(β) aligne le zéro de la série sur celui du polynôme du navire : δ = (β0_série − β0_navire)·(90° − β)/(90° − β0_navire)
  pour β_lim ≤ β ≤ 90°, 0 ailleurs (forme du script de la note, `kvlcc2_table.py`). Il évite un facteur négatif près
  de K_T = 0.
- Au 1er quadrant, de β = 0 à β_lim, la courbe du navire est son polynôme (le module hélices l'évalue lui-même, par
  les opérations de J1 : banc J1 au bit près).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

# --- Séries de Fourier -------------------------------------------------------------------------------------------
# Smogeli (2006), tableau A.3, B4-70, P/D 1,0 : (A_T, B_T, A_Q, B_Q) pour k = 0 … 20.
_SMOGELI_PD10 = (
    (2.5350E-02, 0.0, 2.4645E-03, 0.0), (1.7820E-01, -7.4777E-01, 2.6718E-02, -1.1081E-01),
    (1.4674E-02, -1.3822E-02, 1.6056E-03, 1.5909E-04), (2.8054E-02, 1.0077E-01, 6.5822E-03, 1.6455E-02),
    (-1.6328E-02, -1.1318E-02, -2.2497E-03, -2.0601E-03), (-5.3041E-02, 4.7186E-02, -7.8062E-03, 8.5343E-03),
    (6.0605E-04, 1.0666E-02, 2.4126E-04, 8.7856E-04), (3.6823E-02, -9.0239E-03, 6.1475E-03, -3.1327E-03),
    (-2.5429E-03, -7.8452E-03, -1.6065E-03, -9.6650E-04), (-1.7680E-02, 2.3941E-02, -3.3291E-03, 4.3190E-03),
    (2.7331E-03, 8.0787E-03, 1.2311E-03, 1.2453E-03), (2.1436E-02, -1.4942E-04, 3.1123E-03, 9.5986E-05),
    (-2.4782E-03, -3.1925E-03, -1.2559E-03, -7.9986E-04), (1.2317E-03, 9.2620E-03, 1.3948E-03, 1.5073E-03),
    (5.0980E-03, 1.5527E-03, 8.8397E-04, 2.4595E-04), (7.8076E-03, -6.5683E-03, 5.0358E-05, -1.6918E-03),
    (-3.7816E-03, -6.1655E-04, -7.9990E-04, 5.1603E-04), (3.5353E-03, 5.1033E-03, 1.3345E-03, 1.1504E-03),
    (5.3014E-03, -6.0263E-04, 1.1928E-03, -4.7976E-04), (2.1940E-03, -8.2244E-03, -1.3556E-04, -1.4566E-03),
    (-2.8306E-03, -6.3789E-04, -7.0825E-04, 2.3280E-04),
)
# Mournianakis (2015), tableau 7.5, B4-70, P/D 0,8, valeurs brutes : (A_Q, B_Q, A_T, B_T) pour k = 0 … 30.
_MOURNIANAKIS_PD08 = (
    (-2.578300, 0.0, 2.875700, 0.0), (-15.727000, 93.080000, 13.007000, -77.762000),
    (-0.689600, -0.204820, 0.628690, -1.303200), (-5.440200, -13.786000, 2.810400, 10.580000),
    (2.467400, 1.558800, -1.683200, -1.041300), (5.071700, -6.895300, -4.489400, 4.576900),
    (-1.196400, -0.197730, 0.377030, 1.429600), (-3.116100, 3.129500, 3.164700, -0.396120),
    (1.583800, -0.011366, -0.134920, -0.991700), (1.492500, -4.096700, -1.990500, 2.075900),
    (-0.908980, -0.328100, 0.175760, 0.901530), (-1.213500, 0.795390, 1.975000, -0.029877),
    (0.501260, -0.266240, -0.110630, -0.563540), (-1.414300, -1.453600, -0.069828, 0.947730),
    (-0.188730, 0.686660, 0.256650, 0.236810), (0.154220, 0.454990, 0.806810, -0.532040),
    (0.172940, -0.847920, -0.187810, -0.071537), (-1.333000, -0.159110, 0.298210, 0.527680),
    (-0.226200, 0.597330, 0.486430, 0.017400), (0.142990, 0.254450, 0.338930, -0.681050),
    (-0.045335, -0.219910, -0.268510, -0.204000), (-0.400510, 0.475350, 0.096098, 0.140860),
    (0.206290, 0.153970, 0.214500, -0.057914), (-0.069705, -0.073692, 0.066440, -0.448980),
    (-0.182540, -0.022654, -0.132100, -0.114540), (-0.056307, 0.472560, 0.016378, -0.012005),
    (0.242820, 0.130610, 0.012367, -0.119320), (0.079606, -0.061311, -0.161130, -0.244270),
    (-0.069503, 0.009769, -0.105360, 0.049882), (0.080075, 0.131020, -0.041139, 0.063587),
    (0.042156, -0.019047, -0.008957, -0.073611),
)

# Coefficients ramenés à C_T et C_Q : ((A_T, B_T), (A_Q, B_Q)) par k.
_CT_PD10 = tuple((a, b) for a, b, _, _ in _SMOGELI_PD10)
_CQ_PD10 = tuple((a, b) for _, _, a, b in _SMOGELI_PD10)
_CT_PD08 = tuple((a / 100.0, b / 100.0) for _, _, a, b in _MOURNIANAKIS_PD08)
_CQ_PD08 = tuple((-a / 1000.0, -b / 1000.0) for a, b, _, _ in _MOURNIANAKIS_PD08)

P_D_SERIE_MIN = 0.8
P_D_SERIE_MAX = 1.0
FACTEUR_07PI = 0.7 * math.pi
DEUX_PI = 2.0 * math.pi


def _fourier(coefficients: Sequence[tuple[float, float]], beta: float) -> float:
    """Σ A_k·cos(kβ) + B_k·sin(kβ), cos(kβ) et sin(kβ) par récurrence (même suite d'opérations à chaque appel)."""
    c1, s1 = math.cos(beta), math.sin(beta)
    ck, sk = 1.0, 0.0
    somme = 0.0
    for a, b in coefficients:
        somme += a * ck + b * sk
        ck, sk = ck * c1 - sk * s1, sk * c1 + ck * s1
    return somme


def angle_avance(u_P: float, n: float, D: float) -> float:
    """β = atan2(u_P, 0,7·π·n·D) (rad), défini en n = 0 ; 0 à l'arrêt complet."""
    return math.atan2(u_P, FACTEUR_07PI * n * D)


def facteur_K(J: float) -> float:
    """(π/8)·(J² + (0,7π)²) : K_T = C_T·facteur_K(J)."""
    return (math.pi / 8.0) * (J * J + FACTEUR_07PI * FACTEUR_07PI)


def beta_de_J(J: float) -> float:
    """β (rad) d'un coefficient d'avance J pour n > 0."""
    return math.atan2(J, FACTEUR_07PI)


@dataclass(frozen=True)
class SerieB4_70:
    """C_T(β) et C_Q(β) de la B4-70 au rapport de pas P/D (interpolé entre 0,8 et 1,0, borné)."""

    P_D: float

    @property
    def poids_08(self) -> float:
        p = min(max(self.P_D, P_D_SERIE_MIN), P_D_SERIE_MAX)
        return (P_D_SERIE_MAX - p) / (P_D_SERIE_MAX - P_D_SERIE_MIN)

    def C_T(self, beta: float) -> float:
        w = self.poids_08
        if w >= 1.0:
            return _fourier(_CT_PD08, beta)
        if w <= 0.0:
            return _fourier(_CT_PD10, beta)
        return w * _fourier(_CT_PD08, beta) + (1.0 - w) * _fourier(_CT_PD10, beta)

    def C_Q(self, beta: float) -> float:
        w = self.poids_08
        if w >= 1.0:
            return _fourier(_CQ_PD08, beta)
        if w <= 0.0:
            return _fourier(_CQ_PD10, beta)
        return w * _fourier(_CQ_PD08, beta) + (1.0 - w) * _fourier(_CQ_PD10, beta)

    def K_T(self, J: float) -> float:
        """K_T au coefficient d'avance J (n > 0, J de signe quelconque : 1er et 4e quadrants)."""
        return self.C_T(beta_de_J(J)) * facteur_K(J)

    def K_Q(self, J: float) -> float:
        return self.C_Q(beta_de_J(J)) * facteur_K(J)


def _zero_premier_quadrant(f, J_haut: float = 2.0) -> float:
    """Plus petit J > 0 où f(J) s'annule en passant de + à − (dichotomie à nombre de pas fixe)."""
    J = 0.0
    pas = 0.01
    while f(J + pas) > 0.0:
        J += pas
        if J > J_haut:
            raise ValueError("pas de zéro au 1er quadrant")
    bas, haut = J, J + pas
    for _ in range(60):
        milieu = 0.5 * (bas + haut)
        if f(milieu) > 0.0:
            bas = milieu
        else:
            haut = milieu
    return 0.5 * (bas + haut)


def _polynome(coefficients: Sequence[float], J: float) -> float:
    c0, c1, c2 = coefficients
    return c0 + (c1 + c2 * J) * J


@dataclass(frozen=True)
class CourbeAncree:
    """Une courbe C(β) (poussée ou couple) d'une hélice, ancrée sur la série (voir l'en-tête).

    `ancres` : (β en rad, s) triés de −π à +π, ancres calculées à 0 et β_lim comprises. `delta_0` : écart des zéros
    β0_série − β0_navire (rad) ; `beta0_navire` (rad). Hors de [0, β_lim], C(β) = s(β)·C_série(β + δ(β)) ; dans
    [0, β_lim], le polynôme du navire (évalué par `valeur` pour les contrôles ; le module hélices l'évalue lui-même).
    """

    serie: SerieB4_70
    couple: bool                       # vrai : courbe de couple (C_Q)
    polynome: tuple[float, float, float] | None
    beta_lim: float
    beta0_navire: float
    delta_0: float
    ancres: tuple[tuple[float, float], ...]

    def _serie(self, beta: float) -> float:
        return self.serie.C_Q(beta) if self.couple else self.serie.C_T(beta)

    def delta(self, beta: float) -> float:
        if self.beta_lim <= beta <= 0.5 * math.pi and self.delta_0 != 0.0:
            return self.delta_0 * (0.5 * math.pi - beta) / (0.5 * math.pi - self.beta0_navire)
        return 0.0

    def s(self, beta: float) -> float:
        ancres = self.ancres
        if beta <= ancres[0][0]:
            return ancres[0][1]
        for (a, sa), (b, sb) in zip(ancres, ancres[1:]):
            if beta <= b:
                return sa + (sb - sa) * (beta - a) / (b - a)
        return ancres[-1][1]

    def hors_polynome(self, beta: float) -> float:
        """C(β) par la série ancrée (utilisée hors de [0, β_lim])."""
        return self.s(beta) * self._serie(beta + self.delta(beta))

    def valeur(self, beta: float) -> float:
        """C(β) partout (polynôme du navire dans [0, β_lim] s'il existe)."""
        if self.polynome is not None and 0.0 <= beta <= self.beta_lim:
            J = FACTEUR_07PI * math.tan(beta)
            return _polynome(self.polynome, J) / facteur_K(J)
        return self.hors_polynome(beta)


def construire_courbe(serie: SerieB4_70, couple: bool, polynome: Sequence[float] | None, J_lim: float,
                      ancres_deg: Sequence[float], ancres_s: Sequence[float]) -> CourbeAncree:
    """Courbe ancrée d'une hélice (ESTIME, voir l'en-tête).

    `polynome` : (c0, c1, c2) du K_T (ou K_Q) du navire au 1er quadrant, ou None (s(0) doit alors être donné parmi les
    ancres, et aucun décalage n'est appliqué). `ancres_deg`, `ancres_s` : ancres du navire.toml, de −180 à 180°,
    hors de ]0, β_lim] ; les ancres à 0 et β_lim sont calculées (continuité) quand le polynôme est donné.
    """
    if len(ancres_deg) != len(ancres_s) or len(ancres_deg) < 2:
        raise ValueError("ancres : listes de même longueur, au moins deux points attendues")
    if list(ancres_deg) != sorted(ancres_deg) or len(set(ancres_deg)) != len(ancres_deg):
        raise ValueError(f"ancres_beta_deg strictement croissantes attendues : {list(ancres_deg)}")
    if ancres_deg[0] != -180.0 or ancres_deg[-1] != 180.0:
        raise ValueError("ancres_beta_deg : de −180 à 180° (courbe périodique)")
    if ancres_s[0] != ancres_s[-1]:
        raise ValueError("ancres : même facteur à −180 et 180° (courbe périodique)")
    if any(not (s > 0.0 and math.isfinite(s)) for s in ancres_s):
        raise ValueError(f"ancres : facteurs > 0 attendus ({list(ancres_s)})")
    beta_lim = beta_de_J(J_lim)
    ancres = [(math.radians(b), float(s)) for b, s in zip(ancres_deg, ancres_s)]
    if polynome is None:
        if not any(b == 0.0 for b, _ in ancres):
            raise ValueError("ancres : sans polynôme du navire, une ancre à β = 0 est exigée")
        return CourbeAncree(serie, couple, None, beta_lim, 0.0, 0.0, tuple(ancres))
    if any(0.0 <= b <= beta_lim for b, _ in ancres):
        raise ValueError("ancres : aucune ancre dans [0, β_lim] (calculées par continuité avec le polynôme)")
    poly = tuple(float(c) for c in polynome)
    f_serie = serie.K_Q if couple else serie.K_T
    beta0_serie = beta_de_J(_zero_premier_quadrant(f_serie))
    try:
        beta0_navire = beta_de_J(_zero_premier_quadrant(lambda J: _polynome(poly, J), J_haut=5.0))
    except ValueError:
        beta0_navire = beta0_serie
    delta_0 = beta0_serie - beta0_navire
    provisoire = CourbeAncree(serie, couple, poly, beta_lim, beta0_navire, delta_0, ((0.0, 1.0),))
    C_serie_0 = provisoire._serie(0.0)
    C_serie_lim = provisoire._serie(beta_lim + provisoire.delta(beta_lim))
    s_0 = (_polynome(poly, 0.0) / facteur_K(0.0)) / C_serie_0
    J_l = FACTEUR_07PI * math.tan(beta_lim)
    s_lim = (_polynome(poly, J_l) / facteur_K(J_l)) / C_serie_lim
    if not (s_0 > 0.0 and s_lim > 0.0):
        raise ValueError(f"ancrage impossible : facteurs de continuité s(0) = {s_0:.4f}, s(β_lim) = {s_lim:.4f} "
                         "(polynôme et série de signes opposés)")
    ancres += [(0.0, s_0), (beta_lim, s_lim)]
    ancres.sort()
    return CourbeAncree(serie, couple, poly, beta_lim, beta0_navire, delta_0, tuple(ancres))
