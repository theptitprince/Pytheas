# ETDEL © 2026 — emprise de l'urbanisme visible du navire d'un port (§ 7.5.2, « Port d'une ville ») : calcul et carte
"""Emprise de l'urbanisme collé au port d'une zone et visible de l'eau navigable (docs/30_monde.md, § 7.5.2, « Port
d'une ville » ; décision d'ETDEL du 18/11/2026), par script, sans tracé à la main :

    python -m outils.monde_s57.urbanisme le_havre [--processus 8] [--reprendre]

--reprendre : reprend les bâtiments vus du dernier lancer de rayons (build/apercus/<zone>/urbanisme_vus.json).

Rien n'est écrit au dépôt : l'outil imprime la clé `urbanisme` de [terre.bati] (surfaces en mètres Lambert Manche), à
recopier dans la fiche de la zone, et dessine la carte build/apercus/<zone>/urbanisme.png. Le bâti de la BD TOPO dont
le centre est dans cette emprise entre au maître comme celui du rectangle de la zone (bati.py).

Méthode :
- Bâti : IGN, BD TOPO ([sources].bati), bâtiments et réservoirs dont le centre est dans la boîte des rectangles des
  maîtres de la zone fine (config/monde.toml) élargie de PORTEE ; égout et faîtage comme bati.py (altitudes NGF-IGN69
  ramenées au NM), sans le recours au MNS : un bâtiment sans hauteur à la BD TOPO ne masque rien et n'est pas jugé.
- Ville continue avec le port : bâtiments à moins de CONTINU les uns des autres, de proche en proche, jusqu'à un
  bâtiment dont le centre est dans le rectangle d'un maître de la zone fine (INSEE, définition de l'unité urbaine :
  « zone de bâti continu », sans « coupure de plus de 200 mètres entre deux constructions »).
- Ville du port : ses communes (décision d'ETDEL du 18/11/2026 : « urbanisme du Havre… et tout ce qui est collé au
  Havre (donc jusqu'à Sainte-Adresse compris) », cap de la Hève inclus) : COMMUNES, limites d'OpenStreetMap
  (boundary=administrative, admin_level=8, ref:INSEE ; extrait [habillage].osm de la fiche, ODbL). Seul le bâti dont le
  centre y est est candidat.
- Terrain : celui du monde (grilles.py) : MNT du maître dont le contour contient la maille, par rang, sinon la base
  (mosaïque des MNT de 25 m de ses fenêtres, grilles._bases, bilinéaire aux centres des mailles de PAS) ;
  rééchantillonné à PAS au plus proche.
- Eau navigable : maille dont le fond est à plus de FOND sous le ZH de la fiche (MNT du maître dans son contour, maille
  de 25 m de la base ailleurs), hors bâti. Observateurs : ses mailles tous les PAS_OBS, à moins de PORTEE d'un bâtiment
  candidat (ville continue, centre hors des rectangles des maîtres), œil à OEIL au-dessus du NM.
- Vu : lancer de rayons sur la grille (comme l'étude du front de mer du 18/11/2026) : NAZ azimuts, pas PAS jusqu'à
  PORTEE, abaissement d²(1 − k)/2R (réfraction k = K_REFR) ; masques : terrain, et bâti à son faîtage ; façade vue : part
  du mur sous l'égout au-dessus du sol et de l'horizon des mailles d'avant, à l'entrée du rayon dans l'emprise ; un
  bâtiment est vu quand un observateur au moins en voit SEUIL. Ni MNS, ni arbres, ni modèles de la banque : borne haute.
- Emprise : bâtiments candidats vus, fermés de CONTINU (dilatés de CONTINU / 2 puis érodés d'autant : les bâtiments
  entre deux vus à moins de CONTINU l'un de l'autre y entrent), trous comblés, moins les rectangles des maîtres de la
  zone fine (le sien entre déjà, ceux des autres sont à leur maître), simplifiée à SIMPLIFIE après une marge d'autant ;
  plus l'emprise au sol, élargie de SIMPLIFIE, des modèles positionnés de la bibliothèque d'ETDEL ([sources].bibliotheque)
  dans les communes de FORCEES (cap de la Hève inclus, décision d'ETDEL du 18/11/2026).
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse   # noqa: E402
import contextlib   # noqa: E402
import json   # noqa: E402
import multiprocessing   # noqa: E402
import tempfile   # noqa: E402
import time   # noqa: E402
import tomllib   # noqa: E402
from pathlib import Path   # noqa: E402

import matplotlib   # noqa: E402
import numpy as np   # noqa: E402
import rasterio   # noqa: E402
import rasterio.features   # noqa: E402
import pyogrio.raw   # noqa: E402
import shapely   # noqa: E402

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES   # noqa: E402
from outils.monde_3d import generer, grilles   # noqa: E402
from outils.monde_s57 import bati, squelette, terre   # noqa: E402
from pytheas.commun import geo   # noqa: E402

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402

from outils.monde_s57.apercu import _surfaces   # noqa: E402

OEIL = 25.0        # m au-dessus du NM : ESTIME, œil à la passerelle d'un ferry (consigne de la tâche du 18/11/2026)
PORTEE = 3000.0    # m : bâti vu jusqu'à cette distance (consigne de la tâche du 18/11/2026)
FOND = 2.0         # m sous le ZH : eau navigable (consigne de la tâche du 18/11/2026)
PAS = 2.0          # m : grille du lancer de rayons (étude du front de mer)
PAS_OBS = 100.0    # m : ESTIME, maille des observateurs (étude du front de mer : 100 m à l'œil de 10 m, 76 % des
                   # bâtiments vus à 25 m, la fermeture de CONTINU comblant les manques)
SEUIL = 10.0       # m² de façade vue d'un observateur : ESTIME, une baie et demie (étude du front de mer)
CONTINU = 200.0    # m : coupure qui sépare deux bâtis (INSEE, unité urbaine)
NAZ = 3600         # azimuts, tous les 0,1° (étude du front de mer)
K_REFR, RAYON_TERRE = 0.13, 6371000.0   # réfraction standard et rayon terrestre (étude du front de mer)
COMMUNES = ("76351", "76552")   # code INSEE : Le Havre, Sainte-Adresse (décision d'ETDEL du 18/11/2026)
FORCEES = ("76552",)            # Sainte-Adresse : ses modèles entrent à l'emprise, vus ou non (cap de la Hève inclus)
SIMPLIFIE = 5.0    # m : ESTIME, simplification de l'emprise, après une marge d'autant (centres des vus gardés dedans)


def fiche_de(nom: str) -> dict:
    return tomllib.loads((CONFIG / "zones" / f"{nom}.toml").read_text(encoding="utf-8"))


def rectangle(fiche: dict):
    return shapely.box(*(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max")))


def communes(fiche: dict) -> dict:
    """{code INSEE: surface en Lambert Manche} des COMMUNES, limites d'OpenStreetMap ([habillage].osm de la fiche)."""
    meta, _, wkb, champs = pyogrio.raw.read(SOURCES / fiche["habillage"]["osm"], layer="multipolygons",
                                            where="boundary='administrative' AND admin_level='8'",
                                            columns=["other_tags"])
    lues = {}
    for etiquettes, g in zip(champs[0], shapely.from_wkb(wkb)):
        code = next((c for c in COMMUNES if f'"ref:INSEE"=>"{c}"' in (etiquettes or "")), None)
        if code:
            lues[code] = shapely.transform(g, lambda q: np.column_stack(geo.geo_vers_monde(q[:, 1], q[:, 0])))
    assert set(lues) == set(COMMUNES), f"communes absentes de l'extrait OSM : {set(COMMUNES) - set(lues)}"
    return lues


