# ETDEL © 2026 — atelier : surfaces BathyElli v2.1 du SHOM (zéro hydrographique de chaque zone de marée), lecture (J12)
"""Surfaces BathyElli v2.1 du SHOM (Licence Ouverte 2.0) : hauteur ellipsoïdale (RGF93 v2, GRS80, époque 2000,0) du
zéro hydrographique de chaque zone de marée (« ZH / ell ») et du niveau moyen (« NM / ell »).

Format (descriptif du SHOM, mars 2023) : fichiers ASCII .glhi, colonnes longitude, latitude (degrés), hauteur
ellipsoïdale (m), incertitude à 1 sigma (m) ; les deux surfaces ont les mêmes points (vérifié à la lecture). Les
points sont des nœuds épars (environ 4 300 dans chacune des zones du Pas-de-Calais et de la baie de Seine), dans les
eaux françaises seulement (rien côté anglais : Douvres est à 16 km du point le plus proche).

Usage pour les fonds (remplace « port le plus proche », question 224) : le ZH change par sauts aux limites des zones
de marée ; la grandeur utile, NM − ZH (hauteur du niveau moyen au-dessus du ZH local), ne dépend pas du géoïde. Au point
le plus proche (pas d'interpolation, pour garder les sauts entre zones) :

    ZH_local (IGN69) = NM (IGN69) − (NM − ZH)_BathyElli

NM en IGN69 : celui des RAM au port voisin (NM au-dessus du ZH + cote du ZH : Calais +0,571, Dunkerque +0,547,
Boulogne +0,618, Le Havre +0,585 m) ; ESTIME : la surface moyenne varie de quelques centimètres entre ports voisins.
Contrôle aux ports des RAM (point BathyElli à moins de 1,3 km) : ZH retrouvé à 1 à 9 cm près à Calais, Dunkerque,
Boulogne, Le Havre et Antifer, 13 cm à Ouistreham, 27 cm à Honfleur (point voisin dans une autre zone de l'estuaire) ;
le NM des surfaces et celui des RAM ne sont pas rapportés à la même période. Le niveau moyen mesuré en 2023 (analyse
harmonique) est 10 à 20 cm au-dessus du NM des RAM : ne pas le prendre ici. L'écart au ZH de référence de la zone est
ZH_local − ZH_ref. Points plus loin que `rayon_max_m` : pas de valeur (NaN), garder alors le port le plus proche.

    s = SurfacesBathyElli.charger(dossier, lat_min, lat_max, lon_min, lon_max)
    r = s.au_plus_proche(lat, lon, rayon_max_m=3000.0)     # r.nm_moins_zh, r.zh_ell, r.distance_m, r.valide
    g = s.grille_plan(plan, n0, e0, pas, lignes, colonnes)  # même chose sur une grille du plan de calcul
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pytheas.outils import maree_donnees as md

FICHIER_ZH = "extrait/BATHYELLI_ZH_ell_V2_1/DATA/BathyElliv2.1_ATL_ZH.glhi"
FICHIER_NM = "extrait/BATHYELLI_NM_ell_V2_1/DATA/BathyElliv2.1_ATL_NM.glhi"
RAYON_TERRE = 6371000.0       # m, rayon moyen (distances de recherche seulement)
MARGE_DEGRES = 0.1            # marge autour de l'emprise demandée (points voisins hors emprise)
BLOC = 4096
TUILE = 0.1                   # degrés : tuiles de regroupement des requêtes (recherche du plus proche)


class ErreurBathyElli(ValueError):
    pass


@dataclass(frozen=True)
class ResultatZh:
    zh_ell: np.ndarray            # hauteur ellipsoïdale du ZH local (m)
    nm_ell: np.ndarray            # hauteur ellipsoïdale du NM (m)
    nm_moins_zh: np.ndarray       # NM au-dessus du ZH local (m)
    sigma_zh: np.ndarray          # incertitude du ZH (1 sigma, m)
    distance_m: np.ndarray        # distance au point BathyElli retenu
    valide: np.ndarray            # distance ≤ rayon_max


def _lire_glhi(chemin: Path) -> np.ndarray:
    tab = np.loadtxt(chemin, dtype=np.float64, ndmin=2)
    if tab.shape[1] != 4:
        raise ErreurBathyElli(f"{chemin} : 4 colonnes attendues, {tab.shape[1]} lues")
    return tab


class SurfacesBathyElli:
    """Points des surfaces ZH / ell et NM / ell (Manche et Atlantique) dans une emprise."""

    def __init__(self, lon: np.ndarray, lat: np.ndarray, zh: np.ndarray, nm: np.ndarray, sigma: np.ndarray) -> None:
        self.lon, self.lat, self.zh, self.nm, self.sigma = lon, lat, zh, nm, sigma
        if lon.size == 0:
            raise ErreurBathyElli("aucun point BathyElli dans l'emprise")

    @staticmethod
    def charger(dossier: Path, lat_min: float = -90.0, lat_max: float = 90.0, lon_min: float = -180.0,
                lon_max: float = 180.0) -> "SurfacesBathyElli":
        dossier = Path(dossier)
        source = md.lire_source(dossier)
        zh = _lire_glhi(md.verifier_fichier(dossier, FICHIER_ZH, source))
        nm = _lire_glhi(md.verifier_fichier(dossier, FICHIER_NM, source))
        if zh.shape != nm.shape or not np.array_equal(zh[:, :2], nm[:, :2]):
            raise ErreurBathyElli("surfaces ZH et NM sur des points différents")
        sel = ((zh[:, 1] >= lat_min - MARGE_DEGRES) & (zh[:, 1] <= lat_max + MARGE_DEGRES)
               & (zh[:, 0] >= lon_min - MARGE_DEGRES) & (zh[:, 0] <= lon_max + MARGE_DEGRES))
        return SurfacesBathyElli(zh[sel, 0], zh[sel, 1], zh[sel, 2], nm[sel, 2], zh[sel, 3])

    def au_plus_proche(self, lat, lon, rayon_max_m: float = 3000.0) -> ResultatZh:
        """Valeurs du point BathyElli le plus proche de chaque (lat, lon) (distance sur la sphère, approximation
        équirectangulaire locale, suffisante à quelques kilomètres)."""
        lat = np.atleast_1d(np.asarray(lat, dtype=np.float64))
        lon = np.atleast_1d(np.asarray(lon, dtype=np.float64))
        forme = np.broadcast_shapes(lat.shape, lon.shape)
        lat = np.broadcast_to(lat, forme).ravel()
        lon = np.broadcast_to(lon, forme).ravel()
        indice = np.zeros(lat.size, dtype=np.intp)
        dist = np.full(lat.size, np.inf)
        plat = np.radians(self.lat)
        plon = np.radians(self.lon)
        # Requêtes groupées par tuiles de TUILE degrés ; candidats : points de la tuile élargie du rayon de recherche
        # (un point plus loin que le rayon n'est de toute façon pas retenu).
        marge = math.degrees(rayon_max_m / RAYON_TERRE)
        marge_lon = marge / max(math.cos(math.radians(float(np.max(np.abs(lat))) if lat.size else 0.0)), 0.1)
        ti = np.floor(lat / TUILE).astype(np.int64)
        tj = np.floor(lon / TUILE).astype(np.int64)
        cle = ti * 100000 + tj
        ordre = np.argsort(cle, kind="stable")
        cles, debuts = np.unique(cle[ordre], return_index=True)
        fins = np.append(debuts[1:], ordre.size)
        for c, d, f in zip(cles, debuts, fins):
            q = ordre[d:f]
            i0, j0 = (c + 50000) // 100000, c - ((c + 50000) // 100000) * 100000
            la0, lo0 = i0 * TUILE, j0 * TUILE
            cand = np.nonzero((self.lat >= la0 - marge) & (self.lat <= la0 + TUILE + marge)
                              & (self.lon >= lo0 - marge_lon) & (self.lon <= lo0 + TUILE + marge_lon))[0]
            if cand.size == 0:
                continue
            for b in range(0, q.size, BLOC):
                qq = q[b:b + BLOC]
                la = np.radians(lat[qq])[:, None]
                lo = np.radians(lon[qq])[:, None]
                dx = (plon[cand][None, :] - lo) * np.cos(0.5 * (plat[cand][None, :] + la))
                dy = plat[cand][None, :] - la
                d2 = dx * dx + dy * dy
                k = np.argmin(d2, axis=1)
                indice[qq] = cand[k]
                dist[qq] = np.sqrt(d2[np.arange(k.size), k]) * RAYON_TERRE
        valide = dist <= rayon_max_m

        def f(x):
            v = np.where(valide, x[indice], np.nan)
            return v.reshape(forme)
        return ResultatZh(zh_ell=f(self.zh), nm_ell=f(self.nm), nm_moins_zh=f(self.nm - self.zh),
                          sigma_zh=f(self.sigma), distance_m=dist.reshape(forme), valide=valide.reshape(forme))

    def grille_plan(self, plan, n0: float, e0: float, pas: float, lignes: int, colonnes: int,
                    rayon_max_m: float = 3000.0) -> ResultatZh:
        """`au_plus_proche` aux nœuds d'une grille régulière du plan de calcul (n = n0 + i·pas, e = e0 + j·pas)."""
        n, e = np.meshgrid(n0 + pas * np.arange(lignes), e0 + pas * np.arange(colonnes), indexing="ij")
        lat, lon = plan.vers_wgs84(n.ravel(), e.ravel())
        r = self.au_plus_proche(np.asarray(lat), np.asarray(lon), rayon_max_m)
        return ResultatZh(*(np.asarray(x).reshape(lignes, colonnes) for x in (
            r.zh_ell, r.nm_ell, r.nm_moins_zh, r.sigma_zh, r.distance_m, r.valide)))


def zh_ign69(resultat: ResultatZh, nm_ign69) -> np.ndarray:
    """ZH local en IGN69 = NM (IGN69, celui du port voisin : ESTIME) − (NM − ZH) BathyElli."""
    return np.asarray(nm_ign69, dtype=np.float64) - resultat.nm_moins_zh


def ecart_zh(resultat: ResultatZh, nm_ign69, zh_ign69_reference: float) -> np.ndarray:
    """Écart ZH_local − ZH_ref (m) : à retrancher d'une sonde au ZH local pour la rapporter au ZH de référence."""
    return zh_ign69(resultat, nm_ign69) - float(zh_ign69_reference)


def distance_m(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dx = math.radians(lon2 - lon1) * math.cos(0.5 * (p1 + p2))
    return math.hypot(dx, p2 - p1) * RAYON_TERRE
