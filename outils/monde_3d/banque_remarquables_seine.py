# ETDEL © 2026 — banque 3D, remarquables des bords de Seine (lot A) modélisés de zéro par script, à valider sur planche
"""Silhouettes que voit un marin sur la Seine à l'ouest de 0°30′ E (décision d'ETDEL du 19/11/2026, lot Seine A ;
tableau monde_notables_seine, priorités 1, 3, 4, 5, 7, 9 et 13), hors de la banque tant qu'ETDEL ne les a pas validés
sur planche :

    python -m outils.monde_3d.banque_remarquables_seine [noms]

écrit tous les modèles (MODELES) dans build/banque_neufs_seine/ et ne fait les planches que des modèles nommés (tous
sans nom), dans _SIMU/captures/monde_modeles_seine/.
- raffinerie_normandie : TotalEnergies, raffinerie de Normandie et plateforme pétrochimique de Gonfreville ;
- totalenergies_oudalle, sibanye_sandouville, biosynergy_gonfreville : silhouettes de sites industriels ;
- renault_sandouville : halls de l'usine ;
- honfleur_quai_sainte_catherine : front des maisons du quai, en ensemble de façades ; hotel_de_ville_honfleur ;
- lot B (19/11/2026) : raffinerie densifiée (cuves et unités vues de l'eau, sous la borne de triangles) ; à Honfleur,
  saint_etienne_honfleur, lieutenance_honfleur, chapelle_augustines_honfleur, ancien_phare_avant_port_honfleur.

Même méthode que outils/monde_3d/banque_remarquables_neufs.py (MuMa, ENSM, ligne d'horizon du Havre), dont les fonctions
de géométrie sont importées sans changement ; construire, produire, controler et main en sont copiés et adaptés ici
(sources, relief, éléments d'un site, sorties à part). Sources (aucun téléchargement) :
- emprises et natures : IGN BD TOPO (bâtiment, réservoir, construction ponctuelle), extrait ign_decor_baie_de_seine ;
- contours des sites : OpenStreetMap, extrait Geofabrik de Haute-Normandie (landuse=industrial, ODbL) ;
- hauteurs : MNS de l'IGN au pas de 2 m (ign_decor_baie_de_seine, comme les groupes Perret de la banque) : le LiDAR HD au
  pas de 1 m sur le disque ne couvre aucun de ces lieux (seine_estuaire s'arrête à 49,4218° N, port_2000 et le_havre à
  0,196° E) ; sol : RGE ALTI au pas de 2 m (même extrait) ; hauteur de la BD TOPO là où le MNS ne voit pas l'objet
  (torchère en treillis) ;
- couleurs des toits : BD ORTHO (même extrait), médiane ; façades dessinées (ESTIME, aspect regardé).
Un site industriel est réduit à sa silhouette : les objets élancés (colonnes, cheminées, torchères), les grandes cuves et
les bâtiments hauts, choisis par les seuils de SITES (ESTIME), chacun posé sur son sol.
"""

import functools
import hashlib
import io
import json
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import shapely
from PIL import Image, ImageDraw

from outils.chemins import BUILD, CONFIG, SOURCES
from outils.monde_3d import banque_remarquables_neufs as neufs
from outils.monde_3d import bati, generer
from outils.monde_3d.banque_balisage import lire_glb
from outils.monde_3d.banque_remarquables import video
from outils.monde_s57 import squelette
from pytheas.commun import geo

SORTIE = BUILD / "banque_neufs_seine"
PLANCHES = neufs.PLANCHES.parent / "monde_modeles_seine"
TELE = SOURCES / "telechargements"
# IGN, extrait du 03/11/2026 (ign_decor_baie_de_seine, Licence Ouverte 2.0) : BD TOPO, MNS et RGE ALTI au pas de 2 m,
# BD ORTHO à 1 m, en dalles de 2 km (source.toml, boîtes).
DECOR = TELE / "ign_decor_baie_de_seine"
# OpenStreetMap, extrait Geofabrik du 02/11/2026 (osm_geofabrik/source.toml, ODbL 1.0) : contours des sites industriels.
PBF = TELE / "osm_geofabrik" / "haute-normandie-261102.osm.pbf"
PAS = 1.0        # m : lecture du MNS, du MNT et de la BD ORTHO (rééchantillonnés, bilinéaire) ; le MNS est à 2 m
MARGE = neufs.MARGE   # m : retrait dans une emprise pour une mesure, comme les modèles du Havre
# Niveaux de la zone seine_estuaire, ceux du site RAM « Le Havre » (fiche, [niveaux] ; décision d'ETDEL du 15/11/2026)
NIVEAUX = tomllib.loads((CONFIG / "zones" / "seine_estuaire.toml").read_text(encoding="utf-8"))["niveaux"]
NM_IGN69, PM95 = NIVEAUX["nm_ign69"], NIVEAUX["pm95"]   # cote NM = altitude IGN69 − nm_ign69
JUPE_M = neufs.JUPE_M
GENERATEUR = "ETDEL, outils/monde_3d/banque_remarquables_seine.py"
# Bornes. ESTIME : un site industriel de plusieurs hectares demande plus de pièces qu'un bâtiment (§ 7.9.3 : « des
# polygones en plus sont admis, dans le raisonnable, là où la silhouette le demande ») ; 4 000 triangles, deux fois la
# borne des modèles du Havre. Octets et images : mêmes bornes.
TRIANGLES_MAX, OCTETS_MAX, PIXELS_MAX = 4000, neufs.OCTETS_MAX, neufs.PIXELS_MAX
# Raffinerie de Normandie : borne relevée à 8 000 triangles (décision du 19/11/2026, lot B : 7 136 triangles pour toutes
# les cuves et unités vues de l'eau, face aux 597 000 du bâti du monde) ; octets à proportion, 600 000. ESTIME.
BORNES = {"raffinerie_normandie": (8000, 600_000)}
# Tolérances. Emprise (Hausdorff) et hauteurs comme au Havre. Sommet à 1 m de sa référence (fonction reference ; au
# Havre 0,5 m sur le LiDAR HD à 1 m) : ESTIME, le MNS à 2 m arrondit faîtages et têtes d'objets d'environ une demi-maille.
# Objet élancé : son haut au MNS est un maximum sur un disque (le pas de 2 m rogne les objets fins) ; les points de la
# BD TOPO sont, en médiane, à une maille au plus (2 m) du maximum local du MNS (chacun dans le disque de RECHERCHE).
HAUSDORFF_MAX, HAUTEUR_MAX, POSITION_MAX = neufs.HAUSDORFF_MAX, neufs.HAUTEUR_MAX, 2.0
SOMMET_MAX = 1.0


# ---------------------------------------------------------------------------------------------------------------------
# Lecture des sources.
def vers_monde(g):
    return shapely.transform(g, lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])))


def boite_geo(geometrie, marge: float = 0.0) -> tuple:
    """(sud, ouest, nord, est) en WGS84 de la boîte d'une géométrie en Lambert Manche, élargie de `marge` m."""
    x0, y0, x1, y1 = np.array(shapely.bounds(geometrie)) + (-marge, -marge, marge, marge)
    lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
    return lat.min(), lon.min(), lat.max(), lon.max()


@functools.cache
def dalles() -> tuple:
    return tuple(tomllib.loads((DECOR / "source.toml").read_text(encoding="utf-8"))["fichiers"])


def lire(couche: str, zone) -> list:
    """Objets d'une couche de la BD TOPO qui touchent `zone` (Lambert Manche) : [(cleabs, propriétés, géométrie en
    Lambert Manche)], une fois chacun (un objet à cheval sur deux dalles y est deux fois), triés par cleabs."""
    sud, ouest, nord, est = boite_geo(zone, 10.0)
    lus = {}
    for d in dalles():
        s, o, n, e = d["boite"]
        if not d["nom"].startswith(f"bdtopo/{couche}/") or n < sud or s > nord or e < ouest or o > est:
            continue
        for objet in json.loads((DECOR / d["nom"]).read_text(encoding="utf-8"))["features"]:
            c = objet["properties"]["cleabs"]
            if c not in lus:
                g = vers_monde(shapely.geometry.shape(objet["geometry"]))
                if shapely.intersects(g, zone):
                    lus[c] = (c, objet["properties"], shapely.force_2d(g))
    return [lus[c] for c in sorted(lus)]


@functools.cache
def sites_osm(sud: float, ouest: float, nord: float, est: float) -> dict:
    """{identifiant OSM : surface en Lambert Manche} des multipolygones de l'extrait dans la boîte (WGS84)."""
    meta, _, wkb, valeurs = pyogrio.raw.read(PBF, layer="multipolygons", bbox=(ouest, sud, est, nord))
    champs = list(meta["fields"])
    sortie = {}
    for g, ligne in zip(shapely.from_wkb(wkb), zip(*valeurs)):
        e = dict(zip(champs, ligne))
        sortie[int(e["osm_way_id"] or e["osm_id"])] = vers_monde(g)
    return sortie


def relief(zone, marge: float = 30.0) -> dict:
    """MNS, MNT (m NM) et BD ORTHO sur la boîte de `zone` : {genre : (image, x0, y1)}, x0 et y1 coin Nord-Ouest."""
    x0, y0, x1, y1 = np.array(shapely.bounds(zone)) + (-marge, -marge, marge, marge)
    boite = (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1))
    sortie = {}
    for genre in ("mns", "mnt", "ortho"):
        image, t = squelette.mosaique(DECOR, genre, boite, PAS)
        sortie[genre] = (image if genre == "ortho" else image - NM_IGN69, t.c, t.f)
    return sortie


def fenetre(lieu: dict, genre: str, surface, retrait: float = 0.0) -> tuple:
    """Mailles de `lieu[genre]` à plus de `retrait` m en dedans de `surface` : (valeurs, x, y) ; pour l'orthophoto,
    valeurs en (n, 3)."""
    image, x0, y1 = lieu[genre]
    s = shapely.buffer(surface, -retrait) if retrait else surface
    if s.is_empty:
        return np.zeros((0, 3) if genre == "ortho" else 0), np.zeros(0), np.zeros(0)
    bx0, by0, bx1, by1 = shapely.bounds(s)
    lignes, colonnes = image.shape[-2:]
    c0, c1 = max(int((bx0 - x0) / PAS), 0), min(int(np.ceil((bx1 - x0) / PAS)) + 1, colonnes)
    l0, l1 = max(int((y1 - by1) / PAS), 0), min(int(np.ceil((y1 - by0) / PAS)) + 1, lignes)
    x, y = np.meshgrid(x0 + PAS * (np.arange(c0, c1) + 0.5), y1 - PAS * (np.arange(l0, l1) + 0.5))
    bloc = image[..., l0:l1, c0:c1]
    garde = shapely.contains_xy(s, x, y) & (np.ones(x.shape, bool) if genre == "ortho" else np.isfinite(bloc))
    valeurs = bloc[:, garde].T if genre == "ortho" else bloc[garde]
    return valeurs, x[garde], y[garde]


def polygone(centre, rayon: float, cotes: int, angle: float = 0.0):
    """Polygone régulier de `cotes` côtés inscrit dans le cercle de `rayon`, un sommet à `angle` (degrés, depuis l'Est)."""
    a = np.radians(angle + np.arange(cotes) * 360.0 / cotes)
    return shapely.Polygon(np.column_stack([centre[0] + rayon * np.cos(a), centre[1] + rayon * np.sin(a)]))




