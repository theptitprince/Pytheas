# ETDEL © 2026 — atelier de zones : lecture des cartes raster en MBTiles déposées par ETDEL, extraction terre/eau des ports
"""Cartes raster en MBTiles déposées par ETDEL (`modeles_tiers/Shom/`, jamais versionnées).

Une carte MBTiles est une base SQLite (tables `tiles`, `metadata`) de tuiles PNG de 256 px en Web Mercator, numérotées
en TMS (tile_row = 2^z − 1 − y) : la position de chaque pixel se lit dans son numéro de tuile, sans calage à la main.

Ce module ne reproduit pas la carte : il en tire, dans les boîtes des ports seulement, un masque terre / découvrant /
eau, vectorisé puis comparé au trait de côte de la zone. Tout ce qu'il produit (masques, polygones, comparaisons) va
dans `donnees/shom_extraits/`, jamais versionné ni publié. Bases ouvertes en lecture seule (mode=ro, immutable=1).
"""

from __future__ import annotations

import argparse
import io
import json
import math
import sqlite3
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pytheas.commun.bibliotheque import chemin_zone, dossier_paquet
from pytheas.commun.chemins import RACINE
from pytheas.outils.osm_extrait import aire, dans_anneau, douglas_peucker

TAILLE_TUILE = 256
DEMI_TOUR_MERCATOR = 20037508.342789244   # m : demi-équateur de la sphère du Web Mercator (EPSG:3857)


@dataclass(frozen=True)
class Boite:
    """Boîte WGS84 d'un port, en degrés décimaux."""
    lat_min: float
    lon_min: float
    lat_max: float
    lon_max: float


def lat_vers_y(lat, z: int):
    """Latitude (degrés) → ordonnée de pixel au zoom z (y vers le bas, origine au Nord de la projection)."""
    r = np.radians(lat)
    return (1.0 - np.arcsinh(np.tan(r)) / math.pi) / 2.0 * TAILLE_TUILE * 2 ** z


def lon_vers_x(lon, z: int):
    return (np.asarray(lon, dtype=float) + 180.0) / 360.0 * TAILLE_TUILE * 2 ** z


def y_vers_lat(y, z: int):
    return np.degrees(np.arctan(np.sinh(math.pi * (1.0 - 2.0 * np.asarray(y, dtype=float) / (TAILLE_TUILE * 2 ** z)))))


def x_vers_lon(x, z: int):
    return np.asarray(x, dtype=float) / (TAILLE_TUILE * 2 ** z) * 360.0 - 180.0


def resolution_m(lat: float, z: int) -> float:
    """Taille au sol d'un pixel au zoom z (m), sur la sphère du Web Mercator (ramenée à la latitude)."""
    return 2.0 * DEMI_TOUR_MERCATOR / (TAILLE_TUILE * 2 ** z) * math.cos(math.radians(lat))


@dataclass(frozen=True)
class Georef:
    """Position d'une image dans la pyramide : pixel (i ligne, j colonne) ↔ WGS84 (centre du pixel)."""
    z: int
    x0: int
    y0: int

    def vers_wgs84(self, i, j) -> tuple[np.ndarray, np.ndarray]:
        return (y_vers_lat(np.asarray(i, dtype=float) + 0.5 + self.y0, self.z),
                x_vers_lon(np.asarray(j, dtype=float) + 0.5 + self.x0, self.z))

    def vers_pixel(self, lat, lon) -> tuple[np.ndarray, np.ndarray]:
        return lat_vers_y(lat, self.z) - self.y0 - 0.5, lon_vers_x(lon, self.z) - self.x0 - 0.5


class CarteMbtiles:
    """Une base MBTiles ouverte en lecture seule."""

    def __init__(self, chemin: str | Path) -> None:
        self.chemin = Path(chemin)
        self.base = sqlite3.connect(f"file:{self.chemin.as_posix()}?mode=ro&immutable=1", uri=True)
        self.metadata = dict(self.base.execute("select name, value from metadata").fetchall())

    def tuile(self, z: int, x: int, y: int) -> np.ndarray | None:
        """Tuile (x, y de la pyramide, y vers le bas) en tableau RGBA, ou None."""
        ligne = self.base.execute("select tile_data from tiles where zoom_level=? and tile_column=? and tile_row=?",
                                  (z, x, 2 ** z - 1 - y)).fetchone()
        if ligne is None:
            return None
        from PIL import Image
        return np.asarray(Image.open(io.BytesIO(ligne[0])).convert("RGBA"))

    def fermer(self) -> None:
        self.base.close()


