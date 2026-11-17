# ETDEL © 2026 — habillage 3D, sol dessiné : classes du sol, couleurs mesurées sur la BD ORTHO, une image par tuile
"""Sol dessiné d'une zone (docs/30_monde.md, § 7.8.1 étape 10, § 7.9.5), appelé par outils/monde_3d/generer.py quand la
fiche de zone porte la table [habillage]. L'habillage ne déplace rien : il ne donne que des couleurs.

Le sol est découpé en classes, tracées l'une sur l'autre dans l'ordre de CLASSES, depuis des données vectorielles :
    estran_bas, estran, terre     d'après la cote du terrain 3D, interpolé entre ses nœuds : sous le niveau de l'eau
                      de la BD ORTHO ([habillage].niveau_ortho), de là à la PM du coefficient 95 ([niveaux].pm95),
                      au-dessus ; toute LNDARE_A du maître est de la terre
    plage, parc, pelouse, bois, bassin     surfaces d'OpenStreetMap (SURFACES). Bassin : dans le patch
                      ([emprise].contour), où le fond est celui de la carte, seulement sur la terre ; hors du patch,
                      où le MNT ne porte que le plan d'eau, partout
    quai, digue, cale, appontement         ouvrages du maître : terre-plein coté (LNDARE_A à x3d_hauteur), SLCONS_A de
                                           CATSLC 1, cale (CATSLC 12 ou 13), autre SLCONS_A (jetée, tête, rampe)
    cour              bande de COUR autour des emprises du bâti du maître (trottoir, cour)
    voie_ferree, tramway, chaussee         lignes d'OpenStreetMap élargies (VOIES, FER), hors ponts et tunnels, et parcs
                                           de stationnement
OpenStreetMap : extrait régional [habillage].osm de la fiche (ODbL), lu par GDAL. La BD TOPO du dossier de la zone ne
porte que les tronçons de route hors sol (686 pour la baie de Seine) : elle ne donne ici que la largeur d'une voie.
Couleur d'une classe : médiane des pixels de la BD ORTHO ([sources].ortho, au pas de PAS_ORTHO) là où la classe est
visible, hors des toits (emprises du bâti élargies de MARGE_TOIT) ; l'estran, au-dessus du zéro hydrographique et
hors des plans d'eau d'OSM, que la photo montre en eau. L'estran bas était sous l'eau à la prise de vue : sa couleur
est celle de l'eau qui le couvrait, faute de mieux. Une classe sans pixel dans la zone n'est pas tracée. La BD ORTHO
ne sert qu'à cette mesure : aucune image n'en est tirée. Classes de HORS_IMAGE : mesurées de même, pour la couleur
unie d'objets que l'image ne porte pas (tabliers en l'air, pontons, ducs-d'Albe).
Image d'une tuile : PNG de PIXELS de côté ([habillage].unie_px pour une tuile d'une seule classe), Nord en haut, qui
couvre exactement la tuile ; tracée FIN fois plus fin puis
réduite par moyenne, pour des bords sans marches. Chaque ouvrage y déborde de DEBORD sur ce qui n'est pas un ouvrage :
le bord de sa dalle ne prend pas la couleur du voisin. Dans les .glb de la tuile, le matériau « terrain_emerge » la porte,
coordonnées de 0 à 1 d'après la position (construire_blender.py) : terrain émergé et dessus des ouvrages. Le flanc
d'un ouvrage (parement) a la couleur unie de la classe de son dessus : vu d'avion, un parement ne se mesure pas. ESTIME.
Monde en pyramide (outils/monde_3d/monde.py) : l'image d'une tuile z/x/y est assemblée là-bas depuis le tracé fin de
chaque maître habillé (`image(boite, rvb=True)`), dans son contour.
"""

import io
import re

import numpy as np
import pyogrio.raw
import rasterio.features
import rasterio.transform
import shapely
from PIL import Image

from outils.chemins import SOURCES
from outils.monde_s57 import gabarit, squelette
from pytheas.commun import geo

CLASSES = ("estran_bas", "estran", "terre", "plage", "parc", "pelouse", "bois", "bassin", "quai", "digue", "cale",
           "appontement", "cour", "voie_ferree", "tramway", "chaussee")
