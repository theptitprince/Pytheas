# ETDEL © 2026 — atelier de zones : trait de côte d'un port tracé en droites sur la carte SHOM (étape 1 de la méthode de zone)
"""Trace les terres d'un port sur la collection raster du SHOM, au zoom le plus fin, en lignes droites ajustées.

Méthode (ETDEL, 06/11/2026) : aucun bord en marches. Le contour entre deux aplats de la carte passe sur l'axe du trait
noir (`raster_shom.combler` partage le trait à mi-largeur). Il est découpé en tronçons (Douglas-Peucker), chaque tronçon assez long est
remplacé par sa droite des moindres carrés, et deux droites voisines se coupent en un angle net. Aux raccords de cartes
et sur les symboles, la carte ne dit rien de sûr : le relevé par port (`<port>_trace.json`, hors dépôt) impose des
polygones de classe, construits en prolongeant les droites de part et d'autre et contrôlés aux échelles plus petites.

    python -m pytheas.outils.trace_carte --zone pas_de_calais --port calais

Ne contient que le code ; tout ce qu'il produit reste dans `donnees/shom_extraits/`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from pytheas.outils import raster_shom as rs
from pytheas.outils.osm_extrait import douglas_peucker

ZOOM_TRACE = 17
TOLERANCE_PX = 4.0           # px (2,3 m au zoom 17) : un écart moindre au tronçon est l'épaisseur du trait, ESTIME
ALIGNE_PX = 6.0              # px (3 m) : un sommet aussi près de la droite de ses voisins n'est pas un angle, ESTIME
OUVERTURE_PX = 3             # px : un accroc plus étroit que 7 px (5 m) est un symbole collé au trait, ESTIME
LONGUEUR_DROITE_PX = 14.0    # px (10 m) : en dessous, le tronçon garde ses bouts, ESTIME
ECART_ANGLE_PX = 8.0         # px : deux droites voisines se coupent si leur intersection reste aussi près du sommet, ESTIME


def _droite(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Droite des moindres carrés : (point moyen, direction unitaire)."""
    centre = points.mean(axis=0)
    _, _, v = np.linalg.svd(points - centre, full_matrices=False)
    return centre, v[0]


def _intersection(a: tuple[np.ndarray, np.ndarray], b: tuple[np.ndarray, np.ndarray]) -> np.ndarray | None:
    m = np.column_stack((a[1], -b[1]))
    if abs(np.linalg.det(m)) < 0.05:          # moins de 3° : presque alignées, pas d'angle à faire
        return None
    t = np.linalg.solve(m, b[0] - a[0])
    return a[0] + t[0] * a[1]


def redresser(anneau: np.ndarray, tolerance: float = TOLERANCE_PX, longueur: float = LONGUEUR_DROITE_PX) -> np.ndarray:
    """Anneau en pixels (fermé sans répétition du premier point) rendu en droites ajustées et angles nets."""
    n = len(anneau)
    if n < 8:
        return anneau
    # Origine sur le sommet le plus loin du centre : un vrai angle, jamais le milieu d'un quai.
    depart = int(np.argmax(np.sum((anneau - anneau.mean(axis=0)) ** 2, axis=1)))
    tour = np.vstack((np.roll(anneau, -depart, axis=0), anneau[depart:depart + 1]))
    sommets = douglas_peucker(tour, tolerance)
    # Rangs des sommets dans le tour.
    rangs, k = [], 0
    for s in sommets:
        while not np.array_equal(tour[k], s):
            k += 1
        rangs.append(k)
    troncons = []
    for i0, i1 in zip(rangs[:-1], rangs[1:]):
        morceau = tour[i0:i1 + 1]
        lg = float(np.hypot(*(morceau[-1] - morceau[0])))
        troncons.append({"p0": morceau[0].astype(float), "p1": morceau[-1].astype(float),
                         "droite": _droite(morceau) if lg >= longueur and len(morceau) >= 3 else None})
    sortie = []
    nb = len(troncons)
    for k in range(nb):
        a, b = troncons[k - 1], troncons[k]
        sommet = b["p0"]
        if a["droite"] is not None and b["droite"] is not None:
            x = _intersection(a["droite"], b["droite"])
            if x is not None and float(np.hypot(*(x - sommet))) <= ECART_ANGLE_PX:
                sortie.append(x)
                continue
        # Sinon, le sommet est projeté sur la droite disponible, et une droite sans voisine garde ses bouts sur elle.
        for t in (a, b):
            if t["droite"] is not None:
                c, d = t["droite"]
                sommet = c + float(np.dot(sommet - c, d)) * d
                break
        sortie.append(sommet)
    return retirer_alignes(np.array(sortie))


