# ETDEL © 2026 — fonds d'une zone réelle : fonds dragués du maître, MNT maître terre-mer, contrôles, aperçus
"""Étape 4 de la recette d'une zone (docs/30_monde.md, § 7.8.1 ; § 7.6.4), d'après la fiche config/zones/<zone>.toml :

    python -m outils.monde_s57.fonds le_havre [--ecraser]

Écrit maitres/<zone>/mnt_maitre.tif (m au-dessus du niveau moyen, float32, pas et emprise rectangulaire de la fiche,
sans trou), pose au maître les fonds dragués (DRGARE_A), fait les aperçus (build/apercus/<zone>/fonds_*.png) puis les
contrôles. Des fonds dragués déjà au maître sont gardés (ils se corrigent à la main dans QGIS) ; --ecraser les refait
depuis le relevé de la carte. Le squelette (gel 1) n'est jamais touché.

Sources, chacune ramenée au niveau moyen par la fiche ([niveaux]) :
- relief à terre : LiDAR HD ([sources].relief), altitude IGN69 − nm_ign69 ; à défaut le Litto3D, puis le RGE ALTI
  ([sources].relief_large), mêmes altitudes, fondus sur FONDU_TERRE ; sous un ouvrage hors sol que le MNT « sol » du
  LiDAR HD porte comme du sol (pylônes, haubans et tablier d'un pont), nommé par la fiche ([relief].exclus : voies
  fermées d'OSM, élargies de [relief].exclus_marge), le relief est ignoré : la maille à terre prend le sol voisin,
  comme une maille sans mesure ; sous un réservoir de la BD TOPO ([sources].bati), dont le LiDAR HD classe le toit en
  sol, la maille à terre prend le sol de son pourtour s'il est plus bas (reservoirs : médiane sur un anneau autour de
  l'emprise) ;
- estran et petits fonds : Litto3D ([sources].fonds, facultatif), altitude IGN69 − nm_ign69 ;
- large : MNT de façade ([sources].large), altitude au-dessus des PBMA + pbma_nm, fondu avec le Litto3D sur
  FONDU_MER ; il n'est pas employé dans les eaux abritées ([fonds].fermetures), où il interpole la terre ;
- ni l'un ni l'autre (« sans mesure ») : interpolé depuis les mailles connues du même milieu, terre ou eau
  (inverse de la distance, GDAL) ; l'aperçu fonds_origine.png montre d'où vient chaque maille.
Terre et eau : le maître dans le contour du patch, OSM au-dehors (squelette.terre_mer, avec l'eau du fleuve de la
fiche, squelette.fleuve_de), où les sources restent telles quelles.

Dans le contour, le maître fait foi :
- l'eau ne dépasse pas la PM du coefficient 95 et la terre sans cote n'est pas en dessous : le trait de côte y passe ;
- terre-pleins et digues à plat à leur cote (x3d_hauteur ; question ouverte 11) ;
- cale : plan incliné de sa tête (x3d_hauteur, bout du côté des terres) à son pied (« bas » de son INFORM) ;
- pied de quai : à moins de PIED d'un ouvrage droit (SLCONS_L hors enrochement et digue), le fond mesuré, mêlé au mur,
  est remplacé par le fond devant lui, prolongé jusqu'au mur ;
- face de quai, lecture étroite : dans chaque carré de quatre nœuds coupé par une face, les nœuds lus à terre (pas
  sous la PM95) du côté eau de la face et qui se projettent dans le segment passent à la cote du pied (devant_quais) ;
  ils ne sont plus « terre sans cote » au contrôle du trait de côte. Ceux de derrière restent à terre. Côté eau : celui
  du serveur (terre du maître à EPAISSEUR_TEST derrière le milieu du segment et pas devant, sinon vote au pas de la
  grille, sinon vote de la ligne, sinon face ignorée). Aucun nœud abaissé à plus d'une demi-maille dans la terre.

Sous l'eau et sur l'estran, la carte marine recalée prime (§ 7.4.2) : le maître en porte le relevé (tables carte_*,
python -m outils.monde_s57.releve_carte <zone>, à faire avant), et le fond mesuré n'y sert plus que là où la carte ne
dit rien.
- Fonds dragués (DRGARE_A) : les étendues draguées de la carte (carte_chenaux), à ses limites, à la cote de sa
  mention ramenée au ZH du monde et arrondie au décimètre vers le haut-fond ; chacune garde l'identifiant que la
  fiche lui donne, une étendue nouvelle en reçoit un neuf, aucun n'est réattribué. Un fond dragué du maître est à
  plat à sa cote, ZH − DRVAL1. Avec la clé [fonds].sondes_dans_dragues (Seine, estuaire) : les sondes de la carte
  priment dans l'étendue (hauts-fonds et fosses), la cote de la mention ne vaut qu'entre elles (cônes de rayon la
  moitié de la distance à la sonde voisine), et DRVAL1 est la moins profonde de la cote et des sondes. Avec la clé
  [fonds].raccord_dragues (pente) : hors des étendues, le fond moins profond est creusé en pente jusqu'à leur limite.
- Fond de chaque maille en eau sous le relevé : interpolé (triangulation linéaire) entre les points semés tous les
  SEMIS le long des isobathes de la carte (à leur valeur : une isobathe de la carte est l'isobathe de même valeur
  du monde, sans les 0,17 m qui séparent les deux ZH) et des limites des fonds dragués (à leur cote), et les sondes
  de la carte (ramenées au ZH du monde), quatre sur cinq : une sur TEMOIN, hors de l'interpolation, la contrôle.
  Chaque valeur est d'abord ramenée dans la tranche de la maille (carte_tranches) : le fond y reste donc, sans
  palier d'écrêtage, et une limite de fond dragué y vaut au plus la borne de la tranche : le talus du fond dragué
  est la pente qui monte de sa limite aux isobathes de la carte, aussi raide qu'elle les serre contre elle (un talus
  estimé creusait les hauts-fonds que la carte sonde au ras des tirets). Sur l'estran
  seul s'ajoute le trait de côte du maître, à la PM du coefficient 95. Une maille hors de l'enveloppe des points
  prend le fond de ses voisines. Sous une épave, une roche ou une obstruction du maître, le fond n'est pas plus haut
  que sa cote.
- Fond mesuré dans la tranche ouverte (clé [fonds].mesure_tranche_ouverte ; Antifer, postes et zone d'évitage sans
  sonde) : dans la tranche la plus profonde de la carte, à plus de MESURE_LOIN + MESURE_FONDU de toute sonde, le fond
  mesuré ci-dessus, jamais moins profond que la borne de la tranche ; en deçà de MESURE_LOIN, la triangulation ; entre
  les deux, leur mélange linéaire. Les fonds dragués restent à leur cote.
- Rive au zéro (clé [fonds].rive_zero ; Seine aval, carte sans isobathe ni sonde) : hors de l'estran, la rive du
  maître est semée au zéro de la carte (sauf à moins de RIVE_POSTE d'un appontement porté), et chaque tranche est triangulée sur tous les points : le fond descend en pente
  régulière de la limite des fonds dragués à la rive.
- Estran au LiDAR HD (clé [fonds].estran_lidar, cote NM : l'eau du jour du vol) : sur l'estran de la carte, là où le
  MNT du LiDAR HD est au-dessus de cette cote, il donne le fond, ramené dans la tranche de l'estran.
- Recul : les dérivés (derives.py) tirent leurs isobathes du moins profond des mailles en eau voisines, deux fois,
  et les reculent ainsi vers le profond de RECUL mailles en ligne et en colonne ; chaque maille hors des fonds
  dragués prend donc ici, deux fois, le plus profond de ses neuf voisines en eau hors des fonds dragués (leurs
  contours sont au maître : leur cote n'en déborde pas), et l'isobathe de la cellule retombe sur celle de la carte. Deux
  isobathes de la carte à moins de 2 RECUL + 1 mailles l'une de l'autre ne sont plus séparées.
"""

