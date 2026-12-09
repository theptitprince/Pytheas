# ETDEL © 2026 — dérivés cartographiques d'une zone : isobathes, zones de profondeur et sondes tirées du MNT maître
"""Dérivés cartographiques (docs/30_monde.md, § 7.8.2), du maître vers build/derives/<zone>/derives.gpkg :

    python -m outils.monde_s57.derives --zone essai

Un fichier par bande d'usage de la fiche de zone ([echelles], § 7.3.5) : derives.gpkg pour le port, derives_u4.gpkg
pour l'approche (§ 7.8.1, étape 11), tirée du même maître et du même MNT par généralisation (BANDE_PORT, plus bas).
Le maître n'est que lu. Trois couches en Lambert Manche, à ouvrir dans QGIS, que l'exporteur S-57 reprend :
- DEPARE_A (DRVAL1, DRVAL2) : zone à données − objets du groupe 1 du maître, découpée par les isobathes ;
- DEPCNT_L (VALDCO) : isobathes, limites entre deux zones de profondeur ;
- SOUNDG_P (sonde) : la sonde la moins profonde de chaque carré de carte au moins à moitié en eau (question 66) ;
- BUAARE_A, hors de la bande du port : zones bâties, qui remplacent le bâti du maître (zones_baties).

Profondeurs en mètres sous le zéro hydrographique (§ 7.3.4) : profondeur = zh − cote du MNT.
Règle de sécurité, « la carte n'est jamais plus profonde que le fond » : tout se tire du fond de la carte, qui vaut en
chaque maille le moins profond des fonds du MNT sur elle et ses huit voisines (les mailles de terre et d'ouvrage du
maître n'y comptent pas), puis lissé sans jamais devenir plus
profond (lisser) pour que les isobathes soient des courbes et non les marches de la maille. Isobathes et sondes sont
ainsi du côté des hauts-fonds, que le fond 3D soit lu maille par maille ou interpolé entre centres de mailles.
Les isobathes sont les lignes de niveau de ce fond, interpolé linéairement sur les deux triangles de chaque carré de
quatre centres de mailles. Un triangle que touche une zone de profondeur a un sommet où le fond de la carte atteint
la borne de la zone : les neuf mailles du MNT autour de ce sommet, dont les quatre du carré, sont donc au moins aussi
profondes que cette borne. Dans une fenêtre de base, un plan d'eau à cote plate (étendue draguée d'une rivière, bief)
ne prend ses voisines que chez lui, et un bief est sondé au zéro de son port (plans_plats).
La commande se termine par ses contrôles (§ 7.10.1) et s'arrête à la première anomalie.
"""

import argparse
import tomllib
from pathlib import Path

import numpy as np
import pyogrio.raw
import rasterio
import rasterio.features
import shapely

from maree.evaluation import surface
from outils.chemins import BUILD, CONFIG, MAITRES
from outils.monde_s57 import gabarit

# m sous le ZH : valeurs standard des isobathes (§ 7.8.2) ; la Manche n'atteint pas la dernière.
ISOBATHES = (0.0, 2.0, 5.0, 10.0, 20.0, 30.0, 50.0, 100.0, 200.0)
# Classes dont les surfaces forment le groupe 1, qui couvre toute la zone à données sans chevauchement : S-57 App. B.1
# (spécification de produit ENC, éd. 2.0), § 3.10.1.
GROUPE_1 = ("DEPARE", "DRGARE", "FLODOC", "HULKES", "LNDARE", "PONTON", "UNSARE")
LIGNES = ("SLCONS_L", "SLCONS_A", "COALNE_L")   # ouvrages et côte du maître : une limite ne les croise qu'en un sommet
# m. ESTIME : grille d'accrochage des calculs de géométrie, 50 fois plus fine que la tolérance de position de 5 cm
# (§ 7.10) ; un éclat plus étroit qu'elle (limites du maître à 1e-11 m de l'emprise, par exemple) disparaît.
GRILLE = 0.001
PRECISION_MNT = 1e-5                        # m : le MNT est en simple précision (2e-6 m à 20 m)
TOLERANCE_POSITION = 0.05                   # m : concordance maître ↔ cellule (§ 7.10.1)
# m sur la carte. ESTIME : une sonde par carré de 2 cm de carte à l'échelle de compilation, densité lisible entre
# les isobathes d'une carte de port ; à régler à la vue de la cellule.
ECART_SONDES = 0.02
# Passes de lissage du fond de la carte. ESTIME : essais à 1, 2 et 3 passes sur la cellule du Havre (MNT à 5 m),
# relus au 1 : 1 500 ; une passe efface les marches de la maille du MNT le long des talus et des digues, chaque
# passe de plus fait gagner à l'estran et aux petits fonds une à deux mailles de plus sur les talus.
PASSES_LISSAGE = 1
BANDE_PORT = 5                              # bande de la cellule de port (§ 7.3.5), que porte toute zone
# Généralisation d'une bande plus petite que le port (§ 7.8.2 : « généralisation croissante par bande »). ESTIME : au
# port le fond de la carte prend le moins profond à une maille près (5 m, 0,4 mm de carte au 1:12 000) et se lisse
# d'une passe ; une autre bande garde ce même fond (voir `deriver`). Essayé le 13/11/2026 au Havre puis abandonné :
# autant de mailles et de passes que le rapport des échelles (4 au 1:45 000), qui élargissait l'estran de 57 à 80 ha.
# Zones bâties (BUAARE ; UOC éd. 4.4.0, § 4.8.14), en mm de carte, ESTIME : deux bâtiments que sépare moins de
# 2 × FERMETURE_BATI (0,6 mm : une rue) sont de la même zone, et une zone de moins de ZONE_BATIE_MIN de côté (2 mm)
# ne se dessine pas ; la zone reste à RETRAIT_BATI mètre du bord des terres, pour n'en partager aucune limite.
FERMETURE_BATI, ZONE_BATIE_MIN, RETRAIT_BATI = 0.3, 2.0, 1.0


def sortie_derives(zone: str, bande: int = BANDE_PORT) -> Path:
    """Dérivés d'une zone à une bande d'usage."""
    return BUILD / "derives" / zone / ("derives.gpkg" if bande == BANDE_PORT else f"derives_u{bande}.gpkg")


