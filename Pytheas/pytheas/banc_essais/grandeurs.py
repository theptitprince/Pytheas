# ETDEL © 2026 — banc d'essais : calcul des grandeurs de manœuvre (avance, diamètre tactique, dépassements)
"""Grandeurs des essais de manœuvre, calculées sur des séries enregistrées (fonctions pures, numpy seul).

Définitions (OMI, résolution MSC.137(76), définitions ; notes explicatives MSC/Circ.1053) :
- **Avance** : distance parcourue par le milieu du navire dans la direction de la route initiale, depuis la
  position où l'ordre de barre est donné jusqu'à celle où le cap a changé de 90°.
- **Transfert** (pour information) : même distance, mesurée perpendiculairement à la route initiale, au même instant.
- **Diamètre tactique** : distance parcourue par le milieu du navire, depuis la position de l'ordre de barre jusqu'à
  celle où le cap a changé de 180°, mesurée perpendiculairement au cap initial.
- **Giration initiale** : barre 10°, distance parcourue (le long de la trajectoire) quand le cap a changé de 10°.
- **Zig-zag ψ_c/δ** : barre δ d'un bord ; quand l'écart de cap atteint ψ_c, barre δ de l'autre bord (2e ordre),
  et ainsi de suite. **1er dépassement** : écart de cap supplémentaire après le 2e ordre de barre (extremum de
  l'écart − ψ_c) ; **2e dépassement** : écart supplémentaire après le 3e ordre de barre.

Point de référence : le **milieu du navire**, comme le demande MSC.137(76) (« by the midship of a ship ») ; c'est
aussi l'origine O du repère navire du MMG (Yasukawa & Yoshimura 2015, « o is taken on the midship ») et du
cahier des charges (§ 4.7). La position intégrée eta[0:2] = (n, e) est donc directement celle du milieu.

Les angles sont en radians en entrée, sauf mention contraire. Le cap est le cap grille intégré, sans bornes
(jamais normalisé) : l'écart de cap se lit sans ambiguïté au-delà de 180°.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


# --- Outils -------------------------------------------------------------------------------------
def _premier_franchissement(serie: np.ndarray, seuil: float, debut: int = 0) -> int | None:
    """Premier indice i ≥ debut tel que serie[i] ≥ seuil (None si jamais atteint)."""
    indices = np.flatnonzero(serie[debut:] >= seuil)
    return None if indices.size == 0 else int(indices[0]) + debut


def _interpoler(serie: np.ndarray, valeurs: np.ndarray, seuil: float, i: int) -> float:
    """Valeur de `valeurs` à l'instant où `serie` franchit `seuil` entre les échantillons i−1 et i (linéaire)."""
    if i == 0:
        return float(valeurs[0])
    a, b = serie[i - 1], serie[i]
    f = 0.0 if b == a else (seuil - a) / (b - a)
    return float(valeurs[i - 1] + f * (valeurs[i] - valeurs[i - 1]))


def distance_parcourue(n: np.ndarray, e: np.ndarray) -> np.ndarray:
    """Abscisse curviligne cumulée de la trajectoire (m), nulle au premier échantillon."""
    pas = np.hypot(np.diff(n), np.diff(e))
    return np.concatenate(([0.0], np.cumsum(pas)))


# --- Giration -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class IndicesGiration:
    """Indices de giration (m) ; None si le changement de cap correspondant n'est pas atteint."""

    avance: float | None               # à 90° de changement de cap, le long de la route initiale
    transfert: float | None            # à 90°, perpendiculaire à la route initiale (> 0 sur tribord)
    diametre_tactique: float | None    # à 180°, perpendiculaire au cap initial (valeur absolue)
    ecart_lateral_180: float | None    # même grandeur signée (> 0 : le navire est passé sur tribord)
    temps_90: float | None             # s depuis l'ordre de barre
    temps_180: float | None


def indices_giration(t: np.ndarray, n: np.ndarray, e: np.ndarray, psi: np.ndarray) -> IndicesGiration:
    """Avance, transfert et diamètre tactique d'une giration enregistrée depuis l'ordre de barre (indice 0).

    La route initiale est prise égale au cap initial ψ(0) : à l'instant de l'ordre, le navire va en route
    droite sans dérive (v = 0), ce que garantit le banc. Positions interpolées linéairement à l'instant exact
    où l'écart de cap |ψ − ψ(0)| franchit 90° puis 180°.
    """
    t, n, e, psi = (np.asarray(x, dtype=float) for x in (t, n, e, psi))
    ecart = np.abs(psi - psi[0])
    c, s = math.cos(psi[0]), math.sin(psi[0])
    long = (n - n[0]) * c + (e - e[0]) * s           # le long de la route initiale
    trav = -(n - n[0]) * s + (e - e[0]) * c          # perpendiculaire, > 0 sur tribord

    avance = transfert = lateral = t90 = t180 = None
    i90 = _premier_franchissement(ecart, math.pi / 2)
    if i90 is not None:
        avance = _interpoler(ecart, long, math.pi / 2, i90)
        transfert = _interpoler(ecart, trav, math.pi / 2, i90)
        t90 = _interpoler(ecart, t, math.pi / 2, i90)
    i180 = _premier_franchissement(ecart, math.pi)
    if i180 is not None:
        lateral = _interpoler(ecart, trav, math.pi, i180)
        t180 = _interpoler(ecart, t, math.pi, i180)
    return IndicesGiration(avance, transfert, None if lateral is None else abs(lateral), lateral, t90, t180)