def mosaique(cartes: list[CarteMbtiles], boite: Boite, z: int, z_min: int = 10) -> tuple[np.ndarray, np.ndarray, Georef]:
    """Image RGB de la boîte au zoom z et zoom d'origine de chaque pixel (0 : rien).

    Chaque pixel vient de la première carte de la liste qui le couvre au zoom le plus fort possible ; un zoom plus
    faible est agrandi au plus proche (le rapport le mesure : on ne fabrique aucun détail).
    """
    x1 = int(lon_vers_x(boite.lon_min, z)) // TAILLE_TUILE
    x2 = int(lon_vers_x(boite.lon_max, z)) // TAILLE_TUILE
    y1 = int(lat_vers_y(boite.lat_max, z)) // TAILLE_TUILE
    y2 = int(lat_vers_y(boite.lat_min, z)) // TAILLE_TUILE
    hauteur, largeur = (y2 - y1 + 1) * TAILLE_TUILE, (x2 - x1 + 1) * TAILLE_TUILE
    image = np.zeros((hauteur, largeur, 3), dtype=np.uint8)
    origine = np.zeros((hauteur, largeur), dtype=np.uint8)
    for zoom in range(z, z_min - 1, -1):
        rapport = 2 ** (z - zoom)
        for carte in cartes:
            for x in range(x1 // rapport, x2 // rapport + 1):
                for y in range(y1 // rapport, y2 // rapport + 1):
                    # Fenêtre de cette tuile dans l'image (au zoom z).
                    j0, i0 = x * rapport * TAILLE_TUILE - x1 * TAILLE_TUILE, y * rapport * TAILLE_TUILE - y1 * TAILLE_TUILE
                    j1, i1 = j0 + TAILLE_TUILE * rapport, i0 + TAILLE_TUILE * rapport
                    a, b, c, d = max(i0, 0), min(i1, hauteur), max(j0, 0), min(j1, largeur)
                    if not (origine[a:b, c:d] == 0).any():
                        continue
                    tuile = carte.tuile(zoom, x, y)
                    if tuile is None:
                        continue
                    if rapport > 1:
                        tuile = tuile.repeat(rapport, axis=0).repeat(rapport, axis=1)
                    morceau = tuile[a - i0:b - i0, c - j0:d - j0]
                    vide = (origine[a:b, c:d] == 0) & (morceau[..., 3] > 127)
                    image[a:b, c:d][vide] = morceau[..., :3][vide]
                    origine[a:b, c:d][vide] = zoom
    return image, origine, Georef(z, x1 * TAILLE_TUILE, y1 * TAILLE_TUILE)


# --- Classement des couleurs ----------------------------------------------------------------------------------------
# Trois teintes d'eau (isobathes 5 et 10 de la carte) : EAU et au-delà, toutes des eaux.
INCONNU, TERRE, DECOUVRANT, EAU, EAU_PALE, EAU_BLANC = 0, 1, 2, 3, 4, 5
# Aplats de la carte, relevés par histogramme sur les mosaïques du Havre et de Calais (couleurs des aplats à ± 4 près) ;
# tout autre pixel (textes, traits, symboles, secteurs de feux) est « inconnu » et comblé d'après son voisinage.
PALETTE = (
    ((249, 238, 190), TERRE),        # terrain
    ((213, 202, 161), TERRE),        # zone bâtie
    ((197, 221, 189), DECOUVRANT),   # estran
    ((197, 221, 241), EAU),          # petits fonds
    ((241, 245, 253), EAU_PALE),     # fonds moyens
    ((254, 254, 254), EAU_BLANC),    # fonds profonds et bassins
)
TOLERANCE_PALETTE = 7                # écart maximal par canal à un aplat


def classer(image: np.ndarray, origine: np.ndarray | None = None) -> np.ndarray:
    """Classe de chaque pixel d'après sa couleur (INCONNU si aucun aplat ne convient ou si aucune carte ne le couvre)."""
    classes = np.zeros(image.shape[:2], dtype=np.uint8)
    for couleur, classe in PALETTE:
        proche = (np.abs(image.astype(np.int16) - np.array(couleur, dtype=np.int16)) <= TOLERANCE_PALETTE).all(axis=2)
        classes[proche] = classe
    if origine is not None:
        classes[origine == 0] = INCONNU
    return classes


def combler(classes: np.ndarray, permis: np.ndarray | None = None, iterations_max: int = 200) -> np.ndarray:
    """Pixels inconnus (textes, traits, symboles) : classe majoritaire de leurs voisins connus, de proche en proche.
    Un trait entre deux aplats est partagé à mi-largeur ; `permis` (faux : hors de la couverture) reste INCONNU."""
    sortie = classes.copy()
    hauteur, largeur = sortie.shape
    inconnus = np.nonzero(sortie.ravel() == INCONNU)[0] if permis is None else \
        np.nonzero((sortie == INCONNU).ravel() & permis.ravel())[0]
    voisins = np.array([-largeur - 1, -largeur, -largeur + 1, -1, 1, largeur - 1, largeur, largeur + 1])
    plat = sortie.ravel()
    for _ in range(iterations_max):
        if inconnus.size == 0:
            break
        lignes, colonnes = np.divmod(inconnus, largeur)
        interieur = (lignes > 0) & (lignes < hauteur - 1) & (colonnes > 0) & (colonnes < largeur - 1)
        ici = inconnus[interieur]
        if ici.size == 0:
            break
        valeurs = plat[ici[:, None] + voisins]
        comptes = np.stack([(valeurs == c).sum(axis=1) for c in (TERRE, DECOUVRANT, EAU, EAU_PALE, EAU_BLANC)], axis=1)
        trouve = comptes.max(axis=1) > 0
        if not trouve.any():
            break
        plat[ici[trouve]] = comptes[trouve].argmax(axis=1) + 1
        inconnus = ici[~trouve]
    return sortie


# --- Géométrie sur masque, sans dépendance ----------------------------------------------------------------------------
def etiqueter(masque: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Composantes en 4-connexité d'un masque : (étiquettes int32, aire de chaque étiquette ; 0 = fond). Union de
    segments ligne par ligne."""
    hauteur, largeur = masque.shape
    parents = [0]

    def racine(a: int) -> int:
        while parents[a] != a:
            parents[a] = parents[parents[a]]
            a = parents[a]
        return a

    debuts_lignes, fins_lignes, ids_lignes = [], [], []
    bord = np.zeros((hauteur, largeur + 2), dtype=np.int8)
    bord[:, 1:-1] = masque
    diff = np.diff(bord, axis=1)
    precedent_d, precedent_f, precedent_id = [], [], []
    for i in range(hauteur):
        debuts = np.nonzero(diff[i] == 1)[0].tolist()
        fins = np.nonzero(diff[i] == -1)[0].tolist()
        ids = []
        k = 0
        for d, f in zip(debuts, fins):
            courant = 0
            while k < len(precedent_d) and precedent_f[k] <= d:
                k += 1
            m = k
            while m < len(precedent_d) and precedent_d[m] < f:
                autre = racine(precedent_id[m])
                if courant == 0:
                    courant = autre
                elif autre != courant:
                    parents[max(autre, courant)] = min(autre, courant)
                    courant = min(autre, courant)
                m += 1
            if courant == 0:
                parents.append(len(parents))
                courant = len(parents) - 1
            ids.append(courant)
        debuts_lignes.append(debuts)
        fins_lignes.append(fins)
        ids_lignes.append(ids)
        precedent_d, precedent_f, precedent_id = debuts, fins, ids
    finales = np.zeros(len(parents), dtype=np.int32)
    suivant = 0
    for a in range(1, len(parents)):
        if racine(a) == a:
            suivant += 1
            finales[a] = suivant
    for a in range(1, len(parents)):
        finales[a] = finales[racine(a)]
    etiquettes = np.zeros((hauteur, largeur), dtype=np.int32)
    aires = np.zeros(suivant + 1, dtype=np.int64)
    for i in range(hauteur):
        for d, f, a in zip(debuts_lignes[i], fins_lignes[i], ids_lignes[i]):
            e = finales[a]
            etiquettes[i, d:f] = e
            aires[e] += f - d
    return etiquettes, aires


def _maximum_glissant(masque: np.ndarray, r: int, axe: int) -> np.ndarray:
    cumul = np.cumsum(np.concatenate([np.zeros_like(np.take(masque, [0], axis=axe), dtype=np.int32),
                                      masque.astype(np.int32)], axis=axe), axis=axe)
    n = masque.shape[axe]
    haut = np.minimum(np.arange(n) + r + 1, n)
    bas = np.maximum(np.arange(n) - r, 0)
    return (np.take(cumul, haut, axis=axe) - np.take(cumul, bas, axis=axe)) > 0


def dilater(masque: np.ndarray, r: int) -> np.ndarray:
    """Dilatation par un carré de demi-côté r (pixels)."""
    return masque if r <= 0 else _maximum_glissant(_maximum_glissant(masque, r, 0), r, 1)


def eroder(masque: np.ndarray, r: int) -> np.ndarray:
    return masque if r <= 0 else ~dilater(~masque, r)


def ouvrir(masque: np.ndarray, r: int) -> np.ndarray:
    """Ouverture morphologique : ne garde que ce qui contient un carré de côté 2r + 1."""
    return dilater(eroder(masque, r), r)


def masque_anneaux(anneaux_px: list[np.ndarray], forme: tuple[int, int]) -> np.ndarray:
    """Règle pair-impair sur des anneaux (k, 2) en (i, j) pixels, comme `pytheas.commun.zone.Terre.contient`."""
    from PIL import Image, ImageDraw
    masque = np.zeros(forme, dtype=bool)
    for anneau in anneaux_px:
        i0, j0 = anneau.min(axis=0)
        i1, j1 = anneau.max(axis=0)
        if i1 < 0 or j1 < 0 or i0 >= forme[0] or j0 >= forme[1]:
            continue
        a, b = max(int(i0) - 1, 0), min(int(i1) + 2, forme[0])
        c, d = max(int(j0) - 1, 0), min(int(j1) + 2, forme[1])
        toile = Image.new("1", (d - c, b - a), 0)
        ImageDraw.Draw(toile).polygon([(float(p[1]) - c, float(p[0]) - a) for p in anneau], fill=1)
        masque[a:b, c:d] ^= np.asarray(toile, dtype=bool)
    return masque


def masque_terres(terres: list[dict], georef: Georef, forme: tuple[int, int]) -> np.ndarray:
    """Terres du paquet (elements.json : points et trous en [lat, lon]) sur la grille de l'image : union des terres,
    chacune en pair-impair avec ses trous."""
    sortie = np.zeros(forme, dtype=bool)
    for terre in terres:
        anneaux = []
        for anneau in [terre["points"]] + list(terre.get("trous", [])):
            latlon = np.asarray(anneau, dtype=float)
            i, j = georef.vers_pixel(latlon[:, 0], latlon[:, 1])
            anneaux.append(np.column_stack((i, j)))
        sortie |= masque_anneaux(anneaux, forme)
    return sortie


def vectoriser(masque: np.ndarray) -> list[np.ndarray]:
    """Contours d'un masque le long des côtés de pixels : anneaux (k, 2) en (i, j) (coins de pixels, décalés de −0,5
    pour rester dans le repère des centres de `Georef`), fermés sans répéter le premier point ; 4-connexité du premier
    plan ; sommets alignés retirés."""
    bord = np.zeros((masque.shape[0] + 2, masque.shape[1] + 2), dtype=bool)
    bord[1:-1, 1:-1] = masque
    suivant: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def ajouter(depart_i, depart_j, arrivee_i, arrivee_j) -> None:
        for a, b, c, d in zip(depart_i.tolist(), depart_j.tolist(), arrivee_i.tolist(), arrivee_j.tolist()):
            suivant.setdefault((a, b), []).append((c, d))

    # Dans la grille à marge, le pixel (i, j) a pour coins (i, j) à (i + 1, j + 1) ; premier plan à droite du parcours.
    i, j = np.nonzero(bord[1:, :] & ~bord[:-1, :])
    ajouter(i + 1, j, i + 1, j + 1)
    i, j = np.nonzero(bord[:-1, :] & ~bord[1:, :])
    ajouter(i + 1, j + 1, i + 1, j)
    i, j = np.nonzero(bord[:, 1:] & ~bord[:, :-1])
    ajouter(i + 1, j + 1, i, j + 1)
    i, j = np.nonzero(bord[:, :-1] & ~bord[:, 1:])
    ajouter(i, j + 1, i + 1, j + 1)
    anneaux = []
    while suivant:
        depart = next(iter(suivant))
        points = [depart]
        courant = depart
        direction = None
        while True:
            options = suivant[courant]
            if len(options) == 1 or direction is None:
                prochain = options.pop(0)
            else:
                # Coin en damier : tourner vers le premier plan pour rester sur le même pixel (4-connexité).
                droite = (courant[0] + direction[1], courant[1] - direction[0])
                prochain = droite if droite in options else options[0]
                options.remove(prochain)
            if not options:
                del suivant[courant]
            direction = (prochain[0] - courant[0], prochain[1] - courant[1])
            courant = prochain
            if courant == depart:
                break
            points.append(courant)
        p = np.array(points, dtype=float)
        avant, apres = np.roll(p, 1, axis=0), np.roll(p, -1, axis=0)
        alignes = (((p[:, 0] == avant[:, 0]) & (p[:, 0] == apres[:, 0]))
                   | ((p[:, 1] == avant[:, 1]) & (p[:, 1] == apres[:, 1])))
        anneaux.append(p[~alignes] - 1.5)
    return anneaux


def simplifier_anneau(anneau: np.ndarray, tolerance: float) -> np.ndarray:
    """Douglas-Peucker sur un anneau fermé : coupé en deux à son point le plus éloigné du premier."""
    if len(anneau) < 5:
        return anneau
    loin = int(np.argmax(np.hypot(*(anneau - anneau[0]).T)))
    aller = douglas_peucker(anneau[:loin + 1], tolerance)
    retour = douglas_peucker(np.vstack((anneau[loin:], anneau[:1])), tolerance)
    return np.vstack((aller[:-1], retour[:-1]))


# --- Différences entre la carte et nos terres ---------------------------------------------------------------------
LARGEUR_MIN_PX = 3            # demi-côté (px au zoom de travail) : une différence plus étroite que 7 px est du bruit
AIRE_MIN_M2 = 150.0           # m² : différence plus petite ignorée (ESTIME : un quart de la surface d'un petit caboteur)
ZOOM_MIN_FIABLE = 14          # sous ce zoom d'origine (≈ 6 m/px), la carte ne corrige rien : l'existant reste
PART_INCONNUE_MAX = 0.5       # une ouverture faite pour plus de moitié de pixels comblés est suspecte (écartée, listée)
RECOUVREMENT_PX = 2           # une ouverture déborde sur notre eau, un ajout sur notre terre : aucun liseré au raccord
SOURCE_CITEE = "cartes SHOM en raster, collection figée d'ETDEL, fichiers du 11/11/2025"


@dataclass
class Extraction:
    """Résultat de `extraire` pour un port : masques au zoom de travail et différences retenues."""
    georef: Georef
    origine: np.ndarray
    classes: np.ndarray           # classes après comblement
    brutes: np.ndarray            # classes avant comblement
    nous: np.ndarray              # nos terres sur la même grille
    ouvertures: list[dict]
    ajouts: list[dict]
    ecartes: list[dict]
    masque_ouvertures: np.ndarray
    masque_ajouts: np.ndarray
    mesures: dict


def _filtrer_largeur(difference: np.ndarray, origine: np.ndarray, z: int) -> np.ndarray:
    """Ne garde d'une différence que ce qui est assez large au zoom d'origine, avec ses bords (`ouvrir`, puis
    reconstruction à un pas de dilatation)."""
    sortie = np.zeros_like(difference)
    for zoom in np.unique(origine[difference]).tolist():
        if zoom < ZOOM_MIN_FIABLE:
            continue
        r = max(LARGEUR_MIN_PX, 2 * 2 ** max(z - int(zoom), 0))
        ici = difference & (origine == zoom)
        sortie |= dilater(ouvrir(ici, r), r + 1) & ici
    return sortie


def _anneaux_wgs84(masque: np.ndarray, georef: Georef, tolerance_px: float = 1.0) -> list[dict]:
    """Polygones d'un masque : anneaux extérieurs et leurs trous, en [lat, lon] à 10⁻⁷ degré."""
    anneaux = [simplifier_anneau(a, tolerance_px) for a in vectoriser(masque)]
    anneaux = [a for a in anneaux if len(a) >= 3]
    anneaux.sort(key=lambda a: -abs(aire(a)))
    exterieurs: list[tuple[np.ndarray, list[np.ndarray]]] = []
    for anneau in anneaux:
        hote = next((e for e in exterieurs if dans_anneau(float(anneau[0, 0]), float(anneau[0, 1]), e[0])), None)
        if hote is None:
            exterieurs.append((anneau, []))
        else:
            hote[1].append(anneau)

    def wgs84(a: np.ndarray) -> list[list[float]]:
        lat, lon = georef.vers_wgs84(a[:, 0], a[:, 1])
        return [[round(float(u), 7), round(float(v), 7)] for u, v in zip(lat, lon)]

    return [{"points": wgs84(e), "trous": [wgs84(t) for t in trous]} for e, trous in exterieurs]


def extraire(cartes: list[CarteMbtiles], boite: Boite, z: int, terres: list[dict]) -> Extraction:
    """Masque de la carte dans la boîte d'un port et différences avec nos terres."""
    image, origine, georef = mosaique(cartes, boite, z)
    # Limité à la boîte demandée (la mosaïque couvre des tuiles entières).
    i_haut, j_gauche = georef.vers_pixel(boite.lat_max, boite.lon_min)
    i_bas, j_droite = georef.vers_pixel(boite.lat_min, boite.lon_max)
    a, b, c, d = max(int(i_haut), 0), int(i_bas) + 1, max(int(j_gauche), 0), int(j_droite) + 1
    image, origine = image[a:b, c:d], origine[a:b, c:d]
    georef = Georef(z, georef.x0 + c, georef.y0 + a)
    brutes = classer(image, origine)
    classes = combler(brutes, origine > 0)
    nous = masque_terres(terres, georef, classes.shape)
    pas = resolution_m(0.5 * (boite.lat_min + boite.lat_max), z)
    fiable = origine >= ZOOM_MIN_FIABLE
    carte_terre = classes == TERRE
    # Ouvertures : terre chez nous, eau sur la carte ; découvrant : voir plus bas.
    eau = _filtrer_largeur(nous & (classes >= EAU) & fiable, origine, z)
    verte = _filtrer_largeur(nous & (classes == DECOUVRANT) & fiable, origine, z)
    ajout = _filtrer_largeur(~nous & carte_terre & fiable, origine, z)
    ouvertures, ajouts, ecartes = [], [], []
    m_ouvert = np.zeros(classes.shape, dtype=bool)
    m_ajout = np.zeros(classes.shape, dtype=bool)
    limite = ~dilater(fiable, 1) | ~fiable

    def parcourir(masque: np.ndarray, sorte: str) -> None:
        etiquettes, aires = etiqueter(masque)
        for e in np.nonzero(aires)[0].tolist():
            aire_m2 = float(aires[e]) * pas * pas
            if aire_m2 < AIRE_MIN_M2:
                continue
            lignes = np.nonzero((etiquettes == e).any(axis=1))[0]
            colonnes = np.nonzero((etiquettes == e).any(axis=0))[0]
            i0, i1, j0, j1 = int(lignes[0]), int(lignes[-1]) + 1, int(colonnes[0]), int(colonnes[-1]) + 1
            ici = etiquettes[i0:i1, j0:j1] == e
            part = float((brutes[i0:i1, j0:j1][ici] == INCONNU).mean())
            bord = (i0 == 0 or j0 == 0 or i1 == classes.shape[0] or j1 == classes.shape[1]
                    or bool((limite[max(i0 - 2, 0):i1 + 2, max(j0 - 2, 0):j1 + 2]).any() and sorte == "decouvrant"))
            lat, lon = georef.vers_wgs84(0.5 * (i0 + i1), 0.5 * (j0 + j1))
            fiche = {"sorte": sorte, "aire_m2": round(aire_m2), "centre": [round(float(lat), 5), round(float(lon), 5)],
                     "part_comblee": round(part, 3), "boite_px": [i0, i1, j0, j1]}
            if sorte in ("eau", "decouvrant") and part > PART_INCONNUE_MAX:
                ecartes.append({**fiche, "raison": "faite de pixels comblés (traits, symboles)"})
            elif sorte == "decouvrant" and bord:
                ecartes.append({**fiche, "raison": "estran au bord de la partie fiable : existant gardé (pas de "
                                                   "coupure droite à la limite de la carte)"})
            elif sorte == "ajout":
                m_ajout[i0:i1, j0:j1] |= ici
                ajouts.append(fiche)
            else:
                m_ouvert[i0:i1, j0:j1] |= ici
                ouvertures.append(fiche)

    parcourir(eau, "eau")
    parcourir(verte, "decouvrant")
    parcourir(ajout, "ajout")
    apres = (nous | m_ajout) & ~m_ouvert
    couvert = origine > 0
    mesures = {
        "resolution_m": round(pas, 2),
        "zooms_pct": {int(k): round(float((origine == k).mean()) * 100, 1) for k in np.unique(origine).tolist()},
        "comble_pct": round(float((brutes == INCONNU)[couvert].mean()) * 100, 1),
        "accord_avant_pct": round(float((nous == carte_terre)[fiable].mean()) * 100, 2) if fiable.any() else None,
        "accord_apres_pct": round(float((apres == carte_terre)[fiable].mean()) * 100, 2) if fiable.any() else None,
        "ouvertures_m2": round(float(m_ouvert.sum()) * pas * pas),
        "ajouts_m2": round(float(m_ajout.sum()) * pas * pas),
        "ecart_restant_m2": round(float((apres != carte_terre)[fiable].sum()) * pas * pas),
    }
    return Extraction(georef, origine, classes, brutes, nous, ouvertures, ajouts, ecartes, m_ouvert, m_ajout, mesures)


def polygones_corrections(extraction: Extraction, passages: list[dict] | None = None) -> dict:
    """Polygones WGS84 des corrections, avec leur recouvrement : une ouverture déborde sur notre eau, un ajout sur notre
    terre, pour que le raccord ne laisse aucun liseré (la vérification se fait dans `corriger_terres`). `passages` :
    écluses et ponts relevés à l'image, ouverts à la largeur lue sur la carte de part et d'autre (écluses toutes ouvertes,
    décision d'ETDEL) ; un ajout ne les referme pas."""
    n = extraction.nous
    terre = (n | extraction.masque_ajouts) & ~extraction.masque_ouvertures
    anneaux_passages, m_passages, fiches = [], np.zeros(terre.shape, dtype=bool), []
    for passage in passages or []:
        if "ligne" in passage:         # axe relevé à l'image : [lat1, lon1, lat2, lon2], largeur en m
            l = passage["ligne"]
            i, j = extraction.georef.vers_pixel(np.array([l[0], l[2]]), np.array([l[1], l[3]]))
            demi = 0.5 * float(passage.get("largeur", 20.0)) / extraction.mesures["resolution_m"]
            u = np.array([i[1] - i[0], j[1] - j[0]], dtype=float)
            u /= max(float(np.hypot(*u)), 1e-9)
            v = np.array([-u[1], u[0]])
            a1, a2 = np.array([i[0], j[0]]), np.array([i[1], j[1]])
            anneau, largeur = np.array([a1 + demi * v, a2 + demi * v, a2 - demi * v, a1 - demi * v]), float(passage.get("largeur", 20.0))
        else:
            anneau, largeur = passage_ouvert(terre, extraction.georef, passage["lat"], passage["lon"],
                                             extraction.mesures["resolution_m"], passage.get("largeur"))
        if anneau is None:
            fiches.append({**passage, "etat": "déjà ouvert sur le masque"})
            continue
        lat, lon = extraction.georef.vers_wgs84(anneau[:, 0], anneau[:, 1])
        anneaux_passages.append({"points": [[round(float(a), 7), round(float(b), 7)] for a, b in zip(lat, lon)], "trous": []})
        m_passages |= masque_anneaux([anneau], terre.shape)
        fiches.append({**passage, "largeur_m": round(largeur), "etat": "ouvert"})
    ouverture = extraction.masque_ouvertures | (dilater(extraction.masque_ouvertures, RECOUVREMENT_PX) & ~n)
    ajout = (extraction.masque_ajouts | (dilater(extraction.masque_ajouts, RECOUVREMENT_PX) & n
                                         & ~extraction.masque_ouvertures)) & ~m_passages
    return {"ouvertures": _anneaux_wgs84(ouverture, extraction.georef),
            "ajouts": _anneaux_wgs84(ajout, extraction.georef),
            "passages": anneaux_passages, "fiches_passages": fiches}


def passage_ouvert(terre: np.ndarray, georef: Georef, lat: float, lon: float, pas_m: float,
                   largeur_m: float | None = None, rayon_m: float = 110.0) -> tuple[np.ndarray | None, float]:
    """Rectangle (i, j) qui relie les deux plans d'eau séparés au point (lat, lon) par une bande de terre (pont, porte
    dessinés en travers), à la largeur d'eau mesurée de part et d'autre, ou None si l'eau y est déjà d'un seul tenant."""
    i, j = (int(round(float(v))) for v in georef.vers_pixel(lat, lon))
    r = int(round(rayon_m / pas_m))
    a, b, c, d = max(i - r, 0), min(i + r + 1, terre.shape[0]), max(j - r, 0), min(j + r + 1, terre.shape[1])
    etiquettes, aires = etiqueter(~terre[a:b, c:d])
    grands = [e for e in np.argsort(-aires).tolist() if e > 0 and aires[e] * pas_m * pas_m >= 20.0]
    if len(grands) < 2:
        return None, 0.0
    centre = np.array([i - a, j - c], dtype=float)

    def plus_proche(e: int, de: np.ndarray) -> np.ndarray:
        pts = np.argwhere(etiquettes == e).astype(float)
        return pts[np.argmin(((pts - de) ** 2).sum(axis=1))]

    # Les deux plans d'eau les plus proches du point, et leurs bords les plus proches l'un de l'autre.
    grands.sort(key=lambda e: float(((plus_proche(e, centre) - centre) ** 2).sum()))
    e1, e2 = grands[0], grands[1]
    p1 = plus_proche(e1, centre)
    p2 = plus_proche(e2, p1)
    p1 = plus_proche(e1, p2)
    axe = p2 - p1
    longueur = float(np.hypot(*axe))
    if longueur == 0.0:
        return None, 0.0
    u = axe / longueur
    v = np.array([-u[1], u[0]])

    def largeur_en(point: np.ndarray, e: int) -> tuple[float, float]:
        """Étendue d'eau (px) de part et d'autre le long de v, à quelques pixels dans le plan d'eau."""
        haut = bas = 0.0
        for signe in (1.0, -1.0):
            t = 0.0
            while t < r:
                q = np.round(point + signe * t * v).astype(int)
                if not (0 <= q[0] < etiquettes.shape[0] and 0 <= q[1] < etiquettes.shape[1]) or etiquettes[q[0], q[1]] != e:
                    break
                t += 1.0
            if signe > 0:
                haut = t
            else:
                bas = t
        return haut, bas

    retrait = 6.0 / pas_m
    h1, b1 = largeur_en(p1 - retrait * u, e1)
    h2, b2 = largeur_en(p2 + retrait * u, e2)
    largeur_px = min(h1 + b1, h2 + b2)
    if largeur_m is not None:
        largeur_px = largeur_m / pas_m
    centre1 = (p1 - retrait * u) + 0.5 * (h1 - b1) * v
    centre2 = (p2 + retrait * u) + 0.5 * (h2 - b2) * v
    demi = 0.5 * max(largeur_px, 8.0 / pas_m)
    anneau = np.array([centre1 + demi * v, centre2 + demi * v, centre2 - demi * v, centre1 - demi * v]) + np.array([a, c])
    return anneau, 2.0 * demi * pas_m


# --- Corrections des terres (opération booléenne par le graphe planaire de la carte S-57) -----------------------------
def anneaux_simples(points: list) -> list[list]:
    """Anneau [lat, lon] découpé en anneaux simples, seuls admis pour le contour d'une terre (`bibliotheque.lire_zone`) :
    points consécutifs confondus retirés ; à un sommet touché ou à deux côtés qui se coupent (simplification, arrondi à
    10⁻⁷ degré), l'anneau est séparé en deux. Anneaux sans aire écartés."""
    from pytheas.commun.bibliotheque import _aire, _premier_croisement

    a_traiter, sortie = [list(points)], []
    while a_traiter:
        anneau = a_traiter.pop()
        propre = [q for k, q in enumerate(anneau) if q != anneau[k - 1]]
        if len(propre) < 3:
            continue
        sommets = np.array(propre, dtype=float)
        if abs(_aire(sommets)) <= 1e-11:          # moins de 0,1 m² environ
            continue
        croisement = _premier_croisement(sommets)
        if croisement is None:
            sortie.append(propre)
            continue
        i, j = sorted(int(c) for c in croisement)
        a_traiter += [propre[i + 1:j + 1], propre[j + 1:] + propre[:i + 1]]
    return sortie


def _plan_ij(plan, points) -> np.ndarray:
    latlon = np.asarray(points, dtype=float)
    n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
    return np.column_stack((e, n))


def corriger_terres(terres: list[dict], ouvertures: list[dict], ajouts: list[dict], plan,
                    nom_ajout: str = "Terre (carte)") -> list[dict]:
    """Terres du paquet après corrections : chaque terre touchée perd les ouvertures (règle pair-impair de
    `Terre.contient`, anneaux recomposés : aucun trou ne déborde d'un contour) ; chaque ajout devient une terre qui
    recouvre un peu sa voisine, comme les jetées d'OpenStreetMap. Terres non touchées rendues telles quelles."""
    from pytheas.outils.carte_s57 import Graphe, _dans_polygone, _faces, _point_interieur, _Segment

    anneaux_o = []
    for o in ouvertures:
        anneaux_o.append([_plan_ij(plan, o["points"])] + [_plan_ij(plan, t) for t in o.get("trous", [])])
    boites_o = [(a[0][:, 0].min(), a[0][:, 0].max(), a[0][:, 1].min(), a[0][:, 1].max()) for a in anneaux_o]

    def dans_ouverture(x: float, y: float) -> bool:
        for (x0, x1, y0, y1), anneaux in zip(boites_o, anneaux_o):
            if x0 <= x <= x1 and y0 <= y <= y1:
                if sum(bool(_dans_polygone(x, y, a)) for a in anneaux) % 2:
                    return True
        return False

    sortie = []
    for terre in terres:
        contour = _plan_ij(plan, terre["points"])
        boite = (contour[:, 0].min(), contour[:, 0].max(), contour[:, 1].min(), contour[:, 1].max())
        touchees = [k for k, b in enumerate(boites_o)
                    if b[0] <= boite[1] and boite[0] <= b[1] and b[2] <= boite[3] and boite[2] <= b[3]]
        if not touchees:
            sortie.append(terre)
            continue
        propres = [contour] + [_plan_ij(plan, t) for t in terre.get("trous", [])]
        segments = []
        for anneaux, etiquette in [(propres, ("terre",))] + [(anneaux_o[k], ("o", k)) for k in touchees]:
            for anneau in anneaux:
                for p, q in zip(anneau, np.roll(anneau, -1, axis=0)):
                    if (p[0], p[1]) != (q[0], q[1]):
                        segments.append(_Segment((float(p[0]), float(p[1])), (float(q[0]), float(q[1])), etiquette, 3))
        graphe = Graphe.planariser(segments)
        faces, exterieur = _faces(graphe)

        def est_terre(x: float, y: float) -> bool:
            return bool(sum(bool(_dans_polygone(x, y, a)) for a in propres) % 2) and not dans_ouverture(x, y)

        gauche: dict[tuple[int, int], bool] = {}
        for cycle in exterieur:
            for demi in cycle:
                gauche[demi] = False
        for face in faces:
            x, y, _ = _point_interieur(face.anneaux)
            etiquette = est_terre(x, y)
            for cycle in face.cycles:
                for demi in cycle:
                    gauche[demi] = etiquette
        final = Graphe()
        final.x, final.y = graphe.x, graphe.y
        for (a, b), etiquettes in graphe.aretes.items():
            if gauche.get((a, b), False) != gauche.get((b, a), False):
                final.aretes[(a, b)] = etiquettes
        final.elaguer()
        faces, _ = _faces(final)
        rang = 0
        for face in faces:
            if not gauche.get(face.cycles[0][0], False):
                continue
            rang += 1

            def wgs84(anneau: np.ndarray) -> list[list[float]]:
                lat, lon = plan.vers_wgs84(anneau[:, 1], anneau[:, 0])
                return [[round(float(u), 7), round(float(v), 7)] for u, v in zip(lat, lon)]

            nouvelle = {**terre, "points": wgs84(face.anneaux[0]), "trous": [wgs84(t) for t in face.anneaux[1:]]}
            if rang > 1:
                nouvelle["nom"] = f"{terre['nom']} ({rang})"
            sortie.append(nouvelle)
    for k, a in enumerate(ajouts):
        sortie.append({"nom": f"{nom_ajout} {k + 1}", "genre": "cote", "altitude": 3.0,   # ESTIME : quai courant
                       "points": a["points"], "trous": a.get("trous", [])})
    # Contours simples (les trous ne sont pas contrôlés à la lecture : gardés sur le plus grand morceau).
    finales = []
    for terre in sortie:
        morceaux = anneaux_simples(terre["points"])
        morceaux.sort(key=lambda m: -abs(aire(np.array(m, dtype=float))))
        for rang, morceau in enumerate(morceaux):
            if rang == 0 and len(morceau) == len(terre["points"]):
                finales.append(terre)
                continue
            finales.append({**terre, "points": morceau, "trous": terre.get("trous", []) if rang == 0 else [],
                            "nom": terre["nom"] if rang == 0 else f"{terre['nom']} (morceau {rang + 1})"})
    return finales



def passages_candidats(terre: np.ndarray, pas_m: float, ecart_max_m: float = 45.0, aire_min_m2: float = 1500.0) -> list[dict]:
    """Plans d'eau séparés par une bande de terre étroite (pont, porte, seuil dessinés en travers d'un bassin) : couples
    de composantes dont les bords sont à moins de `ecart_max_m`, et pixel où ils se touchent une fois dilatés. Ce ne sont
    que des candidats, à contrôler à l'image : deux bassins voisins ne communiquent pas forcément."""
    etiquettes, aires = etiqueter(~terre)
    aires_m2 = aires * pas_m * pas_m
    r = max(1, int(round(0.5 * ecart_max_m / pas_m)))
    sortie = []
    grands = [e for e in np.nonzero(aires_m2 >= aire_min_m2)[0].tolist() if e != 0]
    # Chaque grande composante dilatée dans sa boîte ; recouvrement avec les autres grandes composantes dilatées.
    dilatees = {}
    for e in grands:
        lignes = np.nonzero((etiquettes == e).any(axis=1))[0]
        colonnes = np.nonzero((etiquettes == e).any(axis=0))[0]
        a, b = max(int(lignes[0]) - 2 * r, 0), min(int(lignes[-1]) + 2 * r + 1, terre.shape[0])
        c, d = max(int(colonnes[0]) - 2 * r, 0), min(int(colonnes[-1]) + 2 * r + 1, terre.shape[1])
        dilatees[e] = (a, b, c, d, dilater(etiquettes[a:b, c:d] == e, r))
    for x, e in enumerate(grands):
        a, b, c, d, me = dilatees[e]
        for f in grands[x + 1:]:
            a2, b2, c2, d2, autre = dilatees[f]
            i0, i1, j0, j1 = max(a, a2), min(b, b2), max(c, c2), min(d, d2)
            if i0 >= i1 or j0 >= j1:
                continue
            commun = me[i0 - a:i1 - a, j0 - c:j1 - c] & autre[i0 - a2:i1 - a2, j0 - c2:j1 - c2]
            if commun.any():
                ii, jj = np.nonzero(commun)
                sortie.append({"entre": [e, f], "aires_m2": [round(float(aires_m2[e])), round(float(aires_m2[f]))],
                               "pixel": [int(ii.mean()) + i0, int(jj.mean()) + j0], "pixels": int(commun.sum())})
    return sortie


# --- Ports et commande ------------------------------------------------------------------------------------------------
# Boîtes (ESTIME, choix de conception : la surface des ports, rien de plus) et cartes par ordre de priorité. Antifer n'a
# que le zoom 14 dans les fichiers déposés.
CARTES_BAIE = ("04-LeHavre-Caen-SHOM.mbtiles", "03-LaHeve-StValery-SHOM.mbtiles")
CARTES_NORD = ("01-LeTreport-Belgique-SHOM.mbtiles",)
# Boîte, zoom de travail, cartes, point de mer pour le parcours de l'eau.
PORTS = {
    "le_havre": (Boite(49.44, 0.08, 49.505, 0.295), 16, CARTES_BAIE, (49.47, 0.06)),
    "honfleur": (Boite(49.41, 0.215, 49.435, 0.26), 16, CARTES_BAIE, (49.44, 0.22)),
    "trouville_deauville": (Boite(49.35, 0.055, 49.38, 0.10), 16, CARTES_BAIE, (49.38, 0.07)),
    "antifer": (Boite(49.635, 0.10, 49.70, 0.19), 14, CARTES_BAIE[::-1], (49.68, 0.09)),
    "calais": (Boite(50.945, 1.82, 50.992, 1.93), 16, CARTES_NORD, (50.985, 1.83)),
    "gravelines": (Boite(50.98, 2.085, 51.015, 2.135), 16, CARTES_NORD, (51.02, 2.10)),
    "dunkerque_ouest": (Boite(50.99, 2.13, 51.05, 2.30), 16, CARTES_NORD, (51.06, 2.20)),
    "dunkerque_est": (Boite(51.02, 2.30, 51.075, 2.42), 16, CARTES_NORD, (51.08, 2.34)),
    "canal_tancarville": (Boite(49.455, 0.295, 49.50, 0.475), 14, CARTES_BAIE[::-1], (49.44, 0.40)),
}
PORTS_PAR_ZONE = {
    "baie_de_seine": ("le_havre", "honfleur", "trouville_deauville", "antifer", "canal_tancarville"),
    "pas_de_calais": ("calais", "gravelines", "dunkerque_ouest", "dunkerque_est"),
    "calais": ("calais",),
}


def dossier_sortie(zone: str) -> Path:
    return RACINE / "donnees" / "shom_extraits" / zone


# Ports dont les terres viennent de la carte seule (décision d'ETDEL, 05/11/2026 : SHOM, LiDAR, Google Earth, OSM en dernier
# recours ; nos cartes sont la référence). Les autres gardent OSM corrigé par la carte, jusqu'à leur tour.
PORTS_CARTE_DIRECTE = ("calais",)
BORD_DIRECTE_PX = 2           # la boîte ouverte est plus petite que les terres de la carte : recouvrement au raccord, aucun liseré


RAYON_ANNEXE_PX = 3           # 3 px à 1,5 m : un morceau de terre détaché, plus étroit que 10 m, est un trait de la carte
AIRE_SIGNE_M2 = 5000.0        # ESTIME : terre ou découvrant isolés en eau, plus petits : les barres d'alignement F.W et F.G (mesure : 1 100 m²), pas un banc


def nettoyer_classes(extraction: Extraction, corrections: Path, journal=print) -> list[dict]:
    """Classes de la carte sans ses signes isolés (barres d'alignement, disques colorés) et avec les corrections de couture
    (`<port>_corrections.json`, écrit hors dépôt). Rend les signes retirés : position et aire, à contrôler sur la carte."""
    classes, georef = extraction.classes, extraction.georef
    pas = extraction.mesures["resolution_m"]
    if corrections.is_file():
        fiche = json.loads(corrections.read_text(encoding="utf-8"))
        for cle, valeur in (("terre", TERRE), ("decouvrant", DECOUVRANT)):
            anneaux = []
            for polygone in fiche.get(cle, []):
                for anneau in [polygone["points"], *polygone.get("trous", [])]:
                    a = np.asarray(anneau, dtype=float)
                    i, j = georef.vers_pixel(a[:, 0], a[:, 1])
                    anneaux.append(np.column_stack((i, j)))
            if anneaux:
                classes[masque_anneaux(anneaux, classes.shape)] = valeur
        journal(f"corrections de couture : {corrections.name}")
    etiquettes, aires = etiqueter((classes == TERRE) | (classes == DECOUVRANT))
    retires = []
    for e in np.nonzero((aires > 0) & (aires * pas * pas < AIRE_SIGNE_M2))[0].tolist():
        ici = etiquettes == e
        lignes, colonnes = np.nonzero(ici)
        i0, i1, j0, j1 = int(lignes.min()), int(lignes.max()) + 1, int(colonnes.min()), int(colonnes.max()) + 1
        if i0 == 0 or j0 == 0 or i1 == classes.shape[0] or j1 == classes.shape[1]:
            continue
        classes[ici] = EAU_PALE
        lat, lon = georef.vers_wgs84(float(lignes.mean()), float(colonnes.mean()))
        retires.append({"lat": round(float(lat), 5), "lon": round(float(lon), 5), "aire_m2": round(float(aires[e]) * pas * pas)})
    journal(f"signes isolés retirés de la carte : {len(retires)}, {sum(r['aire_m2'] for r in retires)} m²")
    return retires


def _sans_petits(masque: np.ndarray, aire_min_px: float) -> tuple[np.ndarray, int]:
    """Masque sans ses composantes de moins de `aire_min_px` pixels : (masque, pixels retirés)."""
    etiquettes, aires = etiqueter(masque)
    petits = (aires > 0) & (aires < aire_min_px)
    if not petits.any():
        return masque, 0
    retire = petits[etiquettes] & masque
    return masque & ~retire, int(retire.sum())


def terres_directes(extraction: Extraction, passages: list[dict]) -> dict:
    """Terres d'un port tirées de la carte seule : classe TERRE, sans les signes isolés ni les petits trous (moins de
    `AIRE_MIN_M2`), écluses et ponts ouverts. Rend aussi l'anneau de la boîte à vider des terres d'OSM."""
    pas = extraction.mesures["resolution_m"]
    aire_px = AIRE_MIN_M2 / (pas * pas)
    terre = extraction.classes == TERRE
    terre, miettes = _sans_petits(terre, aire_px)
    eau, trous = _sans_petits(~terre, aire_px)
    terre = ~eau
    # Hors de la grande terre, seul ce qui a de la largeur reste : les arcs de cercle des feux tombent, le bout d'une jetée que
    # le symbole d'un feu coupe reste.
    etiquettes, aires = etiqueter(terre)
    principale = int(np.argmax(aires))
    annexes = terre & (etiquettes != principale)
    gardees = dilater(ouvrir(annexes, RAYON_ANNEXE_PX), RAYON_ANNEXE_PX + 1) & annexes
    miettes += int((annexes & ~gardees).sum())
    terre = (etiquettes == principale) | gardees
    if passages:
        anneaux = []
        for passage in passages:
            a = np.asarray(passage["points"], dtype=float)
            i, j = extraction.georef.vers_pixel(a[:, 0], a[:, 1])
            anneaux.append(np.column_stack((i, j)))
        terre &= ~masque_anneaux(anneaux, terre.shape)
    hauteur, largeur = terre.shape
    b = float(BORD_DIRECTE_PX)
    coins = np.array([[b, b], [b, largeur - b], [hauteur - b, largeur - b], [hauteur - b, b]])
    lat, lon = extraction.georef.vers_wgs84(coins[:, 0], coins[:, 1])
    return {"terres": _anneaux_wgs84(terre, extraction.georef),
            "boite_ouverte": {"points": [[round(float(u), 7), round(float(v), 7)] for u, v in zip(lat, lon)], "trous": []},
            "miettes_m2": round(miettes * pas * pas), "trous_m2": round(trous * pas * pas)}


def traiter_port(zone: str, port: str, terres: list[dict], dossier_cartes: Path, sortie: Path, journal=print,
                 passages: list[dict] | None = None) -> dict:
    """Extrait un port : fichier de corrections (donnees/shom_extraits/<zone>/<port>.json), classes de la carte
    (<port>_classes.npz) et aperçu de comparaison."""
    boite, z, noms, _ = PORTS[port]
    cartes = [CarteMbtiles(dossier_cartes / nom) for nom in noms]
    extraction = extraire(cartes, boite, z, terres)
    for carte in cartes:
        carte.fermer()
    retires = []
    if port in PORTS_CARTE_DIRECTE:
        retires = nettoyer_classes(extraction, sortie / f"{port}_corrections.json", journal)
    polygones = polygones_corrections(extraction, passages)
    fiche = {"zone": zone, "port": port, "source": SOURCE_CITEE, "z": z, "signes_retires": retires,
             "boite": [boite.lat_min, boite.lon_min, boite.lat_max, boite.lon_max],
             "mesures": extraction.mesures, "fiches_ouvertures": extraction.ouvertures,
             "fiches_ajouts": extraction.ajouts, "ecartes": extraction.ecartes, **polygones}
    if port in PORTS_CARTE_DIRECTE:
        fiche["directe"] = terres_directes(extraction, polygones["passages"])
        journal(f"{zone}/{port} : terres prises de la carte seule, {len(fiche['directe']['terres'])} polygone(s), "
                f"{fiche['directe']['miettes_m2']} m² de miettes retirées, {fiche['directe']['trous_m2']} m² de trous bouchés")
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / f"{port}.json").write_text(json.dumps(fiche, ensure_ascii=False, separators=(",", ":")),
                                         encoding="utf-8", newline="\n")
    apercu(extraction).save(sortie / f"{port}_comparaison.png")
    g = extraction.georef
    np.savez_compressed(sortie / f"{port}_classes.npz", classes=extraction.classes, georef=np.array([g.z, g.x0, g.y0]))
    journal(f"{zone}/{port} : {extraction.mesures} ; {len(extraction.ouvertures)} ouverture(s), "
            f"{len(extraction.ajouts)} ajout(s), {len(extraction.ecartes)} écartée(s)")
    return fiche


def apercu(extraction: Extraction, reduction: int = 2):
    """Image de comparaison, hors dépôt : accord terre (chamois), accord eau (bleu pâle), estran (vert), ouverture
    retenue (rouge), ajout retenu (bleu), écart non retenu (orange ou mauve), carte de moins de zoom 14 (assombri)."""
    from PIL import Image
    classes, nous = extraction.classes, extraction.nous
    carte_terre = classes == TERRE
    v = np.full(classes.shape + (3,), 255, dtype=np.uint8)
    v[carte_terre & nous] = (235, 225, 190)
    v[~carte_terre & ~nous] = (220, 235, 250)
    v[(classes == DECOUVRANT) & ~nous] = (200, 225, 195)
    v[nous & ~carte_terre] = (250, 170, 60)
    v[~nous & carte_terre] = (190, 120, 220)
    v[extraction.masque_ouvertures] = (230, 30, 30)
    v[extraction.masque_ajouts] = (30, 60, 220)
    faible = extraction.origine < ZOOM_MIN_FIABLE
    v[faible] = v[faible] // 2 + 60
    return Image.fromarray(v).resize((v.shape[1] // reduction, v.shape[0] // reduction), Image.BOX)


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.raster_shom",
                                        description="Compare les terres d'une zone aux cartes raster déposées par ETDEL "
                                                    "et écrit les corrections par port (donnees/shom_extraits/).")
    analyseur.add_argument("--zone", required=True, choices=sorted(PORTS_PAR_ZONE))
    analyseur.add_argument("--port", default=None, help="un seul port (défaut : tous ceux de la zone)")
    analyseur.add_argument("--cartes", type=Path, default=RACINE / "modeles_tiers" / "Shom")
    analyseur.add_argument("--elements", type=Path, default=None, help="elements.json (défaut : paquet de la zone)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    elements = args.elements or dossier_paquet(chemin_zone(args.zone)) / "physique" / "elements.json"
    # Toujours par rapport aux terres d'OSM seules, gardées la première fois : le paquet porte déjà les corrections.
    origine = dossier_sortie(args.zone) / "terres_osm.json"
    if origine.is_file() and args.elements is None:
        elements = origine
    terres = json.loads(Path(elements).read_text(encoding="utf-8"))["terres"]
    releve_chemin = dossier_sortie(args.zone).parent / "ports.toml"
    releve = tomllib.loads(releve_chemin.read_text(encoding="utf-8")) if releve_chemin.is_file() else {}
    for port in ([args.port] if args.port else PORTS_PAR_ZONE[args.zone]):
        traiter_port(args.zone, port, terres, args.cartes, dossier_sortie(args.zone),
                     passages=releve.get(port, {}).get("passages", []))
    return 0


if __name__ == "__main__":
    sys.exit(main())
