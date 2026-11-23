# ETDEL © 2026 — bâti vu de l'eau navigable : distance au plus proche observateur d'où se voit sa façade
"""Bâti vu de l'eau (docs/30_monde.md, question 36 ; méthode de l'étude du front de mer du 18/11/2026, journal
`monde_front_de_mer_etude.md`, refaite à chaque production par outils/monde_3d/monde.py pour bati_enrichi.py).

Grilles de PAS m sur la boîte du bâti élargie de la plus grande portée : terrain (MNT maître du maître dont le contour
contient la maille, sinon la base comme le monde (mosaïque de ses fenêtres), sinon le premier maître qui y a une valeur,
sinon FOND ; Sainte-Adresse, hors de tout MNT maître, est sur la base), bâti à son faîtage (le plus haut gagne),
eau navigable (maille d'un contour de maître dont le MNT maître est à plus de SOUS_ZH sous le ZH, hors bâti).
Observateurs : mailles d'eau navigable tous les `pas` m (réseau Lambert absolu, sans lien à la boîte), à moins de la
portée d'un bâtiment, œil à OEIL m NM ; rayons tous les 2π/NAZ, NAZ tel que l'arc au bout du rayon ne dépasse pas une
maille ; pas de PAS le long du rayon ; abaissement d²(1 − K)/2R. Un bâtiment est vu d'un observateur quand SEUIL m² de
sa façade (mailles d'entrée dans son emprise, de l'égout au plus haut du sol et de l'horizon des mailles d'avant) le
sont ; sa distance est celle de sa maille vue la plus proche. Deux passes (PASSES) : 25 m jusqu'à 300 m, 50 m jusqu'à
1 km (l'étude : la bande de moins de 300 m converge au pas de 25 m). Masques : terrain et bâti des maîtres, ni MNS, ni
arbres, ni modèles posés, ni piles de conteneurs : borne haute, comme l'étude. Les observateurs sont partagés entre
processus ; la fusion ne prend que des minimums : le résultat ne dépend ni de leur nombre ni de leur ordre.
"""

import math
import os
import tempfile
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import rasterio
import rasterio.features
import rasterio.transform
import rasterio.windows
import shapely

from outils.chemins import MAITRES
from outils.monde_3d import pyramide
from outils.monde_3d.grilles import base_mosaique
from outils.monde_s57 import gabarit

PAS = 2.0          # m : maille des grilles et pas le long d'un rayon (étude du front de mer)
SOUS_ZH = 2.0      # m : eau navigable, plus de 2 m sous le ZH (étude : chenaux, bassins et souilles)
OEIL = 10.0        # m NM : hauteur d'œil (étude ; passerelle basse)
SEUIL = 10.0       # m² de façade vue d'un observateur pour dire le bâtiment vu (étude, ESTIME : une baie et demie)
K, R = 0.13, 6371000.0   # coefficient de réfraction standard, rayon terrestre (étude)
FOND = -10.0       # m NM : maille sans MNT maître (étude : mer au Sud-Ouest) ; ne masque rien
PASSES = ((25.0, 300.0), (50.0, 1000.0))   # (pas des observateurs, portée) en m (étude, bandes de la question 36)
ALIGNE = 50.0      # m : la boîte des grilles commence sur un multiple de ce pas (mailles sur un réseau fixe)


