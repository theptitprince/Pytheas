# ETDEL © 2026 — géodésie : WGS84 ↔ Lambert Manche, plan de calcul du moteur et du monde, convergence des méridiens (§ 4.7)
"""Un seul plan de calcul pour toute la Manche : le Lambert Manche (§ 4.7, § 7.3.1, § 7.12.2).

`geo_vers_monde`, `monde_vers_geo` et `convergence` (fonctions du module, employées aussi par le projet Monde) en
(x, y) ; `PlanMonde`, plan de calcul d'une zone, en (n, e) = (y, x). numpy pur : pyproj ne sert qu'aux tests et aux
outils.

Convergence γ : angle du Nord grille par rapport au Nord vrai, γ > 0 quand le Nord grille est à l'Est du Nord vrai
(à l'Est du méridien 1°20′ O). Cap grille ψ_g = ψ − γ, ψ cap vrai. Le facteur d'échelle k du plan n'est pas appliqué
par le moteur (vitesse fond intégrée dans le plan telle quelle ; `docs/00_cadre.md`, question ouverte 7).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from pytheas.commun.wmm2025 import COF


def _normaliser_longitude(lon: np.ndarray) -> np.ndarray:
    return (lon + 180.0) % 360.0 - 180.0


def _forme(valeurs: np.ndarray, modele: np.ndarray):
    """Rend un scalaire Python si l'entrée était scalaire, sinon un tableau de même forme."""
    modele = np.asarray(modele)
    if modele.ndim == 0:
        return float(valeurs.reshape(-1)[0])
    return valeurs.reshape(modele.shape)


# --- Lambert Manche : plan du monde (§ 4.7, § 7.3.1, § 7.12.2) -----------------------------------------------
# Conique conforme de Lambert à deux parallèles sur l'ellipsoïde WGS84, un seul plan pour toute la Manche.
# Mêmes paramètres que la définition PROJ du § 7.3.1 :
#   +proj=lcc +lat_0=49.75 +lon_0=-1.3333333333 +lat_1=48.8333333333 +lat_2=50.6666666667
#   +x_0=500000 +y_0=500000 +datum=WGS84 +units=m
# Formules : Snyder J. P. (1987), Map Projections — A Working Manual, USGS PP 1395, éq. 15-1 à 15-11 et 7-9.
# Coordonnées : x vers l'Est, y vers le Nord grille (m), positives sur toute la région.
PROJ_LAMBERT_MANCHE = ("+proj=lcc +lat_0=49.75 +lon_0=-1.3333333333 +lat_1=48.8333333333 +lat_2=50.6666666667 "
                       "+x_0=500000 +y_0=500000 +datum=WGS84 +units=m +no_defs")   # § 7.3.1, chaîne de monde.json
NOM_LAMBERT_MANCHE = "Lambert Manche"
DEMI_GRAND_AXE_WGS84 = 6378137.0
APLATISSEMENT_WGS84 = 1.0 / 298.257223563   # NIMA TR8350.2 (WGS84)
_LM_LAT0, _LM_LON0 = 49.75, -1.3333333333
_LM_LAT1, _LM_LAT2 = 48.8333333333, 50.6666666667
_LM_X0 = _LM_Y0 = 500000.0
_LM_E = math.sqrt(APLATISSEMENT_WGS84 * (2.0 - APLATISSEMENT_WGS84))


def _lm_t(phi):
    """t de Snyder (éq. 15-9) : tan(π/4 − φ/2) corrigé de l'excentricité."""
    s = _LM_E * np.sin(phi)
    return np.tan(np.pi / 4.0 - phi / 2.0) / ((1.0 - s) / (1.0 + s)) ** (_LM_E / 2.0)


def _lm_m(phi: float) -> float:
    return math.cos(phi) / math.sqrt(1.0 - (_LM_E * math.sin(phi)) ** 2)


_PHI1, _PHI2 = math.radians(_LM_LAT1), math.radians(_LM_LAT2)
_LM_N = float(math.log(_lm_m(_PHI1) / _lm_m(_PHI2)) / math.log(_lm_t(_PHI1) / _lm_t(_PHI2)))   # constante du cône
_LM_AF = float(DEMI_GRAND_AXE_WGS84 * _lm_m(_PHI1) / (_LM_N * _lm_t(_PHI1) ** _LM_N))
_LM_RHO0 = float(_LM_AF * _lm_t(math.radians(_LM_LAT0)) ** _LM_N)   # rayon du parallèle d'origine