# --- Giration initiale ----------------------------------------------------------------------------
@dataclass(frozen=True)
class GirationInitiale:
    distance: float | None      # m parcourus le long de la trajectoire quand l'écart de cap atteint l'angle
    temps: float | None         # s depuis l'ordre de barre


def giration_initiale(t: np.ndarray, n: np.ndarray, e: np.ndarray, psi: np.ndarray,
                      angle: float = math.radians(10.0)) -> GirationInitiale:
    """Distance parcourue (abscisse curviligne du milieu) depuis l'ordre de barre jusqu'à |ψ − ψ(0)| = angle.

    MSC.137(76) : « the ship should not have travelled more than 2,5 ship lengths by the time the heading has
    changed by 10° ». On retient la distance le long de la trajectoire, plus sévère que sa projection sur la
    route initiale (et presque égale à 10° de changement de cap).
    """
    t, n, e, psi = (np.asarray(x, dtype=float) for x in (t, n, e, psi))
    ecart = np.abs(psi - psi[0])
    i = _premier_franchissement(ecart, angle)
    if i is None:
        return GirationInitiale(None, None)
    s = distance_parcourue(n, e)
    return GirationInitiale(_interpoler(ecart, s, angle, i), _interpoler(ecart, t, angle, i))


# --- Zig-zag ----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class DepassementsZigzag:
    """Dépassements d'un zig-zag (rad) ; None si l'extremum correspondant n'est pas atteint dans la série."""

    depassement_1: float | None
    depassement_2: float | None
    temps_ordres: tuple[float, ...]       # instants des 2e, 3e, 4e ordres de barre (franchissements de ±ψ_c)
    temps_depassements: tuple[float, ...]  # instants des extremums d'écart de cap


def depassements_zigzag(t: np.ndarray, psi: np.ndarray, angle_cap: float, sens: int) -> DepassementsZigzag:
    """1er et 2e dépassements d'un zig-zag, d'après la seule série du cap (définitions MSC.137(76)).

    `sens` = +1 si la première barre est à tribord (cap croissant), −1 si elle est à bâbord. Les ordres de barre
    ne sont pas lus : ils sont retrouvés aux instants où l'écart de cap franchit +sens·ψ_c, puis −sens·ψ_c, etc.
    Un extremum n'est retenu que s'il est suivi d'au moins un échantillon où l'écart diminue (sinon la série
    s'arrête avant le sommet et la grandeur n'est pas obtenue).
    """
    if sens not in (+1, -1):
        raise ValueError("sens = +1 (première barre à tribord) ou −1 (à bâbord)")
    t, psi = np.asarray(t, dtype=float), np.asarray(psi, dtype=float)
    ecart = sens * (psi - psi[0])           # > 0 du côté de la première barre

    ordres: list[float] = []
    sommets: list[float] = []
    depassements: list[float | None] = []

    i2 = _premier_franchissement(ecart, angle_cap)                 # 2e ordre de barre
    if i2 is None:
        return DepassementsZigzag(None, None, (), ())
    ordres.append(_interpoler(ecart, t, angle_cap, i2))
    i3 = _premier_franchissement(-ecart, angle_cap, i2)            # 3e ordre de barre
    fin1 = len(ecart) if i3 is None else i3
    depassements.append(_extremum(ecart, t, i2, fin1, angle_cap, sommets))
    if i3 is not None:
        ordres.append(_interpoler(-ecart, t, angle_cap, i3))
        i4 = _premier_franchissement(ecart, angle_cap, i3)         # 4e ordre de barre
        fin2 = len(ecart) if i4 is None else i4
        if i4 is not None:
            ordres.append(_interpoler(ecart, t, angle_cap, i4))
        depassements.append(_extremum(-ecart, t, i3, fin2, angle_cap, sommets))
    else:
        depassements.append(None)
    return DepassementsZigzag(depassements[0], depassements[1], tuple(ordres), tuple(sommets))


def _extremum(serie: np.ndarray, t: np.ndarray, debut: int, fin: int, angle_cap: float,
              sommets: list[float]) -> float | None:
    """Maximum de serie[debut:fin] − angle_cap, s'il est atteint strictement avant la fin des données."""
    morceau = serie[debut:fin]
    k = int(np.argmax(morceau))
    if debut + k >= len(serie) - 1:
        return None                         # la série s'arrête avant le sommet
    i = debut + k
    # Sommet affiné par une parabole sur trois échantillons (pas régulier) ; correction de l'ordre de ṙ·dt².
    valeur = float(serie[i])
    if 0 < i < len(serie) - 1:
        a, b, c = serie[i - 1], serie[i], serie[i + 1]
        courbure = a - 2.0 * b + c
        if courbure < 0.0:
            valeur = float(b - 0.125 * (c - a) ** 2 / courbure)
    sommets.append(float(t[i]))
    return valeur - angle_cap
