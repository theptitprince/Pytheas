# ETDEL © 2026 — marée : base harmonique, arguments astronomiques, corrections nodales, prédiction (J12, § 7)
"""Marée harmonique (J12) : constituants, arguments astronomiques V, corrections nodales f et u, prédiction des hauteurs
et des facteurs d'un champ harmonique, pleines et basses mers, repérage d'un atlas horaire de courants.

Convention (Schureman 1958 ; Foreman 1977 ; Pawlowicz et al. 2002, T_TIDE) : pour un constituant k,

    h(t) = Z0 + Σ_k f_k(t)·A_k·cos(V_k(t) + u_k(t) − G_k)

V_k : argument d'équilibre à Greenwich à l'instant t (UTC) ; f_k, u_k : facteur et angle nodaux ; A_k : amplitude (m) ;
G_k : situation (phase) rapportée à Greenwich et au temps universel (« situation G », Simon 2007, § 4). En posant
Xc = A·cos G et Xs = A·sin G, h(t) = Z0 + Σ_k [Xc_k·c_k(t) + Xs_k·s_k(t)] avec c = f·cos(V + u), s = f·sin(V + u) :
la même forme sert aux hauteurs d'un port et à un champ (courant u, v ou hauteur η sur une grille).

Arguments astronomiques : longitudes moyennes de la Lune s, du Soleil h, du périgée lunaire p, du nœud ascendant N et
du périhélie p1, d'après Meeus (1998, chap. 22 et 47 ; formules reprises par la documentation FES du CNES), temps
compté en siècles juliens depuis J2000,0 ; le temps universel est pris pour le temps terrestre (écart ΔT ≈ 69 s
négligé : 0,02° sur la phase de M2). Heure lunaire moyenne τ = 15°·(heures UT depuis minuit) + h − s. Nombres de
Doodson (τ, s, h, p, N′ = −N, p1) et phase de base en quarts de tour : table de Foreman (1977, annexe ; mêmes valeurs
dans T_TIDE), vitesses angulaires comparées aux valeurs publiées de la NOAA (CO-OPS) dans les tests.

Corrections nodales : formules de Schureman (1958, formules 73 à 78, 149, 215, 227, 235) en fonction de l'inclinaison
I de l'orbite lunaire sur l'équateur et des angles ν, ξ, ν′, ν″ (mêmes formules et constantes dans la documentation FES
du CNES et dans NEMO) ; constituants composés (ondes de petits fonds) : produit des f et somme des u des ondes mères
(Foreman 1977 ; Simon 2007). Ondes solaires : f = 1, u = 0.

Le prédicteur fige f et u à l'instant de référence (début de l'exercice) : sur un exercice de quelques heures ou jours,
f(M2) varie de moins de 10⁻⁵ par jour (cycle nodal de 18,61 ans) ; le calcul reste ainsi une fonction pure du temps,
un produit matrice-vecteur par appel, identique au bit près à chaque appel (aucun état caché). Les fonctions de série
(`hauteurs_serie`, `extremes`) recalculent f et u à chaque instant (analyse et validation sur une année).

Numpy pur, aucune autre dépendance (utilisé par le serveur à chaque pas de 20 ms et par l'atelier).

0.29.0 : marée d'un monde (scénarios VE et ME de la Manche, ports de marée, cours d'eau), en fin de module.
"""

from __future__ import annotations

import math
import zipfile
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np

DEG = math.pi / 180.0
SECONDES_PAR_JOUR = 86400.0
J2000_UNIX = 946728000.0          # 2000-01-01 12:00:00 UTC en secondes Unix (époque J2000,0, ΔT négligé)
SIECLE_JULIEN_S = 36525.0 * SECONDES_PAR_JOUR

# Longitudes moyennes (degrés) et leurs dérivées (degrés par siècle julien), Meeus (1998) :
# s = 218,3164477 + 481267,88123421 T (chap. 47, L′) ; N = 125,0445479 − 1934,1362891 T ; p = 83,3532465
# + 4069,0137287 T ; h = s − D avec D = 297,8501921 + 445267,1114034 T ; p1 = h − g avec g (anomalie moyenne du
# Soleil) = 357,5291092 + 35999,0502909 T. Termes en T² négligés (moins de 0,002° sur 25 ans).
_S0, _S1 = 218.3164477, 481267.88123421
_D0, _D1 = 297.8501921, 445267.1114034
_G0, _G1 = 357.5291092, 35999.0502909
_N0, _N1 = 125.0445479, -1934.1362891
_P0, _P1 = 83.3532465, 4069.0137287
_H0, _H1 = _S0 - _D0, _S1 - _D1
_PS0, _PS1 = _H0 - _G0, _H1 - _G1

# Vitesses des arguments (degrés par heure) : τ, s, h, p, N′ (= −N), p1.
_HEURES_PAR_SIECLE = 36525.0 * 24.0
VITESSES_ARGUMENTS = np.array([
    15.0 + (_H1 - _S1) / _HEURES_PAR_SIECLE,
    _S1 / _HEURES_PAR_SIECLE,
    _H1 / _HEURES_PAR_SIECLE,
    _P1 / _HEURES_PAR_SIECLE,
    -_N1 / _HEURES_PAR_SIECLE,
    _PS1 / _HEURES_PAR_SIECLE,
])

# Constantes de Schureman (1958) : obliquité de l'écliptique ω = 23,452°, inclinaison de l'orbite lunaire sur
# l'écliptique i = 5,145° ; valeurs moyennes des termes d'obliquité (formules 73 à 78 et 149, les mêmes dans la
# documentation FES du CNES) ; rapports solaire/lunaire 0,3347 (K1, formule 224) et 0,0727 (K2, formule 232).
_OMEGA = 23.452 * DEG
_INCL = 5.145 * DEG
_MOY_MM = 0.5021
_MOY_MF = 0.1578
_MOY_O1 = 0.3800
_MOY_J1 = 0.7214
_MOY_OO1 = 0.0164
_MOY_M2 = 0.9154
# Valeur moyenne de cos⁶(I/2) pour M3 (Schureman 1958, formule 149) : cos⁶(ω/2)·cos⁶(i/2) = 0,8758 (recalculée).
_MOY_M3 = 0.8758


@dataclass(frozen=True)
class Constituant:
    """Constituant harmonique : nombres de Doodson (τ, s, h, p, N′, p1), phase de base (quarts de tour) et
    composition nodale (ondes de base et exposants : f = Π f_b^|n|, u = Σ n·u_b)."""
    nom: str
    doodson: tuple[int, int, int, int, int, int]
    phase_quarts: int
    noeud: tuple[tuple[str, int], ...]

    @property
    def vitesse_deg_h(self) -> float:
        return float(np.dot(self.doodson, VITESSES_ARGUMENTS))

    @property
    def omega(self) -> float:
        """Vitesse angulaire (rad/s)."""
        return self.vitesse_deg_h * DEG / 3600.0


def _c(nom, doodson, quarts, noeud=()):
    return Constituant(nom, tuple(doodson), quarts, tuple(noeud))