def geo_vers_monde(lat, lon):
    """Latitude, longitude WGS84 (degrés) → (x, y) du Lambert Manche (m)."""
    rho = _LM_AF * _lm_t(np.radians(np.asarray(lat, dtype=float))) ** _LM_N
    theta = _LM_N * np.radians(_normaliser_longitude(np.asarray(lon, dtype=float) - _LM_LON0))
    x, y = _LM_X0 + rho * np.sin(theta), _LM_Y0 + _LM_RHO0 - rho * np.cos(theta)
    return _forme(x, x), _forme(y, y)


def _lm_depuis_sommet(x, y):
    """(dx, dy) depuis le sommet du cône : dx vers l'Est, dy vers le Sud grille (m)."""
    return np.asarray(x, dtype=float) - _LM_X0, _LM_RHO0 - (np.asarray(y, dtype=float) - _LM_Y0)


def monde_vers_geo(x, y):
    """(x, y) du Lambert Manche (m) → latitude, longitude WGS84 (degrés)."""
    dx, dy = _lm_depuis_sommet(x, y)
    t = (np.hypot(dx, dy) / _LM_AF) ** (1.0 / _LM_N)
    phi = np.pi / 2.0 - 2.0 * np.arctan(t)
    for _ in range(6):   # point fixe de l'éq. 7-9 : l'erreur est divisée par plus de 100 à chaque tour (≈ e²·cos² φ)
        s = _LM_E * np.sin(phi)
        phi = np.pi / 2.0 - 2.0 * np.arctan(t * ((1.0 - s) / (1.0 + s)) ** (_LM_E / 2.0))
    lat = np.degrees(phi)
    lon = _normaliser_longitude(np.degrees(np.arctan2(dx, dy) / _LM_N) + _LM_LON0)
    return _forme(lat, lat), _forme(lon, lon)


def convergence(x, y):
    """Convergence γ (degrés) au point (x, y) du Lambert Manche ; γ > 0 : Nord grille à l'Est du Nord vrai.

    γ = n·(λ − λ0) : c'est l'angle polaire au sommet du cône. Cap grille ψ_g = ψ − γ, ψ cap vrai.
    """
    dx, dy = _lm_depuis_sommet(x, y)
    gamma = np.degrees(np.arctan2(dx, dy))
    return _forme(gamma, gamma)


@dataclass(frozen=True)
class PlanMonde:
    """Plan de calcul d'une zone : (n, e) = (y, x) du Lambert Manche (§ 4.7), le même pour toutes les zones ;
    `lat0`, `lon0` (degrés WGS84) sont le centre de la zone, pour ce qui se calcule une fois par zone (soleil, lune,
    nuit), sans effet sur la projection."""

    lat0: float = _LM_LAT0
    lon0: float = _LM_LON0

    def vers_plan(self, lat, lon):
        """Latitude, longitude WGS84 (degrés) → (n, e) dans le plan du monde (m)."""
        x, y = geo_vers_monde(lat, lon)
        return y, x

    def vers_wgs84(self, n, e):
        """(n, e) du plan du monde (m) → latitude, longitude WGS84 (degrés)."""
        return monde_vers_geo(e, n)

    def convergence(self, lat, lon):
        """Convergence γ (degrés) en un point WGS84 ; γ > 0 : Nord grille à l'Est du Nord vrai."""
        return convergence(*geo_vers_monde(lat, lon))   # la fonction du module, en (x, y)

    def cap_grille(self, cap_vrai, lat, lon):
        """ψ_g = ψ − γ (degrés), non normalisé."""
        return np.asarray(cap_vrai, dtype=float) - self.convergence(lat, lon)

    def cap_vrai(self, cap_grille, lat, lon):
        """ψ = ψ_g + γ (degrés), non normalisé."""
        return np.asarray(cap_grille, dtype=float) + self.convergence(lat, lon)


# --- Variation magnétique : modèle magnétique mondial WMM2025 (§ 4.7, § 6.4) ---------------------------------
# Chulliat A., Brown W., Nair M. et al. (2025), The US/UK World Magnetic Model for 2025-2030: Technical Report, NOAA
# NCEI, doi:10.25923/prbc-s316, § 1.2 : coordonnées géodésiques → géocentriques sur WGS84, coefficients de Gauss à la
# date (g(t) = g(t0) + (t − t0)·ġ), développement au degré 12 en fonctions de Legendre semi-normalisées de Schmidt,
# rotation vers le repère géodésique, D = atan2(Y, X). Coefficients : `wmm2025.COF` (fichier officiel WMM.COF).
# Hors de 2025.0–2030.0, la formule linéaire en t extrapole telle quelle : à l'appelant de le signaler.
RAYON_REFERENCE_WMM = 6371200.0     # a (m), rayon de référence géomagnétique (rapport, § 1.2)


