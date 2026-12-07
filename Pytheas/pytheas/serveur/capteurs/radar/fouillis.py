# ETDEL © 2026 — radar : fouillis de mer et de pluie, atténuation par la pluie (§ 6.3), fonctions pures
"""Fouillis de mer et de pluie de la vidéo brute, et atténuation de tous les échos par la pluie.

**Mer** : réflectivité σ⁰ du modèle du NRL (Gregers-Hansen V. et Mital R., 2012, *An Improved Empirical Model for
Radar Sea Clutter Reflectivity*, NRL/MR/5310--12-9346 ; code de V. Gregers-Hansen `NRL_SigmaSea.m`, dépôt
scivision/nrl-radar-sea-clutter, lu le 14/11/2026), polarisation horizontale (radars de passerelle), selon l'angle de
rasance vu de l'antenne, la fréquence et l'état de mer (0 à 6, domaine du modèle). Le modèle est empirique, propagation
comprise (mesures de Nathanson) : F = 1 pour la mer. État de mer tiré du vent vrai moyen au navire par la relation du
modèle GIT, V = 2,15·SS^1,04 (V en m/s ; Horst M. M., Dyer F. B. et Tuley M. T., 1978, *Radar sea clutter model*,
Int. IEEE AP/S URSI Symposium ; même relation dans `GTI_SigmaSea.m` du même dépôt), mer établie, sans houle (0.33.0).
Vent nul : mer d'huile, aucun fouillis (le GIT n'en donne pas à l'état 0). Gisement par rapport au vent : facteur du
GIT A_u = exp[0,2·cos φ·(1 − 2,8ψ)·(λ + 0,015)^−0,4] (φ = 0 face au vent, ψ en rad, λ en m), soit ±3 dB en bande X
face au vent et sous le vent, 1 vent de travers, où la valeur est celle du NRL (le NRL ne dépend pas du vent) ; écart
de 6 dB entre face au vent et sous le vent, de l'ordre des plus de 5 dB d'un exemple en bande X (Watts S., Baker C. J.
et Ward K. D., 1990, *Maritime surveillance radar. Part 2*, IEE Proc. F 137 (2), § sur la fig. 2).
`GTI_SigmaSea.m` prend |cos φ| (pire cas) : la forme signée est gardée, pour que le côté au vent l'emporte.
Amplitude : loi K (texture gamma de forme ν, moyenne 1, × chatoiement de Rayleigh) ; ν du modèle empirique de Ward
K. D., Baker C. J. et Watts S. (1990, *Maritime surveillance radar. Part 1*, IEE Proc. F 137 (2), éq. 13) :
log10 ν = ⅔·log10 ψ° + ⅝·log10 l + a − k (l : résolution transversale r·θ_H en m ; ψ° de 0,1° à 10°, borné à ce
domaine ; a = 0 sans houle ; k = 1,7 en polarisation horizontale), établi en bande X pour une résolution en distance
d'environ 4 m (Part 2) et appliqué tel quel à la case de résolution cτ/2. Texture tirée par case de la vidéo avec la
forme ν/L (L : cases dans cτ/2) puis étalée par l'impulsion comme les échos : somme de L gammas de forme ν/L = gamma
de forme ν, corrélée sur cτ/2 ; indépendante d'un rayon à l'autre et d'un tour à l'autre.

**Pluie** (toute la zone pleut tant que l'environnement n'a pas de zones de pluie) : intensité en mm/h tirée de
`ReglagesEnvironnement.pluie` (0 à 1) par `INTENSITES_PLUIE` (ESTIME) ; atténuation spécifique γ = k·R^α (dB/km)
de l'UIT-R P.838-3 (éq. 1 à 3, tableaux 1 et 3, polarisation horizontale ; 0,00930 et 1,290 à 9 410 MHz, entre les
valeurs du tableau 5 à 9 et 10 GHz), aller et retour sur toute la distance ; écho de volume η = π⁵·|K|²·Z/λ⁴ avec
Z = 200·R^1,6 (mm⁶/m³ ; Marshall J. S. et Palmer W. McK., 1948, *The distribution of raindrops with size*, J. Meteor.
5) et |K|² = 0,93 (eau ; Battan L. J., 1973, *Radar Observation of the Atmosphere*), sur le volume du faisceau entre la
mer et le sommet de la pluie, sans masque de la terre ; amplitude de Rayleigh (diffuseurs nombreux).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from pytheas.serveur.capteurs.radar.antenne import (
    NOMBRE_CASES, RAYON_EFFECTIF, RAYONS_PAR_TOUR, VITESSE_LUMIERE, Antenne, diagramme_aller_retour,
)

# Modèle du NRL, polarisation horizontale (NRL_SigmaSea.m, coefficients « H »), domaine 0,1° à 60°, 0,5 à 35 GHz,
# état de mer 0 à 6.
NRL_H = (-73.0, 20.781, 7.351, 25.65, 0.0054)
ETAT_MER_MAX = 6.0
# GIT : V = 2,15·SS^1,04 (m/s).
GIT_V1, GIT_EXPOSANT = 2.15, 1.04
# Ward, Baker et Watts (1990), éq. 13 : k en polarisation horizontale, domaine de l'angle de rasance (degrés).
K_POL_H = 1.7
RASANCE_FORME = (0.1, 10.0)

# Intensité de pluie (mm/h) selon `pluie` (0 à 1 ; types.py : 0,3 faible, 0,6 modérée, 1 forte). ESTIME : faible et
# forte aux deux pluies d'essai des radars de MSC.192(79), § 5.3.1.3.3 (« light rain » 4 mm/h, « heavy rain »
# 16 mm/h), modérée au milieu géométrique (8 mm/h), linéaire entre les points.
INTENSITES_PLUIE = ((0.0, 0.3, 0.6, 1.0), (0.0, 4.0, 8.0, 16.0))
# UIT-R P.838-3, tableaux 1 (k_H : a, b, c ; m_k, c_k) et 3 (α_H : a, b, c ; m_α, c_α).
P838_K_H = ((-5.33980, -0.10008, 1.13098), (-0.35351, 1.26970, 0.45400), (-0.23789, 0.86036, 0.15354),
            (-0.94158, 0.64552, 0.16817)), -0.18961, 0.71147
P838_ALPHA_H = ((-0.14318, 1.82442, -0.55187), (0.29591, 0.77564, 0.19822), (0.32177, 0.63773, 0.13164),
                (-5.37610, -0.96230, 1.47828), (16.1721, -3.29980, 3.43990)), 0.67849, -1.95537
MARSHALL_PALMER = (200.0, 1.6)        # Z = a·R^b
K2_EAU = 0.93
# Sommet de la pluie au-dessus de la mer. ESTIME : hauteur de pluie de l'UIT-R P.839-4 (isotherme 0 °C + 0,36 km),
# isotherme pris à 2,1 km, ordre de grandeur de sa moyenne annuelle sur la Manche (carte de la P.839 non relue).
SOMMET_PLUIE = 2500.0


@dataclass(frozen=True)
class Meteo:
    """Ce que le radar lit de l'environnement à un instantané."""

    etat_mer: float                   # 0 à 6
    vent_grille: float                # rad, direction grille d'où vient le vent
    pluie: float                      # mm/h

    @property
    def nulle(self) -> bool:
        return self.etat_mer <= 0.0 and self.pluie <= 0.0