def emprise_modele(chemin: Path, x: float, y: float):
    """Emprise au sol d'un modèle de la bibliothèque (un maillage, X à l'Est vrai, Z au Sud vrai, origine au point de
    sa fiche) posée en Lambert Manche : ses triangles vus de dessus, tournés de la convergence."""
    g, (binaire,) = generer.lire_gltf(chemin)
    triangles = shapely.polygons(np.concatenate([
        generer.tableau(g, binaire, q["attributes"]["POSITION"]).astype(float)[
            generer.tableau(g, binaire, q["indices"]).astype(int).reshape(-1, 3)][:, :, [0, 2]] * (1, -1)
        for m in g["meshes"] for q in m["primitives"]]))
    return generer.poser(shapely.union_all(triangles[shapely.area(triangles) > 1e-4]), x, y,
                         -float(geo.convergence(x, y)))


def hauteurs(o: dict, nm: float) -> tuple[float, float] | None:
    """(égout, faîtage) en m NM d'un objet de la BD TOPO, règle de bati.py sans le MNS ; None sans hauteur."""
    egout = o["altitude_minimale_toit"]
    if not egout and o["altitude_minimale_sol"] is not None and o["hauteur"]:
        egout = o["altitude_minimale_sol"] + o["hauteur"]
    if not egout:
        return None
    return egout - nm, max(o["altitude_maximale_toit"] or egout, egout) - nm