def grilles(couches: dict, fiches: dict, pm95: float | dict) -> dict:
    """Grilles de l'étude sur la boîte du bâti élargie de la plus grande portée : toit, terrain, bid (rang + 1 du
    bâtiment, 0 sans bâti), egout (par rang + 1), eau, origine (x0, y1) du coin nord-ouest, ids."""
    batiments = [o for c in gabarit.BATI for o in couches[c]]
    marge = max(p for _, p in PASSES)
    x0, y0, x1, y1 = shapely.total_bounds([o["geometry"] for o in batiments])
    x0, y0 = math.floor((x0 - marge) / ALIGNE) * ALIGNE, math.floor((y0 - marge) / ALIGNE) * ALIGNE
    x1, y1 = math.ceil((x1 + marge) / ALIGNE) * ALIGNE, math.ceil((y1 + marge) / ALIGNE) * ALIGNE
    nc, nl = int((x1 - x0) / PAS), int((y1 - y0) / PAS)
    tr = rasterio.transform.from_origin(x0, y1, PAS, PAS)
    xs, ys = x0 + (np.arange(nc) + 0.5) * PAS, y1 - (np.arange(nl) + 0.5) * PAS
    terrain, pris = np.full((nl, nc), FOND, "float32"), np.zeros((nl, nc), bool)
    eau = np.zeros((nl, nc), bool)
    def lire(nom):   # MNT d'un maître aux mailles, NaN hors de lui
        v = np.full((nl, nc), np.nan, "float32")
        if not (MAITRES / nom / "mnt_maitre.tif").exists():
            return v
        with rasterio.open(MAITRES / nom / "mnt_maitre.tif") as r:
            c = np.floor((xs - r.bounds.left) / r.res[0]).astype(int)
            l = np.floor((r.bounds.top - ys) / r.res[1]).astype(int)
            okc, okl = (c >= 0) & (c < r.width), (l >= 0) & (l < r.height)
            if okc.any() and okl.any():
                c0, c1, l0, l1 = c[okc].min(), c[okc].max(), l[okl].min(), l[okl].max()
                z = r.read(1, window=rasterio.windows.Window(c0, l0, c1 - c0 + 1, l1 - l0 + 1)).astype("float32")
                v[np.ix_(okl, okc)] = z[np.ix_(l[okl] - l0, c[okc] - c0)]
        return v

    maitres = {}
    for m, f in fiches.items():   # dans l'ordre de la fiche du monde : le plus ancien d'abord
        if "contour" not in f.get("emprise", {}):
            continue
        v = lire(m)
        dedans = rasterio.features.geometry_mask([shapely.Polygon(f["emprise"]["contour"])], (nl, nc), tr,
                                                 invert=True)
        maitres[m] = (dedans, v)
        eau |= dedans & (v < f["niveaux"]["zh"] - SOUS_ZH)
    # comme le monde (§ 7.5.2) : dans un contour son maître, hors des contours la base (mosaïque des fenêtres de 25 m dans
    # l'ordre de la fiche du monde, grilles._bases ; au plus proche, comme lire), sinon le premier maître qui a une
    # valeur (borne de l'étude)
    zb, (ox, oy), (dl, dc) = base_mosaique(list(dict.fromkeys(
        b for zone in pyramide.lire_monde()["zones"] for b in zone["base"])))
    gauche, haut = ox - 25 * dc, oy + 25 * (zb.shape[0] - dl)
    c, l = np.floor((xs - gauche) / 25).astype(int), np.floor((haut - ys) / 25).astype(int)   # ligne 0 au Nord
    okc, okl = (c >= 0) & (c < zb.shape[1]), (l >= 0) & (l < zb.shape[0])
    base = np.full((nl, nc), np.nan, "float32")
    base[np.ix_(okl, okc)] = zb[::-1][np.ix_(l[okl], c[okc])]
    for dedans, v in maitres.values():
        prend = dedans & np.isfinite(v) & ~pris
        terrain[prend], pris[prend] = v[prend], True
    for v in [base] + [v for _, v in maitres.values()]:
        prend = np.isfinite(v) & ~pris
        terrain[prend], pris[prend] = v[prend], True
    ordre = sorted(range(len(batiments)), key=lambda k: (batiments[k]["HEIGHT"], batiments[k]["id_monde"]))
    bid = rasterio.features.rasterize(((batiments[k]["geometry"], k + 1) for k in ordre), (nl, nc), transform=tr,
                                      fill=0, dtype="int32")
    haut, egout = np.zeros(len(batiments) + 1, "float32"), np.zeros(len(batiments) + 1, "float32")
    for k, o in enumerate(batiments, 1):
        haut[k] = o["HEIGHT"] + (pm95[o["id_monde"]] if isinstance(pm95, dict) else pm95)   # {id_monde: PM95 de son maître}
        egout[k] = haut[k] if o["x3d_hauteur"] is None else o["x3d_hauteur"]
    toit = np.where(bid > 0, np.maximum(haut[bid], terrain), terrain).astype("float32")
    return {"toit": toit, "terrain": terrain, "bid": bid, "egout": egout, "eau": eau & (bid == 0),
            "origine": (x0, y1), "ids": [o["id_monde"] for o in batiments], "geometries": [o["geometry"] for o in batiments]}