# Table des constituants, dans l'ordre de priorité de l'analyse (critère de Rayleigh : un constituant n'est retenu que
# s'il est séparé de tous ceux déjà retenus). Nombres de Doodson et phases : Foreman (1977) ; ondes composées :
# somme des ondes mères (M4 = 2·M2, MS4 = M2 + S2, 2SM2 = 2·S2 − M2…). Ordre : ESTIME, importance attendue en Manche
# Est et en estuaire de Seine (ondes de petits fonds après les semi-diurnes principales), d'après les amplitudes
# relatives de Simon (2007) ; il ne joue que si deux ondes ne sont pas séparables sur la durée analysée.
CONSTITUANTS: dict[str, Constituant] = {c.nom: c for c in (
    _c("M2", (2, 0, 0, 0, 0, 0), 0, (("M2", 1),)),
    _c("S2", (2, 2, -2, 0, 0, 0), 0),
    _c("N2", (2, -1, 0, 1, 0, 0), 0, (("M2", 1),)),
    _c("K2", (2, 2, 0, 0, 0, 0), 0, (("K2", 1),)),
    _c("K1", (1, 1, 0, 0, 0, 0), 1, (("K1", 1),)),
    _c("O1", (1, -1, 0, 0, 0, 0), -1, (("O1", 1),)),
    _c("M4", (4, 0, 0, 0, 0, 0), 0, (("M2", 2),)),
    _c("MS4", (4, 2, -2, 0, 0, 0), 0, (("M2", 1),)),
    _c("MN4", (4, -1, 0, 1, 0, 0), 0, (("M2", 2),)),
    _c("M6", (6, 0, 0, 0, 0, 0), 0, (("M2", 3),)),
    _c("2MS6", (6, 2, -2, 0, 0, 0), 0, (("M2", 2),)),
    _c("2MN6", (6, -1, 0, 1, 0, 0), 0, (("M2", 3),)),
    _c("L2", (2, 1, 0, -1, 0, 0), 2, (("L2", 1),)),
    _c("MU2", (2, -2, 2, 0, 0, 0), 0, (("M2", 1),)),
    _c("NU2", (2, -1, 2, -1, 0, 0), 0, (("M2", 1),)),
    _c("2N2", (2, -2, 0, 2, 0, 0), 0, (("M2", 1),)),
    _c("P1", (1, 1, -2, 0, 0, 0), -1),
    _c("Q1", (1, -2, 0, 1, 0, 0), -1, (("O1", 1),)),
    _c("T2", (2, 2, -3, 0, 0, 1), 0),
    _c("LAMBDA2", (2, 1, -2, 1, 0, 0), 2, (("M2", 1),)),
    _c("SA", (0, 0, 1, 0, 0, -1), 0),
    _c("SSA", (0, 0, 2, 0, 0, 0), 0),
    _c("MF", (0, 2, 0, 0, 0, 0), 0, (("MF", 1),)),
    _c("MM", (0, 1, 0, -1, 0, 0), 0, (("MM", 1),)),
    _c("MSF", (0, 2, -2, 0, 0, 0), 0, (("M2", -1),)),
    _c("2SM2", (2, 4, -4, 0, 0, 0), 0, (("M2", -1),)),
    _c("MK4", (4, 2, 0, 0, 0, 0), 0, (("M2", 1), ("K2", 1))),
    _c("SN4", (4, 1, -2, 1, 0, 0), 0, (("M2", 1),)),
    _c("S4", (4, 4, -4, 0, 0, 0), 0),
    _c("MSN6", (6, 1, -2, 1, 0, 0), 0, (("M2", 2),)),
    _c("2SM6", (6, 4, -4, 0, 0, 0), 0, (("M2", 1),)),
    _c("M8", (8, 0, 0, 0, 0, 0), 0, (("M2", 4),)),
    _c("3MS8", (8, 2, -2, 0, 0, 0), 0, (("M2", 3),)),
    _c("M3", (3, 0, 0, 0, 0, 0), 2, (("M3", 1),)),
    _c("MK3", (3, 1, 0, 0, 0, 0), 1, (("M2", 1), ("K1", 1))),
    _c("MO3", (3, -1, 0, 0, 0, 0), -1, (("M2", 1), ("O1", 1))),
    _c("SK3", (3, 3, -2, 0, 0, 0), 1, (("K1", 1),)),
    _c("J1", (1, 2, 0, -1, 0, 0), 1, (("J1", 1),)),
    _c("OO1", (1, 3, 0, 0, 0, 0), 1, (("OO1", 1),)),
    _c("2Q1", (1, -3, 0, 2, 0, 0), -1, (("O1", 1),)),
    _c("SIGMA1", (1, -3, 2, 0, 0, 0), -1, (("O1", 1),)),
    _c("RHO1", (1, -2, 2, -1, 0, 0), -1, (("O1", 1),)),
    _c("R2", (2, 2, -1, 0, 0, -1), 2),
)}
NOMS_CONSTITUANTS: tuple[str, ...] = tuple(CONSTITUANTS)


class ErreurMaree(ValueError):
    pass


def constituant(nom: str) -> Constituant:
    try:
        return CONSTITUANTS[nom]
    except KeyError:
        raise ErreurMaree(f"constituant inconnu : {nom!r} (connus : {', '.join(NOMS_CONSTITUANTS)})") from None


# ---------------------------------------------------------------------------------------------------------------------
# Arguments astronomiques et corrections nodales
# ---------------------------------------------------------------------------------------------------------------------

def arguments_astronomiques(t_unix) -> np.ndarray:
    """Arguments (τ, s, h, p, N′, p1) en degrés à l'instant t (secondes Unix, UTC), forme (6,) + forme de t."""
    t = np.asarray(t_unix, dtype=np.float64)
    T = (t - J2000_UNIX) / SIECLE_JULIEN_S
    s = _S0 + _S1 * T
    h = _H0 + _H1 * T
    p = _P0 + _P1 * T
    n = _N0 + _N1 * T
    p1 = _PS0 + _PS1 * T
    heures_ut = np.mod(t, SECONDES_PAR_JOUR) / 3600.0
    tau = 15.0 * heures_ut + h - s
    return np.stack([tau, s, h, p, -n, p1])


def _angles_lunaires(t_unix):
    """I, ν, ξ, ν′, 2ν″ (rad) et P = p − ξ (rad) à l'instant t (Schureman 1958, formules 191 à 233)."""
    args = arguments_astronomiques(t_unix)
    n = -args[4] * DEG
    p = args[3] * DEG
    cos_i = math.cos(_INCL) * math.cos(_OMEGA) - math.sin(_INCL) * math.sin(_OMEGA) * np.cos(n)
    grand_i = np.arccos(cos_i)
    # tan ½(N − ξ + ν) = [cos ½(ω − i) / cos ½(ω + i)]·tan ½N ; tan ½(N − ξ − ν) = [sin ½(ω − i) / sin ½(ω + i)]·tan ½N
    k1 = math.cos(0.5 * (_OMEGA - _INCL)) / math.cos(0.5 * (_OMEGA + _INCL))
    k2 = math.sin(0.5 * (_OMEGA - _INCL)) / math.sin(0.5 * (_OMEGA + _INCL))
    # N ramené dans ]−π, π] pour que les arc-tangentes restent sur la bonne branche.
    n_r = np.mod(n + math.pi, 2.0 * math.pi) - math.pi
    a = np.arctan(k1 * np.tan(0.5 * n_r))
    b = np.arctan(k2 * np.tan(0.5 * n_r))
    nu = a - b
    xi = n_r - a - b
    sin2i = np.sin(2.0 * grand_i)
    nu_p = np.arctan2(sin2i * np.sin(nu), sin2i * np.cos(nu) + 0.3347)
    sini2 = np.sin(grand_i) ** 2
    deux_nu_pp = np.arctan2(sini2 * np.sin(2.0 * nu), sini2 * np.cos(2.0 * nu) + 0.0727)
    return grand_i, nu, xi, nu_p, deux_nu_pp, p - xi


