# ETDEL © 2026 — position et phase de la Lune (hauteur, azimut vrais, fraction éclairée) calculées par le serveur
"""Lune vue d'un lieu à une date UTC (J12, question 90 : la Lune passe du poste au serveur, avec la marée).

Formules de faible précision de l'*Astronomical Almanac* (section D, « Low-precision formulae for geocentric
coordinates of the Moon », précision de l'ordre de 0,3° en longitude et 0,2° en latitude entre 1950 et 2050), les
mêmes que le poste employait jusqu'à la 0.21.0 (`phileas/socle/ciel.gd`) : longitude, latitude écliptiques et
parallaxe horizontale ; passage en coordonnées équatoriales (obliquité de l'écliptique de Meeus 1998, chap. 22,
terme linéaire), angle horaire par le temps sidéral moyen de Greenwich (Meeus 1998, éq. 12.4, terme linéaire) ;
hauteur topocentrique (parallaxe comprise, sans réfraction) et azimut compté du Nord vrai vers l'Est. Fraction éclairée
du disque par l'élongation au Soleil (longitude apparente du Soleil de faible précision, Astronomical Almanac section
C, 0,01°) ; croissante si la Lune est à l'Est du Soleil (élongation en longitude dans ]0, π[).

Sert à l'éclairage des vues (clair de lune) ; aucune incidence sur la physique : la marée vient des constantes
harmoniques (`pytheas.commun.maree`), qui contiennent déjà l'effet de la Lune.
"""

from __future__ import annotations

import math
from datetime import datetime

from pytheas.commun.soleil import jour_julien

_J2000 = 2451545.0


def _sin_d(degres: float) -> float:
    return math.sin(math.radians(degres))


def _cos_d(degres: float) -> float:
    return math.cos(math.radians(degres))


def ecliptique_lune(jd: float) -> tuple[float, float, float]:
    """(longitude, latitude, parallaxe horizontale) écliptiques géocentriques de la Lune, rad."""
    t = (jd - _J2000) / 36525.0
    lam = (218.32 + 481267.881 * t
           + 6.29 * _sin_d(135.0 + 477198.87 * t) - 1.27 * _sin_d(259.3 - 413335.36 * t)
           + 0.66 * _sin_d(235.7 + 890534.22 * t) + 0.21 * _sin_d(269.9 + 954397.74 * t)
           - 0.19 * _sin_d(357.5 + 35999.05 * t) - 0.11 * _sin_d(186.5 + 966404.03 * t))
    beta = (5.13 * _sin_d(93.3 + 483202.02 * t) + 0.28 * _sin_d(228.2 + 960400.89 * t)
            - 0.28 * _sin_d(318.3 + 6003.15 * t) - 0.17 * _sin_d(217.6 - 407332.21 * t))
    parallaxe = (0.9508 + 0.0518 * _cos_d(135.0 + 477198.87 * t) + 0.0095 * _cos_d(259.3 - 413335.36 * t)
                 + 0.0078 * _cos_d(235.7 + 890534.22 * t) + 0.0028 * _cos_d(269.9 + 954397.74 * t))
    return math.radians(lam % 360.0), math.radians(beta), math.radians(parallaxe)


def longitude_soleil(jd: float) -> float:
    """Longitude écliptique apparente du Soleil (rad), faible précision (0,01°)."""
    n = jd - _J2000
    l = 280.460 + 0.9856474 * n
    g = 357.528 + 0.9856003 * n
    return math.radians((l + 1.915 * _sin_d(g) + 0.020 * _sin_d(2.0 * g)) % 360.0)


def position_lune(date: datetime, lat_deg: float, lon_deg: float) -> dict[str, float | bool]:
    """{hauteur, azimut (rad), fraction (0 nouvelle lune, 1 pleine lune), croissante (booléen)} en un lieu (degrés,
    longitude positive à l'Est), à une date avec fuseau."""
    jd = jour_julien(date)
    lam, beta, parallaxe = ecliptique_lune(jd)
    t = (jd - _J2000) / 36525.0
    obliquite = math.radians(23.439291 - 0.0130042 * t)
    l = math.cos(beta) * math.cos(lam)
    m = math.cos(obliquite) * math.cos(beta) * math.sin(lam) - math.sin(obliquite) * math.sin(beta)
    n = math.sin(obliquite) * math.cos(beta) * math.sin(lam) + math.cos(obliquite) * math.sin(beta)
    ascension = math.atan2(m, l)
    declinaison = math.asin(max(-1.0, min(1.0, n)))
    sideral = math.radians((280.46061837 + 360.98564736629 * (jd - _J2000) + lon_deg) % 360.0)
    angle_horaire = sideral - ascension
    phi = math.radians(lat_deg)
    sin_h = math.sin(phi) * math.sin(declinaison) + math.cos(phi) * math.cos(declinaison) * math.cos(angle_horaire)
    hauteur = math.asin(max(-1.0, min(1.0, sin_h)))
    azimut = math.atan2(-math.cos(declinaison) * math.sin(angle_horaire),
                        math.sin(declinaison) * math.cos(phi) - math.cos(declinaison) * math.sin(phi)
                        * math.cos(angle_horaire))
    soleil = longitude_soleil(jd)
    fraction = 0.5 * (1.0 - math.cos(beta) * math.cos(lam - soleil))
    return {"hauteur": hauteur - parallaxe * math.cos(hauteur), "azimut": azimut % (2.0 * math.pi),
            "fraction": fraction, "croissante": math.sin(lam - soleil) > 0.0}
