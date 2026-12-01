# ETDEL © 2026 — base, fonds : MNT de base terre-mer d'une fenêtre (RGE ALTI, MNT de façade au NM)
"""Base d'une fenêtre (docs/30_monde.md, § 7.5.1 ; § 7.6.4), étape du MNT, d'après config/zones/<zone>.toml :

    python -m outils.monde_socle.base_fonds [--zone <zone>]      (défaut : base, la baie de Seine)

Écrit maitres/<zone>/mnt_maitre.tif (m au-dessus du niveau moyen, float32, rectangle [emprise] et pas [mnt] de la
fiche, sans trou, comme les MNT maîtres des patchs, outils/monde_s57/fonds.py), donne les mesures de l'étape, fait les
aperçus (build/apercus/<zone>/mnt*.png), puis les contrôles. Deux exécutions donnent les mêmes octets : le MNT n'est
pas versionné, son empreinte SHA-256 est dans la fiche ([mnt].empreinte) et l'outil s'arrête s'il en diffère ; sans
elle, il la donne, à reporter dans la fiche.

Terre et mer : la terre du maître (LNDARE_A, base_terre.py) dans la fenêtre ; dans le liseré du rectangle hors de la
fenêtre, la terre du trait de côte OSM refaite sur le rectangle par les mêmes fonctions (base_terre.lire_cote,
squelette.terre_mer), moins l'eau du fleuve si la fiche porte [eau].seine (base_terre.eau_de). Une maille est de terre
si son centre y est. « Mer » ci-dessous : toute maille d'eau, fleuve compris.
- Terre : RGE ALTI ([sources].relief, un dossier ou une liste ; dalles de 5 m, ou de 25 m recopiées en pixels de 5 m),
  moyenne des altitudes de 5 m dont le centre tombe dans la maille de 25 m
  (rééchantillonnage « average » de GDAL, lu par blocs de BLOC mailles), moins le niveau moyen en IGN69 au point. Ce
  niveau est interpolé entre les sites des RAM rattachés à l'IGN69 ([sources].ram, ZH_Ref + NM) à moins de RAYON_RAM
  de la fenêtre, par l'inverse du carré de la distance : il redonne la valeur de chaque site. Terre anglaise
  ([sources].relief_odn) : OS Terrain 50 en ODN, moins le niveau moyen en ODN des marégraphes de [sources].nm_odn ;
  avec un RGE ALTI ([sources].relief non vide), seulement sur les mailles de terre où le RGE ALTI n'a pas de valeur.
  Fenêtre frontalière ([mnt].relief_secours) : RGE ALTI dans les surfaces OSM nommées seulement, Copernicus GLO-30
  ailleurs, plus un décalage mesuré vers l'IGN69 (question 57).
- Mer : MNT de façade du SHOM rapporté au niveau moyen ([sources].large), zéro du monde (§ 7.3.4), en bilinéaire ; il
  couvre la Seine jusqu'à Rouen (fonds du fleuve). Au-delà de lui, [sources].large_secours (EMODnet, au ZH du lieu).
- Rivières à marée et biefs de la fiche ([eau].rivieres, [eau].biefs) : Litto3D du SHOM et de l'IGN, à défaut prolongé
  depuis la même rivière, ou fond du bief au niveau tenu moins le mouillage (fonds_rivieres).
- Sans donnée : comblé depuis les mailles connues du même milieu (fonds.combler). Puis le trait de côte passe à la PM
  du coefficient 95 du lieu (maree/PM95.f32, § 7.6.4) : terre relevée à elle, eau rabaissée à elle.
- Chenal balisé d'un port simulé que le fond mesuré ferme à la BM ([[fonds.chenaux]] de la fiche : nom, axe
  [[longitude, latitude]] WGS84 d'après le balisage, largeur en m, profondeur publiée en m sous le ZH du lieu, source
  citée ; tracé et largeur ESTIME dits dans la fiche) : « impose au fond la profondeur publiée le long du chenal
  balisé » (ETDEL, 26/11/2026, § 7.10.5). Sur les mailles d'eau à moins d'une demi-largeur de l'axe, fond = le plus
  profond du fond mesuré et de ZH du lieu − profondeur publiée : jamais plus profond que le publié, une fosse plus
  profonde gardée ; ni quai ni ouvrage (fonds_chenaux).
"""

import argparse
import csv
import io
import hashlib
import math
import sqlite3
import time
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402
import matplotlib.tri   # noqa: E402
import numpy as np   # noqa: E402
import rasterio   # noqa: E402
import rasterio.fill   # noqa: E402
import rasterio.merge   # noqa: E402
import rasterio.transform   # noqa: E402
import rasterio.warp   # noqa: E402
import rasterio.windows   # noqa: E402
import shapely   # noqa: E402
from matplotlib.colors import BoundaryNorm, LightSource, ListedColormap   # noqa: E402
from PIL import Image   # noqa: E402

from maree.evaluation import surface   # noqa: E402
from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES   # noqa: E402
from outils.monde_s57 import gabarit, releve_carte   # noqa: E402
from outils.monde_s57.fonds import TEMOIN, Grille, combler, epaisseur, lire, profil   # noqa: E402
from outils.monde_s57.maitre_essai import TOLERANCE_LIMITE, ok   # noqa: E402
from outils.monde_socle import base_terre   # noqa: E402
from pytheas.commun import geo   # noqa: E402

BLOC = 400            # mailles (10 km) : relief moyenné par blocs, les dalles de 5 m lues sur le bloc et MARGE autour
MARGE = 50.0          # m : ESTIME, deux mailles ; plus que le débord d'une maille tournée de la convergence (< 2°)
CARTE_SOUS = 5           # pixels de la carte par côté de maille (5 m, le pas du MNT maître) ; tranche à la majorité
CARTE_NIVEAU_MIN = 14    # niveau des dalles le plus grossier pris en secours (6 m par pixel au sol, sous la maille)
MARCHE_CARTE = 0.01      # m : comme fonds.MARCHE, aucune maille à la valeur même d'une isobathe
SECTION = 25             # mailles : ESTIME, la section mesurée la plus proche d'une maille de rivière sans mesure : la
#                          largeur du lit de l'Orne maritime (5 mailles) sur 5 rangs ; sa médiane écarte les berges
DEMI_TOUR = math.pi * 6378137.0   # m : demi-circonférence de la sphère des dalles (EPSG:3857), comme carte_mbtiles
LISIERE_L3D = -1000.0  # m : sans-donnée du Litto3D (−99999) ; aucune valeur entre −1000 et −50 m dans les dalles lues
LISIERE = -20.0       # m : RGE ALTI, valeurs mêlées au sans-donnée au bord de la donnée (jusqu'à −1000 m, mesuré)
#                       retirées en dessous, puis le pixel du bord (fonds.sources, même règle, appliquée ici à 5 m)
RAYON_RAM = 20000.0   # m : ESTIME ; sites des RAM au plus à cette distance de la fenêtre (Fécamp à 1 km, Arromanches à
#                       16 km ; Port-en-Bessin, 26 km, n'y entre pas)
RAYON_SECOURS = 32    # pixels du fond de secours (1/960°, 116 m sur une latitude, 73 m sur une longitude à 51° N) : ESTIME,
#                       portée du comblage de ses trous ; au-delà, le comblage à la maille (mesure : journal comblage)
COMBLE_MAX = (0.01, 0.01)   # part ESTIME des mailles de terre, de mer comblées au-delà de laquelle l'outil s'arrête ;
#                             mesuré : voir le rapport monde_base_mnt (bassins fermés et fleuve à terre, bord en mer) ;
#                             une fiche peut donner les siennes ([mnt].comble_max : fenêtre dont l'eau est un fleuve étroit)
TOLERANCE_POINT = 1.5  # m : ESTIME ; pente lue dans la dalle autour des points (≤ 2,4 m sur 30 m) × demi-diagonale de
#                        maille (18 m)
# Points connus : latitude, longitude, altitude NGF-IGN69 du pixel de 5 m du RGE ALTI qui les contient (lue dans la dalle
# le 15/11/2026) ; positions : la tâche (la Hève), OSM way/639465707 (chapelle Notre-Dame de la Garde, falaise d'Amont),
# OSM node/8842570991 (Riva Bella, plage d'Ouistreham). Points, profils et patchs comparés de la baie de Seine ; une
# autre fenêtre donne les siens dans [relecture] de sa fiche, ou n'en a pas (base_terre.relecture).
POINTS = {"plateau de la Hève": (49.5120, 0.0689, 97.93), "falaise d'Amont, Étretat": (49.71107, 0.20549, 71.14),
          "plage d'Ouistreham (Riva-Bella)": (49.28829, -0.25793, 6.06)}
# Profils terre-mer (latitude, longitude), de la mer vers la terre ; tracés ESTIME, choisis sur la carte.
PROFILS = {"falaise du pays de Caux, au Nord d'Antifer": ((49.695, 0.10), (49.695, 0.24)),
           "plage de la côte de Nacre, Luc-sur-Mer": ((49.40, -0.355), (49.29, -0.355)),
           "travers de l'estuaire, du Havre à Honfleur": ((49.48, 0.18), (49.40, 0.18))}