def _noeuds_de_base(t_unix) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """f et u (rad) des ondes de base de Schureman (1958) à l'instant t."""
    grand_i, nu, xi, nu_p, deux_nu_pp, grand_p = _angles_lunaires(t_unix)
    sin_i = np.sin(grand_i)
    cos_i2 = np.cos(0.5 * grand_i)
    sin_i2 = np.sin(0.5 * grand_i)
    sin2i = np.sin(2.0 * grand_i)
    zero = np.zeros_like(grand_i)
    f_m2 = cos_i2 ** 4 / _MOY_M2                                            # formule 78
    u_m2 = 2.0 * xi - 2.0 * nu
    # L2 (formules 215, 213, 214) : 1/Ra = √(1 − 12 tan²(I/2) cos 2P + 36 tan⁴(I/2)),
    # tan R = sin 2P / (1/(6 tan²(I/2)) − cos 2P), P = p − ξ.
    t2 = np.tan(0.5 * grand_i) ** 2
    inv_ra = np.sqrt(1.0 - 12.0 * t2 * np.cos(2.0 * grand_p) + 36.0 * t2 * t2)
    grand_r = np.arctan2(np.sin(2.0 * grand_p), 1.0 / (6.0 * t2) - np.cos(2.0 * grand_p))
    return {
        "M2": (f_m2, u_m2),
        "O1": (sin_i * cos_i2 ** 2 / _MOY_O1, 2.0 * xi - nu),                 # formule 75
        "K1": (np.sqrt(0.8965 * sin2i ** 2 + 0.6001 * sin2i * np.cos(nu) + 0.1006), -nu_p),   # formule 227
        "K2": (np.sqrt(19.0444 * sin_i ** 4 + 2.7702 * sin_i ** 2 * np.cos(2.0 * nu) + 0.0981), -deux_nu_pp),  # 235
        "J1": (sin2i / _MOY_J1, -nu),                                          # formule 76
        "OO1": (sin_i * sin_i2 ** 2 / _MOY_OO1, -2.0 * xi - nu),               # formule 77
        "MF": (sin_i ** 2 / _MOY_MF, -2.0 * xi),                               # formule 74
        "MM": ((2.0 / 3.0 - sin_i ** 2) / _MOY_MM, zero),                      # formule 73
        "M3": (cos_i2 ** 6 / _MOY_M3, 3.0 * xi - 3.0 * nu),                     # formule 149
        "L2": (f_m2 * inv_ra, u_m2 - grand_r),
    }


def noeuds(noms: Sequence[str], t_unix) -> tuple[np.ndarray, np.ndarray]:
    """Facteurs f et angles u (rad) des constituants `noms` à l'instant t : formes (K,) + forme de t."""
    t = np.asarray(t_unix, dtype=np.float64)
    base = _noeuds_de_base(t)
    f = np.ones((len(noms),) + t.shape)
    u = np.zeros((len(noms),) + t.shape)
    for k, nom in enumerate(noms):
        for onde, n in constituant(nom).noeud:
            fb, ub = base[onde]
            f[k] = f[k] * fb ** abs(n)
            u[k] = u[k] + n * ub
    return f, u


def arguments_v(noms: Sequence[str], t_unix) -> np.ndarray:
    """Arguments d'équilibre V (rad, non réduits) des constituants à l'instant t : forme (K,) + forme de t."""
    args = arguments_astronomiques(t_unix)
    d = np.array([constituant(n).doodson for n in noms], dtype=np.float64)
    q = np.array([constituant(n).phase_quarts for n in noms], dtype=np.float64)
    v = np.tensordot(d, args, axes=(1, 0))
    v = v + (90.0 * q).reshape((len(noms),) + (1,) * (v.ndim - 1))
    return v * DEG


def vitesses(noms: Sequence[str]) -> np.ndarray:
    """Vitesses angulaires (rad/s)."""
    return np.array([constituant(n).omega for n in noms], dtype=np.float64)


def selection_rayleigh(noms_candidats: Iterable[str], duree_s: float, critere: float = 1.0) -> tuple[str, ...]:
    """Constituants retenus par le critère de Rayleigh : |Δω|·durée ≥ critère·2π avec chacun des constituants déjà
    retenus, dans l'ordre de priorité de `noms_candidats` (Foreman 1977 ; Pawlowicz et al. 2002). Le niveau moyen Z0
    compte comme une onde de fréquence nulle (SA n'est retenue que sur une année au moins)."""
    retenus: list[str] = []
    frequences = [0.0]
    for nom in noms_candidats:
        w = constituant(nom).omega
        if all(abs(w - f) * duree_s >= critere * 2.0 * math.pi for f in frequences):
            retenus.append(nom)
            frequences.append(w)
    return tuple(retenus)


# ---------------------------------------------------------------------------------------------------------------------
# Constantes harmoniques d'un port
# ---------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class ConstantesPort:
    """Constantes harmoniques d'un port : hauteurs au-dessus du ZH du port.

    z0 : niveau moyen au-dessus du ZH (m) ; zh_ign69 : cote du ZH en IGN69 (m) ou None ; amplitudes (m) ; phases
    (rad) : situation G rapportée à Greenwich et au temps universel."""
    nom: str
    lat: float
    lon: float
    z0: float
    zh_ign69: float | None
    noms: tuple[str, ...]
    amplitudes: np.ndarray
    phases: np.ndarray
    source: str
    ecart_type_residu: float

    def __post_init__(self) -> None:
        a = np.asarray(self.amplitudes, dtype=np.float64)
        g = np.asarray(self.phases, dtype=np.float64)
        if a.shape != (len(self.noms),) or g.shape != (len(self.noms),):
            raise ErreurMaree(f"{self.nom} : {len(self.noms)} constituants mais amplitudes {a.shape}, phases {g.shape}")
        for n in self.noms:
            constituant(n)
        object.__setattr__(self, "noms", tuple(self.noms))
        object.__setattr__(self, "amplitudes", a)
        object.__setattr__(self, "phases", g)

    def __eq__(self, autre) -> bool:
        if not isinstance(autre, ConstantesPort):
            return NotImplemented
        return (self.nom, self.lat, self.lon, self.z0, self.zh_ign69, self.noms, self.source,
                self.ecart_type_residu) == (autre.nom, autre.lat, autre.lon, autre.z0, autre.zh_ign69, autre.noms,
                                            autre.source, autre.ecart_type_residu) \
            and np.array_equal(self.amplitudes, autre.amplitudes) and np.array_equal(self.phases, autre.phases)

    __hash__ = None

    def vers_dict(self) -> dict:
        """Forme JSON (phases en degrés, plus lisibles ; G dans [0, 360[)."""
        return {
            "nom": self.nom, "lat": self.lat, "lon": self.lon, "z0": self.z0, "zh_ign69": self.zh_ign69,
            "noms": list(self.noms), "amplitudes": [float(a) for a in self.amplitudes],
            "phases_deg": [float(np.mod(np.degrees(g), 360.0)) for g in self.phases],
            "source": self.source, "ecart_type_residu": self.ecart_type_residu,
        }

    @staticmethod
    def depuis_dict(d: dict) -> "ConstantesPort":
        return ConstantesPort(
            nom=str(d["nom"]), lat=float(d["lat"]), lon=float(d["lon"]), z0=float(d["z0"]),
            zh_ign69=None if d.get("zh_ign69") is None else float(d["zh_ign69"]), noms=tuple(d["noms"]),
            amplitudes=np.array(d["amplitudes"], dtype=np.float64),
            phases=np.radians(np.array(d["phases_deg"], dtype=np.float64)),
            source=str(d.get("source", "")), ecart_type_residu=float(d.get("ecart_type_residu", float("nan"))),
        )


def hauteurs_serie(constantes: ConstantesPort, t_unix) -> np.ndarray:
    """Hauteur au-dessus du ZH du port aux instants t (f et u recalculés à chaque instant)."""
    t = np.asarray(t_unix, dtype=np.float64)
    if not constantes.noms:
        return np.full(t.shape, constantes.z0)
    v = arguments_v(constantes.noms, t)
    f, u = noeuds(constantes.noms, t)
    forme = (len(constantes.noms),) + (1,) * t.ndim
    a = constantes.amplitudes.reshape(forme)
    g = constantes.phases.reshape(forme)
    return constantes.z0 + np.sum(f * a * np.cos(v + u - g), axis=0)


