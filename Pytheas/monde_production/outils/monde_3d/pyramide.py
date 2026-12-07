# ETDEL © 2026 — pyramide de tuiles du monde : carroyage z/x/y, contours en Lambert Manche, liste d'une zone fine
"""Tuiles de la pyramide (docs/30_monde.md, § 7.5.1 et § 7.5.2, § 7.3.3) :

    python -m outils.monde_3d.pyramide --zone le_havre --zone port_2000     # liste par niveau et par rangée
    python -m outils.monde_3d.pyramide --zone le_havre --zone-13 seine_estuaire   # --zone-13 : contour pris au niveau 13
    python -m outils.monde_3d.pyramide --monde                              # zones de config/monde.toml : nombres et rangées
    python -m outils.monde_3d.pyramide --controle                           # autocontrôle (monde.toml compris)

Carroyage de Mercator sphérique des cartes en ligne (z/x/y), plan de calcul Lambert Manche (module géo, § 7.3.1).
Aucun fichier n'est écrit : ce module nomme, borne et liste les tuiles ; les outils de production le lisent.
Anneau de raccord (§ 7.5.2, règle 2), au plus juste : une tuile de 15 est entourée de huit voisines de 15, chacune portée
par une tuile de 13 ; ces tuiles de 13 forment l'anneau (pas les voisines de leurs parents). Même règle du 13 au 11.

Contour d'une tuile : les quatre côtés sont des méridiens et des parallèles, courbes en Lambert. Ils sont densifiés à
chaque ligne du carroyage du niveau 16 (le plus fin, § 7.5.1) : 2^(16 - z) segments par côté, de sorte que
  - tout sommet est une fonction de ses seuls indices (i, j) sur le réseau du niveau 16 (dénominateur 2^16, exact) :
    deux tuiles voisines du même niveau ont, sur leur côté commun, les mêmes sommets au bit près ;
  - le côté d'une tuile porte tous les sommets des côtés de ses descendants, jusqu'au niveau 16.
Flèche qui reste (calculée par `--controle`, étude du 17/11/2026 : 15 mm au niveau 15 et 60 m au niveau 9 sans
densifier) : quelques millimètres à tous les niveaux (segment de 397 m, flèche en L²) ; la tuile 15 a 2 segments par
côté, la tuile 9 en a 128.
"""

import argparse
import hashlib
import math
import sys
import tomllib
from functools import lru_cache

import numpy as np
import shapely
from pytheas.commun import geo   # le module géo, comme generer.py

from outils.chemins import CONFIG

NIVEAUX = (9, 11, 13, 15, 16)   # niveaux de détail (§ 7.5.1) ; Z_FIN, le plus fin, donne le réseau des sommets
Z_FIN = 16
VOISINS = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]


def tuile(lat, lon, z):
    """(x, y) de la tuile de niveau z qui contient (lat, lon) WGS84 en degrés (§ 7.5.1)."""
    n = 2 ** z
    x = math.floor((lon + 180.0) / 360.0 * n)
    y = math.floor((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n)
    return x, y


def _lat_lon(i, j):
    """Latitude et longitude (degrés) du nœud (i, j) du réseau du niveau 16 (i vers l'Est, j vers le Sud)."""
    n = 2 ** Z_FIN
    return (math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * j / n)))), i / n * 360.0 - 180.0)


def bornes(z, x, y):
    """(lon_ouest, lat_sud, lon_est, lat_nord) de la tuile, en degrés ; z quelconque, pas de densification ici."""
    n = 2 ** z
    lat = lambda yy: math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * yy / n))))
    return x / n * 360.0 - 180.0, lat(y + 1), (x + 1) / n * 360.0 - 180.0, lat(y)


def parent(z, x, y, niveau):
    """Tuile du niveau `niveau` (≤ z) qui contient la tuile : (niveau, x, y)."""
    d = z - niveau
    return niveau, x >> d, y >> d


def enfants(z, x, y, niveau):
    """Tuiles du niveau `niveau` (≥ z) contenues dans la tuile, rangée par rangée (au niveau z + 1 : NO, NE, SO, SE)."""
    d = niveau - z
    return [(niveau, (x << d) + i, (y << d) + j) for j in range(1 << d) for i in range(1 << d)]


