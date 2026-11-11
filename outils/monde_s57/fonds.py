# ETDEL © 2026 — fonds d'une zone réelle : fonds dragués du maître, MNT maître terre-mer, contrôles, aperçus
"""Étape 4 de la recette d'une zone (docs/30_monde.md, § 7.8.1 ; § 7.6.4), d'après la fiche config/zones/<zone>.toml :

    python -m outils.monde_s57.fonds le_havre [--ecraser]

Écrit maitres/<zone>/mnt_maitre.tif (m au-dessus du niveau moyen, float32, pas et emprise rectangulaire de la fiche,
sans trou), pose au maître le premier jet des fonds dragués (DRGARE_A), fait les aperçus (build/apercus/<zone>/
fonds_*.png) puis les contrôles. Des fonds dragués déjà au maître sont gardés (ils se corrigent à la main dans QGIS) ;
--ecraser les refait depuis les fonds mesurés et la fiche. Le squelette (gel 1) n'est jamais touché.

Sources, chacune ramenée au niveau moyen par la fiche ([niveaux]) :
- relief à terre : LiDAR HD ([sources].relief), altitude IGN69 − nm_ign69 ; à défaut le Litto3D, puis le RGE ALTI
  ([sources].relief_large), mêmes altitudes, fondus sur FONDU_TERRE ;
- estran et petits fonds : Litto3D ([sources].fonds), altitude IGN69 − nm_ign69 ;
- large : MNT de façade ([sources].large), altitude au-dessus des PBMA + pbma_nm, fondu avec le Litto3D sur
  FONDU_MER ; il n'est pas employé dans les eaux abritées ([fonds].fermetures), où il interpole la terre ;
- ni l'un ni l'autre (« sans mesure ») : interpolé depuis les mailles connues du même milieu, terre ou eau
  (inverse de la distance, GDAL) ; l'aperçu fonds_origine.png montre d'où vient chaque maille.
Terre et eau : le maître dans le contour du patch, OSM au-dehors (squelette.terre_mer), où les sources restent
telles quelles.

Dans le contour, le maître fait foi :
- l'eau ne dépasse pas la PM du coefficient 95 et la terre sans cote n'est pas en dessous : le trait de côte y passe ;
- terre-pleins et digues à plat à leur cote (x3d_hauteur ; question ouverte 11) ;
- cale : plan incliné de sa tête (x3d_hauteur, bout du côté des terres) à son pied (« bas » de son INFORM) ;
- pied de quai : à moins de PIED d'un ouvrage droit (SLCONS_L hors enrochement et digue), le fond mesuré, mêlé au mur,
  est remplacé par le fond devant lui, prolongé jusqu'au mur ;
- fond dragué : à plat à sa cote, ZH − DRVAL1.

Fonds dragués, premier jet, en deux temps. Fosse : là où le fond mesuré du large (MNT de façade) dépasse
[fonds].seuil_drague sous le ZH ; DRVAL1 = profondeur que QUANTILE de ses mailles mesurées atteignent, à plus de
RETRAIT de son bord, arrondie au décimètre vers le haut-fond. Fond dragué : la part de la fosse mesurée au moins à
DRVAL1, contour lissé et simplifié, tenu à MARGE des terres et des ouvrages (leurs talus ne sont pas dragués : aucune
limite commune) ; ses flancs restent ceux du fond mesuré. Rien n'est tiré d'une carte.

Fonds dragués des eaux sans fond mesuré (intérieur des digues ; § 7.4.2, exception « fonds des ports »), un par plan
d'eau coté de la fiche ([[fonds.plans]]) : la cote est lue sur la carte SHOM et ramenée au ZH du monde, jamais le
tracé. Le plan est l'eau du maître coupée par les lignes de partage de la fiche ; le fond dragué en est la part que
n'atteint aucun talus descendant, à PENTE, des fonds mesurés du plan (dans les eaux abritées, un fond mesuré à la PM
ou isolé sur moins d'ILOT est écarté : bateau, ponton, mur), des plans voisins moins profonds et des plans sans
cote ; un fond mesuré plus profond que la cote y est mis à la cote. Il reste à MARGE des digues et des enrochements,
comme le fond dragué du large, sauf dans un plan à `estran` (ci-dessous), dont le talus tient lieu de marge. Limites
communes avec les quais et les terres là où aucun talus ne s'interpose, quittées à un sommet du maître seulement. Un
plan coté dont le fond dragué manque au maître (OBJNAM = nom du plan) le reçoit ; les autres sont gardés, avec leur
identifiant.

Dans le MNT, un plan coté est à sa cote partout où le fond est sans mesure, jusqu'au pied des quais, hors de ces
talus ; il l'est donc aussi au-delà d'un fond dragué rétréci à la main, sauf si la fiche donne au plan ses berges
(`berges`, à gauche puis à droite du profil `axe`) : les mailles que le fond dragué du maître ne couvre plus, de
celles que couvrait le premier jet, sont alors à la cote de la berge, que rejoint un talus à PENTE monté du bord du
fond dragué ; tant que le fond dragué est celui du premier jet, rien ne change. Les sondes isolées de la note
([[fonds.sondes]]) ne sont qu'un contrôle affiché. Hors des eaux abritées, un fond sans mesure reste interpolé.

Estran d'un plan coté (§ 7.4.2 : sous l'eau et sur l'estran la carte prime), quand la fiche lui donne `estran`, la
largeur de la bande découvrante mesurée sur la carte au pied de chaque ouvrage du maître (id_monde → mètres, de l'axe
d'un ouvrage en surface, du trait d'un ouvrage en ligne ; pour un feu, deux largeurs comptées de lui, par son travers
puis au-delà dans l'axe ; un ouvrage non cité prend celle de son voisin cité le plus proche). Le fond mesuré n'est
alors gardé que dans cette bande, au-dessus du ZH et sous un talus à VASE qui passe au ZH au bord de la bande et
descend à la cote du plan, à laquelle est tout le reste : aucun talus de fond mesuré n'y descend plus. La bande du
MNT s'arrête à RECUL mailles en deçà de la largeur lue : l'isobathe 0 de la cellule, que les dérivés tirent du côté
profond, passe ainsi à cette largeur. Contrôle : aucun ponton du maître au-dessus d'un fond plus haut que le ZH, hors
le bout qui tient à un ouvrage (passerelle). Un plan sans `estran` ne change pas.
"""

import argparse
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import matplotlib
import numpy as np
import pyogrio.raw
import rasterio
import rasterio.features
import rasterio.fill
import rasterio.merge
import rasterio.transform
import rasterio.warp
import rasterio.windows
import shapely
import shapely.geometry

from maree import evaluation
from outils.chemins import BUILD, CONFIG, MAITRES, RACINE, SOURCES
from outils.monde_s57 import gabarit, squelette
from outils.monde_s57.maitre_essai import ok
from pytheas.commun import geo

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402
from matplotlib.colors import BoundaryNorm, LightSource, ListedColormap   # noqa: E402