def cellules(lieu: dict, surface) -> tuple:
    """Mailles de MNS et de MNT (m NM) toutes deux connues dans `surface` : (mns, mnt, x, y)."""
    image, x0, y1 = lieu["mns"]
    sol = lieu["mnt"][0]
    bx0, by0, bx1, by1 = shapely.bounds(surface)
    lignes, colonnes = image.shape
    c0, c1 = max(int((bx0 - x0) / PAS), 0), min(int(np.ceil((bx1 - x0) / PAS)) + 1, colonnes)
    l0, l1 = max(int((y1 - by1) / PAS), 0), min(int(np.ceil((y1 - by0) / PAS)) + 1, lignes)
    x, y = np.meshgrid(x0 + PAS * (np.arange(c0, c1) + 0.5), y1 - PAS * (np.arange(l0, l1) + 0.5))
    a, b = image[l0:l1, c0:c1], sol[l0:l1, c0:c1]
    garde = shapely.contains_xy(surface, x, y) & np.isfinite(a) & np.isfinite(b)
    return a[garde], b[garde], x[garde], y[garde]


# ---------------------------------------------------------------------------------------------------------------------
# Façades dessinées des modèles de ce fichier (couleurs en sRGB sur 255), versées dans neufs.FACADES (lu par neufs.pans
# et neufs.ajouter_collision), noms préfixés. ESTIME : aspect regardé dans Google Earth le 19/11/2026 (regardé seulement,
# vues de comparaison dans captures\monde_modeles_seine\google_earth\), rien de décalqué ni de mesuré.
# - Quai Sainte-Catherine : maisons hautes et étroites (cinq à sept niveaux), façades d'ardoise grise, d'enduit crème,
#   ocre ou rose, à pans de bois ; un étage de 3 m par rang, deux baies par travée de 5 m.
# - Hôtel de ville de Honfleur : pierre claire, deux niveaux de hautes fenêtres, combles d'ardoise.
# - Torchère en treillis : fût d'acier ajouré, croix de Saint-André tous les 6 m.
FACADES_SEINE = {
    "honfleur_ardoise": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 6.0, "motif": {
        "fond": (78, 84, 92), "rangs": 2, "baies": 2, "baie": (0.34, 0.5, 0.25), "vitre": (44, 48, 54)}},
    "honfleur_enduit": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 6.0, "motif": {
        "fond": (222, 212, 188), "rangs": 2, "baies": 2, "baie": (0.34, 0.5, 0.25), "vitre": (52, 56, 62)}},
    "honfleur_ocre": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 6.0, "motif": {
        "fond": (200, 156, 104), "rangs": 2, "baies": 2, "baie": (0.34, 0.5, 0.25), "vitre": (52, 56, 62)}},
    "honfleur_rose": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 6.0, "motif": {
        "fond": (186, 126, 112), "rangs": 2, "baies": 2, "baie": (0.34, 0.5, 0.25), "vitre": (52, 56, 62)}},
    "honfleur_colombage": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 6.0, "motif": {
        "fond": (216, 202, 174), "rangs": 2, "baies": 2, "baie": (0.3, 0.45, 0.28), "vitre": (52, 56, 62),
        "montants": (6, (96, 66, 48)), "bandes": [(0.0, 0.06, (96, 66, 48)), (0.86, 0.92, (96, 66, 48))]}},
    "honfleur_mairie": {"pixels": (128, 128), "travee_m": 12.0, "etage_m": None, "motif": {   # deux niveaux à l'égout
        "fond": (226, 220, 204), "rangs": 2, "baies": 4, "baie": (0.4, 0.58, 0.22), "vitre": (60, 64, 70),
        "bandes": [(0.0, 0.04, (200, 194, 178))]}},
    "seine_treillis": {"pixels": (64, 128), "travee_m": None, "etage_m": 12.0, "ajoure": True},
}
neufs.FACADES.update(FACADES_SEINE)
FACADES = neufs.FACADES
TREILLIS_ACIER = (112, 114, 116)   # ESTIME : acier gris, la teinte réelle n'est pas vue (Google Earth ne montre pas la
                                   # torchère de 140 m)


def dessiner(nom: str) -> bytes:
    """Image PNG d'une façade : treillis ajouré dessiné ici (seine_treillis, ou toute façade qui donne sa teinte
    « acier », comme le pylône de banque_amers_seine_aval), sinon neufs.dessiner (motifs)."""
    if nom != "seine_treillis" and "acier" not in FACADES[nom]:
        return neufs.dessiner(nom)
    w, h = FACADES[nom]["pixels"]
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    trait = ImageDraw.Draw(image)
    acier = (*FACADES[nom].get("acier", TREILLIS_ACIER), 255)
    for x in (0, w - 4):   # montants d'angle
        trait.rectangle((x, 0, x + 3, h - 1), fill=acier)
    for k in range(2):   # deux panneaux par image : traverse et croix de Saint-André
        y0, y1 = k * h // 2, (k + 1) * h // 2 - 1
        trait.rectangle((0, y0, w - 1, y0 + 2), fill=acier)
        trait.line((0, y0, w - 1, y1), fill=acier, width=3)
        trait.line((w - 1, y0, 0, y1), fill=acier, width=3)
    octets = io.BytesIO()
    image.save(octets, "PNG", optimize=True)
    return octets.getvalue()


# ---------------------------------------------------------------------------------------------------------------------
# Sites industriels : silhouette. Dans le contour OSM du site :
# - réservoir de la BD TOPO de `cuve_m2` m² au moins : cuve, cylindre de même aire, haut = 90e centile du MNS sur la cuve
#   (robe ou toit fixe ; un toit flottant, plus bas, ne se voit pas de l'eau), gardée si elle monte à `cuve_h` m au moins
#   (une cuve que le MNS ne voit pas est démontée : réel constaté) ;
# - bâtiment de la BD TOPO de `bati_m2` m² au moins dont le 90e centile du MNS monte à `bati_h` m au moins au-dessus du
#   sol : unité ou hall, prisme de son emprise (simplifiée à 0,5 m), toit = médiane du MNS ;
# - construction ponctuelle « Torchère », « Cheminée » ou « Autre construction élevée » (les antennes sont omises par la
#   charte, § 7.9.3) : colonne pleine là où le MNS la voit (son maximum sur un disque de RECHERCHE m monte à VU_MNS m au
#   moins au-dessus du sol), haut = le plus haut du MNS et de la hauteur de la BD TOPO ; sinon, si la BD TOPO lui donne
#   une hauteur, torchère en treillis (le MNS ne voit pas un treillis) ; sinon rien (aucune hauteur sourcée) ; gardée si
#   elle monte à `elance_h` m au moins ;
# - avec `masse_h`, les masses que le MNS voit à `masse_h` m au moins au-dessus du sol hors de tout objet retenu (structures
#   d'unités, constructions plus récentes que la BD TOPO : réel constaté) : colonne sous MASSE_COLONNE m², sinon unité
#   au contour des mailles (simplifié à 1 m) ; les pylônes électriques de la BD TOPO (lignes qui traversent) écartés.
# Seuils ESTIME, par site (MODELES) : ce qui dépasse de la masse des installations vu de l'eau, dans la borne de triangles.
RECHERCHE = 5.0   # m : rayon où chercher le haut d'un objet ponctuel au MNS (deux mailles et demie)
VU_MNS = 8.0      # m : au-dessus du sol, le MNS voit l'objet. ESTIME : sous ce seuil, la maille de 2 m l'a perdu
MEME = 4.0        # m : deux objets ponctuels plus proches sont le même pour le MNS (deux mailles), le plus haut gardé
RAYON = (1.0, 4.0)   # m : bornes du rayon d'une colonne, mesuré au MNS (aire des mailles au-dessus de mi-hauteur)
TREILLIS = (0.06, 1.5)   # torchère en treillis : demi-côté au pied (fraction de la hauteur) et en tête (m). ESTIME, sans
                         # mesure (le MNS ne la voit pas) : proportion d'un fût de torchère autoportant
MASSE_M2, MASSE_COLONNE = 1.0, 80.0   # m² : plus petite masse du MNS retenue (une maille lue) ; sous la seconde, une colonne
ECART_PYLONE = 10.0   # m : autour d'un pylône électrique ou d'une antenne de la BD TOPO, le MNS voit l'objet écarté
DEPASSE = 2.0     # m : un objet ponctuel dans une cuve ou une unité retenue n'est gardé que s'il la dépasse d'autant
                  # (une maille du MNS) ; sinon le volume qui le contient le porte déjà
BOITE_NORD = (49.46, 0.19, 49.50, 0.32)   # sud, ouest, nord, est : lecture des contours OSM de la rive Nord


def ecartes(zone):
    """Surface écartée d'un site : autour des pylônes électriques (lignes qui le traversent) et des antennes de la BD
    TOPO, omis par la charte (§ 7.9.3)."""
    return shapely.union_all([g.buffer(ECART_PYLONE) for _, _, g in lire("pylone", zone)]
                             + [g.buffer(ECART_PYLONE) for _, p, g in lire("construction_ponctuelle", zone)
                                if p["nature"] == "Antenne"])


