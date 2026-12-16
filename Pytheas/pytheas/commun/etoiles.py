# ETDEL © 2026 — orientation du ciel étoilé (temps sidéral local et précession) vue d'un lieu, calculée par le serveur
"""Rotation du repère équatorial J2000 des catalogues d'étoiles au repère local (Est, Nord, Haut) d'un lieu.

- Temps sidéral moyen de Greenwich : Meeus J. (1998), *Astronomical Algorithms*, 2e éd., éq. 12.4, terme linéaire (la
  même formule que `lune.py`) ; temps sidéral local : plus la longitude (positive à l'Est).
- Précession de J2000 à la date : angles ζ, z et θ de l'UAI 1976 (Lieske et al. 1977), Meeus 1998, éq. 21.3. En 2026
  elle vaut 0,37° : sans elle la Polaire serait à 0,74° du pôle au lieu de 0,62°.
- Négligés, pour la seule vue 3D : nutation (17″), aberration annuelle (20″), mouvements propres depuis 2000 (35″ pour
  Sirius), UT1 − UTC (moins de 1 s, 15″) et, comme pour le soleil, réfraction (0,5° à l'horizon, 1′ à 45°).

Rendue en quaternion (x, y, z, w) : le poste oriente la voûte sans calcul d'astronomie. Aucun effet sur la physique.
"""

from __future__ import annotations

import math
from datetime import datetime

from pytheas.commun.soleil import jour_julien

_J2000 = 2451545.0
Quaternion = tuple[float, float, float, float]


def temps_sideral_greenwich(jd: float) -> float:
    """Temps sidéral moyen de Greenwich (degrés, [0, 360[) au jour julien `jd`."""
    return (280.46061837 + 360.98564736629 * (jd - _J2000)) % 360.0


def _produit(a: Quaternion, b: Quaternion) -> Quaternion:
    """Rotation `b`, puis rotation `a`."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def _autour_y(degres: float) -> Quaternion:
    demi = math.radians(degres) / 2.0
    return 0.0, math.sin(demi), 0.0, math.cos(demi)


def _autour_z(degres: float) -> Quaternion:
    demi = math.radians(degres) / 2.0
    return 0.0, 0.0, math.sin(demi), math.cos(demi)


def orientation_ciel(date: datetime, lat_deg: float, lon_deg: float) -> Quaternion:
    """Quaternion unitaire (x, y, z, w) qui tourne une direction équatoriale J2000 (x vers l'équinoxe, z vers le pôle
    Nord céleste) en direction locale (x vers l'Est, y vers le Nord vrai, z vers le haut), à une date avec fuseau et en
    un lieu (degrés WGS84, longitude positive à l'Est)."""
    jd = jour_julien(date)
    t = (jd - _J2000) / 36525.0
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) / 3600.0
    z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) / 3600.0
    theta = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) / 3600.0
    sideral = temps_sideral_greenwich(jd) + lon_deg
    q = _autour_z(zeta)                               # précession : Rz(z)·Ry(−θ)·Rz(ζ)
    q = _produit(_autour_y(-theta), q)
    q = _produit(_autour_z(z - sideral), q)           # x dans le plan du méridien, z vers le pôle
    q = _produit(_autour_y(lat_deg - 90.0), q)        # x vers le Sud, y vers l'Est, z vers le haut
    return _produit(_autour_z(-90.0), q)              # x vers l'Est, y vers le Nord, z vers le haut