def _derivee_serie(constantes: ConstantesPort, t: np.ndarray) -> np.ndarray:
    """dh/dt (m/s) ; la dérivée de f et u (cycle de 18,61 ans) est négligée."""
    v = arguments_v(constantes.noms, t)
    f, u = noeuds(constantes.noms, t)
    forme = (len(constantes.noms),) + (1,) * t.ndim
    a = constantes.amplitudes.reshape(forme)
    g = constantes.phases.reshape(forme)
    w = vitesses(constantes.noms).reshape(forme)
    return -np.sum(f * a * w * np.sin(v + u - g), axis=0)


@dataclass(frozen=True)
class Extremes:
    """Pleines et basses mers : instants (s Unix), hauteurs (m au-dessus du ZH), pleine_mer (vrai : PM)."""
    t: np.ndarray
    hauteurs: np.ndarray
    pleine_mer: np.ndarray

    def pleines_mers(self) -> tuple[np.ndarray, np.ndarray]:
        return self.t[self.pleine_mer], self.hauteurs[self.pleine_mer]

    def basses_mers(self) -> tuple[np.ndarray, np.ndarray]:
        return self.t[~self.pleine_mer], self.hauteurs[~self.pleine_mer]


def extremes(constantes: ConstantesPort, t0: float, t1: float, pas: float = 600.0) -> Extremes:
    """Pleines et basses mers entre t0 et t1 (s Unix) : changements de signe de dh/dt sur une grille de pas `pas` (s),
    affinés par dichotomie (40 itérations : précision bien meilleure que la seconde). Les tenues du plein et les
    doubles pleines mers (aguet de la Seine) donnent plusieurs extrêmes : tous sont rendus."""
    if not (t1 > t0) or not (pas > 0.0):
        raise ErreurMaree("extremes : il faut t1 > t0 et pas > 0")
    n = int(math.ceil((t1 - t0) / pas))
    grille = t0 + pas * np.arange(n + 1, dtype=np.float64)
    grille[-1] = min(grille[-1], t1)
    d = _derivee_serie(constantes, grille)
    i = np.nonzero((d[:-1] > 0.0) & (d[1:] <= 0.0) | (d[:-1] < 0.0) & (d[1:] >= 0.0))[0]
    a = grille[i].copy()
    b = grille[i + 1].copy()
    da = d[i].copy()
    for _ in range(40):
        m = 0.5 * (a + b)
        dm = _derivee_serie(constantes, m)
        meme = np.sign(dm) == np.sign(da)
        a = np.where(meme, m, a)
        da = np.where(meme, dm, da)
        b = np.where(meme, b, m)
    t = 0.5 * (a + b)
    return Extremes(t=t, hauteurs=hauteurs_serie(constantes, t), pleine_mer=d[i] > 0.0)


# ---------------------------------------------------------------------------------------------------------------------
# Prédicteur (serveur)
# ---------------------------------------------------------------------------------------------------------------------

class Predicteur:
    """Prédiction des hauteurs de plusieurs ports et des facteurs d'un champ harmonique, f et u figés à t_ref.

    Les constituants du prédicteur sont l'union, dans l'ordre de la table, de ceux des ports et de `noms` (champ).
    hauteurs(t) = z0 + Xc·c(t) + Xs·s(t), c = f·cos(ω·(t − t_ref) + V0 + u), s = f·sin(…) : un cosinus et un sinus par
    constituant puis un produit matrice-vecteur. Aucun état modifié après la construction (picklable)."""

    def __init__(self, t_ref: float, ports: Sequence[ConstantesPort] = (), noms: Sequence[str] = ()) -> None:
        t_ref = float(t_ref)
        voulus = set(noms)
        for p in ports:
            voulus.update(p.noms)
        self.t_ref = t_ref
        self.noms: tuple[str, ...] = tuple(n for n in NOMS_CONSTITUANTS if n in voulus)
        self.ports: tuple[str, ...] = tuple(p.nom for p in ports)
        k = len(self.noms)
        self._omega = vitesses(self.noms) if k else np.zeros(0)
        if k:
            v0 = arguments_v(self.noms, t_ref)
            f, u = noeuds(self.noms, t_ref)
            self._f = np.asarray(f, dtype=np.float64)
            self._phi0 = np.mod(np.asarray(v0 + u, dtype=np.float64), 2.0 * math.pi)
        else:
            self._f = np.zeros(0)
            self._phi0 = np.zeros(0)
        indice = {n: i for i, n in enumerate(self.noms)}
        self._z0 = np.array([p.z0 for p in ports], dtype=np.float64)
        self._xc = np.zeros((len(ports), k))
        self._xs = np.zeros((len(ports), k))
        for j, p in enumerate(ports):
            for n, a, g in zip(p.noms, p.amplitudes, p.phases):
                self._xc[j, indice[n]] = a * math.cos(g)
                self._xs[j, indice[n]] = a * math.sin(g)

    def facteurs(self, t_unix: float) -> tuple[np.ndarray, np.ndarray]:
        """(c, s) : f·cos(V + u) et f·sin(V + u) de chaque constituant à l'instant t (f, u figés à t_ref).
        Un champ X se calcule par X(t) = Σ_k [Xc_k·c_k + Xs_k·s_k] avec Xc = A·cos G, Xs = A·sin G."""
        phi = self._omega * (float(t_unix) - self.t_ref) + self._phi0
        return self._f * np.cos(phi), self._f * np.sin(phi)

    def hauteurs(self, t_unix: float) -> np.ndarray:
        """Hauteur au-dessus du ZH de chaque port (m), dans l'ordre des ports donnés."""
        c, s = self.facteurs(t_unix)
        return self._z0 + self._xc @ c + self._xs @ s

    def indices(self, noms: Sequence[str]) -> np.ndarray:
        """Position, dans les facteurs du prédicteur, de chacun des constituants `noms` (champ harmonique)."""
        indice = {n: i for i, n in enumerate(self.noms)}
        try:
            return np.array([indice[n] for n in noms], dtype=np.intp)
        except KeyError as e:
            raise ErreurMaree(f"constituant {e.args[0]!r} absent du prédicteur") from None


# ---------------------------------------------------------------------------------------------------------------------
# Atlas horaire de courants (SHOM) : heure relative à l'étale du port de référence et coefficient
# ---------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class RepereAtlas:
    """Repérage d'un instant dans un atlas : heure relative à la PM (ou BM) du port de référence (h, négative avant),
    coefficient de la marée, échéance inférieure et poids de la supérieure, poids de l'état de vive-eau (0 au
    coefficient de morte-eau, 1 à celui de vive-eau, extrapolé linéairement au-delà)."""
    heure: float
    coefficient: float
    indice_heure: int
    poids_heure: float
    poids_coefficient: float


