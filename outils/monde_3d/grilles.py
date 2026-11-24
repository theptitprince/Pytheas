# ETDEL © 2026 — grilles d'altitude du monde par tuile z/x/y : champ des maîtres à 5 m, agrégation, base (§ 7.5.1, § 7.12.1)
"""Grilles d'altitude et de fonds du monde, une par tuile de la fiche du monde (docs/30_monde.md, § 7.5.1, § 7.12.1 ;
contrat de la pyramide, points 1 et 3) :

    python -m outils.monde_3d.grilles                                  # toutes les tuiles de config/monde.toml
    python -m outils.monde_3d.grilles --tuile 15/16388/11183 --tuile 13/4096/2796   # ces tuiles seules
    python -m outils.monde_3d.grilles --tuile ... --controle           # deux passes (mêmes SHA-256) puis contrôles

Sortie : build/monde/tuiles/<z>/<x>/<y>/altitude.bin (float32 petit-boutiste, lignes du Sud vers le Nord) et
altitude.json (l'en-tête de generer.py, champ pour champ) ; au niveau 9 en plus fonds_25.bin et fonds_25.json : le MNT de la
base tel quel (mailles de 25 m dont le centre est dans la tuile, NaN ailleurs), pour le moteur (§ 7.12.1). Rien d'autre.
- Réseau commun par niveau, en Lambert Manche : maille (i, j) = [i·pas, (i + 1)·pas] × [j·pas, (j + 1)·pas], pas de 5, 10,
  50 et 200 m aux niveaux 15, 13, 11 et 9. Une tuile possède les mailles dont le centre est dans son contour
  (pyramide.contour) ; son fichier est le rectangle des mailles qui touchent la boîte de son contour, NaN hors des siennes.
- Champ à 5 m (F5) : centre dans le contour d'un maître → MNT de ce maître ; sinon rien (hors du contour d'un maître, la
  base fait foi, pas son MNT : ETDEL, 18/11/2026, § 7.5.2).
- Base : une ou plusieurs fenêtres jointives (`base` de la fiche du monde), en une mosaïque de leurs MNT de 25 m : une
  maille à la fenêtre qui contient son centre, hors de toutes à la première de la liste qui la couvre ; deux fenêtres
  qui se chevauchent arrêtent ; empreinte, règle de la PM95 et carte (plancher de la toile) de chacune (_bases).
- Eau de la base (maille de 25 m, à son centre) : comme sa carte, hors de LNDARE_A de son maître dans sa fenêtre ; dans
  le liseré hors de la fenêtre, sous la PM95 du lieu (maree/PM95, en float32). Mer : eau sous la PM95 du lieu (les plans
  d'eau posés à elle, bassins sans maître, n'en sont pas). Maîtres : eau si ≤ PM95 en float32.
- Base au 15 et au 13 : bilinéaire « eau seule » (un nœud dont la maille de 25 m est en eau n'interpole qu'entre mailles
  en eau, poids renormalisés ; ETDEL, 18/11/2026).
- Toile (ETDEL, 18/11/2026, question 27, variante T1b) : au 15 et au 13, un nœud tiré de la base, maille de 25 m en mer,
  centre hors de tout contour et de tout fond dragué, près d'un bord des contours (maître sous la PM95, base en mer), vaut base + w × marche
  (marche = F5 − base à la maille de bord la plus proche, w = 1 − d / L, L = max(50 m, |marche| / pente)), jamais
  au-dessus du plancher de la carte de la base (ZH − DRVAL1 de ses dérivés de bande 3, à la maille de 25 m du nœud).
- 15 : F5 tel quel (mêmes octets que le MNT maître), base (et toile) là où il manque. Une tuile de 15 dont aucune maille
  ne vient d'un maître n'est pas écrite (§ 7.5.2, règle 5 : elle ne se construit qu'avec son maître ; le 13 y répond).
- 13, 11, 9 : blocs de 2 × 2, 10 × 10, 40 × 40 mailles de F5 ; centre dans un fond dragué (DRGARE_A, maîtres par rang)
  → sa cote (ZH du maître − DRVAL1), à plat ; sinon, F5 complet : la majorité dit terre (> PM du coefficient 95) ou eau,
  égalité → eau, valeur = moyenne des mailles de ce côté ; sinon la base : bilinéaire au 13, moyenne de 2 × 2 et 8 × 8
  mailles de 25 m au 11 et au 9.
- Sans source : NaN ; une tuile sans aucune maille sourcée n'est pas écrite ; l'outil liste, par niveau, les tuiles non
  écrites et les mailles sans source des autres.
"""

import argparse
import hashlib
import json
import math
import sys
import time
import tomllib

import numpy as np
import pyogrio.raw
import rasterio
import rasterio.features
import rasterio.transform
import shapely

from maree.evaluation import surface   # ZH du lieu, celui que lisent derives.py et la recette pour la base
from outils.chemins import BUILD, CONFIG, MAITRES
from outils.monde_3d import pyramide
from outils.monde_3d.generer import FORMAT, lire_maitre, texte

PAS = {15: 5, 13: 10, 11: 50, 9: 200}   # m, pas confirmés par ETDEL le 17/11/2026 (§ 7.5.1)
SORTIE = BUILD / "monde" / "tuiles"
TIRAGE, GRAINE = 2000, 20261117   # contrôle des niveaux 13, 11 et 9 : mailles tirées par niveau, graine fixe
LMIN_TOILE = 50.0   # m, largeur minimale de la toile : deux mailles de 25 m de la base (étude du raccord, T1b, ETDEL 18/11/2026)
# ESTIME : p75 de la pente des fonds de la base, |np.gradient| du MNT de la base (mailles de 25 m) sur ses 90 475 mailles
# en eau (≤ PM95) hors des contours des maîtres et à moins de 2 km de leur bord, embouchure de la Seine, 18/11/2026
# (p50 0,52 %, p90 1,92 %) ; prise au bord des contours, d'où l'écart aux 0,85 % de l'étude (bord des MNT des maîtres)
PENTE_TOILE = 0.01007
# m : chevauchement admis entre deux fenêtres de base, un liseré plus mince que l'arrondi au cm de leurs sommets (base et
# base_seine_aval, deux écritures du méridien de 0°30' E : 18,9 m² sur 40,9 km, moins de 2 mm de large, 20/11/2026)
JOINT = 0.01


def _fiche(nom):
    with open(CONFIG / "zones" / f"{nom}.toml", "rb") as f:
        return tomllib.load(f)