def etat_de_mer(vent: float) -> float:
    """État de mer (0 à 6) d'un vent vrai moyen (m/s), relation du GIT inversée."""
    return min(ETAT_MER_MAX, (max(vent, 0.0) / GIT_V1) ** (1.0 / GIT_EXPOSANT))


def intensite_pluie(pluie: float) -> float:
    """mm/h d'une intensité de pluie de l'environnement (0 à 1)."""
    return float(np.interp(pluie, *INTENSITES_PLUIE))


def meteo(vent: float, direction_vraie: float, pluie: float, convergence: float) -> Meteo:
    """Meteo d'un vent vrai (m/s, direction vraie d'où il vient, rad), d'une pluie (0 à 1) et de la convergence (rad)."""
    return Meteo(etat_de_mer(vent), direction_vraie - convergence, intensite_pluie(pluie))


def _p838(table, frequence: float) -> float:
    termes, m, c = table
    lf = math.log10(frequence / 1e9)
    return sum(a * math.exp(-((lf - b) / cc) ** 2) for a, b, cc in termes) + m * lf + c


def attenuation_pluie(pluie: float, frequence: float) -> float:
    """Atténuation spécifique aller (dB/km) d'une pluie de `pluie` mm/h, polarisation horizontale (UIT-R P.838-3)."""
    if pluie <= 0.0:
        return 0.0
    return 10.0 ** _p838(P838_K_H, frequence) * pluie ** _p838(P838_ALPHA_H, frequence)