OUVRAGES = ("quai", "digue", "cale", "appontement")
HORS_IMAGE = ("tablier", "ponton", "pieu")
NOMS = CLASSES + HORS_IMAGE
RIEN = 255   # hors mesure : toits, fonds sous le zéro hydrographique
# ESTIME (finesse) : 1 024 pixels pour 1 km, 0,98 m par pixel, soit un pixel d'écran à 2,7 km dans une vue de 40° sur
# 1 920 pixels ; une chaussée de 6 m y fait 6 pixels. En mémoire vidéo : 4,2 Mo par tuile avec ses niveaux de réduction
# (RVB 8 bits), 5,6 Mo en RVBA. À 2 048 : quatre fois plus, et le rendu « compatibilité » de Phileas la réduit à 1 024.
PIXELS = 1024
FIN = 2            # ESTIME : tracé à 0,49 m puis réduit par moyenne de 2 × 2
DEBORD = 1.5       # m : ESTIME, une maille et demie de l'image
PAS_ORTHO = 1.0    # m : maille de la mesure, celle de la BD ORTHO du dossier (comme banque_bati.PAS_ORTHO)
MARGE_TOIT = 1.0   # m : ESTIME, comme banque_bati.MARGE : débord des toits et recalage de l'image
COUR = 3.0         # m : ESTIME, largeur d'un trottoir de ville ; bande tracée autour du bâti, sous les chaussées
# m : largeur d'une voie de chaussée. Médiane de largeur_de_chaussee / nombre_de_voies des 439 tronçons de route de la
# BD TOPO du dossier ign_decor_baie_de_seine qui portent les deux (IGN, Licence Ouverte 2.0), mesurée le 13/11/2026.
LARGEUR_VOIE = 3.0
# Chaussées : classe OSM (highway) → nombre de voies quand la ligne ne porte ni « width » ni « lanes ». ESTIME : deux
# voies pour une rue, une pour une desserte. Chemins, pistes, escaliers et rues piétonnes ne sont pas tracés : à 1 m
# par pixel ils ne feraient qu'un trait.
VOIES = {"motorway": 2, "trunk": 2, "primary": 2, "secondary": 2, "tertiary": 2, "unclassified": 2, "residential": 2,
         "motorway_link": 1, "trunk_link": 1, "primary_link": 1, "secondary_link": 1, "tertiary_link": 1,
         "living_street": 1, "service": 1}
FER = {"rail": "voie_ferree", "tram": "tramway"}
LARGEUR_FER = 4.0   # m : ESTIME, plate-forme d'une voie à écartement normal (1,435 m) avec son ballast
# (classe, champ de la couche « multipolygons » d'OSM, valeurs)
SURFACES = (("plage", "natural", ("beach", "sand")), ("parc", "leisure", ("park", "garden")),
            ("pelouse", "landuse", ("grass", "flowerbed", "village_green", "recreation_ground")),
            ("bois", "natural", ("scrub", "wood")), ("bois", "landuse", ("forest",)),
            ("bassin", "natural", ("water",)), ("chaussee", "amenity", ("parking",)))
HORS_SOL = re.compile(r'"(tunnel|bridge|covered)"=>|underground')   # étiquettes de ce qui n'est pas au sol


def lire_osm(chemin, boite) -> dict[str, list]:
    """{classe: [surfaces en Lambert Manche]} tirées de l'extrait OSM, pour ce qui touche la boîte (x_min, y_min,
    x_max, y_max)."""
    lat, lon = geo.monde_vers_geo(np.array(boite, float)[[0, 0, 2, 2]], np.array(boite, float)[[1, 3, 1, 3]])
    formes = {}

    def lire(couche: str):
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=couche, bbox=(lon.min(), lat.min(), lon.max(), lat.max()))
        lus = shapely.transform(shapely.from_wkb(wkb), lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])))
        return zip(lus, (dict(zip(meta["fields"], ligne)) for ligne in zip(*valeurs)))

    for ligne, e in lire("lines"):
        autres = e["other_tags"] or ""
        if HORS_SOL.search(autres):
            continue
        if e["highway"] in VOIES:
            large, voies = (re.search(rf'"{cle}"=>"(\d+(?:\.\d+)?)"', autres) for cle in ("width", "lanes"))
            largeur = float(large[1]) if large else LARGEUR_VOIE * (float(voies[1]) if voies else VOIES[e["highway"]])
            formes.setdefault("chaussee", []).append(ligne.buffer(largeur / 2))
        elif e["railway"] in FER:
            formes.setdefault(FER[e["railway"]], []).append(ligne.buffer(LARGEUR_FER / 2))
    for surface, e in lire("multipolygons"):
        classe = next((c for c, champ, valeurs in SURFACES if e[champ] in valeurs), None)
        if classe and not HORS_SOL.search(e["other_tags"] or "") and shapely.is_valid(surface):
            formes.setdefault(classe, []).append(surface)
    return formes