FONDU_TERRE = 10   # mailles : ESTIME, 50 m ; deux levés LiDAR en IGN69 ne diffèrent que de quelques centimètres
FONDU_MER = 10     # mailles : ESTIME, 50 m, une demi-maille du MNT de façade
PIED = 10.0        # m : ESTIME, deux mailles ; le Litto3D rééchantillonné mêle le mur au fond sur cette largeur
TALUS = (1, 2, 8, 9)   # CATSLC sans mur droit (catalogue S-57 : digue, épi, enrochement, perré) : fond mesuré gardé
MARGE = 25.0       # m : ESTIME, pied des talus de digue (3/2 sur 16 m de fond) ; un fond dragué en reste à l'écart
LISSAGE = 25.0     # m : ESTIME, un quart de maille du MNT de façade ; ouverture puis fermeture du contour dragué
TOLERANCE = 10.0   # m : ESTIME, un dixième de maille du MNT de façade ; simplification du contour dragué
AIRE_MIN = 40000.0   # m² : ESTIME, six mailles du MNT de façade ; fosse plus petite laissée au fond naturel
RETRAIT = 100.0    # m : une maille du MNT de façade ; la cote se mesure hors des flancs
QUANTILE = 0.95    # ESTIME : part des mailles mesurées au moins aussi profondes que la cote retenue (cote prudente)
RECUL = 2.5        # mailles : ESTIME, recul vers le profond de l'isobathe 0 de la cellule sur celle du MNT (derives.py,
#                    le moins profond des neuf mailles voisines, puis lissé), mesuré sur le port de plaisance du Havre :
#                    12,6 m en médiane à la maille de 5 m, de 11,1 à 14,2 m. L'estran du MNT s'arrête d'autant en deçà
#                    de la largeur lue sur la carte, pour que celui de la cellule s'arrête à cette largeur
VASE = 1 / 5       # ESTIME : talus au pied de l'estran d'un plan abrité, à la borne douce de PENTE (vases), faute de
#                    lecture ; à 1/3 son pied, donc le contour du fond dragué, tombe sur l'isobathe 0 de la cellule et
#                    la hache en éclats
PENTE = 1 / 3      # ESTIME : talus d'un fond dragué dans le sable et les graviers, entre le 3/2 d'un enrochement et le
#                    1/5 des vases ; le MNT de façade donne 130 m de passe à plus de 14,5 m, ce talus aussi
ILOT = 500.0       # m² : ESTIME, vingt mailles ; fond mesuré plus petit, isolé en eau abritée : bateau, ponton, mur
MIETTE = 2500.0    # m² : ESTIME, carré de 50 m, moins qu'un poste ; reste de fond dragué plus petit abandonné
ISOBATHES = (0, 2, 5, 10, 20)   # m sous le ZH : valeurs standard de l'UOC (§ 7.8.2)
ORIGINES = ("sans mesure : interpolé", "LiDAR HD", "Litto3D", "MNT de façade à 100 m", "RGE ALTI",
            "maître : cote d'ouvrage", "maître : fond dragué", "fiche : cote de la carte et talus")
SANS_MESURE, FACADE, OUVRAGE, DRAGUE, EN_TALUS = 0, 3, 5, 6, 7
GELEES = ("SLCONS_L", "SLCONS_A", "LNDARE_A", "COALNE_L", "plans_eau")   # squelette, gel 1 (§ 7.8.1, étape 3)


def lire(chemin: Path, table: str) -> list[dict]:
    """Objets d'une couche du maître ; un champ nul vaut None ou nan."""
    meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=table)
    return [dict(zip(meta["fields"], ligne), geometry=g) for *ligne, g in zip(*valeurs, shapely.from_wkb(wkb))]


def epaisseur(masque: np.ndarray, n: int) -> np.ndarray:
    """Distance au bord du masque en mailles (4 voisines), bornée à n ; 0 hors du masque. Le bord de la grille n'est
    pas un bord."""
    e, m = masque.astype("float32"), masque
    for _ in range(n - 1):
        b = np.pad(m, 1, mode="edge")
        m = m & b[:-2, 1:-1] & b[2:, 1:-1] & b[1:-1, :-2] & b[1:-1, 2:]
        e += m
    return e


def fondre(dessus: np.ndarray, dessous: np.ndarray, n: int) -> np.ndarray:
    """`dessus` là où il existe, fondu vers `dessous` sur les n mailles en deçà de son bord ; `dessous` ailleurs."""
    a, b = np.isfinite(dessus), np.isfinite(dessous)
    p = epaisseur(a, n) / n
    return np.where(a & b, p * np.nan_to_num(dessus) + (1.0 - p) * np.nan_to_num(dessous), np.where(a, dessus, dessous))


def combler(z: np.ndarray, milieu: np.ndarray) -> np.ndarray:
    """Trous du milieu (terre ou eau) interpolés depuis ses seules mailles connues."""
    connu = milieu & np.isfinite(z)
    rempli = rasterio.fill.fillnodata(np.where(connu, z, 0.0).astype("float32"), mask=connu,
                                      max_search_distance=float(max(z.shape)), smoothing_iterations=0)
    return np.where(milieu & ~connu, rempli, z)


def prolonger(z: np.ndarray, trous: np.ndarray, milieu: np.ndarray) -> np.ndarray:
    """Trous du milieu remplis de proche en proche : chaque tour, un trou prend la moyenne de ses voisines connues du
    milieu. Un trou sans voisine connue (darse plus étroite que deux bandes) garde sa valeur."""
    connu = np.where(milieu & ~trous, z, np.nan)
    while True:
        b = np.pad(connu, 1, constant_values=np.nan)
        voisines = np.stack([b[:-2, 1:-1], b[2:, 1:-1], b[1:-1, :-2], b[1:-1, 2:]])
        nombre = np.isfinite(voisines).sum(0)
        gagne = trous & np.isnan(connu) & (nombre > 0)
        if not gagne.any():
            return np.where(np.isfinite(connu), connu, z)
        connu[gagne] = np.nansum(voisines, 0)[gagne] / nombre[gagne]


def cones(z: np.ndarray, libre: np.ndarray, chute: float) -> np.ndarray:
    """Chaque maille libre monte à la plus haute des pentes qui descendent de ses huit voisines (`chute` par maille,
    × √2 en diagonale) ; les autres ne changent pas ; −inf : maille sans effet. Un talus montant s'obtient en
    changeant le signe de z."""
    forme = z.shape
    while True:
        b, haut = np.pad(z, 1, constant_values=-np.inf), z
        for i, j in ((0, 1), (2, 1), (1, 0), (1, 2), (0, 0), (0, 2), (2, 0), (2, 2)):
            haut = np.maximum(haut, b[i:i + forme[0], j:j + forme[1]] - chute * np.hypot(i - 1, j - 1))
        haut = np.where(libre, haut, z)
        if np.array_equal(haut, z):
            return z
        z = haut


class Grille:
    """Mailles du MNT maître : emprise rectangulaire et pas de la fiche, ligne 0 au Nord, valeur au centre."""

    def __init__(self, fiche: dict):
        e, self.pas = fiche["emprise"], fiche["mnt"]["pas_m"]
        self.boite = (e["x_min"], e["y_min"], e["x_max"], e["y_max"])
        self.forme = (round((e["y_max"] - e["y_min"]) / self.pas), round((e["x_max"] - e["x_min"]) / self.pas))
        self.transformation = rasterio.transform.from_origin(e["x_min"], e["y_max"], self.pas, self.pas)
        self.X, self.Y = np.meshgrid(np.arange(e["x_min"] + self.pas / 2, e["x_max"], self.pas),
                                     np.arange(e["y_max"] - self.pas / 2, e["y_min"], -self.pas))

    def trame(self, formes) -> np.ndarray:
        """Mailles dont le centre est dans l'une des formes."""
        formes = [f for f in formes if not f.is_empty]
        if not formes:
            return np.zeros(self.forme, bool)
        return rasterio.features.rasterize(formes, self.forme, transform=self.transformation).astype(bool)

    def projeter(self, source: np.ndarray, transformation, scr: str) -> np.ndarray:
        """Grille source (nan sans donnée) rééchantillonnée sur les mailles, en bilinéaire."""
        sortie = np.full(self.forme, np.nan, "float32")
        rasterio.warp.reproject(source, sortie, src_transform=transformation, src_crs=scr, src_nodata=np.nan,
                                dst_transform=self.transformation, dst_crs=gabarit.scr(), dst_nodata=np.nan,
                                resampling=rasterio.warp.Resampling.bilinear)
        return sortie

    def polygones(self, masque: np.ndarray) -> list:
        """Régions connexes (4 voisines) d'un masque, en surfaces au bord des mailles."""
        return [shapely.geometry.shape(g) for g, _ in rasterio.features.shapes(
            masque.astype("uint8"), mask=masque, transform=self.transformation)]