def industrie(zone, seuils: dict) -> tuple[list, dict]:
    """Objets d'un site retenus pour sa silhouette, triés, et le relief lu autour."""
    lieu = relief(zone)
    objets = []
    for c, p, g in lire("reservoir", zone):
        if not shapely.within(g.centroid, zone) or g.area < seuils["cuve_m2"]:
            continue
        sol = float(np.nanmedian(fenetre(lieu, "mnt", g.buffer(3.0))[0]))
        haut = float(np.nanpercentile(fenetre(lieu, "mns", g, MARGE)[0], 90))
        if haut - sol >= seuils["cuve_h"]:
            objets.append({"genre": "cuve", "cleabs": c, "nature": p["nature"], "bdtopo": g, "sol": sol, "haut": haut,
                           "h_bdtopo": p.get("hauteur")})
    for c, p, g in lire("batiment", zone):
        if not shapely.within(g.centroid, zone) or g.area < seuils["bati_m2"]:
            continue
        mns = fenetre(lieu, "mns", g, MARGE)[0]
        sol = float(np.nanmedian(fenetre(lieu, "mnt", g.buffer(3.0))[0]))
        if len(mns) >= 4 and np.nanpercentile(mns, 90) - sol >= seuils["bati_h"]:
            objets.append({"genre": "unite", "cleabs": c, "nature": p["usage_1"], "bdtopo": g, "sol": sol,
                           "haut": float(np.nanmedian(mns)), "h_bdtopo": p.get("hauteur")})
    pris = shapely.union_all([o["bdtopo"].buffer(1.0) for o in objets]) if objets else shapely.Polygon()
    ponctuels = []
    for c, p, g in lire("construction_ponctuelle", zone):
        if p["nature"] not in ("Torchère", "Cheminée", "Autre construction élevée") or not shapely.within(g, zone):
            continue
        sol = float(np.nanmedian(fenetre(lieu, "mnt", g.buffer(10.0))[0]))
        z, x, y = fenetre(lieu, "mns", g.buffer(RECHERCHE))
        k = int(np.nanargmax(z))
        h_bd = float(p.get("hauteur") or 0.0)
        if z[k] - sol >= VU_MNS:
            demi = z >= sol + (z[k] - sol) / 2
            rayon = float(np.clip(np.sqrt(demi.sum() * PAS ** 2 / np.pi), *RAYON))
            genre, haut = "colonne", max(float(z[k]), sol + h_bd)
        elif h_bd > 0:
            genre, haut, rayon = "treillis", sol + h_bd, TREILLIS[0] * h_bd
        else:
            continue
        hote = max([o["haut"] for o in objets if shapely.within(g, o["bdtopo"].buffer(1.0))], default=-1e9)
        if haut - sol >= seuils["elance_h"] and haut > hote + DEPASSE:   # sinon porté par la cuve ou l'unité
            ponctuels.append({"genre": genre, "cleabs": c, "nature": p["nature"], "point": g, "sol": sol,
                              "haut": haut, "rayon": rayon, "h_bdtopo": h_bd or None, "mns_max": float(z[k]),
                              "mns_max_xy": (float(x[k]), float(y[k]))})
    gardes = []
    for o in sorted(ponctuels, key=lambda o: (-o["haut"], o["cleabs"])):   # le plus haut d'abord
        if all(shapely.distance(o["point"], q["point"]) >= MEME for q in gardes):
            gardes.append(o)
    masses = []
    if seuils.get("masse_h"):
        # pointes : aussi dans les cuves et unités retenues (une colonne qui les dépasse, absente des points de la BD TOPO)
        dense = bool(seuils.get("unite_h"))   # lot B (raffinerie) : pointes cherchées aussi dans les objets retenus
        couvert = shapely.union_all([*(o["point"].buffer(RECHERCHE + 1.0) for o in gardes), ecartes(zone)]
                                    + ([] if dense else [pris]))
        mns, mnt, x, y = cellules(lieu, shapely.difference(zone, couvert))
        haut = mns - mnt >= seuils["masse_h"]
        carres = shapely.box(x[haut] - PAS / 2, y[haut] - PAS / 2, x[haut] + PAS / 2, y[haut] + PAS / 2)
        parts = [p for p in shapely.get_parts(shapely.union_all(carres)) if p.area >= MASSE_M2]
        for part in sorted(parts, key=lambda p: (round(p.centroid.x, 1), round(p.centroid.y, 1))):
            z, sol, xs, ys = cellules(lieu, part.buffer(-0.01))
            sol = float(np.median(sol))
            nom = f"masse_{round(part.centroid.x)}_{round(part.centroid.y)}"
            if part.area >= MASSE_COLONNE and not dense:
                # toit : 90e centile du MNS sur le contour simplifié (structure ajourée), comme son contrôle
                contour = shapely.simplify(part, 1.0)
                masses.append({"genre": "unite", "cleabs": None, "nom": nom, "nature": "masse du MNS",
                               "masse": contour, "sol": sol,
                               "haut": float(np.percentile(fenetre(lieu, "mns", contour)[0], 90)), "h_bdtopo": None})
            else:
                i = int(np.argmax(z))
                demi = z >= sol + (z[i] - sol) / 2
                masses.append({"genre": "colonne", "cleabs": None, "nom": nom, "nature": "masse du MNS",
                               "point": shapely.Point(xs[i], ys[i]), "sol": sol, "haut": float(z[i]),
                               "rayon": float(np.clip(np.sqrt(demi.sum() * PAS ** 2 / np.pi), *RAYON)),
                               "h_bdtopo": None, "mns_max": float(z[i]), "mns_max_xy": (float(xs[i]), float(ys[i]))})
        if seuils.get("unite_h"):   # unités denses : masses du MNS à unite_h m au moins, hors objets de la BD TOPO
            couvert = shapely.union_all([pris, *(o["point"].buffer(RECHERCHE + 1.0) for o in gardes), ecartes(zone)])
            mns, mnt, x, y = cellules(lieu, shapely.difference(zone, couvert))
            haut = mns - mnt >= seuils["unite_h"]
            carres = shapely.box(x[haut] - PAS / 2, y[haut] - PAS / 2, x[haut] + PAS / 2, y[haut] + PAS / 2)
            # une unité de procédé est un amas de structures : mailles réunies à UNITE_JOINT m (fermeture), hors du couvert
            amas = shapely.difference(shapely.buffer(shapely.buffer(shapely.union_all(carres), UNITE_JOINT), -UNITE_JOINT),
                                      couvert)
            for part in sorted(shapely.get_parts(amas), key=lambda p: (round(p.centroid.x, 1), round(p.centroid.y, 1))):
                if part.area < seuils["unite_m2"]:
                    continue
                rect = shapely.oriented_envelope(part)
                contour = rect if part.area >= UNITE_PLEIN * rect.area else max(
                    shapely.get_parts(shapely.make_valid(shapely.simplify(part, UNITE_SIMPLE))), key=lambda p: p.area)
                z, sol, _, _ = cellules(lieu, part.buffer(-0.01))
                masses.append({"genre": "unite", "cleabs": None, "nature": "masse du MNS", "masse": contour,
                               "nom": f"unite_{round(part.centroid.x)}_{round(part.centroid.y)}",
                               "sol": float(np.median(sol)), "h_bdtopo": None,
                               "haut": float(np.percentile(fenetre(lieu, "mns", contour)[0], 90))})
        points = [o["point"] for o in gardes]   # colonnes du MNS : une par pointe, comme les objets ponctuels (MEME)
        for o in sorted([o for o in masses if o["genre"] == "colonne"], key=lambda o: (-o["haut"], o["nom"])):
            hote = max([q["haut"] for q in masses if q["genre"] == "unite" and shapely.within(o["point"], q["masse"])]
                       + [q["haut"] for q in objets if shapely.within(o["point"], q["bdtopo"].buffer(1.0))], default=-1e9)
            if all(shapely.distance(o["point"], p) >= MEME for p in points) and o["haut"] > hote + DEPASSE:
                points.append(o["point"])
            else:
                masses.remove(o)
    return (sorted(objets, key=lambda o: o["cleabs"]) + sorted(gardes, key=lambda o: o["cleabs"]) + masses), lieu


def cotes_cuve(r: float, ecart: float = 1.0) -> tuple[int, float]:
    """Nombre de côtés et rayon des sommets d'un polygone régulier de même aire qu'un cercle de rayon r, qui s'en écarte
    de `ecart` m au plus (sommets dehors, milieux des côtés dedans ; contrôle d'emprise à 2 m) ; six côtés au moins avec
    un écart de 1,5 m (lot B), huit sinon."""
    for n in (6, 8, 10, 12, 16, 20, 24):
        if n == 6 and ecart < 1.5:
            continue
        rs = r * np.sqrt(2.0 * np.pi / (n * np.sin(2.0 * np.pi / n)))
        if max(rs - r, r - rs * np.cos(np.pi / n)) <= ecart:
            return n, float(rs)
    return 24, float(r * np.sqrt(2.0 * np.pi / (24 * np.sin(2.0 * np.pi / 24))))


def tronc(centre, demi_bas: float, demi_haut: float, bas: float, haut: float, materiau: str) -> dict:
    """Fût à quatre pans (torchère en treillis), côtés alignés sur la grille : {matériau : maillage}, cotes m NM ; une
    image par pan en largeur, un motif tous les `etage_m` (FACADES) en hauteur."""
    pas = FACADES[materiau]["etage_m"]
    coins = np.array([(1, -1), (1, 1), (-1, 1), (-1, -1)], float)   # sens trigonométrique vu de dessus
    pos, nor = [], []
    for k in range(4):
        a, b = coins[k], coins[(k + 1) % 4]
        quad = np.array([[*(centre + a * demi_bas), bas], [*(centre + b * demi_bas), bas],
                         [*(centre + b * demi_haut), haut], [*(centre + a * demi_haut), haut]])
        n = np.cross(quad[1] - quad[0], quad[3] - quad[0])
        pos.append(quad)
        nor.append(np.repeat([n / np.linalg.norm(n)], 4, axis=0))
    v = -(haut - bas) / pas
    uv = np.tile([(0.0, 0.0), (1.0, 0.0), (1.0, v), (0.0, v)], (4, 1)).astype(float)
    tris = (4 * np.arange(4)[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3)
    return {materiau: (np.concatenate(pos), np.concatenate(nor), uv, tris)}


def reference(lieu: dict, o: dict) -> float:
    """Haut d'un objet selon les sources, pour le contrôle du sommet : 95e centile du MNS sur une emprise (les édicules
    et appareils de toit, omis, en sont écartés), maximum du MNS autour d'un objet élancé, hauteur de la BD TOPO d'une
    torchère en treillis."""
    if o["genre"] == "treillis":
        return o["haut"]
    if o["genre"] == "colonne":
        return o["mns_max"] if o["h_bdtopo"] is None else max(o["mns_max"], o["sol"] + o["h_bdtopo"])
    return float(np.nanpercentile(fenetre(lieu, "mns", o.get("masse") or o["bdtopo"])[0], 95))


def forme(o: dict, dense: bool = False):
    """Emprise d'un objet de site : polygone régulier de même aire pour une cuve (son emprise simplifiée si elle n'est
    pas ronde), emprise simplifiée d'une unité, hexagone d'une colonne, carré au pied d'un treillis. `dense` (lot B,
    raffinerie) : moins de pans (cuves à 1,5 m du cercle, rectangle orienté d'une unité s'il tient dans le contrôle)."""
    if o["genre"] == "cuve":
        n, rs = cotes_cuve(np.sqrt(o["bdtopo"].area / np.pi), 1.5 if dense else 1.0)
        e = polygone((o["bdtopo"].centroid.x, o["bdtopo"].centroid.y), rs, n)
        return e if shapely.hausdorff_distance(e, o["bdtopo"]) <= 1.5 else shapely.simplify(o["bdtopo"], 0.5)
    if o["genre"] == "unite":   # emprise de la BD TOPO simplifiée au plus près de 2 m (contrôle d'emprise), masse telle quelle
        if o.get("masse"):
            return o["masse"]
        if not dense:
            return max(shapely.get_parts(shapely.make_valid(shapely.simplify(o["bdtopo"], 0.5))), key=lambda p: p.area)
        for tolerance in (None, 1.5, 1.0, 0.5):   # son rectangle orienté d'abord, s'il tient dans le contrôle
            if tolerance is None:
                e = shapely.oriented_envelope(o["bdtopo"])
                if shapely.hausdorff_distance(e, o["bdtopo"], densify=0.1) <= HAUSDORFF_MAX - 0.25:
                    return e
                continue
            e = max(shapely.get_parts(shapely.make_valid(shapely.simplify(o["bdtopo"], tolerance))), key=lambda p: p.area)
            if shapely.hausdorff_distance(e, o["bdtopo"], densify=0.1) <= HAUSDORFF_MAX - 0.25:
                return e
        return e
    c = np.array([o["point"].x, o["point"].y])
    if o["genre"] == "colonne":
        return polygone(c, o["rayon"], 6, 30.0)   # six pans : la borne de triangles
    return shapely.box(*(c - o["rayon"]), *(c + o["rayon"]))


def triangles(o: dict) -> int:
    """Triangles d'un objet de site en mode dense : murs prolongés sous le sol (2 par pan), toit (pans − 2) ; un treillis,
    8."""
    pans = sum(len(shapely.get_coordinates(r)) - 1 for p in shapely.get_parts(o["emprise"])
               for r in (p.exterior, *p.interiors))
    return 8 if o["genre"] == "treillis" else 3 * pans - 2


# Vu de l'eau (lot B, 19/11/2026) : un objet est vu si, depuis l'un des VUE_YEUX points d'eau navigable les plus proches
# (BD TOPO, surface hydrographique « Estuaire », « Canal » ou « Retenue-bassin portuaire », comme le tableau
# monde_notables_seine ; points tous les VUE_PAS m sur la rive, à VUE_PORTEE m au plus du site), œil à OEIL m NM, le
# haut de l'objet moins VUE_FRANGE passe au-dessus du MNS (pas de 2 m) le long de la visée, hors de l'objet lui-même.
# Rotondité de la Terre négligée (moins d'1 m à 4 km). ESTIME : nombre et espacement des points, frange de 1 m.
NAVIGABLE = ("Estuaire", "Canal", "Retenue-bassin portuaire")
VUE_PORTEE, VUE_PAS, VUE_YEUX, OEIL, VUE_FRANGE = 5000.0, 200.0, 16, 20.0, 1.0
UNITE_SIMPLE = 4.0   # m : simplification du contour d'une masse d'unité du MNS (deux mailles du MNS)
UNITE_JOINT = 6.0    # m : deux structures d'une unité à moins de 12 m l'une de l'autre forment un même bloc. ESTIME,
                     # largeur d'une rue d'unité ; la borne de triangles
UNITE_PLEIN = 0.7    # une masse d'unité qui remplit 70 % de son rectangle orienté devient ce rectangle. ESTIME : borne de
                     # triangles, une unité vue de l'eau se lit comme un bloc


@functools.cache
def eaux() -> tuple:
    """Surfaces d'eau navigable de la BD TOPO (extrait ign_decor_baie_de_seine), en Lambert Manche."""
    lues = json.loads((DECOR / "bdtopo" / "surface_hydrographique.json").read_text(encoding="utf-8"))["features"]
    return tuple(vers_monde(shapely.force_2d(shapely.geometry.shape(f["geometry"]))) for f in
                 sorted(lues, key=lambda f: f["properties"]["cleabs"]) if f["properties"]["nature"] in NAVIGABLE)


def yeux(zone) -> np.ndarray:
    """Points de vue sur la rive de l'eau navigable, tous les VUE_PAS m, à VUE_PORTEE m au plus du site."""
    autour = zone.buffer(VUE_PORTEE)
    eau = shapely.union_all([g for g in eaux() if shapely.intersects(g, autour)])
    rives = shapely.intersection(eau.boundary, autour)
    points = [shapely.get_coordinates(shapely.line_interpolate_point(r, np.arange(0.0, r.length, VUE_PAS)))
              for r in shapely.get_parts(shapely.line_merge(rives)) if r.length > 0]
    return np.concatenate(points)


def retenir(zone, objets: list, budget: int, haut_garde: float) -> tuple[list, dict]:
    """Objets gardés : tous les élancés (au-dessus des seuils, sans test de vue) et les cuves et unités qui montent à
    `haut_garde` m sur le sol (elles portent les élancés qu'elles contiennent), puis les autres cuves et unités vues de l'eau,
    de la plus grande silhouette (hauteur sur le sol × racine de l'emprise) à la plus petite, tant que les triangles
    tiennent dans `budget`. Bilan du choix."""
    oeils = yeux(zone)
    x0, y0, x1, y1 = np.array(shapely.bounds(shapely.union_all([zone, shapely.multipoints(oeils)]))) + (-10, -10, 10, 10)
    mns, t = squelette.mosaique(DECOR, "mns", (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1)), 2.0)
    mns = np.nan_to_num(mns - NM_IGN69, nan=-1e9)

    def vu(o) -> bool:
        c = np.array(o["emprise"].centroid.coords[0])
        r = float(np.sqrt(o["emprise"].area / np.pi)) + 2.0
        d = np.hypot(*(oeils - c).T)
        cible = o["haut"] - VUE_FRANGE - OEIL
        for k in np.argsort(d, kind="stable")[:VUE_YEUX]:
            s = np.arange(10.0, d[k] - r, 2.0)
            if not len(s):
                return True
            p = oeils[k] + np.outer(s / d[k], c - oeils[k])
            i = np.clip(((t.f - p[:, 1]) / 2.0).astype(int), 0, mns.shape[0] - 1)
            j = np.clip(((p[:, 0] - t.c) / 2.0).astype(int), 0, mns.shape[1] - 1)
            if np.max((mns[i, j] - OEIL) / s) < cible / d[k]:
                return True
        return False
    elances = [o for o in objets if o["genre"] in ("colonne", "treillis")]
    total = sum(triangles(o) for o in elances)
    candidats = sorted([o for o in objets if o["genre"] in ("cuve", "unite")],
                       key=lambda o: (o["haut"] - o["sol"] < haut_garde,   # ceux qui portent un élancé d'abord
                                      -(o["haut"] - o["sol"]) * np.sqrt(o["emprise"].area) / triangles(o),
                                      o["cleabs"] or o["nom"]))
    gardes, caches, hors, tous_vus = [], 0, 0, 0
    for o in candidats:
        porte = o["haut"] - o["sol"] >= haut_garde   # porte un objet élancé qu'il contient : toujours gardé
        if not porte and not vu(o):
            caches += 1
            continue
        tous_vus += triangles(o)
        if porte or total + triangles(o) <= budget:
            gardes.append(o)
            total += triangles(o)
        else:
            hors += 1
    choix = {"candidats": len(candidats), "caches": caches, "hors_borne": hors, "gardes": len(gardes),
             "yeux": len(oeils), "triangles_prevus": total,
             "triangles_si_tous_les_vus": sum(triangles(o) for o in elances) + tous_vus}
    return [o for o in objets if any(o is q for q in elances + gardes)], choix


