# ETDEL © 2026 — géodésie : WGS84 ↔ plan de calcul local (transverse de Mercator), convergence des méridiens (§ 4.7)
"""Plan de calcul local d'une zone : projection transverse de Mercator centrée sur la zone.

Paramètres (§ 4.7) : méridien central et latitude d'origine au centre de la zone, facteur d'échelle 1,
ellipsoïde GRS80, pas de fausse origine. Coordonnées du plan : n vers le Nord grille, e vers l'Est (m),
nulles au centre de la zone. Entre GRS80 et l'ellipsoïde WGS84, l'écart d'aplatissement déplace les points
de moins de 0,1 mm dans une zone portuaire ; les positions WGS84 sont donc projetées telles quelles.

Algorithme : série de Krüger à l'ordre 6 en n (troisième aplatissement), latitude conforme exacte et
inversion par la méthode de Newton (Karney 2011). Précision de l'ordre du nanomètre à quelques dizaines
de kilomètres du méridien central. numpy pur : pyproj ne sert qu'aux tests et aux outils.

Convergence γ : angle du Nord grille par rapport au Nord vrai, γ > 0 quand le Nord grille est à l'Est du
Nord vrai (à l'Est du méridien central dans l'hémisphère Nord). Cap grille ψ_g = ψ − γ, ψ cap vrai.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# GRS80 (Moritz 1980, Geodetic Reference System 1980).
DEMI_GRAND_AXE_GRS80 = 6378137.0
APLATISSEMENT_GRS80 = 1.0 / 298.257222101


def _coefficients(f: float) -> tuple[float, np.ndarray, np.ndarray]:
    """Rayon rectifiant A, coefficients α (direct) et β (inverse) de la série de Krüger à l'ordre 6.

    Karney C. F. F. (2011), Transverse Mercator with an accuracy of a few nanometers,
    J. Geodesy 85 (série de Krüger étendue à l'ordre 6).
    """
    n = f / (2.0 - f)
    n2, n3, n4, n5, n6 = n**2, n**3, n**4, n**5, n**6
    A_sur_a = (1.0 + n2 / 4.0 + n4 / 64.0 + n6 / 256.0) / (1.0 + n)
    alpha = np.array([
        n / 2 - 2 * n2 / 3 + 5 * n3 / 16 + 41 * n4 / 180 - 127 * n5 / 288 + 7891 * n6 / 37800,
        13 * n2 / 48 - 3 * n3 / 5 + 557 * n4 / 1440 + 281 * n5 / 630 - 1983433 * n6 / 1935360,
        61 * n3 / 240 - 103 * n4 / 140 + 15061 * n5 / 26880 + 167603 * n6 / 181440,
        49561 * n4 / 161280 - 179 * n5 / 168 + 6601661 * n6 / 7257600,
        34729 * n5 / 80640 - 3418889 * n6 / 1995840,
        212378941 * n6 / 319334400,
    ])
    beta = np.array([
        n / 2 - 2 * n2 / 3 + 37 * n3 / 96 - n4 / 360 - 81 * n5 / 512 + 96199 * n6 / 604800,
        n2 / 48 + n3 / 15 - 437 * n4 / 1440 + 46 * n5 / 105 - 1118711 * n6 / 3870720,
        17 * n3 / 480 - 37 * n4 / 840 - 209 * n5 / 4480 + 5569 * n6 / 90720,
        4397 * n4 / 161280 - 11 * n5 / 504 - 830251 * n6 / 7257600,
        4583 * n5 / 161280 - 108847 * n6 / 3991680,
        20648693 * n6 / 638668800,
    ])
    return A_sur_a, alpha, beta


_J = np.arange(1, 7)[:, None]   # j = 1…6, en colonne pour la diffusion sur des tableaux de points


@dataclass(frozen=True)
class PlanCalcul:
    """Transverse de Mercator locale d'une zone, centrée en (lat0, lon0) degrés WGS84."""

    lat0: float
    lon0: float
    a: float = DEMI_GRAND_AXE_GRS80
    f: float = APLATISSEMENT_GRS80
    _A: float = field(init=False, repr=False)
    _alpha: np.ndarray = field(init=False, repr=False)
    _beta: np.ndarray = field(init=False, repr=False)
    _e: float = field(init=False, repr=False)
    _ordonnee0: float = field(init=False, repr=False)

    def __post_init__(self) -> None:
        A_sur_a, alpha, beta = _coefficients(self.f)
        object.__setattr__(self, "_A", self.a * A_sur_a)
        object.__setattr__(self, "_alpha", alpha)
        object.__setattr__(self, "_beta", beta)
        object.__setattr__(self, "_e", math.sqrt(self.f * (2.0 - self.f)))
        ordonnee0, _, _ = self._direct(np.atleast_1d(math.radians(self.lat0)), np.zeros(1))
        object.__setattr__(self, "_ordonnee0", float(ordonnee0[0]))

    # --- Latitude conforme ------------------------------------------------------------------
    def _tau_conforme(self, tau: np.ndarray) -> np.ndarray:
        """τ′ = tan de la latitude conforme, à partir de τ = tan φ (Karney 2011)."""
        e = self._e
        sigma = np.sinh(e * np.arctanh(e * tau / np.hypot(1.0, tau)))
        return tau * np.hypot(1.0, sigma) - sigma * np.hypot(1.0, tau)

    def _tau_geodesique(self, tau_p: np.ndarray) -> np.ndarray:
        """Inverse de `_tau_conforme` par la méthode de Newton (Karney 2011)."""
        e2 = self._e ** 2
        tau = tau_p / (1.0 - e2)
        for _ in range(6):
            tau_p_i = self._tau_conforme(tau)
            d_tau = ((tau_p - tau_p_i) / np.hypot(1.0, tau_p_i)
                     * (1.0 + (1.0 - e2) * tau**2) / ((1.0 - e2) * np.hypot(1.0, tau)))
            tau = tau + d_tau
        return tau

    # --- Projection -------------------------------------------------------------------------
    def _direct(self, phi: np.ndarray, dlambda: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(ordonnée y depuis l'équateur, abscisse x, convergence γ) en m, m, rad (Karney 2011)."""
        tau_p = self._tau_conforme(np.tan(phi))
        xi_p = np.arctan2(tau_p, np.cos(dlambda))
        eta_p = np.arcsinh(np.sin(dlambda) / np.hypot(tau_p, np.cos(dlambda)))
        deux_j = 2.0 * _J
        a = self._alpha[:, None]
        xi = xi_p + np.sum(a * np.sin(deux_j * xi_p) * np.cosh(deux_j * eta_p), axis=0)
        eta = eta_p + np.sum(a * np.cos(deux_j * xi_p) * np.sinh(deux_j * eta_p), axis=0)
        # Convergence : γ′ de la sphère conforme, puis l'argument de la dérivée de la série.
        p = 1.0 + np.sum(deux_j * a * np.cos(deux_j * xi_p) * np.cosh(deux_j * eta_p), axis=0)
        q = np.sum(deux_j * a * np.sin(deux_j * xi_p) * np.sinh(deux_j * eta_p), axis=0)
        gamma = np.arctan2(tau_p * np.tan(dlambda), np.hypot(1.0, tau_p)) + np.arctan2(q, p)
        return self._A * xi, self._A * eta, gamma

    def vers_plan(self, lat, lon) -> tuple[np.ndarray, np.ndarray]:
        """Latitude, longitude WGS84 (degrés) → (n, e) dans le plan de calcul (m)."""
        phi = np.radians(np.asarray(lat, dtype=float))
        dlambda = np.radians(_normaliser_longitude(np.asarray(lon, dtype=float) - self.lon0))
        y, x, _ = self._direct(np.atleast_1d(phi), np.atleast_1d(dlambda))
        n, e = y - self._ordonnee0, x
        return _forme(n, phi), _forme(e, phi)

    def vers_wgs84(self, n, e) -> tuple[np.ndarray, np.ndarray]:
        """(n, e) du plan de calcul (m) → latitude, longitude WGS84 (degrés)."""
        n = np.asarray(n, dtype=float)
        xi = np.atleast_1d((n + self._ordonnee0) / self._A)
        eta = np.atleast_1d(np.asarray(e, dtype=float) / self._A)
        deux_j = 2.0 * _J
        b = self._beta[:, None]
        xi_p = xi - np.sum(b * np.sin(deux_j * xi) * np.cosh(deux_j * eta), axis=0)
        eta_p = eta - np.sum(b * np.cos(deux_j * xi) * np.sinh(deux_j * eta), axis=0)
        tau_p = np.sin(xi_p) / np.hypot(np.sinh(eta_p), np.cos(xi_p))
        dlambda = np.arctan2(np.sinh(eta_p), np.cos(xi_p))
        phi = np.arctan(self._tau_geodesique(tau_p))
        lat = np.degrees(phi)
        lon = _normaliser_longitude(np.degrees(dlambda) + self.lon0)
        return _forme(lat, n), _forme(lon, n)

    def convergence(self, lat, lon) -> np.ndarray:
        """Convergence des méridiens γ (degrés) en un point WGS84 ; γ > 0 : Nord grille à l'Est du Nord vrai."""
        phi = np.radians(np.asarray(lat, dtype=float))
        dlambda = np.radians(_normaliser_longitude(np.asarray(lon, dtype=float) - self.lon0))
        _, _, gamma = self._direct(np.atleast_1d(phi), np.atleast_1d(dlambda))
        return _forme(np.degrees(gamma), phi)

    def cap_grille(self, cap_vrai, lat, lon) -> np.ndarray:
        """ψ_g = ψ − γ (degrés), non normalisé."""
        return np.asarray(cap_vrai, dtype=float) - self.convergence(lat, lon)

    def cap_vrai(self, cap_grille, lat, lon) -> np.ndarray:
        """ψ = ψ_g + γ (degrés), non normalisé."""
        return np.asarray(cap_grille, dtype=float) + self.convergence(lat, lon)


def _normaliser_longitude(lon: np.ndarray) -> np.ndarray:
    return (lon + 180.0) % 360.0 - 180.0


def _forme(valeurs: np.ndarray, modele: np.ndarray):
    """Rend un scalaire Python si l'entrée était scalaire, sinon un tableau de même forme."""
    modele = np.asarray(modele)
    if modele.ndim == 0:
        return float(valeurs.reshape(-1)[0])
    return valeurs.reshape(modele.shape)
