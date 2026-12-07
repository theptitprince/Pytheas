# ETDEL © 2026 — position du soleil (hauteur et azimut vrais) pour l'éclairage des vues : jour, crépuscule, nuit
"""Hauteur et azimut vrais du soleil à une date UTC et en un lieu (J12a, 0.11.0).

Algorithme du calculateur solaire de la NOAA (Global Monitoring Laboratory, « NOAA Solar Calculator », équations
tirées de Meeus J. (1991), *Astronomical Algorithms*, chap. 25 « Solar coordinates », précision de l'ordre de 0,01°
entre 1800 et 2100) : longitude moyenne et anomalie moyenne du soleil, équation du centre, longitude apparente
(nutation et aberration), obliquité corrigée, déclinaison, équation du temps, angle horaire. Hauteur géométrique (sans
réfraction astronomique, qui ne relève le soleil que de 0,6° à l'horizon) : elle sert à l'éclairage des vues (jour,
crépuscule civil jusqu'à −6°, nautique jusqu'à −12°, nuit), pas à la navigation astronomique.

Le serveur la calcule pour le centre de la zone (24 km d'emprise : moins de 0,2° d'écart d'un bord à l'autre) et la
publie dans l'état (`etat.soleil`) : l'éclairage dépend de l'heure de simulation, pas de l'horloge du poste. Aucun
effet sur la physique ; numpy n'est pas nécessaire (math seul).
"""

from __future__ import annotations

import math
from datetime import datetime, timezone

_J2000 = 2451545.0           # jour julien de l'époque J2000.0 (1er janvier 2000, 12 h TT ; UTC suffit ici)


def jour_julien(date: datetime) -> float:
    """Jour julien d'une date avec fuseau (convertie en UTC) ; date naïve refusée."""
    if date.tzinfo is None:
        raise ValueError("date avec fuseau attendue (UTC)")
    utc = date.astimezone(timezone.utc)
    origine = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    return _J2000 + (utc - origine).total_seconds() / 86400.0


def position_soleil(date: datetime, lat_deg: float, lon_deg: float) -> tuple[float, float]:
    """(hauteur, azimut) vrais du soleil en radians : hauteur géométrique au-dessus de l'horizon, azimut compté du
    Nord vrai vers l'Est, dans [0, 2π[ ; longitude positive à l'Est."""
    jd = jour_julien(date)
    t = (jd - _J2000) / 36525.0                                          # siècles juliens depuis J2000
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0           # longitude moyenne (°)
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)                       # anomalie moyenne (°)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)                  # excentricité de l'orbite
    mr = math.radians(m)
    centre = (math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2.0 * mr) * (0.019993 - 0.000101 * t)
              + math.sin(3.0 * mr) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * t)
    lam = math.radians(l0 + centre - 0.00569 - 0.00478 * math.sin(omega))   # longitude apparente
    eps0 = 23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = math.radians(eps0 + 0.00256 * math.cos(omega))                    # obliquité corrigée
    declinaison = math.asin(math.sin(eps) * math.sin(lam))
    y = math.tan(eps / 2.0) ** 2
    l0r = math.radians(l0)
    equation_temps = 4.0 * math.degrees(                                    # minutes
        y * math.sin(2.0 * l0r) - 2.0 * e * math.sin(mr) + 4.0 * e * y * math.sin(mr) * math.cos(2.0 * l0r)
        - 0.5 * y * y * math.sin(4.0 * l0r) - 1.25 * e * e * math.sin(2.0 * mr))
    utc = date.astimezone(timezone.utc)
    minutes = utc.hour * 60.0 + utc.minute + (utc.second + utc.microsecond * 1e-6) / 60.0
    temps_solaire_vrai = (minutes + equation_temps + 4.0 * lon_deg) % 1440.0
    angle_horaire = math.radians(temps_solaire_vrai / 4.0 - 180.0)
    phi = math.radians(lat_deg)
    sin_h = (math.sin(phi) * math.sin(declinaison)
             + math.cos(phi) * math.cos(declinaison) * math.cos(angle_horaire))
    hauteur = math.asin(max(-1.0, min(1.0, sin_h)))
    azimut = math.atan2(math.sin(angle_horaire),
                        math.cos(angle_horaire) * math.sin(phi) - math.tan(declinaison) * math.cos(phi)) + math.pi
    return hauteur, azimut % (2.0 * math.pi)


def lire_date(texte: str) -> datetime:
    """Date ISO 8601 avec fuseau (« 2026-06-21T10:00:00Z », « …+02:00 ») ; ValueError sinon."""
    if not isinstance(texte, str):
        raise ValueError("date ISO 8601 attendue")
    date = datetime.fromisoformat(texte.strip().replace("Z", "+00:00"))
    if date.tzinfo is None:
        raise ValueError(f"date {texte!r} sans fuseau : écrire « Z » (UTC) ou un décalage (+02:00)")
    return date.astimezone(timezone.utc)
