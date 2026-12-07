# ETDEL © 2026 — étude du raccord (R3, toile) : données communes, variantes des grilles en mémoire, lectures, contrôles
"""Repris de l'étude des fonds de la base (journal/fonds_base_etude/commun.py), mis au monde 2dfed40bc54f (fonds_25).
Lit seulement (build/monde 2dfed40bc54f, maîtres, dérivés et cellule de la base) ; n'écrit rien hors du scratchpad.
Lancé depuis chantiers\\3D avec le Python de Monde ; le pytheas du chantier `pyramide` est importé, sans rien y écrire."""

import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
DEPOT = r"D:\CLAUDE_CODE\_SIMU\chantiers\3D"
sys.path[:0] = [DEPOT, r"D:\CLAUDE_CODE\_SIMU\chantiers\pyramide"]
os.chdir(DEPOT)

import json
import math
import time
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
import rasterio.features
import rasterio.transform
import shapely

from maree.evaluation import surface
from outils.chemins import BUILD, MAITRES
from outils.monde_3d import grilles, pyramide
from outils.monde_recette import recette as R
from pytheas.commun.bathymetrie import BathymetrieNiveaux, _bilineaire_eau, _Mosaique

PREC = R.PRECISION
ICI = Path(__file__).resolve().parent
PAS = grilles.PAS
HA = 25 * 25 / 1e4   # ha par maille de 25 m


def t(msg, t0=[time.perf_counter()]):
    print(f"[{time.perf_counter() - t0[0]:6.1f} s] {msg}", flush=True)


# ---------------------------------------------------------------- données
monde = pyramide.lire_monde()
(zone,) = [z for z in monde["zones"] if z["nom"] == "embouchure_seine"]
S = grilles.preparer(zone, monde)
t("grilles.preparer fait")
zb, (bx0, by0, bx1, by1) = S["base"]
NL, NC = zb.shape
X, Y = np.meshgrid(bx0 + 25 * (np.arange(NC) + 0.5), by0 + 25 * (np.arange(NL) + 0.5))
ZH = surface("ZH", X, Y).astype(float)
PM = surface("PM95", X, Y).astype(float) + 0.01   # ESTIME : 1 cm, plans d'eau de la base posés à la PM95 (float32)
ALTB = zb.astype(float)
fiches = {m: grilles._fiche(m) for m in ("base", *S["maitres"])}
autres = shapely.union_all([S["contour"][m] for m in S["maitres"]])
shapely.prepare(autres)
contour_base = shapely.Polygon(fiches["base"]["emprise"]["contour"])
shapely.prepare(contour_base)
TRANSFORM = rasterio.transform.from_origin(bx0, by1, 25, 25)


def graver(formes, **o):
    return rasterio.features.rasterize(formes, out_shape=(NL, NC), transform=TRANSFORM, **o)[::-1]


EXCLUS = graver([(autres, 1)], dtype="uint8") == 1
DANS_BASE = graver([(contour_base, 1)], dtype="uint8") == 1
DERIVES = BUILD / "derives" / "base" / "derives_u3.gpkg"
CELLULE = BUILD / "monde" / "ecdis" / "ENC_ROOT" / "XX3SEINE.000"


def semer(lignes):
    return np.vstack([np.column_stack((c := shapely.get_coordinates(shapely.segmentize(o["geom"], 12.5)),
                                       np.full(len(c), o["VALDCO"]))) for o in lignes] + [np.empty((0, 3))])


def jeu_derives(chemin=DERIVES):
    zones = [(o["geom"], o["DRVAL1"]) for o in R.lire_couche(chemin, "DEPARE_A")]
    sondes = np.array([(o["geom"].x, o["geom"].y, o["sonde"]) for o in R.lire_couche(chemin, "SOUNDG_P")]).reshape(-1, 3)
    return "dérivés", zones, sondes, semer(R.lire_couche(chemin, "DEPCNT_L")), 0.0


def jeu_cellule(CELLULE=CELLULE):
    import pyogrio
    couches = {c for c, _ in pyogrio.list_layers(CELLULE)}
    lus = {c: [dict(o, geom=o["geom"] if c == "SOUNDG" or o["geom"] is None else R.vers_plan(o["geom"]))
               for o in R.lire_couche(CELLULE, c)] if c in couches else []
           for c in ("DEPARE", "DRGARE", "SOUNDG", "DEPCNT")}
    zones = [(o["geom"], o["DRVAL1"]) for c in ("DEPARE", "DRGARE") for o in lus[c] if o["DRVAL1"] is not None]
    sondes = [np.column_stack((*R.PROJ(c[:, 0], c[:, 1]), c[:, 2])) for o in lus["SOUNDG"]
              for c in [shapely.get_coordinates(o["geom"], include_z=True)]]
    return "cellule", zones, np.vstack(sondes + [np.empty((0, 3))]), semer(lus["DEPCNT"]), R.UNITE_S57