def emprise_de(e: dict) -> tuple:
    return e["x_min"], e["y_min"], e["x_max"], e["y_max"]


def classe_ouvrage(o: dict) -> str:
    """Classe du sol d'un SLCONS_A du maître."""
    return "digue" if o["CATSLC"] == 1 else "cale" if o["CATSLC"] in squelette.PENTES else "appontement"


def classer(fiche: dict, maitre: dict, tabliers: list) -> dict[str, list]:
    """{classe: [surfaces]} de la zone : OSM, puis le maître. `tabliers` : surfaces des passerelles et des ponts."""
    e = fiche["emprise"]
    formes = lire_osm(SOURCES / fiche["habillage"]["osm"], emprise_de(e))
    formes["terre"] = [o["geometry"] for o in maitre["LNDARE_A"]]
    formes["patch"] = [shapely.Polygon(e["contour"]) if "contour" in e else shapely.box(*emprise_de(e))]
    formes["quai"] = [o["geometry"] for o in maitre["LNDARE_A"] if o["x3d_hauteur"] is not None]
    for o in maitre["SLCONS_A"]:
        formes.setdefault(classe_ouvrage(o), []).append(o["geometry"])
    bati = [o["geometry"] for couche in gabarit.BATI for o in maitre[couche]]
    formes["cour"] = list(shapely.buffer(bati, COUR, quad_segs=2))
    formes["toit"] = list(shapely.buffer(bati, MARGE_TOIT, quad_segs=2))
    formes["tablier"] = tabliers
    formes["ponton"] = [o["geometry"].buffer(1.0) for o in maitre["PONTON_L"]]
    formes["pieu"] = [o["geometry"].buffer(1.5) for o in maitre["MORFAC_P"]]   # generer.RAYONS
    return formes


def materiaux(maitre: dict) -> dict[str, str]:
    """{id_monde: matériau du flanc} des ouvrages : « parement_<classe du dessus> », ou « pieu »."""
    return ({o["id_monde"]: "parement_quai" for couche in ("LNDARE_A", "SLCONS_L") for o in maitre[couche]}
            | {o["id_monde"]: "parement_" + classe_ouvrage(o) for o in maitre["SLCONS_A"]}
            | {o["id_monde"]: "pieu" for o in maitre["MORFAC_P"]})


def grille(formes: dict, noms: tuple, cotes: np.ndarray, seuils: tuple, boite, pas: float, mesure: bool) -> np.ndarray:
    """Rang dans NOMS de la classe visible en chaque maille de la boîte (ligne 0 au Nord), les classes de `noms`
    tracées dans leur ordre. `cotes` : terrain 3D au centre des mailles ; `seuils` : cotes où commencent l'estran et
    la terre ; `mesure` : pour mesurer les couleurs, sans débord des ouvrages, et RIEN là où l'eau cache le sol."""
    x0, y0, x1, y1 = boite
    passage, cadre = rasterio.transform.from_origin(x0, y1, pas, pas), shapely.box(*boite)
    bas, estran, terre = (NOMS.index(nom) for nom in CLASSES[:3])
    rangs = np.where(cotes >= seuils[1], terre, np.where(cotes >= seuils[0], estran, bas)).astype("uint8")

    def tracer(liste, rang: int, sur: np.ndarray) -> np.ndarray:
        dedans = [(g, rang) for g in liste if g.intersects(cadre)]
        return rasterio.features.rasterize(dedans, out=sur, transform=passage) if dedans else sur

    for nom in noms:
        if nom == "bassin":   # dans le patch, sur ce qui n'est pas de l'estran ; hors du patch, partout
            eau, patch = (tracer(formes.get(cle, []), 1, np.zeros(rangs.shape, "uint8")) > 0 for cle in (nom, "patch"))
            garde = eau & ((rangs >= terre) | ~patch)
            rangs[garde] = NOMS.index(nom)
            if mesure:
                rangs[eau & ~garde] = RIEN
            continue
        if nom == OUVRAGES[0] and not mesure:
            for ouvrage in OUVRAGES:
                tracer(shapely.buffer(formes.get(ouvrage, []), DEBORD, quad_segs=2), NOMS.index(ouvrage), rangs)
        tracer(formes.get(nom, []), NOMS.index(nom) if nom in NOMS else RIEN, rangs)
    return rangs