def retirer_alignes(anneau: np.ndarray, ecart: float = ALIGNE_PX) -> np.ndarray:
    """Retire tout sommet qui n'est pas un angle : le moins écarté d'abord, jusqu'à ce qu'il n'en reste aucun sous `ecart`."""
    pts = [p for p in anneau]
    while len(pts) > 3:
        meilleur, rang = ecart, -1
        for k in range(len(pts)):
            a, b, c = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
            base = float(np.hypot(*(c - a)))
            d = abs(float((c - a)[0] * (b - a)[1] - (c - a)[1] * (b - a)[0])) / base if base > 1e-6 else float(np.hypot(*(b - a)))
            if d < meilleur:
                meilleur, rang = d, k
        if rang < 0:
            break
        pts.pop(rang)
    return np.array(pts)


SOMBRE = 110                 # luminance : pixel du trait noir de la carte (aplats au-dessus de 160), mesure sur l'image
BANDE_PX = 5                 # px : on cherche le trait à cette distance de part et d'autre du tronçon
RESIDU_PX = 1.5              # px (1,1 m) : un point plus loin de la droite n'est pas sur le trait (symbole, écriture)


def recaler(anneau: np.ndarray, image: np.ndarray) -> tuple[np.ndarray, list[float]]:
    """Chaque tronçon assez long est recalé sur l'axe du trait noir de la carte : centre des pixels sombres en travers, tous les 2 px,
    droite ajustée sans les points écartés. Deux droites voisines se recoupent en angle net. Rend aussi l'écart de chaque tronçon recalé."""
    lum = image.astype(np.float32).mean(axis=2)
    h, l = lum.shape
    n = len(anneau)
    droites: list = [None] * n
    ecarts = []
    for k in range(n):
        a, b = anneau[k], anneau[(k + 1) % n]
        lg = float(np.hypot(*(b - a)))
        if lg < LONGUEUR_DROITE_PX:
            continue
        u = (b - a) / lg
        v = np.array([-u[1], u[0]])
        pts = []
        for t in np.arange(2.0, lg - 2.0, 2.0):
            c = a + t * u
            d = np.arange(-BANDE_PX, BANDE_PX + 0.5, 0.5)
            q = c[None, :] + d[:, None] * v
            i, j = np.round(q[:, 0]).astype(int), np.round(q[:, 1]).astype(int)
            if i.min() < 0 or j.min() < 0 or i.max() >= h or j.max() >= l:
                continue
            sombre = lum[i, j] < SOMBRE
            if sombre.any() and sombre.sum() <= 12:       # plus large que 6 px : une écriture ou un symbole, pas le trait
                pts.append(c + float(d[sombre].mean()) * v)
        if len(pts) < max(4, 0.4 * lg / 2.0):
            continue
        q = np.array(pts)
        for _ in range(3):
            centre, dirn = _droite(q)
            r = np.abs((q - centre) @ np.array([-dirn[1], dirn[0]]))
            garde = r <= RESIDU_PX
            if garde.sum() < 4 or garde.all():
                break
            q = q[garde]
        centre, dirn = _droite(q)
        droites[k] = (centre, dirn)
        ecarts.append(float(np.abs((q - centre) @ np.array([-dirn[1], dirn[0]])).max()))
    sortie = []
    for k in range(n):
        pr, su = droites[k - 1], droites[k]
        x = anneau[k].astype(float)
        if pr is not None and su is not None:
            y = _intersection(pr, su)
            if y is not None and float(np.hypot(*(y - x))) <= ECART_ANGLE_PX:
                sortie.append(y)
                continue
        for t in (su, pr):
            if t is not None:
                x = t[0] + float(np.dot(x - t[0], t[1])) * t[1]
                break
        sortie.append(x)
    return np.array(sortie), ecarts