def preparer_jeu(jeu):
    """Carte gravée aux centres des mailles de 25 m (la plus profonde gravée en dernier), hors des autres maîtres."""
    nom, zones, sondes, iso, limite = jeu
    carte = graver(sorted(zones, key=lambda z: z[1]), fill=np.nan, dtype="float64")
    if limite:
        carte[graver([(z.boundary.buffer(limite), 1) for z, _ in zones], dtype="uint8") == 1] = np.nan
    carte[EXCLUS] = np.nan
    sondes = sondes[~shapely.contains_xy(autres, sondes[:, 0], sondes[:, 1])]
    iso = iso[~shapely.contains_xy(autres, iso[:, 0], iso[:, 1])]
    return {"nom": nom, "carte": carte, "sondes": sondes, "iso": iso}


def indices(x, y):
    return (np.clip(((np.asarray(y) - by0) // 25).astype(int), 0, NL - 1),
            np.clip(((np.asarray(x) - bx0) // 25).astype(int), 0, NC - 1))


# ---------------------------------------------------------------- mosaïques du monde
INDEX = json.loads((BUILD / "monde" / "tuiles" / "index.json").read_text(encoding="utf-8"))
TUILES = {z: [(u["x"], u["y"]) for u in INDEX["tuiles"] if u["z"] == z and "altitude.json" in u["fichiers"]]
          for z in (15, 13, 11, 9)}


def mosaiques_livrees():
    """{z: (i0, j0, valeurs, pas)} des grilles livrées, fonds_25 compris (clé 25)."""
    return {z: (*v, R.PAS_LECTURE[z]) for z, v in R.mosaiques(BUILD / "monde")[0].items()}


def assembler(Sv, garder15=True):
    """Grilles de toutes les tuiles écrites de l'index, recalculées par grilles.grille sur Sv, posées par niveau."""
    sortie = {}
    for z in (15, 13, 11, 9):
        p = PAS[z]
        morceaux = []
        for x, y in TUILES[z]:
            v, i0, j0, possede, de_maitre = grilles.grille(Sv, z, x, y)
            if z == 15 and not de_maitre:   # § 7.5.2, règle 5 : tuile de 15 sans maître non écrite
                continue
            morceaux.append((i0, j0, v))
        I0, J0 = min(m[0] for m in morceaux), min(m[1] for m in morceaux)
        I1 = max(m[0] + m[2].shape[1] for m in morceaux)
        J1 = max(m[1] + m[2].shape[0] for m in morceaux)
        a = np.full((J1 - J0, I1 - I0), np.nan, np.float32)
        for i0, j0, v in morceaux:
            fen = a[j0 - J0:j0 - J0 + v.shape[0], i0 - I0:i0 - I0 + v.shape[1]]
            ok = ~np.isnan(v)
            fen[ok] = v[ok]
        sortie[z] = (I0, J0, a)
    return sortie


def agreger(f, pm95, k, regle):
    """Blocs k × k de f (float64, NaN = absent) : (valeur, complet). Règles : A majorité (égalité → eau) et moyenne du
    côté ; M moyenne simple (base d'aujourd'hui au 11 et au 9) ; B eau dès une sous-maille, moyenne de l'eau ; C eau dès
    une sous-maille, la plus profonde."""
    b = grilles._blocs(f, k)
    complet = ~np.isnan(b).any(axis=2)
    eau = b <= pm95
    n_eau = eau.sum(axis=2)
    with np.errstate(invalid="ignore", divide="ignore"):
        if regle == "M":
            v = b.mean(axis=2)
        elif regle == "A":
            cote = np.where((2 * (k * k - n_eau) > k * k)[..., None], ~eau, eau)
            v = np.where(cote, b, 0.0).sum(axis=2) / cote.sum(axis=2)
        elif regle == "B":
            cote = np.where((n_eau > 0)[..., None], eau, ~eau)
            v = np.where(cote, b, 0.0).sum(axis=2) / cote.sum(axis=2)
        elif regle == "C":
            v = np.where(n_eau > 0, np.nanmin(np.where(complet[..., None], b, 0.0), axis=2),
                         np.where(~eau, b, 0.0).sum(axis=2) / np.maximum((~eau).sum(axis=2), 1))
    return v, complet


def variante_regle(regle, f5=None):
    """S avec la règle `regle` aux niveaux 13, 11 et 9 (F5 et base) ; `f5` : un autre champ à 5 m."""
    Sv = dict(S)
    if f5 is not None:
        Sv["f5"] = f5
    X0, Y0 = S["boite"]
    agr = {}
    for z in (13, 11, 9):
        p = PAS[z]
        v, complet = agreger(Sv["f5"].astype(np.float64), S["pm95"], p // 5, regle)
        sortie = np.where(complet, v, np.nan).astype(np.float32)
        R_, C_ = sortie.shape
        xs, ys = np.meshgrid(X0 + p * (np.arange(C_) + 0.5), Y0 + p * (np.arange(R_) + 0.5))
        fait = np.zeros(sortie.shape, bool)
        for _, _, poly, cote in S["drague"]:
            dedans = ~fait & shapely.contains_xy(poly, xs, ys)
            sortie[dedans], fait[dedans] = cote, True
        agr[z] = sortie
    Sv["agr"] = agr
    Sv["base_agr"] = {p: agreger(S["base64"], S["pm95"], p // 25, "M" if regle == "A" else regle)[0].astype(np.float32)
                      for p in (50, 200)}
    return Sv


# ---------------------------------------------------------------- plancher de la carte (variantes F)
def plancher(carte):
    """Altitude la plus haute qu'une maille de 25 m peut porter sans que la carte soit plus profonde : ZH − DRVAL1 ;
    +inf hors de la carte (terre, autres maîtres)."""
    return np.where(np.isfinite(carte), ZH - carte - PREC / 2, np.inf)


def borner(mos, borne, niveaux, bilineaire, hors_autres=False):
    """Altitude de chaque nœud des niveaux `niveaux` ≤ la borne des mailles de 25 m qu'il sert : celles dont le centre
    est dans sa maille (lecture à la maille) ; avec `bilineaire`, celles dont le centre est à moins d'un pas de son
    centre (lecture bilinéaire du moteur). Pas < 25 m : la maille de 25 m qui contient le nœud."""
    sortie = dict(mos)
    for z in niveaux:
        p = PAS[z]
        I0, J0, a = mos[z][:3]
        a = a.copy()
        b = np.full(a.shape, np.inf)
        if p >= 25:
            ok = np.isfinite(borne)
            xc, yc, v = X[ok], Y[ok], borne[ok]
            if bilineaire:
                ilo, jlo = np.floor(xc / p - 1.5).astype(int) + 1, np.floor(yc / p - 1.5).astype(int) + 1
                decal = [(di, dj) for di in (0, 1) for dj in (0, 1)]
            else:
                ilo, jlo = np.floor(xc / p).astype(int), np.floor(yc / p).astype(int)
                decal = [(0, 0)]
            for di, dj in decal:
                c, l = ilo + di - I0, jlo + dj - J0
                dans = (c >= 0) & (c < a.shape[1]) & (l >= 0) & (l < a.shape[0])
                np.minimum.at(b, (l[dans], c[dans]), v[dans])
        else:
            jj, ii = np.mgrid[0:a.shape[0], 0:a.shape[1]]
            xn, yn = (ii + I0 + 0.5) * p, (jj + J0 + 0.5) * p
            l, c = indices(xn, yn)
            dedans = (xn >= bx0) & (xn < bx1) & (yn >= by0) & (yn < by1)
            b = np.where(dedans, borne[l, c], np.inf)
            if hors_autres:
                b[shapely.contains_xy(autres, xn, yn)] = np.inf
        fini = np.isfinite(a)
        a[fini] = np.minimum(a[fini], b[fini]).astype(np.float32)
        sortie[z] = (I0, J0, a)
    return sortie


# ---------------------------------------------------------------- lectures
def lire_maille(mos, x, y, ordre=None):
    """Le niveau le plus fin dont la maille qui contient le point a une valeur (recette)."""
    alt, niv = np.full(x.shape, np.nan), np.zeros(x.shape, np.int16)
    for z in ordre or sorted(mos, key=lambda z: mos[z][3] if len(mos[z]) > 3 else PAS[z]):
        I0, J0, a = mos[z][:3]
        p = mos[z][3] if len(mos[z]) > 3 else PAS[z]
        c, l = np.floor(x / p).astype(int) - I0, np.floor(y / p).astype(int) - J0
        dans = np.isnan(alt) & (c >= 0) & (c < a.shape[1]) & (l >= 0) & (l < a.shape[0])
        v = np.full(x.shape, np.nan)
        v[dans] = a[l[dans], c[dans]]
        prend = np.isnan(alt) & ~np.isnan(v)
        alt[prend], niv[prend] = v[prend], z
    return alt, niv


def niveaux_moteur(mos):
    """_Mosaique du moteur (cote au ZH avec zh = 0 : − altitude), du plus fin au plus grossier."""
    m = []
    for z, val in mos.items():
        I0, J0, a = val[:3]
        p = val[3] if len(val) > 3 else PAS[z]
        m.append(_Mosaique(z, (np.float32(0.0) - a).astype(np.float32), J0 * p + 0.5 * p, I0 * p + 0.5 * p, float(p),
                           z != 25))
    return tuple(sorted(m, key=lambda q: q.pas))


def lire_moteur(mos, x, y, physique=True):
    """BathymetrieNiveaux._cotes, niveau qui répond en plus : altitude (NaN hors du monde) et niveau."""
    niveaux = niveaux_moteur(mos)
    n, e = y.ravel().astype(float), x.ravel().astype(float)
    alt, niv = np.full(n.size, np.nan), np.zeros(n.size, np.int16)
    reste = np.arange(n.size)
    for m in niveaux:
        ok = BathymetrieNiveaux._repond(m, n[reste], e[reste])
        pris = reste[ok]
        if pris.size:
            cote = _bilineaire_eau(m.grille, m.n0, m.e0, m.pas, n[pris], e[pris], -S["pm95"]) if physique else \
                __import__("pytheas.commun.bathymetrie", fromlist=["_bilineaire"])._bilineaire(
                    m.grille, m.n0, m.e0, m.pas, n[pris], e[pris])
            alt[pris], niv[pris] = -cote, m.z
        reste = reste[~ok]
    return alt.reshape(x.shape), niv.reshape(x.shape)


def verifier_moteur(mos, k=20000):
    """Ma boucle face à BathymetrieNiveaux.cotes (la classe du chantier pyramide) sur k points tirés."""
    rng = np.random.default_rng(1)
    x, y = rng.uniform(bx0, bx1, k), rng.uniform(by0, by1, k)
    b = BathymetrieNiveaux(niveaux_moteur(mos), 0, 1, 0, 1, 100, (), cote_hors_monde=np.nan, cote_terre=-S["pm95"])
    attendu = -b.cotes(y, x)
    mien = lire_moteur(mos, x, y)[0]
    assert np.array_equal(np.isnan(attendu), np.isnan(mien)) and np.nanmax(np.abs(attendu - mien)) == 0.0


def lire(mos, lecture):
    return lire_maille(mos, X, Y) if lecture == "maille" else lire_moteur(mos, X, Y)


# ---------------------------------------------------------------- contrôle carte ≤ fond (comme la recette)
def controle(jeu, alt, niv):
    prof = ZH - alt
    carte = jeu["carte"]
    faux = carte > prof + PREC
    bord = np.pad(prof, 1, mode="edge")
    autour = np.max([bord[l:l + NL, c:c + NC] for l in range(3) for c in range(3)], axis=0)
    r = {"mailles": int(faux.sum()), "par_niveau": dict(sorted(Counter(niv[faux].tolist()).items(), reverse=True)),
         "max": float(np.nanmax(np.where(faux, carte - prof, np.nan))) if faux.any() else 0.0,
         "emergees": int((faux & (alt > PM)).sum()),
         "dehors": int((np.isfinite(carte) & np.isnan(prof)).sum()), "jugees": int(np.isfinite(carte).sum())}
    for quoi, pts, sous in (("sondes", jeu["sondes"], prof), ("iso", jeu["iso"], autour)):
        l, c = indices(pts[:, 0], pts[:, 1])
        ex = pts[:, 2] - sous[l, c]
        f = ex > PREC
        r[quoi] = int(f.sum())
        r[quoi + "_niv"] = dict(sorted(Counter(niv[l[f], c[f]].tolist()).items(), reverse=True))
    r["faux"] = faux
    return r


def resume(r):
    return (f"{r['mailles']} mailles {r['par_niveau']} (max {r['max']:.2f} m, émergées {r['emergees']}), "
            f"iso {r['iso']} {r['iso_niv']}, sondes {r['sondes']} ; jugées {r['jugees']}, hors monde {r['dehors']}")


# ---------------------------------------------------------------- coût au réalisme face au MNT de la base
def composantes(masque):
    """Nombre de taches (4-connexité) d'un masque, par rasterio.features.shapes."""
    if not masque.any():
        return 0
    return sum(1 for _, v in rasterio.features.shapes(masque[::-1].astype("uint8"), mask=masque[::-1],
                                                     transform=TRANSFORM, connectivity=4) if v == 1)


_COTE = {}


def distance_a_la_cote(masque_points, cote_de):
    """Distance (m) du centre de chaque maille de `masque_points` au trait de côte du MNT de la base (bord des mailles
    au-dessus de la PM95 du lieu)."""
    if "arbre" not in _COTE:
        terre = (ALTB > PM)
        bords = [shapely.get_parts(shapely.boundary(shapely.geometry.shape(g)))
                 for g, v in rasterio.features.shapes(terre[::-1].astype("uint8"), mask=terre[::-1],
                                                      transform=TRANSFORM, connectivity=4) if v == 1]
        segs = np.concatenate(bords)
        _COTE["arbre"] = shapely.STRtree(segs)
    pts = shapely.points(X[masque_points], Y[masque_points])
    if len(pts) == 0:
        return np.zeros(0)
    _, d = _COTE["arbre"].query_nearest(pts, return_distance=True, all_matches=False)
    return d


def realisme(alt, domaine=None):
    """Monde face au MNT de la base, aux centres des mailles de 25 m du contour de la base hors des autres maîtres."""
    D = DANS_BASE & ~EXCLUS & np.isfinite(alt) if domaine is None else domaine & np.isfinite(alt)
    eau_b, eau_m = ALTB <= PM, alt <= PM
    plus_prof = (ALTB - alt)   # > 0 : le monde est plus profond (plus bas) que la base
    out = {}
    for s in (1, 5):
        m = D & eau_b & (plus_prof > s)
        out[f"prof>{s}"] = (round(m.sum() * HA), composantes(m))
        m = D & eau_b & (plus_prof < -s)
        out[f"haut>{s}"] = (round(m.sum() * HA), composantes(m))
    decouvre_b = D & (ALTB > ZH) & eau_b
    perdu = decouvre_b & (alt <= ZH)
    out["decouvrant_perdu_ha"] = round(perdu.sum() * HA)
    out["decouvrant_base_ha"] = round(decouvre_b.sum() * HA)
    out["decouvrant_2m_ha"] = round((decouvre_b & (ZH - alt >= 2)).sum() * HA)
    # bancs : taches découvrantes de la base dont au moins la moitié ne découvre plus
    if decouvre_b.any():
        n_bancs = n_perdus = 0
        for g, v in rasterio.features.shapes(decouvre_b[::-1].astype("uint8"), mask=decouvre_b[::-1],
                                             transform=TRANSFORM, connectivity=4):
            if v != 1:
                continue
            n_bancs += 1
            poly = shapely.geometry.shape(g)
            xa, ya, xb, yb = poly.bounds
            l0, c0 = indices(xa + 1, ya + 1)
            l1, c1 = indices(xb - 1, yb - 1)
            sous = (slice(l0, l1 + 1), slice(c0, c1 + 1))
            dedans = graver_local(poly, sous)
            if dedans.sum() and (perdu[sous] & dedans).sum() * 2 >= dedans.sum():
                n_perdus += 1
        out["bancs"] = (n_bancs, n_perdus)
    t_e = D & ~eau_b & eau_m
    e_t = D & eau_b & ~eau_m
    out["terre_eau"] = (round(t_e.sum() * HA), round(float(distance_a_la_cote(t_e, None).max(initial=0))))
    out["eau_terre"] = (round(e_t.sum() * HA), round(float(distance_a_la_cote(e_t, None).max(initial=0))))
    return out


def graver_local(poly, sous):
    l0, l1, c0, c1 = sous[0].start, sous[0].stop, sous[1].start, sous[1].stop
    xs, ys = X[l0:l1, c0:c1], Y[l0:l1, c0:c1]
    return shapely.contains_xy(poly, xs, ys)
