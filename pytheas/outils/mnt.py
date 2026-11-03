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