import argparse
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
from collections import Counter
from pathlib import Path

import matplotlib
import matplotlib.tri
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
EPAISSEUR_TEST = 0.25   # m : point d'essai de part et d'autre du milieu d'une face de quai pour choisir son côté eau, celui
#                         du serveur (Pytheas, pytheas/serveur/physique/contact.py, EPAISSEUR_TEST, l. 91)
SEMIS = 5.0        # m : une maille ; pas des points semés le long des isobathes et des limites de fonds dragués
TEMOIN = 5         # une sonde de la carte sur TEMOIN reste hors de l'interpolation, pour la contrôler
PLAT = 1e-6        # m² : ESTIME, un millimètre carré ; triangle plus petit : trois points alignés (mesuré au Havre : 35
#                    triangles de moins de 1e-9 m², bruit du calcul, aucun entre 1e-9 et 1e-6 m²)
MARCHE = 0.01      # m : ESTIME ; une maille reste de ce peu en deçà de la valeur des isobathes qui bornent sa tranche (le
#                    MNT, en simple précision, porte 1e-6 m)
RECUL = 2          # mailles : recul vers le profond des isobathes des dérivés (derives.py : le moins profond des
#                    neuf mailles voisines, deux fois), mesuré sur le port de plaisance du Havre : 12,6 m en
#                    médiane à la maille de 5 m, de 11,1 à 14,2 m
PALIER = 0.05      # part des mailles d'une tranche de la carte qu'une même valeur ne doit pas dépasser (consigne)
PALIER_MIN = 100   # mailles : ESTIME ; sous ce nombre, une tranche (0,25 ha) est trop petite pour juger d'un palier : listée
ILOT = 500.0       # m² : ESTIME, vingt mailles ; fond mesuré plus petit, isolé en eau abritée : bateau, ponton, mur
MESURE_LOIN = 300.0   # m : ESTIME, moitié de l'espacement des sondes de plus de 20 m de la carte d'Antifer (plus
#                       proche voisine : médiane 583 m, 12 sondes) ; en deçà, la sonde commande le fond
MESURE_FONDU = 100.0  # m : ESTIME, une maille du MNT de façade (0,001° de latitude, 111 m)
ANNEAU_CUVE = (5.0, 15.0)   # m : ESTIME ; pourtour d'un réservoir où se lit le sol, une maille au-delà du mur, puis
#                             deux mailles de la cuvette de rétention (mesure robuste : médiane)
ISOBATHES = (0, 2, 5, 10, 20)   # m sous le ZH : valeurs standard de l'UOC (§ 7.8.2)
RACCORD_LARGEUR = 10.0   # m : ESTIME, deux mailles ; au-delà de la limite d'une étendue draguée, le raccord reste dans la
#                          tranche de la carte (le recul des dérivés ramène l'isobathe de la cellule de deux mailles)
RIVE_POSTE = 60.0   # m : ESTIME, douze mailles ; [fonds].rive_zero ne sème pas la rive à moins de cela d'un appontement porté
#                     au-dessus de l'eau, et l'eau hors des étendues y est à leur cote (derrière PJ2M, une pointe de 0,8 m)
ORIGINES = ("sans mesure : interpolé", "LiDAR HD", "Litto3D", "MNT de façade à 100 m", "RGE ALTI",
            "maître : cote d'ouvrage", "maître : fond dragué", "carte : isobathes, sondes et talus")