class ReperageAtlas:
    """Repérage d'un atlas de courants du SHOM (échéances de −6 h à +6 h autour de la PM, ou de la BM, d'un port de
    référence ; états de morte-eau moyenne, coefficient 45, et de vive-eau moyenne, coefficient 95).

    - Étales du port de référence : prédites par ses constantes harmoniques (`extremes`) ; PM (ou BM) principales
      seulement (`etales_principales`). Table calculée une fois sur [t_debut, t_fin] (déterministe) ; hors de la
      table, calcul direct (fonction pure du temps).
    - Coefficient : marnage semi-diurne R au port du coefficient à l'instant de sa PM (`marnage_semi_diurne` :
      deux fois l'enveloppe des seules ondes semi-diurnes, comme le coefficient du SHOM, « marnage semi-diurne de la
      formule harmonique » rapporté à une unité de Brest), ramené linéairement à l'échelle des atlas :
      C = c_me + (c_ve − c_me)·(R − R_me)/(R_ve − R_me), R_ve et R_me marnages moyens de vive-eau et de morte-eau du
      port (RAM du SHOM : PMVE − BMVE et PMME − BMME). ESTIME : la formule exacte du SHOM n'est pas publiée en données
      ouvertes ; cette échelle donne 45 et 95 aux marées moyennes de morte-eau et de vive-eau qui définissent les deux
      états de l'atlas. Contrôle (Brest, vive-eau du 9 au 14 mars 2024) : à 1 ou 2 points des coefficients du SHOM
      publiés (maree.info). Le coefficient associé à une étale de référence est celui de la PM du port du coefficient
      la plus proche.
    - Échéance retenue : l'étale de référence la plus proche de t ; interpolation linéaire en heure et en coefficient
      (méthode d'emploi des atlas de courants de marée du SHOM)."""

    def __init__(self, reference: ConstantesPort, port_coefficient: ConstantesPort, marnage_ve: float,
                 marnage_me: float, t_debut: float, t_fin: float, heures: Sequence[float], etale: str = "PM",
                 coefficients: tuple[float, float] = (45.0, 95.0)) -> None:
        if not marnage_ve > marnage_me > 0.0:
            raise ErreurMaree("ReperageAtlas : il faut marnage de vive-eau > marnage de morte-eau > 0")
        if etale not in ("PM", "BM"):
            raise ErreurMaree("ReperageAtlas : étale « PM » ou « BM »")
        self.reference = reference
        self.port_coefficient = port_coefficient
        self.etale = etale
        self.marnage_ve = float(marnage_ve)
        self.marnage_me = float(marnage_me)
        self.heures = np.asarray(heures, dtype=np.float64)
        if self.heures.ndim != 1 or self.heures.size < 2 or np.any(np.diff(self.heures) <= 0.0):
            raise ErreurMaree("ReperageAtlas : échéances croissantes attendues")
        self.coefficients = (float(coefficients[0]), float(coefficients[1]))
        self.t_debut = float(t_debut)
        self.t_fin = float(t_fin)
        self._etales, self._coef = self._table(self.t_debut, self.t_fin)

    def _table(self, t0: float, t1: float) -> tuple[np.ndarray, np.ndarray]:
        marge = 2.0 * SECONDES_PAR_JOUR
        etales = etales_principales(extremes(self.reference, t0 - marge, t1 + marge, pas=600.0),
                                    pleine=self.etale == "PM", niveau_moyen=self.reference.z0)
        tc, cc = self.coefficients_du_port(extremes(self.port_coefficient, t0 - 2 * marge, t1 + 2 * marge, 600.0))
        if tc.size == 0 or etales.size == 0:
            raise ErreurMaree("ReperageAtlas : aucune étale prédite")
        j = np.searchsorted(tc, etales)
        j0 = np.clip(j - 1, 0, tc.size - 1)
        j1 = np.clip(j, 0, tc.size - 1)
        plus_proche = np.where(np.abs(tc[j0] - etales) <= np.abs(tc[j1] - etales), j0, j1)
        return etales, cc[plus_proche]

    def coefficients_du_port(self, ext: Extremes) -> tuple[np.ndarray, np.ndarray]:
        """Instants des PM du port du coefficient et coefficient de chacune (échelle de l'atlas)."""
        tpm = etales_principales(ext, pleine=True, niveau_moyen=self.port_coefficient.z0)
        if tpm.size == 0:
            return tpm, tpm
        marnage = marnage_semi_diurne(self.port_coefficient, tpm)
        c_me, c_ve = self.coefficients
        return tpm, c_me + (c_ve - c_me) * (marnage - self.marnage_me) / (self.marnage_ve - self.marnage_me)

    def reperer_rapide(self, t_unix: float) -> tuple[int, float, float]:
        """(indice de l'échéance inférieure, poids de la supérieure, poids de la vive-eau) : comme `reperer`, en
        flottants Python (appelé à chaque pas du serveur)."""
        t = float(t_unix)
        if not self.t_debut <= t <= self.t_fin:
            r = self.reperer(t)
            return r.indice_heure, r.poids_heure, r.poids_coefficient
        etales = self._etales
        j = int(np.searchsorted(etales, t))
        candidats = [x for x in (j - 1, j) if 0 <= x < etales.size]
        i = min(candidats, key=lambda x: (abs(float(etales[x]) - t), x))
        heure = (t - float(etales[i])) / 3600.0
        premiere, derniere = float(self.heures[0]), float(self.heures[-1])
        h = min(max(heure, premiere), derniere)
        k = int(np.searchsorted(self.heures, h, side="right")) - 1
        k = min(max(k, 0), self.heures.size - 2)
        w = (h - float(self.heures[k])) / (float(self.heures[k + 1]) - float(self.heures[k]))
        c_me, c_ve = self.coefficients
        return k, w, (float(self._coef[i]) - c_me) / (c_ve - c_me)

    def reperer(self, t_unix: float) -> RepereAtlas:
        t = float(t_unix)
        if self.t_debut <= t <= self.t_fin:
            etales, coef = self._etales, self._coef
        else:
            etales, coef = self._table(t - SECONDES_PAR_JOUR, t + SECONDES_PAR_JOUR)
        i = int(np.argmin(np.abs(etales - t)))
        heure = (t - etales[i]) / 3600.0
        h = min(max(heure, float(self.heures[0])), float(self.heures[-1]))
        k = int(np.clip(np.searchsorted(self.heures, h, side="right") - 1, 0, self.heures.size - 2))
        w = (h - self.heures[k]) / (self.heures[k + 1] - self.heures[k])
        c_me, c_ve = self.coefficients
        return RepereAtlas(heure=heure, coefficient=float(coef[i]), indice_heure=k, poids_heure=float(w),
                           poids_coefficient=float((coef[i] - c_me) / (c_ve - c_me)))


def marnage_semi_diurne(constantes: ConstantesPort, t_unix) -> np.ndarray:
    """Marnage semi-diurne (m) aux instants t : deux fois le module de Σ f·A·exp(i(V + u − G)) sur les seules ondes
    semi-diurnes (premier nombre de Doodson égal à 2)."""
    t = np.asarray(t_unix, dtype=np.float64)
    sel = [i for i, n in enumerate(constantes.noms) if constituant(n).doodson[0] == 2]
    if not sel:
        return np.zeros(t.shape)
    noms = [constantes.noms[i] for i in sel]
    v = arguments_v(noms, t)
    f, u = noeuds(noms, t)
    forme = (len(sel),) + (1,) * t.ndim
    a = constantes.amplitudes[sel].reshape(forme)
    g = constantes.phases[sel].reshape(forme)
    x = v + u - g
    return 2.0 * np.hypot(np.sum(f * a * np.cos(x), axis=0), np.sum(f * a * np.sin(x), axis=0))