def _mnt(nom):
    """(grille float32, ligne 0 au Sud ; x0, y0, x1, y1 ; pas)."""
    with rasterio.open(MAITRES / nom / "mnt_maitre.tif") as f:
        assert f.res[0] == f.res[1], nom
        return f.read(1)[::-1].copy(), tuple(f.bounds), f.res[0]


def preparer(zone, monde):
    """Sources d'une zone de la fiche du monde : MNT des maîtres, contours, fonds dragués, base, F5 et ses agrégats."""
    S = {"maitres": sorted(zone["maitres"], key=lambda m: monde["maitres"][m])}
    fiches = {m: _fiche(m) for m in S["maitres"]}
    # niveaux du maître qui fournit la maille (§ 7.3.4, un port, un zéro : décision du 23/11/2026) ; PM95 de référence
    # de la zone : celle du maître le plus ancien (monde.json, sol hors des maîtres)
    S["pm95"] = fiches[S["maitres"][0]]["niveaux"]["pm95"]
    S["pm95_32"] = np.float32(S["pm95"])   # les MNT sont en float32 : une maille à f32(3,15) est à la PM95, en eau
    S["pm95_maitre"] = {m: np.float32(fiches[m]["niveaux"]["pm95"]) for m in S["maitres"]}
    S["mnt"], S["contour"], S["drague"] = {}, {}, []
    for m in S["maitres"]:
        z, b, pas = _mnt(m)
        assert pas == 5 and not np.isnan(z).any() and all(v % 5 == 0 for v in b), (m, b, pas)
        S["mnt"][m] = (z, b)
        S["contour"][m] = shapely.Polygon(fiches[m]["emprise"]["contour"])
        shapely.prepare(S["contour"][m])
        zh = fiches[m]["niveaux"]["zh"]
        S["drague"] += [(m, o["id_monde"], o["geometry"], np.float32(zh - o["DRVAL1"]))
                        for o in lire_maitre(MAITRES / m / "maitre.gpkg")["DRGARE_A"] if o["DRVAL1"] is not None]
    zb, bb, pm95_lieu, fenetre, terre, S["carte_base"] = _bases(zone["base"])
    # bilinéaire repéré depuis l'origine de la première fenêtre, pas de la mosaïque : ses mailles gardent leurs bits
    S["base_origine"] = tuple(_mnt(zone["base"][0])[1][:2])
    S["base"], S["base64"] = (zb, bb), zb.astype(np.float64)
    S["base_mer"] = zb < pm95_lieu
    S["base_eau"] = S["base_mer"] | (fenetre & ~terre)
    S["base_agr"] = {p: _blocs(S["base64"], p // 25).mean(axis=2).astype(np.float32) for p in (50, 200)}

    # F5 sur la boîte des MNT des maîtres, calée sur 200 m pour que les blocs de tous les niveaux y tombent entiers
    X0, Y0 = min(S["mnt"][m][1][0] for m in S["maitres"]), min(S["mnt"][m][1][1] for m in S["maitres"])
    X1, Y1 = max(S["mnt"][m][1][2] for m in S["maitres"]), max(S["mnt"][m][1][3] for m in S["maitres"])
    X0, Y0, X1, Y1 = (200 * math.floor(X0 / 200), 200 * math.floor(Y0 / 200), 200 * math.ceil(X1 / 200),
                      200 * math.ceil(Y1 / 200))
    S["boite"] = (X0, Y0)
    f5 = np.full((round((Y1 - Y0) / 5), round((X1 - X0) / 5)), np.nan, dtype=np.float32)
    pris = np.zeros(f5.shape, dtype=bool)
    pm5 = np.full(f5.shape, np.nan, dtype=np.float32)   # PM95 du maître de la maille, en float32 comme F5
    for m in S["maitres"]:   # dans son contour seulement, par rang (hors des contours, la base : ETDEL, 18/11/2026)
        z, (x0, y0, _, _) = S["mnt"][m]
        l, c = round((y0 - Y0) / 5), round((x0 - X0) / 5)
        fen = (slice(l, l + z.shape[0]), slice(c, c + z.shape[1]))
        xs = x0 + 2.5 + 5 * np.arange(z.shape[1])
        ys = y0 + 2.5 + 5 * np.arange(z.shape[0])
        libre = ~pris[fen] & shapely.contains_xy(S["contour"][m], *np.meshgrid(xs, ys))
        f5[fen][libre] = z[libre]
        pm5[fen][libre] = S["pm95_maitre"][m]
        pris[fen] |= libre
    S["f5"], S["pm5"] = f5, pm5
    S["agr"] = {n: _agreger(S, PAS[n]) for n in (13, 11, 9)}
    S["toile"] = _preparer_toile(S)
    return S


def _bases(noms):
    """Base d'une zone, une ou plusieurs fenêtres jointives (`base` de la fiche du monde) : de chacune sur son rectangle,
    MNT de 25 m (empreinte de sa fiche), PM95 du lieu, fenêtre, terre (LNDARE_A de son maître) et carte (DRVAL1 des
    DEPARE_A de ses dérivés de bande 3 ; NaN pour une fenêtre sans [s57]) ; puis leur mosaïque sur la boîte des
    rectangles : une maille de 25 m est à la fenêtre qui contient son centre, hors de toutes à la première de la liste
    dont le rectangle la couvre (liseré), NaN ailleurs. Deux fenêtres qui se chevauchent arrêtent. Une seule fenêtre :
    ses tableaux tels quels. Rend (zb, (x0, y0, x1, y1), pm95, fenetre, terre, carte)."""
    lues = []
    for nom in noms:
        fiche = _fiche(nom)
        assert hashlib.sha256((MAITRES / nom / "mnt_maitre.tif").read_bytes()).hexdigest() == \
            fiche["mnt"]["empreinte"], f"MNT de {nom} différent de l'empreinte de sa fiche"
        zb, bb, pb = _mnt(nom)
        assert pb == 25 and not np.isnan(zb).any() and all(v % 200 == 0 for v in bb), (nom, bb, pb)
        # Eau ou terre d'une maille de 25 m de la base, à son centre, comme sa carte (derives.py : terre = LNDARE_A de
        # son maître) : le niveau ne suffit pas, terre relevée et eau rabaissée valent toutes deux la PM95 du lieu
        # (base_fonds.py). Dans le liseré hors de sa fenêtre (sans carte ; terre du trait de côte OSM, non relue ici) :
        # eau sous la PM95 du lieu seulement. Mer (toile) : eau sous la PM95 du lieu, hors des plans d'eau posés à elle.
        X, Y = np.meshgrid(bb[0] + 25 * (np.arange(zb.shape[1]) + 0.5), bb[1] + 25 * (np.arange(zb.shape[0]) + 0.5))
        pm95 = surface("PM95", X, Y).astype(np.float32)
        terre = shapely.contains_xy(shapely.union_all(shapely.from_wkb(
            pyogrio.raw.read(MAITRES / nom / "maitre.gpkg", layer="LNDARE_A")[2])), X, Y)
        poly = shapely.Polygon(fiche["emprise"]["contour"])
        fenetre = shapely.contains_xy(poly, X, Y)
        # Centre à moins de JOINT du bord de la fenêtre, entre son contour (sommets au cm) et le bord de sa terre (le
        # méridien exact) : terre ou eau comme le dit son MNT (base_fonds), dans la fenêtre comme pour la recette
        # (base_baie_somme, une maille à 0,4 mm du bord Ouest, 23/11/2026) ; seulement là où la règle ci-dessous
        # casserait : les autres fenêtres restent telles quelles.
        hors = fenetre & ((terre & (zb < pm95)) | (~terre & (zb > pm95)))
        if hors.any():
            terre[hors] ^= shapely.distance(poly.exterior, shapely.points(X[hors], Y[hors])) < JOINT
        assert not (fenetre & terre & (zb < pm95)).any() and not (fenetre & ~terre & (zb > pm95)).any(), \
            f"MNT de {nom} hors de sa règle : terre sous la PM95 du lieu ou eau au-dessus"
        # carte, plancher de la toile : DEPARE_A gravées aux centres des mailles de 25 m, la plus profonde en dernier
        carte = np.full(zb.shape, np.nan)
        if "s57" in fiche:
            derives = BUILD / "derives" / nom / "derives_u3.gpkg"
            if not derives.is_file():
                sys.exit(f"dérivés de bande 3 de la base absents : {derives} (python -m outils.monde_s57.derives "
                         f"--zone {nom}) ; la toile en tire son plancher")
            meta, _, wkb, valeurs = pyogrio.raw.read(derives, layer="DEPARE_A")
            drval1 = valeurs[list(meta["fields"]).index("DRVAL1")]
            zones = sorted(((g, float(v)) for g, v in zip(shapely.from_wkb(wkb), drval1) if v == v), key=lambda z: z[1])
            carte = rasterio.features.rasterize(zones, out_shape=zb.shape, fill=np.nan, dtype="float64",
                                                transform=rasterio.transform.from_origin(bb[0], bb[3], 25, 25))[::-1]
        lues.append((nom, poly, zb, bb, pm95, fenetre, terre, carte))
    for k, a in enumerate(lues):
        for b in lues[k + 1:]:   # un liseré de moins de JOINT de large n'est que l'arrondi des sommets
            if not a[1].intersection(b[1]).buffer(-JOINT / 2).is_empty:
                sys.exit(f"fenêtres de base {a[0]} et {b[0]} : chevauchement")
    x0, y0 = min(l[3][0] for l in lues), min(l[3][1] for l in lues)
    x1, y1 = max(l[3][2] for l in lues), max(l[3][3] for l in lues)
    forme = (round((y1 - y0) / 25), round((x1 - x0) / 25))
    sortie = (np.full(forme, np.nan, np.float32), np.full(forme, np.nan, np.float32), np.zeros(forme, bool),
              np.zeros(forme, bool), np.full(forme, np.nan))   # zb, pm95, fenetre, terre, carte
    pris = np.zeros(forme, bool)
    for dans_fenetre in (True, False):   # fenêtres d'abord, puis le liseré dans l'ordre de la liste
        for nom, _, zb, bb, pm95, fenetre, terre, carte in lues:
            fen = (slice(round((bb[1] - y0) / 25), round((bb[1] - y0) / 25) + zb.shape[0]),
                   slice(round((bb[0] - x0) / 25), round((bb[0] - x0) / 25) + zb.shape[1]))
            prend = fenetre if dans_fenetre else ~pris[fen]
            if dans_fenetre and (prend & pris[fen]).any():
                sys.exit(f"fenêtre de base {nom} : mailles de 25 m déjà dans une autre fenêtre (chevauchement)")
            for vers, de in zip(sortie, (zb, pm95, fenetre, terre, carte)):
                vers[fen][prend] = de[prend]
            pris[fen] |= prend
    zb, pm95, fenetre, terre, carte = sortie
    return zb, (x0, y0, x1, y1), pm95, fenetre, terre, carte


def base_mosaique(noms):
    """Mosaïque de la base d'une zone (_bases, ligne 0 au Sud, float64), pour les outils qui la lisent hors des
    grilles : (zb, (ox, oy), (dl, dc)) ; (ox, oy), origine de la première fenêtre, repère le bilinéaire comme dans
    preparer (mêmes bits qu'avec elle seule) ; la maille (l, c) de ce repère est (l + dl, c + dc) dans zb."""
    zb, (x0, y0, _, _) = _bases(noms)[:2]
    ox, oy = _mnt(noms[0])[1][:2]
    return zb.astype(np.float64), (ox, oy), (round((oy - y0) / 25), round((ox - x0) / 25))


def _preparer_toile(S):
    """Bord des contours (mailles de F5 dont un voisin sur un côté est hors des contours), marche et largeur de chaque
    maille de bord en eau, nœuds exclus (contours, fonds dragués), plancher de la carte de la base à 25 m."""
    X0, Y0 = S["boite"]
    f5 = S["f5"]
    pris = np.pad(~np.isnan(f5), 1)
    l, c = np.nonzero(pris[1:-1, 1:-1] & ~(pris[:-2, 1:-1] & pris[2:, 1:-1] & pris[1:-1, :-2] & pris[1:-1, 2:]))
    fin = f5[l, c].astype(np.float64)
    i, j = c + round(X0 / 5), l + round(Y0 / 5)
    bas = _base(S, 5, i, j).astype(np.float64)   # la base au même lieu que la maille de bord : l'autre côté du bord
    # bord de la mer seulement, sous la PM95 des deux côtés : maille de maître sous la PM95 (une maille posée à elle n'est
    # pas la mer), maille de 25 m de la base en mer (ni LNDARE_A, ni plan d'eau à la PM95 du lieu)
    eau = (fin < S["pm5"][l, c]) & ~np.isnan(bas) & S["base_mer"][_maille25(S, (i + 0.5) * 5, (j + 0.5) * 5)]
    xy = np.column_stack(((i[eau] + 0.5) * 5, (j[eau] + 0.5) * 5)).astype(np.float64)
    marche = (fin - bas)[eau]
    largeur = np.maximum(LMIN_TOILE, np.abs(marche) / PENTE_TOILE)
    contours = shapely.union_all([S["contour"][m] for m in S["maitres"]])
    exclu = shapely.union_all([contours] + [p for _, _, p, _ in S["drague"]])
    shapely.prepare(exclu)
    # plancher : comme la recette (carte ≤ fond), DEPARE_A gravées aux centres des mailles de 25 m, la plus profonde en
    # dernier, rien dans les contours des maîtres fins, ZH du lieu ; fond ≤ ZH − DRVAL1 ; +inf hors de la carte
    zb, (bx0, by0, bx1, by1) = S["base"]
    cadre = rasterio.transform.from_origin(bx0, by1, 25, 25)
    carte = S["carte_base"].copy()
    carte[rasterio.features.rasterize([(contours, 1)], out_shape=zb.shape, transform=cadre, dtype="uint8")[::-1] == 1]         = np.nan
    zh = surface("ZH", *np.meshgrid(bx0 + 25 * (np.arange(zb.shape[1]) + 0.5),
                                    by0 + 25 * (np.arange(zb.shape[0]) + 0.5))).astype(np.float64)
    plancher = np.where(np.isfinite(carte), zh - carte, np.inf)
    return {"xy": xy, "marche": marche, "largeur": largeur, "arbre": shapely.STRtree(shapely.points(xy)),
            "exclu": exclu, "plancher": plancher}


def _toile(S, pas, i, j, v):
    """Toile sur les nœuds (i, j) tirés de la base, de valeurs v (float32) : v + w × marche, borné au plancher."""
    T = S["toile"]
    sortie = v.copy()
    x, y = (i + 0.5) * pas, (j + 0.5) * pas
    # nœuds en mer seulement (maille de 25 m de la base) : à terre, la toile enfoncerait la côte de la base (sous la PM95
    # sur 236 ha à l'essai) ; dans un plan d'eau posé à la PM95 du lieu, elle le creuserait
    libre = np.flatnonzero(~shapely.contains_xy(T["exclu"], x, y) & ~np.isnan(v) & S["base_mer"][_maille25(S, x, y)])
    if not libre.size or not T["xy"].size:
        return sortie
    paires = T["arbre"].query_nearest(shapely.points(x[libre], y[libre]), max_distance=T["largeur"].max(),
                                      all_matches=True)
    k = np.full(libre.size, len(T["xy"]))
    np.minimum.at(k, paires[0], paires[1])   # à égale distance, la maille de bord de plus petit rang
    vu = k < len(T["xy"])
    q, k = libre[vu], k[vu]
    d = np.sqrt((x[q] - T["xy"][k, 0]) ** 2 + (y[q] - T["xy"][k, 1]) ** 2)
    w = 1 - d / T["largeur"][k]
    pres = w > 0
    q, k, w = q[pres], k[pres], w[pres]
    zb, (bx0, by0, _, _) = S["base"]
    l25 = np.minimum(((y[q] - by0) // 25).astype(int), zb.shape[0] - 1)
    c25 = np.minimum(((x[q] - bx0) // 25).astype(int), zb.shape[1] - 1)
    sortie[q] = np.minimum(v[q].astype(np.float64) + w * T["marche"][k], T["plancher"][l25, c25]).astype(np.float32)
    return sortie


def _toile_point(S, cx, cy, v):
    """Seconde écriture de la toile en un point, par force brute sur toutes les mailles de bord."""
    T = S["toile"]
    if np.isnan(v) or not S["base_mer"][_maille25(S, cx, cy)] or not T["xy"].size \
            or T["exclu"].contains(shapely.Point(cx, cy)):
        return v
    k = int(np.argmin((cx - T["xy"][:, 0]) ** 2 + (cy - T["xy"][:, 1]) ** 2))   # la première des plus proches
    w = 1 - math.sqrt((cx - T["xy"][k, 0]) ** 2 + (cy - T["xy"][k, 1]) ** 2) / T["largeur"][k]
    if not w > 0:
        return v
    zb, (bx0, by0, _, _) = S["base"]
    b = T["plancher"][min(int((cy - by0) // 25), zb.shape[0] - 1), min(int((cx - bx0) // 25), zb.shape[1] - 1)]
    return np.float32(min(float(v) + w * float(T["marche"][k]), b))


def _maille25(S, x, y):
    """(ligne, colonne) de la maille de 25 m de la base qui contient le point (x, y), bornées au MNT de la base."""
    zb, (bx0, by0, _, _) = S["base"]
    return (np.clip(np.floor_divide(np.asarray(y) - by0, 25).astype(int), 0, zb.shape[0] - 1),
            np.clip(np.floor_divide(np.asarray(x) - bx0, 25).astype(int), 0, zb.shape[1] - 1))


def _blocs(a, k):
    """(R·k, C·k) → (R, C, k·k) : les mailles fines de chaque maille grossière."""
    R, C = a.shape[0] // k, a.shape[1] // k
    return a[:R * k, :C * k].reshape(R, k, C, k).transpose(0, 2, 1, 3).reshape(R, C, k * k)


def _agreger(S, pas):
    """Niveau grossier sur la boîte de F5 : fond dragué, sinon majorité terre/eau sur F5 complet, sinon NaN (la base)."""
    X0, Y0 = S["boite"]
    b = _blocs(S["f5"].astype(np.float64), pas // 5)
    complet = ~np.isnan(b).any(axis=2)
    terre = b > _blocs(S["pm5"].astype(np.float64), pas // 5)   # PM95 du maître de chaque maille de 5 m
    nt, n = terre.sum(axis=2), b.shape[2]
    est_terre = 2 * nt > n   # égalité → eau
    cote = np.where(est_terre[..., None], terre, ~terre)
    with np.errstate(invalid="ignore", divide="ignore"):
        moyenne = np.where(cote, b, 0.0).sum(axis=2) / cote.sum(axis=2)
    sortie = np.where(complet, moyenne, np.nan).astype(np.float32)
    R, C = sortie.shape
    xs, ys = np.meshgrid(X0 + pas * (np.arange(C) + 0.5), Y0 + pas * (np.arange(R) + 0.5))
    fait = np.zeros(sortie.shape, dtype=bool)
    for _, _, poly, cote_drague in S["drague"]:   # maîtres par rang, puis ordre du maître : le premier l'emporte
        dedans = ~fait & shapely.contains_xy(poly, xs, ys)
        sortie[dedans], fait[dedans] = cote_drague, True
    return sortie


def _base(S, pas, i, j):
    """Base au pas du niveau, mailles (i, j) (tableaux) : bilinéaire au centre (5 et 10 m), « eau seule » si la maille de
    25 m du nœud est en eau ; moyenne des mailles de 25 m (50 et 200 m) ; NaN hors du MNT de la base."""
    zb, (bx0, by0, bx1, by1) = S["base"]
    sortie = np.full(i.shape, np.nan, dtype=np.float32)
    if pas <= 10:
        x, y = (i + 0.5) * pas, (j + 0.5) * pas
        dedans = (x >= bx0) & (x <= bx1) & (y >= by0) & (y <= by1)
        (ox, oy), dc, dl = S["base_origine"], round((S["base_origine"][0] - bx0) / 25), round((S["base_origine"][1] - by0) / 25)
        u, v = (x[dedans] - ox) / 25 - 0.5, (y[dedans] - oy) / 25 - 0.5
        c = np.clip(np.floor(u).astype(int) + dc, 0, zb.shape[1] - 2)
        l = np.clip(np.floor(v).astype(int) + dl, 0, zb.shape[0] - 2)
        fx, fy = np.clip(u - (c - dc), 0.0, 1.0), np.clip(v - (l - dl), 0.0, 1.0)   # bord : valeur de la maille, sans extrapoler
        z = S["base64"]
        sortie[dedans] = ((1 - fx) * (1 - fy) * z[l, c] + fx * (1 - fy) * z[l, c + 1]
                          + (1 - fx) * fy * z[l + 1, c] + fx * fy * z[l + 1, c + 1])
        # eau seule : entre les coins en eau (non au-dessus de la PM95), poids renormalisés
        coins = ((l, c, (1 - fx) * (1 - fy)), (l, c + 1, fx * (1 - fy)), (l + 1, c, (1 - fx) * fy), (l + 1, c + 1, fx * fy))
        somme, poids = np.zeros(u.shape), np.zeros(u.shape)
        for a, b, w in coins:
            eau = S["base_eau"][a, b]
            somme += np.where(eau, w * z[a, b], 0.0)
            poids += np.where(eau, w, 0.0)
        lm = np.minimum(((y[dedans] - by0) // 25).astype(int), zb.shape[0] - 1)
        cm = np.minimum(((x[dedans] - bx0) // 25).astype(int), zb.shape[1] - 1)
        eau = S["base_eau"][lm, cm] & (poids > 0)
        sortie[dedans] = np.where(eau, somme / np.where(eau, poids, 1.0), sortie[dedans]).astype(np.float32)
    else:
        a = S["base_agr"][pas]
        c, l = i - round(bx0 / pas), j - round(by0 / pas)
        dedans = (c >= 0) & (c < a.shape[1]) & (l >= 0) & (l < a.shape[0])
        sortie[dedans] = a[l[dedans], c[dedans]]
    return sortie


def rectangle(z, x, y, pas=None):
    """Contour (shapely), (i0, j0) et taille (colonnes, lignes) du rectangle de mailles de la tuile, et ses mailles."""
    pas, poly = pas or PAS[z], shapely.Polygon(pyramide.contour(z, x, y))
    shapely.prepare(poly)
    xmin, ymin, xmax, ymax = poly.bounds
    i0, j0 = math.floor(xmin / pas), math.floor(ymin / pas)
    C, R = math.floor(xmax / pas) - i0 + 1, math.floor(ymax / pas) - j0 + 1
    i, j = np.meshgrid(i0 + np.arange(C), j0 + np.arange(R))
    possede = shapely.contains_xy(poly, (i + 0.5) * pas, (j + 0.5) * pas)
    return poly, i0, j0, C, R, i, j, possede


def grille(S, z, x, y):
    """(valeurs R × C float32 du Sud au Nord, i0, j0, possédées, mailles possédées venues d'un maître)."""
    pas = PAS[z]
    _, i0, j0, C, R, i, j, possede = rectangle(z, x, y)
    mosaique = S["f5"] if z == 15 else S["agr"][z]
    X0, Y0 = S["boite"]
    v = np.full((R, C), np.nan, dtype=np.float32)
    c, l = i - round(X0 / pas), j - round(Y0 / pas)
    dans = (c >= 0) & (c < mosaique.shape[1]) & (l >= 0) & (l < mosaique.shape[0])
    v[dans] = mosaique[l[dans], c[dans]]
    de_maitre = int((possede & ~np.isnan(v)).sum())
    manque = np.isnan(v)
    v[manque] = _base(S, pas, i[manque], j[manque])
    if pas <= 10:
        v[manque] = _toile(S, pas, i[manque], j[manque], v[manque])
    v[~possede] = np.nan
    return v, i0, j0, possede, de_maitre


def fonds_25(S, x, y):
    """Fonds de la base pour le moteur : MNT de la base tel quel sur les mailles de 25 m possédées par la tuile de 9."""
    _, i0, j0, C, R, i, j, possede = rectangle(9, x, y, 25)
    zb, (bx0, by0, _, _) = S["base"]
    c, l = i - round(bx0 / 25), j - round(by0 / 25)
    dans = possede & (c >= 0) & (c < zb.shape[1]) & (l >= 0) & (l < zb.shape[0])
    v = np.full((R, C), np.nan, dtype=np.float32)
    v[dans] = zb[l[dans], c[dans]]
    return v, i0, j0


def _ecrire(dossier, nom, v, i0, j0, pas):
    (dossier / f"{nom}.bin").write_bytes(v.astype("<f4").tobytes())
    (dossier / f"{nom}.json").write_bytes(texte({
        "format": FORMAT, "fichier": f"{nom}.bin", "type": "float32", "boutisme": "petit",
        "colonnes": v.shape[1], "lignes": v.shape[0], "pas_m": float(pas),
        "origine": {"x": i0 * pas, "y": j0 * pas},
        "calage": "centre_de_maille", "ordre_lignes": "sud_vers_nord", "unite": "m", "reference": "niveau moyen"}))


def produire(S, tuiles):
    """Écrit les tuiles ; rend {(z, x, y): (écrite, mailles sans source, secondes)}."""
    bilan = {}
    for z, x, y in tuiles:
        t = time.perf_counter()
        v, i0, j0, possede, de_maitre = grille(S, z, x, y)
        dossier = SORTIE / str(z) / str(x) / str(y)
        sans = int((possede & np.isnan(v)).sum())
        ecrite = (de_maitre > 0) if z == 15 else sans < possede.sum()
        if ecrite:
            dossier.mkdir(parents=True, exist_ok=True)
            _ecrire(dossier, "altitude", v, i0, j0, PAS[z])
            if z == 9:
                _ecrire(dossier, "fonds_25", *fonds_25(S, x, y), 25)
        else:
            for f in ("altitude.bin", "altitude.json", "fonds_25.bin", "fonds_25.json"):
                (dossier / f).unlink(missing_ok=True)
        bilan[(z, x, y)] = (ecrite, sans, time.perf_counter() - t)
    return bilan


def _empreintes(tuiles, fichiers=None):
    return {t: hashlib.sha256(b"".join((SORTIE / "/".join(map(str, t)) / f).read_bytes()
                                       for f in fichiers or ("altitude.bin", "altitude.json")
                                       + (("fonds_25.bin", "fonds_25.json") if t[0] == 9 else ()))).hexdigest()
            for t in tuiles}


def _lire(z, x, y):
    dossier = SORTIE / str(z) / str(x) / str(y)
    e = json.loads((dossier / "altitude.json").read_text(encoding="utf-8"))
    taille = (dossier / e["fichier"]).stat().st_size
    assert e["colonnes"] * e["lignes"] * 4 == taille, (z, x, y, "taille")
    assert e["origine"]["x"] % e["pas_m"] == 0 and e["origine"]["y"] % e["pas_m"] == 0 and e["pas_m"] == PAS[z], (z, x, y)
    return e, np.fromfile(dossier / e["fichier"], "<f4").reshape(e["lignes"], e["colonnes"])


def _attendue(S, z, i, j):
    """Seconde écriture de la règle des niveaux 13, 11 et 9, maille par maille, depuis les MNT, pas depuis F5 (MNT d'un
    maître dans son contour seulement ; base au 13 en bilinéaire « eau seule »)."""
    pas = PAS[z]
    cx, cy = (i + 0.5) * pas, (j + 0.5) * pas
    for _, _, poly, cote in S["drague"]:
        if poly.contains(shapely.Point(cx, cy)):
            return cote
    k = pas // 5
    xs, ys = [a.ravel() for a in np.meshgrid(i * pas + 2.5 + 5 * np.arange(k), j * pas + 2.5 + 5 * np.arange(k))]
    vals, pms = [None] * len(xs), [None] * len(xs)
    for m in S["maitres"]:
        zm, (x0, y0, _, _) = S["mnt"][m]
        for q in np.flatnonzero(shapely.contains_xy(S["contour"][m], xs, ys)):
            if vals[q] is None:
                vals[q] = float(zm[int((ys[q] - y0) // 5), int((xs[q] - x0) // 5)])
                pms[q] = S["pm95_maitre"][m]   # PM95 du maître de la maille
    if all(v is not None for v in vals):
        haut = [v for v, pm in zip(vals, pms) if v > pm]
        bas = [v for v, pm in zip(vals, pms) if not v > pm]
        choix = haut if len(haut) > len(bas) else bas
        return np.float32(math.fsum(choix) / len(choix))
    zb, (bx0, by0, bx1, by1) = S["base"]
    if pas == 10:
        return _toile_point(S, cx, cy, _base_point(S, cx, cy))
    c0, l0, k = round((i * pas - bx0) / 25), round((j * pas - by0) / 25), pas // 25
    if c0 < 0 or l0 < 0 or c0 + k > zb.shape[1] or l0 + k > zb.shape[0]:
        return np.float32(np.nan)
    return np.float32(math.fsum(float(v) for v in zb[l0:l0 + k, c0:c0 + k].ravel()) / (k * k))


def _base_point(S, cx, cy):
    """Seconde écriture de la base bilinéaire « eau seule » en un point (15 et 13)."""
    zb, (bx0, by0, bx1, by1) = S["base"]
    if not (bx0 <= cx <= bx1 and by0 <= cy <= by1):
        return np.float32(np.nan)
    (ox, oy), dc, dl = S["base_origine"], round((S["base_origine"][0] - bx0) / 25), round((S["base_origine"][1] - by0) / 25)
    u, v = (cx - ox) / 25 - 0.5, (cy - oy) / 25 - 0.5
    c = min(max(math.floor(u) + dc, 0), zb.shape[1] - 2)
    l = min(max(math.floor(v) + dl, 0), zb.shape[0] - 2)
    fx, fy = min(max(u - (c - dc), 0.0), 1.0), min(max(v - (l - dl), 0.0), 1.0)
    a, b, d, e = (float(zb[l, c]), float(zb[l, c + 1]), float(zb[l + 1, c]), float(zb[l + 1, c + 1]))
    E = S["base_eau"]
    if E[min(int((cy - by0) // 25), zb.shape[0] - 1), min(int((cx - bx0) // 25), zb.shape[1] - 1)]:
        somme = poids = 0.0
        for h, w, o in ((a, (1 - fx) * (1 - fy), E[l, c]), (b, fx * (1 - fy), E[l, c + 1]), (d, (1 - fx) * fy, E[l + 1, c]),
                        (e, fx * fy, E[l + 1, c + 1])):
            if o:
                somme, poids = somme + w * h, poids + w
        if poids > 0:
            return np.float32(somme / poids)
    return np.float32((1 - fx) * (1 - fy) * a + fx * (1 - fy) * b + (1 - fx) * fy * d + fx * fy * e)


def controler(S, zone, ecrites):
    """Contrôles par assert sur ce qui est écrit dans build/monde/ (tuiles `ecrites`)."""
    lues = {t: _lire(*t) for t in ecrites}
    # 1. en-têtes et propriété des mailles dans les fichiers : NaN hors des mailles de la tuile
    for (z, x, y), (e, g) in lues.items():
        _, i0, j0, C, R, _, _, possede = rectangle(z, x, y)
        assert (e["origine"]["x"], e["origine"]["y"], e["colonnes"], e["lignes"]) == (i0 * PAS[z], j0 * PAS[z], C, R)
        assert np.isnan(g[~possede]).all(), ((z, x, y), "valeur hors des mailles de la tuile")
    print(f"controle : {len(lues)} en-tetes relus (colonnes x lignes x 4 = taille, origine multiple du pas), "
          "NaN hors des mailles possedees")
    # 2. niveau 15 : maille d'un contour = MNT de son maître, au bit près
    compte, hors, toile, rng = dict.fromkeys(S["maitres"], 0), 0, 0, np.random.default_rng(GRAINE)
    for (z, x, y), (e, g) in lues.items():
        if z != 15:
            continue
        _, i0, j0, C, R, i, j, possede = rectangle(z, x, y)
        cx, cy = (i + 0.5) * 5, (j + 0.5) * 5
        dehors = possede & ~np.logical_or.reduce([shapely.contains_xy(S["contour"][m], cx, cy) for m in S["maitres"]])
        base = _base(S, 5, i[dehors], j[dehors])
        assert g[dehors].tobytes() == _toile(S, 5, i[dehors], j[dehors], base).tobytes(), ((z, x, y), "hors contours")
        drague = shapely.contains_xy(S["toile"]["exclu"], cx[dehors], cy[dehors])   # fond dragué hors contour : sans toile
        assert g[dehors][drague].tobytes() == base[drague].tobytes(), ((z, x, y), "toile dans un fond dragué")
        toile += int(((g[dehors] != base) & ~np.isnan(base)).sum())
        for q in rng.choice(np.flatnonzero(dehors), size=min(20, int(dehors.sum())), replace=False):
            attendu = _toile_point(S, cx.flat[q], cy.flat[q], _base_point(S, cx.flat[q], cy.flat[q]))
            assert g.flat[q].tobytes() == attendu.tobytes(), ((z, x, y), q)
        hors += int(dehors.sum())
        for m in S["maitres"]:
            zm, (x0, y0, _, _) = S["mnt"][m]
            dedans = possede & shapely.contains_xy(S["contour"][m], cx, cy)
            attendu = zm[((cy[dedans] - y0) // 5).astype(int), ((cx[dedans] - x0) // 5).astype(int)]
            assert g[dedans].tobytes() == attendu.astype("<f4").tobytes(), ((z, x, y), m)
            compte[m] += int(dedans.sum())
    print("controle : niveau 15, mailles des contours egales au MNT maitre au bit pres : "
          + ", ".join(f"{m} {n}" for m, n in compte.items())
          + f" ; {hors} mailles hors des contours egales a la base (eau seule) et a sa toile ({toile} changees par la "
          "toile, aucune dans un fond drague), aucune tiree d'un MNT de maitre")
    # 2b. toile au 15 et au 13 : bords et nœuds changés par elle en mer de la base, relue ici (centre de leur maille de
    # 25 m hors de LNDARE_A de son maître et sous la PM95 du lieu en float32), hors contours et fonds dragués
    terre = shapely.union_all([shapely.union_all(shapely.from_wkb(
        pyogrio.raw.read(MAITRES / nom / "maitre.gpkg", layer="LNDARE_A")[2])) for nom in zone["base"]])
    zb, (bx0, by0, _, _) = S["base"]

    def en_mer(px, py):
        if not px.size:
            return True
        l, c = ((py - by0) // 25).astype(int), ((px - bx0) // 25).astype(int)
        cx, cy = bx0 + 25 * (c + 0.5), by0 + 25 * (l + 0.5)
        return not shapely.contains_xy(terre, cx, cy).any() and (zb[l, c] < surface("PM95", cx, cy).astype(np.float32)).all()
    assert en_mer(*S["toile"]["xy"].T), "bord de toile hors de la mer de la base"
    sans, n = dict(S, toile=dict(S["toile"], xy=np.empty((0, 2)))), {15: 0, 13: 0}
    for (z, x, y), (e, g) in lues.items():
        if z in n:
            _, i0, j0, C, R, i, j, possede = rectangle(z, x, y)
            b = grille(sans, z, x, y)[0]
            ch = possede & ~np.isnan(b) & (g != b)
            px, py = (i[ch] + 0.5) * PAS[z], (j[ch] + 0.5) * PAS[z]
            assert en_mer(px, py) and not shapely.contains_xy(S["toile"]["exclu"], px, py).any(),                 ((z, x, y), "toile hors de la mer de la base")
            n[z] += int(ch.sum())
    print(f"controle : toile, {len(S['toile']['xy'])} mailles de bord et {n[15]} noeuds de 15, {n[13]} de 13 changes, tous "
          "en mer de la base (ni LNDARE_A, ni plan d'eau a la PM95 du lieu), hors contours et fonds dragues")
    # 3. chaque maille d'un niveau à une seule tuile, aucune manquante dans l'union des contours (toutes les tuiles du niveau)
    for z in (15, 13, 11, 9):
        pas, rects = PAS[z], [rectangle(z, x, y) for x, y in zone[f"tuiles_{z}"]]
        I0, J0 = min(r[1] for r in rects), min(r[2] for r in rects)
        I1, J1 = max(r[1] + r[3] for r in rects), max(r[2] + r[4] for r in rects)
        nombre, couvert = np.zeros((J1 - J0, I1 - I0), dtype=np.int8), np.zeros((J1 - J0, I1 - I0), dtype=bool)
        for _, i0, j0, C, R, _, _, possede in rects:
            nombre[j0 - J0:j0 - J0 + R, i0 - I0:i0 - I0 + C] += possede
            couvert[j0 - J0:j0 - J0 + R, i0 - I0:i0 - I0 + C] = True
        union = shapely.union_all([r[0] for r in rects])
        jj, ii = np.nonzero(couvert & (nombre == 0))
        trous = shapely.contains_xy(union, (ii + I0 + 0.5) * pas, (jj + J0 + 0.5) * pas).sum()
        assert nombre.max() <= 1 and trous == 0, (z, int(nombre.max()), int(trous))
        print(f"controle : niveau {z}, {len(rects)} tuiles, {int(nombre.sum())} mailles chacune a une seule tuile, "
              "aucune manquante dans l'union des contours")
    # 4. niveaux 13, 11, 9 : seconde écriture de la règle sur un tirage ; fonds dragués du 13 à leur cote
    rng = np.random.default_rng(GRAINE)
    for z in (13, 11, 9):
        mailles = []
        for (zz, x, y), (e, g) in lues.items():
            if zz == z:
                _, i0, j0, C, R, i, j, possede = rectangle(z, x, y)
                ll, cc = np.nonzero(possede)
                mailles += [(i0 + c, j0 + l, g[l, c]) for l, c in zip(ll.tolist(), cc.tolist())]
        if not mailles:
            continue
        tirees = rng.choice(len(mailles), size=min(TIRAGE, len(mailles)), replace=False)
        for q in tirees:
            i, j, ecrit = mailles[q]
            attendu = _attendue(S, z, i, j)
            assert np.float32(ecrit).tobytes() == attendu.tobytes(), (z, i, j, ecrit, attendu)
        print(f"controle : niveau {z}, {len(tirees)} mailles tirees sur {len(mailles)} recalculees, egales au bit pres")
    n = 0
    for (z, x, y), (e, g) in lues.items():
        if z != 13:
            continue
        _, i0, j0, C, R, i, j, possede = rectangle(z, x, y)
        cx, cy, fait = (i + 0.5) * 10, (j + 0.5) * 10, ~possede
        for _, ident, poly, cote in S["drague"]:   # le premier fond dragué qui contient le centre donne la cote
            dedans = ~fait & shapely.contains_xy(poly, cx, cy)
            assert (g[dedans] == cote).all(), ((z, x, y), ident)
            fait |= dedans
            n += int(dedans.sum())
    print(f"controle : niveau 13, {n} mailles dans un fond drague, a sa cote")
    # 5. fonds_25 : chaque maille du MNT de la base dans une seule tuile de 9, aucune manquante, valeurs au bit près
    zb, (bx0, by0, _, _) = S["base"]
    nombre, rebuilt = np.zeros(zb.shape, dtype=np.int8), np.full(zb.shape, np.nan, dtype=np.float32)
    for x, y in zone["tuiles_9"]:
        dossier = SORTIE / "9" / str(x) / str(y)
        e = json.loads((dossier / "fonds_25.json").read_text(encoding="utf-8"))
        g = np.fromfile(dossier / e["fichier"], "<f4").reshape(e["lignes"], e["colonnes"])
        _, i0, j0, C, R, i, j, possede = rectangle(9, x, y, 25)
        assert (e["pas_m"], e["origine"], e["colonnes"], e["lignes"]) == (25.0, {"x": i0 * 25, "y": j0 * 25}, C, R), (x, y)
        assert np.isnan(g[~possede]).all(), ((9, x, y), "fonds_25 hors des mailles de la tuile")
        c, l = i[possede] - round(bx0 / 25), j[possede] - round(by0 / 25)
        dans = (c >= 0) & (c < zb.shape[1]) & (l >= 0) & (l < zb.shape[0])
        nombre[l[dans], c[dans]] += 1
        rebuilt[l[dans], c[dans]] = g[possede][dans]
    # la base déborde de l'union des tuiles de 9 : ces mailles n'ont pas de tuile, NaN dans rebuilt
    jj, ii = np.nonzero(nombre == 0)
    union = shapely.union_all([rectangle(9, x, y)[0] for x, y in zone["tuiles_9"]])
    hors = ~shapely.contains_xy(union, bx0 + 25 * (ii + 0.5), by0 + 25 * (jj + 0.5))
    assert nombre.max() == 1 and hors.all(), (int(nombre.max()), int((~hors).sum()))
    sel = nombre == 1
    assert rebuilt[sel].tobytes() == zb[sel].tobytes(), "fonds_25 different du MNT de la base"
    print(f"controle : fonds_25, {int((sel & ~np.isnan(zb)).sum())} mailles de la base ({len(zone['base'])} fenetre(s)) "
          "chacune dans une seule tuile de 9, aucune manquante dans l'union des contours, egales au MNT au bit pres ; "
          f"{int((~np.isnan(zb[jj, ii]) & hors).sum())} mailles de la base hors de toute tuile de 9")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tuile", action="append", default=[], help="z/x/y (répétable) : ces tuiles seules")
    ap.add_argument("--controle", action="store_true", help="deux passes (mêmes SHA-256), puis contrôles par assert")
    a = ap.parse_args()
    demandees = {tuple(int(v) for v in t.split("/")) for t in a.tuile}
    monde = pyramide.lire_monde()
    inconnues = demandees - {(n, x, y) for zone in monde["zones"] for n in (15, 13, 11, 9) for x, y in zone[f"tuiles_{n}"]}
    assert not inconnues, f"tuiles hors de la fiche du monde : {sorted(inconnues)}"
    for zone in monde["zones"]:
        listees = [(z, x, y) for z in (15, 13, 11, 9) for x, y in zone[f"tuiles_{z}"]]
        tuiles = [t for t in listees if not demandees or t in demandees]
        t0 = time.perf_counter()
        S = preparer(zone, monde)
        print(f"zone {zone['nom']} : sources preparees en {time.perf_counter() - t0:.1f} s ; maitres {S['maitres']}, "
              f"PM95 {S['pm95']} m, {len(S['drague'])} fonds dragues")
        f25 = [t for t in tuiles if t[0] == 9 and (SORTIE / "/".join(map(str, t)) / "fonds_25.bin").exists()]
        f25_avant = _empreintes(f25, ("fonds_25.bin", "fonds_25.json"))
        bilan = produire(S, tuiles)
        for z in (15, 13, 11, 9):
            de = {t: b for t, b in bilan.items() if t[0] == z}
            if not de:
                continue
            non = [f"{x}/{y}" for (_, x, y), b in de.items() if not b[0]]
            sans = {f"{x}/{y}": b[1] for (_, x, y), b in de.items() if b[0] and b[1]}
            duree = sum(b[2] for b in de.values())
            print(f"niveau {z} : {len(de) - len(non)} ecrites, {len(non)} non ecrites {non} ; "
                  f"mailles sans source {sans or 0} ; {duree:.1f} s ({duree / len(de):.2f} s par tuile)")
        if a.controle:
            ecrites = [t for t, b in bilan.items() if b[0]]
            premiere = _empreintes(ecrites)
            produire(S, tuiles)
            assert _empreintes(ecrites) == premiere, "deux passes, octets differents"
            print(f"controle : deux passes de suite, memes SHA-256 sur {len(ecrites)} tuiles")
            assert _empreintes(f25, ("fonds_25.bin", "fonds_25.json")) == f25_avant, "fonds_25 change"
            print(f"controle : fonds_25 de {len(f25)} tuiles de 9 aux memes SHA-256 qu'avant la production")
            controler(S, zone, ecrites)


if __name__ == "__main__":
    main()