PATCHS = ("le_havre", "port_2000")   # MNT maîtres comparés au MNT de base (tâche monde_base_mnt)
ISOBATHES = (0, 2, 5, 10, 20, 30)   # m sous le ZH du lieu (tâche monde_base_mnt)
ORIGINES = ("RGE ALTI", "MNT de façade", "comblé terre", "comblé mer", "relevé à la PM95", "rabaissé à la PM95",
            "rivière, Litto3D", "rivière comblée", "bief", "rivière, carte du SHOM", "mer, tranche de la carte du SHOM",
            "Copernicus GLO-30")


def sites_ram(fiche: dict, emprise, rattaches: bool) -> list[dict]:
    """Sites des RAM à moins de RAYON_RAM de la fenêtre : rattachés à l'IGN69 (niveau moyen en IGN69 : ZH_Ref + NM) ou,
    sinon, ceux qui donnent NM et PBMA ; x, y en Lambert Manche."""
    with open(SOURCES / fiche["sources"]["ram"], encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f, delimiter="\t"))
    sites = []
    for s in lignes:
        if not (s["NM"] and s["PBMA"]) or (rattaches and not (s["ZH_Ref"] and s["REFERENCE"] == "IGN69")):
            continue
        x, y = (float(v[0]) for v in geo.geo_vers_monde(np.array([float(s["LATITUDE"])]),
                                                         np.array([float(s["LONGITUDE"])])))
        if shapely.distance(shapely.Point(x, y), emprise) <= RAYON_RAM:
            sites.append(s | {"x": x, "y": y, "nm_ign69": float(s["ZH_Ref"] or "nan") + float(s["NM"])})
    return sites


def niveau_moyen(sites: list[dict], x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Altitude IGN69 du niveau moyen. ESTIME : inverse du carré de la distance entre les sites rattachés des RAM, qui
    redonne exactement chaque site ; sans autre source d'une surface du niveau moyen en IGN69 sur la fenêtre."""
    somme = total = 0.0
    for s in sites:
        poids = 1.0 / np.maximum((x - s["x"]) ** 2 + (y - s["y"]) ** 2, 1e-6)   # 1 mm du site : sa valeur
        somme, total = somme + poids * s["nm_ign69"], total + poids
    return somme / total


def dossiers_relief(fiche: dict) -> list:
    relief = fiche["sources"]["relief"]
    return [SOURCES / d for d in ([relief] if isinstance(relief, str) else relief)]


def tolerance(fiche: dict) -> float:
    """Erreur admise du transformateur de GDAL, en pixels de la source. [mnt].transformateur_exact : 0, transformateur
    exact, deux fenêtres voisines donnent les mêmes mailles au bit près (mesuré à Bessin : journal monde_base_bessin,
    § 3.2) ; sinon la valeur par défaut de rasterio (0,125), celle des MNT de base et base_bessin, gardés tels quels."""
    return 0.0 if fiche["mnt"].get("transformateur_exact") else 0.125


def relief(fiche: dict, grille: Grille, emprise) -> tuple[np.ndarray, np.ndarray]:
    """RGE ALTI en m NGF-IGN69 sur les mailles (nan sans donnée), moyenne des pixels de 5 m, bloc par bloc ; puis, si la
    fiche le dit, le secours d'une fenêtre frontalière (relief_secours). Rend aussi les mailles prises au secours."""
    z = relief_rge_alti(fiche, grille)
    s = fiche["mnt"].get("relief_secours")
    if not s:
        return z, np.zeros(grille.forme, bool)
    # Fenêtre frontalière (base_flandre, question 57) : le WMS du RGE ALTI rend aussi des altitudes hors de France, de
    # provenance non dite ; elles sont écartées hors des surfaces OSM de s["dans"] (départements), où le Copernicus GLO-30
    # (s["fichiers"], modèle de surface, EGM2008) prend la place, plus s["ign69"] (décalage mesuré, dit dans la fiche).
    pays = shapely.union_all([g for _, g in base_terre.lire(fiche, emprise, "multipolygons", "osm_id IN ({})".format(
        ", ".join(f"'{c.split('/')[1]}'" for c in s["dans"])))])
    z = np.where(grille.trame([base_terre.en_lambert(pays)]), z, np.nan)
    o, su, e, n = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:4326", *grille.boite)
    source, transformation = rasterio.merge.merge([SOURCES / p for p in s["fichiers"]],
                                                  bounds=(o - 0.01, su - 0.01, e + 0.01, n + 0.01))
    glo = np.full(grille.forme, np.nan, "float32")
    rasterio.warp.reproject(source[0].astype("float32"), glo, src_transform=transformation, src_crs="EPSG:4326",
                            dst_transform=grille.transformation, dst_crs=gabarit.scr(), dst_nodata=np.nan,
                            resampling=rasterio.warp.Resampling.average, tolerance=tolerance(fiche))
    pris = np.isnan(z) & np.isfinite(glo)
    print(f"  relief de secours (Copernicus GLO-30 + {s['ign69']:+.2f} m) : {pris.sum()} mailles du rectangle, terre et mer, "
          f"hors des surfaces {', '.join(s['dans'])} ou sans RGE ALTI (pris à terre seulement)")
    return np.where(pris, glo + s["ign69"], z).astype("float32"), pris


def relief_rge_alti(fiche: dict, grille: Grille) -> np.ndarray:
    """RGE ALTI en m NGF-IGN69 sur les mailles (nan sans donnée), moyenne des pixels de 5 m, bloc par bloc."""
    dalles = sorted(p for d in dossiers_relief(fiche) for p in d.glob("*.bil"))
    z = np.full(grille.forme, np.nan, "float32")
    for i in range(0, grille.forme[0], BLOC):
        for j in range(0, grille.forme[1], BLOC):
            fenetre = rasterio.windows.Window(j, i, min(BLOC, grille.forme[1] - j), min(BLOC, grille.forme[0] - i))
            o, s, e, n = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:2154",
                                                        *rasterio.windows.bounds(fenetre, grille.transformation))
            bornes = (5 * np.floor((o - MARGE) / 5), 5 * np.floor((s - MARGE) / 5),   # calées sur les pixels des dalles
                      5 * np.ceil((e + MARGE) / 5), 5 * np.ceil((n + MARGE) / 5))
            # Pixels de 5 m quelle que soit la dalle : une dalle de 25 m (ign_rge_alti_manche_25m) y est recopiée, chaque
            # pixel en 5 × 5 (calée sur le même réseau de 5 m) ; sans res, merge prendrait celui de la première dalle.
            source, transformation = rasterio.merge.merge(dalles, bounds=bornes, res=5.0, nodata=-99999.0)
            source = np.where(source[0] > LISIERE, source[0], np.nan)
            source = np.where(epaisseur(np.isfinite(source), 2) == 2, source, np.nan)
            bloc = np.full((fenetre.height, fenetre.width), np.nan, "float32")
            rasterio.warp.reproject(source, bloc, src_transform=transformation, src_crs="EPSG:2154", src_nodata=np.nan,
                                    dst_transform=rasterio.windows.transform(fenetre, grille.transformation),
                                    dst_crs=gabarit.scr(), dst_nodata=np.nan, resampling=rasterio.warp.Resampling.average,
                                    tolerance=tolerance(fiche))
            z[fenetre.toslices()] = bloc
    return z


def relief_odn(fiche: dict, grille: Grille) -> np.ndarray:
    """Terre anglaise ([sources].relief_odn) : OS Terrain 50 (dalles ASCII de 50 m dans leur zip, British National Grid
    EPSG:27700, m ODN), en bilinéaire (source plus grossière que la maille), moins le niveau moyen en ODN au point,
    interpolé comme les RAM (niveau_moyen) entre les marégraphes de [sources].nm_odn ; nan hors des dalles."""
    dalles = [rasterio.open(f"/vsizip/{SOURCES / d}/{Path(d).name.split('_')[0].upper()}.asc") for d in fiche["sources"]["relief_odn"]]
    source, transformation = rasterio.merge.merge(dalles, nodata=-99999.0)
    for d in dalles:
        d.close()
    z = np.full(grille.forme, np.nan, "float32")
    rasterio.warp.reproject(np.where(source[0] > -99999.0, source[0], np.nan), z, src_transform=transformation,
                            src_crs="EPSG:27700", src_nodata=np.nan, dst_transform=grille.transformation,
                            dst_crs=gabarit.scr(), dst_nodata=np.nan, resampling=rasterio.warp.Resampling.bilinear,
                            tolerance=tolerance(fiche))
    sites = [{"x": x, "y": y, "nm_ign69": s["nm"]} for s in fiche["sources"]["nm_odn"]   # clé de niveau_moyen
             for x, y in [(float(v[0]) for v in geo.geo_vers_monde(np.array([s["lat"]]), np.array([s["lon"]])))]]
    nm = niveau_moyen(sites, grille.X, grille.Y)
    print(f"Niveau moyen en ODN (ESTIME, inverse du carré de la distance) depuis {len(sites)} marégraphes : "
          + ", ".join(f"{s['site']} {s['nm']:+.2f}" for s in fiche["sources"]["nm_odn"])
          + f" ; sur la terre de {nm[np.isfinite(z)].min():+.3f} à {nm[np.isfinite(z)].max():+.3f} m")
    return z - nm