def site(titre: str, ids: tuple, seuils: dict, cap: float, murs: dict, aspect: str, **reste) -> dict:
    """Modèle d'un site industriel (dictionnaire de construire). `murs` : matériaux {cuve, unite, unite_toit, colonne,
    treillis}."""
    osm = sites_osm(*BOITE_NORD)
    zone = shapely.union_all([osm[i] for i in ids])
    objets, lieu = industrie(zone, seuils)
    dense = bool(seuils.get("unite_h"))
    for o in objets:
        o["emprise"] = forme(o, dense)
    choix = None
    if seuils.get("budget"):
        objets, choix = retenir(zone, objets, seuils["budget"], seuils["elance_h"] - DEPASSE)
    pieces, jupes, mesures, elances, paires = [], [], [], [], []
    for o in objets:
        nom = o["cleabs"] or o["nom"]
        e = o["emprise"]
        if o["genre"] == "cuve":
            pieces.append({"emprise": e, "bas": o["sol"], "haut": o["haut"], "mur": murs["cuve"], "toit": murs["cuve"]})
            mesures.append({"nom": nom, "emprise": o["bdtopo"], "haut": o["haut"], "centile": 90})
            paires.append((nom, e, o["bdtopo"]))
        elif o["genre"] == "unite":
            source = o.get("masse") or o["bdtopo"]
            pieces.append({"emprise": e, "bas": o["sol"], "haut": o["haut"], "mur": murs["unite"],
                           "toit": murs["unite_toit"]})
            mesures.append({"nom": nom, "emprise": source, "haut": o["haut"]} | ({"retrait": 0.0, "centile": 90} if
                                                                                  o.get("masse") else {}))
            if o["cleabs"]:
                paires.append((nom, e, o["bdtopo"]))
        elif o["genre"] == "colonne":
            pieces.append({"emprise": e, "bas": o["sol"], "haut": o["haut"], "mur": murs["colonne"],
                           "toit": murs["colonne"]})
            elances.append({"nom": nom, "point": o["point"], "haut": o["haut"], "mns_max": o["mns_max"],
                            "mns_max_xy": o["mns_max_xy"], "h_bdtopo": o["h_bdtopo"], "sol": o["sol"]})
        else:   # treillis
            c = np.array([o["point"].x, o["point"].y])
            pieces.append({"emprise": e, "maillages": tronc(c, o["rayon"], TREILLIS[1], o["sol"] - (JUPE_M if dense else 0.0), o["haut"],
                                                           murs["treillis"])})
            elances.append({"nom": nom, "point": o["point"], "haut": o["haut"], "mns_max": o["mns_max"],
                            "mns_max_xy": None, "h_bdtopo": o["h_bdtopo"], "sol": o["sol"]})
        if not dense:
            jupes.append((e, o["sol"]))
        else:   # murs prolongés de JUPE_M sous le sol de l'objet, au lieu d'une jupe (lot B : avec jupe, les objets vus feraient 12 320 triangles, au-delà de la borne)
            for p in pieces[-1:]:
                if "haut" in p:
                    p["bas"] = o["sol"] - JUPE_M
    emprises = [o["emprise"] for o in objets]
    union = shapely.union_all(emprises)
    pied = float(np.nanmedian(np.concatenate([fenetre(lieu, "mnt", e)[0] for e in emprises])))
    sommet = max(reference(lieu, o) for o in objets)
    # Oubli : le plus haut du MNS sur le sol dans le contour, hors des objets du modèle (à RECHERCHE m près) et des
    # objets écartés ; il doit rester sous le plus haut des seuils d'objet élancé ou de masse (rien de haut d'oublié).
    mns, mnt, x, y = cellules(lieu, shapely.difference(zone, shapely.union_all(
        [shapely.buffer(e, RECHERCHE) for e in emprises] + [ecartes(zone)])))
    k = int(np.argmax(mns - mnt))
    assert mns[k] - mnt[k] < max(seuils["elance_h"], seuils.get("masse_h", 0.0)), f"{titre} : objet oublié en {x[k]}, {y[k]}"
    oubli = {"hauteur_sol_m": round(float(mns[k] - mnt[k]), 1),
             "lambert_manche_m": [round(float(x[k])), round(float(y[k]))],
             "seuil_m": max(seuils["elance_h"], seuils.get("masse_h", 0.0))}
    couleurs = {}
    for genre, cle in (("cuve", "cuve"), ("unite", "unite_toit"), ("colonne", "colonne"), ("unite", "unite")):
        surfaces = [o["emprise"] for o in objets if o["genre"] == genre]
        if surfaces and murs[cle] not in FACADES:
            couleurs.setdefault(murs[cle], shapely.union_all(surfaces))
    return {"titre": titre, "origine": union.centroid, "cap_grille": cap, "pied": pied, "pieces": pieces,
            "jupes": jupes, "mesures": mesures, "elances": elances, "paires": paires, "lieu": lieu,
            "remplaces": sorted(o["cleabs"] for o in objets if o["cleabs"]), "emprises": emprises,
            "sommet_ref": sommet, "oubli": oubli, "couleurs": couleurs,
            # contrôle indépendant : hauteur sur le sol au modèle moins hauteur de la BD TOPO, là où elle en donne une
            "ecarts_bdtopo": [o["haut"] - o["sol"] - o["h_bdtopo"] for o in objets if o["h_bdtopo"]], "unies": {"seine_treillis": TREILLIS_ACIER}, "aspect": aspect,
            "compte": {g: sum(o["genre"] == g for o in objets) for g in ("cuve", "unite", "colonne", "treillis")},
            "masses": sum(o["cleabs"] is None for o in objets), "choix": choix, "sans_jupe": dense, "zone_osm": [f"way/{i}" for i in ids],
            "seuils": seuils, **reste}