def sources(fiche: dict, grille: Grille) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """LiDAR HD, Litto3D, MNT de façade et RGE ALTI sur les mailles, en m au-dessus du niveau moyen (nan sans donnée)."""
    niveaux, marge = fiche["niveaux"], 200.0
    lidar, rge = (squelette.mosaique(SOURCES / fiche["sources"][cle], "mnt", grille.boite, grille.pas)[0]
                  for cle in ("relief", "relief_large"))

    # Litto3D : dalles de 1 km nommées par leur coin Nord-Ouest en km Lambert-93 ; celles qui touchent l'emprise.
    ouest, sud, est, nord = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:2154", *grille.boite)
    dalles = [f for f in (SOURCES / fiche["sources"]["fonds"]).glob("extrait/*/*/MNT5m/*.asc")
              for x, y in [map(int, re.search(r"FRA_(\d{4})_(\d{4})_MNT5", f.name).groups())]
              if ouest - 1000 - marge < x * 1000 < est + marge and sud - marge < y * 1000 < nord + 1000 + marge]
    mosaique, transformation = rasterio.merge.merge(dalles, nodata=-99999.0)
    litto = grille.projeter(np.where(mosaique[0] < -9999.0, np.nan, mosaique[0]), transformation, "EPSG:2154")

    # MNT de façade : une seule grille ASCII en degrés WGS84, lue sur la fenêtre de l'emprise.
    dossier = SOURCES / fiche["sources"]["large"]
    lat, lon = geo.monde_vers_geo(np.array(grille.boite)[[0, 0, 2, 2]], np.array(grille.boite)[[1, 3, 1, 3]])
    with rasterio.open(dossier / tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["grille"]) as f:
        fenetre = rasterio.windows.from_bounds(lon.min() - 0.005, lat.min() - 0.005, lon.max() + 0.005,
                                               lat.max() + 0.005, f.transform).round_offsets().round_lengths()
        facade, transformation = f.read(1, window=fenetre).astype("float32"), f.window_transform(fenetre)
    facade = grille.projeter(np.where(facade < -9999.0, np.nan, facade), transformation, "EPSG:4326")
    # RGE ALTI : au bord de ses dalles le sans-donnée est mêlé aux altitudes (jusqu'à −900 m) ; sa lisière est retirée.
    rge = np.where(epaisseur(rge > -20.0, 2) == 2, rge, np.nan)
    return (lidar - niveaux["nm_ign69"], litto - niveaux["nm_ign69"], facade + niveaux["pbma_nm"],
            rge - niveaux["nm_ign69"])


class Milieux:
    """Terre et eau sur les mailles, et ce que le maître impose dans le contour du patch."""

    def __init__(self, fiche: dict, grille: Grille, chemin: Path):
        self.emprise = shapely.Polygon(fiche["emprise"]["contour"])
        self.terres, ouvrages = lire(chemin, "LNDARE_A"), lire(chemin, "SLCONS_A")
        self.cales = [o for o in ouvrages if o["CATSLC"] in squelette.PENTES]
        lignes = lire(chemin, "SLCONS_L")
        self.quais = [o for o in lignes if o["CATSLC"] not in TALUS]   # CATSLC nul : mur droit
        self.enroches = shapely.union_all([o["geometry"] for o in [*ouvrages, *lignes] if o["CATSLC"] in TALUS])
        self.ouvrages, self.feux = [*ouvrages, *lignes], lire(chemin, "LIGHTS_P")   # estran d'un plan coté
        self.terre_maitre = shapely.union_all([o["geometry"] for o in self.terres])
        boite = shapely.box(*grille.boite)
        voies, eaux, _, _ = squelette.lire_osm(SOURCES / fiche["sources"]["osm"])
        terres_osm, digues_osm, _, _ = squelette.terre_mer(voies, eaux, boite)
        dehors = shapely.union_all([*terres_osm, *(g for _, g in digues_osm)]).difference(self.emprise)
        self.dedans = grille.trame([self.emprise])
        self.terre = grille.trame([self.terre_maitre, dehors])
        self.cale = grille.trame([o["geometry"] for o in self.cales])
        self.eau = self.dedans & ~self.terre & ~self.cale   # eau du patch
        # Eaux abritées : l'eau du patch coupée par les fermetures de la fiche, moins sa plus grande part, le large.
        solide = shapely.union_all([self.terre_maitre, *(o["geometry"] for o in self.cales)])
        self.eau_maitre = self.emprise.difference(solide)
        parts = sorted(shapely.get_parts(self.eau_maitre.difference(
            shapely.MultiLineString(fiche["fonds"]["fermetures"]).buffer(0.5))), key=shapely.area)
        self.large_maitre = parts[-1].difference(solide.buffer(MARGE))
        self.abri = grille.trame(parts[:-1])
        self.pied = self.eau & grille.trame([o["geometry"].buffer(PIED) for o in self.quais])


def composer(fiche: dict, grille: Grille, milieux: Milieux) -> tuple[np.ndarray, np.ndarray]:
    """MNT sans les fonds dragués et origine de chaque maille (rang dans ORIGINES)."""
    pm95 = fiche["niveaux"]["pm95"]
    lidar, litto, facade, rge = sources(fiche, grille)
    m = milieux
    # Large : la plus grande étendue d'eau d'un seul tenant où le MNT de façade donne un fond (sous la PM, hors abri).
    large = ~m.terre & ~m.abri & (facade < pm95)
    large = grille.trame([max(grille.polygones(large), key=shapely.area)])
    fonds = np.where(m.pied, np.nan, litto)
    vrai = grille.trame([g for g in grille.polygones(m.abri & (fonds < pm95)) if g.area >= ILOT])
    fonds = np.where(m.abri & ~vrai, np.nan, fonds)   # eaux abritées : ni bateau, ni ponton, ni mur
    z = np.where(m.terre, fondre(lidar, fondre(litto, rge, FONDU_TERRE), FONDU_TERRE),
                 fondre(fonds, np.where(large, facade, np.nan), FONDU_MER))
    origine = np.where(m.terre, np.where(np.isfinite(lidar), 1, np.where(np.isfinite(litto), 2, 4)),
                       np.where(np.isfinite(fonds), 2, FACADE))
    origine = np.where(np.isfinite(z), origine, SANS_MESURE).astype("uint8")
    z = combler(combler(z, m.terre), ~m.terre)
    z = prolonger(z, m.pied, m.eau)
    ok(np.isfinite(z).all(), "sources : toute maille a une valeur, mesurée ou interpolée")

    z = np.where(m.eau, np.minimum(z, pm95), z)
    cote = np.full(grille.forme, np.nan)
    for o in m.terres:
        if np.isfinite(o["x3d_hauteur"]):
            cote[grille.trame([o["geometry"]])] = o["x3d_hauteur"]
    z = np.where(m.dedans & m.terre, np.where(np.isfinite(cote), cote, np.maximum(z, pm95)), z)
    for o in m.cales:
        tete, pied, bas = pente(o, m.terre_maitre)
        dans = grille.trame([o["geometry"]])
        t = ((grille.X[dans] - tete[0]) * (pied - tete)[0] + (grille.Y[dans] - tete[1]) * (pied - tete)[1]) / (
            (pied - tete) ** 2).sum()
        z[dans] = o["x3d_hauteur"] + np.clip(t, 0.0, 1.0) * (bas - o["x3d_hauteur"])
    origine[(m.dedans & m.terre & np.isfinite(cote)) | m.cale] = OUVRAGE
    return z.astype("float32"), origine