def facade(chemin, boite) -> tuple[np.ndarray, rasterio.Affine]:
    """Grille ASCII du MNT de façade (degrés WGS84) lue sur la boîte Lambert Manche et 0,005° autour ; nan sans donnée."""
    ouest, sud, est, nord = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:4326", *boite)
    with rasterio.open(SOURCES / chemin) as f:
        fenetre = rasterio.windows.from_bounds(ouest - 0.005, sud - 0.005, est + 0.005, nord + 0.005,
                                               f.transform).round_offsets().round_lengths()
        valeurs = f.read(1, window=fenetre).astype("float32")
        return np.where(valeurs < -9999.0, np.nan, valeurs), f.window_transform(fenetre)


def litto3d(fiche: dict, grille: Grille, masque: np.ndarray) -> np.ndarray:
    """Litto3D, partie maritime ([sources].litto3d : dalles de 1 km du MNT de 5 m, Lambert-93, m IGN69, levé lidar
    bathymétrique du SHOM S201700400 mis en grille par le SHOM et l'IGN), moyenne des pixels de 5 m qui tombent dans
    chaque maille de 25 m du masque (« average » de GDAL, comme le relief) ; nan ailleurs et sans donnée."""
    z = np.full(grille.forme, np.nan, "float32")
    lignes, colonnes = np.nonzero(masque)
    if not lignes.size or "litto3d" not in fiche["sources"]:
        return z
    fenetre = rasterio.windows.Window(colonnes.min(), lignes.min(), colonnes.max() - colonnes.min() + 1,
                                      lignes.max() - lignes.min() + 1)
    o, s, e, n = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:2154",
                                                *rasterio.windows.bounds(fenetre, grille.transformation))
    o, s, e, n = o - MARGE, s - MARGE, e + MARGE, n + MARGE
    dalles = []
    for chemin in sorted((SOURCES / fiche["sources"]["litto3d"]).glob("*/*/MNT5m/*.asc")):
        with rasterio.open(chemin) as f:
            b = f.bounds
        if b.left < e and b.right > o and b.bottom < n and b.top > s:
            dalles.append(chemin)
    if not dalles:
        return z
    source, transformation = rasterio.merge.merge(dalles, bounds=(o, s, e, n), nodata=-99999.0)
    source = np.where(source[0] > LISIERE_L3D, source[0], np.nan).astype("float32")
    bloc = np.full((fenetre.height, fenetre.width), np.nan, "float32")
    rasterio.warp.reproject(source, bloc, src_transform=transformation, src_crs="EPSG:2154", src_nodata=np.nan,
                            dst_transform=rasterio.windows.transform(fenetre, grille.transformation),
                            dst_crs=gabarit.scr(), dst_nodata=np.nan, resampling=rasterio.warp.Resampling.average,
                            tolerance=tolerance(fiche))
    z[fenetre.toslices()] = bloc
    return np.where(masque, z, np.nan)


def combler_pixels(source: np.ndarray) -> np.ndarray:
    """Trous d'un fond de secours comblés sur ses propres pixels, à RAYON_SECOURS au plus (fillnodata de GDAL borné) : la
    valeur d'un pixel ne dépend que des pixels à moins du rayon, donc ni du rectangle de la fenêtre ni de l'étendue de
    l'extrait (deux extraits égaux au bit sur leur recouvrement comblent de même ; essai test_base_fonds). Trous hors de
    portée : nan."""
    connu = np.isfinite(source)
    rempli, atteint = (rasterio.fill.fillnodata(np.where(connu, v, 0.0).astype("float32"), mask=connu,
                                                max_search_distance=float(RAYON_SECOURS), smoothing_iterations=0)
                       for v in (source, 1.0))
    return np.where(connu | (atteint != 0.0), rempli, np.nan).astype("float32")


def combler_local(z: np.ndarray, milieu: np.ndarray) -> np.ndarray:
    """fonds.combler sur le seul rectangle des mailles du milieu (et deux mailles autour) : ses sources sont toutes dans
    le milieu, donc dans le rectangle ; sur toute la grille de la fenêtre, huit rivières prenaient 25 minutes."""
    lignes, colonnes = np.nonzero(milieu)
    if not lignes.size:
        return z
    r = (slice(max(lignes.min() - 2, 0), lignes.max() + 3), slice(max(colonnes.min() - 2, 0), colonnes.max() + 3))
    sortie = z.copy()
    sortie[r] = combler(z[r], milieu[r])
    return sortie