SANS_MESURE, FACADE, OUVRAGE, DRAGUE, CARTE = 0, 3, 5, 6, 7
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

    # Litto3D : dalles de 1 km nommées par leur coin Nord-Ouest en km Lambert-93 ; celles qui touchent l'emprise. Sans
    # clé [sources].fonds ou sans dalle (Antifer) : aucune donnée.
    ouest, sud, est, nord = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:2154", *grille.boite)
    dalles = [f for f in (SOURCES / fiche["sources"]["fonds"]).glob("extrait/*/*/MNT5m/*.asc")
              for x, y in [map(int, re.search(r"FRA_(\d{4})_(\d{4})_MNT5", f.name).groups())]
              if ouest - 1000 - marge < x * 1000 < est + marge and sud - marge < y * 1000 < nord + 1000 + marge
              ] if "fonds" in fiche["sources"] else []
    litto = np.full(grille.forme, np.nan, "float32")
    if dalles:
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
        self.terre_maitre = shapely.union_all([o["geometry"] for o in self.terres])
        self.solide_quais = shapely.union_all([self.terre_maitre, *(o["geometry"] for o in ouvrages)])   # devant_quais
        boite = shapely.box(*grille.boite)
        voies, eaux, _, _ = squelette.lire_osm(SOURCES / fiche["sources"]["osm"])
        terres_osm, digues_osm, _, _ = squelette.terre_mer(voies, eaux, boite, fiche.get("squelette", {}).get(
            "voisinage", squelette.VOISINAGE), squelette.fleuve_de(fiche, boite))
        dehors = shapely.union_all([*terres_osm, *(g for _, g in digues_osm)]).difference(self.emprise)
        relief = fiche.get("relief", {})
        self.exclus_voies = [voies[int(v.removeprefix("way/"))][1] for v in relief.get("exclus", [])]
        self.exclus = grille.trame([shapely.Polygon(ligne).buffer(relief.get("exclus_marge", 0.0))
                                    for ligne in self.exclus_voies])
        self.dedans = grille.trame([self.emprise])
        self.terre = grille.trame([self.terre_maitre, dehors])
        self.cale = grille.trame([o["geometry"] for o in self.cales])
        self.eau = self.dedans & ~self.terre & ~self.cale   # eau du patch
        # Eaux abritées : l'eau du patch coupée par les fermetures de la fiche, moins sa plus grande part, le large.
        solide = shapely.union_all([self.terre_maitre, *(o["geometry"] for o in self.cales)])
        self.eau_maitre = self.emprise.difference(solide)
        parts = sorted(shapely.get_parts(self.eau_maitre.difference(
            shapely.MultiLineString(fiche["fonds"]["fermetures"]).buffer(0.5))), key=shapely.area)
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
    if m.exclus_voies:   # [relief].exclus : la maille à terre prend le sol voisin (combler)
        ok(all(ligne.is_closed for ligne in m.exclus_voies) and (m.terre & m.exclus).any(),
           f"relief ignoré sous {len(m.exclus_voies)} ouvrage(s) de [relief].exclus : "
           f"{int((m.terre & m.exclus).sum())} mailles à terre")
        z = np.where(m.terre & m.exclus, np.nan, z)
    origine = np.where(m.terre, np.where(np.isfinite(lidar), 1, np.where(np.isfinite(litto), 2, 4)),
                       np.where(np.isfinite(fonds), 2, FACADE))
    origine = np.where(np.isfinite(z), origine, SANS_MESURE).astype("uint8")
    z = combler(combler(z, m.terre), ~m.terre)
    z = prolonger(z, m.pied, m.eau)
    ok(np.isfinite(z).all(), "sources : toute maille a une valeur, mesurée ou interpolée")
    sous, sol = reservoirs(fiche, grille, m.terre, z)
    z = np.where(sous, np.minimum(sol, z), z)   # le sol du pourtour ôte la cuve, il ne relève jamais le terrain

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


def devant_quais(grille: Grille, milieux: Milieux, z: np.ndarray, pm95: float) -> np.ndarray:
    """Lecture étroite de la face de quai (décision d'ETDEL du 28/11/2026) : dans chaque carré de quatre nœuds coupé par
    une face, les nœuds lus à terre (pas sous la PM95, en simple précision comme le MNT) du côté eau de la face passent à la cote du pied ; ceux de
    derrière restent à terre. z est modifié en place ; rend les nœuds changés."""
    terre = milieux.solide_quais
    shapely.prepare(terre)
    p, (n0, n1) = grille.pas, grille.forme
    A, B, cotes, ids = [], [], [], []   # côté eau : +1 à gauche du sens de la ligne, −1 à droite, 0 indécis (face ignorée)
    for o in milieux.quais:
        c = shapely.get_coordinates(o["geometry"])
        c = c[np.r_[True, np.hypot(*np.diff(c, axis=0).T) > 1e-6]]
        if len(c) < 2:
            continue
        a, b = c[:-1], c[1:]
        n = np.stack([a[:, 1] - b[:, 1], b[:, 0] - a[:, 0]], 1) / np.hypot(*(b - a).T)[:, None]   # normale à gauche

        def vote(d: float) -> np.ndarray:
            g, dr = (shapely.contains_xy(terre, *((a + b) / 2 + s * d * n).T) for s in (1, -1))
            return dr.astype(int) * ~g - g.astype(int) * ~dr   # +1 : terre à droite, pas à gauche, l'eau à gauche
        # Côté eau, méthode du serveur (Pytheas, pytheas/serveur/physique/contact.py:405-426, et _votes_polyligne) :
        # essai à ±EPAISSEUR_TEST du milieu ; indécis : essai au pas de la grille ; encore indécis : vote de la ligne.
        v, pas = vote(EPAISSEUR_TEST), vote(float(p))
        v = np.where(v != 0, v, np.where(pas != 0, pas, np.sign(pas.sum())))
        A += list(a); B += list(b); cotes += list(v); ids += [o["id_monde"]] * len(v)
    change = np.zeros(grille.forme, bool)
    cotes = np.array(cotes, int)
    if (cotes == 0).any():
        print(f"  faces de quai : {int((cotes == 0).sum())} segments sur {len(cotes)} au côté eau indécis (terre des deux "
              "côtés ou d'aucun, au segment et à la ligne), ignorés")
    if not len(cotes):
        return change
    carres = rasterio.features.rasterize([o["geometry"] for o in milieux.quais], (n0 - 1, n1 - 1), all_touched=True,
                                         transform=rasterio.Affine(p, 0, grille.boite[0] + p / 2, 0, -p,
                                                                   grille.boite[3] - p / 2)).astype(bool)
    coins = np.zeros(grille.forme, bool)
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
        coins[i:i + n0 - 1, j:j + n1 - 1] |= carres
    pm = np.float32(pm95)   # la grille lit l'eau sous la PM95 ; une maille terre ou eau ramenée à la PM95 y est sèche
    ii, jj = np.nonzero(coins & (z >= pm))
    x, y = grille.X[ii, jj], grille.Y[ii, jj]
    # Segment d'un nœud : le plus proche de ceux où il se projette (sans prolongement aux extrémités), à moins de deux pas.
    A, B = np.array(A), np.array(B)
    k, q = shapely.STRtree(shapely.linestrings(np.stack([A, B], 1))).query(shapely.points(x, y), "dwithin", 2.0 * p)
    d = B[q] - A[q]
    longueur = np.hypot(*d.T)
    t = ((x[k] - A[q, 0]) * d[:, 0] + (y[k] - A[q, 1]) * d[:, 1]) / longueur ** 2
    signe = (d[:, 0] * (y[k] - A[q, 1]) - d[:, 1] * (x[k] - A[q, 0])) / longueur   # > 0 : à gauche
    dans = (t >= 0.0) & (t <= 1.0)
    k, q, signe = k[dans], q[dans], signe[dans]
    ordre = np.lexsort((np.abs(signe), k))
    k, q, signe = k[ordre], q[ordre], signe[ordre]
    premier = np.unique(k, return_index=True)[1]
    k, q, signe = k[premier], q[premier], signe[premier]
    devant = (cotes[q] != 0) & (np.sign(signe) == cotes[q])
    k, q = k[devant], q[devant]
    # Garde : un nœud à plus d'une demi-maille dans la terre du maître n'est jamais abaissé (segment enfoui dans la terre
    # qui prend le vote de sa ligne, terre posée devant le bout d'une face).
    x, y = x[k], y[k]
    profond = shapely.contains_xy(terre, x, y) & (shapely.distance(shapely.points(x, y), terre.boundary) > p / 2)
    if profond.any():
        gardes = Counter(ids[i] for i in q[profond])
        print(f"  faces de quai : {int(profond.sum())} nœuds du côté eau à plus de {p / 2:g} m dans la terre du maître, "
              "laissés à terre : " + ", ".join(f"{f} ({n})" for f, n in sorted(gardes.items())))
    ii, jj = ii[k[~profond]], jj[k[~profond]]
    eau, avant = z < pm, z.copy()
    for i, j in zip(ii, jj):
        # Cote du pied : ESTIME, la plus profonde des mailles d'eau voisines (huit voisines, sinon couronne de 5 × 5).
        for r in (1, 2):
            v = avant[max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1][eau[max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1]]
            if len(v):
                z[i, j], change[i, j] = v.min(), True
                break
    # Contrôle de la garde : aucun nœud abaissé à plus d'une demi-maille dans la terre du maître (LNDARE_A, SLCONS_A).
    x, y = grille.X[change], grille.Y[change]
    profond = shapely.contains_xy(terre, x, y) & (shapely.distance(shapely.points(x, y), terre.boundary) > p / 2)
    ok(not profond.any(), f"faces de quai : aucun nœud abaissé à plus de {p / 2:g} m dans la terre du maître"
       + "".join(f" ; ({a:.1f}, {b:.1f})" for a, b in zip(x[profond][:10], y[profond][:10])))
    return change