def pente(cale: dict, terre) -> tuple[np.ndarray, np.ndarray, float]:
    """Tête et pied d'une cale (milieux des petits côtés de son rectangle englobant, la tête du côté des terres) et
    cote de son pied, lue dans son INFORM (« bas −0.25 m », niveau moyen)."""
    coins = shapely.get_coordinates(cale["geometry"].minimum_rotated_rectangle)[:4]
    bouts = (coins + np.roll(coins, -1, axis=0)) / 2
    bouts = bouts[::2] if np.hypot(*(coins[1] - coins[0])) < np.hypot(*(coins[2] - coins[1])) else bouts[1::2]
    tete, pied = sorted(bouts, key=lambda p: shapely.distance(shapely.Point(p), terre))
    bas = re.search(r"bas ([+\-−]?\d+[.,]\d+) m", cale["INFORM"] or "")
    if not bas:
        raise ValueError(f"{cale['id_monde']} : cote du pied absente de INFORM (« bas −0.25 m »)")
    return tete, pied, float(bas.group(1).replace("−", "-").replace(",", "."))


def draguer(fiche: dict, grille: Grille, milieux: Milieux, z: np.ndarray, origine: np.ndarray) -> list[dict]:
    """Premier jet des fonds dragués, d'après les fonds mesurés du large (voir l'en-tête)."""
    zh, seuil = fiche["niveaux"]["zh"], fiche["fonds"]["seuil_drague"]
    mesure = milieux.eau & (origine == FACADE)

    def contours(masque: np.ndarray) -> list:
        """Régions du masque de plus d'AIRE_MIN, lissées, simplifiées, à l'écart des ouvrages, sans petit îlot."""
        lisse = shapely.union_all(grille.polygones(masque)).buffer(-LISSAGE).buffer(2 * LISSAGE).buffer(-LISSAGE)
        lisse = shapely.set_precision(lisse.simplify(TOLERANCE).intersection(milieux.large_maitre), squelette.PRECISION)
        formes = [shapely.Polygon(g.exterior, [t for t in g.interiors if shapely.Polygon(t).area >= AIRE_MIN])
                  for g in squelette.morceaux(lisse, 2)]
        return sorted((g for g in formes if g.area >= AIRE_MIN), key=lambda g: g.bounds)

    objets = []
    for fosse in contours(mesure & (zh - z >= seuil)):
        coeur = fosse.buffer(-RETRAIT)
        fond = z[mesure & grille.trame([coeur if not coeur.is_empty else fosse])]
        drval1 = np.floor((zh - np.quantile(fond, QUANTILE)) * 10.0 + 1e-6) / 10.0
        for forme in contours(mesure & (zh - z >= drval1) & grille.trame([fosse])):
            objets.append({
                "geometry": forme, "DRVAL1": drval1, "OBJNAM": None,
                "INFORM": f"Fosse mesurée à plus de {seuil:g} m sous le ZH ; cote atteinte par {QUANTILE:.0%} de ses "
                          f"{len(fond)} mailles à plus de {RETRAIT:g} m du bord (médiane {zh - np.median(fond):.1f} m, "
                          f"de {zh - fond.max():.1f} à {zh - fond.min():.1f} m) ; contour : fond mesuré à cette cote "
                          "au moins",
                "SORIND": f"SHOM MNT de façade HOMONIM ({Path(fiche['sources']['large']).name}) ; "
                          "contour et cote outils/monde_s57/fonds.py",
                "SORDAT": "2015", "ecart": False})
    return objets


def plans(fiche: dict, milieux: Milieux, dragues: list[dict]) -> list[dict]:
    """Plans d'eau de la fiche ([[fonds.plans]]) : l'eau du maître, hors des fonds dragués tirés des mesures (sans
    OBJNAM), coupée par les lignes de partage ; chaque plan est la part qui contient son point."""
    eau = milieux.eau_maitre.difference(shapely.union_all([o["geometry"] for o in dragues if not o["OBJNAM"]]))
    lignes = shapely.snap(shapely.MultiLineString(fiche["fonds"]["partages"]), shapely.extract_unique_points(eau),
                          2 * squelette.PRECISION)   # bouts des lignes : sommets du maître, au bit près
    parts = [p for p in shapely.get_parts(shapely.polygonize([shapely.union_all([eau.boundary, lignes])]))
             if eau.contains(p.representative_point())]
    resultat = []
    for plan in fiche["fonds"]["plans"]:
        (forme,) = [p for p in parts if p.contains(shapely.Point(plan["point"]))]
        resultat.append({**plan, "geometry": forme})
    return resultat


def talus_estran(grille: Grille, milieux: Milieux, p: dict, zh: float) -> np.ndarray:
    """Talus qui borne l'estran d'un plan (`estran` de la fiche : largeurs lues sur la carte), en chaque maille du
    plan (−inf ailleurs) : la plus haute des pentes à VASE qui passent au ZH à RECUL en deçà de la largeur de chaque
    ouvrage qui borde le plan. La largeur se compte du trait d'un ouvrage en ligne et de l'axe d'un ouvrage en surface
    (sa demi-largeur, aire sur périmètre, s'ajoute à la distance à son bord) ; un ouvrage non cité prend, de son bord,
    celle de l'ouvrage cité le plus proche de lui, la plus étroite s'il en touche plusieurs. Un feu cité porte deux
    largeurs, par son travers et dans l'axe : au-delà de lui (du bout le plus lointain de l'ouvrage cité le plus proche
    vers le feu), la distance se compte du feu et la largeur passe de l'une à l'autre avec l'angle.
    `p["bords"]` : largeur retenue pour chaque ouvrage, de son bord."""
    cites = {i: next(o["geometry"] for o in [*milieux.ouvrages, *milieux.feux] if o["id_monde"] == i)
             for i in p["estran"]}
    bords = {i: p["estran"][i] - g.area / g.length for i, g in cites.items() if g.geom_type != "Point"}
    porteurs = {i: min(bords, key=lambda j: cites[j].distance(g)) for i, g in cites.items() if i not in bords}
    x, y = grille.X[p["dans"]], grille.Y[p["dans"]]
    points, hauts, p["bords"] = shapely.points(x, y), [], {}
    for o in milieux.ouvrages:
        g = o["geometry"]
        if g.distance(p["geometry"]) > 2 * squelette.PRECISION:   # ne borde pas le plan
            continue
        cite = min(bords, key=lambda j: (j != o["id_monde"], round(cites[j].distance(g), 2), bords[j]))
        largeur, d = np.full(x.shape, bords[cite]), shapely.distance(points, g)
        for feu in (i for i, j in porteurs.items() if j == o["id_monde"]):
            f, (travers, bout) = shapely.get_coordinates(cites[feu])[0], p["estran"][feu]
            axe = f - max(shapely.get_coordinates(g), key=lambda s: np.hypot(*(s - f)))
            s, r = ((x - f[0]) * axe[0] + (y - f[1]) * axe[1]) / np.hypot(*axe), np.hypot(x - f[0], y - f[1])
            largeur = np.where(s > 0.0, travers + (bout - travers) * (s / np.maximum(r, 1e-9)) ** 2, largeur)
            d = np.where(s > 0.0, r, d)
        hauts.append(zh + VASE * (largeur - RECUL * grille.pas - d))
        p["bords"][o["id_monde"]] = bords[cite]
    talus = np.full(grille.forme, -np.inf)
    talus[p["dans"]] = np.max(hauts, axis=0)
    return talus