def classes_port(port: str, dossier_cartes: Path, releve: Path | None = None) -> tuple[np.ndarray, np.ndarray, rs.Georef, np.ndarray]:
    """(classes, zoom d'origine, géoréférence, image) au zoom de tracé, relevé appliqué."""
    boite, _, noms, _ = rs.PORTS[port]
    cartes = [rs.CarteMbtiles(dossier_cartes / nom) for nom in noms]
    image, origine, g = rs.mosaique(cartes, boite, ZOOM_TRACE)
    for carte in cartes:
        carte.fermer()
    i_h, j_g = g.vers_pixel(boite.lat_max, boite.lon_min)
    i_b, j_d = g.vers_pixel(boite.lat_min, boite.lon_max)
    a, b, c, d = max(int(i_h), 0), int(i_b) + 1, max(int(j_g), 0), int(j_d) + 1
    image, origine = image[a:b, c:d], origine[a:b, c:d]
    g = rs.Georef(g.z, g.x0 + c, g.y0 + a)
    classes = rs.combler(rs.classer(image, origine), origine > 0)
    if releve is not None and releve.is_file():
        fiche = json.loads(releve.read_text(encoding="utf-8"))
        for polygone in fiche.get("polygones", []):
            pts = np.asarray(polygone["anneau"], dtype=float)
            i, j = g.vers_pixel(pts[:, 0], pts[:, 1])
            classes[rs.masque_anneaux([np.column_stack((i, j))], classes.shape)] = {"terre": rs.TERRE, "estran": rs.DECOUVRANT,
                                                                                    "eau": rs.EAU_PALE}[polygone["classe"]]
    return classes, origine, g, image


def sans_signes(classes: np.ndarray, g: rs.Georef) -> int:
    """Découvrant isolé en eau, plus petit que AIRE_SIGNE_M2 : barre d'alignement, disque de sonde. Rendu à l'eau, sur place."""
    pas = rs.resolution_m(float(g.vers_wgs84(classes.shape[0] / 2, 0.0)[0]), g.z)
    etiquettes, aires = rs.etiqueter((classes == rs.TERRE) | (classes == rs.DECOUVRANT))
    petits = (aires > 0) & (aires * pas * pas < rs.AIRE_SIGNE_M2)
    m = petits[etiquettes] & (classes == rs.DECOUVRANT)
    classes[m] = rs.EAU_PALE
    return int(petits.sum())


