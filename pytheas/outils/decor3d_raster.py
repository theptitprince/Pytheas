# ETDEL © 2026 — décor 3D (J11c) : grilles géoréférencées, échantillonnage bilinéaire, remplissage de polygones
"""Outils de grille du décor 3D, numpy seul : lecture des grilles téléchargées (BIL de l'IGN, TIFF flottants de
l'Environment Agency par Pillow, JPEG), échantillonnage bilinéaire avec cases sans donnée, remplissage de polygones
(règle pair-impair, ligne par ligne), dilatation d'un masque, simplification de Douglas-Peucker."""

from __future__ import annotations

import io
import math
from dataclasses import dataclass

import numpy as np


@dataclass
class GrilleGeo:
    """Grille régulière en (lat, lon) ou en (nord, est) d'un système plan : `valeurs[ligne, colonne]`, la ligne 0 au
    bord haut (y maximal). Pixels « surfaciques » : le pixel (i, j) couvre [x0 + j·dx, x0 + (j+1)·dx] ×
    [y1 − (i+1)·dy, y1 − i·dy]. Cases sans donnée en NaN."""
    valeurs: np.ndarray
    x0: float
    y1: float
    dx: float
    dy: float

    @staticmethod
    def depuis_boite(valeurs: np.ndarray, x0: float, y0: float, x1: float, y1: float) -> "GrilleGeo":
        h, w = valeurs.shape[:2]
        return GrilleGeo(valeurs, x0, y1, (x1 - x0) / w, (y1 - y0) / h)

    def pixels(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Coordonnées continues (colonne, ligne) des centres : le centre du pixel (i, j) est en (j, i)."""
        return (np.asarray(x) - self.x0) / self.dx - 0.5, (self.y1 - np.asarray(y)) / self.dy - 0.5

    def echantillonner(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Valeur bilinéaire ; NaN hors de la grille ; près d'une case sans donnée : moyenne des voisines valides."""
        c, l = self.pixels(x, y)
        return bilineaire(self.valeurs, l, c)

    def plus_proche(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        c, l = self.pixels(x, y)
        h, w = self.valeurs.shape[:2]
        i = np.clip(np.rint(l).astype(np.int64), 0, h - 1)
        j = np.clip(np.rint(c).astype(np.int64), 0, w - 1)
        dedans = (l > -0.5) & (l < h - 0.5) & (c > -0.5) & (c < w - 0.5)
        v = self.valeurs[i, j].astype(np.float64)
        return np.where(dedans, v, np.nan)


def bilineaire(valeurs: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    h, w = valeurs.shape
    l = np.asarray(l, dtype=np.float64)
    c = np.asarray(c, dtype=np.float64)
    dedans = (l >= -0.5) & (l <= h - 0.5) & (c >= -0.5) & (c <= w - 0.5)
    lc = np.clip(l, 0.0, h - 1.0)
    cc = np.clip(c, 0.0, w - 1.0)
    i0 = np.clip(np.floor(lc).astype(np.int64), 0, max(h - 2, 0))
    j0 = np.clip(np.floor(cc).astype(np.int64), 0, max(w - 2, 0))
    i1 = np.minimum(i0 + 1, h - 1)
    j1 = np.minimum(j0 + 1, w - 1)
    fl = lc - i0
    fc = cc - j0
    v = [valeurs[i0, j0], valeurs[i0, j1], valeurs[i1, j0], valeurs[i1, j1]]
    p = [(1 - fl) * (1 - fc), (1 - fl) * fc, fl * (1 - fc), fl * fc]
    somme = np.zeros(l.shape)
    poids = np.zeros(l.shape)
    for vk, pk in zip(v, p):
        ok = np.isfinite(vk)
        somme += np.where(ok, vk, 0.0) * pk
        poids += np.where(ok, pk, 0.0)
    resultat = np.where(poids > 0.25, somme / np.maximum(poids, 1e-12), np.nan)
    return np.where(dedans, resultat, np.nan)


def lire_bil(octets: bytes, largeur: int, hauteur: int, sans_donnee: float = -99990.0) -> np.ndarray:
    """BIL flottant de 32 bits petit-boutiste de l'IGN ; valeurs sous `sans_donnee` en NaN."""
    a = np.frombuffer(octets, dtype="<f4").reshape(hauteur, largeur).astype(np.float32)
    return np.where(a < sans_donnee, np.nan, a).astype(np.float32)


def lire_tiff_flottant(octets: bytes) -> np.ndarray:
    """TIFF flottant non compressé (WCS de l'Environment Agency), lu par Pillow (mode F) ; sans donnée en NaN : valeur
    −3,4·10³⁸ (balise GDAL_NODATA), et 0 exact que le service rend hors de sa couverture (constaté le 03/11/2026)."""
    from PIL import Image
    image = Image.open(io.BytesIO(octets))
    a = np.array(image, dtype=np.float32)
    return np.where((a < -1000.0) | (a > 10000.0) | (a == 0.0), np.nan, a).astype(np.float32)


def lire_jpeg(octets: bytes) -> np.ndarray:
    from PIL import Image
    return np.array(Image.open(io.BytesIO(octets)).convert("RGB"), dtype=np.uint8)


def remplir(anneaux: list[np.ndarray], hauteur: int, largeur: int) -> np.ndarray:
    """Masque booléen (hauteur, largeur) des pixels dont le centre (j + 0,5, i + 0,5) est dans les anneaux (coordonnées
    pixel (x = colonne, y = ligne), règle pair-impair : trous compris)."""
    masque = np.zeros((hauteur, largeur + 1), dtype=np.int32)
    for anneau in anneaux:
        a = np.asarray(anneau, dtype=np.float64)
        if len(a) < 3:
            continue
        x0, y0 = a[:, 0], a[:, 1]
        x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
        ymin = np.minimum(y0, y1)
        ymax = np.maximum(y0, y1)
        r0 = np.clip(np.ceil(ymin - 0.5).astype(np.int64), 0, hauteur)
        r1 = np.clip(np.ceil(ymax - 0.5).astype(np.int64), 0, hauteur)
        n = r1 - r0
        utiles = n > 0
        if not utiles.any():
            continue
        idx = np.repeat(np.nonzero(utiles)[0], n[utiles])
        decal = np.arange(len(idx)) - np.repeat(np.cumsum(n[utiles]) - n[utiles], n[utiles])
        lignes = r0[idx] + decal
        y = lignes + 0.5
        t = (y - y0[idx]) / (y1[idx] - y0[idx])
        x = x0[idx] + t * (x1[idx] - x0[idx])
        colonnes = np.clip(np.ceil(x - 0.5).astype(np.int64), 0, largeur)
        np.add.at(masque, (lignes, colonnes), 1)
    return (np.cumsum(masque, axis=1)[:, :largeur] % 2).astype(bool)


def dilater(masque: np.ndarray, rayon: int) -> np.ndarray:
    """Dilatation par un octogone de rayon `rayon` cases (alternance des voisinages à 4 et à 8)."""
    m = masque.copy()
    for k in range(rayon):
        n = m.copy()
        n[1:, :] |= m[:-1, :]
        n[:-1, :] |= m[1:, :]
        n[:, 1:] |= m[:, :-1]
        n[:, :-1] |= m[:, 1:]
        if k % 2 == 1:
            n[1:, 1:] |= m[:-1, :-1]
            n[:-1, :-1] |= m[1:, 1:]
            n[1:, :-1] |= m[:-1, 1:]
            n[:-1, 1:] |= m[1:, :-1]
        m = n
    return m


def douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Polyligne simplifiée (Douglas et Peucker 1973), extrémités gardées."""
    if len(points) <= 2 or tolerance <= 0.0:
        return points
    garder = np.zeros(len(points), dtype=bool)
    garder[0] = garder[-1] = True
    pile = [(0, len(points) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2:
            continue
        pa, pb = points[a], points[b]
        d = pb - pa
        longueur = math.hypot(d[0], d[1])
        seg = points[a + 1:b] - pa
        if longueur < 1e-12:
            dist = np.hypot(seg[:, 0], seg[:, 1])
        else:
            dist = np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / longueur
        k = int(np.argmax(dist))
        if dist[k] > tolerance:
            garder[a + 1 + k] = True
            pile.append((a, a + 1 + k))
            pile.append((a + 1 + k, b))
    return points[garder]


def simplifier_anneau(anneau: np.ndarray, tolerance: float) -> np.ndarray:
    """Anneau fermé (sans répétition du premier point) simplifié ; au moins trois points gardés."""
    if len(anneau) <= 4 or tolerance <= 0.0:
        return anneau
    loin = int(np.argmax(np.hypot(anneau[:, 0] - anneau[0, 0], anneau[:, 1] - anneau[0, 1])))
    a = douglas_peucker(anneau[:loin + 1], tolerance)
    b = douglas_peucker(np.vstack([anneau[loin:], anneau[:1]]), tolerance)
    resultat = np.vstack([a[:-1], b[:-1]])
    return resultat if len(resultat) >= 3 else anneau


def aire_signee(anneau: np.ndarray) -> float:
    x, y = anneau[:, 0], anneau[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