def carte_tranches(c: dict, grille: Grille, masque: np.ndarray) -> np.ndarray:
    """Tranche de la carte du SHOM (MBTiles de la collection d'ETDEL, c["mbtiles"] sous sources/, lu sans rien écrire) sur
    chaque maille de 25 m du masque : 0 estran, 1 de 0 à 5 m, 2 de 5 à 10 m, 3 au-delà (blanc) ; −1 sans carte ou sans
    teinte. La carte est prise au niveau c["niveau"] et, là où ses dalles manquent, aux niveaux au-dessous jusqu'à
    CARTE_NIVEAU_MIN (secours ; c["secours_min"] le borne : une carte à plus petite échelle peut teinter une rivière
    étroite en bleu sans dire sa profondeur) ; ramenée en Lambert Manche sur des pixels de 5 m calés sur les mailles (plus proche
    voisin) ; chaque pixel prend la teinte de référence la plus proche à TOLERANCE près (releve_carte.TEINTES, celles
    de la carte), sinon reste inconnu (texte, symbole, trait) ; la maille prend la tranche la plus fréquente de ses 25
    pixels connus."""
    rang = np.full(grille.forme, -1, "int8")
    lignes, colonnes = np.nonzero(masque)
    if not lignes.size:
        return rang
    fenetre = rasterio.windows.Window(colonnes.min(), lignes.min(), colonnes.max() - colonnes.min() + 1,
                                      lignes.max() - lignes.min() + 1)
    cible = rasterio.windows.transform(fenetre, grille.transformation) * rasterio.Affine.scale(1 / CARTE_SOUS)
    forme = (fenetre.height * CARTE_SOUS, fenetre.width * CARTE_SOUS)
    image, valide = np.zeros((3, *forme), "uint8"), np.zeros(forme, bool)
    o, s, e, n = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:3857",
                                                *rasterio.windows.bounds(fenetre, grille.transformation))
    base = sqlite3.connect(f"file:{SOURCES / c['mbtiles']}?mode=ro", uri=True)
    for niveau in range(c["niveau"], c.get("secours_min", CARTE_NIVEAU_MIN) - 1, -1):
        pd = 2 * DEMI_TOUR / 2 ** niveau
        i0, i1 = int((o + DEMI_TOUR) // pd), int((e + DEMI_TOUR) // pd)
        j0, j1 = int((DEMI_TOUR - n) // pd), int((DEMI_TOUR - s) // pd)
        mos = np.zeros((4, (j1 - j0 + 1) * 256, (i1 - i0 + 1) * 256), "uint8")
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):   # MBTiles compte ses rangées depuis le Sud
                d = base.execute("select tile_data from tiles where zoom_level=? and tile_column=? and tile_row=?",
                                 (niveau, i, 2 ** niveau - 1 - j)).fetchone()
                if d:
                    ll, cc = slice((j - j0) * 256, (j - j0 + 1) * 256), slice((i - i0) * 256, (i - i0 + 1) * 256)
                    mos[:3, ll, cc] = np.asarray(Image.open(io.BytesIO(d[0])).convert("RGB")).transpose(2, 0, 1)
                    mos[3, ll, cc] = 255
        sortie = np.zeros((4, *forme), "uint8")
        rasterio.warp.reproject(mos, sortie, src_transform=rasterio.transform.from_origin(
            i0 * pd - DEMI_TOUR, DEMI_TOUR - j0 * pd, pd / 256, pd / 256), src_crs="EPSG:3857", dst_transform=cible,
            dst_crs=gabarit.scr(), resampling=rasterio.warp.Resampling.nearest)
        neuf = ~valide & (sortie[3] == 255)
        image[:, neuf], valide = sortie[:3, neuf], valide | neuf
    ecart = np.abs(image[None].astype(int) - np.array(releve_carte.TEINTES)[:, :, None, None]).max(axis=1)
    classe = np.where(valide & (ecart.min(axis=0) <= releve_carte.TOLERANCE), ecart.argmin(axis=0), -1)
    par_maille = classe.reshape(fenetre.height, CARTE_SOUS, fenetre.width, CARTE_SOUS).transpose(0, 2, 1, 3).reshape(
        fenetre.height, fenetre.width, -1)
    comptes = np.stack([(par_maille == k).sum(axis=2) for k in range(4)])
    rang[fenetre.toslices()] = np.where(comptes.sum(axis=0) > 0, comptes.argmax(axis=0), -1)
    return np.where(masque, rang, -1).astype("int8")


def fonds_carte(c: dict, grille: Grille, ici: np.ndarray, rang: np.ndarray, terre: np.ndarray, zh, pm95, cle: str,
                lu: np.ndarray) -> np.ndarray:
    """Fond (m sous le ZH du monde) des mailles `ici` d'une rivière d'après le relevé de sa carte, comme fonds.caler
    (§ 7.6.4) : triangulation linéaire, tranche par tranche, entre les isobathes de la carte (limites des tranches des
    mailles, à leur valeur), le bord de l'estran sur la terre (à la PM du coefficient 95) et les sondes lues sur la carte
    (c["sondes"] : x, y en m Lambert Manche, profondeur sous le ZH de la carte, négative pour une hauteur découvrante),
    ramenées au ZH du monde (sonde + ZH du monde − c["zh_carte"]), quatre sur cinq, la cinquième témoin ; chaque valeur
    ramenée dans la tranche de sa maille. Une rivière dont la fiche donne c["blanc"] (mention sans tirets de la carte)
    est, hors de l'estran, une étendue draguée à plat à cette cote (§ 7.6.4).
    Rivière dont la carte ne porte aucune sonde (plan d'eau lu à la teinte seule) : la carte ne dit que la tranche ; le
    fond mesuré (lu, Litto3D) y est ramené (§ 7.4.2 : la mesure donne le relief là où la carte ne dit rien, sans la
    contredire) ; sans mesure (au-delà du levé, trou du lidar), la médiane des SECTION mailles mesurées les plus
    proches de la même rivière, ramenée dans la tranche (ESTIME) ; rivière sans aucune mesure : la borne profonde
    de la tranche (« plan d'eau sans lecture », ESTIME).
    Deux écarts à fonds.caler, dus à la maille de 25 m (une rivière de trois à huit mailles) : le trait de côte n'entre
    pas dans la triangulation (posé au bord des mailles, à une demi-maille de chaque centre, il portait tout le lit à la
    PM du coefficient 95 : sondes témoins de la Touques à 6,2 m en médiane, 7,7 m au plus ; il reste à la PM95 par les
    mailles de terre, relevées à elle) ; le recul (RECUL, deux fois le plus profond des neuf voisines, pensé pour le pas
    de 5 m) n'est pas appliqué : il porterait le fond du chenal jusqu'aux berges."""
    blanc = c.get("blanc")
    # Mention sans tirets d'un plan d'eau (« Avant-port 3,2 m ») : elle vaut pour tout le plan d'eau hors de l'estran
    # (§ 7.4.2) ; à 25 m, la teinte blanche du chenal (40 m de large) ne l'emporte dans aucune maille.
    # c["blanc_tranches"] : teintes de la carte où vaut la mention (Grand Bassin de Calais : la teinte de 5 à 10 m seule, la
    # bande de 0 à 5 m gardant ses sondes) ; défaut : toute l'eau hors de l'estran.
    dragues = (ici & np.isin(rang, c.get("blanc_tranches", [1, 2, 3])) if blanc is not None
               else np.zeros(grille.forme, bool))
    if "bande_sondes" in c and dragues.any():
        # c["bande_sondes"] = [portée, marge] (m, ESTIME) : la bande de 2 à 5 m que carte_tranches lit « 5 à 10 m » (Grand
        # Bassin de Calais, teinte mesurée 240, 246, 252) sort de la mention là où une sonde de moins de 5 m la dit. Une
        # maille de la mention y revient à la tranche de 0 à 5 m si sa sonde la plus proche (témoins compris) a moins de 5 m
        # sous le ZH du monde, est à moins de la portée, et si la maille n'est pas plus loin de l'eau de 0 à 5 m (et de
        # l'estran) de la carte que cette sonde, marge comprise ; le fond y suit alors les sondes et les isobathes.
        portee, marge = c["bande_sondes"]
        bx, by = grille.X[ici & (rang >= 0) & (rang <= 1)], grille.Y[ici & (rang >= 0) & (rang <= 1)]
        sx, sy, sv = (np.array([s[k] for s in c["sondes"]], float) for k in range(3))
        dx, dy = grille.X[dragues], grille.Y[dragues]
        loin = np.hypot(dx[:, None] - sx, dy[:, None] - sy)
        proche = loin.argmin(axis=1)
        pres = np.hypot(sx[:, None] - bx, sy[:, None] - by).min(axis=1)[proche] + marge if bx.size else -np.inf
        retire = ((sv - c["zh_carte"] + surface("ZH", sx, sy))[proche] < 5.0) & (loin.min(axis=1) <= portee)
        retire[retire] = np.hypot(dx[retire, None] - bx, dy[retire, None] - by).min(axis=1) <= np.broadcast_to(
            pres, retire.shape)[retire]
        rang, dragues = rang.copy(), dragues.copy()
        rang[np.nonzero(dragues)[0][retire], np.nonzero(dragues)[1][retire]] = 1
        print(f"  {cle} : {retire.sum()} mailles de la mention rendues à la bande de 0 à 5 m par leurs sondes")
        dragues = ici & np.isin(rang, c.get("blanc_tranches", [1, 2, 3]))
    # étendue draguée : dans la tranche de sa mention (0 à 5 m pour 3,2 m, 5 à 10 m pour 8,0 m)
    rang = np.where(dragues, int(np.searchsorted([5.0, 10.0], blanc, side="right")) + 1 if blanc is not None else 1, rang)
    # Cote de la mention ramenée au ZH du monde, arrondie au décimètre vers le haut-fond (§ 7.6.4, comme fonds.caler).
    drague = np.floor((blanc + zh - c["zh_carte"]) * 10.0) / 10.0 if blanc is not None else None
    bas = np.stack([zh - pm95, np.zeros_like(zh), np.full_like(zh, 5.0), np.full_like(zh, 10.0)]) + MARCHE_CARTE
    haut = np.array([0.0, 5.0, 10.0, np.inf]) - MARCHE_CARTE
    k_ici = np.clip(rang, 0, 3)
    borne_b = np.take_along_axis(bas, k_ici[None].astype(int), 0)[0]
    borne_h = haut[k_ici]
    fond = np.full(grille.forme, np.nan)
    sondes = c.get("sondes", [])
    if not sondes:
        mesure = np.where(np.isfinite(lu), zh - lu, np.inf)   # sans aucune mesure : la borne profonde de la tranche
        connu, trou = ici & np.isfinite(lu), ici & ~np.isfinite(lu)
        if connu.any() and trou.any():   # la borne profonde y creusait le lit de 3 m en amont du levé (Orne maritime)
            loin = np.hypot(grille.X[trou][:, None] - grille.X[connu][None], grille.Y[trou][:, None] - grille.Y[connu][None])
            k = min(SECTION, int(connu.sum()))
            mesure[trou] = np.median(mesure[connu][np.argpartition(loin, k - 1, axis=1)[:, :k]], axis=1)
        fond[ici] = np.clip(mesure[ici], borne_b[ici], np.where(np.isfinite(borne_h), borne_h, borne_b + 1.0)[ici])
        if blanc is not None:
            fond[dragues] = drague[dragues]
        print(f"  {cle} : carte sans sonde, {ici.sum()} mailles teintes ({', '.join(f'{(ici & (rang == k)).sum()} en tranche {k}' for k in range(4))}), "
              f"mesure ramenée dans la tranche de la carte ({(ici & np.isfinite(lu)).sum()} au Litto3D, les autres à la "
              f"médiane des {SECTION} mailles mesurées les plus proches, ESTIME)")
        return fond
    X, Y = grille.X, grille.Y
    points, valeurs, pour = [], [], []
    for axe in (0, 1):   # limites entre mailles voisines : isobathes de la carte ou bord de l'estran sur la terre
        a = (slice(None, -1), slice(None)) if axe == 0 else (slice(None), slice(None, -1))
        b = (slice(1, None), slice(None)) if axe == 0 else (slice(None), slice(1, None))
        mx, my = (X[a] + X[b]) / 2, (Y[a] + Y[b]) / 2
        ra, rb = np.where(ici[a], rang[a], -1), np.where(ici[b], rang[b], -1)
        iso = (ra >= 0) & (rb >= 0) & (ra != rb)
        points.append(np.column_stack([mx[iso], my[iso]]))
        valeurs.append(np.array([0.0, 5.0, 10.0])[np.minimum(ra, rb)[iso]])
        pour.append(np.full(iso.sum(), -1))
    sx, sy, sv = (np.array([s[k] for s in sondes], float) for k in range(3))
    attendu = sv - c["zh_carte"] + surface("ZH", sx, sy)
    garde = np.arange(len(sondes)) % TEMOIN != 0
    points.append(np.column_stack([sx[garde], sy[garde]]))
    valeurs.append(attendu[garde])
    pour.append(np.full(garde.sum(), -1))
    points, valeurs, pour = np.concatenate(points), np.concatenate(valeurs), np.concatenate(pour)
    for k in range(4):
        cible = ici & (rang == k)
        if not cible.any():
            continue
        p = (pour == -1) | (pour == k)
        _, u = np.unique(points[p].round(2), axis=0, return_index=True)
        pk, vk = points[p][u], valeurs[p][u]
        triangles = matplotlib.tri.Triangulation(*pk.T)
        a_, b_, c_ = (pk[triangles.triangles[:, i]] for i in range(3))
        triangles.set_mask(np.abs((b_ - a_)[:, 0] * (c_ - a_)[:, 1] - (c_ - a_)[:, 0] * (b_ - a_)[:, 1]) < 2e-6)
        lim_b = bas[k][cible].min()
        fond[cible] = matplotlib.tri.LinearTriInterpolator(triangles, np.clip(vk, lim_b, haut[k]))(
            X[cible], Y[cible]).filled(np.nan)
    fond = np.clip(combler_local(fond, ici), borne_b, borne_h)
    lc = np.clip(((grille.boite[3] - sy) // grille.pas).astype(int), 0, grille.forme[0] - 1)
    cc = np.clip(((sx - grille.boite[0]) // grille.pas).astype(int), 0, grille.forme[1] - 1)
    if blanc is not None:
        fond[dragues] = drague[dragues]
    if c.get("sondes_dans_blanc"):
        # Les sondes de la carte priment dans la mention, comme [fonds].sondes_dans_dragues des maîtres (fonds.caler,
        # § 7.6.4) : chaque sonde dont la maille est dans la mention (témoins compris) est le sommet d'un cône de rayon la
        # moitié de la distance à la sonde la plus proche ; au-delà, la cote de la mention (ESTIME, comme la Seine).
        for k in np.flatnonzero(dragues[lc, cc]):
            d = np.hypot(sx - sx[k], sy - sy[k])
            r = np.hypot(X - sx[k], Y - sy[k])
            proche = dragues & (r < 0.5 * d[d > 0].min())
            fond[proche] += (1.0 - r[proche] / (0.5 * d[d > 0].min())) * (attendu[k] - fond[proche])
    # Contrôles (§ 7.6.4) : sondes témoins ; chaque sonde face au Litto3D de sa maille (une sonde n'est jamais corrigée
    # par le lidar : au-delà d'un mètre, elle est relue sur la carte).
    temoin = ~garde & ici[lc, cc]
    if temoin.any():
        e = fond[lc, cc][temoin] - attendu[temoin]
        print(f"  {cle} : {temoin.sum()} sondes témoins dans la rivière, écart médian {np.median(np.abs(e)):.2f} m, au plus "
              f"{np.abs(e).max():.2f} m")
    mesure = np.isfinite(lu[lc, cc]) & ici[lc, cc]
    if mesure.any():
        e = zh[lc, cc] - lu[lc, cc] - attendu
        loin = mesure & (np.abs(e) > 1.0)
        print(f"  {cle} : {mesure.sum()} sondes dans la rivière face au Litto3D de leur maille, écart médian "
              f"{np.median(e[mesure]):+.2f} m (carte − mesure, en profondeur) ; plus d'un mètre : "
              + (", ".join(f"{sx[k]:.0f} {sy[k]:.0f} ({sv[k]:+.1f} : {e[k]:+.1f})" for k in np.flatnonzero(loin)) or "aucune"))
    print(f"  {cle} : {ici.sum()} mailles à la carte ({', '.join(f'{(ici & (rang == k)).sum()} en tranche {k}' for k in range(4))}"
          f"{f', dont {dragues.sum()} draguées à {blanc} m' if dragues.any() else ''}), {len(sondes)} sondes lues")
    return fond


def fonds_rivieres(fiche: dict, grille: Grille, z: np.ndarray, terre: np.ndarray, nm, zh, pm95
                   ) -> tuple[np.ndarray, np.ndarray]:
    """Fonds des rivières à marée et des biefs de la fiche ([eau], § 7.5.2), sur les mailles d'eau dont le centre est
    dans leur surface gardée (base_terre.eau_de) ; code par maille (ORIGINES : 6 à 9 ; 0 ailleurs). La recette du
    maître (§ 7.4.2, § 7.6.4), sans ouvrage ni port (§ 7.5.2) :
    - rivière qui a sa carte ([eau.carte].<clé>) : le fond du relevé de la carte (fonds_carte) sur les mailles qu'elle
      teinte ;
    - le reste (carte absente ou sans teinte) : la mesure, Litto3D ([sources].litto3d) moins le niveau moyen en IGN69 au
      point (niveau_moyen, comme le relief) ; sans mesure, le fond connu le plus proche de la même rivière
      (fonds.combler, ESTIME), jamais celui de la mer ni du fleuve ;
    - bief ([eau].biefs.<clé> : niveau_ign69, mouillage) : fond plat au niveau tenu moins le mouillage."""
    eau, code = fiche.get("eau", {}), np.zeros(grille.forme, "uint8")
    if not (eau.get("rivieres") or eau.get("biefs")):
        return z, code
    surfaces = base_terre.eau_de(fiche, shapely.box(*grille.boite))
    cartes = eau.get("carte", {})
    # Étendue draguée sans surface OSM (darse et bassin du port Ouest de Dunkerque) : son contour relevé sur la carte
    # ([eau.carte].<clé>.contour, [latitude, longitude] WGS84, comme fonds_mer_carte), en mer dans la base.
    surfaces |= {cle: shapely.Polygon(np.column_stack(geo.geo_vers_monde(*np.array(cartes[cle]["contour"], float).T)))
                 for cle in eau.get("rivieres", []) if "contour" in cartes.get(cle, {})}
    for cle in [c for c in eau.get("rivieres", []) if c in surfaces]:
        m = grille.trame([surfaces[cle]]) & ~terre
        if not m.any():
            continue
        if cle not in cartes and "litto3d" not in fiche["sources"]:
            # Ni carte ni Litto3D (l'Ouse à Newhaven, base_hastings : carte du SHOM sous le niveau 14) : la mesure est le
            # fond de mer déjà posé (MNT de façade, [sources].large_secours), comblé comme la mer, ESTIME.
            print(f"  {cle} : {m.sum()} mailles, ni carte ni Litto3D : fond de mer (MNT de façade, secours), comblé comme la mer")
            continue
        lu = litto3d(fiche, grille, m) - nm
        carte = np.zeros(grille.forme, bool)
        if cle in cartes:
            rang = carte_tranches(cartes[cle], grille, m)
            carte = m & (rang >= 0)
            if carte.any():
                z = np.where(carte, zh - fonds_carte(cartes[cle], grille, carte, rang, terre, zh, pm95, cle, lu),
                             z).astype("float32")
                code[carte] = 9
        reste = m & ~carte
        connu = reste & np.isfinite(lu)
        ok(carte.any() or connu.any(), f"{cle} : {carte.sum()} mailles à la carte, {connu.sum()} au Litto3D sur {m.sum()}")
        z = combler_local(np.where(connu, lu, np.where(reste, np.nan, z)).astype("float32"), m)
        code[reste] = np.where(connu[reste], 6, 7)
        mesure = lu[connu]
        print(f"  {cle} : {m.sum()} mailles, {carte.sum()} à la carte, {connu.sum()} au Litto3D"
              + (f" ({mesure.min():+.2f} à {mesure.max():+.2f} m NM, médiane {np.median(mesure):+.2f})" if mesure.size else "")
              + f", {(reste & ~connu).sum()} comblées depuis la même rivière (ESTIME)")
    for cle, b in eau.get("biefs", {}).items():
        m = grille.trame([surfaces[cle]]) & ~terre if cle in surfaces else np.zeros(grille.forme, bool)
        if m.any():
            fond = b["niveau_ign69"] - nm - b["mouillage"]
            z = np.where(m, fond, z).astype("float32")
            code[m] = 8
            print(f"  {cle} (bief) : {m.sum()} mailles, fond {fond[m].min():+.2f} à {fond[m].max():+.2f} m NM "
                  f"(niveau {b['niveau_ign69']:.2f} m IGN69, mouillage {b['mouillage']:.1f} m)")
    return z.astype("float32"), code


def fonds_mer_carte(fiche: dict, grille: Grille, z: np.ndarray, terre: np.ndarray, zh, pm95, code: np.ndarray
                    ) -> tuple[np.ndarray, np.ndarray]:
    """Mer dont la fiche donne la carte du SHOM ([eau.carte."mer/<nom>"] : contour [latitude, longitude] WGS84, mbtiles,
    niveau, tranches) : le fond mesuré (MNT de façade, comblé) ramené dans la tranche que la carte teinte sur chaque
    maille (§ 7.4.2 : sous l'eau et sur l'estran la carte prime, la mesure ne donne que le relief dans la tranche ;
    comme fonds_carte pour une carte sans sonde lue). Estran : de la PM95 au ZH ; c["tranches"] : [bas, haut] en m sous
    le ZH des teintes 1 à 3 de carte_tranches, lues sur la carte (une petite échelle n'a qu'un bleu, de 0 à 10 m) ;
    c["exclus"] : surfaces d'eau OSM laissées à la mesure (bassin de chasse, que la carte teinte en bleu).
    Maille sans teinte (texte, symbole) : la mesure, telle quelle. Code 10 sur les mailles teintes."""
    for cle, c in fiche.get("eau", {}).get("carte", {}).items():
        if not cle.startswith("mer/"):
            continue
        lat, lon = np.array(c["contour"], float).T
        m = grille.trame([shapely.Polygon(np.column_stack(geo.geo_vers_monde(lat, lon)))]) & ~terre
        if c.get("exclus"):   # plans d'eau tenus (surfaces d'eau OSM) : la teinte y dit l'eau retenue, non un fond
            m &= ~grille.trame([g.buffer(2 * grille.pas) for g in   # et deux mailles autour : le bleu du bassin de chasse du
                                # Crotoy déborde la surface OSM jusqu'à 45 m (2 mailles, mesuré le 22/11/2026)
                                base_terre.surfaces(fiche, shapely.box(*grille.boite), c["exclus"]).values()])
        rang = carte_tranches(c, grille, m)
        ici = m & (rang >= 0)
        bas = np.concatenate([[np.nan], np.array(c["tranches"], float)[:, 0]])[np.clip(rang, 0, 3)] + MARCHE_CARTE
        haut = np.concatenate([[0.0], np.array(c["tranches"], float)[:, 1]])[np.clip(rang, 0, 3)] - MARCHE_CARTE
        bas = np.where(rang == 0, zh - pm95 + MARCHE_CARTE, bas)
        avant = zh - z
        apres = np.clip(avant, bas, haut)
        change = ici & (np.abs(apres - avant) > 0)
        z = np.where(ici, zh - apres, z).astype("float32")
        code = np.where(ici, 10, code).astype("uint8")
        print(f"  {cle} : {m.sum()} mailles de mer, {ici.sum()} teintes ("
              + ", ".join(f"{(ici & (rang == k)).sum()} en tranche {k}" for k in range(4))
              + f"), {(m & ~ici).sum()} sans teinte (mesure) ; {change.sum()} ramenées dans la tranche de la carte, de "
              f"{np.abs(apres - avant)[change].max(initial=0.0):.2f} m au plus (médiane "
              f"{np.median(np.abs(apres - avant)[change]) if change.any() else 0.0:.2f} m)")
    return z, code


def fonds_chenaux(fiche: dict, grille: Grille, z: np.ndarray, terre: np.ndarray, zh) -> tuple[np.ndarray, np.ndarray]:
    """Chenaux balisés d'un port simulé ([[fonds.chenaux]] : nom, axe [[longitude, latitude]] WGS84, largeur en m,
    profondeur publiée en m sous le ZH du lieu, source) : sur les mailles d'eau dont le centre est à moins d'une
    demi-largeur de l'axe, le fond devient le plus profond du fond mesuré et du publié (ETDEL, 26/11/2026, § 7.10.5) ;
    une fosse plus profonde que le publié est gardée. Ni quai ni ouvrage. Rend aussi les mailles approfondies."""
    approfondi = np.zeros(grille.forme, bool)
    for c in fiche.get("fonds", {}).get("chenaux", []):
        lon, lat = np.array(c["axe"], float).T
        m = grille.trame([shapely.LineString(np.column_stack(geo.geo_vers_monde(lat, lon))).buffer(c["largeur"] / 2)]) & ~terre
        publie = zh - c["profondeur"]
        ici = m & (z > publie)
        ecart = (z - publie)[ici].max(initial=0.0)
        z = np.where(ici, publie, z).astype("float32")
        approfondi |= ici
        print(f"  chenal {c['nom']} : {m.sum()} mailles d'eau, {ici.sum()} approfondies à {c['profondeur']:.2f} m sous le "
              f"ZH du lieu, de {ecart:.2f} m au plus ({c['source']})")
    return z, approfondi


def terre_de(fiche: dict, grille: Grille, emprise, chemin) -> np.ndarray:
    """Mailles de terre : le maître dans la fenêtre, le trait de côte OSM sur le reste du rectangle."""
    rectangle = shapely.box(*grille.boite)
    terres = base_terre.terres_de(base_terre.lire_cote(fiche, rectangle), rectangle,
                                  base_terre.fenetre_de(fiche).get("toute_terre", False),
                                  base_terre.eau_de(fiche, rectangle), fiche.get("eau", {}).get("biefs", {}),
                                  base_terre.voisinage(fiche))
    # Liseré pris jusqu'à TOLERANCE_LIMITE en deçà de la limite : un sommet de la coupe par la limite (le fleuve à 0°30' E)
    # est sur la grille du maître, à quelques millimètres d'elle, et ne laisse ainsi aucune fente entre les deux terres.
    return grille.trame([*(o["geometry"] for o in lire(chemin, "LNDARE_A")),
                         shapely.union_all(terres).difference(emprise.buffer(-TOLERANCE_LIMITE))])


def ecart_stats(ecart: np.ndarray) -> str:
    if not ecart.size:
        return "aucune maille"
    q5, q50, q95 = np.quantile(ecart, (0.05, 0.5, 0.95))
    return f"médiane {q50:+.2f} m, 5 % {q5:+.2f}, 95 % {q95:+.2f} ({ecart.size} mailles)"


def mesures(fiche: dict, grille: Grille, emprise, z, terre, zh) -> None:
    """Mesures non bloquantes du rapport (tâche monde_base_mnt, point 7)."""
    f = base_terre.fenetre_de(fiche)
    (nm, t), (pbma, _) = (facade(fiche["sources"][c], grille.boite) for c in ("large", "large_pbma"))
    lon, lat = t * tuple(np.meshgrid(np.arange(nm.shape[1]) + 0.5, np.arange(nm.shape[0]) + 0.5))
    dans = (f["ouest"] <= lon) & (lon <= f["est"]) & (f["sud"] <= lat) & (lat <= f["nord"]) & np.isfinite(nm + pbma)
    d = (nm - pbma)[dans]
    connu = np.argwhere(np.isfinite(nm + pbma))
    if not connu.size:   # rectangle tout à terre (Pays d'Auge, Risle) : le MNT de façade n'y a aucune valeur
        print("  MNT de façade : aucune valeur sur le rectangle")
    elif d.size:
        print(f"  MNT de façade, NM − PBMA sur la fenêtre : de {d.min():+.3f} à {d.max():+.3f} m ({dans.sum()} mailles)")
    for s in sites_ram(fiche, emprise, False) if connu.size else []:   # site à terre dans le MNT de façade : la maille en eau la plus proche
        ligne, colonne = connu[np.hypot(*(connu - rasterio.transform.rowcol(
            t, float(s["LONGITUDE"]), float(s["LATITUDE"]))).T).argmin()]
        print(f"    {s['SITE']} : NM − PBMA du MNT {nm[ligne, colonne] - pbma[ligne, colonne]:+.2f} m (maille à "
              f"{float(lat[ligne, colonne]):.4f}° N {float(lon[ligne, colonne]):+.4f}°), PBMA − NM des RAM "
              f"{float(s['PBMA']) - float(s['NM']):+.2f} m")
    for patch in base_terre.relecture(fiche, "patchs", PATCHS):
        fiche_p = tomllib.loads((CONFIG / "zones" / f"{patch}.toml").read_text(encoding="utf-8"))
        grille_p = Grille(fiche_p)
        with rasterio.open(MAITRES / patch / "mnt_maitre.tif") as fichier:
            zp = fichier.read(1)
        ligne = ((grille.boite[3] - grille_p.Y) // grille.pas).astype(int)
        colonne = ((grille_p.X - grille.boite[0]) // grille.pas).astype(int)
        ecart = z[ligne, colonne] - zp
        contour = shapely.Polygon(fiche_p["emprise"]["contour"])
        dedans, terre_p = grille_p.trame([contour]), zp >= fiche_p["niveaux"]["pm95"]
        print(f"  MNT de base − MNT maître de {patch} (mailles de 5 m du patch ; terre : patch ≥ sa PM95 "
              f"{fiche_p['niveaux']['pm95']:+.2f}) :")
        for nom, m in (("hors du contour", ~dedans), ("dans le contour", dedans)):
            for milieu, n in (("terre", terre_p), ("eau", ~terre_p)):
                print(f"    {nom}, {milieu} : {ecart_stats(ecart[m & n])}")
        s = np.arange(0.0, contour.exterior.length, grille_p.pas)
        x, y = shapely.get_coordinates(contour.exterior.interpolate(s)).T
        r, c = ((grille_p.boite[3] - y) // grille_p.pas).astype(int), ((x - grille_p.boite[0]) // grille_p.pas).astype(int)
        r, c = np.clip(r, 0, grille_p.forme[0] - 1), np.clip(c, 0, grille_p.forme[1] - 1)
        le_long = z[((grille.boite[3] - y) // grille.pas).astype(int), ((x - grille.boite[0]) // grille.pas).astype(int)]
        le_long = le_long - zp[r, c]
        for milieu, n in (("terre", terre_p[r, c]), ("eau", ~terre_p[r, c])):
            print(f"    le long du contour, {milieu} : {ecart_stats(le_long[n])}")
    mer = ~terre
    print(f"  estran (fond au-dessus du ZH du lieu, en mer) : {(mer & (z > zh)).sum() * grille.pas ** 2 / 1e6:.2f} km² ; "
          f"plus grande profondeur sous le ZH du lieu : {(zh - z)[mer].max(initial=-np.inf):.2f} m")


def apercus(dossier, fiche: dict, grille: Grille, emprise, chemin, z, origine, terre, zh, pm95) -> None:
    """Relief ombré à terre, profondeur sous le ZH du lieu en mer, isobathes, trait de côte, graticule ; origine des
    mailles ; profils terre-mer."""
    dossier.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = grille.boite
    etendue, sonde = (x0, x1, y0, y1), np.where(terre, np.nan, zh - z)
    ombre = np.where(terre, LightSource(315, 35).hillshade(z.astype(float), vert_exag=3.0, dx=grille.pas,
                                                           dy=grille.pas), np.nan)
    cotes = [o["geometry"] for o in lire(chemin, "COALNE_L")]
    lat, lon = geo.monde_vers_geo(grille.X[::8, ::8], grille.Y[::8, ::8])
    bornes = [-10.0, *ISOBATHES, 60.0]
    teintes = ListedColormap(["#cfd9a0", *plt.cm.Blues(np.linspace(0.15, 0.95, len(ISOBATHES)))])
    o, s, e, n = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:4326", *grille.boite)
    vues = {"mnt": ((o, s, e, n), 10)} | {f"mnt_{nom}": vue for nom, vue in base_terre.relecture(
        fiche, "apercus", base_terre.APERCUS).items()}
    profils = base_terre.relecture(fiche, "profils", PROFILS)

    def cadre(axe, ouest, sud, est, nord, minutes):
        x, y = geo.geo_vers_monde(np.array([sud, sud, nord, nord]), np.array([ouest, est, ouest, est]))
        axe.set(xlim=(x.min(), x.max()), ylim=(y.min(), y.max()))
        for ligne in cotes:
            axe.plot(*ligne.xy, color="#1f3b73", lw=0.6)
        axe.plot(*emprise.exterior.xy, "k--", lw=0.8)
        pas = minutes / 60
        for valeurs, positif, negatif in ((lon, "E", "O"), (lat, "N", "S")):
            niveaux = np.arange(np.floor(valeurs.min() / pas), np.ceil(valeurs.max() / pas) + 1) * pas
            traits = axe.contour(grille.X[::8, ::8], grille.Y[::8, ::8], valeurs, niveaux, colors="0.45", linewidths=0.4)
            axe.clabel(traits, fmt=lambda v: base_terre.dm(v, positif, negatif), fontsize=6)
        axe.set_aspect("equal")
        axe.set_axis_off()

    for nom, (boite, minutes) in vues.items():
        figure, axe = plt.subplots(figsize=(13, 11))
        axe.imshow(ombre, extent=etendue, cmap="gray", interpolation="nearest")
        axe.imshow(np.where(terre, z, np.nan), extent=etendue, cmap="YlOrBr", vmin=0.0, vmax=150.0, alpha=0.35,
                   interpolation="nearest")
        image = axe.imshow(sonde, extent=etendue, cmap=teintes, norm=BoundaryNorm(bornes, teintes.N),
                           interpolation="nearest")
        isobathes = axe.contour(grille.X, grille.Y, sonde, ISOBATHES, colors="navy", linewidths=0.4)
        axe.clabel(isobathes, fmt="%g", fontsize=6)
        figure.colorbar(image, ax=axe, shrink=0.5, label="profondeur sous le ZH du lieu (m) ; négative : estran")
        cadre(axe, *boite, minutes)
        axe.set_title(f"{fiche['zone']['nom']} : MNT de base ({nom}), relief ombré à terre, isobathes {ISOBATHES} m sous le "
                      "ZH du lieu — Ne pas utiliser pour la navigation", fontsize=9)
        figure.savefig(dossier / f"{nom}.png", dpi=130, bbox_inches="tight")
        plt.close(figure)

    figure, axe = plt.subplots(figsize=(13, 11))
    couleurs = ListedColormap(["tan", "skyblue", "red", "magenta", "yellowgreen", "navy", "teal", "orange", "purple", "gold", "olive",
                               "sienna"])
    image = axe.imshow(origine, extent=etendue, cmap=couleurs, vmin=-0.5, vmax=len(ORIGINES) - 0.5,
                       interpolation="nearest")
    figure.colorbar(image, ax=axe, shrink=0.5, ticks=range(len(ORIGINES))).ax.set_yticklabels(ORIGINES)
    cadre(axe, *vues["mnt"][0], 10)
    axe.set_title("Origine de chaque maille du MNT de base", fontsize=9)
    figure.savefig(dossier / "mnt_origine.png", dpi=130, bbox_inches="tight")
    plt.close(figure)

    if not profils:
        print(f"  aperçus : {dossier}\\mnt*.png (aucun profil dans la fiche)")
        return
    figure, axes = plt.subplots(len(profils), 1, figsize=(14, 4 * len(profils)), squeeze=False)
    for axe, (nom, bouts) in zip(axes[:, 0], profils.items()):
        ligne = np.column_stack(geo.geo_vers_monde(*np.array(bouts).T))
        abscisse, cote = profil(grille, z, ligne)
        _, haute = profil(grille, pm95, ligne)
        _, basse = profil(grille, zh, ligne)
        axe.fill_between(abscisse, cote, cote.min() - 2.0, color="0.75", step="mid")
        axe.fill_between(abscisse, cote, haute, where=cote < haute, color="lightblue", step="mid", alpha=0.6)
        axe.plot(abscisse, haute, "b-", lw=0.6, label="PM du coefficient 95 du lieu")
        axe.plot(abscisse, basse, "b--", lw=0.6, label="ZH du lieu")
        axe.axhline(0.0, color="k", lw=0.4)
        axe.set(title=f"{nom} — de {bouts[0][0]:.3f}° N {bouts[0][1]:+.3f}° à {bouts[1][0]:.3f}° N {bouts[1][1]:+.3f}° "
                f"(mer vers terre)", xlabel="m", ylabel="cote (m NM)")
        axe.legend(fontsize=7)
        axe.grid(lw=0.3)
    figure.tight_layout()
    figure.savefig(dossier / "mnt_profils.png", dpi=100)
    plt.close(figure)
    print(f"  aperçus : {dossier}\\mnt*.png")


def controler(fiche: dict, grille: Grille, chemin_mnt, terre, vide, pm95, sites, fenetre) -> None:
    """Contrôles de l'étape ; arrêt à la première anomalie."""
    with rasterio.open(chemin_mnt) as f:
        z = f.read(1)
        ok(f.crs == rasterio.CRS.from_wkt(gabarit.scr()) and f.transform == grille.transformation
           and z.shape == grille.forme and z.dtype == "float32" and np.isfinite(z).all(),
           f"MNT de base calé sur le rectangle de la fiche ({grille.forme[1]} × {grille.forme[0]} mailles de "
           f"{grille.pas} m, float32, Lambert Manche) et sans trou : de {z.min():.2f} à {z.max():.2f} m NM")
    ok((z[terre] >= pm95[terre]).all() and (z[~terre] <= pm95[~terre]).all(),
       f"trait de côte à la PM du coefficient 95 du lieu ({pm95.min():+.2f} à {pm95.max():+.2f} m NM) : aucune terre "
       f"en dessous, aucune eau au-dessus, en chaque maille")
    # Dans la fenêtre seulement : les dalles du RGE ALTI s'arrêtent à elle, le liseré du rectangle est comblé.
    parts = ((vide[0] & fenetre).sum() / max((terre & fenetre).sum(), 1),   # fenêtre du large : aucune terre
             (vide[1] & fenetre).sum() / max((~terre & fenetre).sum(), 1))
    seuils = fiche["mnt"].get("comble_max", COMBLE_MAX)
    ok(parts[0] <= seuils[0] and parts[1] <= seuils[1],
       f"comblé dans la fenêtre : {parts[0]:.2%} de la terre (seuil {seuils[0]:.0%}), {parts[1]:.2%} de la mer "
       f"(seuil {seuils[1]:.0%}) ; hors de la fenêtre, {(vide[0] & ~fenetre).sum()} mailles de terre et "
       f"{(vide[1] & ~fenetre).sum()} de mer comblées")
    for nom, (lat, lon, altitude) in base_terre.relecture(fiche, "points", POINTS).items():
        x, y = geo.geo_vers_monde(np.array([lat]), np.array([lon]))
        (lambert93_x,), (lambert93_y,) = rasterio.warp.transform("EPSG:4326", "EPSG:2154", [lon], [lat])
        nom_dalle = f"{int(lambert93_x // 10000 * 10000)}_{int(lambert93_y // 10000 * 10000)}.bil"
        (dalle,) = [d / nom_dalle for d in dossiers_relief(fiche) if (d / nom_dalle).exists()]
        with rasterio.open(dalle) as f:
            lu = float(next(f.sample([(lambert93_x, lambert93_y)]))[0])
        attendu = altitude - float(niveau_moyen(sites, x, y)[0])
        cote = float(z[rasterio.transform.rowcol(grille.transformation, x[0], y[0])])
        ok(abs(lu - altitude) < 0.01 and abs(cote - attendu) <= TOLERANCE_POINT,
           f"{nom} : {lu:.2f} m IGN69 dans la dalle {dalle.name} (attendu {altitude:.2f}), soit {attendu:.2f} m NM ; "
           f"MNT {cote:.2f} m NM (écart {cote - attendu:+.2f}, tolérance {TOLERANCE_POINT} m)")


def main() -> None:
    debut = time.perf_counter()
    arguments = argparse.ArgumentParser(description="Base, MNT d'une fenêtre (§ 7.5.1)")
    arguments.add_argument("--zone", default="base", help="fiche config/zones/<zone>.toml (défaut : base)")
    zone = arguments.parse_args().zone
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    grille, emprise = Grille(fiche), shapely.Polygon(fiche["emprise"]["contour"])
    fenetre = grille.trame([emprise])
    chemin = MAITRES / zone / "maitre.gpkg"
    terre = terre_de(fiche, grille, emprise, chemin)
    zh, pm95 = surface("ZH", grille.X, grille.Y), surface("PM95", grille.X, grille.Y)
    sites = sites_ram(fiche, emprise, True)
    # Terre anglaise seule : relief_odn sans RGE ALTI ; aux deux rives (base_opale), RGE ALTI, puis OS Terrain 50 là où il manque
    anglaise = terre.any() and "relief_odn" in fiche["sources"] and not fiche["sources"].get("relief")
    if terre.any() and not anglaise:   # fenêtre du large : ni relief, ni niveau moyen en IGN69
        nm = niveau_moyen(sites, grille.X, grille.Y)
        print(f"Niveau moyen en IGN69 (ESTIME, inverse du carré de la distance) depuis {len(sites)} sites des RAM : "
              + ", ".join(f"{s['SITE']} {s['nm_ign69']:.3f}" for s in sites)
              + f" ; sur la fenêtre de {nm[grille.trame([emprise])].min():.3f} à {nm[grille.trame([emprise])].max():.3f} m")
    fond, t = facade(fiche["sources"]["large"], grille.boite)
    mer = np.full(grille.forme, np.nan, "float32")   # Grille.projeter, à la tolérance de la fiche
    comble_px = np.zeros(grille.forme, bool)
    rasterio.warp.reproject(fond, mer, src_transform=t, src_crs="EPSG:4326", src_nodata=np.nan,
                            dst_transform=grille.transformation, dst_crs=gabarit.scr(), dst_nodata=np.nan,
                            resampling=rasterio.warp.Resampling.bilinear, tolerance=tolerance(fiche))
    if "large_secours" in fiche["sources"]:   # fenêtre frontalière : au-delà du MNT de façade (mer belge, base_flandre)
        with rasterio.open(SOURCES / fiche["sources"]["large_secours"]) as f:
            secours = np.full(grille.forme, np.nan, "float32")
            # Un pixel d'EMODnet plus haut que la PM du coefficient 95 est de la terre (trait de côte à la PM95, § 7.3.4 ;
            # le relief vient de la source de terre, § 7.4.1) : écarté avant le bilinéaire, qui sinon mêle la falaise au
            # fond (Beachy Head, décision de l'orchestrateur du 24/11/2026). L'estran, du LAT à la PM95, reste à EMODnet.
            source = f.read(1).astype("float32")
            # Seuil au pixel (orchestrateur général, 27/11/2026) : PM95 − ZH de la marée au centre du pixel ; hors de la
            # marée (nan), le plus haut de la mer du rectangle, comme avant.
            lon, lat = rasterio.transform.xy(f.transform, *np.indices(source.shape), offset="center")
            px, py = geo.geo_vers_monde(np.reshape(lat, source.shape), np.reshape(lon, source.shape))
            seuil = surface("PM95", px, py) - surface("ZH", px, py)
            seuil = np.where(np.isfinite(seuil), seuil, float((pm95 - zh)[~terre].max()))
            source = np.where(source > seuil, np.nan, source)
            # Trous comblés sur les pixels de l'extrait, avant la mise à la grille : le comblé ne dépend plus du
            # rectangle, deux fenêtres voisines comblent de même la maille de leur couture (classe I, journal comblage).
            comble = np.full(grille.forme, np.nan, "float32")
            for donnee, sortie in ((source, secours), (combler_pixels(source), comble)):
                rasterio.warp.reproject(donnee, sortie, src_transform=f.transform, src_crs=f.crs, src_nodata=np.nan,
                                        dst_transform=grille.transformation, dst_crs=gabarit.scr(), dst_nodata=np.nan,
                                        resampling=rasterio.warp.Resampling.bilinear, tolerance=tolerance(fiche))
        # EMODnet, altitudes au-dessus des plus basses mers astronomiques, prises au ZH du lieu (ESTIME, dit dans la fiche)
        pris = ~terre & np.isnan(mer) & np.isfinite(secours)
        mer = np.where(pris, zh + secours, mer).astype("float32")
        comble_px = ~terre & np.isnan(mer) & np.isfinite(comble)   # le comblé ne sert qu'aux mailles restées sans fond
        mer = np.where(comble_px, zh + comble, mer).astype("float32")
        print(f"  fonds de secours ({fiche['sources']['large_secours']}) : {pris.sum()} mailles de mer sans MNT de façade ; "
              f"{comble_px.sum()} comblées sur les pixels de l'extrait ({(comble_px & fenetre).sum()} dans la fenêtre), "
              f"{(~terre & np.isnan(mer)).sum()} laissées au comblage à la maille ({(~terre & np.isnan(mer) & fenetre).sum()} "
              f"dans la fenêtre)")
    glo = np.zeros(grille.forme, bool)
    if anglaise:
        a_terre = relief_odn(fiche, grille)
    elif terre.any():
        rel, glo = relief(fiche, grille, emprise)
        a_terre = rel - nm
        if "relief_odn" in fiche["sources"]:   # terre sans RGE ALTI (marge anglaise) : OS Terrain 50, déjà au NM
            a_terre = np.where(np.isnan(a_terre), relief_odn(fiche, grille), a_terre)
    else:
        a_terre = np.nan
    z = np.where(terre, a_terre, mer).astype("float32")
    z, riviere = fonds_rivieres(fiche, grille, z, terre, nm if terre.any() and not anglaise else None, zh, pm95)
    # rivière comblée, mer comblée sur les pixels du fond de secours : comptées comme comblées
    vide = terre & np.isnan(z), (~terre & np.isnan(z)) | (riviere == 7) | (comble_px & (riviere == 0))
    # Terre de la fenêtre comblée depuis la seule terre de la fenêtre : sans borne, fillnodata allait chercher la terre
    # du liseré, jusqu'à la terre anglaise de la marge d'Opale, à 18 km de Calais (journal monde_base_257_171) ; puis le
    # liseré, depuis toute la terre. Mer comblée depuis la seule mer : les rivières (fonds_rivieres, déjà pleines) ne sont
    # ni comblées ni sources.
    if (terre & fenetre & np.isfinite(z)).any():
        z = combler(z, terre & fenetre)
    z = combler(combler(z, terre), ~terre & (riviere == 0)).astype("float32")
    z, riviere = fonds_mer_carte(fiche, grille, z, terre, zh, pm95, riviere)
    z, _ = fonds_chenaux(fiche, grille, z, terre, zh)
    releve, rabaisse = terre & (z < pm95), ~terre & (z > pm95)
    print(f"  terre relevée à la PM95 : {releve.sum() * grille.pas ** 2 / 1e6:.1f} km², de {(pm95 - z)[releve].mean():.2f} m "
          f"en moyenne, {(pm95 - z)[releve].max(initial=0.0):.2f} m au plus ; eau rabaissée : "
          f"{rabaisse.sum() * grille.pas ** 2 / 1e6:.2f} km², de {(z - pm95)[rabaisse].max(initial=0.0):.2f} m au plus")
    z = np.where(terre, np.maximum(z, pm95), np.minimum(z, pm95))
    origine = np.select([rabaisse, releve, riviere > 0, vide[1], vide[0], terre & glo, ~terre],
                        [5, 4, riviere.astype("int64"), 3, 2, 11, 1], 0).astype("uint8")

    chemin_mnt = chemin.with_name("mnt_maitre.tif")
    with rasterio.open(chemin_mnt, "w", driver="GTiff", height=grille.forme[0], width=grille.forme[1], count=1,
                       dtype="float32", crs=gabarit.scr(), transform=grille.transformation, compress="deflate") as f:
        f.write(z, 1)
        f.update_tags(reference="m au-dessus du niveau moyen (docs/30_monde.md, § 7.3.4)")
    print(f"MNT de base écrit : {chemin_mnt}\n  {terre.sum()} mailles de terre, {(~terre).sum()} de mer ; origine : "
          + ", ".join(f"{nom} {100.0 * (origine == k).mean():.2f} %" for k, nom in enumerate(ORIGINES))
          + f"\n  comblé avant la PM95 : terre {vide[0].sum()} mailles, mer {vide[1].sum()} ; relevé {releve.sum()}, "
          f"rabaissé {rabaisse.sum()}")
    mesures(fiche, grille, emprise, z, terre, zh)
    apercus(BUILD / "apercus" / zone, fiche, grille, emprise, chemin, z, origine, terre, zh, pm95)
    controler(fiche, grille, chemin_mnt, terre, vide, pm95, sites, fenetre)
    empreinte = hashlib.sha256(chemin_mnt.read_bytes()).hexdigest()
    print(f"  mnt_maitre.tif : {chemin_mnt.stat().st_size / 1e6:.1f} Mo, sha256 {empreinte} ; durée "
          f"{time.perf_counter() - debut:.0f} s" + ("" if "empreinte" in fiche["mnt"] else " ; à reporter dans la fiche"))
    ok(fiche["mnt"].get("empreinte", empreinte) == empreinte, "MNT à l'empreinte de la fiche ([mnt].empreinte)")


if __name__ == "__main__":
    main()