def terres(classes: np.ndarray, g: rs.Georef, annexes_gardees: list | None = None, image: np.ndarray | None = None, journal=print) -> list[dict]:
    """Polygones de terre [lat, lon], redressés. La grande terre, plus les détachés que le relevé nomme : sur une carte, le reste
    d'une terre isolée sans nom est un signe (barre d'alignement, arc de feu)."""
    pas = rs.resolution_m(float(g.vers_wgs84(classes.shape[0] / 2, 0.0)[0]), g.z)
    masque = classes == rs.TERRE
    etiquettes, aires = rs.etiqueter(masque)
    principale = int(np.argmax(aires))
    nommees = {principale}
    for la, lo in annexes_gardees or []:
        i, j = g.vers_pixel(float(la), float(lo))
        i, j = int(i), int(j)
        fenetre = etiquettes[max(i - 12, 0):i + 13, max(j - 12, 0):j + 13]
        nommees |= {int(v) for v in np.unique(fenetre) if v}
    masque = np.isin(etiquettes, sorted(nommees))
    # Accrocs : ce qui dépasse sur moins de 5 m tombe, de chaque côté du trait. Une jetée étroite reste : seul ce qui dépasse d'une masse s'ouvre.
    ouvert = rs.ouvrir(masque, OUVERTURE_PX)
    fins = masque & ~ouvert
    e_f, a_f = rs.etiqueter(fins)
    masque &= ~(((a_f > 0) & (a_f < 1500))[e_f] & fins)       # 1 500 px (850 m²) : au-delà, c'est un ouvrage étroit, pas un accroc
    ferme = ~rs.ouvrir(~masque, OUVERTURE_PX)
    creux = ferme & ~masque
    e_c, a_c = rs.etiqueter(creux)
    masque |= ((a_c > 0) & (a_c < 300))[e_c] & creux
    eau, _ = _sans_petits(~masque, 150.0 / (pas * pas))     # 150 m² : raster_shom.AIRE_MIN_M2
    masque = ~eau

    def wgs84(a: np.ndarray) -> list[list[float]]:
        lat, lon = g.vers_wgs84(a[:, 0], a[:, 1])
        return [[round(float(u), 7), round(float(v), 7)] for u, v in zip(lat, lon)]

    anneaux = [redresser(a) for a in rs.vectoriser(masque)]
    if image is not None:
        tous = []
        recales = []
        for a in anneaux:
            if len(a) >= 3:
                b, e = recaler(a, image)
                recales.append(b)
                tous += e
            else:
                recales.append(a)
        anneaux = recales
        if tous:
            t = np.array(tous) * pas
            journal(f"tronçons recalés sur le trait noir : {len(t)} ; écart maximal au trait, médian {np.median(t):.2f} m, 95 % {np.quantile(t, 0.95):.2f} m, plus grand {t.max():.2f} m")
    anneaux = [a for a in anneaux if len(a) >= 3 and abs(rs.aire(a)) * pas * pas >= 150.0]     # 150 m² : raster_shom.AIRE_MIN_M2
    anneaux.sort(key=lambda a: -abs(rs.aire(a)))
    exterieurs: list[tuple[np.ndarray, list[np.ndarray]]] = []
    for anneau in anneaux:
        hote = next((e for e in exterieurs if rs.dans_anneau(float(anneau[0, 0]), float(anneau[0, 1]), e[0])), None)
        if hote is None:
            exterieurs.append((anneau, []))
        else:
            hote[1].append(anneau)
    return [{"points": wgs84(e), "trous": [wgs84(t) for t in trous]} for e, trous in exterieurs]


_sans_petits = rs._sans_petits


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.trace_carte", description=__doc__)
    analyseur.add_argument("--zone", required=True)
    analyseur.add_argument("--port", required=True)
    analyseur.add_argument("--cartes", type=Path, default=rs.RACINE / "modeles_tiers" / "Shom")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sortie = rs.dossier_sortie(args.zone)
    classes, origine, g, image = classes_port(args.port, args.cartes, sortie / f"{args.port}_trace.json")
    releve = sortie / f"{args.port}_trace.json"
    gardees = json.loads(releve.read_text(encoding="utf-8")).get("annexes", []) if releve.is_file() else []
    print(f"signes isolés retirés : {sans_signes(classes, g)}")
    polygones = terres(classes, g, gardees, image)
    np.savez_compressed(sortie / f"{args.port}_trace_classes.npz", classes=classes, georef=np.array([g.z, g.x0, g.y0]))
    (sortie / f"{args.port}_terres.json").write_text(json.dumps({"source": rs.SOURCE_CITEE, "zoom": g.z, "terres": polygones}, ensure_ascii=False, separators=(",", ":")),
                                                     encoding="utf-8", newline="\n")
    fiche = sortie / f"{args.port}.json"
    if fiche.is_file():
        c = json.loads(fiche.read_text(encoding="utf-8"))
        if "directe" in c:
            c["directe"]["terres"] = polygones
            c["directe"]["trace"] = f"trace_carte, zoom {g.z}"
            fiche.write_text(json.dumps(c, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
            np.savez_compressed(sortie / f"{args.port}_classes.npz", classes=classes, georef=np.array([g.z, g.x0, g.y0]))
    print(f"{args.port} : {len(polygones)} polygone(s), {sum(len(p['points']) for p in polygones)} sommets, {sum(len(p['trous']) for p in polygones)} trous")
    return 0


if __name__ == "__main__":
    sys.exit(main())