# ---------------------------------------------------------------------------------------------------------------------
# Honfleur. Toits au MNS de 2 m (le LiDAR HD de seine_estuaire s'arrête à 49,4218° N, au nord du Vieux Bassin).
def ajuste_toit(lieu: dict, g) -> dict:
    """Toit d'une maison au MNS : deux pans à faîtage le long d'un des deux axes de l'enveloppe orientée, égout et
    faîtage par moindres carrés sur les mailles en retrait de 0,5 m (de 0 m s'il en reste moins de 6), l'axe qui laisse
    le moindre résidu (le faîtage ajusté passe le maximum du MNS, que la maille de 2 m arrondit, d'1 m au plus : contrôle
    du sommet) ; toit plat (médiane) si le faîtage ne monte pas d'1 m sur l'égout."""
    z, x, y = fenetre(lieu, "mns", g, 0.5)
    if len(z) < 6:
        z, x, y = fenetre(lieu, "mns", g)
    env = shapely.oriented_envelope(g)
    coins = shapely.get_coordinates(env)[:4]
    c = coins.mean(axis=0)
    xy = np.column_stack([x, y])
    meilleur = None
    for k in (0, 1):
        d = coins[k + 1] - coins[k]
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)   # en travers du faîtage, faîtage le long de d
        demi = float(np.abs((shapely.get_coordinates(g) - c) @ n).max())
        t = 1.0 - np.minimum(np.abs((xy - c) @ n) / demi, 1.0)
        a = np.column_stack([1.0 - t, t])
        (egout, faitage), *_ = np.linalg.lstsq(a, z, rcond=None)
        rms = float(np.sqrt(np.mean((a @ (egout, faitage) - z) ** 2)))
        if meilleur is None or rms < meilleur["rms"]:
            meilleur = {"egout": float(egout), "faitage": float(faitage), "n": n, "c": c, "demi": demi, "rms": rms}
    if meilleur["faitage"] - meilleur["egout"] < 1.0:
        meilleur |= {"egout": float(np.median(z)), "faitage": None}
    return meilleur


# Front du quai Sainte-Catherine (Mérimée : 33 notices de maisons inscrites monument historique en 1933, dont
# PA00111402, 60 quai Sainte-Catherine, 16e siècle ; tableau monde_notables_seine, priorité 9) : les 33 bâtiments de la
# BD TOPO qu'y rattache le tableau (id_bdtopo), en ensemble de façades comme les groupes Perret de la banque. Chaque
# maison : son emprise (simplifiée à 0,2 m), murs du sol (MNT, médiane autour) à l'égout, toit à deux pans ajusté au MNS
# (ajuste_toit). Façades : CYCLE pris le long du quai, du Sud au Nord. ESTIME : proportion regardée dans Google Earth
# (environ trois façades d'ardoise sur sept, puis enduits crème, ocre et rose, pans de bois), sans relevé maison par
# maison. Façade principale : l'Est, sur le Vieux Bassin.
QUAI = tuple(f"BATIMENT0000000201328{k:03d}" for k in range(81, 115) if k != 111)
QUAI_CENTRE = (49.4207, 0.2328)   # tableau monde_notables_seine, ligne 9 : lecture de la BD TOPO autour
CYCLE = ("honfleur_ardoise", "honfleur_enduit", "honfleur_ardoise", "honfleur_colombage", "honfleur_ocre",
         "honfleur_ardoise", "honfleur_rose")


def autour(lat: float, lon: float, rayon: float):
    x, y = geo.geo_vers_monde(np.array([lat]), np.array([lon]))
    return shapely.Point(float(x[0]), float(y[0])).buffer(rayon)


def quai_sainte_catherine() -> dict:
    lus = {c: g for c, _, g in lire("batiment", autour(*QUAI_CENTRE, 250.0)) if c in QUAI}
    assert sorted(lus) == sorted(QUAI), f"BD TOPO : maisons introuvables {sorted(set(QUAI) - set(lus))}"
    union = shapely.union_all(list(lus.values()))
    lieu = relief(union, 20.0)
    a, b, cap = neufs.cote_vers(shapely.oriented_envelope(union), 90.0)
    u = (b - a) / np.linalg.norm(b - a)
    ordre = sorted(lus, key=lambda c: (float((np.array(lus[c].centroid.coords[0]) - a) @ u), c))
    if u[1] < 0:   # du Sud au Nord
        ordre = ordre[::-1]
    pieces, jupes, mesures, paires, emprises = [], [], [], [], []
    for k, c in enumerate(ordre):
        g = max(shapely.get_parts(shapely.make_valid(shapely.simplify(lus[c], 0.2))), key=lambda p: p.area)
        sol = float(np.nanmedian(fenetre(lieu, "mnt", g.buffer(2.0))[0]))
        t = ajuste_toit(lieu, g)
        mur = CYCLE[k % len(CYCLE)]
        if t["faitage"] is None:
            parts, haut = [{"emprise": g, "haut": t["egout"], "mur": mur, "toit": "honfleur_toit"}], t["egout"]
        else:
            parts, haut = neufs.batiere(shapely.oriented_envelope(g).buffer(1.0), g, t["c"], t["n"], t["egout"],
                                        t["faitage"], -t["demi"], t["demi"], mur, "honfleur_toit")
        pieces += [p | {"bas": sol} for p in parts]
        jupes.append((g, sol))
        mesures.append({"nom": c, "emprise": lus[c], "haut": haut, "retrait": 0.5})
        paires.append((c, shapely.union_all([p["emprise"] for p in parts]), lus[c]))
        emprises.append(g)
    lieu_pied = np.concatenate([fenetre(lieu, "mnt", g)[0] for g in emprises])
    return {"titre": "Front du quai Sainte-Catherine, Honfleur", "origine": union.centroid, "cap_grille": cap,
            "pied": float(np.nanmedian(lieu_pied)), "pieces": pieces, "jupes": jupes, "mesures": mesures,
            "elances": [], "paires": paires, "lieu": lieu, "remplaces": sorted(QUAI), "emprises": emprises,
            "sommet_ref": float(np.nanmax(np.concatenate([fenetre(lieu, "mns", g)[0] for g in emprises]))),
            "couleurs": {"honfleur_toit": union}, "unies": {},
            "aspect": "Mérimée (33 maisons inscrites MH, 1933) ; Google Earth, regardé seulement (19/11/2026)",
            "famille": "bati_agrege", "radar": "bati", "s57": "BUISGL"}


# Hôtel de ville de Honfleur (Mérimée PA00111826, inscrit MH en 1989, 2e quart du 19e siècle ; Wikidata Q22964280 ; OSM
# way/62513542). BD TOPO 201328298 (563 m², « hôtel de ville »). Aspect regardé dans Google Earth : pavillon de pierre
# claire, deux niveaux de hautes fenêtres sous un comble d'ardoise à croupes, lucarnes. Volume : murs de l'emprise
# jusqu'à l'égout, comble à quatre pans sur l'enveloppe orientée (égout et faîtage ajustés au MNS, moindres carrés).
MAIRIE = "BATIMENT0000000201328298"
MAIRIE_CENTRE = (49.42023, 0.23455)   # tableau monde_notables_seine, ligne 13 (Mérimée)


def croupe(env, egout: float, faitage: float, materiau: str) -> tuple[dict, callable]:
    """Comble à quatre pans sur un rectangle : {matériau : maillage} (cotes m NM) et fonction du toit (x, y) → cote."""
    coins = shapely.get_coordinates(env)[:4]
    c = coins.mean(axis=0)
    d0, d1 = coins[1] - coins[0], coins[2] - coins[1]
    if np.linalg.norm(d0) < np.linalg.norm(d1):
        d0, d1 = d1, d0
    u, v = d0 / np.linalg.norm(d0), d1 / np.linalg.norm(d1)
    lg, la = np.linalg.norm(d0) / 2, np.linalg.norm(d1) / 2
    p = {(i, j): [*(c + i * lg * u + j * la * v), egout] for i in (-1, 1) for j in (-1, 1)}
    q = {i: [*(c + i * (lg - la) * u), faitage] for i in (-1, 1)}
    tris = [[p[-1, -1], p[1, -1], q[1]], [p[-1, -1], q[1], q[-1]], [p[1, 1], p[-1, 1], q[-1]], [p[1, 1], q[-1], q[1]],
            [p[1, -1], p[1, 1], q[1]], [p[-1, 1], p[-1, -1], q[-1]]]
    tris = np.array(tris, float)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    tris[n[:, 2] < 0] = tris[n[:, 2] < 0][:, ::-1]   # normales vers le haut
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)

    def haut(xy):
        r = xy - c
        d = np.minimum(la - np.abs(r @ v), lg - np.abs(r @ u)).clip(0.0)
        return egout + (faitage - egout) * np.minimum(d / la, 1.0)
    return {materiau: (tris.reshape(-1, 3), np.repeat(n, 3, axis=0), np.zeros((18, 2)),
                       np.arange(18).reshape(-1, 3))}, haut


def hotel_de_ville() -> dict:
    (g,) = [g for c, _, g in lire("batiment", autour(*MAIRIE_CENTRE, 60.0)) if c == MAIRIE]
    lieu = relief(g, 20.0)
    env = shapely.oriented_envelope(g)
    sol = float(np.nanmedian(fenetre(lieu, "mnt", g)[0]))
    z, x, y = fenetre(lieu, "mns", env, 0.5)
    _, unite = croupe(env, 0.0, 1.0, "honfleur_mairie_toit")   # t de 0 à l'égout à 1 au faîtage
    t = unite(np.column_stack([x, y]))
    (egout, faitage), *_ = np.linalg.lstsq(np.column_stack([1.0 - t, t]), z, rcond=None)
    faitage = min(faitage, float(np.nanmax(fenetre(lieu, "mns", g)[0])))   # comble à la Mansart : l'ajustement d'un
    # comble droit passe le faîtage au-dessus du maximum du MNS (0,86 m) ; faîtage au maximum, égout réajusté
    egout = float(np.sum((1.0 - t) * (z - faitage * t)) / np.sum((1.0 - t) ** 2))
    toit, haut = croupe(env, float(egout), float(faitage), "honfleur_mairie_toit")
    a, b, cap = neufs.cote_vers(env, MAIRIE_FACADE)
    return {"titre": "Hôtel de ville de Honfleur", "origine": g.centroid, "cap_grille": cap, "pied": sol,
            "pieces": [{"emprise": env, "bas": sol, "haut": float(egout), "mur": "honfleur_mairie", "toit": None},
                       {"emprise": env, "maillages": toit}],
            "jupes": [(env, sol)], "mesures": [{"nom": MAIRIE, "emprise": g, "haut": haut, "retrait": 0.5}],
            "elances": [], "paires": [(MAIRIE, env, g)], "lieu": lieu, "remplaces": [MAIRIE], "emprises": [g],
            "sommet_ref": float(np.nanmax(fenetre(lieu, "mns", g)[0])), "couleurs": {"honfleur_mairie_toit": g},
            "unies": {}, "principale": g, "toit_ajuste": (round(float(egout), 2), round(float(faitage), 2)),
            "aspect": "Mérimée PA00111826 ; Google Earth, regardé seulement (19/11/2026)",
            "famille": "bati", "radar": "bati", "s57": "BUISGL"}


MAIRIE_FACADE = 0.0   # relèvement grille de la façade principale : le long côté au Nord, sur l'avant-port