def etales_principales(ext: Extremes, pleine: bool = True, niveau_moyen: float | None = None) -> np.ndarray:
    """PM (ou BM) principales : parmi des PM successives sans BM entre elles, ou à moins de 3 h l'une de l'autre
    (tenue du plein, double PM de la Seine), la plus haute est retenue (la plus basse pour les BM). ESTIME : seuil de
    3 h, bien inférieur à la demi-période semi-diurne (6,2 h). Avec `niveau_moyen` (Z0 du port), une PM sous le niveau
    moyen ou une BM au-dessus n'est pas une étale principale (J12 : le creux de la tenue du plein du Havre, vers
    8 m, est un minimum local, pas une basse mer ; ESTIME, régime semi-diurne)."""
    t, h, sel = ext.t, ext.hauteurs, (ext.pleine_mer if pleine else ~ext.pleine_mer)
    if niveau_moyen is not None:
        sel = sel & ((h > niveau_moyen) if pleine else (h < niveau_moyen))
    signe = 1.0 if pleine else -1.0
    groupes: list[tuple[float, float]] = []
    i = 0
    while i < t.size:
        if not sel[i]:
            i += 1
            continue
        j = i
        meilleur = i
        while j + 1 < t.size and sel[j + 1]:
            j += 1
            if signe * h[j] > signe * h[meilleur]:
                meilleur = j
        groupes.append((float(t[meilleur]), float(h[meilleur])))
        i = j + 1
    retenues: list[tuple[float, float]] = []
    for g in groupes:
        if retenues and g[0] - retenues[-1][0] < 3.0 * 3600.0:
            if signe * g[1] > signe * retenues[-1][1]:
                retenues[-1] = g
        else:
            retenues.append(g)
    return np.array([g[0] for g in retenues])


