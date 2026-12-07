# ETDEL © 2026 — capteurs : anémomètre (vent apparent mesuré, vent vrai calculé comme à bord)
"""Anémomètre (J9a).

Vent vrai (vérité) : vent à 10 m, vitesse W et direction ψ_w d'où il vient (vraie). Le navire se déplace à la
vitesse fond (u, v) dans son repère horizontal (x avant, y tribord), cap vrai ψ. L'air vu du navire va à
w − V (w : vecteur vers lequel souffle le vent, V : vitesse fond du navire) ; le vent apparent vient de la
direction opposée. Angle apparent relatif à l'avant, compté dans le sens des aiguilles d'une montre (vu du dessus,
z bas : tribord positif), dans [0, 2π[.

Vent vrai « calculé comme à bord » (calculateur de l'anémomètre) : à partir du seul vent apparent mesuré, du cap
gyro et de la vitesse du navire fournie par un autre capteur (vitesse fond du GPS ; à défaut, vitesse surface du
loch : on obtient alors le vent relatif à l'eau, qui diffère du vent vrai en présence de courant, comme à bord).
Sans gyro, pas de vent vrai. Aucune correction de la vitesse de l'anémomètre due à la giration (r × position du mât,
position non fournie en J9a) ni au roulis (J16).
"""

from __future__ import annotations

import math

from pytheas.serveur.capteurs.compas import angle_0_2pi

# En dessous de cette vitesse de vent (apparent ou vrai), la direction est sans objet (None) : même seuil que la
# route fond du protocole (Protocole.VITESSE_ROUTE_MIN, 0,01 m/s).
VITESSE_MIN = 0.01  # m/s


def vent_apparent(vent_vitesse: float, vent_direction: float, cap: float, u: float, v: float) -> tuple[float | None,
                                                                                                         float]:
    """(angle apparent relatif à l'avant dans [0, 2π[ ou None, vitesse apparente m/s).

    vent_direction : rad vraie d'où vient le vent ; cap : rad vrai ; u, v : vitesse fond, repère navire."""
    relatif = vent_direction - cap
    # Vecteur vers lequel souffle le vent, repère navire : opposé à la direction d'où il vient.
    wx = -vent_vitesse * math.cos(relatif)
    wy = -vent_vitesse * math.sin(relatif)
    ax = wx - u
    ay = wy - v
    vitesse = math.hypot(ax, ay)
    if vitesse < VITESSE_MIN:
        return None, vitesse
    return angle_0_2pi(math.atan2(-ay, -ax)), vitesse


def vent_vrai_a_bord(apparent_angle: float | None, apparent_vitesse: float, cap: float, vitesse_nord: float,
                     vitesse_est: float) -> tuple[float | None, float, float | None]:
    """(angle vrai relatif à l'avant, vitesse vraie m/s, direction vraie d'où il vient), calculés comme à bord.

    cap : cap gyro (rad) ; vitesse_nord, vitesse_est : vitesse du navire (GPS ou loch) dans le repère Nord–Est.
    Angles None sous VITESSE_MIN."""
    if apparent_angle is None:
        an, ae = 0.0, 0.0
    else:
        # Vecteur vers lequel va l'air vu du navire, repère Nord–Est.
        an = -apparent_vitesse * math.cos(cap + apparent_angle)
        ae = -apparent_vitesse * math.sin(cap + apparent_angle)
    wn = an + vitesse_nord
    we = ae + vitesse_est
    vitesse = math.hypot(wn, we)
    if vitesse < VITESSE_MIN:
        return None, vitesse, None
    direction = angle_0_2pi(math.atan2(-we, -wn))
    return angle_0_2pi(direction - cap), vitesse, direction