# ---------------------------------------------------------------------------------------------------------------------
# Lot B, Honfleur (décision d'ETDEL du 19/11/2026) : notables à moins de 1 km de l'eau, absents de la bibliothèque
# d'ETDEL, reconnaissables depuis la Seine (tableau monde_notables_seine, priorités 9 à 40). Chaque bâtiment : emprise de
# la BD TOPO (simplifiée à 0,2 m), toit à deux pans ajusté au MNS (ajuste_toit), murs du sol (RGE ALTI, médiane autour) à
# l'égout ; flèche ou tour aux points de la BD TOPO, haut au maximum du MNS. Aspect regardé dans Google Earth le
# 19/11/2026 (vues de comparaison dans captures\monde_modeles_seine\google_earth\), ESTIME.
FACADES_SEINE_B = {
    # Lieutenance : pierre claire, rares baies ; ancien phare : tour blanche, lanterne rouge (couleurs unies).
    "honfleur_pierre": {"pixels": (64, 128), "travee_m": 6.0, "etage_m": 8.0, "motif": {
        "fond": (214, 200, 168), "rangs": 2, "baies": 1, "baie": (0.22, 0.4, 0.3), "vitre": (52, 56, 62),
        "bandes": [(0.0, 0.03, (190, 176, 146))]}},
    # Saint-Étienne : murs sombres (ardoise et pans de bois), une haute baie cintrée par travée de 6 m.
    "honfleur_eglise": {"pixels": (64, 128), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (78, 80, 86), "baies": 1, "baie": (0.3, 0.45, 0.3), "vitre": (44, 46, 52), "arc": True,
        "bandes": [(0.0, 0.04, (110, 112, 116))]}},
    # Chapelle des Augustines et musée Eugène-Boudin : brique et pierre, hautes baies.
    "honfleur_brique": {"pixels": (64, 128), "travee_m": 5.0, "etage_m": 8.0, "motif": {
        "fond": (152, 96, 76), "rangs": 2, "baies": 1, "baie": (0.3, 0.55, 0.25), "vitre": (52, 56, 62),
        "bandes": [(0.0, 0.05, (206, 196, 176))]}},
}
neufs.FACADES.update(FACADES_SEINE_B)
PETIT_M2 = 50.0     # m² : sous cette emprise, toit plat à la médiane du MNS (tourelle). ESTIME, quelques mailles de 2 m
PAS_PHARE = 2.0     # m : rayon de recherche du haut d'une tour fine au MNS, une maille
FLECHE_DEMI = 2.0   # m : demi-côté du pied d'une flèche de clocher (le MNS à 2 m ne la mesure pas). ESTIME, Google Earth
PHARE = {"rayon": 1.6, "lanterne": 1.5, "mur": (236, 236, 230), "lanterne_couleur": (176, 40, 34)}   # ESTIME, Google
                    # Earth : tour ronde blanche, lanterne et dôme rouges ; rayon et hauteur de la lanterne non mesurés


def edifice(titre: str, centre: tuple, batis: tuple, releve: float, mur: str, toit: str, aspect: str,
            fleches: tuple = (), phare: str | None = None, famille: str = "bati", s57: str = "BUISGL") -> dict:
    """Bâtiment notable de Honfleur : `batis` (cleabs de la BD TOPO), `fleches` (cleabs de constructions ponctuelles :
    flèche à quatre pans du faîtage du bâtiment qui la porte au maximum du MNS), `phare` (cleabs d'une construction
    ponctuelle : tour ronde à lanterne). Façade principale : celui des deux longs côtés du plus grand volume dont la
    normale est la plus proche du relèvement grille `releve` (grand axe sur X, charte)."""
    zone = autour(*centre, 120.0)
    lus = {c: g for c, _, g in lire("batiment", zone) if c in batis}
    points = {c: g for c, _, g in lire("construction_ponctuelle", zone) if c in fleches + ((phare,) if phare else ())}
    assert sorted(lus) == sorted(batis) and len(points) == len(fleches) + bool(phare), f"{titre} : objets introuvables"
    union = shapely.union_all(list(lus.values()) + [g.buffer(RECHERCHE) for g in points.values()])
    lieu = relief(union, 20.0)
    pieces, jupes, mesures, paires, emprises, faites, elances, unies = [], [], [], [], [], [], [], {}
    voisins = {c for c in lus for p in points.values() if shapely.distance(lus[c], p) < RECHERCHE}   # portent une flèche
    for c in sorted(lus):
        g = max(shapely.get_parts(shapely.make_valid(shapely.simplify(lus[c], 0.2))), key=lambda p: p.area)
        sol = float(np.nanmedian(fenetre(lieu, "mnt", g.buffer(2.0))[0]))
        t = ajuste_toit(lieu, g) if g.area >= PETIT_M2 else {   # tourelle : trop peu de mailles pour deux pans
            "egout": float(np.median(fenetre(lieu, "mns", g, 0.5)[0])), "faitage": None}
        if t["faitage"] is None:
            parts, haut = [{"emprise": g, "haut": t["egout"], "mur": mur, "toit": toit}], t["egout"]
        else:
            parts, haut = neufs.batiere(shapely.oriented_envelope(g).buffer(1.0), g, t["c"], t["n"], t["egout"],
                                        t["faitage"], -t["demi"], t["demi"], mur, toit)
        pieces += [p | {"bas": sol} for p in parts]
        jupes.append((g, sol))
        mesures.append({"nom": c, "emprise": lus[c], "haut": haut, "retrait": 0.5})
        paires.append((c, shapely.union_all([p["emprise"] for p in parts]), lus[c]))
        emprises.append(g)
        faite = t["faitage"] or t["egout"]
        faites.append((g, faite, sol))
        z, x, y = fenetre(lieu, "mns", g)   # dôme ou clocheton que le MNS voit au-dessus du faîtage : pointe à 8 pans
        k = int(np.argmax(z))
        if c not in voisins and z[k] > faite + DEPASSE:
            demi = z >= (z[k] + faite) / 2
            rayon = float(np.clip(np.sqrt(demi.sum() * PAS ** 2 / np.pi), 1.5, 6.0))
            pieces.append({"emprise": shapely.Point(x[k], y[k]).buffer(rayon), "maillages": {toit: neufs.cone(
                (x[k], y[k]), rayon, faite, float(z[k]), 8)}})
            elances.append({"nom": f"{c}_pointe", "point": shapely.Point(x[k], y[k]), "haut": float(z[k]),
                            "mns_max": float(z[k]), "mns_max_xy": (float(x[k]), float(y[k])), "h_bdtopo": None,
                            "sol": faite})
    for c in fleches:
        p = points[c]
        z, x, y = fenetre(lieu, "mns", p.buffer(RECHERCHE))
        k = int(np.argmax(z))
        porteur = [f for f in faites if shapely.distance(f[0], p) < RECHERCHE]
        base = min(f[1] for f in porteur) if porteur else float(np.nanmedian(fenetre(lieu, "mnt", p.buffer(3.0))[0]))
        pieces.append({"emprise": p.buffer(FLECHE_DEMI), "maillages": {toit: neufs.cone(
            (p.x, p.y), FLECHE_DEMI * np.sqrt(2.0), base, float(z[k]), 4)}})
        elances.append({"nom": c, "point": p, "haut": float(z[k]), "mns_max": float(z[k]),
                        "mns_max_xy": (float(x[k]), float(y[k])), "h_bdtopo": None, "sol": base})
    if phare:
        p = points[phare]
        z, x, y = fenetre(lieu, "mns", p.buffer(PAS_PHARE))   # tour fine : une maille du MNS autour du point (la maison
        k = int(np.argmax(z))                                # voisine monte à 8,9 m à 2,8 m du point)
        sol = float(np.nanmedian(fenetre(lieu, "mnt", p.buffer(3.0))[0]))
        e = polygone((p.x, p.y), PHARE["rayon"], 8, 22.5)
        pieces += [{"emprise": e, "bas": sol, "haut": float(z[k]) - PHARE["lanterne"], "mur": "phare_tour", "toit": None},
                   {"emprise": e, "bas": float(z[k]) - PHARE["lanterne"], "haut": float(z[k]), "mur": "phare_lanterne",
                    "toit": "phare_lanterne"}]
        jupes.append((e, sol))
        emprises.append(e)
        unies |= {"phare_tour": PHARE["mur"], "phare_lanterne": PHARE["lanterne_couleur"]}
        elances.append({"nom": phare, "point": p, "haut": float(z[k]), "mns_max": float(z[k]),
                        "mns_max_xy": (float(x[k]), float(y[k])), "h_bdtopo": None, "sol": sol})
    principale = max(emprises, key=lambda e: e.area)
    env = shapely.get_coordinates(shapely.oriented_envelope(principale))[:5]   # grand axe sur X : un des longs côtés,
    longs = [k for k in range(4) if np.hypot(*(env[k + 1] - env[k])) >= np.hypot(*(env[(k + 1) % 4 + 1] - env[(k + 1) % 4]))]
    normales = [float(np.degrees(np.arctan2(*(env[k + 1] - env[k])[::-1] * (1, -1))) % 360.0) for k in longs]
    cap = min(normales, key=lambda r: abs((r - releve + 180.0) % 360.0 - 180.0))   # celui tourné vers `releve`
    references = [float(np.nanmax(fenetre(lieu, "mns", e)[0])) for e in emprises] + [v["mns_max"] for v in elances]
    return {"titre": titre, "origine": principale.centroid if not phare else points[phare], "cap_grille": cap,
            "pied": float(np.nanmedian(np.concatenate([fenetre(lieu, "mnt", e)[0] for e in emprises]))),
            "pieces": pieces, "jupes": jupes, "mesures": mesures, "elances": elances, "paires": paires, "lieu": lieu,
            "remplaces": sorted(batis) + sorted(fleches) + ([phare] if phare else []), "emprises": emprises,
            "sommet_ref": max(references), "couleurs": {toit: shapely.union_all(list(lus.values()))} if lus else {},
            "unies": unies, "aspect": aspect, "famille": famille, "radar": "bati", "s57": s57}


MODELES_B = {
    # Ancienne église Saint-Étienne, musée de la Marine (Mérimée PA00111391, classé MH en 1932 ; Wikidata Q22963942 ;
    # tableau, lignes 20 et 62) : nef BD TOPO 201326859 et clocher CONSPONC 13951984 ; flèche sombre au bout du quai ; façade
    # vers le Vieux Bassin, au Nord-Ouest.
    "saint_etienne_honfleur": lambda: edifice(
        "Ancienne église Saint-Étienne (musée de la Marine), Honfleur", (49.41972, 0.23373),
        ("BATIMENT0000000201326859",), 315.0, "honfleur_eglise", "saint_etienne_toit",
        "Mérimée PA00111391 ; Google Earth, regardé seulement (19/11/2026)", fleches=("CONSPONC0000000013951984",),
        famille="eglise", s57="LNDMRK"),
    # La Lieutenance (Mérimée PA00111389 ; Wikidata Q13518393 ; tableau, ligne 36) : BD TOPO 201328441 et sa tourelle
    # 201328440, à l'entrée du Vieux Bassin ; pierre claire, toits de tuiles brunes (Google Earth).
    "lieutenance_honfleur": lambda: edifice(
        "La Lieutenance, Honfleur", (49.42101, 0.23352), ("BATIMENT0000000201328440", "BATIMENT0000000201328441"),
        0.0, "honfleur_pierre", "lieutenance_toit", "Mérimée PA00111389 ; Google Earth, regardé seulement (19/11/2026)",
        famille="monument", s57="LNDMRK"),
    # Chapelle du couvent des Augustines (Wikidata Q60343529 ; tableau, ligne 25), musée Eugène-Boudin : BD TOPO
    # 2203466594, sur le coteau à 200 m de l'eau ; brique et pierre, toits d'ardoise (Google Earth).
    "chapelle_augustines_honfleur": lambda: edifice(
        "Chapelle des Augustines (musée Eugène-Boudin), Honfleur", (49.42214, 0.23035),
        ("BATIMENT0000002203466594",), 0.0, "honfleur_brique", "augustines_toit",
        "Wikidata Q60343529 ; Google Earth, regardé seulement (19/11/2026)", famille="eglise"),
    # Ancien phare de l'avant-port (OSM way/136774955 ; tableau, ligne 18) : BD TOPO CONSPONC 339150758, au bout de la
    # jetée ; tour blanche à lanterne rouge (Google Earth) ; aucun feu du SHOM ne s'y trouve (balisage, extrait).
    "ancien_phare_avant_port_honfleur": lambda: edifice(
        "Ancien phare de l'avant-port, Honfleur", (49.42314, 0.23513), (), 0.0, "phare_tour", "phare_lanterne",
        "OSM way/136774955 ; Google Earth, regardé seulement (19/11/2026)", phare="CONSPONC0000000339150758",
        famille="phare_feu", s57="LNDMRK"),
}