def bandes(fiche: dict) -> list[int]:
    """Bandes d'usage d'une zone, du port vers les petites échelles : table [echelles] de sa fiche (u5, u4…) ; le
    port seul sans elle."""
    return sorted((int(cle[1:]) for cle in fiche.get("echelles", {f"u{BANDE_PORT}": 0})), reverse=True)


def zones_baties(zone: str, emprise, terres, echelle: int) -> list:
    """Zones bâties d'une bande plus petite que le port : le bâti en surface du maître dans la zone à données
    (gabarit.BATI), fermé de FERMETURE_BATI, simplifié d'autant et gardé sur les terres."""
    mm = echelle / 1000.0    # mètres par millimètre de carte
    bati = [o["geometry"] for couche in gabarit.BATI for o in lire(MAITRES / zone / "maitre.gpkg", couche)
            if o["geometry"].covered_by(emprise)]
    fermees = shapely.buffer(shapely.buffer(shapely.union_all(bati), FERMETURE_BATI * mm, join_style="mitre"),
                             -FERMETURE_BATI * mm, join_style="mitre")
    zones = shapely.intersection(shapely.simplify(fermees, FERMETURE_BATI * mm), shapely.buffer(terres, -RETRAIT_BATI))
    return [g for g in shapely.get_parts(shapely.set_precision(zones, GRILLE))
            if g.geom_type == "Polygon" and g.area >= (ZONE_BATIE_MIN * mm) ** 2]


def lire(chemin: Path, table: str) -> list[dict]:
    """Lignes d'une table d'un GeoPackage : {champ: valeur, None si nulle} et « geometry » (shapely ou None)."""
    meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=table)
    geometries = [None] * len(valeurs[0]) if wkb is None else shapely.from_wkb(wkb)
    return [{**{c: None if v is None or v != v else v for c, v in zip(meta["fields"], ligne)}, "geometry": g}
            for *ligne, g in zip(*valeurs, geometries)]


def groupe_1_maitre(zone: str) -> list[dict]:
    """Surfaces du groupe 1 du maître, sommets ramenés à la grille d'accrochage : c'est au millimètre que l'exporteur
    les écrit, et les dérivés se calculent sur ces mêmes sommets."""
    maitre = MAITRES / zone / "maitre.gpkg"
    return [{**o, "geometry": shapely.set_precision(o["geometry"], GRILLE)}
            for couche in gabarit.COUCHES if couche[:6] in GROUPE_1 and couche[7] == "A" for o in lire(maitre, couche)]


def couverture(fiche: dict, groupe_1: list[dict]) -> shapely.Polygon:
    """Zone à données d'une zone, en Lambert Manche : la limite du patch si sa fiche la donne (contour de l'emprise,
    § 7.5.1), sinon son emprise. La fiche donne sa limite au centimètre et le maître, découpé sur elle, a des sommets
    plus fins : la limite est alors accrochée aux sommets du maître et élargie à ses surfaces, pour ne laisser entre
    eux ni débord ni filet d'eau, de moins que la tolérance de position (§ 7.10) ; au-delà, c'est le maître ou la
    fiche qui est à corriger. Un filet qui reste entre une terre et la limite (un même point arrondi à un cran d'écart
    au maître : un centimètre sur quinze mètres au bout Nord du bassin de l'Eure) est rendu à la terre : la limite y
    passe au bord de la terre."""
    e = fiche["emprise"]
    limite = shapely.Polygon(e["contour"]) if "contour" in e else shapely.box(e["x_min"], e["y_min"], e["x_max"],
                                                                              e["y_max"])
    terres = shapely.union_all([o["geometry"] for o in groupe_1], grid_size=GRILLE)
    elargie = limite
    # [derives].accrocher_limite : accroché même quand le maître ne déborde pas (base_opale_sud : bout de côte posé
    # 0,1 mm dans la fenêtre, filet d'eau de 214 m resté attaché à la mer, invalide une fois arrondi au 1e-7°)
    if fiche.get("derives", {}).get("accrocher_limite") or not shapely.union(limite, terres, grid_size=GRILLE).equals(limite):
        elargie = shapely.union(shapely.snap(limite, terres, TOLERANCE_POSITION), terres, grid_size=GRILLE)
    filets = [p for p in shapely.get_parts(shapely.difference(elargie, terres, grid_size=GRILLE))
              if shapely.is_empty(p.buffer(-TOLERANCE_POSITION))]
    if filets:
        elargie = shapely.difference(elargie, shapely.union_all(filets), grid_size=GRILLE)
    assert elargie.geom_type == "Polygon" and not elargie.interiors, "zone à données en morceaux ou trouée"
    debord = shapely.hausdorff_distance(limite.exterior, elargie.exterior)
    assert debord < TOLERANCE_POSITION, f"le maître déborde la limite de la zone de {debord:.3f} m"
    return elargie