def preparer(fiche: dict, maitre: dict, tabliers: list, noeuds: np.ndarray, pas: float, x0: float, y0: float) -> tuple:
    """Palette mesurée, {classe: {couleur sRGB sur 255, pixels mesurés}}, et fonction (boîte d'une tuile) → octets de
    son image. `noeuds` : nœuds du terrain 3D (ligne 0 au Sud), au pas `pas` depuis (x0, y0)."""
    formes, seuils = classer(fiche, maitre, tabliers), (fiche["habillage"]["niveau_ortho"], fiche["niveaux"]["pm95"])

    def cotes(boite, maille: float) -> np.ndarray:
        """Terrain 3D au centre des mailles de la boîte, ligne 0 au Nord, interpolé entre ses nœuds."""
        x = (boite[0] + maille * (np.arange(round((boite[2] - boite[0]) / maille)) + 0.5) - x0) / pas
        y = (boite[3] - maille * (np.arange(round((boite[3] - boite[1]) / maille)) + 0.5) - y0) / pas
        k, m = np.clip(x.astype(int), 0, noeuds.shape[1] - 2), np.clip(y.astype(int), 0, noeuds.shape[0] - 2)
        u, v = (x - k)[None, :], (y - m)[:, None]
        return (noeuds[np.ix_(m, k)] * (1 - u) * (1 - v) + noeuds[np.ix_(m, k + 1)] * u * (1 - v)
                + noeuds[np.ix_(m + 1, k)] * (1 - u) * v + noeuds[np.ix_(m + 1, k + 1)] * u * v)

    zone = emprise_de(fiche["emprise"])
    ortho, _ = squelette.mosaique(SOURCES / fiche["sources"]["ortho"], "ortho", zone, PAS_ORTHO)
    z = cotes(zone, PAS_ORTHO)
    rangs = grille(formes, (*NOMS, "toit"), z, seuils, zone, PAS_ORTHO, True)
    rangs[(z < fiche["niveaux"]["zh"]) & (rangs == NOMS.index("estran_bas"))] = RIEN   # toujours sous l'eau
    rangs[~ortho.any(0)] = RIEN   # noir : sans donnée
    palette = {}
    for k, nom in enumerate(NOMS):
        pixels = ortho[:, rangs == k]
        if pixels.size:
            palette[nom] = {"couleur": [int(v) for v in np.median(pixels, axis=1)], "pixels_mesures": pixels.shape[1]}
    # shortcut: une zone dont la BD ORTHO ne montre ni estran ni terre aurait ces mailles en noir ; à traiter si une
    # zone en a (zone d'essai sans orthophoto : pas de table [habillage])
    table = np.zeros((256, 3), "uint8")
    for nom, m in palette.items():
        table[NOMS.index(nom)] = m["couleur"]
    traces = tuple(nom for nom in CLASSES if nom in palette)

    def image(boite, rvb=False) -> bytes:
        """PNG de la boîte ; `rvb` (monde.py) : le tracé FIN fois plus fin, tableau RVB non réduit, ligne 0 au Nord."""
        maille = (boite[2] - boite[0]) / (PIXELS * FIN)
        rangs = grille(formes, traces, cotes(boite, maille), seuils, boite, maille, False)
        if rvb:
            return table[rangs]
        fine = Image.fromarray(table[rangs], "RGB")
        # [habillage].unie_px : une tuile d'une seule classe a une image de ce côté, de la même couleur
        cote = fiche["habillage"]["unie_px"] if "unie_px" in fiche["habillage"] and (rangs == rangs.flat[0]).all() \
            else PIXELS
        octets = io.BytesIO()
        fine.resize((cote, cote), Image.BOX).save(octets, "PNG", optimize=True)
        return octets.getvalue()
    return palette, image
