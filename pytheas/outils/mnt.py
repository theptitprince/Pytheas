# ETDEL © 2026 — MNT topo-bathymétrique (grille ASCII ArcInfo) : lecture d'une fenêtre et grille au zéro hydrographique
"""Lecture d'un MNT en grille ASCII ArcInfo (« .asc » : en-tête NCOLS, NROWS, XLLCORNER, YLLCORNER, CELLSIZE,
NODATA_VALUE, puis les lignes de la grille du Nord au Sud), en géographiques WGS84 (degrés), comme le MNT
topo-bathymétrique côtier du détroit du Pas-de-Calais du SHOM (projet TANDEM, 0,0002°), et rééchantillonnage dans le
plan de calcul d'une zone (`pytheas.commun.geo.PlanCalcul`), en cotes au zéro hydrographique (m, positives vers le bas).

Seules les lignes de la fenêtre utile sont converties en nombres (le fichier entier en fait plus de 600 Mo). Valeurs
du MNT : altitudes (m, positives vers le haut) au-dessus du niveau de référence du MNT (version « PBMA » : plus basses
mers astronomiques ; « ZNEG » : fonds négatifs). Cote au ZH = −(altitude + écart), où écart = hauteur du niveau de
référence du MNT au-dessus du ZH (RAM du SHOM : PBMA à Calais = 0,19 m au-dessus du ZH). Le niveau PBMA du MNT est une
surface ; l'écart de la RAM, mesuré au port, est appliqué partout dans la zone (approximation documentée dans la note du
jalon J11).

Cases sans donnée (NODATA) : remplies par la moyenne des cases voisines connues, de proche en proche (au plus
`passes_max` passes), et comptées ; la carte et la physique ne voient jamais de trou.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pytheas.commun.geo import PlanCalcul


@dataclass
class GrilleGeographique:
    """Fenêtre d'un MNT : valeurs (lignes du Sud au Nord), latitude et longitude du centre de la première case, pas."""

    valeurs: np.ndarray          # (lignes, colonnes), NaN sans donnée
    lat0: float                  # centre de la case [0, 0] (Sud-Ouest)
    lon0: float
    pas: float                   # degrés

    def echantillonner(self, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
        """Interpolation bilinéaire aux points (lat, lon) ; NaN hors de la fenêtre ou près d'une case sans donnée."""
        i = (np.asarray(lat, dtype=float) - self.lat0) / self.pas
        j = (np.asarray(lon, dtype=float) - self.lon0) / self.pas
        lignes, colonnes = self.valeurs.shape
        dedans = (i >= 0.0) & (i <= lignes - 1) & (j >= 0.0) & (j <= colonnes - 1)
        i = np.clip(i, 0.0, lignes - 1.0)
        j = np.clip(j, 0.0, colonnes - 1.0)
        i0 = np.minimum(np.floor(i).astype(int), lignes - 2)
        j0 = np.minimum(np.floor(j).astype(int), colonnes - 2)
        fi, fj = i - i0, j - j0
        v = self.valeurs
        resultat = ((1.0 - fi) * ((1.0 - fj) * v[i0, j0] + fj * v[i0, j0 + 1])
                    + fi * ((1.0 - fj) * v[i0 + 1, j0] + fj * v[i0 + 1, j0 + 1]))
        return np.where(dedans, resultat, np.nan)


def lire_entete(chemin: str | Path) -> dict:
    entete = {}
    with open(chemin, "rb") as fichier:
        for _ in range(6):
            cle, valeur = fichier.readline().decode("ascii").split()
            entete[cle.upper()] = float(valeur)
    return entete


def lire_fenetre(chemin: str | Path, lat_min: float, lon_min: float, lat_max: float, lon_max: float,
                 marge: int = 2) -> GrilleGeographique:
    """Fenêtre [lat_min, lat_max] × [lon_min, lon_max] (avec `marge` cases de plus) d'une grille ASCII ArcInfo."""
    entete = lire_entete(chemin)
    colonnes, lignes = int(entete["NCOLS"]), int(entete["NROWS"])
    pas = entete["CELLSIZE"]
    # Coin inférieur gauche : XLLCORNER/YLLCORNER (bord des cases) ou XLLCENTER/YLLCENTER (centre).
    if "XLLCENTER" in entete:
        lon_centre0, lat_centre0 = entete["XLLCENTER"], entete["YLLCENTER"]
    else:
        lon_centre0, lat_centre0 = entete["XLLCORNER"] + pas / 2.0, entete["YLLCORNER"] + pas / 2.0
    sans_donnee = entete.get("NODATA_VALUE", -9999.0)
    j0 = max(0, int(math.floor((lon_min - lon_centre0) / pas)) - marge)
    j1 = min(colonnes - 1, int(math.ceil((lon_max - lon_centre0) / pas)) + marge)
    # Ligne r du fichier (r = 0 au Nord) : latitude du centre = lat_centre0 + (lignes − 1 − r)·pas.
    i_sud = max(0, int(math.floor((lat_min - lat_centre0) / pas)) - marge)
    i_nord = min(lignes - 1, int(math.ceil((lat_max - lat_centre0) / pas)) + marge)
    r_debut, r_fin = lignes - 1 - i_nord, lignes - 1 - i_sud
    valeurs = np.empty((r_fin - r_debut + 1, j1 - j0 + 1))
    with open(chemin, "rb") as fichier:
        for _ in range(6):
            fichier.readline()
        for r in range(r_fin + 1):
            ligne = fichier.readline()
            if r < r_debut:
                continue
            nombres = np.array(ligne.split(), dtype=float)
            if len(nombres) != colonnes:
                raise ValueError(f"{chemin} : ligne {r} de {len(nombres)} valeurs au lieu de {colonnes}")
            valeurs[r - r_debut] = nombres[j0:j1 + 1]
    valeurs[np.isclose(valeurs, sans_donnee, rtol=1e-6) | (np.abs(valeurs) > 1.0e10)] = np.nan
    return GrilleGeographique(valeurs[::-1].copy(), lat_centre0 + i_sud * pas, lon_centre0 + j0 * pas, pas)


def remplir_trous(valeurs: np.ndarray, passes_max: int = 200) -> tuple[np.ndarray, int]:
    """Cases NaN remplies par la moyenne de leurs voisines connues (8-voisinage), de proche en proche ; rend la grille
    remplie et le nombre de cases remplies."""
    grille = valeurs.copy()
    manquantes = int(np.count_nonzero(np.isnan(grille)))
    for _ in range(passes_max):
        trous = np.isnan(grille)
        if not trous.any():
            break
        somme = np.zeros_like(grille)
        nombre = np.zeros_like(grille)
        connu = np.where(trous, 0.0, grille)
        poids = (~trous).astype(float)
        bordee = np.pad(connu, 1)
        bordes_poids = np.pad(poids, 1)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                somme += bordee[1 + di:1 + di + grille.shape[0], 1 + dj:1 + dj + grille.shape[1]]
                nombre += bordes_poids[1 + di:1 + di + grille.shape[0], 1 + dj:1 + dj + grille.shape[1]]
        remplir = trous & (nombre > 0)
        grille[remplir] = somme[remplir] / nombre[remplir]
    if np.isnan(grille).any():
        raise ValueError("MNT sans aucune donnée dans la fenêtre")
    return grille, manquantes


def grille_plan(mnt: GrilleGeographique, plan: PlanCalcul, emprise: dict, pas: float, ecart_reference_zh: float,
                marge: float = 0.0) -> tuple[np.ndarray, float, float, int]:
    """Cotes au ZH (m, positives vers le bas) sur la grille régulière du plan qui couvre l'emprise (pas `pas`, `marge`
    m de plus de chaque côté) : (cotes, n0, e0, cases sans donnée remplies)."""
    n0 = float(emprise["n_min"]) - marge
    e0 = float(emprise["e_min"]) - marge
    lignes = int(math.ceil((float(emprise["n_max"]) + marge - n0) / pas)) + 1
    colonnes = int(math.ceil((float(emprise["e_max"]) + marge - e0) / pas)) + 1
    N, E = np.meshgrid(n0 + pas * np.arange(lignes), e0 + pas * np.arange(colonnes), indexing="ij")
    lat, lon = plan.vers_wgs84(N.ravel(), E.ravel())
    altitudes = mnt.echantillonner(lat, lon).reshape(N.shape)
    altitudes, remplies = remplir_trous(altitudes)
    cotes = -(altitudes + float(ecart_reference_zh))
    return cotes, n0, e0, remplies


# --- J11c (0.21.0) : autres formats de MNT, remplissage rapide -------------------------------------------------------
def lire_geotiff(chemin: str | Path, lat_min: float, lon_min: float, lat_max: float, lon_max: float,
                 marge: int = 2) -> GrilleGeographique:
    """Fenêtre d'un GeoTIFF mono-bande en géographiques WGS84 (EPSG:4326), flottants, lu par Pillow (mode F) :
    géoréférence par la balise ModelTransformation (34264) ou ModelPixelScale (33550) et ModelTiepoint (33922), cases
    « aire » (coin des cases) ; sans donnée : balise GDAL_NODATA (42113), NaN, ou |v| > 1e10. Sert au MNT EMODnet
    Bathymetry (service WCS, 1/16 de minute d'arc) : élévations au-dessus des plus basses mers astronomiques (LAT)."""
    from PIL import Image

    with Image.open(chemin) as image:
        etiquettes = image.tag_v2
        valeurs = np.asarray(image, dtype=float).copy()
        if 34264 in etiquettes:
            m = [float(x) for x in etiquettes[34264]]
            pas_lon, lon_coin, pas_lat, lat_coin = m[0], m[3], -m[5], m[7]
        elif 33550 in etiquettes and 33922 in etiquettes:
            echelle = [float(x) for x in etiquettes[33550]]
            point = [float(x) for x in etiquettes[33922]]
            pas_lon, pas_lat = echelle[0], echelle[1]
            lon_coin, lat_coin = point[3] - point[0] * pas_lon, point[4] + point[1] * pas_lat
        else:
            raise ValueError(f"{chemin} : GeoTIFF sans géoréférence lisible")
        sans_donnee = etiquettes.get(42113)
    if abs(pas_lon - pas_lat) > 1e-9 * max(pas_lon, 1e-12):
        raise ValueError(f"{chemin} : cases non carrées en degrés ({pas_lon} × {pas_lat})")
    if sans_donnee is not None:
        try:
            valeurs[np.isclose(valeurs, float(str(sans_donnee).strip("\x00 ")), rtol=1e-6)] = np.nan
        except ValueError:
            pass
    valeurs[~np.isfinite(valeurs) | (np.abs(valeurs) > 1.0e10)] = np.nan
    pas = pas_lon
    lignes, colonnes = valeurs.shape
    lat_centre_nord, lon_centre0 = lat_coin - pas / 2.0, lon_coin + pas / 2.0
    lat_centre_sud = lat_centre_nord - (lignes - 1) * pas
    j0 = max(0, int(math.floor((lon_min - lon_centre0) / pas)) - marge)
    j1 = min(colonnes - 1, int(math.ceil((lon_max - lon_centre0) / pas)) + marge)
    i_sud = max(0, int(math.floor((lat_min - lat_centre_sud) / pas)) - marge)
    i_nord = min(lignes - 1, int(math.ceil((lat_max - lat_centre_sud) / pas)) + marge)
    if j1 < j0 or i_nord < i_sud:
        raise ValueError(f"{chemin} : fenêtre hors du GeoTIFF")
    sud_nord = valeurs[::-1]
    return GrilleGeographique(sud_nord[i_sud:i_nord + 1, j0:j1 + 1].copy(), lat_centre_sud + i_sud * pas,
                              lon_centre0 + j0 * pas, pas)


@dataclass
class MosaiqueProjetee:
    """MNT en dalles ASCII ArcInfo d'une projection plane (Litto3D du SHOM et de l'IGN : dalles de 1 km au pas de 5 m
    en Lambert-93, altitudes IGN69), assemblées en une grille régulière ; échantillonnée en WGS84 par pyproj (outil de
    l'atelier seulement ; RGF93 assimilé au WGS84 : écart de l'ordre du mètre en 2026, sous le pas des dalles)."""

    valeurs: np.ndarray          # (lignes, colonnes) du Sud au Nord, NaN sans donnée
    x0: float                    # centre de la case [0, 0] (m, projection)
    y0: float
    pas: float
    epsg: int

    @classmethod
    def depuis_dalles(cls, chemins: list, epsg: int = 2154) -> MosaiqueProjetee:
        entetes = [(Path(c), lire_entete(c)) for c in chemins]
        if not entetes:
            raise ValueError("aucune dalle de MNT")
        pas = entetes[0][1]["CELLSIZE"]

        def coin(e: dict) -> tuple[float, float]:
            if "XLLCENTER" in e:
                return e["XLLCENTER"], e["YLLCENTER"]
            return e["XLLCORNER"] + e["CELLSIZE"] / 2.0, e["YLLCORNER"] + e["CELLSIZE"] / 2.0

        x_min = min(coin(e)[0] for _, e in entetes)
        y_min = min(coin(e)[1] for _, e in entetes)
        x_max = max(coin(e)[0] + (e["NCOLS"] - 1) * pas for _, e in entetes)
        y_max = max(coin(e)[1] + (e["NROWS"] - 1) * pas for _, e in entetes)
        colonnes = int(round((x_max - x_min) / pas)) + 1
        lignes = int(round((y_max - y_min) / pas)) + 1
        valeurs = np.full((lignes, colonnes), np.nan, dtype=np.float32)
        for chemin, e in entetes:
            if abs(e["CELLSIZE"] - pas) > 1e-9:
                raise ValueError(f"{chemin} : pas {e['CELLSIZE']} différent de {pas}")
            dalle = np.loadtxt(chemin, skiprows=6, dtype=np.float32, ndmin=2)
            dalle[np.isclose(dalle, e.get("NODATA_VALUE", -99999.0), rtol=1e-6)] = np.nan
            xc, yc = coin(e)
            j = int(round((xc - x_min) / pas))
            i = int(round((yc - y_min) / pas))
            bloc = dalle[::-1]
            vue = valeurs[i:i + bloc.shape[0], j:j + bloc.shape[1]]
            np.copyto(vue, bloc[:vue.shape[0], :vue.shape[1]], where=np.isnan(vue))
        return cls(valeurs, x_min, y_min, float(pas), int(epsg))

    def echantillonner(self, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
        from pyproj import Transformer

        transfo = Transformer.from_crs(4326, self.epsg, always_xy=True)
        x, y = transfo.transform(np.asarray(lon, dtype=float), np.asarray(lat, dtype=float))
        i = (np.asarray(y) - self.y0) / self.pas
        j = (np.asarray(x) - self.x0) / self.pas
        lignes, colonnes = self.valeurs.shape
        dedans = (i >= 0.0) & (i <= lignes - 1) & (j >= 0.0) & (j <= colonnes - 1)
        i = np.clip(i, 0.0, lignes - 1.0)
        j = np.clip(j, 0.0, colonnes - 1.0)
        i0 = np.minimum(np.floor(i).astype(int), lignes - 2)
        j0 = np.minimum(np.floor(j).astype(int), colonnes - 2)
        fi, fj = i - i0, j - j0
        v = self.valeurs
        resultat = ((1.0 - fi) * ((1.0 - fj) * v[i0, j0] + fj * v[i0, j0 + 1])
                    + fi * ((1.0 - fj) * v[i0 + 1, j0] + fj * v[i0 + 1, j0 + 1]))
        return np.where(dedans, resultat, np.nan)


def remplir_trous_pyramide(valeurs: np.ndarray) -> tuple[np.ndarray, int]:
    """Cases NaN remplies par la moyenne des cases connues d'une pyramide de grilles de plus en plus grossières
    (facteur 2), chaque case prenant la valeur du niveau le plus fin qui en connaît une : rapide sur les grandes grilles
    (J11c : grandes étendues de terre sans donnée bathymétrique) ; rend la grille remplie et le nombre de cases
    remplies."""
    grille = np.array(valeurs, dtype=float)
    trous = np.isnan(grille)
    manquantes = int(np.count_nonzero(trous))
    if manquantes == 0:
        return grille, 0
    if manquantes == grille.size:
        raise ValueError("MNT sans aucune donnée dans la fenêtre")
    niveaux = [(np.where(trous, 0.0, grille), (~trous).astype(float))]
    while max(niveaux[-1][0].shape) > 1:
        somme, poids = niveaux[-1]
        lignes, colonnes = somme.shape
        lp, cp = lignes + lignes % 2, colonnes + colonnes % 2
        s = np.zeros((lp, cp))
        s[:lignes, :colonnes] = somme
        p = np.zeros((lp, cp))
        p[:lignes, :colonnes] = poids
        niveaux.append((s.reshape(lp // 2, 2, cp // 2, 2).sum(axis=(1, 3)),
                        p.reshape(lp // 2, 2, cp // 2, 2).sum(axis=(1, 3))))
    somme, poids = niveaux[-1]
    estime = np.where(poids > 0, somme / np.maximum(poids, 1e-300), 0.0)
    for somme, poids in reversed(niveaux[:-1]):
        lignes, colonnes = somme.shape
        parent = np.repeat(np.repeat(estime, 2, axis=0), 2, axis=1)[:lignes, :colonnes]
        estime = np.where(poids > 0, somme / np.maximum(poids, 1e-300), parent)
    grille[trous] = estime[trous]
    return grille, manquantes