def bassiner(fiche: dict, grille: Grille, milieux: Milieux, z: np.ndarray, origine: np.ndarray,
             cotes: list[dict], dragues: list[dict] = ()) -> np.ndarray:
    """Fond des plans cotés : à la cote de la carte (DRVAL1, ajouté à chaque plan) là où le fond est sans mesure ou
    mesuré plus profond (mailles `refaites`), relevé par les talus qui descendent des autres mailles en eau. Avec
    les fonds dragués du maître (`dragues`), un plan à berges est à la cote de sa berge hors du sien. Un plan à
    `estran` ne garde son fond mesuré que dans la bande découvrante de la carte (talus_estran), au-dessus du ZH et
    sous ce talus ; une maille de la bande sans un tel fond prend celui de ses voisines, le talus à défaut."""
    zh, zh_carte = fiche["niveaux"]["zh"], fiche["niveaux"]["zh_carte"]
    haut, libre = np.where(milieux.eau, z, -np.inf).astype(float), np.zeros(grille.forme, bool)
    for p in cotes:
        p["DRVAL1"] = np.floor((zh - zh_carte + p["carte"]) * 10.0 + 1e-6) / 10.0
        p["dans"] = milieux.eau & grille.trame([p["geometry"]])
        if "estran" in p:   # la carte prime (§ 7.4.2) : hors de la bande, talus puis cote du plan
            # shortcut: aucun talus n'y descend d'un plan voisin moins profond (aucun au Havre) ; rendre `libre` les
            # mailles hors de la bande le jour où un tel voisin existe, sauf le long d'un ouvrage en ligne (épi).
            talus = talus_estran(grille, milieux, p, zh)
            bande = talus >= zh
            garde = bande & (origine != SANS_MESURE) & (z > zh)
            haut[p["dans"]] = np.where(bande, np.minimum(prolonger(np.where(garde, z, np.inf), bande & ~garde, bande),
                                                         talus), np.maximum(talus, zh - p["DRVAL1"]))[p["dans"]]
            p["refaites"] = p["dans"] & ~(garde & (z <= talus))
            continue
        p["refaites"] = p["dans"] & ((origine == SANS_MESURE) | (z < zh - p["DRVAL1"]))
        haut[p["refaites"]] = zh - p["DRVAL1"]
        libre |= p["dans"] & (origine == SANS_MESURE)
    talus = cones(haut, libre, PENTE * grille.pas)
    for p in cotes:
        fond = [o["geometry"] for o in dragues if o["OBJNAM"] == p["nom"]]
        if "berges" not in p or not fond:
            continue
        # Berge : ce que le maître a retiré du premier jet, et la bande laissée derrière, jusqu'à 2 MARGE (ESTIME : pied
        # des ouvrages et de leurs talus), que la berge comble.
        (premier,) = bassins(fiche, grille, milieux, talus, [p])
        retire, fond = premier["geometry"].difference(shapely.union_all(fond)), grille.trame(fond)
        berge = p["refaites"] & grille.trame([retire.buffer(2 * MARGE)]) & ~fond
        gauche = grille.trame([shapely.LineString(fiche["profils"][p["axe"]]).buffer(
            float(np.hypot(*grille.forme)) * grille.pas, single_sided=True)])
        bas = np.where(fond, zh - p["DRVAL1"], np.where(
            berge, zh_carte - np.where(gauche, *p["berges"]), np.inf))   # −inf une fois retourné : sans effet
        haut[berge] = -cones(-bas, berge, PENTE * grille.pas)[berge]   # talus montant du bord du fond dragué
    return cones(haut, libre, PENTE * grille.pas)   # talus descendant des fonds mesurés, des berges, des plans voisins


def bassins(fiche: dict, grille: Grille, milieux: Milieux, haut: np.ndarray, cotes: list[dict]) -> list[dict]:
    """Fonds dragués des plans cotés : la part de chaque plan restée à sa cote (voir l'en-tête)."""
    zh, zh_carte = fiche["niveaux"]["zh"], fiche["niveaux"]["zh_carte"]
    objets = []
    for p in cotes:
        talus = shapely.union_all(grille.polygones(p["dans"] & (haut > zh - p["DRVAL1"] + 1e-3)))
        talus = talus.buffer(grille.pas).simplify(grille.pas / 2)
        if "estran" not in p:   # faute de largeur d'estran lue sur la carte : à MARGE des digues et des enrochements
            talus = talus.union(milieux.enroches.buffer(MARGE))
        reste = shapely.set_precision(p["geometry"].difference(talus), squelette.PRECISION)
        forme, *autres = sorted(squelette.morceaux(reste, 2), key=shapely.area, reverse=True)
        if any(g.area >= MIETTE for g in autres):
            raise ValueError(f"{p['nom']} : fond dragué en plusieurs parts de plus de {MIETTE:g} m², plan à recouper")
        sommets = {tuple(s) for s in np.round(shapely.get_coordinates(p["geometry"]), 2)}

        def anneau(ligne) -> np.ndarray:
            """Sans les sommets nés sur le bord du plan, au milieu d'un côté : le fond dragué ne quitte une limite
            commune (quai, terre, ligne de partage) qu'à un sommet du maître."""
            c = shapely.get_coordinates(ligne)
            ne = shapely.distance(shapely.points(c), p["geometry"].boundary) < 2 * squelette.PRECISION
            return c[~ne | np.array([tuple(s) in sommets for s in np.round(c, 2)])]

        forme, *autres = sorted(squelette.morceaux(shapely.make_valid(shapely.Polygon(   # un côté recroisé : boucle ôtée
            anneau(forme.exterior), [anneau(t) for t in forme.interiors if shapely.Polygon(t).area >= ILOT])), 2),
            key=shapely.area, reverse=True)
        if any(g.area >= MIETTE for g in autres) or not p["geometry"].buffer(squelette.PRECISION).covers(forme):
            raise ValueError(f"{p['nom']} : fond dragué à reprendre une fois ramené aux sommets du maître")
        objets.append({
            "geometry": forme,
            "DRVAL1": p["DRVAL1"], "OBJNAM": p["nom"],
            "INFORM": f"Carte : {p['mention']}, sous le ZH réel ({zh_carte:+.2f} m NM) ; ZH du monde {zh:+.2f} m NM : "
                      f"{zh - zh_carte + p['carte']:.2f} m, arrondi au décimètre vers le haut-fond",
            "SORIND": "SHOM, carte marine (RasterMarine), valeur seule : docs/recherches/le_havre_fonds_carte_shom.md ; "
                      "limites outils/monde_s57/fonds.py",
            "SORDAT": "202608", "ecart": True,
            "ecart_motif": "cote lue sur la carte SHOM ; limite estimée : squelette, " + (
                "pied du talus de l'estran (largeurs lues sur la carte, ouvrage par ouvrage)" if "estran" in p else
                "pied des talus des fonds mesurés (Litto3D)") + ", lignes de partage de la fiche"})
    return objets