def reflectivite_pluie(pluie: float, longueur_onde: float) -> float:
    """η (m²/m³) d'une pluie de `pluie` mm/h (Marshall-Palmer, Rayleigh)."""
    z = MARSHALL_PALMER[0] * pluie ** MARSHALL_PALMER[1] * 1e-18
    return math.pi ** 5 * K2_EAU * z / longueur_onde ** 4


def rasance(h: float, r: np.ndarray) -> np.ndarray:
    """Angle de rasance (rad) de la mer à la distance r d'une antenne à h, terre au rayon effectif ; ≤ 0 au-delà de
    l'horizon. sin ψ = h/r + h²/(2·kR·r) − r/(2·kR)."""
    return np.arcsin(np.clip(h / r + h * h / (2.0 * RAYON_EFFECTIF * r) - r / (2.0 * RAYON_EFFECTIF), -1.0, 1.0))


def reflectivite_mer(psi: np.ndarray, frequence: float, etat: float) -> np.ndarray:
    """σ⁰ (m²/m², rapport) du modèle du NRL, polarisation horizontale ; 0 pour ψ ≤ 0 ou un état de mer nul."""
    if etat <= 0.0:
        return np.zeros(np.shape(psi))
    c1, c2, c3, c4, c5 = NRL_H
    d = np.degrees(np.maximum(psi, 1e-9))
    f = frequence / 1e9
    db = (c1 + c2 * np.log10(np.sin(np.radians(d))) + (27.5 + c3 * d) * math.log10(f) / (1.0 + 0.95 * d)
          + c4 * (1.0 + etat) ** (1.0 / (2.0 + 0.085 * d + 0.033 * etat)) + c5 * d * d)
    return np.where(psi > 0.0, 10.0 ** (db / 10.0), 0.0)


def facteur_vent(cos_phi: np.ndarray, psi: np.ndarray, longueur_onde: float) -> np.ndarray:
    """Facteur de gisement du GIT (rapport ; φ = 0 face au vent)."""
    return np.exp(0.2 * cos_phi * (1.0 - 2.8 * np.maximum(psi, 0.0)) * (longueur_onde + 0.015) ** -0.4)


@lru_cache(maxsize=16)
def ouverture_integree(antenne: Antenne) -> float:
    """∫ g² dφ du diagramme horizontal aller et retour sur le tour (rad), lobes secondaires compris."""
    pas = 2.0 * math.pi / RAYONS_PAR_TOUR
    return float(diagramme_aller_retour(antenne, np.arange(RAYONS_PAR_TOUR) * pas).sum() * pas)


def longueur_impulsion(impulsion: float, pas: float) -> int:
    """Cases couvertes par cτ/2."""
    return max(1, int(round(VITESSE_LUMIERE * impulsion / 2.0 / pas)))


def forme_texture(antenne: Antenne, portee: float, impulsion: float) -> np.ndarray:
    """Forme de la loi gamma (moyenne 1) de la texture tirée par case, ν/L (voir l'en-tête), (NOMBRE_CASES,)."""
    pas = portee / NOMBRE_CASES
    r = (np.arange(NOMBRE_CASES) + 0.5) * pas
    longueur = longueur_impulsion(impulsion, pas)
    psi = np.clip(np.degrees(rasance(antenne.hauteur, r)), *RASANCE_FORME)
    nu = 10.0 ** (2.0 / 3.0 * np.log10(psi) + 5.0 / 8.0 * np.log10(r * antenne.ouverture_h) - K_POL_H)
    return nu / longueur


@lru_cache(maxsize=16)
def volume_vertical(antenne: Antenne, portee: float) -> np.ndarray:
    """∫ du diagramme vertical aller et retour (rad) du site de la mer à celui du sommet de la pluie, au centre de
    chaque case (NOMBRE_CASES,) ; tableau partagé, à ne pas modifier."""
    r = (np.arange(NOMBRE_CASES) + 0.5) * (portee / NOMBRE_CASES)
    chute = r * r / (2.0 * RAYON_EFFECTIF)
    bas = np.arctan((-antenne.hauteur - chute) / r)
    haut = np.arctan((SOMMET_PLUIE - antenne.hauteur - chute) / r)
    c = 8.0 * math.log(2.0) / antenne.ouverture_v ** 2
    erf = np.vectorize(math.erf)
    return math.sqrt(math.pi / c) / 2.0 * (erf(haut * math.sqrt(c)) - erf(bas * math.sqrt(c)))