FIN_WMM = 2030.0                    # fin de validité de WMM2025 (rapport, § 1.3)
_LIGNES_COF = COF.splitlines()
EPOQUE_WMM = float(_LIGNES_COF[0].split()[0])                  # t0 = 2025.0, début de validité
_TERMES_WMM = tuple((int(n), int(m), float(g), float(h), float(dg), float(dh))  # n, m, g, h, ġ, ḣ (nT, nT/an)
                    for n, m, g, h, dg, dh in (ligne.split() for ligne in _LIGNES_COF[1:] if not ligne.startswith("9"))
                    )
_DEGRE_WMM = max(terme[0] for terme in _TERMES_WMM)            # 12


def champ_wmm(lat: float, lon: float, altitude: float, annee: float) -> tuple[float, float, float]:
    """Composantes X (Nord), Y (Est), Z (vers le bas) du champ principal WMM2025 (nT) au point géodésique WGS84
    (`lat`, `lon` en degrés, `altitude` en m au-dessus de l'ellipsoïde) à l'année décimale `annee`. Fonction pure.
    shortcut: pas de traitement des pôles géographiques (division par cos φ′), sans objet pour la Manche."""
    dt = annee - EPOQUE_WMM
    phi = math.radians(lat)
    e2 = APLATISSEMENT_WGS84 * (2.0 - APLATISSEMENT_WGS84)
    rc = DEMI_GRAND_AXE_WGS84 / math.sqrt(1.0 - e2 * math.sin(phi) ** 2)
    p = (rc + altitude) * math.cos(phi)
    z = (rc * (1.0 - e2) + altitude) * math.sin(phi)
    r = math.hypot(p, z)
    phi_c = math.asin(z / r)                        # latitude géocentrique φ′
    cos_t, sin_t = math.sin(phi_c), math.cos(phi_c)  # colatitude θ = π/2 − φ′
    degre = _DEGRE_WMM
    P = [[0.0] * (degre + 1) for _ in range(degre + 1)]
    dP = [[0.0] * (degre + 1) for _ in range(degre + 1)]      # dP/dθ
    P[0][0] = 1.0
    for n in range(1, degre + 1):
        k = 1.0 if n == 1 else math.sqrt((2 * n - 1) / (2 * n))
        P[n][n] = k * sin_t * P[n - 1][n - 1]
        dP[n][n] = k * (cos_t * P[n - 1][n - 1] + sin_t * dP[n - 1][n - 1])
        for m in range(n):
            k1 = math.sqrt((n - 1) ** 2 - m * m)
            kn = math.sqrt(n * n - m * m)
            P[n][m] = ((2 * n - 1) * cos_t * P[n - 1][m] - k1 * P[n - 2][m]) / kn
            dP[n][m] = ((2 * n - 1) * (cos_t * dP[n - 1][m] - sin_t * P[n - 1][m]) - k1 * dP[n - 2][m]) / kn
    lam = math.radians(lon)
    x = y = zc = 0.0
    for n, m, g, h, dg, dh in _TERMES_WMM:
        g, h = g + dt * dg, h + dt * dh
        f = (RAYON_REFERENCE_WMM / r) ** (n + 2)
        c, s = math.cos(m * lam), math.sin(m * lam)
        x += f * (g * c + h * s) * dP[n][m]
        y += f * m * (g * s - h * c) * P[n][m] / sin_t
        zc -= f * (n + 1) * (g * c + h * s) * P[n][m]
    psi = phi_c - phi
    return x * math.cos(psi) - zc * math.sin(psi), y, x * math.sin(psi) + zc * math.cos(psi)


def declinaison_wmm(lat: float, lon: float, annee: float) -> float:
    """Déclinaison magnétique (variation, degrés, > 0 Est) du modèle WMM2025 au niveau de l'ellipsoïde, au point WGS84
    (`lat`, `lon` en degrés) et à l'année décimale `annee`. Fonction pure."""
    x, y, _ = champ_wmm(lat, lon, 0.0, annee)
    return math.degrees(math.atan2(y, x))