class ChampAtlas:
    """Courant d'atlas horaires sur une grille régulière du plan de calcul (n, e) : u vers l'Est vrai et v vers le Nord
    vrai (m/s), tableaux (2 états, échéances, lignes, colonnes), état 0 = morte-eau, 1 = vive-eau. Chaque case suit
    l'étale de son port de référence (`reference` : indice dans `reperages`). Interpolation linéaire en heure et en
    coefficient, bilinéaire en position ; hors du masque (terre ou hors des atlas) : courant nul."""

    def __init__(self, reperages: Sequence[ReperageAtlas], n0: float, e0: float, pas: float, u: np.ndarray,
                 v: np.ndarray, masque: np.ndarray, reference: np.ndarray) -> None:
        self.reperages = tuple(reperages)
        self.n0, self.e0, self.pas = float(n0), float(e0), float(pas)
        self.masque = np.asarray(masque, dtype=bool)
        self.u = np.where(self.masque[None, None], np.nan_to_num(u), 0.0).astype(np.float32)
        self.v = np.where(self.masque[None, None], np.nan_to_num(v), 0.0).astype(np.float32)
        self.reference = np.asarray(reference, dtype=np.intp)
        h = self.reperages[0].heures.size if self.reperages else 0
        if (self.u.shape != self.v.shape or self.u.ndim != 4 or self.u.shape[0] != 2 or self.u.shape[1] != h
                or self.u.shape[2:] != self.masque.shape or self.reference.shape != self.masque.shape
                or any(r.heures.size != h for r in self.reperages)
                or (self.reference.size and (self.reference.min() < 0
                                             or self.reference.max() >= len(self.reperages)))):
            raise ErreurMaree("ChampAtlas : formes ou références incohérentes")
        self._uv = np.stack((self.u, self.v))          # (2 composantes, 2 états, échéances, lignes, colonnes)

    def courant(self, t_unix: float, n, e) -> tuple[np.ndarray, np.ndarray]:
        """(u vers l'Est vrai, v vers le Nord vrai) en m/s aux points (n, e) du plan de calcul."""
        return self.courant_poids(self.poids(t_unix), n, e)

    def poids(self, t_unix: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Repérage de l'instant dans chaque atlas (échéance inférieure, poids de la supérieure, poids de la vive-eau),
        à calculer une fois par instant (pas du serveur) pour tous les navires (`courant_poids`) ; mêmes valeurs que
        `ReperageAtlas.reperer` (voie rapide dans la table des étales, sans objet intermédiaire)."""
        kk = np.empty(len(self.reperages), dtype=np.intp)
        ww = np.empty(len(self.reperages))
        wc = np.empty(len(self.reperages))
        for indice, r in enumerate(self.reperages):
            kk[indice], ww[indice], wc[indice] = r.reperer_rapide(t_unix)
        return kk, ww, wc

    def courant_point(self, poids: tuple[np.ndarray, np.ndarray, np.ndarray], n: float, e: float) -> tuple[float, float]:
        """Comme `courant_poids` pour un seul point, en flottants Python (milieu d'un navire, à chaque pas)."""
        lignes, colonnes = self.masque.shape
        fi = min(max((float(n) - self.n0) / self.pas, 0.0), lignes - 1.0)
        fj = min(max((float(e) - self.e0) / self.pas, 0.0), colonnes - 1.0)
        i = min(int(math.floor(fi)), max(lignes - 2, 0))
        j = min(int(math.floor(fj)), max(colonnes - 2, 0))
        di, dj = fi - i, fj - j
        i1, j1 = min(i + 1, lignes - 1), min(j + 1, colonnes - 1)
        kk, ww, wc = poids
        total_u = total_v = 0.0
        for ii, jj, p in ((i, j, (1 - di) * (1 - dj)), (i, j1, (1 - di) * dj), (i1, j, di * (1 - dj)),
                          (i1, j1, di * dj)):
            r = int(self.reference[ii, jj])
            k, w, c = int(kk[r]), float(ww[r]), float(wc[r])
            for indice, x in enumerate((self.u, self.v)):
                val = ((1.0 - c) * ((1.0 - w) * float(x[0, k, ii, jj]) + w * float(x[0, k + 1, ii, jj]))
                       + c * ((1.0 - w) * float(x[1, k, ii, jj]) + w * float(x[1, k + 1, ii, jj])))
                if indice == 0:
                    total_u += p * val
                else:
                    total_v += p * val
        return total_u, total_v

    def courant_poids(self, poids: tuple[np.ndarray, np.ndarray, np.ndarray], n, e) -> tuple[np.ndarray, np.ndarray]:
        """Comme `courant`, avec le repérage `poids(t)` déjà calculé."""
        kk, ww, wc = poids
        n = np.asarray(n, dtype=np.float64)
        e = np.asarray(e, dtype=np.float64)
        forme = n.shape
        n, e = n.ravel(), e.ravel()
        lignes, colonnes = self.masque.shape
        fi = np.clip((n - self.n0) / self.pas, 0.0, lignes - 1.0)
        fj = np.clip((e - self.e0) / self.pas, 0.0, colonnes - 1.0)
        i = np.minimum(np.floor(fi).astype(np.intp), max(lignes - 2, 0))
        j = np.minimum(np.floor(fj).astype(np.intp), max(colonnes - 2, 0))
        di, dj = fi - i, fj - j
        i1 = np.minimum(i + 1, lignes - 1)
        j1 = np.minimum(j + 1, colonnes - 1)
        # Les quatre coins de chaque point à la suite (une seule indexation par échéance et par état de l'atlas).
        ii = np.concatenate((i, i, i1, i1))
        jj = np.concatenate((j, j1, j, j1))
        poids_coins = np.concatenate(((1 - di) * (1 - dj), (1 - di) * dj, di * (1 - dj), di * dj))
        r = self.reference[ii, jj]
        k, w, c = kk[r], ww[r], wc[r]
        uv = self._uv
        val = ((1.0 - c) * ((1.0 - w) * uv[:, 0, k, ii, jj] + w * uv[:, 0, k + 1, ii, jj])
               + c * ((1.0 - w) * uv[:, 1, k, ii, jj] + w * uv[:, 1, k + 1, ii, jj]))       # (2, 4·points)
        total = (val * poids_coins).reshape(2, 4, -1).sum(axis=1)
        return total[0].reshape(forme), total[1].reshape(forme)


# ---------------------------------------------------------------------------------------------------------------------
# Lecture des fichiers du paquet de zone (maree/constantes.json, maree/champ_atlas.npz)
# ---------------------------------------------------------------------------------------------------------------------

def lire_constantes(chemin) -> tuple[list[ConstantesPort], dict]:
    """constantes.json du paquet → (constantes des ports, document complet : rôle, validation, coefficient…)."""
    import json
    with open(chemin, encoding="utf-8") as f:
        document = json.load(f)
    if document.get("format") != 1:
        raise ErreurMaree(f"{chemin} : format {document.get('format')!r} inconnu")
    return [ConstantesPort.depuis_dict(p) for p in document["ports"]], document


def lire_champ_atlas(chemin, constantes: Sequence[ConstantesPort], t_debut: float, t_fin: float) -> ChampAtlas:
    """champ_atlas.npz du paquet → ChampAtlas prêt à l'emploi sur [t_debut, t_fin] (tables des étales calculées une
    fois) ; `constantes` doit contenir les ports de référence des atlas et le port du coefficient."""
    par_nom = {c.nom: c for c in constantes}
    try:
        with np.load(chemin, allow_pickle=False) as z:
            d = {k: z[k] for k in z.files}
    except (OSError, EOFError, zipfile.BadZipFile) as panne:     # 0.24.0 : paquet en cours de copie ou tronqué
        raise ErreurMaree(f"{chemin} : atlas illisible ({panne})") from panne
    port_coef = str(d["port_coefficient"])
    if port_coef not in par_nom:
        raise ErreurMaree(f"port du coefficient {port_coef!r} absent des constantes")
    reperages = []
    for port, etale in zip(d["references_ports"], d["references_etales"]):
        if str(port) not in par_nom:
            raise ErreurMaree(f"port de référence d'atlas {str(port)!r} absent des constantes")
        reperages.append(ReperageAtlas(par_nom[str(port)], par_nom[port_coef], float(d["marnage_ve"]),
                                       float(d["marnage_me"]), t_debut, t_fin, d["heures"], etale=str(etale),
                                       coefficients=(float(d["coefficients"][0]), float(d["coefficients"][1]))))
    return ChampAtlas(reperages, float(d["n0"]), float(d["e0"]), float(d["pas"]), d["u"], d["v"], d["masque"],
                      d["reference"])


# ---------------------------------------------------------------------------------------------------------------------
# Marée d'un monde (0.29.0) : scénarios VE et ME, ports de marée, cours d'eau (docs/30_monde.md, § 7.7 et § 7.12.1 ;
# docs/10_physique.md, § 5.8). Évaluation reprise de `maree/evaluation.py` du projet Monde, mêmes noms et mêmes calculs.
# ---------------------------------------------------------------------------------------------------------------------
#
# Un scénario = un en-tête JSON (`VE.json`) et un fichier float32 petit-boutiste brut (`VE.f32`) des amplitudes
# complexes A[g, k, j, i], partie réelle puis partie imaginaire :
#   g : hauteur (m au-dessus du NM), courant vers l'Est grille (m/s), courant vers le Nord grille (m/s), « vers où va
#       l'eau » ;
#   k : fondamentale de 12 h 25 et ses premières harmoniques, rangs donnés par `harmoniques` dans l'en-tête ;
#   j, i : nœuds du Lambert Manche, du Sud au Nord puis d'Ouest en Est, x = x0 + i·pas, y = y0 + j·pas.
#
#     valeur(τ) = Σ_k Re(A_k · exp(i · k · 2π · τ / période)),   τ = heure-marée, en secondes depuis la PM de Brest
#
# Pas de terme moyen en mer : la hauteur est comptée depuis le niveau moyen, zéro du monde (§ 7.3.4), et le courant de
# marée est une oscillation pure. Coefficient : interpolation linéaire des amplitudes complexes entre les deux
# scénarios, extrapolée de 20 à 120 (§ 7.7.2).

COEFFICIENT_MIN, COEFFICIENT_MAX = 20.0, 120.0  # § 7.7.2
_GRILLE = ("x0", "y0", "pas", "nx", "ny", "periode_s", "harmoniques")


def charger(dossier) -> dict:
    """Lit les scénarios ME et VE d'un dossier `maree/` ; renvoie ce qu'attend `maree`."""
    import json
    from pathlib import Path

    dossier = Path(dossier)
    entetes = [json.loads((dossier / f"{regime}.json").read_text(encoding="utf-8")) for regime in ("ME", "VE")]
    e = entetes[0]
    if any(e[c] != entetes[1][c] for c in _GRILLE):
        raise ErreurMaree(f"{dossier} : grille, période ou harmoniques différentes entre ME et VE")
    forme = (3, len(e["harmoniques"]), e["ny"], e["nx"])
    return {
        **{c: e[c] for c in _GRILLE},
        "coefficients": tuple(h["coefficient"] for h in entetes),  # (ME, VE)
        "amplitudes": np.stack([np.fromfile(dossier / h["donnees"], dtype="<c8").reshape(forme) for h in entetes]),
    }


def bilineaire(a: np.ndarray, fi, fj) -> np.ndarray:
    """Interpolation bilinéaire de a[..., j, i] aux indices fractionnaires (fi, fj) ; hors grille, valeur du bord."""
    ny, nx = a.shape[-2:]
    fi, fj = np.clip(fi, 0, nx - 1), np.clip(fj, 0, ny - 1)
    i, j = np.minimum(fi.astype(int), nx - 2), np.minimum(fj.astype(int), ny - 2)
    p, q = fi - i, fj - j
    return (a[..., j, i] * (1 - p) * (1 - q) + a[..., j, i + 1] * p * (1 - q)
            + a[..., j + 1, i] * (1 - p) * q + a[..., j + 1, i + 1] * p * q)


def surface(nom: str, x: np.ndarray, y: np.ndarray, dossier) -> np.ndarray:
    """Surface de marée `<dossier>/<nom>.f32` (ZH, PM95 : m NM) aux points du Lambert Manche, en bilinéaire, float32."""
    import json
    from pathlib import Path

    dossier = Path(dossier)
    entete = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    valeurs = np.fromfile(dossier / entete["donnees"], entete["type"]).reshape(entete["forme"])
    return bilineaire(valeurs, (x - entete["x0"]) / entete["pas"], (y - entete["y0"]) / entete["pas"]).astype("float32")


def verifier_coefficient(coefficient: float) -> float:
    if not COEFFICIENT_MIN <= coefficient <= COEFFICIENT_MAX:
        raise ErreurMaree(f"coefficient {coefficient} hors de {COEFFICIENT_MIN:g} à {COEFFICIENT_MAX:g}")
    return float(coefficient)


def amplitudes(scenarios: dict, x, y, coefficient: float) -> np.ndarray:
    """Amplitudes complexes [grandeur, harmonique, ...] aux points (x, y) du Lambert Manche (m), pour un coefficient."""
    verifier_coefficient(coefficient)
    pas = scenarios["pas"]
    a = bilineaire(scenarios["amplitudes"], (np.asarray(x, float) - scenarios["x0"]) / pas,
                   (np.asarray(y, float) - scenarios["y0"]) / pas)
    c_me, c_ve = scenarios["coefficients"]
    return a[0] + (coefficient - c_me) / (c_ve - c_me) * (a[1] - a[0])


def maree(scenarios: dict, x, y, heure_maree_s: float, coefficient: float):
    """Hauteur d'eau au-dessus du niveau moyen (m) et courant (u vers l'Est grille, v vers le Nord grille, m/s).

    x, y : scalaires ou tableaux de même forme ; heure_maree_s : secondes depuis la PM de Brest, sans borne.
    """
    k = np.asarray(scenarios["harmoniques"])
    phase = np.exp(2j * np.pi * k * heure_maree_s / scenarios["periode_s"])
    h, u, v = np.einsum("gk...,k->g...", amplitudes(scenarios, x, y, coefficient), phase).real
    return h, u, v


def decalage_pm(ports: dict, nom: str, coefficient: float) -> float:
    """Heure de la PM du port `nom` moins celle de la PM de Brest (s), au coefficient (`maree/ports.json`, format
    « maree_ports » : décalages aux coefficients 45 et 95, interpolés linéairement comme les amplitudes, § 7.7.2)."""
    if nom == ports.get("reference"):
        return 0.0
    for port in ports.get("ports", ()):
        if port.get("nom") == nom:
            me, ve = float(port["decalage_pm_me_s"]), float(port["decalage_pm_ve_s"])
            periode = float(ports["periode_s"])
            ve = me + (ve - me + 0.5 * periode) % periode - 0.5 * periode     # Antifer : 21 040 et −21 980 s
            return me + (coefficient - 45.0) / (95.0 - 45.0) * (ve - me)
    raise ErreurMaree(f"port de marée inconnu : {nom!r} (maree/ports.json)")


# Cours d'eau (`maree/fleuves.json`, format « maree_fleuves ») : par cours d'eau, des nœuds sur l'axe de la partie
# simulée, de l'aval (le premier, en mer) vers l'amont ; chaque nœud : x, y (m Lambert Manche), demi_largeur_m (couloir
# où vaut la loi du cours d'eau, toute l'eau comprise), et pour ME et VE `hauteur` et `courant`, amplitudes complexes
# [re, im] des rangs `harmoniques` de l'en-tête (0 à 6) : rang 0 = niveau moyen propre (m NM) et courant moyen ;
# courant le long de l'axe, positif vers l'amont (vers le nœud suivant), m/s.
# Entre deux nœuds : rang 0 linéaire, rangs suivants en amplitude et en phase à part (phase sur le plus court chemin) ;
# supposition de l'interpolation, vérifiée au chargement : écart de phase d'un même terme entre nœuds voisins au plus
# ECART_PHASE_MAX (marge d'un facteur 2 sur l'ambiguïté de ±π), là où les deux amplitudes dépassent AMPLITUDE_PHASE
# (en deçà, la phase d'un terme presque nul n'a pas de sens et ne pèse rien).
ECART_PHASE_MAX = math.pi / 2.0
AMPLITUDE_PHASE = 0.01      # m, m/s : ESTIME, ordre du centimètre des résidus de l'ajustement (§ 7.7.1 : 4,7 cm)


@dataclass(frozen=True, eq=False)
class Fleuve:
    """Loi d'un cours d'eau au coefficient de l'exercice (voir plus haut) : nœuds, tangentes, termes par nœud."""

    nom: str
    x: np.ndarray                 # (nœuds,)
    y: np.ndarray
    demi_largeur: np.ndarray
    rangs: np.ndarray             # (termes,) entiers, 0 compris
    hauteur: np.ndarray           # (nœuds, termes) complexes
    courant: np.ndarray
    tangente: np.ndarray          # (nœuds, 2) : unitaire, (x, y), moyenne des deux segments voisins

    @staticmethod
    def depuis_dict(d: dict, rangs, coefficients: tuple[float, float], coefficient: float) -> "Fleuve":
        noeuds = d["noeuds"]
        if len(noeuds) < 2:
            raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : deux nœuds au moins")
        c_me, c_ve = coefficients
        w = (coefficient - c_me) / (c_ve - c_me)

        def termes(grandeur):
            a = np.array([[[complex(*z) for z in noeud[r][grandeur]] for r in ("ME", "VE")] for noeud in noeuds])
            if a.shape[2] != len(rangs):
                raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : {len(rangs)} termes attendus par grandeur")
            return a[:, 0] + w * (a[:, 1] - a[:, 0])          # coefficient : linéaire sur les complexes, § 7.7.2

        x = np.array([float(n["x"]) for n in noeuds])
        y = np.array([float(n["y"]) for n in noeuds])
        seg = np.column_stack((np.diff(x), np.diff(y)))
        longueurs = np.hypot(seg[:, 0], seg[:, 1])
        if np.any(longueurs <= 0.0):
            raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : deux nœuds confondus")
        seg = seg / longueurs[:, None]
        tangente = np.vstack((seg[:1], seg[:-1] + seg[1:], seg[-1:]))
        tangente /= np.hypot(tangente[:, 0], tangente[:, 1])[:, None]
        fleuve = Fleuve(str(d["nom"]), x, y, np.array([float(n["demi_largeur_m"]) for n in noeuds]),
                        np.asarray(rangs, dtype=int), termes("hauteur"), termes("courant"), tangente)
        for nom, a in (("hauteur", fleuve.hauteur), ("courant", fleuve.courant)):
            ecart = np.abs(np.angle(a[1:] / np.where(a[:-1] == 0, 1, a[:-1])))
            pese = (np.minimum(np.abs(a[1:]), np.abs(a[:-1])) > AMPLITUDE_PHASE) & (fleuve.rangs > 0)
            if np.any(ecart[pese] > ECART_PHASE_MAX):
                i, k = np.argwhere(pese & (ecart > ECART_PHASE_MAX))[0]
                raise ErreurMaree(f"cours d'eau {fleuve.nom!r}, {nom}, rang {fleuve.rangs[k]} : "
                                  f"{math.degrees(ecart[i, k]):.0f}° de phase entre les nœuds {i} et {i + 1}, "
                                  f"au plus {math.degrees(ECART_PHASE_MAX):.0f}° : nœuds trop espacés")
        return fleuve

    def reperer(self, x, y) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """(dedans, segment, fraction sur le segment, poids du cours d'eau) des points (x, y) : segment le plus proche,
        dans le couloir et entre le premier et le dernier nœud ; poids 0 au premier nœud, 1 au deuxième et au-delà
        (raccord continu avec la mer sur le premier segment)."""
        x, y = np.asarray(x, float)[:, None], np.asarray(y, float)[:, None]
        x0, y0, dx, dy = self.x[:-1], self.y[:-1], np.diff(self.x), np.diff(self.y)
        brut = ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)
        f = np.clip(brut, 0.0, 1.0)
        d = np.hypot(x - (x0 + f * dx), y - (y0 + f * dy))
        s = np.argmin(d, axis=1)
        rang = np.arange(s.size)
        f, d, brut = f[rang, s], d[rang, s], brut[rang, s]
        demi = self.demi_largeur[s] + f * (self.demi_largeur[s + 1] - self.demi_largeur[s])
        dedans = (d <= demi) & ~((s == 0) & (brut < 0.0)) & ~((s == self.x.size - 2) & (brut > 1.0))
        return dedans, s, f, np.where(s == 0, f, 1.0)

    def valeurs(self, s: np.ndarray, f: np.ndarray, phase: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Hauteur (m NM), courant vers l'Est et vers le Nord grille (m/s) aux points repérés (segment s, fraction f) ;
        phase : exp(i·k·ω·τ) des rangs du cours d'eau."""
        fc = f[:, None]
        resultats = []
        for a in (self.hauteur, self.courant):
            a0, a1 = a[s], a[s + 1]
            module = (1.0 - fc) * np.abs(a0) + fc * np.abs(a1)
            angle = np.angle(a0) + fc * np.angle(a1 / np.where(a0 == 0, 1, a0))
            termes = np.where(self.rangs == 0, (1.0 - fc) * a0 + fc * a1, module * np.exp(1j * angle))
            resultats.append((termes * phase).real.sum(axis=1))
        t = (1.0 - fc) * self.tangente[s] + fc * self.tangente[s + 1]
        t /= np.hypot(t[:, 0], t[:, 1])[:, None]
        return resultats[0], resultats[1] * t[:, 0], resultats[1] * t[:, 1]
