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
Hors de ces contours, sur la terre, le sol lointain (`lointain`) : classes d'occupation du sol d'OSM (LOINTAIN),
couleurs mesurées de même sur la BD ORTHO hors des maîtres habillés.
"""

import io
import re
import tomllib
import warnings

import numpy as np
import pyogrio.raw
import rasterio.errors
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
# Sol lointain (monde.py : hors des contours des maîtres habillés), classes d'occupation du sol d'OSM (couche
# « multipolygons », landuse et natural), tracées dans cet ordre, sur la terre seule (au-dessus de la PM95) : l'estran
# reste celui de l'altitude. Ni voies ni parcs : à 3 à 50 m par pixel (niveaux 13 à 9), une chaussée ne fait pas un trait.
LOINTAIN = (("culture", "landuse", ("farmland",)),
            ("prairie", "landuse", ("meadow", "grass", "village_green", "recreation_ground", "greenfield")),
            ("prairie", "natural", ("grassland",)), ("verger", "landuse", ("orchard",)),
            ("bati", "landuse", ("residential", "farmyard")),
            ("industrie", "landuse", ("industrial", "commercial", "retail", "railway", "construction", "brownfield",
                                      "landfill", "port")),
            ("lande", "natural", ("heath", "scrub", "shrubbery")), ("zone_humide", "natural", ("wetland",)),
            ("foret", "landuse", ("forest",)), ("foret", "natural", ("wood",)),
            ("sable", "natural", ("beach", "sand")), ("eau", "natural", ("water",)))
LOINTAINS = tuple(dict.fromkeys(c for c, _, _ in LOINTAIN))
# Pas de falaise : natural=cliff d'OSM, mesuré en bande de 20 m côté bas sur la BD ORTHO (18/11/2026), donne la paroi
# à l'ombre (bleu sombre, 55,69,88 au médian sur la côte du Caux) ou des versants boisés : une photo verticale ne
# mesure pas une paroi ; elle prend la classe de ce qui est dessous (§ 7.9.5 : pente, triplanaire, à venir).
# Extraits Geofabrik du 02/11/2026 (sources/telechargements/osm_geofabrik/source.toml, ODbL 1.0) : Pays de Caux et
# Eure, Calvados.
OSM_LOINTAIN = ("telechargements/osm_geofabrik/haute-normandie-261102.osm.pbf",
                "telechargements/osm_geofabrik/basse-normandie-261102.osm.pbf")
REDUIT = 4   # ESTIME : BD ORTHO lue au quart (4 m par pixel, décodage JPEG réduit) pour la mesure du sol lointain
NOMS = CLASSES + HORS_IMAGE + LOINTAINS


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
    from outils.monde_3d import generer   # ici et non en tête : generer importe ce module
    rayon = generer.rayons(maitre)
    formes["pieu"] = [o["geometry"].buffer(rayon[o["id_monde"]]) for o in maitre["MORFAC_P"] if not generer.coffre(o)]
    return formes


def materiaux(maitre: dict) -> dict[str, str]:
    """{id_monde: matériau du flanc} des ouvrages : « parement_<classe du dessus> », ou « pieu »."""
    return ({o["id_monde"]: "parement_quai" for couche in ("LNDARE_A", "SLCONS_L") for o in maitre[couche]}
            | {o["id_monde"]: "parement_" + classe_ouvrage(o) for o in maitre["SLCONS_A"]}
            | {o["id_monde"]: "pieu" for o in maitre["MORFAC_P"]})   # le coffre (flottant) n'a pas de flanc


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


def lointain(boite, ortho, seuil: float, exclus) -> tuple:
    """Sol lointain sur la boîte (x_min, y_min, x_max, y_max) : ({classe de LOINTAINS: [surfaces en Lambert Manche]},
    palette {classe: {couleur sRGB sur 255, pixels_mesures}}). Couleur d'une classe : médiane par canal des pixels de
    la BD ORTHO (dossier `ortho`, dalles du source.toml, lues au 1/REDUIT) où elle est visible, classes tracées dans
    l'ordre de LOINTAINS, sur la terre (RGE ALTI du même dossier, même dalle, à `seuil` m IGN69 au moins), hors des
    polygones `exclus` (contours des maîtres habillés) ; toits compris : de loin, une ville est ses toits. « terre » :
    la terre sans classe. La BD ORTHO ne sert qu'à cette mesure. OSM lu sur la boîte et sur l'emprise des dalles : la
    palette ne dépend que des dalles du source.toml, jamais des tuiles du monde."""
    lat, lon = geo.monde_vers_geo(np.array(boite, float)[[0, 0, 2, 2]], np.array(boite, float)[[1, 3, 1, 3]])
    dalles = tomllib.loads((SOURCES / ortho / "source.toml").read_text(encoding="utf-8"))["fichiers"]
    emprise = np.array([d["boite"] for d in dalles if d["nom"].startswith("ortho/")])   # sud, ouest, nord, est
    bb = (min(lon.min(), emprise[:, 1].min()), min(lat.min(), emprise[:, 0].min()),
          max(lon.max(), emprise[:, 3].max()), max(lat.max(), emprise[:, 2].max()))
    vers_monde = lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0]))
    vers_geo = lambda p: np.column_stack(geo.monde_vers_geo(p[:, 0], p[:, 1])[::-1])
    formes = {c: [] for c in LOINTAINS}
    filtre = " OR ".join(f'"{champ}" IN ({", ".join(repr(v) for v in valeurs)})' for _, champ, valeurs in LOINTAIN)
    for chemin in OSM_LOINTAIN:
        meta, _, wkb, valeurs = pyogrio.raw.read(SOURCES / chemin, layer="multipolygons", bbox=bb,
                                                 columns=["landuse", "natural"], where=filtre)
        surfaces = shapely.make_valid(shapely.transform(shapely.from_wkb(wkb), vers_monde))
        for surface, e in zip(surfaces, (dict(zip(meta["fields"], v)) for v in zip(*valeurs))):
            classe = next((c for c, champ, v in LOINTAIN if e[champ] in v), None)
            if classe:   # la première de LOINTAIN qui convient
                formes[classe].append(surface)
    en_geo = {c: shapely.transform(np.array(g, object), vers_geo) for c, g in formes.items()}
    arbres = {c: shapely.STRtree(g) for c, g in en_geo.items()}
    exclus = shapely.transform(np.array(exclus, object), vers_geo)
    histo = np.zeros((len(LOINTAINS) + 1, 3, 256), np.int64)   # rang 0 : sans classe
    mnt = {d["nom"][4:-4]: d for d in dalles if d["nom"].startswith("mnt/")}
    for d in (d for d in dalles if d["nom"].startswith("ortho/")):
        (sud, ouest, nord, est), a = d["boite"], mnt[d["nom"][6:-4]]
        assert a["boite"] == d["boite"], d["nom"]
        h, w = d["hauteur"] // REDUIT, d["largeur"] // REDUIT
        with warnings.catch_warnings():   # dalles sans géoréférence : leur boîte est dans source.toml
            warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
            with rasterio.open(SOURCES / ortho / d["nom"]) as f:
                img = f.read(out_shape=(3, h, w))
        alt = np.fromfile(SOURCES / ortho / a["nom"], "<f4").reshape(a["hauteur"], a["largeur"])
        alt = alt[np.ix_(np.arange(h) * a["hauteur"] // h, np.arange(w) * a["largeur"] // w)]   # plus proche
        passage, cadre = rasterio.transform.from_bounds(ouest, sud, est, nord, w, h), shapely.box(ouest, sud, est, nord)
        rangs = np.zeros((h, w), "uint8")
        for k, c in enumerate(LOINTAINS, 1):
            ici = en_geo[c][arbres[c].query(cadre)]
            if len(ici):
                rasterio.features.rasterize(((g, k) for g in ici), out=rangs, transform=passage)
        garde = (alt >= seuil) & img.any(0)
        if len(exclus):
            garde &= rasterio.features.rasterize(((g, 1) for g in exclus), out_shape=(h, w), transform=passage) == 0
        for k in range(len(LOINTAINS) + 1):
            pixels = img[:, garde & (rangs == k)]
            for canal in range(3):
                histo[k, canal] += np.bincount(pixels[canal], minlength=256)
    palette = {}
    for k, nom in enumerate(("terre", *LOINTAINS)):
        n = int(histo[k, 0].sum())
        if n:   # médiane par canal (la plus basse des deux du milieu)
            palette[nom] = {"couleur": [int(np.searchsorted(np.cumsum(histo[k, c]), (n + 1) // 2)) for c in range(3)],
                            "pixels_mesures": n}
    return formes, palette