def reservoirs(fiche: dict, grille: Grille, terre: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mailles à terre sous les réservoirs de la BD TOPO ([sources].bati, thème réservoir, centre dans le rectangle :
    ceux que bati.py lit, entrés ou non) et le sol de leur pourtour, médiane de z sur l'anneau ANNEAU_CUVE autour de
    l'emprise, à terre, hors de tout réservoir. Le MNT du LiDAR HD classe en sol le toit des cuves (passe Google Earth
    des bassins, 19/11/2026 : 33 cuves sur 58 de la CIM jusqu'à 25,7 m NM) ; ESTIME : sous une cuve, le sol est celui
    de sa cuvette de rétention, comme sous une dalle. Une maille touchée par l'emprise est sous la cuve : le MNT à 5 m
    mêle au sol le mur de la cuve dans toute maille qu'il traverse. Le sol posé n'y relève jamais le MNT (composer :
    le plus bas des deux) : une cuve basse, au niveau du sol ou en contrebas, ne passe pas sous le terrain
    (PDM-SILTNK-0145, 8 m², sommet 4,74 m NM : le pourtour à 4,79 m l'enterrait)."""
    from outils.monde_s57 import bati   # bati.py lit fonds.py : import à l'appel
    sous, sol = np.zeros(grille.forme, bool), np.full(grille.forme, np.nan, "float32")
    if "bati" not in fiche["sources"]:   # zone sans BD TOPO (seine_estuaire) : rien à poser
        return sous, sol
    formes = [o["geometry"] for o in bati.lire_source(SOURCES / fiche["sources"]["bati"], "reservoir",
                                                       shapely.box(*grille.boite))]
    if not formes:
        return sous, sol

    def touchees(g) -> np.ndarray:
        return rasterio.features.rasterize([g], grille.forme, transform=grille.transformation,
                                           all_touched=True).astype(bool)

    toutes = rasterio.features.rasterize(formes, grille.forme, transform=grille.transformation,
                                         all_touched=True).astype(bool)
    ecarts = []
    for g in formes:
        dessous = touchees(g) & terre
        anneau = grille.trame([g.buffer(ANNEAU_CUVE[1])]) & ~grille.trame([g.buffer(ANNEAU_CUVE[0])]) & terre & ~toutes
        if dessous.any() and anneau.any():
            sol[dessous], sous = float(np.median(z[anneau])), sous | dessous
            ecarts.append(float(z[dessous].max() - sol[dessous][0]))
    ecarts = np.array(ecarts)
    print(f"  réservoirs : {len(formes)} de la BD TOPO, {len(ecarts)} posés sur le sol de leur pourtour "
          f"({int(sous.sum())} mailles) ; MNT d'avant au-dessus de ce sol de plus de 2 m sous {int((ecarts > 2).sum())}, "
          f"de {ecarts.max(initial=0.0):.2f} m au plus")
    return sous, sol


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


def chenaux(fiche: dict, chemin: Path) -> list[dict]:
    """Fonds dragués d'après le relevé de la carte (carte_chenaux) : ses limites, la cote de sa mention, l'identifiant
    du fond dragué du maître qui correspond à l'étendue (aucun : identifiant neuf)."""
    zh, zh_carte, objets = fiche["niveaux"]["zh"], fiche["niveaux"]["zh_carte"], []
    # Étendue de la fiche dont la profondeur est estimée (`estime` : sa méthode) : marquée écart, son motif est la méthode.
    estimees = {c["id_monde"]: c["estime"] for c in fiche["fonds"]["carte"].get("chenaux", []) if "estime" in c}
    sondes = lire(chemin, "carte_sondes") if fiche["fonds"].get("sondes_dans_dragues") else []
    for c in lire(chemin, "carte_chenaux"):
        estime = c["tranche"] == 1   # champ nul : nan ; plan d'eau sans tirets ni lecture : coté par estime à la borne de sa tranche
        # [fonds].sondes_dans_dragues : DRVAL1, profondeur minimale de l'étendue, est la moins profonde de sa cote et
        # de ses sondes (S-57 : DRVAL1 = moindre profondeur ; un haut-fond sondé reste au fond, voir caler).
        hauts = [s["sonde"] + zh - zh_carte for s in sondes if c["geometry"].contains(s["geometry"])]
        objets.append({
            "geometry": c["geometry"], "id_monde": c["id_monde"], "OBJNAM": c["nom"],
            "DRVAL1": np.floor(min([zh - zh_carte + c["profondeur"], *hauts]) * 10.0 + 1e-6) / 10.0,
            "INFORM": f"Carte : {c['mention']}, sous le ZH réel ({zh_carte:+.2f} m NM) ; ZH du monde {zh:+.2f} m NM : "
                      f"{zh - zh_carte + c['profondeur']:.2f} m, arrondi au décimètre vers le haut-fond ; limites : "
                      + ("isobathes de la carte, en retrait du talus" if estime else "tirets de la carte"),
            "SORIND": c["SORIND"], "SORDAT": c["SORDAT"], "ecart": estime or c["id_monde"] in estimees,
            "ecart_motif": "cote estimée : plan d'eau sans lecture, borne profonde de sa tranche (§ 7.4.2)" if estime
            else estimees.get(c["id_monde"])})
    return objets


def caler(fiche: dict, grille: Grille, milieux: Milieux, chemin: Path, z: np.ndarray, dragues: list[dict]) -> np.ndarray:
    """Sous l'eau et sur l'estran, le fond du relevé de la carte (voir l'en-tête) ; z est modifié en place. Rend les
    mailles calées."""
    zh, zh_carte, pm95 = (fiche["niveaux"][c] for c in ("zh", "zh_carte", "pm95"))
    tranches, isobathes, sondes = (lire(chemin, t) for t in ("carte_tranches", "carte_isobathes", "carte_sondes"))
    bornes = sorted({o["VALDCO"] for o in isobathes})
    rang = np.full(grille.forme, -1)   # tranche de chaque maille : 0 estran (DRVAL1 nul), puis de borne en borne
    for o in tranches:
        rang[grille.trame([o["geometry"]])] = 0 if o["DRVAL1"] != o["DRVAL1"] else bornes.index(o["DRVAL1"]) + 1
    # Maille en eau isolée dont le centre tombe sur une limite du maître (aucune tranche ne la contient ; une à Port 2000,
    # au pied d'un quai, gardait le fond interpolé, 1,7 m au-dessus du ZH) : la moins profonde des tranches voisines.
    for i, j in zip(*np.nonzero(milieux.eau & (rang < 0))):
        coin = (slice(max(i - 1, 0), i + 2), slice(max(j - 1, 0), j + 2))
        v = rang[coin][milieux.eau[coin]]
        if len(v) > 1 and (v >= 0).sum() == len(v) - 1:
            rang[i, j] = v[v >= 0].min()
    ou = milieux.eau & (rang >= 0)
    # Aucune maille à la valeur même d'une isobathe : les dérivés y feraient passer la ligne par les centres de mailles.
    bas, haut = np.array([zh - pm95 - MARCHE, *bornes]) + MARCHE, np.array([*bornes, np.inf]) - MARCHE

    def semer(lignes) -> np.ndarray:
        return shapely.get_coordinates(shapely.segmentize(lignes, SEMIS))

    semis = [(semer(o["geometry"]), o["VALDCO"]) for o in isobathes]
    semis += [(semer(o["geometry"].boundary), o["DRVAL1"]) for o in dragues]
    semis += [(shapely.get_coordinates(s["geometry"]), s["sonde"] + zh - zh_carte) for i, s in enumerate(sondes) if i % TEMOIN]
    eau = sum(len(p) for p, _ in semis)   # au-delà : le trait de côte, pour l'estran seul
    solide = shapely.union_all([milieux.terre_maitre, *(o["geometry"] for o in milieux.cales)])
    semis.append((semer(shapely.union_all([o["geometry"].boundary for o in tranches if o["DRVAL1"] != o["DRVAL1"]])
                        .intersection(solide.buffer(1.0))), zh - pm95))
    rive = fiche["fonds"].get("rive_zero")   # clé de fiche (Seine aval) : hors estran, le fond descend au zéro à la rive
    if rive:   # sauf au droit d'un ouvrage porté au-dessus de l'eau ([[squelette.ouvrages]] à `terre`) : c'est le poste
        portes = {o.get("terre") for o in fiche.get("squelette", {}).get("ouvrages", [])}
        poste = shapely.union_all([o["geometry"] for o in milieux.terres if o["id_monde"] in portes]).buffer(RIVE_POSTE)
        semis.append((semer(shapely.union_all([o["geometry"].boundary for o in tranches if o["DRVAL1"] == o["DRVAL1"]])
                            .intersection(solide.buffer(1.0)).difference(poste)), 0.0))
    points, valeurs = np.concatenate([p for p, _ in semis]), np.concatenate([np.full(len(p), v) for p, v in semis])
    fond = np.full(grille.forme, np.nan)
    for k in range(len(bas)):
        ici, n = ou & (rang == k), eau if k and not rive else len(points)
        _, u = np.unique(points[:n].round(2), axis=0, return_index=True)   # un point par lieu : le premier semé
        triangles = matplotlib.tri.Triangulation(*points[u].T)
        # Triangles plats, nés des points alignés d'une limite droite au bord du semis : aucune maille n'y tombe, mais
        # selon le semis la recherche du triangle d'une maille s'arrêtait sur eux (« Triangulation is invalid »).
        a, b, c = (points[u][triangles.triangles[:, i]] for i in range(3))
        triangles.set_mask(np.abs((b - a)[:, 0] * (c - a)[:, 1] - (c - a)[:, 0] * (b - a)[:, 1]) < 2 * PLAT)
        fond[ici] = matplotlib.tri.LinearTriInterpolator(triangles, np.clip(valeurs[u], bas[k], haut[k]))(
            grille.X[ici], grille.Y[ici]).filled(np.nan)
    fond = np.clip(combler(fond, ou), bas[rang], haut[rang])
    if rive and dragues:   # au droit d'un appontement porté, l'eau hors des étendues est à la cote des fonds dragués (ESTIME,
        # côté profond, § 7.10.5 G) : une eau étroite derrière lui ne finit pas en pointe que les dérivés ne bornent pas
        pres = ou & (rang >= 1) & grille.trame([poste])
        fond[pres] = np.maximum(fond[pres], min(o["DRVAL1"] for o in dragues))
    if "estran_lidar" in fiche["fonds"]:   # clé de fiche (Seine aval) : sur l'estran de la carte, le LiDAR HD au-dessus de
        # cette cote NM (en dessous, il voit l'eau du jour du vol), dans la tranche de la carte
        sol = squelette.mosaique(SOURCES / fiche["sources"]["relief"], "mnt", grille.boite, grille.pas)[0] - fiche["niveaux"]["nm_ign69"]
        vu = ou & (rang == 0) & (sol > fiche["fonds"]["estran_lidar"])
        fond[vu] = np.clip(zh - sol[vu], bas[0], haut[0])
    if fiche["fonds"].get("mesure_tranche_ouverte"):   # clé de fiche : Antifer seule
        # Tranche la plus profonde : le fond mesuré, jamais moins profond que sa borne, à plus de MESURE_LOIN +
        # MESURE_FONDU de toute sonde de la carte ; la triangulation en deçà de MESURE_LOIN ; mêlés linéairement entre.
        ouverte = ou & (rang == len(bornes))
        loin = shapely.distance(shapely.points(grille.X[ouverte], grille.Y[ouverte]),
                                shapely.MultiPoint([s["geometry"] for s in sondes])) if sondes else np.inf
        p = np.clip((loin - MESURE_LOIN) / MESURE_FONDU, 0.0, 1.0)
        fond[ouverte] = (1.0 - p) * fond[ouverte] + p * np.maximum(zh - z[ouverte], bas[-1])
    # Épave, roche ou obstruction du maître : le fond n'est pas plus haut que sa cote (VALSOU, sous le ZH du monde).
    for o in (o for table in ("WRECKS_P", "OBSTRN_P", "UWTROC_P") for o in lire(chemin, table) if o["VALSOU"] == o["VALSOU"]):
        maille = rasterio.transform.rowcol(grille.transformation, o["geometry"].x, o["geometry"].y)
        if ou[maille] and fond[maille] < o["VALSOU"]:
            print(f"  {o['id_monde']} : cote {o['VALSOU']:+.2f} m sous le ZH, fond de la carte {fond[maille]:+.2f} m, abaissé "
                  "à sa cote")
            fond[maille] = o["VALSOU"] + MARCHE   # le MNT, en simple précision, ne la porte pas au bit près
    libre = ou & ~grille.trame([o["geometry"] for o in dragues])   # un fond dragué ne déborde pas de ses limites
    for _ in range(RECUL):
        b = np.pad(np.where(libre, fond, -np.inf), 1, constant_values=-np.inf)
        fond = np.where(libre, np.maximum.reduce([b[i:i + grille.forme[0], j:j + grille.forme[1]]
                                                  for i in range(3) for j in range(3)]), fond)
    for o in dragues:
        fond[grille.trame([o["geometry"]])] = o["DRVAL1"]
    if fiche["fonds"].get("sondes_dans_dragues"):   # clé de fiche : Seine, estuaire (décision d'ETDEL du 19/11/2026)
        # Les sondes de la carte priment dans le fond dragué : hauts-fonds et fosses restent, la cote de la mention ne vaut
        # qu'entre les sondes. Chaque sonde de l'étendue (témoins compris) est le sommet d'un cône de rayon R, la moitié
        # de la distance à la sonde de la carte la plus proche (les cônes ne se recouvrent pas) ; au-delà, la cote.
        cotes = {c["nom"]: np.floor((zh - zh_carte + c["profondeur"]) * 10.0 + 1e-6) / 10.0
                 for c in lire(chemin, "carte_chenaux")}
        tous = shapely.points([shapely.get_coordinates(s["geometry"])[0] for s in sondes]) if sondes else []
        for o in dragues:
            dedans, cote = grille.trame([o["geometry"]]), cotes[o["OBJNAM"]]
            fond[dedans] = cote
            for s, p in zip(sondes, tous):
                if not o["geometry"].contains(s["geometry"]):
                    continue
                d = shapely.distance(tous, p)
                rayon = 0.5 * d[d > 0].min()
                proche = dedans & (np.hypot(grille.X - p.x, grille.Y - p.y) < rayon)
                poids = 1.0 - np.hypot(grille.X[proche] - p.x, grille.Y[proche] - p.y) / rayon
                fond[proche] = cote + poids * (s["sonde"] + zh - zh_carte - cote)
    if "raccord_dragues" in fiche["fonds"] and dragues:   # pente du raccord (m par m) ; Seine, estuaire
        # Raccord aux fonds dragués (décision d'ETDEL du 20/11/2026) : l'étendue reste telle quelle jusqu'à sa limite ;
        # hors d'elle, le fond moins profond est creusé en pente douce jusqu'à la profondeur de la limite, jamais
        # comblé (un fond plus profond que la carte est admis, jamais un moins profond). Propagation du bord vers
        # l'extérieur, de maille en maille (huit voisines), dans l'eau seulement. Le raccord ne déplace aucune isobathe
        # de la carte : au-delà de RACCORD_LARGEUR de la limite, une maille reste dans sa tranche de la carte ; en deçà,
        # il y rejoint la borne profonde de la tranche, quitte à prendre une pente plus forte, listée (consigne du
        # 20/11/2026 : l'isobathe 5 m de la cellule s'écartait de 155 m de celle de la carte, qui suit la limite).
        pente, drague = fiche["fonds"]["raccord_dragues"], ou & grille.trame([o["geometry"] for o in dragues])
        dehors, n0, n1 = ou & ~drague, *grille.forme

        def propager(r: np.ndarray, cout: float) -> np.ndarray:
            while True:
                b = np.pad(r, 1, constant_values=-np.inf)
                v = np.maximum.reduce([b[1 + i:1 + i + n0, 1 + j:1 + j + n1] - grille.pas * np.hypot(i, j) * cout
                                       for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j])
                neuf = np.where(dehors, np.maximum(r, v), r)
                if np.array_equal(neuf, r):
                    return r
                r = neuf

        r = propager(np.where(drague, fond, -np.inf), pente)
        d = -propager(np.where(drague, 0.0, -np.inf), 1.0)   # distance à la limite, en chemin de mailles
        borne = haut[np.maximum(rang, 0)]   # borne profonde de la tranche de la carte, moins MARCHE
        bord = r + pente * d   # profondeur de l'étendue au point de départ
        plafond = np.where(np.isfinite(borne), borne + np.clip(1.0 - d / RACCORD_LARGEUR, 0.0, 1.0) * (bord - borne), np.inf)
        r = np.minimum(r, plafond)
        creuse = dehors & (r > fond)
        raide = creuse & (plafond < r + 1e-6) & (d < RACCORD_LARGEUR)
        print(f"  raccord aux fonds dragués, pente {pente:g} : {int(creuse.sum())} mailles creusées hors des étendues, "
              f"de {np.max(r[creuse] - fond[creuse]) if creuse.any() else 0:.2f} m au plus ; {int(raide.sum())} à pente plus "
              f"forte, bornées par la tranche de la carte (jusqu'à {np.max((bord - borne)[raide] / RACCORD_LARGEUR) if raide.any() else 0:.2f})")
        fond = np.where(creuse, r, fond)
    z[ou] = (zh - fond)[ou]
    return ou


def ecrire_dragues(chemin: Path, code: str, objets: list[dict]) -> None:
    """Remplace les fonds dragués du maître, sans toucher aux autres couches. Un objet garde son id_monde ; un
    nouveau prend le numéro et le FIDN qui suivent tous ceux déjà donnés, jamais réattribués. Une étendue nouvelle dont
    la fiche donne l'identifiant (qui n'est pas à la table ids) le garde, avec le FIDN qui suit ; un identifiant retiré
    (à la table ids, sans objet au maître) ne se redonne pas."""
    with sqlite3.connect(chemin) as base:
        avant = {i for (i,) in base.execute("SELECT id_monde FROM DRGARE_A")}
        base.execute("DELETE FROM DRGARE_A")
        base.execute("DELETE FROM sqlite_sequence WHERE name = 'DRGARE_A'")   # les fid repartent de 1 à chaque passe
        connus = dict(base.execute("SELECT id_monde, fidn FROM ids"))
    base.close()
    retires = {i for i in connus if i.startswith(f"{code}-DRGARE-")} - avant
    if redonnes := sorted(o["id_monde"] for o in objets if o.get("id_monde") in retires):
        raise ValueError(f"identifiants de fonds dragués retirés, redonnés par la fiche : {redonnes}")
    numero = max((int(i.rsplit("-", 1)[1]) for i in connus if i.startswith(f"{code}-DRGARE-")), default=0)
    nouveaux = [o for o in objets if not o.get("id_monde") or o["id_monde"] not in connus]
    for rang, o in enumerate(nouveaux, 1):
        o["id_monde"] = o.get("id_monde") or f"{code}-DRGARE-{numero + rang:04d}"
    lignes = {"DRGARE_A": objets, "ids": [{"id_monde": o["id_monde"], "fidn": max(connus.values(), default=0) + rang}
                                          for rang, o in enumerate(nouveaux, 1)]}
    for table, objets_table in lignes.items():
        if objets_table:
            ajouter(chemin, table, objets_table)


def ajouter(chemin: Path, table: str, objets: list[dict]) -> None:
    """Objets ajoutés à une table du maître : même écriture que gabarit.creer."""
    geometrie, champs = gabarit.SCHEMA[table]
    valeurs = {champ: [None if o.get(champ) != o.get(champ) else o.get(champ) for o in objets]
               for champ in champs}   # un champ nul relu en nan reste nul
    with gabarit.date_fixe():
        pyogrio.raw.write(
            chemin, shapely.to_wkb(np.array([o["geometry"] for o in objets], dtype=object)) if geometrie else None,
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
        bornes = [-1.0, *ISOBATHES[:-1], 15, ISOBATHES[-1], *(b for b in (25, 30) if b < sonde[eau].max())]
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
        echelle = min(-25.0, np.floor(cote.min())), max(10.0, np.ceil(cote.max()))   # fonds et falaises
        axe.fill_between(s, cote, echelle[0], color="0.75", step="mid")
        axe.fill_between(s, np.minimum(cote, pm95), pm95, where=cote < pm95, color="lightblue", step="mid", alpha=0.5)
        for niveau, libelle in ((pm95, "PM coef. 95"), (0.0, "NM"), (zh, "ZH")):
            axe.axhline(niveau, color="b", lw=0.5)
            axe.annotate(f"{libelle} {niveau:+.2f}", (0.0, niveau), fontsize=7, color="b")
        droite = axe.secondary_yaxis("right", functions=(lambda c: zh - c, lambda p: zh - p))
        droite.set_ylabel("profondeur sous le ZH (m)")
        axe.set(title=f"{nom} — de ({a[0]:.0f}, {a[1]:.0f}) à ({b[0]:.0f}, {b[1]:.0f})", ylim=echelle,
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

    # Relevé de la carte : paliers par tranche, hors des fonds dragués ; puis sondes (témoins : hors
    # de l'interpolation). Un fond que borde seule une isobathe, sans sonde, reste au niveau de cette isobathe : ce
    # palier-là est compté à part.
    libre = m.eau & ~grille.trame([o["geometry"] for o in dragues])
    tranches, pires = lire(chemin, "carte_tranches"), []
    for bas in sorted({o["DRVAL1"] for o in tranches if o["DRVAL1"] == o["DRVAL1"]} | {-np.inf}):
        dans = [o for o in tranches if o["DRVAL1"] == bas or (bas == -np.inf and o["DRVAL1"] != o["DRVAL1"])]
        fond = np.round(zh - z[libre & grille.trame([o["geometry"] for o in dans])].astype(float), 2)
        valeurs, nombres = np.unique(fond, return_counts=True)
        bornes = np.isin(valeurs, np.round([bas + MARCHE, dans[0]["DRVAL2"] - MARCHE], 2))
        pires.append(nombres[~bornes].max() / len(fond) if len(fond) >= PALIER_MIN else 0.0)   # petite tranche : listée seulement
        print(f"  tranche {'estran' if bas == -np.inf else f'à partir de {bas:g} m'} : {len(fond)} mailles hors des fonds "
              f"dragués, {100.0 * nombres[bornes].sum() / len(fond):.1f} % au niveau d'une isobathe qui la borne ; autre "
              f"valeur la plus fréquente {valeurs[~bornes][nombres[~bornes].argmax()]:.2f} m, {100.0 * pires[-1]:.1f} %")
    ok(max(pires) <= PALIER, f"paliers : hors du niveau des isobathes, aucune valeur (au centimètre) ne tient plus de "
       f"{PALIER:.0%} des mailles d'une tranche de la carte, hors des fonds dragués")
    sondes = lire(chemin, "carte_sondes")
    ecarts = np.array([float(fiche["niveaux"]["zh_carte"] - z[rasterio.transform.rowcol(
        grille.transformation, s["geometry"].x, s["geometry"].y)]) - s["sonde"] for s in sondes])
    temoin = np.arange(len(sondes)) % TEMOIN == 0
    drague = shapely.union_all([o["geometry"] for o in dragues]).buffer(grille.pas)   # la cote du fond dragué y prime
    for s, ecart, t in zip(sondes, ecarts, temoin):
        if t or abs(ecart) > 1.0:
            print(f"  sonde {'témoin' if t else 'employée'} {s['sonde']:5.1f} en ({s['geometry'].x:.0f}, "
                  f"{s['geometry'].y:.0f}) : monde {s['sonde'] + ecart:5.1f} m sous le ZH de la carte, écart {ecart:+.1f}"
                  + (" (dans un fond dragué)" if drague.contains(s["geometry"]) else ""))
    for nom, lot in (("témoins, hors de l'interpolation", temoin), ("employées", ~temoin)):
        if not lot.any():   # carte sans sonde (Seine aval)
            continue
        e = np.abs(ecarts[lot])
        print(f"  {lot.sum()} sondes {nom} : écart médian {np.median(ecarts[lot]):+.2f} m, en valeur absolue médian "
              f"{np.median(e):.2f} m, 90 % sous {np.quantile(e, 0.9):.2f} m, maximal {e.max():.2f} m")

    # Seul passe au-dessus de l'estran le bout d'un ponton qui tient à un ouvrage : sa passerelle.
    solide = shapely.union_all([m.terre_maitre, *(o["geometry"] for o in m.cales)])
    pontons, passerelles, echoues = lire(chemin, "PONTON_L"), 0, []
    for o in pontons:
        sec = profil(grille, z, o["geometry"])[1] > zh
        tient = [shapely.Point(b).distance(solide) < PIED for b in shapely.get_coordinates(o["geometry"])[[0, -1]]]
        n = sec.sum()
        passerelles += bool(n)
        if n and not ((tient[0] and sec[:n].all()) or (tient[1] and sec[-n:].all())):
            echoues.append(o["id_monde"])
    ok(not echoues, f"{len(pontons)} pontons, aucun au-dessus d'un fond plus haut que le ZH, hors le bout de "
       f"{passerelles} d'entre eux qui tient à un ouvrage (passerelle)" if not echoues else
       f"pontons au-dessus d'un fond plus haut que le ZH : {echoues}")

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
    ecarts = ecarts_au_gel(zone, gel, GELEES, chemin)
    ok(not ecarts, f"squelette inchangé depuis {gel}, hors les écarts admis listés ci-dessus : objets, géométries, "
       f"cotes et attributs de {len(GELEES)} couches ({', '.join(GELEES)}), et identifiants" if not ecarts else
       f"squelette changé depuis {gel} : {len(ecarts)} écarts sur {len({e[0] for e in ecarts})} objets, listés ci-dessus")


def meme_trace(a: bytes, b: bytes) -> bool:
    """Deux géométries du maître (WKB) de même tracé à sa précision près (squelette.PRECISION, 1 cm) : seuls des
    sommets alignés y diffèrent, ceux qu'une limite de fond dragué pose sur un quai (releve_carte.poser_sommets)."""
    a, b = (g.boundary if g.geom_type.endswith("Polygon") else g for g in shapely.from_wkb([a, b]))
    return shapely.hausdorff_distance(a, b) <= 0.01


def ecarts_au_gel(zone: str, gel: str, tables: tuple, chemin: Path, admis=lambda objet, champ: False) -> list[tuple]:
    """Écarts du maître au repère git `gel`, listés un par un : (objet, champ, avant, après) sur ces tables, et tout
    identifiant du repère dont le FIDN a changé. Une géométrie de même tracé (meme_trace) n'est pas un écart ; comptée. Un champ ajouté au gabarit depuis le gel, nul partout, n'est pas un
    écart. `admis(objet, champ)` : écarts qu'un étage postérieur au gel fait à dessein, listés comme tels et non
    rendus ; de même l'entrée au maître d'un objet que la fiche déclare admis après les gels ([gels.admis] : id_monde
    et l'ordre qui l'admet), et elle seule : tout autre écart sur cet objet est rendu, sauf celui d'un champ que la
    fiche admet de même (clé « id_monde | champ »)."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    ordres = fiche.get("gels", {}).get("admis", {})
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

        ecarts, alignes = [], []
        for table in tables:
            avant, apres = contenu(ancien, table), contenu(chemin, table)
            ecarts += [(i, "objet", "présent" if i in avant else "absent", "présent" if i in apres else "absent")
                       for i in sorted(avant.keys() ^ apres.keys())]
            for i in sorted(avant.keys() & apres.keys()):
                for c in avant[i] | apres[i]:
                    if avant[i].get(c) == apres[i].get(c):
                        continue
                    if c == "geometry" and meme_trace(avant[i][c], apres[i][c]):
                        alignes.append(i)
                    else:
                        ecarts.append((i, c, *("…" if c == "geometry" else v.get(c) for v in (avant[i], apres[i]))))
        if alignes:
            print(f"  {len(alignes)} géométries à sommets alignés ajoutés depuis {gel}, tracé inchangé à 1 cm : "
                  + ", ".join(alignes))
        avant, apres = (dict(zip(*(c.tolist() for c in pyogrio.raw.read(f, layer="ids")[3])))   # id_monde : fidn
                        for f in (ancien, chemin))
        ecarts += [(i, "fidn", n, apres.get(i)) for i, n in avant.items() if apres.get(i) != n]
    rendus = []
    for ecart in ecarts:
        ordre = ordres.get(ecart[0] if ecart[1:] == ("objet", "absent", "présent") else f"{ecart[0]} | {ecart[1]}")
        print(f"  écart au gel{f' (admis : {ordre})' if ordre else ' (admis)' if admis(*ecart[:2]) else ''} : "
              + "{} | {} | {} → {}".format(*ecart))
        rendus += [] if ordre or admis(*ecart[:2]) else [ecart]
    return rendus


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait les fonds dragués du maître depuis le relevé de la carte : les corrections sont "
                              "perdues, les identifiants gardés")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    chemin, zh = MAITRES / arguments.zone / "maitre.gpkg", fiche["niveaux"]["zh"]
    grille = Grille(fiche)
    milieux = Milieux(fiche, grille, chemin)
    z, origine = composer(fiche, grille, milieux)
    if arguments.ecraser or not lire(chemin, "DRGARE_A"):
        ecrire_dragues(chemin, fiche["zone"]["code"], chenaux(fiche, chemin))
        from outils.monde_s57.navigation import refaire_a_neuf   # import tardif : navigation importe ce module
        refaire_a_neuf(chemin)   # octets indépendants du fichier de départ (comme terre.py)
        print(f"Fonds dragués écrits : {chemin}")
    else:
        print(f"Fonds dragués du maître gardés tels quels : {chemin} (--ecraser pour les refaire)")
    dragues = lire(chemin, "DRGARE_A")
    origine[caler(fiche, grille, milieux, chemin, z, dragues)] = CARTE
    for o in dragues:
        origine[grille.trame([o["geometry"]])] = DRAGUE
        print(f"  {o['id_monde']} : {o['geometry'].area / 1e4:.2f} ha, DRVAL1 {o['DRVAL1']:.1f} m — {o['OBJNAM']} — "
              f"{o['INFORM']}")
    devant = devant_quais(grille, milieux, z, fiche["niveaux"]["pm95"])
    origine[devant] = OUVRAGE   # cote du pied de la face de quai : plus « terre sans cote » au contrôle du trait de côte
    print(f"  faces de quai, lecture étroite : {int(devant.sum())} nœuds devant les faces passés au pied")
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