@lru_cache(maxsize=None)
def _sommet(i, j):
    x, y = geo.geo_vers_monde(*_lat_lon(i, j))
    return float(x), float(y)


def _cotes(z, x, y):
    """Les quatre côtés (n + 1 sommets chacun, de coin à coin inclus) : sud et nord d'Ouest en Est, ouest et est du
    Sud au Nord ; n = 2^(16 - z)."""
    if not 0 <= z <= Z_FIN:
        raise ValueError(f"contour : niveau {z} hors de 0 à {Z_FIN}")
    p = 1 << (Z_FIN - z)
    i0, i1, j0, j1 = x * p, (x + 1) * p, y * p, (y + 1) * p   # j1 : côté sud (j vers le Sud)
    cote = lambda pts: np.array([_sommet(i, j) for i, j in pts])
    return {"sud": cote((i0 + k, j1) for k in range(p + 1)), "nord": cote((i0 + k, j0) for k in range(p + 1)),
            "ouest": cote((i0, j1 - k) for k in range(p + 1)), "est": cote((i1, j1 - k) for k in range(p + 1))}


def contour(z, x, y):
    """ndarray (n, 2), mètres Lambert Manche, sens trigonométrique depuis le coin sud-ouest, anneau ouvert (le coin
    sud-ouest n'est pas répété) : côté sud, est, nord (d'Est en Ouest), ouest (du Nord au Sud)."""
    c = _cotes(z, x, y)
    return np.concatenate([c["sud"][:-1], c["est"][:-1], c["nord"][::-1][:-1], c["ouest"][::-1][:-1]])


def coin_sud_ouest(z, x, y):
    """(x_m, y_m) Lambert Manche du coin sud-ouest, arrondi au millimètre : origine du repère local (§ 7.3.3)."""
    sx, sy = _sommet(x << (Z_FIN - z), (y + 1) << (Z_FIN - z))
    return round(sx, 3), round(sy, 3)


def _polygone(p):
    return p if isinstance(p, shapely.geometry.base.BaseGeometry) else shapely.Polygon(np.asarray(p, dtype=float))