def ecrire_dragues(chemin: Path, code: str, objets: list[dict]) -> None:
    """Remplace les fonds dragués du maître, sans toucher aux autres couches. Un objet garde son id_monde ; un
    nouveau prend le numéro et le FIDN qui suivent tous ceux déjà donnés, jamais réattribués."""
    with sqlite3.connect(chemin) as base:
        base.execute("DELETE FROM DRGARE_A")
        connus = dict(base.execute("SELECT id_monde, fidn FROM ids"))
    base.close()
    numero = max((int(i.rsplit("-", 1)[1]) for i in connus if i.startswith(f"{code}-DRGARE-")), default=0)
    nouveaux = [o for o in objets if not o.get("id_monde")]
    for rang, o in enumerate(nouveaux, 1):
        o["id_monde"] = f"{code}-DRGARE-{numero + rang:04d}"
    lignes = {"DRGARE_A": objets, "ids": [{"id_monde": o["id_monde"], "fidn": max(connus.values(), default=0) + rang}
                                          for rang, o in enumerate(nouveaux, 1)]}
    for table, objets_table in lignes.items():   # même écriture que gabarit.creer, en ajout
        if not objets_table:
            continue
        geometrie, champs = gabarit.SCHEMA[table]
        valeurs = {champ: [None if o.get(champ) != o.get(champ) else o.get(champ) for o in objets_table]
                   for champ in champs}   # un champ nul relu en nan reste nul
        pyogrio.raw.write(
            chemin, shapely.to_wkb(np.array([o["geometry"] for o in objets_table], dtype=object)) if geometrie else None,
            [np.array([np.zeros(1, type_)[0] if v is None else v for v in valeurs[champ]], dtype=type_)
             for champ, type_ in champs.items()], list(champs),
            field_mask=[np.array([v is None for v in valeurs[champ]], dtype=bool) for champ in champs],
            layer=table, driver="GPKG", geometry_type=geometrie, crs=gabarit.scr() if geometrie else None, append=True)


def profil(grille: Grille, z: np.ndarray, ligne) -> tuple[np.ndarray, np.ndarray]:
    """Abscisse (m) et cote de la maille la plus proche, tous les demi-pas le long de la ligne (deux points ou plus)."""
    ligne = shapely.LineString(ligne)
    s = np.arange(0.0, ligne.length, grille.pas / 2)
    return s, z[rasterio.transform.rowcol(grille.transformation, *shapely.get_coordinates(ligne.interpolate(s)).T)]


def apercus(dossier: Path, fiche: dict, grille: Grille, milieux: Milieux, z: np.ndarray, origine: np.ndarray,
            dragues: list[dict]) -> None:
    """Teintes et isobathes sous le ZH, ombrage, origine des mailles, profils en travers."""
    dossier.mkdir(parents=True, exist_ok=True)
    zh, pm95 = fiche["niveaux"]["zh"], fiche["niveaux"]["pm95"]
    x0, y0, x1, y1 = grille.boite
    etendue, sonde, profils = (x0, x1, y0, y1), zh - z, fiche["profils"]
    eau = z < pm95
    port = min(v[0] for v in fiche["apercus"].values() if v[0] > x0), min(v[1] for v in fiche["apercus"].values()
                                                                             if v[1] > y0)   # coin de la vue « port »

    def habiller(axe, traits="k"):
        for forme in [milieux.terre_maitre.boundary, milieux.emprise.boundary]:
            for ligne in shapely.get_parts(forme):
                axe.plot(*shapely.get_coordinates(ligne).T, traits, lw=0.4)
        for o in dragues:
            axe.plot(*shapely.get_coordinates(o["geometry"].exterior).T, "m--", lw=1.0)
            axe.annotate(f"{o['id_monde']}\ndragué {o['DRVAL1']:.1f} m", o["geometry"].representative_point().coords[0],
                         color="m", ha="center", fontsize=8)
        for nom, ligne in profils.items():
            axe.plot(*np.array(ligne).T, "r-", lw=1.0)
            axe.annotate(nom, ligne[0], color="r", fontsize=7)
        axe.set_aspect("equal")
        axe.grid(lw=0.2)

    for nom, cadre in (("fonds_teintes", etendue), ("fonds_teintes_port", (port[0], x1 - 700.0, port[1], y1 - 400.0))):
        figure, axe = plt.subplots(figsize=(20, 11))
        bornes = [-1.0, *ISOBATHES[:-1], 15, ISOBATHES[-1]]
        teintes = axe.imshow(np.where(eau, sonde, np.nan), extent=etendue, cmap="Blues", interpolation="nearest",
                             norm=BoundaryNorm([-(pm95 - zh), *bornes[1:]], 256))
        axe.imshow(np.where(eau, np.nan, z), extent=etendue, cmap="YlOrBr", vmin=pm95, vmax=40.0, alpha=0.6,
                   interpolation="nearest")
        axe.contourf(grille.X, grille.Y, (origine == SANS_MESURE) & eau, [0.5, 1.5], colors="none", hatches=["xx"])
        isobathes = axe.contour(grille.X, grille.Y, np.where(eau, sonde, np.nan), ISOBATHES, colors="navy",
                                linewidths=0.6)
        axe.clabel(isobathes, fmt="%g", fontsize=7)
        figure.colorbar(teintes, ax=axe, shrink=0.6, label="profondeur sous le ZH (m) ; négative : découvre")
        habiller(axe)
        axe.set(xlim=cadre[:2], ylim=cadre[2:], title=f"{fiche['zone']['nom']} — fonds sous le zéro hydrographique "
                f"(ZH {zh:+.2f} m NM), isobathes {ISOBATHES} m ; croisillons : aucun fond mesuré — Ne pas utiliser pour la navigation")
        figure.savefig(dossier / f"{nom}.png", dpi=110, bbox_inches="tight")
        plt.close(figure)

    figure, axe = plt.subplots(figsize=(20, 11))
    axe.imshow(LightSource(315, 35).hillshade(z.astype(float), vert_exag=5.0, dx=grille.pas, dy=grille.pas),
               extent=etendue, cmap="gray", interpolation="nearest")
    habiller(axe, "c")
    axe.set(xlim=(x0, x1), ylim=(y0, y1), title="Ombrage du MNT maître, relief exagéré 5 fois, éclairé du Nord-Ouest")
    figure.savefig(dossier / "fonds_ombrage.png", dpi=110, bbox_inches="tight")
    plt.close(figure)

    figure, axe = plt.subplots(figsize=(20, 11))
    couleurs = ListedColormap(["red", "tan", "gold", "skyblue", "yellowgreen", "gray", "magenta", "pink"])
    image = axe.imshow(origine, extent=etendue, cmap=couleurs, vmin=-0.5, vmax=7.5, interpolation="nearest")
    figure.colorbar(image, ax=axe, shrink=0.6, ticks=range(8)).ax.set_yticklabels(ORIGINES)
    habiller(axe)
    axe.set(xlim=(x0, x1), ylim=(y0, y1), title="Origine de chaque maille du MNT maître")
    figure.savefig(dossier / "fonds_origine.png", dpi=110, bbox_inches="tight")
    plt.close(figure)

    figure, axes = plt.subplots(len(profils), 1, figsize=(14, 4 * len(profils)))
    for axe, (nom, ligne) in zip(np.atleast_1d(axes), profils.items()):
        s, cote = profil(grille, z, ligne)
        a, b = ligne[0], ligne[-1]
        axe.fill_between(s, cote, -25.0, color="0.75", step="mid")
        axe.fill_between(s, np.minimum(cote, pm95), pm95, where=cote < pm95, color="lightblue", step="mid", alpha=0.5)
        for niveau, libelle in ((pm95, "PM coef. 95"), (0.0, "NM"), (zh, "ZH")):
            axe.axhline(niveau, color="b", lw=0.5)
            axe.annotate(f"{libelle} {niveau:+.2f}", (0.0, niveau), fontsize=7, color="b")
        droite = axe.secondary_yaxis("right", functions=(lambda c: zh - c, lambda p: zh - p))
        droite.set_ylabel("profondeur sous le ZH (m)")
        axe.set(title=f"{nom} — de ({a[0]:.0f}, {a[1]:.0f}) à ({b[0]:.0f}, {b[1]:.0f})", ylim=(-25.0, 10.0),
                xlabel="m", ylabel="cote (m NM)")
        axe.grid(lw=0.3)
    figure.tight_layout()
    figure.savefig(dossier / "fonds_profils.png", dpi=100)
    plt.close(figure)
    print(f"  aperçus : {dossier}\\fonds_*.png")