# ---------------------------------------------------------------------------------------------------------------------
# Modèles. Contours des sites : OSM (way). Façade principale des sites de la rive Nord : le Sud, vers le Grand Canal du
# Havre et la Seine (cap grille 180°). Seuils ESTIME (voir industrie), choisis pour tenir dans TRIANGLES_MAX et ne garder
# que ce qui dépasse la masse des installations.
INDUSTRIE = {"cuve": "seine_cuve", "unite": "seine_unite", "unite_toit": "seine_unite", "colonne": "seine_colonne",
             "treillis": "seine_treillis"}   # raffineries : structures d'acier, couleur unie mesurée sur la BD ORTHO
HALLS = INDUSTRIE | {"unite": "hangar_bardage", "unite_toit": "seine_hall_toit"}   # halls bardés (neufs.FACADES)
MODELES = {
    # TotalEnergies, raffinerie de Normandie (OSM way/31356020, « industrial=refinery », Wikidata Q3417396) et
    # plateforme pétrochimique attenante (way/126059296, même exploitant) : l'amas de la ligne 1 du tableau.
    "raffinerie_normandie": lambda: site(
        "Raffinerie de Normandie (TotalEnergies), Gonfreville-l'Orcher", (31356020, 126059296),
        {"cuve_m2": 300.0, "cuve_h": 8.0, "bati_m2": 25.0, "bati_h": 15.0, "elance_h": 40.0, "masse_h": 40.0,
         "unite_h": 15.0, "unite_m2": 100.0, "budget": BORNES["raffinerie_normandie"][0] - 50}, 180.0,
        INDUSTRIE, "OSM way/31356020, way/126059296 ; Wikidata Q3417396 ; Google Earth, regardé seulement (19/11/2026)",
        famille="industrie", radar="metal", s57="LNDMRK"),
    "totalenergies_oudalle": lambda: site(
        "TotalEnergies Fluids, Oudalle", (126096780,),
        {"cuve_m2": 150.0, "cuve_h": 10.0, "bati_m2": 25.0, "bati_h": 12.0, "elance_h": 20.0, "masse_h": 25.0}, 180.0,
        INDUSTRIE, "OSM way/126096780", famille="industrie", radar="metal", s57="LNDMRK"),
    "sibanye_sandouville": lambda: site(
        "Sibanye-Stillwater, raffinerie de Sandouville", (126096779,),
        {"cuve_m2": 100.0, "cuve_h": 10.0, "bati_m2": 25.0, "bati_h": 12.0, "elance_h": 20.0, "masse_h": 25.0}, 180.0,
        HALLS, "OSM way/126096779", famille="industrie", radar="metal", s57="LNDMRK"),
    "biosynergy_gonfreville": lambda: site(
        "Biosynergy, centrale biomasse de Gonfreville-l'Orcher", (1303267927,),
        {"cuve_m2": 50.0, "cuve_h": 10.0, "bati_m2": 25.0, "bati_h": 12.0, "elance_h": 20.0, "masse_h": 25.0}, 180.0,
        HALLS, "OSM way/1303267927 (power=plant, biomasse)", famille="industrie", radar="metal", s57="LNDMRK"),
    # Usine Renault de Sandouville (OSM way/126096774 ; Wikidata Q3552637) : halls de 5 000 m² et plus ; le plus haut
    # objet du MNS dans le contour (78 m) est un pylône de la ligne RTE (BD TOPO PYLONE 338085299), hors du site.
    "renault_sandouville": lambda: site(
        "Usine Renault de Sandouville", (126096774,),
        {"cuve_m2": 1e9, "cuve_h": 0.0, "bati_m2": 5000.0, "bati_h": 6.0, "elance_h": 30.0}, 180.0,
        HALLS, "OSM way/126096774 ; Wikidata Q3552637 ; Google Earth, regardé seulement (19/11/2026)",
        famille="bati", radar="bati", s57="LNDMRK"),
    "honfleur_quai_sainte_catherine": quai_sainte_catherine,
    "hotel_de_ville_honfleur": hotel_de_ville,
}
MODELES |= MODELES_B


# ---------------------------------------------------------------------------------------------------------------------
# Construction, contrôles, sorties : copiés de neufs.construire, produire, controler et main, adaptés (relief du MNS à
# 2 m, objets posés chacun sur son sol, jupe sous chacun, contrôles des objets élancés et des emprises par objet).
def construire(nom: str) -> tuple[bytes, dict, dict, dict]:
    """Un modèle : octets du .glb, fiche pour le maître, entrée du catalogue, description pour la planche."""
    m = MODELES[nom]()
    lieu = m["lieu"]
    o = np.array([m["origine"].x, m["origine"].y])
    c = np.radians(m["cap_grille"])
    rotation = np.array([[np.cos(c), np.sin(c)], [-np.sin(c), np.cos(c)]])   # (E, N) → (X, façade), comme neufs
    pied = m["pied"]
    if "principale" in m:
        principale = (shapely.get_coordinates(m["principale"]) - o) @ rotation
        assert np.ptp(principale[:, 0]) > np.ptp(principale[:, 1]), f"{nom} : grand axe de l'emprise hors de X"
    # pied : médiane du MNT sous les emprises
    mnt = float(np.nanmedian(np.concatenate([fenetre(lieu, "mnt", e)[0] for e in m["emprises"]])))
    assert abs(mnt - pied) <= 0.1, f"{nom} : pied {pied} m, MNT {mnt:.2f} m sous les emprises"
    couleurs = dict(m["unies"])
    for materiau, surface in m["couleurs"].items():
        valeurs = fenetre(lieu, "ortho", surface, MARGE if surface.area > 200.0 else 0.0)[0]
        valeurs = valeurs[valeurs.any(axis=1)]
        assert len(valeurs) >= 4, f"{nom} : {materiau}, trop peu de mailles de la BD ORTHO ({len(valeurs)})"
        couleurs[materiau] = [int(v) for v in np.median(valeurs, axis=0)]

    morceaux = {}
    for v in m["pieces"]:
        for materiau, maillage in v.get("maillages", {}).items():
            p, n, uv, t = maillage
            morceaux.setdefault(materiau, []).append((p - (0.0, 0.0, pied), n, uv, t))
        if "haut" not in v:
            continue
        haut = v["haut"]
        local = (lambda xy, h=haut: h(xy) - pied) if callable(haut) else haut - pied
        bas = v.get("bas", pied) - pied
        for materiau, murs in neufs.pans(v["emprise"], bas, local, v["mur"]).items():
            morceaux.setdefault(materiau, []).append(murs)
        if v["toit"]:
            toit = bati.faces(v["emprise"], local)
            assert toit is not None, f"{nom} : toit mal triangulé"
            morceaux.setdefault(v["toit"], []).append(toit)
    for e, sol in m["jupes"]:   # jupe : de chaque sol à JUPE_M dessous, le long du contour de l'objet
        morceaux.setdefault(generer.JUPE, []).append(neufs.prisme(e, sol - pied - JUPE_M, sol - pied, 1.0, None))
    # Hauteurs : MNS contre le dessus du modèle, même statistique (médiane, ou centile dit), en retrait.
    hauteurs = []
    for v in m["mesures"]:
        z, x, y = fenetre(lieu, "mns", v["emprise"], v.get("retrait", MARGE))
        if len(z) < 4:
            z, x, y = fenetre(lieu, "mns", v["emprise"])
        haut = v["haut"]
        modele = haut(np.column_stack([x, y])) if callable(haut) else np.full(len(z), haut)
        q = v.get("centile", 50)
        ecart = float(np.nanpercentile(z, q) - np.percentile(modele, q))
        hauteurs.append({"volume": v["nom"], "toit_modele_nm": round(float(np.percentile(modele, q)), 2),
                         "mns_nm": round(float(np.nanpercentile(z, q)), 2), "centile": q, "ecart_m": round(ecart, 2),
                         "mailles": len(z)})
        assert len(z) >= 4 and abs(ecart) <= HAUTEUR_MAX, f"{nom} : {v['nom']}, écart au MNS {ecart:.2f} m"
    # Objets élancés : haut du modèle au moins au maximum du MNS ; position, en médiane, à POSITION_MAX du maximum local.
    elances = []
    for v in m["elances"]:
        assert v["haut"] >= v["mns_max"] - 1e-6, f"{nom} : {v['nom']}, sous le MNS"
        ecart = None if v["mns_max_xy"] is None else float(shapely.distance(v["point"], shapely.Point(v["mns_max_xy"])))
        elances.append({"objet": v["nom"], "haut_nm": round(v["haut"], 2), "hauteur_sol_m": round(v["haut"] - v["sol"], 1),
                        "source": "BD TOPO (hauteur), le MNS ne le voit pas" if v["mns_max_xy"] is None else
                        ("MNS et BD TOPO" if v["h_bdtopo"] else "MNS"), "ecart_position_m": ecart and round(ecart, 1)})
    positions = [v["ecart_position_m"] for v in elances if v["ecart_position_m"] is not None]
    assert not positions or np.median(positions) <= POSITION_MAX, f"{nom} : positions, médiane {np.median(positions)} m"
    # Emprises : Hausdorff de chaque objet à son emprise de la BD TOPO.
    ecarts = {n: float(shapely.hausdorff_distance(e, bd, densify=0.01)) for n, e, bd in m["paires"]}
    pire = max(ecarts, key=ecarts.get) if ecarts else None
    assert not ecarts or ecarts[pire] <= HAUSDORFF_MAX, f"{nom} : {pire}, Hausdorff {ecarts[pire]:.2f} m"

    parties, images = [], []
    for materiau, liste in sorted(morceaux.items()):
        p, n, uv, t = neufs.coller(liste)
        p = np.column_stack([(p[:, :2] - o) @ rotation, p[:, 2]])
        n = np.column_stack([n[:, :2] @ rotation, n[:, 2]])
        image = dessiner(materiau) if materiau in FACADES else None
        if image:
            images.append({"nom": f"{materiau}.png", "pixels": list(FACADES[materiau]["pixels"]),
                           "octets_video": video(FACADES[materiau]["pixels"])})
        couleur = None if image or materiau == generer.JUPE else couleurs[materiau]
        parties.append({"nom": materiau, "couleur": couleur, "image": image, "positions": p, "normales": n, "uv": uv,
                        "triangles": t})
    sommets = np.concatenate([q["positions"] for q in parties if q["nom"] != generer.JUPE])
    mini, maxi = sommets.min(0), sommets.max(0)
    boite_gltf = ([mini[0], mini[2], -maxi[1]], [maxi[0], maxi[2], -mini[1]])
    octets = neufs.ajouter_collision(bati.glb(parties, GENERATEUR), boite_gltf)
    sommet = pied + float(maxi[2])
    assert abs(sommet - m["sommet_ref"]) <= SOMMET_MAX, f"{nom} : sommet {sommet:.2f} m, référence {m['sommet_ref']:.2f}"

    lat, lon = geo.monde_vers_geo(np.array([o[0]]), np.array([o[1]]))
    gamma = float(geo.convergence(o[0], o[1]))
    cap_vrai = round((m["cap_grille"] + gamma) % 360.0, 1)
    sources = [
        f"IGN, BD TOPO (extrait ign_decor_baie_de_seine du 03/11/2026, Licence Ouverte 2.0) : emprises et natures de "
        f"{len(m['remplaces'])} objets",
        "IGN, MNS au pas de 2 m et RGE ALTI au pas de 2 m (même extrait, Licence Ouverte 2.0) : hauteurs et sols, lus au "
        "pas de 1 m",
        "IGN, BD ORTHO, maille de 1 m (même extrait) : couleurs des toits, mesurées (médiane), aucune image tirée",
        f"SHOM, Références Altimétriques Maritimes 2025, site « Le Havre » (fiche seine_estuaire, [niveaux]) : NM = IGN69 − "
        f"{NM_IGN69} m",
        f"aspect : {m['aspect']} ; façades et teintes non mesurées dessinées (ESTIME)"]
    if "zone_osm" in m:
        sources.insert(1, f"OpenStreetMap, extrait Geofabrik de Haute-Normandie du 02/11/2026 (ODbL) : contour du site "
                          f"{', '.join(m['zone_osm'])}")
    fiche = {
        "format": 1, "nom": nom, "objet": m["titre"],
        "origine": {"lambert_manche_m": [round(float(o[0]), 2), round(float(o[1]), 2)],
                    "wgs84_deg": [round(float(lat[0]), 7), round(float(lon[0]), 7)],
                    "methode": "centroïde des emprises du modèle, au sol"},
        "cap": {"x3d_cap_vrai_deg": cap_vrai, "grille_deg": round(m["cap_grille"], 2), "convergence_deg": round(gamma, 3),
                "methode": "relèvement de la façade principale, vers l'eau"},
        "pied": {"nm_m": round(pied, 2), "ign69_m": round(pied + NM_IGN69, 3),
                 "source": "RGE ALTI, médiane sous les emprises ; chaque objet posé sur son sol (médiane autour)"},
        "sommet": {"nm_m": round(sommet, 2), "ign69_m": round(sommet + NM_IGN69, 2),
                   "height_s57_m": round(sommet - PM95, 1), "reference_nm_m": round(m["sommet_ref"], 2),
                   "ecart_m": round(sommet - m["sommet_ref"], 2),
                   "note": f"HEIGHT = sommet − PM du coefficient 95 ({PM95} m NM, § 7.3.4) ; référence : "
                           + ("95e centile du MNS sur une cuve ou une unité, maximum du MNS autour d'un objet élancé "
                              "(ou hauteur de la BD TOPO si elle le passe), hauteur de la BD TOPO d'une torchère en "
                              "treillis" if "seuils" in m else "maximum du MNS sur les emprises")},
        "bdtopo_remplaces": m["remplaces"],
        **({"site": {"seuils": m["seuils"], "objets": m["compte"], "masses_du_mns": m["masses"],
                     "plus_haut_hors_modele": m["oubli"], "choix_vu_de_l_eau": m["choix"],
                     "hauteur_moins_bdtopo_m": {"objets": len(m["ecarts_bdtopo"]),
                                                "centiles_10_50_90": [round(float(v), 1) for v in np.percentile(
                                                    m["ecarts_bdtopo"], [10, 50, 90])] if m["ecarts_bdtopo"] else None}}}
           if "seuils" in m else {}),
        **({"toit_ajuste_nm": m["toit_ajuste"]} if "toit_ajuste" in m else {}),
        "controles": {"hausdorff_max_m": round(ecarts[pire], 2) if ecarts else None, "hausdorff_pire": pire,
                      "hauteurs": hauteurs, "elances": elances},
        "sources": sources}
    entree = {
        "famille": m["famille"], "categorie": "remarquables",
        "dimensions": {"largeur": round(float(maxi[0] - mini[0]), 3), "longueur": round(float(maxi[1] - mini[1]), 3),
                       "hauteur": round(float(maxi[2]), 3), "enfoncement": JUPE_M if m.get("sans_jupe") else 0.0,
                       "boite": [round(float(v), 3) + 0.0 for v in (*boite_gltf[0], *boite_gltf[1])]},
        "variantes": [], "collision": "collision-colonly", "noeuds": {}, "classe_radar": m["radar"],
        "s57": {"classe": m["s57"], "attributs": {"OBJNAM": m["titre"]}},
        "placement": "au point du maître, façade au cap du maître (x3d_cap) ; origine au sol du monde en ce point, "
                     "chaque objet à son sol relatif, la jupe comble la pente",
        "provenance": "modélisé de zéro par outils/monde_3d/banque_remarquables_seine.py",
        "source": " | ".join(sources), "licence": "production ETDEL, aucun élément tiers ; mesures sur des données de "
                                                  "l'IGN, d'OpenStreetMap et du SHOM",
        "chemin": f"remarquables/{nom}.glb", "triangles": int(sum(len(q["triangles"]) for q in parties)),
        "charte": {"cap_deg": cap_vrai, "jupe_m": 0.0 if m.get("sans_jupe") else JUPE_M, "origine_m": [0.0, 0.0],
                   "origine_ign69_m": round(pied + NM_IGN69, 3)},
        "images": images}
    anneaux = [(shapely.get_coordinates(r) - o).round(3).tolist()
               for e in m["emprises"] for p in shapely.get_parts(e) for r in (p.exterior, *p.interiors)]
    planche = {"nom": nom, "titre": m["titre"], "cap_grille": m["cap_grille"], "pied": pied, "hauteur": float(maxi[2]),
               "emprise": anneaux, "sortie": str(PLANCHES)}
    return octets, fiche, entree, planche