def terrain_du_monde(zone: dict, cadre, dossier: Path, zh: float):
    """Terrain (m NM) et eau navigable sur la grille de PAS du cadre (ligne 0 au Nord), écrits dans `dossier`."""
    x0, y0, x1, y1 = cadre
    nc, nl = round((x1 - x0) / PAS), round((y1 - y0) / PAS)
    terrain = np.lib.format.open_memmap(dossier / "terrain.npy", "w+", "float32", (nl, nc))
    eau = np.lib.format.open_memmap(dossier / "eau.npy", "w+", "bool", (nl, nc))
    zb, (bx0, by0), (dl, dc) = grilles.base_mosaique(zone["base"])   # fenêtres dans l'ordre de la fiche, ligne 0 au Sud
    maitres, transformation = [], rasterio.transform.from_origin(x0, y1, PAS, PAS)
    for m in zone["maitres"]:
        with rasterio.open(MAITRES / m / "mnt_maitre.tif") as f:
            maitres.append((f.read(1), f.bounds, f.res[0]))
    # maître de chaque maille, par rang (centre dans son contour) : le premier est dessiné le dernier
    qui = rasterio.features.rasterize(
        [(shapely.Polygon(fiche_de(m)["emprise"]["contour"]), k + 1) for k, m in reversed(list(enumerate(
            zone["maitres"])))], (nl, nc), transform=transformation, fill=0, dtype="uint8")
    xs = x0 + (np.arange(nc) + 0.5) * PAS
    bloc = 500
    for r0 in range(0, nl, bloc):
        ys = y1 - (np.arange(r0, min(r0 + bloc, nl)) + 0.5) * PAS
        X, Y = np.meshgrid(xs, ys)
        # base : bilinéaire aux centres des mailles de 25 m (grilles._base), maille la plus proche pour l'eau
        u, v = (X - bx0) / 25 - 0.5, (Y - by0) / 25 - 0.5
        c = np.clip(np.floor(u).astype(int) + dc, 0, zb.shape[1] - 2)
        l = np.clip(np.floor(v).astype(int) + dl, 0, zb.shape[0] - 2)
        fx, fy = np.clip(u - (c - dc), 0, 1), np.clip(v - (l - dl), 0, 1)
        t = ((1 - fx) * (1 - fy) * zb[l, c] + fx * (1 - fy) * zb[l, c + 1] + (1 - fx) * fy * zb[l + 1, c]
             + fx * fy * zb[l + 1, c + 1])
        lm = np.clip(((Y - by0) // 25).astype(int) + dl, 0, zb.shape[0] - 1)
        cm = np.clip(((X - bx0) // 25).astype(int) + dc, 0, zb.shape[1] - 1)
        e = zb[lm, cm] < zh - FOND
        for k, (z, b, pas) in enumerate(maitres):   # dans son contour
            dans = qui[r0:r0 + len(ys)] == k + 1
            if dans.any():
                cc = ((X[dans] - b.left) // pas).astype(int)
                ll = ((b.top - Y[dans]) // pas).astype(int)
                t[dans] = z[ll, cc]
                e[dans] = z[ll, cc] < zh - FOND
        terrain[r0:r0 + len(ys)] = t
        eau[r0:r0 + len(ys)] = e
    terrain.flush()
    eau.flush()
    return nl, nc


_G = {}


def _ouvrir(dossier: str) -> None:
    for nom in ("toit", "terrain", "bid", "egout"):
        _G[nom] = np.load(Path(dossier) / f"{nom}.npy", mmap_mode="r" if nom != "egout" else None)
    _G["geom"] = np.load(Path(dossier) / "geom.npy")


def _voir(observateurs: np.ndarray) -> np.ndarray:
    """Bâtiments (par identifiant de grille) dont un des observateurs voit au moins SEUIL de façade."""
    toit, terrain, bid, egout = _G["toit"], _G["terrain"], _G["bid"], _G["egout"]
    x0, _, _, y1 = _G["geom"]
    nl, nc = toit.shape
    d = np.arange(PAS, PORTEE + PAS / 2, PAS)
    abaisse = d * d * (1 - K_REFR) / (2 * RAYON_TERRE)
    az = np.arange(NAZ) * 2 * np.pi / NAZ
    sx, cy, dth = np.sin(az)[:, None], np.cos(az)[:, None], 2 * np.pi / NAZ
    vus = np.zeros(len(egout), bool)
    for ox, oy in observateurs:
        c = ((ox + d[None, :] * sx - x0) / PAS).astype(np.int32)
        l = ((y1 - oy - d[None, :] * cy) / PAS).astype(np.int32)
        dans = (c >= 0) & (c < nc) & (l >= 0) & (l < nl)
        c, l = np.where(dans, c, 0), np.where(dans, l, 0)
        ang = (np.where(dans, toit[l, c], -1e3) - abaisse - OEIL) / d
        avant = np.concatenate([np.full((NAZ, 1), -np.inf), np.maximum.accumulate(ang, axis=1)[:, :-1]], axis=1)
        b = np.where(dans, bid[l, c], 0)
        entree = (b > 0) & (b != np.concatenate([np.zeros((NAZ, 1), b.dtype), b[:, :-1]], axis=1))
        bas = np.maximum(np.where(dans, terrain[l, c], 0), OEIL + avant * d[None, :] + abaisse)
        h = np.clip(egout[b] - bas, 0, None)
        m = entree & (h > 0)
        aire = np.zeros(len(egout))
        np.add.at(aire, b[m], (h * d[None, :] * dth)[m])
        vus |= aire >= SEUIL
    return vus


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="fiche config/zones/<zone>.toml")
    analyse.add_argument("--processus", type=int, default=8, help="processus du lancer de rayons")
    analyse.add_argument("--reprendre", action="store_true", help="bâtiments vus du dernier lancer de rayons")
    arguments = analyse.parse_args()
    debut = time.perf_counter()
    fiche = fiche_de(arguments.zone)
    nm, zh = fiche["niveaux"]["nm_ign69"], fiche["niveaux"]["zh"]
    monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
    zone = next(z for z in monde["zones"] if arguments.zone in z["maitres"])
    rects = {m: rectangle(fiche_de(m)) for m in zone["maitres"]}
    tous_rects = shapely.union_all(list(rects.values()))
    boite = shapely.box(*tous_rects.bounds).buffer(PORTEE, join_style="mitre")
    cadre = shapely.box(*boite.buffer(PORTEE, join_style="mitre").bounds).bounds

    # Bâti de la source et ville continue avec le port.
    dossier = SOURCES / fiche["sources"]["bati"]
    objets = [o for theme in ("batiment", "reservoir") for o in bati.lire_source(dossier, theme, boite)]
    formes = np.array([o["geometry"] for o in objets], dtype=object)
    centres = shapely.points([(o["centre"].x, o["centre"].y) for o in objets])
    taches = shapely.get_parts(shapely.union_all(shapely.buffer(formes, CONTINU / 2, quad_segs=2)))
    arbre = shapely.STRtree(taches)
    port = np.unique(arbre.query(centres[shapely.contains(tous_rects, centres)], predicate="intersects")[1])
    centre, tache = arbre.query(centres, predicate="intersects")
    continue_ = np.zeros(len(objets), bool)
    continue_[centre[np.isin(tache, port)]] = True
    cotes = [hauteurs(o, nm) for o in objets]
    hors = ~shapely.contains(tous_rects, centres)
    villes = communes(fiche)
    ville = shapely.union_all(list(villes.values()))
    commune = shapely.contains(ville, centres)
    candidats = np.flatnonzero(continue_ & hors & commune & np.array([c is not None for c in cotes]))
    print(f"  BD TOPO : {len(objets)} bâtiments et réservoirs dans la boîte, {int(continue_.sum())} de la ville continue "
          f"avec le port ({len(port)} tache), dont {int((continue_ & hors).sum())} hors des rectangles des maîtres, "
          f"{int((continue_ & hors & commune).sum())} dans les communes {', '.join(COMMUNES)}, {len(candidats)} avec "
          f"une hauteur : les candidats ; {int((continue_ & hors & commune).sum()) - len(candidats)} sans hauteur",
          flush=True)
    cache = BUILD / "apercus" / arguments.zone / "urbanisme_vus.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    if arguments.reprendre:
        lus = set(json.loads(cache.read_text(encoding="utf-8")))
        vus = np.array([False] + [o["cleabs"] in lus for o in objets])
    with (contextlib.nullcontext() if arguments.reprendre else
          tempfile.TemporaryDirectory(ignore_cleanup_errors=True)) as temporaire:
        if not arguments.reprendre:
            temporaire = Path(temporaire)
            nl, nc = terrain_du_monde(zone, cadre, temporaire, zh)
            x0, _, _, y1 = cadre
            transformation = rasterio.transform.from_origin(x0, y1, PAS, PAS)
            haut = [k for k, c in enumerate(cotes) if c is not None]
            ordre = sorted(haut, key=lambda k: cotes[k][1])   # le plus haut gagne là où deux emprises se recouvrent
            bid = np.lib.format.open_memmap(temporaire / "bid.npy", "w+", "int32", (nl, nc))
            bid[:] = rasterio.features.rasterize(((formes[k], k + 1) for k in ordre), (nl, nc), transform=transformation,
                                                 fill=0, dtype="int32")
            terrain = np.load(temporaire / "terrain.npy", mmap_mode="r")
            faite = np.zeros(len(objets) + 1, "float32")
            egout = np.zeros(len(objets) + 1, "float32")
            for k in haut:
                egout[k + 1], faite[k + 1] = cotes[k]
            toit = np.lib.format.open_memmap(temporaire / "toit.npy", "w+", "float32", (nl, nc))
            for r0 in range(0, nl, 1000):
                b, t = bid[r0:r0 + 1000], terrain[r0:r0 + 1000]
                toit[r0:r0 + 1000] = np.where(b > 0, np.maximum(faite[b], t), t)
            del b, t
            toit.flush()
            bid.flush()
            np.save(temporaire / "egout.npy", egout)
            np.save(temporaire / "geom.npy", np.array(cadre))
            eau = np.load(temporaire / "eau.npy", mmap_mode="r")
            k = round(PAS_OBS / PAS)
            ll, cc = np.nonzero(eau[k // 2::k, k // 2::k] & (bid[k // 2::k, k // 2::k] == 0))
            points = np.column_stack([x0 + (cc * k + k // 2 + 0.5) * PAS, y1 - (ll * k + k // 2 + 0.5) * PAS])
            arbre = shapely.STRtree(formes[candidats])
            proches = np.unique(arbre.query_nearest(shapely.points(points), max_distance=PORTEE)[0])
            observateurs = points[proches]
            print(f"  grille de {PAS:g} m : {nc} × {nl} ; eau navigable : {eau.sum() * PAS * PAS / 1e6:.1f} km² ; "
                  f"observateurs tous les {PAS_OBS:g} m à moins de {PORTEE:g} m d'un candidat : {len(observateurs)} "
                  f"({time.perf_counter() - debut:.0f} s)", flush=True)
            del terrain, eau, bid, toit
            lots = [observateurs[i::64] for i in range(64)]
            vus = np.zeros(len(objets) + 1, bool)
            with multiprocessing.get_context("spawn").Pool(arguments.processus, _ouvrir, (str(temporaire),)) as pool:
                for n, v in enumerate(pool.imap_unordered(_voir, lots), 1):
                    vus |= v
                    print(f"    lot {n}/{len(lots)} ({time.perf_counter() - debut:.0f} s)", flush=True)
            cache.write_text(json.dumps(sorted(o["cleabs"] for o, v in zip(objets, vus[1:]) if v)), encoding="utf-8")
    vus = vus[1:]

    # Emprise : candidats vus, fermés de CONTINU, trous comblés, moins les rectangles des maîtres.
    choisis = candidats[vus[candidats]]
    fermee = shapely.buffer(shapely.union_all(shapely.buffer(formes[choisis], CONTINU / 2, quad_segs=4)),
                            -CONTINU / 2, quad_segs=4)
    bibliotheque = SOURCES / fiche["sources"]["bibliotheque"]
    forcees = shapely.union_all([villes[c] for c in FORCEES])
    modeles = {nom: emprise_modele(bibliotheque / nom / f"{nom}.glb", *f["xy"])
               for nom, f in terre.modeles(bibliotheque).items()
               if (bibliotheque / nom).is_dir() and forcees.contains(shapely.Point(f["xy"]))
               and not tous_rects.contains(shapely.Point(f["xy"]))}
    pleine = shapely.union_all([shapely.Polygon(p.exterior) for p in shapely.get_parts(fermee)]
                               + [shapely.buffer(g, SIMPLIFIE) for g in modeles.values()])
    pleine = shapely.union_all([shapely.Polygon(p.exterior) for p in shapely.get_parts(pleine)])
    emprise = shapely.simplify(shapely.difference(pleine, tous_rects).buffer(SIMPLIFIE, join_style="mitre"), SIMPLIFIE)
    emprise = shapely.set_precision(emprise, 1.0)
    parties = sorted(shapely.get_parts(emprise), key=lambda p: -p.area)
    dedans = shapely.contains(emprise, centres)
    assert dedans[choisis].all(), "un bâtiment vu est hors de l'emprise simplifiée"
    assert all(emprise.covers(shapely.difference(g, tous_rects)) for g in modeles.values()), \
        "un modèle de FORCEES hors de l'emprise simplifiée"
    print(f"  modèles de la bibliothèque dans {', '.join(FORCEES)}, hors des rectangles, à l'emprise : "
          + ", ".join(sorted(modeles)))
    dans_modeles = [o["cleabs"] for o, g in zip(objets, formes)
                    if any(g.intersection(m).area > 0.0 for m in modeles.values())]
    print(f"  bâtiments de la source qu'ils recouvrent, en part de leur aire : " + ", ".join(
        f"{c} {max(g.intersection(m).area for m in modeles.values()) / g.area:.0%}"
        for c, g in ((o['cleabs'], g) for o, g in zip(objets, formes) if o['cleabs'] in dans_modeles)))
    entrent = dedans & ~shapely.contains(rects[arguments.zone], centres)
    print(f"  vus : {len(choisis)} candidats sur {len(candidats)} ; emprise : {len(parties)} surfaces, "
          f"{emprise.area / 1e6:.2f} km², {sum(len(p.exterior.coords) for p in parties)} sommets, boîte "
          f"{tuple(round(v) for v in emprise.bounds)} ; bâtiments et réservoirs de la source dont le centre y est : "
          f"{int(entrent.sum())} ({int((entrent & ~continue_).sum())} hors de la ville continue)")
    assert boite.contains(emprise), "emprise au bord de la boîte de la source : l'élargir"
    print("\n# --- clé à recopier dans [terre.bati] ---\nurbanisme = [")
    for p in parties:
        sommets = [f"[{x:.0f}, {y:.0f}]" for x, y in p.exterior.coords[:-1]]
        print("    [" + ",\n     ".join(", ".join(sommets[i:i + 6]) for i in range(0, len(sommets), 6)) + "],")
    print("]")

    # Carte : BD ORTHO, rectangles et contours des maîtres, ville continue, candidats vus et emprise.
    ex0, ey0, ex1, ey1 = shapely.box(*emprise.bounds).union(rects[arguments.zone]).buffer(500).bounds
    pas = 5.0
    fond, _ = squelette.mosaique(SOURCES / fiche["sources"]["ortho"], "ortho", (ex0, ey0, ex1, ey1), pas)
    figure = plt.figure(figsize=((ex1 - ex0) / pas / 150, (ey1 - ey0) / pas / 150), dpi=150)
    axe = figure.add_axes([0, 0, 1, 1])
    axe.imshow(fond.transpose(1, 2, 0), extent=(ex0, ex1, ey0, ey1), alpha=0.7)
    gris = np.flatnonzero(continue_ & hors & ~np.isin(np.arange(len(objets)), choisis))
    _surfaces(axe, [g for g in shapely.get_parts(formes[gris]) if g.geom_type == "Polygon"], "lightgrey",
              linewidths=0)
    _surfaces(axe, [g for g in shapely.get_parts(formes[choisis]) if g.geom_type == "Polygon"], "red", linewidths=0)
    for p in parties:
        axe.plot(*np.array(p.exterior.coords).T, color="yellow", lw=1.2)
    for m, r in rects.items():
        axe.plot(*np.array(r.exterior.coords).T, color="white", lw=0.8, ls="--")
        axe.plot(*np.array(shapely.Polygon(fiche_de(m)["emprise"]["contour"]).exterior.coords).T, color="cyan",
                 lw=0.6)
    axe.set(xlim=(ex0, ex1), ylim=(ey0, ey1))
    axe.axis("off")
    axe.text(0.01, 0.99, f"{arguments.zone} : urbanisme visible du navire (œil {OEIL:g} m NM, {PORTEE / 1000:g} km, "
             f"fond > ZH − {FOND:g} m) ; jaune : emprise ; rouge : bâti vu ({len(choisis)}) ; gris : ville continue non "
             "vue ; blanc : rectangles des maîtres ; cyan : contours", transform=axe.transAxes, va="top", fontsize=7,
             color="white", backgroundcolor="black")
    axe.text(0.5, 0.005, "Ne pas utiliser pour la navigation", transform=axe.transAxes, ha="center", fontsize=7,
             color="white")
    sortie = BUILD / "apercus" / arguments.zone / "urbanisme.png"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(sortie)
    plt.close(figure)
    print(f"  carte : {sortie} ({time.perf_counter() - debut:.0f} s)")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