def controler(zone: str, fiche: dict, grille: Grille, milieux: Milieux, chemin: Path, origine: np.ndarray) -> None:
    """Contrôles de l'étape 4 ; arrêt à la première anomalie."""
    zh, pm95, m = fiche["niveaux"]["zh"], fiche["niveaux"]["pm95"], milieux
    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as f:
        z = f.read(1)
        ok(f.crs == rasterio.CRS.from_wkt(gabarit.scr()) and f.transform == grille.transformation
           and z.shape == grille.forme and z.dtype == "float32" and np.isfinite(z).all(),
           f"MNT maître calé sur l'emprise de la fiche ({grille.forme[1]} × {grille.forme[0]} mailles de "
           f"{grille.pas} m, float32, Lambert Manche) et sans trou : de {z.min():.2f} à {z.max():.2f} m NM")

    x, y = geo.geo_vers_monde(*fiche["niveaux"]["site"])
    for nom, cle in (("ZH", "zh"), ("PM95", "pm95")):
        entete = json.loads((RACINE / "maree" / f"{nom}.json").read_text(encoding="utf-8"))
        surface = np.fromfile(RACINE / "maree" / entete["donnees"], entete["type"]).reshape(entete["forme"])
        valeur = float(evaluation.bilineaire(surface, np.array((x - entete["x0"]) / entete["pas"]),
                                             np.array((y - entete["y0"]) / entete["pas"])))
        ok(abs(valeur - fiche["niveaux"][cle]) < 0.01, f"fiche et maree/{nom}.f32 concordants au site : "
           f"{fiche['niveaux'][cle]:+.2f} m NM ({valeur:+.3f})")

    dragues = lire(chemin, "DRGARE_A")
    hauts = [(o["id_monde"], float(z[grille.trame([o["geometry"]])].max()) - (zh - o["DRVAL1"])) for o in dragues]
    ok(all(ecart <= 1e-4 for _, ecart in hauts), f"{len(dragues)} fonds dragués : aucune maille au-dessus de sa cote ("
       + ", ".join(f"{o['id_monde']} {o['DRVAL1']:.1f} m sous le ZH, {zh - o['DRVAL1']:+.2f} m NM" for o in dragues)
       + ")")

    eaux = plans(fiche, m, dragues)
    non_cotes = [p for p in eaux if "carte" not in p]
    sans = m.eau & (origine == SANS_MESURE)
    ok(not (sans & m.abri & ~grille.trame([p["geometry"] for p in non_cotes])).any(),
       f"eaux abritées du patch : aucune maille « sans mesure » hors des {len(non_cotes)} plans d'eau sans cote ; "
       f"au large, {(sans & ~m.abri).sum() * grille.pas ** 2 / 1e4:.2f} ha restent interpolés")
    for p in non_cotes:
        dans = sans & grille.trame([p["geometry"]])   # position : barycentre des mailles sans mesure
        x, y = grille.X[dans].mean(), grille.Y[dans].mean()
        lat, lon = geo.monde_vers_geo(x, y)
        print(f"  sans cote : {p['nom']}, vers {lat:.5f}° N {lon:.5f}° E ({x:.0f}, {y:.0f}), plan d'eau de "
              f"{p['geometry'].area / 1e4:.1f} ha dont {dans.sum() * grille.pas ** 2 / 1e4:.2f} sans mesure, "
              f"interpolés de {zh - z[dans].max():+.1f} à {zh - z[dans].min():+.1f} m sous le ZH")
    for s in fiche["fonds"]["sondes"]:   # contrôle affiché : fonds du monde sous le ZH de la carte, au lieu nommé
        pres = m.eau & (np.hypot(grille.X - s["point"][0], grille.Y - s["point"][1]) <= s["rayon"])
        monde = fiche["niveaux"]["zh_carte"] - z[pres]
        proche = [float(monde[np.abs(monde - c).argmin()]) for c in s["carte"]]
        print(f"  sonde de contrôle, {s['lieu']} (à moins de {s['rayon']:g} m de {s['point'][0]:.0f}, "
              f"{s['point'][1]:.0f}) : monde de {monde.min():.1f} à {monde.max():.1f} m, médiane "
              f"{np.median(monde):.1f} ; carte " + ", ".join(
                  f"{c:g} (au plus proche {v:.1f}, écart {v - c:+.1f})" for c, v in zip(s["carte"], proche)))

    solide = shapely.union_all([m.terre_maitre, *(o["geometry"] for o in m.cales)])
    for p in (p for p in eaux if "estran" in p):
        # Seul passe au-dessus de l'estran le bout d'un ponton qui tient à un ouvrage : sa passerelle.
        pontons, passerelles, echoues = lire(chemin, "PONTON_L"), 0, []
        pontons = [o for o in pontons if o["geometry"].intersects(p["geometry"])]
        for o in pontons:
            sec = profil(grille, z, o["geometry"])[1] > zh
            tient = [shapely.Point(b).distance(solide) < PIED for b in shapely.get_coordinates(o["geometry"])[[0, -1]]]
            n = sec.sum()
            passerelles += bool(n)
            if n and not ((tient[0] and sec[:n].all()) or (tient[1] and sec[-n:].all())):
                echoues.append(o["id_monde"])
        ok(not echoues, f"{p['nom']} : {len(pontons)} pontons, aucun au-dessus d'un fond plus haut que le ZH, hors le "
           f"bout de {passerelles} d'entre eux qui tient à un ouvrage (passerelle)" if not echoues else
           f"{p['nom']} : pontons au-dessus d'un fond plus haut que le ZH {echoues}")

    # Hors des plans à estran : la bande découvrante de la carte y est au pied des quais, plus haute que le fond devant.
    ailleurs = m.eau & ~grille.trame([p["geometry"] for p in eaux if "estran" in p])
    murs, pires = grille.trame([o["geometry"].buffer(PIED) for o in m.quais]), []
    for o in m.quais:
        pres = ailleurs & grille.trame([o["geometry"].buffer(PIED)])
        devant = m.eau & ~murs & grille.trame([o["geometry"].buffer(3 * PIED)])
        if pres.any() and devant.any():
            pires.append((float(z[pres].max() - z[devant].max()), o["id_monde"]))
    ok(max(pires)[0] <= 0.01, f"pied de quai : devant {len(pires)} ouvrages droits hors des plans à estran, aucune "
       f"maille à moins de {PIED:g} m du mur n'est plus haute que le fond entre {PIED:g} et {3 * PIED:g} m (pire "
       f"écart {max(pires)[0]:+.2f} m, {max(pires)[1]})")

    sans_cote = m.dedans & m.terre & (origine != OUVRAGE)
    ok(z[m.eau].max() <= pm95 + 1e-4 and z[sans_cote].min() >= pm95 - 1e-4,
       f"trait de côte à la PM du coefficient 95 ({pm95:+.2f} m NM) : dans le patch, eau jamais au-dessus "
       f"(max {z[m.eau].max():+.2f}), terre sans cote jamais en dessous (min {z[sans_cote].min():+.2f})")
    bas = sorted(o["id_monde"] for o in m.terres if o["x3d_hauteur"] < pm95)
    print(f"  terre-pleins et digues cotés sous la PM du coefficient 95, couverts à pleine mer : {bas or 'aucun'}")
    for o in m.cales:
        tete, pied, bas_cale = pente(o, m.terre_maitre)
        print(f"  cale {o['id_monde']} : tête ({tete[0]:.0f}, {tete[1]:.0f}) {o['x3d_hauteur']:+.2f}, pied "
              f"({pied[0]:.0f}, {pied[1]:.0f}) {bas_cale:+.2f} m NM")

    resultat = subprocess.run([sys.executable, "-m", "outils.monde_s57.squelette", zone], cwd=RACINE,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n".join("    " + ligne for ligne in resultat.stdout.splitlines()))
    ok(resultat.returncode == 0, f"python -m outils.monde_s57.squelette {zone} passe" if resultat.returncode == 0
       else resultat.stderr[-800:])
    # Squelette face au repère du gel 1, en dernier : tous les écarts sont listés avant l'arrêt.
    gel = f"{zone}-gel-1"
    with tempfile.TemporaryDirectory() as temporaire:
        ancien = Path(temporaire) / "maitre.gpkg"
        ancien.write_bytes(subprocess.run(["git", "show", f"{gel}:maitres/{zone}/maitre.gpkg"], cwd=RACINE,
                                          capture_output=True, check=True).stdout)

        def contenu(fichier: Path, table: str) -> dict[str, dict]:
            """{id_monde: {champ: valeur, nul : None ; geometry: WKB}} ; table absente : vide."""
            if table not in pyogrio.list_layers(fichier)[:, 0]:
                return {}
            return {o["id_monde"]: {c: v.wkb if c == "geometry" else None if v != v else v for c, v in o.items()}
                    for o in lire(fichier, table)}

        ecarts = []   # (objet, champ, avant, après)
        for table in GELEES:
            avant, apres = contenu(ancien, table), contenu(chemin, table)
            ecarts += [(i, "objet", "présent" if i in avant else "absent", "présent" if i in apres else "absent")
                       for i in sorted(avant.keys() ^ apres.keys())]
            ecarts += [(i, c, "…" if c == "geometry" else avant[i].get(c), "…" if c == "geometry" else apres[i].get(c))
                       for i in sorted(avant.keys() & apres.keys()) for c in avant[i] | apres[i]
                       if avant[i].get(c) != apres[i].get(c)]
        avant, apres = (dict(zip(*(c.tolist() for c in pyogrio.raw.read(f, layer="ids")[3])))   # id_monde : fidn
                        for f in (ancien, chemin))
        ecarts += [(i, "fidn", n, apres.get(i)) for i, n in avant.items() if apres.get(i) != n]
    for ecart in ecarts:
        print("  écart au gel : {} | {} | {} → {}".format(*ecart))
    ok(not ecarts, f"squelette inchangé depuis {gel} : objets, géométries, cotes et attributs de {len(GELEES)} couches "
       f"({', '.join(GELEES)}), {len(avant)} ids" if not ecarts else
       f"squelette changé depuis {gel} : {len(ecarts)} écarts sur {len({e[0] for e in ecarts})} objets, listés ci-dessus")


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait les fonds dragués du maître depuis les fonds mesurés et la fiche : les corrections "
                              "sont perdues, les identifiants gardés")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    chemin, zh = MAITRES / arguments.zone / "maitre.gpkg", fiche["niveaux"]["zh"]
    grille = Grille(fiche)
    milieux = Milieux(fiche, grille, chemin)
    z, origine = composer(fiche, grille, milieux)
    dragues = lire(chemin, "DRGARE_A")
    refaire = arguments.ecraser or not dragues
    if refaire:   # fonds dragués tirés des mesures refaits ; ils reprennent les identifiants
        anciens = [o["id_monde"] for o in dragues if not o["OBJNAM"]]
        mesures = draguer(fiche, grille, milieux, z, origine)
        for o, id_monde in zip(mesures, anciens):
            o["id_monde"] = id_monde
        dragues = mesures + [o for o in dragues if o["OBJNAM"]]
    cotes = [p for p in plans(fiche, milieux, dragues) if "carte" in p]
    manquent = [p for p in cotes if arguments.ecraser or p["nom"] not in {o["OBJNAM"] for o in dragues}]
    if refaire or manquent:
        refaits = bassins(fiche, grille, milieux, bassiner(fiche, grille, milieux, z, origine, cotes), manquent)
        for o in refaits:   # un fond dragué refait garde l'identifiant de celui qu'il remplace
            o["id_monde"] = next((a["id_monde"] for a in dragues if a["OBJNAM"] == o["OBJNAM"]), None)
        ecrire_dragues(chemin, fiche["zone"]["code"],
                       [o for o in dragues if o["OBJNAM"] not in {p["nom"] for p in manquent}] + refaits)
        print(f"Fonds dragués écrits : {chemin}")
    else:
        print(f"Fonds dragués du maître gardés tels quels : {chemin} (--ecraser pour les refaire)")
    dragues = lire(chemin, "DRGARE_A")
    haut = bassiner(fiche, grille, milieux, z, origine, cotes, dragues)
    for p in cotes:   # plans cotés : cote de la carte, berges et talus, là où le fond n'est pas mesuré moins profond
        z[p["refaites"]], origine[p["refaites"]] = haut[p["refaites"]], EN_TALUS
        if "estran" in p:
            print(f"  estran de « {p['nom']} », largeur lue sur la carte comptée du bord de l'ouvrage (MNT : "
                  f"{RECUL * grille.pas:g} m de moins) : " + ", ".join(f"{i} {v:.1f} m" for i, v in p["bords"].items()))
    for o in dragues:
        dans = grille.trame([o["geometry"]])
        z[dans], origine[dans] = zh - o["DRVAL1"], DRAGUE
        print(f"  {o['id_monde']} : {o['geometry'].area / 1e4:.1f} ha, DRVAL1 {o['DRVAL1']:.1f} m — "
              f"{o['OBJNAM'] or 'large'} — {o['INFORM']}")
    with rasterio.open(chemin.with_name("mnt_maitre.tif"), "w", driver="GTiff", height=grille.forme[0],
                       width=grille.forme[1], count=1, dtype="float32", crs=gabarit.scr(),
                       transform=grille.transformation, compress="deflate") as fichier:
        fichier.write(z, 1)
        fichier.update_tags(reference="m au-dessus du niveau moyen (docs/30_monde.md, § 7.3.4)")
    print(f"MNT maître écrit : {chemin.with_name('mnt_maitre.tif')}")
    eau = milieux.eau
    print("  eau du patch, origine des mailles : " + ", ".join(
        f"{ORIGINES[k]} {100.0 * (origine[eau] == k).mean():.1f} %" for k in range(len(ORIGINES))
        if (origine[eau] == k).any()))
    for nom, ligne in fiche["profils"].items():
        s, cote = profil(grille, z, ligne)
        print(f"  profil « {nom} » : au plus profond {zh - cote.min():.1f} m sous le ZH, médiane en eau "
              f"{zh - np.median(cote[cote < zh]) if (cote < zh).any() else float('nan'):.1f} m")
    apercus(BUILD / "apercus" / arguments.zone, fiche, grille, milieux, z, origine, dragues)   # avant les contrôles
    controler(arguments.zone, fiche, grille, milieux, chemin, origine)


if __name__ == "__main__":
    main()
