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

Marée d'un monde (ETDEL, 16/12/2026 : « une lune qui colle à la marée ») : la date ne donne plus la place de la Lune,
c'est la marée réglée (`position_lune_maree`). Elle passe au méridien du port de référence RETARDS_PM_H heures avant
l'instant de pleine mer fixé, puis fait un tour par jour lunaire (deux marées) : son ascension droite est le temps sidéral
du port moins son angle horaire. Elle est posée sur l'écliptique (latitude nulle : écart au réel de 5° environ au plus)
au point de cette ascension droite, d'où sa déclinaison ; le passage en hauteur et azimut est celui de l'éphéméride, à la
parallaxe moyenne. Phase d'après le coefficient : pleine à partir de COEFFICIENT_PLEINE_LUNE, premier quartier au-dessous.
Une marée répond au passage supérieur, la suivante à l'inférieur : celui des deux qui s'accorde le mieux avec la phase est
le supérieur (deux pleines mers successives, même marée, donnent donc le même ciel). Coefficient et heure de PM étant
libres, il reste un écart entre la phase et l'écart au Soleil, de 90° au plus : défaut admis (docs/50_postes.md).

Sert à l'éclairage des vues (clair de lune) ; aucune incidence sur la physique.
"""

from __future__ import annotations

import math
from datetime import datetime

from pytheas.commun.soleil import jour_julien

_J2000 = 2451545.0
_UNIX_JD = 2440587.5            # jour julien du 01/01/1970 à 0 h UTC
# Retard de la PM sur le passage de la Lune au méridien du port (h). ESTIME, méthode : passage calculé par l'éphéméride
# ci-dessous (`position_lune`) aux deux journées Copernicus des scénarios de marée (maree/VE.json, pm_reference : PM de
# Brest le 16/06/2026 à 04:24:23 UTC, coefficient 94,5, et le 24/06/2026 à 11:39:21 UTC, coefficient 46,5), décalages du
# port de maree/ports.json ; angle horaire ramené en heures de jour lunaire. Le Havre : 9,24 h en VE, 9,60 h en ME ; Brest :
# 3,07 h et 3,74 h ; moyenne des deux.
RETARDS_PM_H = {"Le Havre": 9.42, "Brest": 3.41}
COEFFICIENT_PLEINE_LUNE = 70.0  # docs/50_postes.md, question ouverte 13
PARALLAXE_MOYENNE = math.radians(0.9508)      # terme constant de la parallaxe (Astronomical Almanac, section D)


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
    obliquite = _obliquite(jd)
    l = math.cos(beta) * math.cos(lam)
    m = math.cos(obliquite) * math.cos(beta) * math.sin(lam) - math.sin(obliquite) * math.sin(beta)
    n = math.sin(obliquite) * math.cos(beta) * math.sin(lam) + math.cos(obliquite) * math.sin(beta)
    ascension = math.atan2(m, l)
    declinaison = math.asin(max(-1.0, min(1.0, n)))
    hauteur, azimut = _horizontales(ascension, declinaison, parallaxe, jd, lat_deg, lon_deg)
    soleil = longitude_soleil(jd)
    fraction = 0.5 * (1.0 - math.cos(beta) * math.cos(lam - soleil))
    return {"hauteur": hauteur, "azimut": azimut, "fraction": fraction, "croissante": math.sin(lam - soleil) > 0.0}


def _obliquite(jd: float) -> float:
    return math.radians(23.439291 - 0.0130042 * ((jd - _J2000) / 36525.0))


def _sideral(jd: float, lon_deg: float) -> float:
    """Temps sidéral moyen au méridien `lon_deg` (rad)."""
    return math.radians((280.46061837 + 360.98564736629 * (jd - _J2000) + lon_deg) % 360.0)


def _horizontales(ascension: float, declinaison: float, parallaxe: float, jd: float, lat_deg: float,
                  lon_deg: float) -> tuple[float, float]:
    """(hauteur topocentrique, azimut) d'un astre vu d'un lieu, rad."""
    angle_horaire = _sideral(jd, lon_deg) - ascension
    phi = math.radians(lat_deg)
    sin_h = math.sin(phi) * math.sin(declinaison) + math.cos(phi) * math.cos(declinaison) * math.cos(angle_horaire)
    hauteur = math.asin(max(-1.0, min(1.0, sin_h)))
    azimut = math.atan2(-math.cos(declinaison) * math.sin(angle_horaire),
                        math.sin(declinaison) * math.cos(phi) - math.cos(declinaison) * math.sin(phi)
                        * math.cos(angle_horaire))
    return hauteur - parallaxe * math.cos(hauteur), azimut % (2.0 * math.pi)


def _passage_superieur(passage: float, lon_port: float, coefficient: float) -> bool:
    """Vrai si la Lune au méridien supérieur à l'instant `passage` (s Unix) s'accorde mieux avec sa phase (pleine : à 180° du
    Soleil en ascension droite ; premier quartier : à 90° à l'Est) que 180° plus loin."""
    jd = passage / 86400.0 + _UNIX_JD
    lam = longitude_soleil(jd)
    soleil = math.atan2(math.cos(_obliquite(jd)) * math.sin(lam), math.cos(lam))
    voulue = math.pi if coefficient >= COEFFICIENT_PLEINE_LUNE else 0.5 * math.pi
    return math.cos(_sideral(jd, lon_port) - soleil - voulue) >= 0.0


def position_lune_maree(date: datetime, lat_deg: float, lon_deg: float, port: str, lon_port: float, pm_unix: float,
                        periode_maree: float, coefficient: float) -> dict[str, float | bool]:
    """Comme `position_lune`, la Lune calée sur la marée (voir l'en-tête) : `pm_unix`, une pleine mer (s Unix) du port de
    longitude `lon_port` (degrés) ; `periode_maree`, s : un demi-jour lunaire."""
    jd = jour_julien(date)
    passage = pm_unix - 3600.0 * RETARDS_PM_H[port]
    if not _passage_superieur(passage, lon_port, coefficient):
        passage += periode_maree
    horaire_port = math.pi * ((jd - _UNIX_JD) * 86400.0 - passage) / periode_maree
    ascension = _sideral(jd, lon_port) - horaire_port
    obliquite = _obliquite(jd)
    lam = math.atan2(math.sin(ascension), math.cos(ascension) * math.cos(obliquite))
    declinaison = math.asin(math.sin(obliquite) * math.sin(lam))
    hauteur, azimut = _horizontales(ascension, declinaison, PARALLAXE_MOYENNE, jd, lat_deg, lon_deg)
    return {"hauteur": hauteur, "azimut": azimut, "fraction": 1.0 if coefficient >= COEFFICIENT_PLEINE_LUNE else 0.5,
            "croissante": True}
