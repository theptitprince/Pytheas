# ETDEL © 2026 — fonds d'une zone réelle : fonds dragués du maître, MNT maître terre-mer, contrôles, aperçus
"""Étape 4 de la recette d'une zone (docs/30_monde.md, § 7.8.1 ; § 7.6.4), d'après la fiche config/zones/<zone>.toml :

    python -m outils.monde_s57.fonds le_havre [--ecraser]

Écrit maitres/<zone>/mnt_maitre.tif (m au-dessus du niveau moyen, float32, pas et emprise rectangulaire de la fiche,
sans trou), pose au maître le premier jet des fonds dragués (DRGARE_A), fait les aperçus (build/apercus/<zone>/
fonds_*.png) puis les contrôles. Des fonds dragués déjà au maître sont gardés (ils se corrigent à la main dans QGIS) ;
--ecraser les refait depuis les fonds mesurés. Le squelette (gel 1) n'est jamais touché.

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
ISOBATHES = (0, 2, 5, 10, 20)   # m sous le ZH : valeurs standard de l'UOC (§ 7.8.2)
ORIGINES = ("sans mesure : interpolé", "LiDAR HD", "Litto3D", "MNT de façade à 100 m", "RGE ALTI",
            "maître : cote d'ouvrage", "maître : fond dragué")
SANS_MESURE, FACADE, OUVRAGE, DRAGUE = 0, 3, 5, 6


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
        self.quais = [o for o in lire(chemin, "SLCONS_L") if o["CATSLC"] not in TALUS]   # CATSLC nul : mur droit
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
                "geometry": forme, "DRVAL1": drval1,
                "INFORM": f"Fosse mesurée à plus de {seuil:g} m sous le ZH ; cote atteinte par {QUANTILE:.0%} de ses "
                          f"{len(fond)} mailles à plus de {RETRAIT:g} m du bord (médiane {zh - np.median(fond):.1f} m, "
                          f"de {zh - fond.max():.1f} à {zh - fond.min():.1f} m) ; contour : fond mesuré à cette cote "
                          "au moins",
                "SORIND": f"SHOM MNT de façade HOMONIM ({Path(fiche['sources']['large']).name}) ; "
                          "contour et cote outils/monde_s57/fonds.py",
                "SORDAT": "2015", "ecart": False})
    return objets


def ecrire_dragues(chemin: Path, code: str, objets: list[dict]) -> None:
    """Remplace les fonds dragués du maître, sans toucher aux autres couches ; FIDN à la suite des existants."""
    with sqlite3.connect(chemin) as base:
        base.execute("DELETE FROM DRGARE_A")
        base.execute("DELETE FROM ids WHERE id_monde LIKE ?", (f"{code}-DRGARE-%",))
        fidn = base.execute("SELECT COALESCE(MAX(fidn), 0) FROM ids").fetchone()[0]
    base.close()
    for rang, o in enumerate(objets, 1):
        o["id_monde"] = f"{code}-DRGARE-{rang:04d}"
    lignes = {"DRGARE_A": objets, "ids": [{"id_monde": o["id_monde"], "fidn": fidn + rang}
                                          for rang, o in enumerate(objets, 1)]}
    for table, objets_table in lignes.items():   # même écriture que gabarit.creer, en ajout
        geometrie, champs = gabarit.SCHEMA[table]
        valeurs = {champ: [o.get(champ) for o in objets_table] for champ in champs}
        pyogrio.raw.write(
            chemin, shapely.to_wkb(np.array([o["geometry"] for o in objets_table], dtype=object)) if geometrie else None,
            [np.array([np.zeros(1, type_)[0] if v is None else v for v in valeurs[champ]], dtype=type_)
             for champ, type_ in champs.items()], list(champs),
            field_mask=[np.array([v is None for v in valeurs[champ]], dtype=bool) for champ in champs],
            layer=table, driver="GPKG", geometry_type=geometrie, crs=gabarit.scr() if geometrie else None, append=True)


def profil(grille: Grille, z: np.ndarray, a, b) -> tuple[np.ndarray, np.ndarray]:
    """Abscisse (m) et cote de la maille la plus proche, tous les demi-pas de a à b."""
    a, b = np.array(a, float), np.array(b, float)
    s = np.arange(0.0, np.hypot(*(b - a)), grille.pas / 2)
    points = a + s[:, None] * (b - a) / np.hypot(*(b - a))
    return s, z[rasterio.transform.rowcol(grille.transformation, *points.T)]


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
        for nom, (a, b) in profils.items():
            axe.plot(*np.array([a, b]).T, "r-", lw=1.0)
            axe.annotate(nom, a, color="r", fontsize=7)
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
    couleurs = ListedColormap(["red", "tan", "gold", "skyblue", "yellowgreen", "gray", "magenta"])
    image = axe.imshow(origine, extent=etendue, cmap=couleurs, vmin=-0.5, vmax=6.5, interpolation="nearest")
    figure.colorbar(image, ax=axe, shrink=0.6, ticks=range(7)).ax.set_yticklabels(ORIGINES)
    habiller(axe)
    axe.set(xlim=(x0, x1), ylim=(y0, y1), title="Origine de chaque maille du MNT maître")
    figure.savefig(dossier / "fonds_origine.png", dpi=110, bbox_inches="tight")
    plt.close(figure)

    figure, axes = plt.subplots(len(profils), 1, figsize=(14, 4 * len(profils)))
    for axe, (nom, (a, b)) in zip(np.atleast_1d(axes), profils.items()):
        s, cote = profil(grille, z, a, b)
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

    murs, pires = grille.trame([o["geometry"].buffer(PIED) for o in m.quais]), []
    for o in m.quais:
        pres = m.eau & grille.trame([o["geometry"].buffer(PIED)])
        devant = m.eau & ~murs & grille.trame([o["geometry"].buffer(3 * PIED)])
        if pres.any() and devant.any():
            pires.append((float(z[pres].max() - z[devant].max()), o["id_monde"]))
    ok(max(pires)[0] <= 0.01, f"pied de quai : devant {len(pires)} ouvrages droits, aucune maille à moins de "
       f"{PIED:g} m du mur n'est plus haute que le fond entre {PIED:g} et {3 * PIED:g} m (pire écart "
       f"{max(pires)[0]:+.2f} m, {max(pires)[1]})")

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

    gel = f"{zone}-gel-1"
    with tempfile.TemporaryDirectory() as temporaire:
        ancien = Path(temporaire) / "maitre.gpkg"
        ancien.write_bytes(subprocess.run(["git", "show", f"{gel}:maitres/{zone}/maitre.gpkg"], cwd=RACINE,
                                          capture_output=True, check=True).stdout)

        def contenu(fichier: Path, table: str) -> list:
            meta, _, wkb, valeurs = pyogrio.raw.read(fichier, layer=table)
            return [list(meta["fields"]), [] if wkb is None else wkb.tolist(),
                    [[None if v != v else v for v in colonne.tolist()] for colonne in valeurs]]

        gelees = [t for t in gabarit.SCHEMA if t not in ("DRGARE_A", "ids")]
        identique = all(contenu(ancien, t) == contenu(chemin, t) for t in gelees)
        avant, apres = (list(zip(*contenu(f, "ids")[2])) for f in (ancien, chemin))
    ok(identique and set(avant) <= set(apres),
       f"squelette inchangé depuis {gel} : géométries, cotes et attributs de {len(gelees)} couches, {len(avant)} ids")
    resultat = subprocess.run([sys.executable, "-m", "outils.monde_s57.squelette", zone], cwd=RACINE,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n".join("    " + ligne for ligne in resultat.stdout.splitlines()))
    ok(resultat.returncode == 0, f"python -m outils.monde_s57.squelette {zone} passe" if resultat.returncode == 0
       else resultat.stderr[-800:])


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait les fonds dragués du maître depuis les fonds mesurés : les corrections sont perdues")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    chemin, zh = MAITRES / arguments.zone / "maitre.gpkg", fiche["niveaux"]["zh"]
    grille = Grille(fiche)
    milieux = Milieux(fiche, grille, chemin)
    z, origine = composer(fiche, grille, milieux)
    if arguments.ecraser or not lire(chemin, "DRGARE_A"):
        ecrire_dragues(chemin, fiche["zone"]["code"], draguer(fiche, grille, milieux, z, origine))
        print(f"Fonds dragués écrits : {chemin}")
    else:
        print(f"Fonds dragués du maître gardés tels quels : {chemin} (--ecraser pour les refaire)")
    dragues = lire(chemin, "DRGARE_A")
    for o in dragues:
        dans = grille.trame([o["geometry"]])
        z[dans], origine[dans] = zh - o["DRVAL1"], DRAGUE
        print(f"  {o['id_monde']} : {o['geometry'].area / 1e4:.1f} ha, DRVAL1 {o['DRVAL1']:.1f} m — {o['INFORM']}")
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
    for nom, (a, b) in fiche["profils"].items():
        s, cote = profil(grille, z, a, b)
        print(f"  profil « {nom} » : au plus profond {zh - cote.min():.1f} m sous le ZH, médiane en eau "
              f"{zh - np.median(cote[cote < zh]) if (cote < zh).any() else float('nan'):.1f} m")
    apercus(BUILD / "apercus" / arguments.zone, fiche, grille, milieux, z, origine, dragues)   # avant les contrôles
    controler(arguments.zone, fiche, grille, milieux, chemin, origine)


if __name__ == "__main__":
    main()
