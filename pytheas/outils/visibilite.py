# ETDEL © 2026 — décor des zones : ce qui peut se voir depuis la mer, relief compris
"""Hauteur minimale visible depuis la mer (décision d'ETDEL du 05/11/2026) : le décor importé ne garde que ce qui peut se
voir d'une passerelle, œil à 60 m au-dessus de la mer pour être large ; ce qui est caché derrière une colline à 3 milles
est retiré, même tout près, et un clocher qui dépasse est gardé, même loin.

Pour chaque observateur posé sur l'eau, balayage de rayons sur le relief : la pente maximale rencontrée le long du rayon
donne, à chaque distance, la hauteur à partir de laquelle un objet sort du masque du relief et de l'horizon. Le résultat
est, pour chaque case d'une grille, la plus petite de ces hauteurs sur tous les observateurs.

Courbure et réfraction : chute apparente d²/(2R) × (1 − k), R = 6 371 km, k = 0,13 (valeur usuelle de la réfraction
terrestre) : horizon à 2,08 √h milles pour h en mètres, la formule des tables de portée (≈ 16 M pour 60 m).

Le relief vient d'un modèle de terrain sans bâtiments ni arbres : aucun objet ne masque un autre, ce qui garde plus que
nécessaire et ne retire jamais à tort à cause d'un bâtiment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np

HAUTEUR_OEIL = 60.0           # m au-dessus de la mer (ETDEL, 05/11/2026)
RAYON_TERRE = 6_371_000.0     # m
REFRACTION = 0.13             # coefficient usuel de réfraction terrestre
MARGE_HAUTEUR = 3.0           # m, ESTIME : erreurs du relief le long des lignes de crête, à juger à l'écran
PAS_GRILLE = 40.0             # m, ESTIME : côté d'une case, comparable à la résolution du relief
PAS_OBSERVATEURS = 800.0      # m, ESTIME : espacement des observateurs sur l'eau ; resserré à la côte
PAS_OBSERVATEURS_COTE = 200.0   # m, ESTIME
LARGEUR_COTE = 1000.0         # m, ESTIME : bande d'eau où les observateurs sont resserrés
NOMBRE_RAYONS = 1440          # ESTIME : un rayon par quart de degré
ELARGISSEMENT = 2             # cases, ESTIME : comble les trous entre rayons et garde une marge le long des crêtes


def chute(distance: np.ndarray | float) -> np.ndarray | float:
    """Abaissement apparent (m) d'un point à cette distance, courbure et réfraction comprises."""
    return np.asarray(distance) ** 2 / (2.0 * RAYON_TERRE) * (1.0 - REFRACTION)


def portee_horizon(hauteur_oeil: float, hauteur_objet: float = 0.0) -> float:
    """Portée géométrique (m) entre un œil et un objet, sans relief."""
    a = 2.0 * RAYON_TERRE / (1.0 - REFRACTION)
    return math.sqrt(a * max(hauteur_oeil, 0.0)) + math.sqrt(a * max(hauteur_objet, 0.0))


@dataclass
class CarteVisibilite:
    """Grille des hauteurs minimales visibles, en mètres dans le repère de la hauteur d'œil (inf : jamais vu)."""
    n_min: float
    e_min: float
    pas: float
    hauteur: np.ndarray
    marge: float = MARGE_HAUTEUR
    observateurs: int = 0

    def hauteur_visible(self, n: np.ndarray, e: np.ndarray) -> np.ndarray:
        i = np.floor((np.asarray(n, dtype=float) - self.n_min) / self.pas).astype(int)
        j = np.floor((np.asarray(e, dtype=float) - self.e_min) / self.pas).astype(int)
        dedans = (i >= 0) & (i < self.hauteur.shape[0]) & (j >= 0) & (j < self.hauteur.shape[1])
        v = np.full(i.shape, np.inf)
        v[dedans] = self.hauteur[i[dedans], j[dedans]]
        return v

    def visible(self, n: np.ndarray, e: np.ndarray, h: np.ndarray) -> np.ndarray:
        """Vrai si un point à la hauteur h peut se voir d'au moins un observateur."""
        return np.asarray(h, dtype=float) >= self.hauteur_visible(n, e) - self.marge


def _minimum_voisins(a: np.ndarray, cases: int) -> np.ndarray:
    """Minimum sur le voisinage carré, passe après passe (sans dépendance supplémentaire)."""
    r = a
    for _ in range(cases):
        haut = np.vstack([r[1:], r[-1:]])
        bas = np.vstack([r[:1], r[:-1]])
        r = np.minimum(np.minimum(r, haut), bas)
        droite = np.hstack([r[:, 1:], r[:, -1:]])
        gauche = np.hstack([r[:, :1], r[:, :-1]])
        r = np.minimum(np.minimum(r, droite), gauche)
    return r


def choisir_observateurs(est_eau: Callable[[np.ndarray, np.ndarray], np.ndarray],
                         bornes: tuple[float, float, float, float], pas: float = PAS_OBSERVATEURS,
                         pas_cote: float = PAS_OBSERVATEURS_COTE, largeur_cote: float = LARGEUR_COTE) -> np.ndarray:
    """(k, 2) observateurs (n, e) sur l'eau : réseau large au large, resserré dans la bande proche de la côte."""
    n0, n1, e0, e1 = bornes
    ns = np.arange(n0, n1 + pas_cote, pas_cote)
    es = np.arange(e0, e1 + pas_cote, pas_cote)
    gn, ge = np.meshgrid(ns, es, indexing="ij")
    eau = np.asarray(est_eau(gn.ravel(), ge.ravel()), dtype=bool).reshape(gn.shape)
    # Cases d'eau proches d'une terre : minimum des voisins de « eau » sur la largeur de la bande.
    cases = max(1, int(round(largeur_cote / pas_cote)))
    proche = eau & (_minimum_voisins(eau.astype(float), cases) < 0.5)
    pas_large = max(1, int(round(pas / pas_cote)))
    large = np.zeros_like(eau)
    large[::pas_large, ::pas_large] = True
    garde = proche | (eau & large)
    return np.stack([gn[garde], ge[garde]], axis=1)