def dans(forme, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Centres dans la forme, son bord compris à GRILLE près : `fonds` (rasterize) met à terre un centre posé sur le
    bord d'une terre ou d'une cale, que `contains_xy`, strict, laissait en eau (estrans à leur pied, seine_aval
    27/11/2026). Les terres du maître et les cales seules : la limite du patch n'est pas une terre."""
    return shapely.contains_xy(shapely.buffer(forme, GRILLE), X, Y)


def sans_terre(fond: np.ndarray) -> np.ndarray:
    """Fond de la carte où les nœuds sans fond (+inf : terre sans maille en eau voisine) prennent, de proche en proche,
    le moins profond de leurs voisins : seules en dépendent les isobathes tracées à terre, écartées ensuite."""
    while (vides := np.isinf(fond)).any():
        b = np.pad(fond, 1, constant_values=np.inf)
        voisins = np.minimum.reduce([b[i:i + fond.shape[0], j:j + fond.shape[1]] for i in range(3) for j in range(3)])
        if np.isinf(voisins[vides]).all():   # aucune maille en eau
            return np.where(vides, 0.0, fond)
        fond = np.where(vides, voisins, fond)
    return fond


def sans_doublons(forme, fixes: set, arbre: shapely.STRtree):
    """Surface sans les sommets à moins de 5 mm du précédent (bout d'isobathe couché sur un quai) : la cellule, dont
    les sommets s'accrochent à 2 mm, y aurait un côté parcouru deux fois. Des deux, celui du maître (`fixes`, points
    de `arbre`) reste, sinon le plus petit en x puis y : deux zones voisines gardent le même. Un sommet libre à moins
    de 5 mm d'un sommet du maître y est d'abord ramené : la décision est la même dans tous les anneaux qui le portent
    (sinon le bout restait dans l'anneau voisin, où le sommet du maître manque : trou, base_poole 27/11/2026)."""
    def anneau(ligne) -> np.ndarray:
        c = shapely.get_coordinates(ligne)[:-1]   # anneau ouvert : la paire qui ferme l'anneau se traite comme les autres
        libres = np.flatnonzero([tuple(s) not in fixes for s in c])
        i, j = arbre.query_nearest(shapely.points(c[libres]), max_distance=5 * GRILLE, all_matches=False)
        c[libres[i]] = shapely.get_coordinates(arbre.geometries.take(j))
        n = len(c)
        garde = np.ones(n, bool)
        for k in np.flatnonzero(np.hypot(*(np.roll(c, -1, axis=0) - c).T) < 5 * GRILLE):
            a, b = tuple(c[k]), tuple(c[(k + 1) % n])
            garde[(k + 1) % n if a in fixes or (b not in fixes and a < b) else k] = False
        c = c[garde]
        return c if (c[0] == c[-1]).all() else np.vstack([c, c[:1]])

    return shapely.Polygon(anneau(forme.exterior), [anneau(i) for i in forme.interiors])


def fond_carte(profondeur: np.ndarray, libres: list | None = None) -> np.ndarray:
    """Fond de la carte : en chaque maille, le moins profond des fonds du MNT sur elle et ses huit voisines. Rendu
    sur la grille du MNT élargie d'une maille de chaque côté, pour que ses nœuds (centres de mailles) couvrent
    l'emprise. `libres` : pour chacune des neuf mailles du voisinage, ligne par ligne, les nœuds du rendu où elle
    compte (aucune terre ni ouvrage entre les deux centres) ; None : partout."""
    p = np.pad(profondeur, 2, mode="edge")
    lignes, colonnes = p.shape
    voisines = [p[i:lignes - 2 + i, j:colonnes - 2 + j] for i in range(3) for j in range(3)]
    return np.minimum.reduce(voisines if libres is None else [np.where(l, v, np.inf) for l, v in zip(libres, voisines)])


def lisser(fond: np.ndarray, libres: list | None = None, passes: int = PASSES_LISSAGE) -> np.ndarray:
    """Fond de la carte lissé, jamais plus profond que lui : à chaque passe, la moyenne (poids 1-2-1 dans chaque
    sens) des moins profonds des neuf voisins. Chaque valeur moyennée autour d'un nœud est le moins profond d'un
    voisinage qui contient ce nœud : la moyenne ne dépasse donc pas le fond en ce nœud, et les lignes de niveau, qui
    ne reculent que vers le côté profond (de deux mailles par passe au plus sur un talus raide), sont des courbes.
    Un voisin que `libres` écarte (fond_carte), ou sans fond, n'entre pas dans la moyenne."""
    libres = libres or [np.ones(fond.shape, bool)] * 9
    for _ in range(passes):
        p = np.pad(fond_carte(fond, [np.pad(l, 1, mode="edge") for l in libres])[1:-1, 1:-1], 1, mode="edge")
        somme, poids = np.zeros(fond.shape), np.zeros(fond.shape)
        for k, libre in enumerate(libres):
            v = p[k // 3:k // 3 + fond.shape[0], k % 3:k % 3 + fond.shape[1]]
            compte = libre & np.isfinite(v)
            somme += (1, 2, 1)[k // 3] * (1, 2, 1)[k % 3] * np.where(compte, v, 0.0)
            poids += (1, 2, 1)[k // 3] * (1, 2, 1)[k % 3] * compte
        with np.errstate(invalid="ignore", divide="ignore"):
            fond = np.minimum(fond, np.where(poids > 0, somme / poids, np.inf))    # minimum : garde contre l'arrondi
    return fond


def interpoler(fond: np.ndarray, x0: float, y0: float, pas: float, x, y) -> np.ndarray:
    """Fond de la carte en (x, y), linéaire sur les deux triangles de chaque carré de nœuds : ceux des isobathes."""
    u, v = (np.asarray(x) - x0) / pas, (y0 - np.asarray(y)) / pas
    j = np.clip(np.floor(u).astype(int), 0, fond.shape[1] - 2)
    i = np.clip(np.floor(v).astype(int), 0, fond.shape[0] - 2)
    u, v = u - j, v - i
    a, b, c, e = fond[i, j], fond[i, j + 1], fond[i + 1, j], fond[i + 1, j + 1]
    return np.where(u + v <= 1.0, a + u * (b - a) + v * (c - a), e + (1.0 - u) * (c - e) + (1.0 - v) * (b - e))


def coins(grille: np.ndarray, reduction) -> np.ndarray:
    """`reduction` (np.minimum, np.maximum, np.logical_or) des quatre nœuds de chaque carré de nœuds."""
    return reduction.reduce([grille[:-1, :-1], grille[:-1, 1:], grille[1:, :-1], grille[1:, 1:]])


def carres_en_eau(en_eau: np.ndarray, eau, x0: float, y0: float, pas: float) -> tuple[np.ndarray, np.ndarray]:
    """Carrés de nœuds où une isobathe peut passer (isobathes) : ceux qui touchent un nœud en eau (`touche`), et ceux,
    tout à terre ou sur un ouvrage, qui portent de l'eau de la carte (`seule` ; `eau` : hors terres et ouvrages,
    sans ses filets de moins de deux fois la tolérance de position, qui ne s'écrivent pas dans la cellule, § 7.3.5)."""
    touche = coins(en_eau, np.logical_or)
    seule = np.zeros(touche.shape, bool)
    if eau is not None and not (eau := shapely.buffer(eau, -TOLERANCE_POSITION)).is_empty:
        seule = ~touche & rasterio.features.rasterize([eau], touche.shape, all_touched=True, dtype="uint8",
                                                      transform=rasterio.Affine(pas, 0.0, x0, 0.0, -pas, y0)).astype(bool)
    return touche, seule


def suivre_mnt(fond: np.ndarray, en_eau: np.ndarray, seule: np.ndarray, profondeur: np.ndarray) -> np.ndarray:
    """Fond de la carte où les nœuds à terre (ni en eau ni sur un ouvrage en eau) des carrés gardés par l'eau seule
    (carres_en_eau) prennent le fond du MNT (`profondeur`, en chaque nœud : la maille dont il est le centre) quand il
    est moins profond que le fond que leur prête sans_terre. Un niveau ne franchit plus un tel carré que si le MNT
    l'atteint sous l'un de ses nœuds (règle d'isobathes) : l'isobathe se reporte là où le MNT atteint le niveau, au
    lieu de rester ouverte entre deux fonds prêtés (fil d'eau plus étroit qu'une maille, en biais entre des nœuds à
    terre : Holes Bay et Christchurch, base_poole, 10 mailles qui découvrent classées 0-2 m, MNT 1abf1688,
    07/12/2026 ; le fil passe à l'estran). Un nœud est commun à quatre carrés : ses voisins qui touchent l'eau le
    lisent aussi. Jamais plus profond que le fond : on n'y prend qu'un minimum."""
    abaisses = np.zeros(fond.shape, bool)
    for i, j in ((slice(None, -1), slice(None, -1)), (slice(None, -1), slice(1, None)),
                 (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None))):
        abaisses[i, j] |= seule
    return np.where(abaisses & ~en_eau, np.minimum(fond, profondeur), fond)


def isobathes(fond: np.ndarray, x0: float, y0: float, pas: float, en_eau: np.ndarray, eau=None,
              profondeur: np.ndarray | None = None) -> np.ndarray:
    """Segments (n, 2, 2) des lignes de niveau ISOBATHES du fond de la carte. Le point de passage d'un niveau sur un
    côté de triangle est calculé une fois par côté : deux triangles voisins s'y raccordent au bit près. Un nœud à la
    cote exacte du niveau compte du côté profond. Une isobathe s'arrête à la dernière maille qui touche l'eau
    (`en_eau`, nœuds du fond, question 64) : aucun segment dans un carré dont les quatre nœuds sont à terre ou sur un
    ouvrage, sauf s'il porte de l'eau de la carte (`eau` : hors terres et ouvrages, sans ses filets de moins de deux
    fois la tolérance de position, qui ne s'écrivent pas dans la cellule, § 7.3.5). Sans cela, un fil d'eau plus étroit
    qu'une maille, en biais entre des centres à terre, n'était coupé par aucune isobathe et prenait la tranche de l'eau
    où il débouche (Holes Bay et Christchurch, base_poole, 9 mailles découvrantes en 0-2 m, 30/11/2026). Le défaut 64
    ne revient pas : l'eau des carrés qu'il touchait est sous la cale, sauf un coin de 0,8 m² au carré 804,1241.
    Dans un carré gardé par `eau` seule, les nœuds n'ont que le fond que sans_terre leur prête : un niveau n'y passe que
    si le fond du MNT (`profondeur`, en chaque nœud : la maille du MNT dont il est le centre) l'atteint sous l'un de
    ses quatre nœuds. Tout point du carré est dans l'une de ces quatre mailles et les a toutes parmi ses neuf voisines : l'isobathe
    n'y est pas plus profonde que le fond (sinon, à la rencontre de deux fonds prêtés, l'isobathe de 0 m traversait
    un chenal du maître sur un MNT à 4,7 m au-dessus du ZH : base_solent, 50,7501 N 0,8332 O, 02/12/2026). Un fond passé
    par suivre_mnt ne porte plus de tel niveau : l'isobathe n'y est plus coupée, elle passe ailleurs."""
    lignes, colonnes = fond.shape
    touche, seule = carres_en_eau(en_eau, eau, x0, y0, pas)
    if seule.any():
        haut = coins(profondeur, np.maximum)   # fond le plus profond des quatre mailles de chaque carré
    xy = np.stack(np.meshgrid(x0 + pas * np.arange(colonnes), y0 - pas * np.arange(lignes)), axis=-1)
    tout, debut, fin = slice(None), slice(None, -1), slice(1, None)
    segments = []
    for niveau in ISOBATHES:
        garde_niveau = touche | (seule & (haut >= niveau)) if seule.any() else touche

        def passage(a, b):
            """Point du côté a-b où le fond vaut le niveau ; NaN si le côté ne le franchit pas."""
            franchi = (fond[a] >= niveau) != (fond[b] >= niveau)
            with np.errstate(divide="ignore", invalid="ignore"):    # côtés non franchis : écartés par np.where
                t = (niveau - fond[a]) / (fond[b] - fond[a])
                return np.where(franchi[..., None], xy[a] + t[..., None] * (xy[b] - xy[a]), np.nan)

        horizontal = passage((tout, debut), (tout, fin))    # côté Ouest-Est de chaque ligne de nœuds
        vertical = passage((debut, tout), (fin, tout))      # côté Nord-Sud de chaque colonne
        diagonale = passage((debut, fin), (fin, debut))     # diagonale Nord-Est → Sud-Ouest de chaque carré
        # Triangle Nord-Ouest puis triangle Sud-Est du carré : un triangle franchi l'est par deux côtés sur trois.
        for p, q in ((horizontal[:-1], vertical[:, :-1]), (horizontal[1:], vertical[:, 1:])):
            sans_p, sans_q = np.isnan(p[..., 0]), np.isnan(q[..., 0])
            a = np.where(sans_p[..., None], q, p)
            b = np.where((sans_p | sans_q)[..., None], diagonale, q)
            garde = ~np.isnan(a[..., 0]) & ~np.isnan(b[..., 0]) & (a != b).any(axis=-1) & garde_niveau
            segments.append(np.stack([a[garde], b[garde]], axis=1))
    return np.concatenate(segments)


def plans_plats(fiche: dict, X: np.ndarray, Y: np.ndarray, profondeur: np.ndarray, eau: np.ndarray
                ) -> tuple[np.ndarray, np.ndarray]:
    """Plans d'eau à cote plate d'une fenêtre de base ([eau] de la fiche, § 7.5.2 ; les patchs n'en ont pas) : numéro
    par maille (0 ailleurs) et profondeur, sur les mailles en eau (`eau`) dont le centre est dans leur surface OSM.
    - Étendue draguée d'une rivière : la mention sans tirets de sa carte ([eau.carte].<clé>.blanc, base_fonds.fonds_carte),
      soit ses mailles hors de l'estran. Comme un fond dragué du maître (DRGARE, hors des zones de profondeur), elle
      garde sa cote : sans cela, le recul du fond de la carte (deux mailles de 25 m) la portait toute en estran (avant-port
      de Ouistreham, 79 mailles à 3,2 m, tâche monde_cours_eau_classement).
    - Bief ([eau].biefs.<clé>) : plan d'eau tenu par une écluse, sondé au zéro du port comme un bassin (§ 7.5.2), non au
      ZH de la mer ; fond plat au niveau tenu moins le mouillage (base_fonds.fonds_rivieres), d'où la sonde : mouillage −
      (niveau − zéro du port), en m IGN69 (zero_ign69).
    Une maille d'un plan d'eau n'a pour voisines que les siennes (libres, dans deriver) : la carte n'y est pas plus
    profonde que le fond, qu'elle suit à plat ; elle l'est entre son centre et celui d'une maille voisine moins profonde
    hors du plan d'eau, comme au bord d'un fond dragué du maître."""
    e = fiche.get("eau", {})
    biefs = e.get("biefs", {})
    # Une mention bornée à des teintes (blanc_tranches : bassins de Calais) n'est pas un plan : la bande
    # de 0 à 5 m et l'estran au pied des digues le bordent, et le recul de deux mailles n'y touche que le bord.
    cles = [*biefs, *(c for c in e.get("rivieres", []) if "blanc" in (k := e.get("carte", {}).get(c, {}))
                      and "blanc_tranches" not in k)]
    plan = np.zeros(X.shape, "int16")
    if not cles:
        return plan, profondeur
    from outils.monde_socle import base_terre   # base seule
    lues = base_terre.surfaces(fiche, shapely.box(X.min(), Y.min(), X.max(), Y.max()), cles)
    profondeur = profondeur.copy()
    for n, cle in enumerate(sorted(lues), 1):
        m = shapely.contains_xy(lues[cle], X, Y) & eau
        if cle in biefs:
            b = biefs[cle]
            profondeur[m] = b["mouillage"] - (b["niveau_ign69"] - b["zero_ign69"])
        else:
            m &= profondeur >= 0.0
        plan[m] = n
        print(f"  {cle} : {m.sum()} mailles à cote plate" + (f", sonde {profondeur[m].max():.2f} m au zéro du port"
                                                              if cle in biefs and m.any() else ""))
    return plan, profondeur


def sondes(fond: np.ndarray, sondable: np.ndarray, X: np.ndarray, Y: np.ndarray, cote: int) -> list[dict]:
    """Sondes (question 66 de docs/30_monde.md) : dans chaque carré de `cote` mailles dont la moitié au moins est
    sondable (en eau, hors estran découvrant et hors groupe 1 du maître), la maille sondable la moins profonde du fond
    de la carte, arrondie au décimètre par défaut (SOMF = 10, § 7.3.5). Un carré coupé par le bord du MNT se compte sur
    ses seules mailles. Tout carré entièrement sondable garde la sonde de l'ancienne règle."""
    soundg = []
    for i in range(0, fond.shape[0], cote):
        for j in range(0, fond.shape[1], cote):
            carre = (slice(i, i + cote), slice(j, j + cote))
            if 2 * sondable[carre].sum() >= sondable[carre].size:
                di, dj = np.unravel_index(np.argmin(np.where(sondable[carre], fond[carre], np.inf)), fond[carre].shape)
                soundg.append({"geometry": shapely.Point(X[i + di, j + dj], Y[i + di, j + dj]),
                               "sonde": float(np.floor(fond[i + di, j + dj] * 10.0) / 10.0)})
    return soundg


def joindre(faces: np.ndarray, bande: np.ndarray, etroites: np.ndarray) -> np.ndarray:
    """Tranches (`bande`) des faces où chaque face étroite a pris la moins profonde des voisines non étroites dont
    elle partage un côté (deriver), de proche en proche : une face étroite peut n'avoir d'abord que des voisines
    étroites."""
    arbre, bande, etroites = shapely.STRtree(faces), bande.copy(), etroites.copy()
    while etroites.any():
        jointes = {}
        for n in np.flatnonzero(etroites):
            v = arbre.query(faces[n], predicate="intersects")
            v = v[~etroites[v]]
            commun = shapely.length(shapely.intersection(faces[v], faces[n]))
            if commun.any():
                jointes[n] = bande[v[commun > 0]].min()
        assert jointes, f"faces étroites sans zone de profondeur voisine, dont {faces[etroites][0].representative_point().wkt}"
        for n, k in jointes.items():
            bande[n], etroites[n] = k, False
    return bande


def deriver(zone: str, usage: int = BANDE_PORT) -> Path:
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    echelles = {b["bande"]: b["echelle"] for b in region["bandes"]}    # § 7.3.5
    # Décision du 13/11/2026 (remarque d'ETDEL sur l'estran de l'approche) : le fond d'une bande plus petite est celui
    # du port. Remonté de 4 mailles et lissé de 4 passes (rapport des échelles), l'estran passait de 57 à 80 ha et le
    # port de pêche y entrait ; or l'estran vient de la carte du SHOM et a été validé au gel 2. Seules les sondes et
    # les objets s'éclaircissent d'une bande à l'autre.
    echelle, rang = echelles[usage], 1
    groupe_1 = groupe_1_maitre(zone)
    emprise = couverture(fiche, groupe_1)
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as fichier:
        pas, x_min, y_max = fichier.res[0], fichier.bounds.left, fichier.bounds.top
        mnt = fichier.read(1).astype("float64")
    X, Y = np.meshgrid(x_min + pas * (np.arange(mnt.shape[1]) + 0.5), y_max - pas * (np.arange(mnt.shape[0]) + 0.5))
    # ZH et PM95 : une valeur par patch ([niveaux] de la fiche) ; sinon ceux du lieu, en chaque maille (base, § 7.5.1).
    niveaux = fiche.get("niveaux") or {n.lower(): surface(n, X, Y) for n in ("ZH", "PM95")}
    zh, pm95 = niveaux["zh"], niveaux["pm95"]
    profondeur = zh - mnt
    assert profondeur.max() < ISOBATHES[-1], "fond plus profond que la dernière isobathe : allonger ISOBATHES"
    # Les mailles de terre (surfaces du groupe 1 du maître qui ne sont pas des fonds : sans DRVAL1) et d'ouvrage en
    # surface (cales) ne comptent pas parmi les voisines : hautes, elles fabriquaient un estran d'une à deux mailles
    # au pied de chaque quai. Une maille d'ouvrage, en eau pour la carte, garde son propre fond. De même une terre
    # rendue par la limite du patch à une zone voisine ([derives].terres_voisines de la fiche, hors du patch) : sans
    # cela, l'autre moitié d'un ouvrage plus étroit qu'une maille faisait, vue du patch, un estran à son pied.
    voisines = [shapely.Polygon(p) for p in fiche.get("derives", {}).get("terres_voisines", [])]
    # [derives].sans_voisines_hors_patch : aucune maille hors du patch ne compte. Le MNT maître n'y porte pas le fond
    # d'une carte : radier d'une forme fermée, barges d'un bassin exclu, fond brut sous la zone voisine fabriquaient un
    # estran ou une marche le long de la limite (neuf estrans à Port 2000, mesurés le 15/11/2026).
    if fiche.get("derives", {}).get("sans_voisines_hors_patch"):
        voisines.append(shapely.box(x_min, y_max - pas * profondeur.shape[0], x_min + pas * profondeur.shape[1], y_max)
                        .buffer(2 * pas).difference(emprise))
    terre = (dans(shapely.union_all([o["geometry"] for o in groupe_1 if o.get("DRVAL1") is None]), X, Y)
             | shapely.contains_xy(shapely.union_all(voisines), X, Y))
    ouvrage = ~terre & dans(shapely.union_all(
        [o["geometry"] for o in lire(MAITRES / zone / "maitre.gpkg", "SLCONS_A")]), X, Y)
    plan, profondeur = plans_plats(fiche, X, Y, profondeur, ~terre & ~ouvrage)
    en_mer = np.where(terre | ouvrage, np.inf, profondeur)
    x0, y0 = x_min - pas / 2, y_max + pas / 2    # nœud du coin Nord-Ouest du fond de la carte
    # Deux mailles en eau que sépare une terre ou un ouvrage (digue plus étroite qu'une maille, en biais) ne sont pas
    # voisines : le milieu de leurs centres est alors à terre. Un nœud à terre n'est le voisin d'aucun autre : le
    # fond qu'il reçoit des mailles en eau qui le touchent ne sert qu'à tracer l'isobathe jusqu'au trait de côte.
    solide = shapely.union_all([o["geometry"] for o in groupe_1 if o.get("DRVAL1") is None] + voisines
                               + [o["geometry"] for o in lire(MAITRES / zone / "maitre.gpkg", "SLCONS_A")])
    shapely.prepare(solide)
    XN, YN = np.meshgrid(x0 + pas * np.arange(profondeur.shape[1] + 2), y0 - pas * np.arange(profondeur.shape[0] + 2))
    a_terre = np.pad(shapely.contains_xy(solide, XN, YN), 1)
    libres = [~shapely.contains_xy(solide, XN + (j - 1) * pas / 2, YN - (i - 1) * pas / 2)
              & ~a_terre[i:i + XN.shape[0], j:j + XN.shape[1]] for i in range(3) for j in range(3)]
    libres[4] = np.ones(XN.shape, bool)   # la maille elle-même
    if plan.any():   # une maille d'un plan d'eau à cote plate n'a pour voisines que les siennes (plans_plats)
        p = np.pad(plan, 2)
        propre = p[1:-1, 1:-1]
        libres = [libre & ((propre == 0) | (p[k // 3:k // 3 + propre.shape[0], k % 3:k % 3 + propre.shape[1]] == propre))
                  for k, libre in enumerate(libres)]
    carte = fond_carte(en_mer, libres)
    for _ in range(rang - 1):    # le moins profond à `rang` mailles près, de proche en proche entre mailles voisines
        carte = fond_carte(carte, [np.pad(l, 1, mode="edge") for l in libres])[1:-1, 1:-1]
    fond = np.minimum(sans_terre(lisser(carte, libres, PASSES_LISSAGE * rang)),
                      np.pad(np.where(ouvrage, profondeur, np.inf), 1, constant_values=np.inf))

    # --- DEPARE : l'eau hors du groupe 1 du maître, découpée par les isobathes, chaque morceau classé par le fond
    # de la carte en un point intérieur. Bornes : −H (hauteur du trait de côte au-dessus du zéro des sondes) pour
    # l'estran, puis les isobathes (UOC éd. 4.4.0, S-57 App. B.1 annexe A, § 5.4.3 et note (a) de la figure 6).
    eau = shapely.difference(emprise, shapely.union_all([o["geometry"] for o in groupe_1]), grid_size=GRILLE)
    noeuds_eau, eau_carte = np.pad(np.isfinite(en_mer), 1), shapely.difference(eau, solide, grid_size=GRILLE)
    fond_noeuds = np.pad(profondeur, 1, mode="edge")
    # avant les isobathes et le classement des faces, qui lisent le même fond
    fond = suivre_mnt(fond, noeuds_eau, carres_en_eau(noeuds_eau, eau_carte, x0, y0, pas)[1], fond_noeuds)
    traits = shapely.union_all(np.append(shapely.linestrings(isobathes(fond, x0, y0, pas, noeuds_eau, eau_carte,
                                                                     fond_noeuds)),
                                         eau.boundary), grid_size=GRILLE)
    faces = shapely.get_parts(shapely.polygonize([traits]))
    interieurs = shapely.point_on_surface(faces)
    shapely.prepare(eau)
    dedans = shapely.contains(eau, interieurs)
    faces, interieurs = faces[dedans], interieurs[dedans]
    bande = np.searchsorted(ISOBATHES, interpoler(fond, x0, y0, pas, shapely.get_x(interieurs),
                                                  shapely.get_y(interieurs)), side="right")
    # Au décimètre, du côté des hauts-fonds ; plus haut que le trait de côte là où le MNT le dépasse en eau.
    en_eau = shapely.contains_xy(eau, X, Y)
    # Une face moins large que deux fois la tolérance de position (éclat d'isobathe au coin d'une limite : ses côtés
    # de quelques millimètres ne s'écrivent pas dans la cellule, § 7.3.5) ou sans aucun centre de maille en eau (éclat
    # au bout d'une isobathe qui finit sur un quai, filet le long d'un ouvrage étroit dont l'autre bord découvre :
    # aucune maille du MNT ne la porte) rejoint la moins profonde des voisines dont elle partage un côté (§ 7.8.2).
    # Celle qu'elle longe le plus mettait à 5-10 m une bande de 1,6 m au pied de la cale ANT-SLCONS-0106 d'Antifer, où
    # le fond entre les centres de mailles remonte à 0,36 m (09/12/2026) ; contrôlé en fin de commande.
    arbre = shapely.STRtree(faces)
    etroites = np.ones(len(faces), bool)
    etroites[arbre.query(shapely.points(X[en_eau], Y[en_eau]), predicate="within")[1]] = False
    sans_centre = etroites.copy()
    etroites |=shapely.is_empty(shapely.buffer(faces, -TOLERANCE_POSITION))
    bande = joindre(faces, bande, etroites)
    # Borne haute de l'estran, −H (UOC, § 5.4.3) : là où H varie (base), la plus grande sur l'eau de la zone, qui garde
    # la carte jamais plus profonde que le fond.
    bornes = (float(np.floor(min(np.where(en_eau, zh - pm95, np.inf).min(), profondeur[en_eau].min()) * 10.0) / 10.0),
              *ISOBATHES)
    fixes = {tuple(s) for o in groupe_1 for s in shapely.get_coordinates(o["geometry"])}
    arbre = shapely.STRtree(shapely.points(np.array(list(fixes)).reshape(-1, 2)))
    depare = [{"geometry": g, "DRVAL1": bornes[k], "DRVAL2": bornes[k + 1], "bande": k}
              for k in np.unique(bande) for g in shapely.get_parts(shapely.union_all(faces[bande == k]))]
    # Un ouvrage du maître planté en eau (épi, estacade, cale) : la limite d'une zone qui croise son trait ou son
    # contour y prend un sommet, que la topologie de la cellule exige (deux limites ne se croisent qu'en un sommet).
    lignes = shapely.union_all([shapely.boundary(g) if g.geom_type == "Polygon" else g for g in (
        shapely.set_precision(o["geometry"], GRILLE) for couche in LIGNES for o in lire(MAITRES / zone / "maitre.gpkg", couche))])
    for o in depare:
        croisements = shapely.extract_unique_points(shapely.intersection(o["geometry"].boundary, lignes))
        if not croisements.is_empty:
            o["geometry"] = shapely.snap(o["geometry"], croisements, GRILLE)
        o["geometry"] = sans_doublons(o["geometry"], fixes, arbre)

    # --- DEPCNT : limite commune aux zones plus profondes et moins profondes que chaque isobathe.
    depcnt = []
    for k, niveau in enumerate(ISOBATHES):
        dessus = [o["geometry"] for o in depare if o["bande"] <= k]
        dessous = [o["geometry"] for o in depare if o["bande"] > k]
        if dessus and dessous:
            limite = shapely.line_merge(shapely.intersection(shapely.union_all(dessus).boundary,
                                                             shapely.union_all(dessous).boundary))
            depcnt += [{"geometry": g, "VALDCO": niveau} for g in shapely.get_parts(limite)
                       if g.geom_type == "LineString"]

    # --- SOUNDG : une sonde par carré au moins à moitié en eau (sondes).
    fond_mailles = fond[1:-1, 1:-1]
    cote = max(1, round(ECART_SONDES * echelle / pas))    # mailles par carré de sondes
    soundg = sondes(fond_mailles, en_eau & (fond_mailles >= 0.0), X, Y, cote)

    baties = [] if usage == BANDE_PORT else [{"geometry": g} for g in zones_baties(zone, emprise, solide, echelle)]
    sortie = sortie_derives(zone, usage)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.unlink(missing_ok=True)
    for table, geometrie, champs, objets in (("DEPARE_A", "Polygon", ("DRVAL1", "DRVAL2"), depare),
                                             ("DEPCNT_L", "LineString", ("VALDCO",), depcnt),
                                             ("SOUNDG_P", "Point", ("sonde",), soundg),
                                             *([("BUAARE_A", "Polygon", (), baties)] if baties else [])):
        with gabarit.date_fixe():
            pyogrio.raw.write(sortie, shapely.to_wkb(np.array([o["geometry"] for o in objets], dtype=object)),
                              [np.array([o[c] for o in objets], dtype="float64") for c in champs], list(champs),
                              layer=table, driver="GPKG", geometry_type=geometrie, crs=gabarit.scr())
    print(f"Dérivés de la zone {zone} au 1:{echelle} écrits dans {sortie}")
    print(f"  DEPARE {len(depare)}, DEPCNT {len(depcnt)}, SOUNDG {len(soundg)} (une par carré de {cote * pas:.0f} m)"
          + f", BUAARE {len(baties)}" * bool(baties))

    # --- Contrôles (§ 7.8.2, § 7.10.1), sur le fichier relu.
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    depare, soundg = lire(sortie, "DEPARE_A"), lire(sortie, "SOUNDG_P")
    ok(shapely.is_valid([o["geometry"] for o in depare + lire(sortie, "DEPCNT_L") + baties]).all(),
       "géométries valides")
    # Trou et chevauchement se mesurent à la grille d'accrochage, celle qui a posé les sommets des DEPARE sur les
    # limites du maître : l'écart d'un sommet à la limite qu'il coupe (moins de 1 mm) n'est ni l'un ni l'autre, et
    # l'éclat qu'il laisse le long d'une limite oblique, plus étroit que la grille, disparaît à l'érosion d'une
    # maille. L'exporteur refait ce contrôle sur la topologie, exactement.
    surfaces = np.array([o["geometry"] for o in groupe_1 + depare])
    couvert = shapely.union_all(surfaces, grid_size=GRILLE)
    trou = shapely.symmetric_difference(emprise, couvert, grid_size=GRILLE)
    i, j = shapely.STRtree(surfaces).query(surfaces, predicate="intersects")
    chevauchement = shapely.intersection(surfaces[i[i < j]], surfaces[j[i < j]], grid_size=GRILLE)
    ok(shapely.is_empty(shapely.buffer(np.append(chevauchement, trou), -GRILLE)).all(),
       f"groupe 1 : {len(surfaces)} surfaces couvrent la zone à données, sans trou ni chevauchement")
    testees = 0
    for o in depare + [o for o in groupe_1 if o.get("DRVAL1") is not None]:    # zones de profondeur, fonds dragués
        shapely.prepare(o["geometry"])
        dedans = shapely.contains_xy(o["geometry"], X, Y) & ~terre    # une maille à terre ne porte pas le fond de la carte
        testees += dedans.sum()
        if dedans.any() and profondeur[dedans].min() < o["DRVAL1"] - PRECISION_MNT:
            raise AssertionError(f"carte plus profonde que le MNT : DRVAL1 {o['DRVAL1']} m, fond "
                                 f"{profondeur[dedans].min():.2f} m")
    ok((fond <= fond_carte(en_mer, libres)).all(), "fond lissé jamais plus profond que le fond de la carte, en chaque nœud")
    if usage != BANDE_PORT:    # raccord des bandes : la carte généralisée n'est pas plus profonde que celle du port
        ok((fond <= np.minimum(sans_terre(lisser(fond_carte(en_mer, libres), libres)), np.pad(
            np.where(ouvrage, profondeur, np.inf), 1, constant_values=np.inf))).all(),
           f"fond de la bande {usage} jamais plus profond que celui de la carte du port, en chaque nœud")
    ok(testees, f"carte jamais plus profonde que le MNT : DRVAL1 ≤ fond en {testees} centres de mailles")
    ok(all(o["sonde"] <= profondeur[int((y_max - o["geometry"].y) // pas), int((o["geometry"].x - x_min) // pas)]
           for o in soundg), f"{len(soundg)} sondes, aucune plus profonde que le MNT")
    # Clause « points d'isobathe » de la recette (outils/monde_recette/recette.py, carte_fond), ici pour que deriver
    # s'arrête sur ce qu'elle refuserait : DEPCNT semé tous les demi-pas, VALDCO jamais plus profond que la plus
    # profonde des neuf mailles du MNT autour de la maille du point (maille comptée depuis le Sud, comme la recette).
    # Une face sans centre de maille hors des terres n'est jugée par aucun contrôle ci-dessus (base_solent, 02/12/2026).
    bord = np.pad(profondeur, 1, mode="edge")
    autour = np.max([bord[i:i + profondeur.shape[0], j:j + profondeur.shape[1]] for i in range(3) for j in range(3)],
                    axis=0)
    points = np.vstack([np.column_stack((c := shapely.get_coordinates(shapely.segmentize(o["geometry"], pas / 2)),
                                         np.full(len(c), o["VALDCO"]))) for o in lire(sortie, "DEPCNT_L")]
                       + [np.empty((0, 3))])
    ligne = profondeur.shape[0] - 1 - np.clip(((points[:, 1] - (y_max - pas * profondeur.shape[0])) // pas).astype(int),
                                              0, profondeur.shape[0] - 1)
    exces = points[:, 2] - autour[ligne, np.clip(((points[:, 0] - x_min) // pas).astype(int), 0, profondeur.shape[1] - 1)]
    if (n := int((exces > PRECISION_MNT).sum())):
        k = int(exces.argmax())
        raise AssertionError(f"{n} points d'isobathe plus profonds que le MNT, jusqu'à {exces[k]:.2f} m en "
                             f"x = {points[k, 0]:.1f}, y = {points[k, 1]:.1f}")
    ok(True, f"{len(points)} points d'isobathe, aucun plus profond que les neuf mailles du MNT autour")
    # Une face sans centre de maille n'est jugée ni aux centres ni aux isobathes : sa DRVAL1 n'est pas plus profonde que
    # la moins profonde des mailles hors des terres qu'elle touche, ouvrages compris (bande d'Antifer : 5 m sur la
    # cale à 2,29 m au-dessus du ZH, 09/12/2026).
    jugees = 0
    for n in np.flatnonzero(sans_centre):
        gauche, bas, droite, haut_ = faces[n].bounds
        i = slice(max(int((y_max - haut_) // pas), 0), int((y_max - bas) // pas) + 1)
        j = slice(max(int((gauche - x_min) // pas), 0), int((droite - x_min) // pas) + 1)
        touchees = ~terre[i, j] & shapely.intersects(faces[n], shapely.box(X[i, j] - pas / 2, Y[i, j] - pas / 2,
                                                                           X[i, j] + pas / 2, Y[i, j] + pas / 2))
        if touchees.any():
            jugees += 1
            if bornes[bande[n]] > profondeur[i, j][touchees].min() + PRECISION_MNT:
                p = faces[n].representative_point()
                raise AssertionError(f"face sans centre de maille plus profonde que le MNT : DRVAL1 {bornes[bande[n]]} m,"
                                     f" fond {profondeur[i, j][touchees].min():.2f} m, en x = {p.x:.1f}, y = {p.y:.1f}")
    ok(True, f"{jugees} faces sans centre de maille, DRVAL1 ≤ la moins profonde des mailles hors terre qu'elles touchent")
    return sortie


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Dérivés cartographiques d'une zone (§ 7.8.2)")
    arguments.add_argument("--zone", required=True, help="nom de la fiche de zone : config/zones/<zone>.toml")
    zone_ = arguments.parse_args().zone
    for bande_ in bandes(tomllib.loads((CONFIG / "zones" / f"{zone_}.toml").read_text(encoding="utf-8"))):
        deriver(zone_, bande_)