def produire() -> tuple[dict, dict, dict]:
    """{fichier: octets} des sorties, catalogue et description de la planche."""
    fichiers, catalogue, planches = {}, {}, []
    for nom in MODELES:
        octets, fiche, entree, planche = construire(nom)
        fichiers[f"{nom}.glb"] = octets
        fichiers[f"{nom}.json"] = (json.dumps(fiche, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
        catalogue[nom] = entree
        planches.append(planche)
    fichiers["catalogue_ajouts.json"] = (json.dumps(catalogue, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    return fichiers, catalogue, {"modeles": planches}


def controler(catalogue: dict) -> None:
    """Relit les .glb écrits : nœuds, boîte, jupe, bornes."""
    for nom, e in catalogue.items():
        chemin = SORTIE / f"{nom}.glb"
        gltf, noeuds = lire_glb(chemin)
        assert set(noeuds) == {"corps", "collision-colonly"} and not any(
            {"translation", "rotation", "scale", "matrix"} & set(n) for n in noeuds.values()), f"{nom} : nœuds"
        corps = noeuds["corps"]
        assert np.allclose(noeuds["collision-colonly"]["boite"], e["dimensions"]["boite"], atol=1e-3), f"{nom} : boîte"
        # jupe, ou murs enfoncés, de JUPE_M sous le sol de chaque objet (posé sur son sol, au-dessus ou au-dessous du pied)
        assert corps["boite"][1] < -JUPE_M / 2 and (generer.JUPE in corps["materiaux"]
                                                    or e["dimensions"]["enfoncement"] == JUPE_M), f"{nom} : jupe"
        pixels = [i["pixels"] for i in e["images"]]
        octets = chemin.stat().st_size
        tri_max, oct_max = BORNES.get(nom, (TRIANGLES_MAX, OCTETS_MAX))
        assert corps["triangles"] == e["triangles"] <= tri_max and octets <= oct_max, f"{nom} : bornes"
        assert all(max(p) <= PIXELS_MAX for p in pixels) and len(gltf.get("images", [])) == len(pixels), f"{nom} : images"
        assert nom.isascii() and nom.replace("_", "").isalnum(), f"{nom} : nom"
        print(f"  ok : {nom}, nœuds corps et collision-colonly, {corps['triangles']} triangles (+ 12 de collision), "
              f"{len(gltf['materials'])} matériaux, {len(pixels)} images, {octets} octets ; boîte "
              f"{e['dimensions']['largeur']:.1f} × {e['dimensions']['longueur']:.1f} × {e['dimensions']['hauteur']:.1f} m")


def main() -> None:
    premiere, catalogue, planche = produire()
    seconde, _, _ = produire()
    empreintes = {f: hashlib.sha256(o).hexdigest() for f, o in premiere.items()}
    assert empreintes == {f: hashlib.sha256(o).hexdigest() for f, o in seconde.items()}, "deux passes, octets différents"
    SORTIE.mkdir(parents=True, exist_ok=True)
    for fichier, octets in premiere.items():
        (SORTIE / fichier).write_bytes(octets)
    print(f"Remarquables de la Seine, {SORTIE} :")
    for nom in catalogue:
        f = json.loads(premiere[f"{nom}.json"])
        print(f"  {nom} : origine {f['origine']['lambert_manche_m']} m Lambert Manche, {f['origine']['wgs84_deg']} ; "
              f"x3d_cap {f['cap']['x3d_cap_vrai_deg']}° ; pied {f['pied']['nm_m']} m NM, sommet {f['sommet']['nm_m']} m NM "
              f"(référence {f['sommet']['reference_nm_m']}, écart {f['sommet']['ecart_m']} m) ; Hausdorff au pire "
              f"{f['controles']['hausdorff_max_m']} m ({f['controles']['hausdorff_pire']}) ; "
              f"{f.get('site', {}).get('objets', '')} masses {f.get('site', {}).get('masses_du_mns', '')}")
        h = f["controles"]["hauteurs"]
        if h:
            e = np.array([v["ecart_m"] for v in h])
            print(f"    hauteurs : {len(h)} volumes, écart au MNS médian {np.median(e):+.2f} m, de {e.min():+.2f} à "
                  f"{e.max():+.2f} m")
        el = f["controles"]["elances"]
        if el:
            d = [v["ecart_position_m"] for v in el if v["ecart_position_m"] is not None]
            print(f"    élancés : {len(el)}, de {min(v['hauteur_sol_m'] for v in el)} à "
                  f"{max(v['hauteur_sol_m'] for v in el)} m sur le sol ; position au maximum du MNS : médiane "
                  f"{np.median(d) if d else 0:.1f} m, au pire {max(d) if d else 0:.1f} m ; "
                  f"{sum(v['ecart_position_m'] is None for v in el)} sans MNS (BD TOPO)")
        if "site" in f:
            print(f"    plus haut hors du modèle : {f['site']['plus_haut_hors_modele']} ; hauteur du modèle moins "
                  f"hauteur de la BD TOPO : {f['site']['hauteur_moins_bdtopo_m']}")
    print("Contrôle des .glb relus :")
    controler(catalogue)
    print("  deux passes : mêmes SHA-256 " + ", ".join(f"{f} {e[:12]}" for f, e in empreintes.items()))
    noms = sys.argv[1:] or list(MODELES)
    assert set(noms) <= set(MODELES), f"modèles inconnus : {sorted(set(noms) - set(MODELES))}"
    PLANCHES.mkdir(parents=True, exist_ok=True)
    for ancienne in PLANCHES.glob("*.png"):   # planches d'une passe précédente, remplacées
        if ancienne.stem.startswith(tuple(noms)):
            ancienne.unlink()
    description = SORTIE / "planche.json"
    description.write_text(json.dumps({"modeles": [p for p in planche["modeles"] if p["nom"] in noms],
                                       "dossier": str(SORTIE), "sortie": str(PLANCHES)}, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    blender = subprocess.run(
        [str(generer.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
         str(Path(neufs.__file__).with_name("banque_remarquables_neufs_blender.py")), "--", str(description)],
        capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    print("\n".join("  " + ligne[3:] for ligne in blender.stdout.splitlines() if ligne.startswith(">> ")))


if __name__ == "__main__":
    main()