def _lot(args) -> np.ndarray:
    """Distance la plus courte d'où chaque bâtiment est vu, pour un lot d'observateurs (méthode : en tête)."""
    dossier, obs, portee = args
    toit, terrain, bid, egout = (np.load(Path(dossier) / f"{n}.npy", mmap_mode="r") for n in ("toit", "terrain", "bid",
                                                                                               "egout"))
    egout = np.asarray(egout)
    x0, y1 = np.load(Path(dossier) / "origine.npy")
    nl, nc = toit.shape
    d = np.arange(PAS, portee + PAS / 2, PAS)
    abaisse = d * d * (1 - K) / (2 * R)
    naz = math.ceil(2 * math.pi * portee / PAS)
    az = np.arange(naz) * 2 * math.pi / naz
    sx, cy, dth = np.sin(az)[:, None], np.cos(az)[:, None], 2 * math.pi / naz
    dmin = np.full(len(egout), np.inf, "float32")
    for ox, oy in obs:
        c = ((ox + d[None, :] * sx - x0) / PAS).astype(np.int32)
        l = ((y1 - oy - d[None, :] * cy) / PAS).astype(np.int32)
        dans = (c >= 0) & (c < nc) & (l >= 0) & (l < nl)
        c, l = np.where(dans, c, 0), np.where(dans, l, 0)
        z = np.where(dans, toit[l, c], -1e3) - abaisse
        ang = (z - OEIL) / d
        avant = np.concatenate([np.full((naz, 1), -np.inf), np.maximum.accumulate(ang, axis=1)[:, :-1]], axis=1)
        b = np.where(dans, bid[l, c], 0)
        vu = (ang > avant) & (b > 0)
        proche = np.full(len(egout), np.inf, "float32")
        np.minimum.at(proche, b[vu], np.broadcast_to(d[None, :], b.shape)[vu].astype("float32"))
        entree = (b > 0) & (b != np.concatenate([np.zeros((naz, 1), b.dtype), b[:, :-1]], axis=1))
        bas = np.maximum(np.where(dans, terrain[l, c], 0), OEIL + avant * d[None, :] + abaisse)
        h = np.clip(egout[b] - bas, 0, None)
        m = entree & (h > 0)
        aire = np.zeros(len(egout), "float32")
        np.add.at(aire, b[m], (h * d[None, :] * dth)[m])
        v = aire >= SEUIL
        dmin[v] = np.minimum(dmin[v], proche[v])
    return dmin


def distances(couches: dict, fiches: dict, pm95: float | dict, processus: int | None = None) -> dict:
    """{id_monde: distance (m) au plus proche observateur d'où il est vu}, pour les bâtiments vus à moins de la plus
    grande portée ; les autres n'y sont pas."""
    g = grilles(couches, fiches, pm95)
    arbre = shapely.STRtree(g["geometries"])
    x0, y1 = g["origine"]
    dmin = np.full(len(g["egout"]), np.inf, "float32")
    processus = processus or max(1, (os.cpu_count() or 2) - 2)
    with tempfile.TemporaryDirectory() as dossier:
        for n in ("toit", "terrain", "bid", "egout"):
            np.save(Path(dossier) / f"{n}.npy", g[n])
        np.save(Path(dossier) / "origine.npy", np.array(g["origine"]))
        with get_context("spawn").Pool(processus) as pool:
            for pas_obs, portee in PASSES:
                k = int(round(pas_obs / PAS))
                # réseau Lambert absolu de k·PAS m : le même quelle que soit la boîte (entrée d'un maître dans la zone)
                c0, l0 = int(round(k // 2 - x0 / PAS)) % k, int(round(k // 2 + y1 / PAS)) % k
                ll, cc = np.nonzero(g["eau"][l0::k, c0::k])
                obs = np.column_stack([x0 + (cc * k + c0 + 0.5) * PAS, y1 - (ll * k + l0 + 0.5) * PAS])
                utiles = np.unique(arbre.query(shapely.points(obs), predicate="dwithin", distance=portee)[0])
                obs = obs[utiles]
                for r in pool.map(_lot, [(dossier, obs[i::processus], portee) for i in range(processus)]):
                    dmin = np.minimum(dmin, r)
                print(f"  vus de l'eau : {len(obs)} observateurs au pas de {pas_obs:g} m jusqu'à {portee:g} m ; "
                      f"{int(np.isfinite(dmin[1:]).sum())} bâtiments vus", flush=True)
    return {i: float(dmin[k]) for k, i in enumerate(g["ids"], 1) if np.isfinite(dmin[k])}