def carte_visibilite(sol: Callable[[np.ndarray, np.ndarray], np.ndarray], observateurs: np.ndarray,
                     bornes: tuple[float, float, float, float], *, niveau_mer: float = 0.0,
                     hauteur_oeil: float = HAUTEUR_OEIL, pas: float = PAS_GRILLE, portee: float | None = None,
                     nombre_rayons: int = NOMBRE_RAYONS, marge: float = MARGE_HAUTEUR,
                     elargissement: int = ELARGISSEMENT) -> CarteVisibilite:
    """Calcule la carte sur `bornes` (n_min, n_max, e_min, e_max).

    `sol(n, e)` : relief dans le même repère que `niveau_mer` (NaN : pris au niveau de la mer) ; `portee` : distance
    maximale d'un rayon (par défaut l'horizon de l'œil pour un objet de 300 m, plus haut que tout le décor de la Manche)."""
    n0, n1, e0, e1 = bornes
    portee = portee if portee is not None else portee_horizon(hauteur_oeil, 300.0)
    ni = max(1, math.ceil((n1 - n0) / pas))
    nj = max(1, math.ceil((e1 - e0) / pas))
    resultat = np.full((ni, nj), np.inf)
    # Relief sur tout le domaine parcouru par les rayons.
    marge_rayons = portee + pas
    dn0, de0 = n0 - marge_rayons, e0 - marge_rayons
    dni = math.ceil((n1 - n0 + 2 * marge_rayons) / pas) + 1
    dnj = math.ceil((e1 - e0 + 2 * marge_rayons) / pas) + 1
    gn = dn0 + np.arange(dni) * pas
    ge = de0 + np.arange(dnj) * pas
    relief = np.empty((dni, dnj))
    for i in range(0, dni, 256):                # par lots : un appel à `sol` lit des tuiles de relief
        mn, me = np.meshgrid(gn[i:i + 256], ge, indexing="ij")
        relief[i:i + 256] = np.asarray(sol(mn.ravel(), me.ravel()), dtype=float).reshape(mn.shape)
    relief = np.nan_to_num(relief, nan=niveau_mer)
    relief = np.maximum(relief, niveau_mer)      # la mer ne masque rien sous son niveau
    oeil = niveau_mer + hauteur_oeil
    distances = np.arange(1, int(portee / pas) + 1) * pas
    courbure = chute(distances)
    angles = np.arange(nombre_rayons) * (2.0 * math.pi / nombre_rayons)
    dir_n, dir_e = np.cos(angles), np.sin(angles)
    pris = 0
    for on, oe in np.asarray(observateurs, dtype=float).reshape(-1, 2):
        # Rayons qui peuvent toucher la grille : ceux dont l'angle tombe dans le secteur vu de la boîte.
        coins = np.array([[n0, e0], [n0, e1], [n1, e0], [n1, e1]])
        vers = coins - (on, oe)
        d_max = float(np.hypot(vers[:, 0], vers[:, 1]).max())
        d_centre = math.hypot((n0 + n1) / 2 - on, (e0 + e1) / 2 - oe)
        rayon_boite = math.hypot(n1 - n0, e1 - e0) / 2
        if d_centre - rayon_boite > portee:
            continue
        pris += 1
        if d_centre > rayon_boite + pas:
            axe = math.atan2((e0 + e1) / 2 - oe, (n0 + n1) / 2 - on)
            demi = math.asin(min(1.0, rayon_boite / d_centre)) + 2.0 * math.pi / nombre_rayons
            ecart = np.abs((angles - axe + math.pi) % (2.0 * math.pi) - math.pi)
            choix = ecart <= demi
        else:
            choix = np.ones(nombre_rayons, dtype=bool)
        k = min(len(distances), int(min(d_max, portee) / pas) + 2)
        d = distances[:k]
        pn = on + np.outer(dir_n[choix], d)
        pe = oe + np.outer(dir_e[choix], d)
        ii = ((pn - dn0) / pas + 0.5).astype(int).clip(0, dni - 1)
        jj = ((pe - de0) / pas + 0.5).astype(int).clip(0, dnj - 1)
        pente = (relief[ii, jj] - oeil - courbure[:k]) / d
        masque = np.maximum.accumulate(pente, axis=1)
        # À chaque distance, le masque des points situés avant elle (le premier pas n'a rien devant lui).
        avant = np.hstack([np.full((len(masque), 1), -np.inf), masque[:, :-1]])
        v = np.full(avant.shape, -np.inf)
        libre = np.isfinite(avant)
        v[libre] = (oeil + courbure[:k] + avant * d)[libre]
        ci = np.floor((pn - n0) / pas).astype(int)
        cj = np.floor((pe - e0) / pas).astype(int)
        dedans = (ci >= 0) & (ci < ni) & (cj >= 0) & (cj < nj)
        np.minimum.at(resultat, (ci[dedans], cj[dedans]), v[dedans])
    resultat = _minimum_voisins(resultat, elargissement)
    return CarteVisibilite(n0, e0, pas, resultat, marge, pris)