def tuiles_du_contour(polygone_lambert, z):
    """Tuiles du niveau z qui touchent le polygone (Lambert Manche) : liste triée par rangée puis colonne [(x, y)].
    Candidates : l'étendue des tuiles du bord densifié à 100 m, plus une tuile de marge ; chacune est retenue par
    intersection de sa géométrie (contour densifié) avec le polygone, et non par échantillonnage."""
    poly = _polygone(polygone_lambert)
    pts = shapely.get_coordinates(shapely.segmentize(poly.boundary, 100.0))
    lat, lon = geo.monde_vers_geo(pts[:, 0], pts[:, 1])
    n = 2 ** z
    tx = np.floor((lon + 180.0) / 360.0 * n).astype(int)
    ty = np.floor((1.0 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2.0 * n).astype(int)
    shapely.prepare(poly)   # géométrie préparée sur place (shapely 2)
    return sorted(((x, y) for y in range(ty.min() - 1, ty.max() + 2) for x in range(tx.min() - 1, tx.max() + 2)
                   if poly.intersects(shapely.Polygon(contour(z, x, y)))), key=lambda t: (t[1], t[0]))


def _portees(tuiles, z, niveau):
    """Tuiles de `niveau` (≤ z) qui portent chacune des tuiles de niveau z et leurs huit voisines : l'anneau au plus juste."""
    return {parent(z, x + dx, y + dy, niveau)[1:] for x, y in tuiles for dx, dy in VOISINS + [(0, 0)]}


def zone_fine(contours_15, contours_13=()):
    """dict niveau → liste triée (rangée puis colonne) de (x, y), niveaux 15, 13, 11 et 9 (§ 7.5.2), anneau au plus juste :
    15 : tuiles touchant les contours_15 ; 13 : celles des contours_13, plus la tuile de 13 qui porte chacune des huit
    voisines (et elle-même) de chaque tuile de 15 ; 11 : même règle depuis les tuiles de 13 ; 9 : parents des 11 (tuiles
    porteuses, sans anneau). Chaque tuile une fois, à son niveau ; celles qu'une tuile plus fine recouvre restent listées
    (vue de loin)."""
    t15 = {t for c in contours_15 for t in tuiles_du_contour(c, 15)}
    t13 = {t for c in contours_13 for t in tuiles_du_contour(c, 13)} | _portees(t15, 15, 13)
    t11 = _portees(t13, 13, 11)
    t9 = {parent(11, x, y, 9)[1:] for x, y in t11}
    return {z: sorted(t, key=lambda u: (u[1], u[0])) for z, t in ((15, t15), (13, t13), (11, t11), (9, t9))}


def controle_ecart(zone):
    """Règle 2 (§ 7.5.2) : jamais plus d'un niveau de détail d'écart entre tuiles voisines (côté ou coin commun), la
    plus fine présente l'emporte. Liste des manquements : [((z, x, y) grossière, (z, x, y) fine)]."""
    tuiles = [(z, x, y) for z in sorted(zone) for x, y in zone[z]]   # du grossier au fin : le fin recouvre
    zf = max(zone)
    x0, y0 = min(x << (zf - z) for z, x, y in tuiles), min(y << (zf - z) for z, x, y in tuiles)
    x1, y1 = max((x + 1) << (zf - z) for z, x, y in tuiles), max((y + 1) << (zf - z) for z, x, y in tuiles)
    proprio = np.zeros((y1 - y0, x1 - x0), dtype=np.int64)   # numéro de tuile + 1, 0 hors zone
    for k, (z, x, y) in enumerate(tuiles, 1):
        d = zf - z
        proprio[(y << d) - y0:((y + 1) << d) - y0, (x << d) - x0:((x + 1) << d) - x0] = k
    rang = np.array([-99] + [NIVEAUX.index(z) for z, x, y in tuiles])   # -99 : hors zone, jamais voisin d'un écart
    manques = set()
    for a, b in ((proprio[:, :-1], proprio[:, 1:]), (proprio[:-1], proprio[1:]),
                 (proprio[:-1, :-1], proprio[1:, 1:]), (proprio[:-1, 1:], proprio[1:, :-1])):
        mauvais = (a > 0) & (b > 0) & (abs(rang[a] - rang[b]) >= 2)
        manques |= set(zip(a[mauvais].tolist(), b[mauvais].tolist()))
    return sorted((min(tuiles[a - 1], tuiles[b - 1]), max(tuiles[a - 1], tuiles[b - 1])) for a, b in manques)


def lignes(tuiles):
    """['y: x_min-x_max, …'] par rangée, les trous marqués par la virgule."""
    sortie = []
    for y in sorted({y for x, y in tuiles}):
        xs, plages = sorted(x for x, yy in tuiles if yy == y), []
        for x in xs:
            if plages and x == plages[-1][1] + 1:
                plages[-1][1] = x
            else:
                plages.append([x, x])
        sortie.append(f"y{y}: " + ", ".join(f"{a}-{b}" if a != b else f"{a}" for a, b in plages))
    return sortie


def _liste(v):
    return tuple(sorted((tuple(t) for t in v), key=lambda u: (u[1], u[0])))


def lire_monde():
    """config/monde.toml (fiche du monde, § 7.5) : {"monde", "maitres" {nom: rang}, "zones" [{nom, maitres, base,
    tuiles_15, tuiles_13, tuiles_11, tuiles_9}]} ; chaque liste de tuiles est un tuple de (x, y) trié par y puis x."""
    with open(CONFIG / "monde.toml", "rb") as f:
        monde = tomllib.load(f)
    for z in monde["zones"]:
        for n in (15, 13, 11, 9):
            z[f"tuiles_{n}"] = _liste(z[f"tuiles_{n}"])
    return monde


def niveaux_zone(zone):
    """Une zone de lire_monde() sous la forme de zone_fine : niveau → liste de (x, y)."""
    return {n: list(zone[f"tuiles_{n}"]) for n in (15, 13, 11, 9)}


def bases_de(x, y, monde=None):
    """Fenêtres de la base (liste `base` des zones de config/monde.toml) dont la limite ([emprise].contour) recouvre
    la tuile 9/x/y d'une surface non nulle (plus de 1 ha : un bord commun ou l'arrondi de 1e-7° n'y suffit pas)."""
    monde = monde or lire_monde()
    t = shapely.Polygon(contour(9, x, y))
    noms = dict.fromkeys(n for z in monde["zones"] for n in z.get("base", []))
    return [n for n in noms if _contour_zone(n).intersection(t).area > 1e4]


def mesures_11(x, y, zones=None):
    """{(x11, y11): (terre, mer, estran)} pour les seize tuiles de 11 de la tuile 9/x/y : nombre de mailles du MNT de
    base (maitres/<zone>/mnt_maitre.tif) dont le centre est dans la tuile et dans la limite de la fenêtre ; terre :
    LNDARE_A du maître ; estran : maille de mer au-dessus du ZH du lieu (maree/ZH.f32)."""
    import rasterio   # imports tardifs : pyramide reste léger pour ses autres lecteurs
    from maree.evaluation import surface
    from outils.chemins import MAITRES
    from outils.monde_s57.fonds import Grille, lire
    compte = {t[1:]: np.zeros(3, int) for t in enfants(9, x, y, 11)}
    for zone in zones if zones is not None else bases_de(x, y):
        with open(CONFIG / "zones" / f"{zone}.toml", "rb") as f:
            fiche = tomllib.load(f)
        grille, limite = Grille(fiche), shapely.Polygon(fiche["emprise"]["contour"])
        with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as f:
            mnt = f.read(1)
        terre = grille.trame([o["geometry"] for o in lire(MAITRES / zone / "maitre.gpkg", "LNDARE_A")])
        estran = ~terre & (mnt > surface("ZH", grille.X, grille.Y))
        for t in compte:
            ici = grille.trame([shapely.Polygon(contour(11, *t)).intersection(limite)])
            compte[t] += ((ici & terre).sum(), (ici & ~terre).sum(), (ici & estran).sum())
    return {t: tuple(map(int, c)) for t, c in compte.items()}


def tuiles_11(x, y, zones=None):
    """Tuiles de 11 de la tuile 9/x/y qui portent la côte (terre et mer) ou un estran au-dessus du ZH du lieu (règle
    des commentaires de config/monde.toml, niveau 11), triées par y puis x."""
    return sorted((t for t, (terre, mer, estran) in mesures_11(x, y, zones).items() if mer and (terre or estran)),
                  key=lambda t: (t[1], t[0]))


def _contour_zone(zone):
    with open(CONFIG / "zones" / f"{zone}.toml", "rb") as f:
        return shapely.Polygon(tomllib.load(f)["emprise"]["contour"])


def _controle():
    # 1. carroyage
    assert tuile(49.485, 0.076, 12) == (2048, 1398) and tuile(49.4944, 0.1077, 12) == (2049, 1398)
    ouest, sud, est, nord = bornes(12, 2049, 1398)
    assert abs(ouest - 0.087890625) < 1e-9 and abs(est - 0.17578125) < 1e-9 and sud < 49.4396 < 49.4967 < nord + 0.1
    assert parent(15, 16388, 11183, 12) == (12, 2048, 1397) and (15, 16388, 11183) in enfants(12, 2048, 1397, 15)
    assert enfants(12, 2048, 1397, 13) == [(13, 4096, 2794), (13, 4097, 2794), (13, 4096, 2795), (13, 4097, 2795)]
    # 2. zones : niveaux 15 et 13 par intersection ; valeurs d'après les contours de l'édition 4 (18/11/2026)
    c = {z: _contour_zone(z) for z in ("le_havre", "port_2000")}
    t15 = {z: set(tuiles_du_contour(c[z], 15)) for z in c}
    union = t15["le_havre"] | t15["port_2000"]
    assert (len(t15["le_havre"]), len(t15["port_2000"]), len(t15["le_havre"] & t15["port_2000"]), len(union)) == (32, 58, 6, 84)
    assert lignes(sorted(union, key=lambda t: (t[1], t[0]))) == [
        "y11183: 16388-16392", "y11184: 16388-16396", "y11185: 16388-16396", "y11186: 16388-16399",
        "y11187: 16388-16400", "y11188: 16392-16400", "y11189: 16392-16400", "y11190: 16392-16400",
        "y11191: 16392-16400"]
    t13 = {z: tuiles_du_contour(c[z], 13) for z in c}
    assert lignes(t13["le_havre"]) == ["y2795: 4097-4098", "y2796: 4097-4098"]
    assert lignes(t13["port_2000"]) == ["y2796: 4098-4100", "y2797: 4098-4100"]
    # 3. géométrie de la tuile 15/16388/11183
    k = _cotes(15, 16388, 11183)
    nord, ouest = np.linalg.norm(k["nord"][-1] - k["nord"][0]), np.linalg.norm(k["ouest"][-1] - k["ouest"][0])
    dx, dy = k["ouest"][-1] - k["ouest"][0]
    rot = math.degrees(math.atan2(dx, dy))   # < 0 : le méridien monte vers l'ouest de l'axe y (Nord vrai à l'ouest du Nord grille)
    assert abs(nord - 795.7) < 0.1 and abs(ouest - 793.5) < 0.1 and abs(rot + 1.06) < 0.02, (nord, ouest, rot)
    assert (coin_sud_ouest(15, 16388, 11183) == tuple(round(v, 3) for v in k["sud"][0])) and contour(15, 16388, 11183).shape == (8, 2)
    # 4. flèche : écart du vrai milieu d'un parallèle à la corde (les méridiens sont des droites en Lambert)
    def fleche(z, segments):   # côté de la tuile de niveau z à 49,5° N coupé en `segments`
        i0, j0 = 16388 * 2, 11183 * 2   # Le Havre, niveau 16
        la, lo0 = _lat_lon(i0, j0)
        pas = (_lat_lon(i0 + (1 << (Z_FIN - z)), j0)[1] - lo0) / segments
        pire = 0.0
        for s in range(segments):
            a, b = geo.geo_vers_monde(la, lo0 + s * pas), geo.geo_vers_monde(la, lo0 + (s + 1) * pas)
            m = geo.geo_vers_monde(la, lo0 + (s + 0.5) * pas)
            pire = max(pire, math.hypot(m[0] - (a[0] + b[0]) / 2, m[1] - (a[1] + b[1]) / 2))
        return pire
    brut = {z: fleche(z, 1) for z in (9, 15)}
    fl = {z: fleche(z, 1 << (Z_FIN - z)) for z in NIVEAUX}
    assert max(fl.values()) < 0.005 and brut[9] > 50, (fl, brut)
    # 5. voisines, au bit près : 10 couples, niveaux 15, 13, 11, 9
    couples = [(15, 16388, 11183, 1, 0), (15, 16392, 11188, 0, 1), (15, 16395, 11186, 1, 0), (13, 4097, 2795, 1, 0),
               (13, 4098, 2796, 0, 1), (13, 4099, 2797, 1, 0), (11, 1024, 698, 1, 0), (11, 1025, 698, 0, 1),
               (9, 256, 174, 1, 0), (9, 256, 174, 0, 1)]
    for z, x, y, dx, dy in couples:
        a, b = _cotes(z, x, y), _cotes(z, x + dx, y + dy)
        # voisine à l'Est : l'est de A est l'ouest de B ; voisine au Sud (y + 1) : le sud de A est le nord de B
        ca, cb = (a["est"], b["ouest"]) if dx else (a["sud"], b["nord"])
        assert ca.tobytes() == cb.tobytes() and len(ca) == (1 << (Z_FIN - z)) + 1, (z, x, y, dx, dy)
    # 6. parent et enfants : sommets des enfants présents sur le côté du parent
    nb = 0
    for z, x, y, niv in ((9, 256, 174, 11), (9, 256, 174, 13), (11, 1024, 698, 13), (11, 1024, 698, 15), (13, 4097, 2795, 15)):
        pc, d = _cotes(z, x, y), niv - z
        for nz, nx, ny in enfants(z, x, y, niv):
            assert parent(nz, nx, ny, z) == (z, x, y)
            cc = _cotes(nz, nx, ny)
            for cote, sur in (("sud", ny == (y + 1 << d) - 1), ("nord", ny == y << d), ("ouest", nx == x << d), ("est", nx == (x + 1 << d) - 1)):
                if sur:
                    assert {tuple(v) for v in cc[cote]} <= {tuple(v) for v in pc[cote]}
                    nb += 1
    # 7. règle 2 sur les deux ports (84 / 18 / 6 / 2), puis avec l'estuaire au 13 (21 / 6 / 2) ; un manquement fabriqué est bien vu
    zone = zone_fine([c["le_havre"], c["port_2000"]])
    assert controle_ecart(zone) == [], controle_ecart(zone)
    assert lignes(zone[13]) == ["y2795: 4096-4099", "y2796: 4096-4100", "y2797: 4096-4100", "y2798: 4097-4100"]
    assert lignes(zone[11]) == ["y698: 1023-1025", "y699: 1023-1025"] and zone[9] == [(255, 174), (256, 174)]
    assert tuple(len(zone[z]) for z in (15, 13, 11, 9)) == (84, 18, 6, 2)
    est = _contour_zone("seine_estuaire")
    assert lignes(tuiles_du_contour(est, 13)) == ["y2797: 4098-4100, 4102", "y2798: 4098-4102"]
    zone2 = zone_fine([c["le_havre"], c["port_2000"]], [est])
    assert controle_ecart(zone2) == [], controle_ecart(zone2)
    assert lignes(zone2[13]) == ["y2795: 4096-4099", "y2796: 4096-4100", "y2797: 4096-4100, 4102", "y2798: 4097-4102"]
    assert tuple(len(zone2[z]) for z in (15, 13, 11, 9)) == (84, 21, 6, 2) and zone2[11] == zone[11] and zone2[9] == zone[9]
    assert controle_ecart({15: [(16388, 11183)], 11: [(1025, 698)], 9: [(256, 174)]}) != []
    print(f"controle : tuile(...) ok ; 15 : 32 + 58 - 6 = 84 ; 13 : 4 et 6 ; tuile 15/16388/11183 : nord {nord:.1f} m, "
          f"ouest {ouest:.1f} m, meridien tourne de {rot:.3f} deg ; fleche brute {brut[15] * 1000:.0f} mm (15) et {brut[9]:.0f} m (9), residuelle {max(fl.values()) * 1000:.1f} mm ; "
          f"10 couples de voisines identiques au bit pres ; {nb} cotes d'enfants portes par leur parent ; "
          f"regle 2 tenue ({ {z: len(v) for z, v in zone.items()} } ; avec l'estuaire au 13 : {len(zone2[13])} de 13)")


def _depuis_lignes(rangees):
    """Inverse de lignes() : ['y11183: 16388-16392, 16401', …] → liste de (x, y)."""
    sortie = []
    for r in rangees:
        y, plages = r.split(":")
        for p in plages.split(","):
            a, _, b = p.strip().partition("-")
            sortie += [(x, int(y[1:])) for x in range(int(a), int(b or a) + 1)]
    return sortie


def _condense(tuiles):
    return hashlib.sha256(";".join(f"{x},{y}" for x, y in _liste(tuiles)).encode()).hexdigest()


# Liste validée par ETDEL le 17/11/2026 (128 / 46 / 11 / 3), en rangées et en condensé SHA-256 des tuiles triées par y puis x.
VALIDEE = {
    15: (128, "9519ec2e01d8d52bafc0e224699767c51f9dd4c5daf29c8646bab448a0f409e4",
         ["y11183: 16388-16392, 16401", "y11184: 16388-16396, 16399-16401", "y11185: 16388-16401", "y11186: 16388-16403",
          "y11187: 16388-16408", "y11188: 16392-16401, 16405-16413", "y11189: 16392-16401, 16411-16413", "y11190: 16392-16400",
          "y11191: 16392-16400", "y11193: 16404-16405", "y11194: 16404-16407", "y11195: 16405-16407"]),
    13: (46, "d10bed39a2371bcb8676def4c9a4063608c2b830f698f700cac49ac1428d87b9",
         ["y2795: 4096-4101", "y2796: 4096-4108", "y2797: 4096-4109", "y2798: 4097-4104, 4108-4110", "y2799: 4101-4102"]),
    11: (11, "477a85cf94b3432f3d4eb5469ca235f704debafc98bccc0f9dbcd075d831a6a6",
         ["y698: 1023-1027", "y699: 1023-1027", "y700: 1025"]),
    9: (3, "9f8f8f5137ced6c6e16e474c58b991f9a437760b3c37b3cb2970655069cce7fc", ["y174: 255-256", "y175: 256"]),
}


def _controle_monde():
    monde = lire_monde()
    assert monde["monde"] and list(monde["maitres"].values()) == sorted(set(monde["maitres"].values()))
    for nom, (n, sha, rangees) in VALIDEE.items():   # la liste validée écrite en dur est bien celle qu'on croit
        t = _depuis_lignes(rangees)
        assert len(t) == n == len(set(t)) and _condense(t) == sha, nom
    resume = []
    for zone in monde["zones"]:
        niv = niveaux_zone(zone)
        assert set(zone["maitres"]) <= set(monde["maitres"]), zone["nom"]
        for n, t in niv.items():
            assert len(set(t)) == len(t), (zone["nom"], n, "tuile en double")
        for fin, gros in ((15, 13), (13, 11), (11, 9)):   # le porteur de chaque tuile est dans la liste
            manque = {parent(fin, x, y, gros)[1:] for x, y in niv[fin]} - set(niv[gros])
            assert not manque, (zone["nom"], gros, sorted(manque))
        assert controle_ecart(niv) == [], (zone["nom"], controle_ecart(niv))
        for m in zone["maitres"]:   # règle du contour (26/11/2026) : toute tuile de 15 qui coupe le contour d'un maître fin est listée
            if (CONFIG / "zones" / f"{m}.toml").exists():
                hors = set(tuiles_du_contour(_contour_zone(m), 15)) - set(niv[15])
                assert not hors, (zone["nom"], m, "tuiles de 15 du contour non listées", sorted(hors))
        if zone["nom"] == "embouchure_seine":
            for n, (nb, sha, rangees) in VALIDEE.items():
                assert set(_depuis_lignes(rangees)) <= set(niv[n]), (n, "tuile de la liste validée absente")
        resume.append(f"{zone['nom']} {tuple(len(niv[n]) for n in (15, 13, 11, 9))}")
    print("controle monde.toml : liste validee (128 / 46 / 11 / 3, condenses ok) contenue ; chaque tuile une fois ; "
          "porteurs presents ; regle 2 tenue ; " + ", ".join(resume))


def _monde():
    monde = lire_monde()
    print(f"monde {monde['monde']} : maitres {monde['maitres']}")
    for zone in monde["zones"]:
        niv = niveaux_zone(zone)
        print(f"zone {zone['nom']} : maitres {zone['maitres']}, base {zone['base']}, tuiles par niveau "
              f"{ {n: len(t) for n, t in niv.items()} } (une virgule marque un trou dans la rangée)")
        for n, t in niv.items():
            print(f"niveau {n} : {len(t)} tuiles")
            print(*("  " + ligne for ligne in lignes(t)), sep="\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--zone", action="append", default=[], help="fiche config/zones/<zone>.toml, contour de [emprise]")
    ap.add_argument("--zone-13", action="append", default=[], help="fiche de zone dont le contour est pris au niveau 13")
    ap.add_argument("--monde", action="store_true", help="zones de config/monde.toml : nombres par niveau et rangées")
    ap.add_argument("--controle", action="store_true", help="autocontrôle par assert")
    a = ap.parse_args()
    if a.controle:
        _controle()
        _controle_monde()
    if a.monde:
        _monde()
    if a.zone or a.zone_13:
        c15, c13 = [_contour_zone(z) for z in a.zone], [_contour_zone(z) for z in a.zone_13]
        for z, c in zip(a.zone, c15):
            print(f"{z} : niveau 15 {len(tuiles_du_contour(c, 15))} tuiles, niveau 13 {len(tuiles_du_contour(c, 13))} tuiles")
        for z, c in zip(a.zone_13, c13):
            print(f"{z} : niveau 13 {len(tuiles_du_contour(c, 13))} tuiles")
        zone = zone_fine(c15, c13)
        for niv, tuiles in zone.items():
            print(f"niveau {niv} : {len(tuiles)} tuiles")
            print("\n".join("  " + ligne for ligne in lignes(tuiles)))
        print(f"regle 2 : {len(controle_ecart(zone))} manquement(s)")
    if not (a.controle or a.monde or a.zone or a.zone_13):
        ap.error("--zone <zone>, --zone-13 <zone> (répétables), --monde ou --controle")


if __name__ == "__main__":
    main()
