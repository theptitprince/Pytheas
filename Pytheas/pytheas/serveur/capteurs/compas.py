# ETDEL © 2026 — capteurs : compas magnétique (déclinaison de la zone, courbe de déviation à cinq coefficients)
"""Compas magnétique (J9a).

Cap magnétique = cap vrai − déclinaison (déclinaison > 0 : Est). Le compas lit le cap compas ζ, tel que
cap magnétique = ζ + δ(ζ), la déviation δ (> 0 : Est) étant donnée en fonction du cap compas par la formule classique
des coefficients approchés :

    δ(ζ) = A + B sin ζ + C cos ζ + D sin 2ζ + E cos 2ζ

(Bowditch, *The American Practical Navigator*, chapitre « Magnetic Compass Adjustment », et NGA, *Handbook of
Magnetic Compass Adjustment* (2004) : coefficients approchés A à E en fonction du cap compas ; Admiralty Manual of
Navigation, vol. 1, même forme). Le cap compas se résout par point fixe ζ ← m − δ(ζ) : l'application est
contractante de rapport au plus |B| + |C| + 2|D| + 2|E| (dérivée de δ), donc converge pour une courbe de déviation
réaliste (quelques degrés). « Error East, compass least » : déviation Est, cap compas plus petit que le magnétique.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import datetime, timezone

DEUX_PI = 2.0 * math.pi

# Point fixe : tolérance et nombre d'itérations. Rapport de contraction admis au plus 0,5 (choix : une déviation de
# plus de 0,5 rad/rad de pente, soit des coefficients cumulés de près de 30°, n'est pas un compas en service) ;
# 0,5⁶⁰ ≈ 9·10⁻¹⁹ : 60 itérations suffisent au double près.
TOLERANCE_CAP = 1e-14            # rad
ITERATIONS_MAX = 60
CONTRACTION_MAX = 0.5

CLES_DEVIATION = ("deviation_A", "deviation_B", "deviation_C", "deviation_D", "deviation_E")


def angle_0_2pi(angle: float) -> float:
    """Angle ramené dans [0, 2π[ (le reste flottant de −1e−17 vaudrait 2π : ramené à 0)."""
    a = angle % DEUX_PI
    return 0.0 if a >= DEUX_PI else a


def angle_signe(angle: float) -> float:
    """Angle ramené dans ]−π, π]."""
    a = angle_0_2pi(angle)
    return a - DEUX_PI if a > math.pi else a


def deviation(zeta: float, coefficients: tuple[float, float, float, float, float]) -> float:
    """Déviation δ (rad, > 0 Est) au cap compas ζ (rad), coefficients (A, B, C, D, E) en rad."""
    a, b, c, d, e = coefficients
    return a + b * math.sin(zeta) + c * math.cos(zeta) + d * math.sin(2.0 * zeta) + e * math.cos(2.0 * zeta)


def cap_compas(cap_magnetique: float, coefficients: tuple[float, float, float, float, float]) -> tuple[float, float]:
    """(cap compas ζ dans [0, 2π[, déviation δ(ζ)) tels que ζ + δ(ζ) = cap magnétique, par point fixe.

    ValueError si la courbe n'est pas contractante (|B| + |C| + 2|D| + 2|E| > CONTRACTION_MAX)."""
    _, b, c, d, e = coefficients
    if abs(b) + abs(c) + 2.0 * abs(d) + 2.0 * abs(e) > CONTRACTION_MAX:
        raise ValueError("courbe de déviation trop forte pour un compas en service")
    zeta = cap_magnetique - deviation(cap_magnetique, coefficients)
    for _ in range(ITERATIONS_MAX):
        suivant = cap_magnetique - deviation(zeta, coefficients)
        ecart = abs(suivant - zeta)
        zeta = suivant
        if ecart <= TOLERANCE_CAP:
            break
    return angle_0_2pi(zeta), deviation(zeta, coefficients)


def coefficients_deviation(section: Mapping | None) -> tuple[float, float, float, float, float]:
    """Coefficients (A, B, C, D, E) en rad lus dans la section `[compas]` de navire.toml (`deviation_A` …
    `deviation_E`, en degrés) ; coefficient absent : 0 (compas compensé sur ce terme), section absente : courbe nulle."""
    section = section or {}
    return tuple(math.radians(float(section.get(cle, 0.0))) for cle in CLES_DEVIATION)  # type: ignore[return-value]


def annee_decimale(date: datetime) -> float:
    """Année décimale d'une date (UTC si la date est naïve) : 2026.0 le 1er janvier 2026 à 0 h."""
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    debut = datetime(date.year, 1, 1, tzinfo=timezone.utc)
    fin = datetime(date.year + 1, 1, 1, tzinfo=timezone.utc)
    return date.year + (date - debut).total_seconds() / (fin - debut).total_seconds()


def declinaison_zone(section: Mapping | None, annee: float) -> float:
    """Déclinaison (rad, > 0 Est) à l'année décimale `annee`, d'après la section `[magnetisme]` de zone.toml :
    `declinaison` (degrés, > 0 Est, valeur de la carte), `annee` (année de cette valeur) et `variation_annuelle`
    (°/an, > 0 vers l'Est), comme on corrige la déclinaison d'une carte marine. Sans `annee` ni
    `variation_annuelle` : valeur de la carte telle quelle. Section absente : 0 ; l'exercice prend alors la variation
    du modèle WMM2025 à la position du navire (`scenario.exercice.VariationZone`)."""
    section = section or {}
    valeur = float(section.get("declinaison", 0.0))
    if "annee" in section and "variation_annuelle" in section:
        valeur += float(section["variation_annuelle"]) * (float(annee) - float(section["annee"]))
    return math.radians(valeur)
