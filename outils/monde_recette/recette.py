# ETDEL © 2026 — recette croisée d'une zone : maître ↔ cellule S-57 ↔ 3D ↔ fichiers moteur, journal des écarts, rapport
"""Recette croisée (docs/30_monde.md, § 7.10.1 ; § 7.8.1, étape 9), indépendante des contrôles que chaque outil lance
sur sa propre sortie : elle relit les fichiers livrés d'après leur format et les compare au maître.

    python -m outils.monde_recette.recette --zone le_havre     # code de sortie 0 (conforme) ou 1

Lit maitres/<zone>/, config/zones/<zone>.toml, banque/catalogue.json, build/godot/ (la dernière zone générée) et, s'ils
existent, la cellule de la zone dans build/enc/ENC_ROOT/ et build/derives/<zone>/derives.gpkg. Ne régénère rien.
Écrit build/recette/<zone>/rapport.md et journal_ecarts.csv : les écarts relevés ici, chacun avec le lieu de sa
correction et sa gravité pour un navire qui manœuvre, puis les écarts marqués au maître (§ 7.11.4).
Un écart relevé se corrige dans le maître ou dans l'outil qui a produit la sortie, jamais dans la sortie (§ 7.2).
Preuve que la recette sait échouer : python -m outils.monde_recette.preuve --zone le_havre.
"""

import argparse
import csv
import functools
import hashlib
import json
import math
import re
import struct
import sys
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np
import pyogrio
import pyogrio.raw
import pyproj
import rasterio
import rasterio.features
import rasterio.transform
import shapely

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES
from outils.monde_3d.generer import lire_maitre, non_construits   # ce que le générateur ne construit pas, avec son motif

REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
COTE = REGION["tuiles"]["pas_m"]   # m : côté d'une tuile (§ 7.5.2)
# PROJ fait foi pour la recette : il ne passe par aucun des modules géo des outils contrôlés (§ 7.3.1).
PROJ = pyproj.Proj(REGION["projection"]["proj"])

TOL = 0.05          # m : concordance de position par identifiant (§ 7.10.1) ; même valeur pour les cotes (5 cm)
ACCROCHAGE = 20.0   # m : distance d'une marque fixe à son support (§ 7.6.3, § 7.10.1)
# ESTIME : pas de densification d'un segment de la cellule avant projection, en degrés (11 m en latitude). Un segment
# droit en WGS84 n'est pas droit en Lambert Manche ; sur 11 m sa flèche est inférieure à 0,01 mm.
PAS_DENSIFICATION = 1e-4
# ESTIME : égalité de deux réels, l'un passé par un flottant simple précision (maître, grilles : 4e-6 m à 30 m,
# 3e-5° à 360°) ; cent fois plus fin que la sonde d'une cellule (SOMF 10 : 0,1 m, § 7.3.5).
PRECISION = 1e-3
# ESTIME : écart de cap admis, en degrés : 5 cm (TOL) au bout du plus grand modèle posé au Havre (groupe d'immeubles
# de 822 m sur 557 m : 497 m de son origine).
TOL_CAP = 0.005
# m : une unité de coordonnée de la cellule (COMF 1e7 : 1e-7 degré, 11,1 mm en latitude, 7,2 mm en longitude par
# 49,5° N ; OHI S-57 éd. 3.1, App. B.1, § 4.4), à laquelle l'exporteur arrondit les sommets : un centre de maille plus
# près d'une limite de la cellule n'est d'aucun côté (même règle que le contrôle des fonds de l'exporteur).
UNITE_S57 = 60 * 1852.0 / 1e7
ECART_SOMMET = 1.0  # m : au-delà, le sommet d'un modèle posé est listé, non refusé (§ 7.8.4, ETDEL, 12/11/2026)
SEUIL_BATI = 5.0    # m² : en deçà un bâtiment n'est pas construit (§ 7.8.4)
PAS_FEU = 0.1       # s : pas de la séquence d'un feu (§ 7.8.5)
OBSTACLES = ("WRECKS", "UWTROC", "OBSTRN")   # § 7.6.5
BATI = ("BUISGL_A", "SILTNK_A")              # bâti en surface, collé par tuile (§ 7.8.4)
# Objets surfaciques du groupe 1 : OHI S-57 éd. 3.1, appendice B.1 (spécification ENC), § 3.10.1.
GROUPE_1 = ("DEPARE", "DRGARE", "FLODOC", "HULKES", "LNDARE", "PONTON", "UNSARE")
# Classes de la cellule hors maître : dérivés, métadonnées, agrégat d'un alignement (§ 7.8.3).
DERIVES = ("DEPARE", "DEPCNT", "SOUNDG", "M_COVR", "M_NSYS", "M_QUAL", "C_AGGR")
HORS_ATTRIBUTS = ("id_monde", "id_support", "ecart", "ecart_motif", "geom", "couche", "classe")   # champs de gestion

NON_CONTROLE = (   # ce que cette recette ne contrôle pas, et pourquoi (rapport)
    "Bon côté du chenal pour une marque latérale (§ 7.10.1) : le maître ne porte ni axe de chenal ni sens "
    "conventionnel de balisage. Méthode prévue : pour chaque latérale, signe du produit vectoriel entre la direction "
    "du chenal (axe FAIRWY ou RECTRC, orienté par le sens de balisage de M_NSYS) et le vecteur axe → marque ; bâbord "
    "(CATLAM 1) à gauche en entrant, tribord (CATLAM 2) à droite, région A.",
    "Maître face à ses sources (SHOM Balisage maritime, OpenSeaMap, NGA Pub 114, plan du SHOM, LiDAR HD ; § 7.10.1), "
    "gels, sondes témoins, isobathes face à la carte : contrôles des outils d'étape ; la recette ne relit aucune "
    "source.",
    "Attributs obligatoires selon l'UOC et relations maître-esclave des feux dans la cellule (§ 7.8.3) : laissés aux "
    "contrôles de l'exporteur et à la validation S-58 (§ 7.10.4).",
    "terrain.glb : maillage simplifié du MNT, sans identifiant ; seules les grilles d'altitude, que lit la physique, "
    "sont comparées au MNT maître. Jours au bord des dalles, pied des murs et des modèles face au terrain 3D : "
    "contrôles du générateur. Sol dessiné de l'habillage (image portée par terrain.glb et ouvrages.glb) : aspect.",
    "Ce que le maître ne dit pas, et que le générateur estime : pivot et angle d'ouverture d'un pont tournant, largeur "
    "d'une passerelle ou d'un ponton, franc-bord, tête d'un duc-d'Albe sans cote. La recette les mesure et les "
    "rapporte, sans valeur à quoi les comparer.",
    "Aspect : styles, façades et toits du bâti, forme des modèles, étendue de chaque bâtiment (emprise simplifiée à "
    "0,5 m). Sommet d'un modèle posé face au maître : listé, non refusé (§ 7.8.4).",
    "Signaux de brume et réflecteurs radar : pas encore portés par balisage.json (§ 7.12.1).",
    "Mêmes octets à la régénération : rien n'est régénéré ici.",
    "Contrôles visuels (OpenCPN, QGIS, Godot ; § 7.10.2) et en direct (§ 7.10.3) : à ETDEL.",
)


def lire_couche(chemin: Path, couche: str) -> list[dict]:
    """Objets d'une couche OGR : ses champs (nul → None) et sa géométrie shapely sous « geom »."""
    meta, _, wkb, colonnes = pyogrio.raw.read(chemin, layer=couche)
    nombre = len(colonnes[0]) if len(colonnes) else 0
    formes = shapely.from_wkb(wkb) if wkb is not None else [None] * nombre
    return [{**{champ: None if isinstance(valeur := colonne[k], float) and valeur != valeur else valeur
                for champ, colonne in zip(meta["fields"], colonnes)}, "geom": formes[k]} for k in range(nombre)]


def lire_grille(entete: Path) -> tuple[dict, np.ndarray]:
    """En-tête et grille float32 (lignes du Sud au Nord) d'un fichier du contrat (§ 7.12.1)."""
    e = json.loads(entete.read_text(encoding="utf-8"))
    grille = np.fromfile(entete.with_name(e["fichier"]), "<f4")
    if ((e["type"], e["boutisme"], e["calage"], e["ordre_lignes"])
            != ("float32", "petit", "centre_de_maille", "sud_vers_nord") or grille.size != e["lignes"] * e["colonnes"]):
        raise ValueError(f"{entete} : en-tête ou taille hors contrat (§ 7.12.1)")
    return e, grille.reshape(e["lignes"], e["colonnes"])


def lire_glb(octets, triangles: bool = False, matiere: str | None = None) -> dict[str, np.ndarray]:
    """{nom du nœud: sommets (n, 3) en X, Y, Z du fichier} d'un glTF binaire 2.0, hors nœuds de collision ; avec
    `triangles`, {nom: triangles (n, 3, 3)} ; avec `matiere`, les seules parties du matériau de ce nom. Les sommets
    sont des vues sur `octets` : sur un bytearray, les modifier modifie le fichier (preuve.py)."""
    taille = struct.unpack_from("<I", octets, 12)[0]   # en-tête de 12 octets, puis bloc JSON, puis bloc binaire
    doc, debut = json.loads(bytes(octets[20:20 + taille])), 20 + taille + 8

    def acces(k: int) -> np.ndarray:
        a = doc["accessors"][k]
        vue, genre = doc["bufferViews"][a["bufferView"]], np.dtype({5123: "<u2", 5125: "<u4", 5126: "<f4"}[
            a["componentType"]])
        n = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        return np.ndarray((a["count"], n), genre, octets, debut + vue.get("byteOffset", 0) + a.get("byteOffset", 0),
                          (vue.get("byteStride", n * genre.itemsize), genre.itemsize))

    noeuds = {}
    for noeud in doc["nodes"]:
        if {"translation", "rotation", "scale", "matrix"} & set(noeud):
            raise ValueError(f"nœud {noeud.get('name')} transformé : lecture non prévue")
        if "mesh" not in noeud or noeud["name"].endswith("-colonly"):
            continue
        parties = [acces(q["attributes"]["POSITION"])[acces(q["indices"]).astype(int).reshape(-1, 3)] if triangles
                   else acces(q["attributes"]["POSITION"]) for q in doc["meshes"][noeud["mesh"]]["primitives"]
                   if matiere in (None, doc["materials"][q["material"]]["name"])]
        if parties:
            noeuds[noeud["name"]] = parties[0] if len(parties) == 1 else np.concatenate(parties)
    return noeuds


def convergence(x: float, y: float) -> float:
    """Convergence des méridiens en (x, y), en degrés : cap grille = cap vrai − convergence (§ 7.3.2)."""
    return PROJ.get_factors(*PROJ(x, y, inverse=True)).meridian_convergence


def tourner(points: np.ndarray, x: float, y: float, cap: float) -> np.ndarray:
    """Points (Est, Nord) d'un repère local posés en (x, y) et tournés de `cap` degrés, sens des aiguilles d'une
    montre : le Nord du repère regarde au cap grille `cap` (§ 7.3.3)."""
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap))
    return np.column_stack([x + points[:, 0] * c + points[:, 1] * s, y - points[:, 0] * s + points[:, 1] * c])


def deplacement(a: np.ndarray, b: np.ndarray) -> tuple[float, np.ndarray, float]:
    """Déplacement d'un bloc qui porte les points `a` (n, 2) sur les points `b`, appariés par leur rang de distance
    au centre : rotation en degrés, sens des aiguilles d'une montre ; point fixe ; écart qui reste, en mètres.
    shortcut: des rangs ex æquo (emprise symétrique, un rectangle) faussent l'appariement ; à apparier alors par
    l'ordre du contour."""
    ca, cb = a.mean(0), b.mean(0)
    a, b = (p[np.argsort(np.hypot(*(p - c).T))] for p, c in ((a, ca), (b, cb)))
    tours = np.arctan2(*(b - cb).T) - np.arctan2(*(a - ca).T)   # azimuts : arctan2(Est, Nord)
    angle = math.degrees(math.atan2(np.sin(tours).mean(), np.cos(tours).mean())) % 360.0
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    rotation = np.array([[c, s], [-s, c]])   # celle de `tourner` ; point fixe p : rotation (p − ca) + cb = p
    pivot = np.linalg.lstsq(np.eye(2) - rotation, cb - rotation @ ca, rcond=None)[0]
    return angle, pivot, float(np.hypot(*(tourner(a - ca, *cb, angle) - b).T).max())


def vers_plan(forme):
    """Géométrie WGS84 de la cellule → Lambert Manche, segments densifiés avant projection."""
    return shapely.transform(shapely.segmentize(forme, PAS_DENSIFICATION),
                             lambda c: np.column_stack(PROJ(c[:, 0], c[:, 1])))


def ecart_formes(a, b) -> float:
    """Distance de Hausdorff entre deux formes, contour contre contour pour des surfaces."""
    a, b = (g.boundary if "Polygon" in g.geom_type else g for g in (a, b))
    return float(shapely.hausdorff_distance(a, b))


def meme(a, b) -> bool:
    """Deux valeurs d'attribut égales : nombres à PRECISION près ; une liste S-57 s'écrit en texte (« 6,2,6 ») ou en
    liste ; nul et vide se valent."""
    a, b = ([] if v is None or isinstance(v, str) and v == "" else v.split(",") if isinstance(v, str)
            else list(v) if isinstance(v, (list, tuple, np.ndarray)) else [v] for v in (a, b))

    def egal(x, y):
        try:
            return math.isclose(float(x), float(y), abs_tol=PRECISION)
        except (TypeError, ValueError):
            return str(x) == str(y)
    return len(a) == len(b) and all(map(egal, a, b))


def comparer(attendus: dict, trouves: dict) -> tuple[float, list[str]]:
    """Même jeu d'identifiants et même position, à TOL près : (écart maximal, anomalies).
    attendus {id_monde: objet du maître}, trouves {id_monde: (x, y) ou géométrie}."""
    anomalies = [f"{i} : manquant" for i in sorted(set(attendus) - set(trouves))]
    anomalies += [f"{i} : en trop" for i in sorted(set(trouves) - set(attendus))]
    pire = 0.0
    for i in sorted(set(attendus) & set(trouves)):
        forme = trouves[i] if isinstance(trouves[i], shapely.Geometry) else shapely.Point(trouves[i])
        ecart = ecart_formes(forme, attendus[i]["geom"])
        pire = max(pire, ecart)
        if not ecart < TOL:
            anomalies.append(f"{i} : écart de position {ecart * 100:.1f} cm")
    return pire, anomalies


def controler(zone: str, godot: Path = BUILD / "godot", chemin: Path | None = None) -> list[tuple]:
    """Déroule les contrôles : [(contrôle, « OK » | « ECHEC » | « NON CONTROLE », mesure, anomalies, où un écart se
    corrige, gravité pour un navire qui manœuvre)]. `godot` et `chemin` (le maître) : des copies, pour la preuve."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    zh, pm95 = fiche["niveaux"]["zh"], fiche["niveaux"]["pm95"]
    chemin = chemin or MAITRES / zone / "maitre.gpkg"
    couches = [c for c, _ in pyogrio.list_layers(chemin) if re.fullmatch(r"[A-Z_]{6}_[PLA]", c)]
    objets = [dict(o, couche=c, classe=c[:6]) for c in couches for o in lire_couche(chemin, c)]
    par_id = {o["id_monde"]: o for o in objets}
    balises = {i: o for i, o in par_id.items()
               if o["classe"][:3] in ("BOY", "BCN") or o["classe"] in ("TOPMAR", "LIGHTS")}   # § 7.8.5
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as raster:
        mnt, x0, y0, pas = raster.read(1)[::-1], raster.bounds.left, raster.bounds.bottom, raster.res[0]
    # Zone à données : le contour du patch, où le maître fait foi ; à défaut le rectangle de la zone (§ 7.5.1).
    emprise = fiche["emprise"]
    contour = (shapely.Polygon(emprise["contour"]) if "contour" in emprise
               else shapely.box(emprise["x_min"], emprise["y_min"], emprise["x_max"], emprise["y_max"]))
    cellules = sorted((BUILD / "enc" / "ENC_ROOT").glob(f"*{fiche.get('s57', {}).get('cellule', zone.upper())}.000"))
    derives = BUILD / "derives" / zone / "derives.gpkg"

    def json_livre(nom):
        return json.loads((godot / nom).read_text(encoding="utf-8"))

    @functools.cache
    def tuiles() -> list[dict]:
        return json_livre("tuiles/index.json")["niveaux"][str(COTE)]

    @functools.cache
    def sommets(fichier: str) -> dict[str, np.ndarray]:
        """{id_monde: sommets (n, 3) en x, y Lambert Manche et cote} d'un .glb de toutes les tuiles (§ 7.3.3)."""
        monde = {}
        for t in tuiles():
            if fichier in t["fichiers"]:
                for nom, s in lire_glb((godot / "tuiles" / t["dossier"] / fichier).read_bytes()).items():
                    monde.setdefault(nom, []).append(np.column_stack(
                        (t["i"] * COTE + s[:, 0].astype(float), t["j"] * COTE - s[:, 2].astype(float), s[:, 1])))
        return {nom: np.concatenate(s) for nom, s in monde.items()}

    @functools.cache
    def placements() -> list[tuple]:
        """(placement, tuile, x, y Lambert Manche) de tous les mobilier.json."""
        return [(p, t, t["i"] * COTE + p["position"][0], t["j"] * COTE + p["position"][1])
                for t in tuiles() if "mobilier.json" in t["fichiers"]
                for p in json_livre(f"tuiles/{t['dossier']}/mobilier.json")["placements"]]

    @functools.cache
    def modele_pose(fichier: str, triangles: bool = False, matiere: str | None = None) -> np.ndarray:
        """Corps d'un modèle livré, en (Est, Nord à cap nul, haut) depuis son origine (§ 7.3.3) ; vide s'il n'a rien
        du matériau demandé."""
        corps = lire_glb((godot / fichier).read_bytes(), triangles, matiere).get("corps", np.empty((0, 3, 3)))
        return corps[..., [0, 2, 1]].astype(float) * (1, -1, 1)

    portiques = {"portique_" + q["nom"]: q for q in fiche.get("habillage", {}).get("portiques", ())}

    @functools.cache
    def habilles() -> dict[str, tuple]:
        """{id: (placement, tuile, x, y)} des placements que la fiche déclare ([habillage], § 7.8.1, étape 10), qui
        ne viennent pas du maître : un décor par entrée de [[habillage.decor]], et le mobilier des quais, collé par
        tuile ; un portique par entrée de [habillage].portiques, « portique_<nom> ». Un placement « decor » ou
        « mobilier » que la fiche ne déclare pas n'en est pas."""
        decors = {"decor_" + d["nom"] for d in fiche.get("habillage", {}).get("decor", ())}
        return {p["id_monde"]: (p, t, x, y) for p, t, x, y in placements()
                if p["modele"] == "decor" and p["id_monde"] in decors or p["id_monde"] in portiques or "habillage" in fiche
                and (p["modele"], p["id_monde"]) == ("mobilier", f"mobilier_{t['i']}_{t['j']}")}

    def poses_maitre() -> list[tuple]:
        """Placements à retrouver au maître : tous, hors le bâti collé et ce que la fiche déclare en habillage."""
        return [pose for pose in placements() if pose[0]["modele"] != "bati" and pose[0]["id_monde"] not in habilles()]

    @functools.cache
    def fond() -> tuple[dict, np.ndarray]:
        """Grille physique livrée : en-tête, et profondeur du fond sous le ZH en chaque maille (§ 7.3.4)."""
        e, grille = lire_grille(godot / "bathy" / f"{zone}.json")
        return e, zh - grille.astype(float)

    def maille(e, x, y):
        """Indices (ligne, colonne) de la maille qui contient chaque point."""
        return (np.clip(((np.asarray(y) - e["origine"]["y"]) // e["pas_m"]).astype(int), 0, e["lignes"] - 1),
                np.clip(((np.asarray(x) - e["origine"]["x"]) // e["pas_m"]).astype(int), 0, e["colonnes"] - 1))

    def graver(e, formes, **options):
        """Formes → grille du fond, valeur prise au centre de chaque maille, lignes du Sud au Nord."""
        haut = e["origine"]["y"] + e["lignes"] * e["pas_m"]
        return rasterio.features.rasterize(
            formes, out_shape=(e["lignes"], e["colonnes"]), **options,
            transform=rasterio.transform.from_origin(e["origine"]["x"], haut, e["pas_m"], e["pas_m"]))[::-1]

    @functools.cache
    def cellule() -> dict[str, list[dict]]:
        """{classe: objets} de la cellule relue par GDAL, géométries en Lambert Manche (SOUNDG : laissée en WGS84)."""
        return {c: [dict(o, geom=o["geom"] if c == "SOUNDG" or o["geom"] is None else vers_plan(o["geom"]))
                    for o in lire_couche(cellules[0], c)]
                for c, _ in pyogrio.list_layers(cellules[0]) if c != "DSID"}

    def attributs(livre: dict, attendus: dict) -> list[str]:
        """Attributs d'un fichier du moteur : les champs non nuls du maître, tels quels (§ 7.8.5)."""
        return [f"{i} : attribut {k} {e['attributs'].get(k)} pour {attendus[i].get(k)} au maître"
                for i, e in livre.items() if i in attendus
                for k in sorted({*e["attributs"], *(k for k, v in attendus[i].items()
                                                    if v is not None and k not in HORS_ATTRIBUTS)})
                if not meme(e["attributs"].get(k), attendus[i].get(k))]

    # ---- contrôles ----

    def maitre():
        anomalies = [f"{i} : identifiant porté {n} fois" for i, n in Counter(o["id_monde"] for o in objets).items()
                     if n > 1]
        admis = [*fiche.get("navigation", {}).get("hors_patch", {}), *fiche.get("terre", {}).get("hors_patch", {})]
        zone_donnees, dehors = contour.buffer(TOL), 0   # accrochée au maître à 5 cm (§ 7.8.2)
        for o in objets:
            i, forme = o["id_monde"], o["geom"]
            if not re.fullmatch(f"{fiche['zone']['code']}-{o['classe']}-\\d+", str(i)):
                anomalies.append(f"{i} ({o['couche']}) : identifiant hors format (§ 7.3.7)")
            if forme is None or forme.is_empty or not forme.is_valid:
                anomalies.append(f"{i} : géométrie vide ou invalide")
                continue
            if o["id_support"] is not None and o["id_support"] not in par_id:
                anomalies.append(f"{i} : support {o['id_support']} absent du maître")
            hote = o.get("x3d_dans")   # rien n'est construit pour lui : le modèle d'un autre le représente (§ 7.6.2)
            if hote is not None and (par_id.get(hote, {}).get("x3d_modele") is None or o["x3d_modele"] is not None):
                anomalies.append(f"{i} : x3d_dans {hote} ne désigne pas un objet à modèle, ou l'objet a le sien")
            # Hors du patch : le bâti de tout le rectangle (§ 7.8.1, étape 7) ; sinon l'objet que la fiche admet
            # par l'identifiant de source que cite son SORIND (§ 7.6.5).
            if o["couche"] not in BATI and not forme.covered_by(zone_donnees):
                dehors += 1
                if not any(cle in (o["SORIND"] or "") for cle in admis):
                    anomalies.append(f"{i} : hors du patch, sans admission de la fiche (hors_patch)")
        table = lire_couche(chemin, "ids")
        anomalies += [f"{i} : absent de la table ids" for i in sorted(set(par_id) - {l["id_monde"] for l in table})]
        anomalies += [f"FIDN {f} : attribué {n} fois" for f, n in Counter(l["fidn"] for l in table).items() if n > 1]
        retires = sum(l["id_monde"] not in par_id for l in table)   # jamais réattribués (§ 7.3.7)
        return (f"{len(objets)} objets dans {len(couches)} couches ; {len(table)} FIDN, dont {retires} d'objets "
                f"retirés, gardés ; {dehors} objets hors du patch, admis par la fiche, et le bâti du rectangle"
                ), anomalies

    def monde():
        m = json_livre("monde.json")
        anomalies = [f"monde.json : {cle} diffère de la fiche de zone ou de la région"
                     for cle, livre, attendu in (
                         ("projection", m["projection"]["proj"], REGION["projection"]["proj"]),
                         ("emprise", m["emprise"], fiche["emprise"]),
                         ("niveaux", (m["niveaux"]["zh"], m["niveaux"]["pm95"]), (zh, pm95))) if livre != attendu]
        # Rien d'étranger : tout fichier livré est appelé par un autre (index, placements, catalogue de la banque,
        # en-têtes de grilles) et figure au manifeste avec sa taille et son empreinte (§ 7.12.1).
        appeles = {"monde.json", "manifeste.json", "tuiles/index.json", "balisage.json", "obstacles.json",
                   "banque/catalogue.json", f"bathy/{zone}.json", f"bathy/{zone}.bin",
                   *(f"tuiles/{t['dossier']}/{f}" for t in tuiles() for f in t["fichiers"]),
                   *(p["fichier"] for p, *_ in placements() if "fichier" in p),
                   *(f"banque/{e['chemin']}" for e in json_livre("banque/catalogue.json")["modeles"].values())}
        presents = {f.relative_to(godot).as_posix(): f for f in godot.rglob("*") if f.is_file()}
        anomalies += [f"{f} : appelé, absent" for f in sorted(appeles - set(presents))]
        anomalies += [f"{f} : livré, appelé par aucun fichier du monde" for f in sorted(set(presents) - appeles)]
        # Un modèle livré est celui de la banque, octet pour octet (une grue, livrée à l'échelle, n'y est pas).
        modeles = {f: BANQUE / f.removeprefix("banque/") for f in presents if f.endswith(".glb")}
        modeles = {f: source for f, source in modeles.items() if source.is_file()}
        anomalies += [f"{f} : diffère du modèle de la banque" for f, source in modeles.items()
                      if presents[f].read_bytes() != source.read_bytes()]
        inscrits = json_livre("manifeste.json")["fichiers"] if "manifeste.json" in presents else {}
        anomalies += [f"{f} : au manifeste ou livré, pas les deux"
                      for f in sorted(set(inscrits) ^ set(presents) - {"manifeste.json"})]
        anomalies += [f"{f} : taille ou empreinte différente de celle du manifeste" for f, e in inscrits.items()
                      if f in presents and e != {"taille": len(octets := presents[f].read_bytes()),
                                                 "sha256": hashlib.sha256(octets).hexdigest()}]
        # Version du monde : douze premiers chiffres du SHA-256 de la liste [chemin, sha256] des fichiers, triée,
        # hors monde.json, écrite en JSON indenté d'une espace (en tête de outils/monde_3d/generer.py).
        version = hashlib.sha256(json.dumps(sorted([f, e["sha256"]] for f, e in inscrits.items() if f != "monde.json"),
                                            ensure_ascii=False, indent=1).encode("utf-8")).hexdigest()[:12]
        if not inscrits or not m["version"] == json_livre("manifeste.json")["version"] == version:
            anomalies.append(f"version {m['version']} de monde.json : pas celle du manifeste, ou pas l'empreinte de "
                             f"ses fichiers ({version})")
        return (f"{len(tuiles())} tuiles ; {len(presents)} fichiers livrés, tous appelés et au manifeste, "
                f"{sum(e['taille'] for e in inscrits.values())} octets ; {len(modeles)} modèles, ceux de la banque ; "
                f"version {m['version']}"), anomalies

    def concordance_balisage():
        livre, banque = json_livre("balisage.json")["objets"], json_livre("banque/catalogue.json")["modeles"]
        poses = {p["id_monde"] for p, *_ in placements()}
        pire, anomalies = comparer(balises, {i: (e["x"], e["y"]) for i, e in livre.items()})
        anomalies += attributs(livre, balises)
        anomalies += [f"{nom} : modèle livré, employé par aucune marque"
                      for nom in sorted(set(banque) - {e["modele"] for e in livre.values()})]
        wgs, secteurs = 0.0, 0
        for i, e in livre.items():
            o = balises.get(i, {})
            ecart = math.dist(PROJ(e["lon"], e["lat"]), (e["x"], e["y"]))
            wgs = max(wgs, ecart)
            if not ecart < TOL:
                anomalies.append(f"{i} : lat, lon à {ecart * 100:.1f} cm de x, y")
            if not o:
                continue
            porteur = par_id.get(o["id_support"], o)   # un objet suit l'eau si lui ou son porteur est une bouée
            if (e["support"], e["flottant"]) != (o["id_support"], "BOY" in (o["classe"][:3], porteur["classe"][:3])):
                anomalies.append(f"{i} : support {e['support']}, flottant {e['flottant']} : pas ceux du maître")
            # Modèle de la banque livrée (§ 7.9.1), celui que nomme le maître s'il en nomme un ; aucun pour un feu,
            # ni pour une marque posée comme un remarquable (§ 7.8.4).
            if ((e["modele"] is None) != (e["classe"] == "LIGHTS" or i in poses) or e["modele"] not in (None, *banque)
                    or e["modele"] is not None and o["x3d_modele"] not in (None, e["modele"])):
                anomalies.append(f"{i} : modèle {e['modele']} absent de la banque livrée, autre que celui du maître, "
                                 "ou donné à un feu ou à une marque posée comme un remarquable")
            if "feu" in e:   # § 7.8.5 : secteurs en relèvements vrais, puis grille par la convergence locale
                f, g = e["feu"], convergence(e["x"], e["y"])
                vrai = None if o["SECTR1"] is None else [float(o["SECTR1"]), float(o["SECTR2"])]
                secteurs += vrai is not None
                attendu = {"couleur": o["COLOUR"], "caractere": o["LITCHR"], "categories": o["CATLIT"],
                           "exhibition": o["EXCLIT"], "groupe": o["SIGGRP"], "periode": o["SIGPER"],
                           "portee": o["VALNMR"], "secteur_vrai": vrai,
                           "secteur_grille": vrai and [(v - g) % 360.0 for v in vrai]}
                anomalies += [f"{i} : {cle} du feu {f[cle]} pour {v} attendu" for cle, v in attendu.items()
                              if not meme(f[cle], v)]
                if len(f["sequence"]) != (round(o["SIGPER"] / PAS_FEU) if o["SIGPER"] else 1):
                    anomalies.append(f"{i} : séquence de {len(f['sequence'])} pas pour une période de {o['SIGPER']} s")
        return (f"{len(livre)} objets pour {len(balises)} attendus ; écart maximal {pire * 1000:.2f} mm, lat, lon ↔ "
                f"x, y {wgs * 1000:.2f} mm ; attributs, supports, modèles et {sum('feu' in e for e in livre.values())} "
                f"feux relus, dont {secteurs} à secteur"), anomalies

    def obstacles():
        livre = json_livre("obstacles.json")["objets"]
        attendus = {i: o for i, o in par_id.items() if o["classe"] in OBSTACLES}
        pire, anomalies = comparer(attendus, {i: (e["x"], e["y"]) for i, e in livre.items()})
        # Au-dessus du fond livré : sous lui, la physique ne le toucherait jamais et la carte serait plus profonde
        # que le fond (§ 7.6.4, § 7.10.1).
        e, profondeur = fond()
        hauts = {i: b["cote"] - zh + float(profondeur[maille(e, b["x"], b["y"])])
                 for i, b in livre.items() if b["cote"] is not None}
        anomalies += [f"{i} : {-h:.2f} m sous le fond livré" for i, h in hauts.items() if h < -PRECISION]
        return (f"{len(livre)} obstacles pour {len(attendus)} attendus ; écart maximal {pire * 1000:.2f} mm ; "
                f"attributs relus ; au-dessus du fond livré de {min(hauts.values(), default=0):.2f} à "
                f"{max(hauts.values(), default=0):.2f} m ({max(hauts, key=hauts.get, default=None)})"
                ), anomalies + attributs(livre, attendus)

    def concordance_mobilier():
        banque = json_livre("banque/catalogue.json")["modeles"]
        # Un placement par objet ponctuel qui nomme un modèle hors de la banque de balisage (remarquable) et par
        # grue cotée (§ 7.8.4) ; le bâti collé, un placement par tuile, a son contrôle.
        attendus = {i: o for i, o in par_id.items() if o["x3d_modele"] is not None and o["x3d_modele"] not in banque
                    or o["classe"] == "CRANES" and o["HEIGHT"] is not None}
        poses = poses_maitre()
        pire, anomalies = comparer(attendus, {p["id_monde"]: (x, y) for p, _, x, y in poses})
        anomalies += [f"{i} : placé {n} fois" for i, n in Counter(p["id_monde"] for p, *_ in poses).items() if n > 1]
        caps, hauts = 0.0, []
        for p, t, x, y in poses:
            i, o = p["id_monde"], attendus.get(p["id_monde"])
            if (x // COTE, y // COTE) != (t["i"], t["j"]):
                anomalies.append(f"{i} : dans la tuile {t['dossier']}, hors de sa tuile")
            if o is None or not (godot / p["fichier"]).is_file():
                continue
            # cap grille + convergence = cap vrai du maître, nul pour un objet de révolution (§ 7.6.2)
            cap = abs((p["rotation_deg"] + convergence(x, y) - (o.get("x3d_cap") or 0.0) + 180.0) % 360.0 - 180.0)
            caps = max(caps, cap)
            if not cap < TOL_CAP:
                anomalies.append(f"{i} : cap à {cap:.3f}° de celui du maître")
            # sommet du modèle posé face au plus haut des objets qu'il représente (HEIGHT : sur la PM du coef. 95)
            cimes = [q["HEIGHT"] for q in objets if (q is o or q.get("x3d_dans") == i) and q.get("HEIGHT") is not None]
            ecart = p["cote"] + modele_pose(p["fichier"])[:, 2].max() - max(cimes, default=math.nan) - pm95
            if abs(ecart) > ECART_SOMMET:
                hauts.append(f"{i} {ecart:+.1f} m")
        return (f"{len(poses)} placements pour {len(attendus)} attendus ; écart maximal {pire * 1000:.2f} mm, de cap "
                f"{caps:.1e}° ; sommet du modèle à plus de {ECART_SOMMET:g} m de celui du maître, admis (§ 7.8.4) : "
                f"{', '.join(hauts) or 'aucun'}"), anomalies

    def concordance_ouvrages():
        ouvrages, flottants = sommets("ouvrages.glb"), sommets("flottants.glb")
        dalles = shapely.union_all([o["geom"] for o in objets if o["couche"] == "SLCONS_A"])
        # Un ouvrage 3D par objet qui porte une cote de dessus, par duc-d'Albe, par ponton et par amer sans modèle
        # (§ 7.8.4). La terre d'une jetée ou d'une digue (SLCONS_A) est portée par le nœud de cet ouvrage.
        attendus = {i: o for i, o in par_id.items() if o["couche"] not in BATI and o["x3d_modele"] is None and (
            o["classe"] in ("MORFAC", "PONTON") or o["x3d_hauteur"] is not None and not (
                o["couche"] == "LNDARE_A" and o["geom"].covered_by(dalles))
            or o["classe"] == "LNDMRK" and o.get("x3d_dans") is None and o["HEIGHT"] is not None)}
        livres = {**ouvrages, **flottants}
        # Un pont que generer.py liste comme non construit, avec son motif, est admis (décision d'ETDEL du 15/11/2026 :
        # ponts du sas Quinette) ; tout autre objet manquant est un écart.
        listes = non_construits(lire_maitre(chemin), pm95)
        admis = {i: listes[i] for i in set(attendus) - set(livres) if attendus[i]["classe"] == "BRIDGE" and i in listes}
        anomalies = [f"{i} : manquant" for i in sorted(set(attendus) - set(livres) - set(admis))]
        anomalies += [f"{i} : en trop" for i in sorted(set(livres) - set(attendus))]
        anomalies += [f"{i} : pas dans le bon fichier (un ponton flotte : flottants.glb, § 7.6.6)"
                      for i in livres
                      if (i in flottants) != (i.split("-")[1] == "PONTON") or i in ouvrages and i in flottants]
        pire, largeurs, ponts = 0.0, {}, []
        for i in sorted(set(attendus) & set(livres)):
            o, plan = attendus[i], livres[i][:, :2]
            forme = o["geom"]
            if forme.geom_type == "Point":   # pieu : son axe, milieu de la boîte englobante
                ecart = math.dist((plan.min(0) + plan.max(0)) / 2, (forme.x, forme.y))
            elif o["classe"] == "BRIDGE":
                # Pont de port : mobile, dessiné ouvert et immobile, sans hauteur libre (§ 7.9.2). Son tablier est
                # l'emprise du maître déplacée d'un bloc ; le maître ne dit ni le pivot ni l'angle : ils sont lus ici.
                a, b = shapely.get_coordinates(forme.exterior)[:-1], np.unique(np.round(plan, 3), axis=0)
                if len(a) != len(b):
                    anomalies.append(f"{i} : tablier de {len(b)} sommets pour {len(a)} au maître, non comparable")
                    continue
                angle, pivot, ecart = deplacement(a, b)
                if (shapely.distance(shapely.points(b), forme.exterior).max() < TOL
                        or any(o.get(k) is not None for k in ("VERCLR", "VERCCL", "VERCOP"))):
                    anomalies.append(f"{i} : pont dessiné fermé, ou hauteur libre au maître (§ 7.9.2)")
                ponts.append(f"{i} ouvert, tourné de {angle:.1f}° autour de ({pivot[0]:.1f} ; {pivot[1]:.1f})")
            else:
                # Une ligne construite en volume (ponton, passerelle : jetée de CATSLC 4) : son axe élargi, bouts
                # droits et angles coupés (§ 7.8.4), d'une demi-largeur que le maître ne dit pas, lue ici.
                demi = float(shapely.distance(shapely.points(plan), forme).max())
                if forme.geom_type == "LineString" and demi >= TOL:
                    largeurs.setdefault(round(2 * demi, 2), []).append(i)
                    if not (o["classe"] == "PONTON" or o.get("CATSLC") == 4):
                        anomalies.append(f"{i} : quai construit à {demi:.2f} m de son trait")
                    forme = forme.buffer(demi, cap_style="flat", join_style="bevel")
                # aucun sommet 3D hors de la forme du maître, et chaque sommet du maître a son sommet 3D
                ecart = max(shapely.distance(shapely.points(plan), forme).max(), shapely.distance(
                    shapely.points(shapely.get_coordinates(forme)), shapely.multipoints(plan)).max())
            pire = max(pire, ecart)
            if not ecart < TOL:
                anomalies.append(f"{i} : écart de position {ecart * 100:.1f} cm")
        return (f"{len(livres)} ouvrages 3D pour {len(attendus)} attendus, dont {len(flottants)} flottants ; écart "
                f"maximal en plan {pire * 1000:.2f} mm ; " + " ; ".join(
                    [f"{len(ids)} ligne(s) en volume de {largeur:g} m de large"
                     for largeur, ids in sorted(largeurs.items())] + ponts
                    + [f"{i} non construit, admis, listé par generer.py : {motif}" for i, motif in sorted(admis.items())]
                )), anomalies

    def bati():
        batiments = [o for o in objets if o["couche"] in BATI]
        arbre = shapely.STRtree([o["geom"] for o in batiments])
        faites, anomalies = np.full(len(batiments), -np.inf), []
        rang, par_tuile = {o["id_monde"]: k for k, o in enumerate(batiments)}, {}
        for id_monde, r in json.loads((BUILD / "monde_3d" / zone / "bati.json").read_text(encoding="utf-8")).items():
            if "plages" in r and id_monde in rang:   # registre du bâti construit (generer.py)
                par_tuile.setdefault(tuple(r["tuile"]), []).append((id_monde, r))
        colles = {p["id_monde"]: (p, t) for p, t, *_ in placements() if p["modele"] == "bati"}
        anomalies += [f"{i} : fichier sans placement, ou placement sans fichier" for i in sorted(
            set(colles) ^ {f.stem for f in (godot / "remarquables").glob("bati_*.glb")})]
        for i, (p, t) in colles.items():
            coin = {"fichier": f"remarquables/bati_{t['i']}_{t['j']}.glb", "position": [0.0, 0.0],
                    "rotation_deg": 0.0, "reference_cote": "absolue", "cote": 0.0}
            if any(p[k] != v for k, v in coin.items()):
                anomalies.append(f"{i} : placement hors du coin de sa tuile, tourné ou coté")
            if not (godot / p["fichier"]).is_file():
                continue
            s = modele_pose(p["fichier"], True) + (t["i"] * COTE, t["j"] * COTE, 0.0)   # triangles (n, 3, 3)
            plan = np.unique(s[..., :2].reshape(-1, 2), axis=0)
            hors = ~np.isin(np.arange(len(plan)),
                            arbre.query(shapely.points(plan), predicate="dwithin", distance=TOL)[0])
            if hors.any():
                anomalies.append(f"{i} : {int(hors.sum())} sommets hors de toute emprise du maître, vers "
                                 f"({plan[hors][0][0]:.1f} ; {plan[hors][0][1]:.1f})")
            # Chaque bâtiment : ses sommets, que le registre de generer.py situe dans le fichier (plages par matériau),
            # tous dans sa propre emprise ; faîtage au plus haut d'eux. L'attribution par les toits d'avant donnait,
            # entre deux emprises mitoyennes, le haut du mur du voisin (PDM-BUISGL-8282 sous PDM-BUISGL-8749).
            for id_monde, r in par_tuile.get((t["i"], t["j"]), ()):
                k, o = rang[id_monde], batiments[rang[id_monde]]
                propres = np.concatenate([modele_pose(p["fichier"], False, nom)[v:v + n] for nom, (v, n, *_)
                                          in r["plages"].items()]) + (t["i"] * COTE, t["j"] * COTE, 0.0)
                if not len(propres) or shapely.distance(shapely.points(propres[:, :2]), o["geom"]).max() >= TOL:
                    anomalies.append(f"{id_monde} : sommets du registre hors de son emprise, ou aucun, dans {i}")
                    continue
                faites[k] = propres[:, 2].max()
                if not abs(faites[k] - o["HEIGHT"] - pm95) < TOL:   # HEIGHT : sur la PM du coefficient 95 (§ 7.3.4)
                    anomalies.append(f"{id_monde} : faîtage à {faites[k]:.2f} m dans {i}, {o['HEIGHT'] + pm95:.2f} m "
                                     "au maître")
        # Emprise au sol de chaque remarquable posé : ses triangles vus de dessus, réunis (§ 7.8.4).
        emprises = []
        for p, _, x, y in poses_maitre():
            if (godot / p["fichier"]).is_file():
                faces = shapely.polygons(modele_pose(p["fichier"], True)[..., :2])
                emprises.append(shapely.transform(shapely.union_all(faces[shapely.area(faces) > 1e-4]),
                                                  lambda q: tourner(q, x, y, p["rotation_deg"])))
        construits = np.isfinite(faites)
        ecart = np.abs(faites - [o["HEIGHT"] + pm95 for o in batiments])[construits].max(initial=0.0)
        motifs, sur_carte = Counter(), Counter()
        for k in np.nonzero(~construits)[0]:   # non construit : il faut un motif du § 7.8.4
            o, forme = batiments[k], batiments[k]["geom"]
            (l0, c0), (l1, c1) = (np.clip(((np.array(q) - (y0, x0)) // pas).astype(int) + d, 0, None)
                                  for q, d in ((forme.bounds[1::-1], -1), (forme.bounds[:1:-1], 2)))
            sol = float(mnt[l0:l1, c0:c1].max(initial=-math.inf))
            if forme.area < SEUIL_BATI:
                motif = f"de moins de {SEUIL_BATI:g} m²"
            elif any(g.intersects(forme) and forme.intersection(g).area > forme.area / 2 for g in emprises):
                motif = "portés par le modèle d'un remarquable"
            else:
                faite = o["HEIGHT"] + pm95
                motif = "au faîtage sous le terrain (écart)" if faite <= sol else "sans motif (écart)"
                anomalies.append(f"{o['id_monde']} : non construit, faîtage du maître à {faite:.2f} m, " + (
                    f"sous le terrain du MNT maître ({sol:.2f} m)" if faite <= sol else "sans motif"))
            motifs[motif] += 1
            sur_carte[motif] += forme.covered_by(contour)   # dans la zone à données : la carte le montre
        return (f"{len(colles)} fichiers ; {int(construits.sum())} bâtiments et réservoirs construits sur "
                f"{len(batiments)}, tous leurs sommets dans une emprise du maître, faîtage à sa cote (écart maximal "
                f"{ecart * 1000:.2f} mm) ; non construits : " + ", ".join(
                    f"{n} {motif}, dont {sur_carte[motif]} sur la carte" for motif, n in sorted(motifs.items()))
                ), anomalies

    def habillage():
        terre = shapely.union_all([o["geom"] for o in objets if o["couche"] in ("LNDARE_A", "SLCONS_A")])
        banque = json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))
        decors = {"decor_" + d["nom"]: d for d in fiche.get("habillage", {}).get("decor", ())}
        anomalies = [f"{i} : déclaré par la fiche, non posé" for i in sorted(set(decors) - set(habilles()))]
        anomalies += [f"{i} : déclaré par la fiche, non posé" for i in sorted(set(portiques) - set(habilles()))]
        anomalies += [f"{i} : posé {n} fois" for i, n in Counter(p["id_monde"] for p, *_ in placements()).items()
                      if n > 1 and i in portiques]
        nombre = Counter()
        for i, (p, t, x, y) in habilles().items():
            if i in portiques:   # modèle de la banque à la place, au cap et au modèle de la fiche, pied au sol du monde
                q, l, c = portiques[i], int((y - y0) // pas), int((x - x0) // pas)
                autour = mnt[max(l - 1, 0):l + 2, max(c - 1, 0):c + 2]   # sol : entre les cotes des neuf mailles
                nombre["portiques"] += 1
                if (i in par_id or not math.dist((x, y), q["position"]) < TOL
                        or not abs((p["rotation_deg"] - q["cap"] + 180.0) % 360.0 - 180.0) < TOL_CAP
                        or (p["modele"], p["fichier"], p["reference_cote"], p["collision"])
                        != (q["modele"], f"remarquables/{q['modele']}.glb", "sol", False)
                        or not autour.min() - TOL <= p["cote"] <= autour.max() + TOL):
                    anomalies.append(f"{i} : objet du maître, ou pas à la place, au cap ou au modèle que la fiche lui "
                                     "donne, hors du sol ou à collision")
                continue
            # posé comme le bâti collé : un décor à l'origine que dit la fiche, le mobilier au coin de sa tuile ;
            # cap 0, cote 0, sans collision (§ 7.8.4) ; jamais un objet du maître
            origine = decors[i]["origine"] if i in decors else (t["i"] * COTE, t["j"] * COTE)
            voulu = {"fichier": f"remarquables/{i}.glb", "rotation_deg": 0.0, "reference_cote": "absolue", "cote": 0.0,
                     "collision": False}
            if i in par_id or not math.dist((x, y), origine) < TOL or any(p[k] != v for k, v in voulu.items()):
                anomalies.append(f"{i} : objet du maître, ou pas à la place que la fiche lui donne, tourné, coté ou "
                                 "à collision")
            if not (godot / p["fichier"]).is_file():
                continue
            if i in decors:   # ses pavés : ceux de la fiche, chacun à sa place, entre son dessous et son dessus
                corps = modele_pose(p["fichier"]) + (x, y, 0.0)
                paves = [shapely.LineString([q["axe"][:2], q["axe"][2:]]).buffer(q["largeur"] / 2, cap_style="flat")
                         for q in decors[i]["paves"]]
                cotes = [z for q in decors[i]["paves"] for z in (*q["dessus"], *q["dessous"])]
                ecart = max(shapely.distance(shapely.points(corps[:, :2]), shapely.union_all(paves)).max(),
                            shapely.distance(shapely.points(shapely.get_coordinates(paves)),
                                             shapely.multipoints(corps[:, :2])).max(),
                            abs(corps[:, 2].min() - min(cotes)), abs(corps[:, 2].max() - max(cotes)))
                nombre["pavés de décor"] += len(paves)
                if not ecart < TOL:
                    anomalies.append(f"{i} : à {ecart * 100:.1f} cm des pavés de la fiche")
                continue
            # Mobilier : des boîtes de la banque portuaire, par matériau. Un bollard est à terre, tous ses sommets
            # sur une terre ou un ouvrage du maître ; une défense est devant un parement ou un duc-d'Albe, son
            # centre hors des terres.
            parties = {m: modele_pose(p["fichier"], True, "mobilier_" + m).reshape(-1, 3 * banque[m]["triangles"], 3)
                       + (x, y, 0.0) for m in ("bollard", "defense")}
            if sum(map(np.size, parties.values())) != modele_pose(p["fichier"], True).size:
                anomalies.append(f"{i} : autre chose que des bollards et des défenses entiers")
            a_l_eau = int((shapely.distance(shapely.points(parties["bollard"][..., :2]), terre) > 0).any(axis=1).sum())
            a_terre = int(shapely.contains_xy(terre, *parties["defense"][..., :2].mean(axis=1).T).sum())
            nombre["bollards"] += len(parties["bollard"])
            nombre["défenses"] += len(parties["defense"])
            if a_l_eau or a_terre:
                anomalies.append(f"{i} : {a_l_eau} bollard(s) hors des terres, {a_terre} défense(s) à terre")
        return (f"{len(habilles())} placements que la fiche déclare, aucun n'est un objet du maître : {len(decors)} "
                f"décor(s), {len(habilles()) - len((set(decors) | set(portiques)) & set(habilles()))} fichier(s) de "
                "mobilier des quais ; "
                + ", ".join(f"{n} {quoi}" for quoi, n in nombre.items())
                + " ; bollards à terre, défenses hors des terres"), anomalies

    def concordance_cellule():
        if not cellules:
            return "aucune cellule de la zone dans build/enc/ENC_ROOT", None
        fidn = {l["id_monde"]: l["fidn"] for l in lire_couche(chemin, "ids")}
        du_maitre = {(o["classe"], fidn.get(i)): i for i, o in par_id.items()}
        # Hors de la cellule : le bâti qui n'est pas tout entier dans la zone à données (§ 7.8.1, étape 7) ; un
        # réflecteur radar, qui n'est pas un objet mais CONRAD = 3 sur la structure qui le porte (§ 7.8.3).
        attendus = {i: o for i, o in par_id.items()
                    if o["classe"] != "RADRFL" and not (o["couche"] in BATI and not o["geom"].covered_by(contour))}
        reflecteurs = {o["id_support"] for o in objets if o["classe"] == "RADRFL"}
        trouves, anomalies, relus = {}, [], 0
        for classe, lus in cellule().items():
            for o in lus if classe not in DERIVES else ():
                i = du_maitre.get((classe, o["FIDN"]))
                if i is None:
                    anomalies.append(f"{classe} FIDN {o['FIDN']} : en trop, absent du maître")
                    continue
                trouves[i] = o["geom"]
                for k, v in par_id[i].items():   # attributs S-57 ; SCAMIN se calcule à l'export (§ 7.8.3)
                    if re.fullmatch(r"[A-Z0-9]{6}", k) and k in o and k != "SCAMIN":
                        relus += 1
                        if not meme(o[k], 3 if k == "CONRAD" and i in reflecteurs else v):
                            anomalies.append(f"{i} : {k} {o[k]} dans la cellule, {v} au maître")
        pire, ecarts = comparer(attendus, trouves)
        noms = Counter(o["LNAM"] for lus in cellule().values() for o in lus)
        anomalies += ecarts + [f"LNAM {n} : porté par {k} objets" for n, k in noms.items() if k > 1]
        # Groupe 1 : chaque centre de maille de la grille du fond couvert une fois et une seule dans la zone à
        # données, jamais au-dehors (§ 7.10.1) ; la zone à données de la cellule (M_COVR, CATCOV 1) est le contour.
        e, _ = fond()
        surfaces = [(o["geom"], 1) for c in GROUPE_1 for o in cellule().get(c, ()) if "Polygon" in o["geom"].geom_type]
        couvert = graver(e, surfaces, dtype="uint8", merge_alg=rasterio.features.MergeAlg.add)
        dedans = graver(e, [(contour, 1)], dtype="uint8") == 1
        # Un centre de maille à moins de TOL du contour n'est jugé ni dedans ni dehors : la zone à données de la
        # cellule (M_COVR, couverte par le groupe 1) peut s'en écarter de TOL (contrôle suivant), et le contour passe
        # par des centres de mailles (à Port 2000, 8 mailles à moins de 6 mm de M_COVR, de part et d'autre).
        sur_bord = graver(e, [(contour.boundary.buffer(TOL), 1)], dtype="uint8") == 1
        if (couvert > 1).any() or (couvert[dedans & ~sur_bord] == 0).any() or couvert[~dedans & ~sur_bord].any():
            anomalies.append(f"groupe 1 : {int((couvert[dedans & ~sur_bord] == 0).sum())} mailles non couvertes, "
                             f"{int((couvert > 1).sum())} couvertes plusieurs fois, "
                             f"{int((couvert[~dedans & ~sur_bord] > 0).sum())} couvertes hors de la zone à données")
        donnees = shapely.union_all([o["geom"] for o in cellule().get("M_COVR", ()) if o["CATCOV"] == 1])
        bord = ecart_formes(donnees, contour) if not donnees.is_empty else math.inf
        if not bord < TOL:
            anomalies.append(f"M_COVR : zone à données à {bord * 100:.1f} cm du contour du patch")
        # Dérivés cartographiques (§ 7.8.2) : chacun dans la cellule, à sa place et à sa valeur, et eux seuls.
        for classe, couche, champs in (("DEPARE", "DEPARE_A", ("DRVAL1", "DRVAL2")),
                                       ("DEPCNT", "DEPCNT_L", ("VALDCO",)),
                                       ("SOUNDG", "SOUNDG_P", ("sonde",))) if derives.is_file() else ():
            lus, tires = cellule().get(classe, []), lire_couche(derives, couche)
            if classe == "SOUNDG":   # une sonde par point de la cellule, sa profondeur en troisième coordonnée
                lus = [{"geom": shapely.Point(PROJ(x, y)), "sonde": z} for o in lus
                       for x, y, z in shapely.get_coordinates(o["geom"], include_z=True)]
            arbre = shapely.STRtree([o["geom"] for o in lus])
            seuls = sum(not any(ecart_formes(lus[k]["geom"], d["geom"]) < TOL
                                and all(meme(lus[k][c], d[c]) for c in champs)
                                for k in arbre.query(d["geom"], predicate="dwithin", distance=TOL)) for d in tires)
            if seuls or len(lus) != len(tires):
                anomalies.append(f"{classe} : {len(lus)} dans la cellule pour {len(tires)} dérivés, dont {seuls} que "
                                 "la cellule ne porte pas tels quels")
        return (f"{cellules[0].name} relue par GDAL : {sum(map(len, cellule().values()))} objets, dont {len(trouves)} "
                f"du maître pour {len(attendus)} attendus ({len(par_id) - len(attendus)} hors cellule : bâti hors de "
                f"la zone à données, réflecteurs) ; écart maximal {pire * 1000:.2f} mm ; {relus} attributs relus ; "
                f"groupe 1 sur {int(dedans.sum())} mailles ({int(sur_bord.sum())} à moins de {TOL * 100:.0f} cm du "
                f"contour, non jugées) ; M_COVR à {bord * 1000:.0f} mm du contour ; zones de "
                "profondeur, isobathes et sondes : celles des dérivés"), anomalies

    def fonds():
        anomalies, mailles = [], 0
        e, grille = lire_grille(godot / "bathy" / f"{zone}.json")
        if (e["origine"]["x"], e["origine"]["y"], e["pas_m"]) != (x0, y0, pas) or grille.shape != mnt.shape:
            anomalies.append("bathy : origine, pas ou dimensions différents du MNT maître")
        elif (n := int((grille != mnt).sum())):
            anomalies.append(f"bathy : {n} mailles différentes du MNT maître, jusqu'à {abs(grille - mnt).max():.3f} m")
        for t in tuiles():
            e, grille = lire_grille(godot / "tuiles" / t["dossier"] / "altitude.json")
            ligne, colonne = round((t["j"] * COTE - y0) / pas), round((t["i"] * COTE - x0) / pas)
            reference = mnt[ligne:ligne + e["lignes"], colonne:colonne + e["colonnes"]]
            mailles += grille.size
            if (e["origine"], e["pas_m"]) != ({"x": t["i"] * COTE, "y": t["j"] * COTE}, pas) \
                    or grille.shape != reference.shape or e["lignes"] * pas != COTE:
                anomalies.append(f"tuile {t['dossier']} : origine, pas ou dimensions hors du MNT maître")
            elif (n := int((grille != reference).sum())):
                anomalies.append(f"tuile {t['dossier']} : {n} mailles différentes du MNT maître, jusqu'à "
                                 f"{abs(grille - reference).max():.3f} m")
        # Une tuile absente de l'index est une tuile de mer, sans 3D (§ 7.5.2) : rien n'y dépasse le niveau moyen.
        presentes = {(t["i"], t["j"]) for t in tuiles()}
        cote = round(COTE / pas)
        absentes = [(i, j) for j in range(mnt.shape[0] // cote) for i in range(mnt.shape[1] // cote)
                    if (i + round(x0 / COTE), j + round(y0 / COTE)) not in presentes]
        anomalies += [f"tuile {i + round(x0 / COTE)}_{j + round(y0 / COTE)} : absente alors que le MNT y émerge"
                      for i, j in absentes if mnt[j * cote:(j + 1) * cote, i * cote:(i + 1) * cote].max() >= 0]
        return (f"grille physique ({mnt.size} mailles) et {len(tuiles())} grilles d'altitude ({mailles} mailles) "
                f"égales au MNT maître, écart toléré nul ; {len(absentes)} tuiles de mer sans 3D"), anomalies

    def carte_fond():
        e, profondeur = fond()
        # Un point d'isobathe se juge sur la plus profonde des neuf mailles autour de lui (choix de recette) : une
        # isobathe borde le profond, et finit sur l'arête d'un ouvrage, dans une maille dont le centre est à terre.
        bord = np.pad(profondeur, 1, mode="edge")
        autour = np.max([bord[l:l + profondeur.shape[0], c:c + profondeur.shape[1]]
                         for l in range(3) for c in range(3)], axis=0)
        anomalies, mesures = [], []

        def controle(nom, zones, sondes, isobathes, limite=0.0):
            """zones [(surface, DRVAL1)] ; sondes et points d'isobathe (n, 3) : x, y, profondeur portée ; un centre de
            maille à moins de `limite` d'une limite de zone n'est pas jugé."""
            # la plus profonde gravée en dernier : c'est elle que garde une maille couverte deux fois
            carte = graver(e, sorted(zones, key=lambda z: z[1]), fill=np.nan, dtype="float64")
            pres = np.zeros(carte.shape, bool)
            if limite:
                pres = graver(e, [(z.boundary.buffer(limite), 1) for z, _ in zones], dtype="uint8") == 1
                carte[pres] = np.nan
            if (n := int((carte > profondeur + PRECISION).sum())):
                anomalies.append(f"{nom} : DRVAL1 plus profond que le fond sur {n} mailles, jusqu'à "
                                 f"{np.nanmax(carte - profondeur):.2f} m")
            for quoi, points, sous in (("sondes", sondes, profondeur), ("points d'isobathe", isobathes, autour)):
                exces = points[:, 2] - sous[maille(e, points[:, 0], points[:, 1])]
                if (n := int((exces > PRECISION).sum())):
                    k = int(exces.argmax())
                    anomalies.append(f"{nom} : {n} {quoi} plus profonds que le fond, jusqu'à {exces[k]:.2f} m en "
                                     f"x = {points[k, 0]:.1f}, y = {points[k, 1]:.1f}")
            au_pied = int((isobathes[:, 2] - profondeur[maille(e, isobathes[:, 0], isobathes[:, 1])] > PRECISION).sum())
            mesures.append(f"{nom} : {int(np.isfinite(carte).sum())} mailles de {len(zones)} zones" + (
                f" ({int(np.sum(pres))} à moins de {limite * 1000:.1f} mm d'une limite, non jugées)" if limite else "")
                + f", {len(sondes)} "
                           f"sondes, {len(isobathes)} points d'isobathe dont {au_pied} jugés sur une maille voisine")

        def semer(lignes):
            """Points (x, y, VALDCO) pris tous les demi-pas de la grille le long des isobathes."""
            return np.vstack([np.column_stack((c := shapely.get_coordinates(
                shapely.segmentize(o["geom"], e["pas_m"] / 2)), np.full(len(c), o["VALDCO"])))
                for o in lignes] + [np.empty((0, 3))])

        dragages = [(o["geom"], o["DRVAL1"]) for o in objets if o["classe"] == "DRGARE" and o["DRVAL1"] is not None]
        if derives.is_file():
            controle("dérivés", dragages + [(o["geom"], o["DRVAL1"]) for o in lire_couche(derives, "DEPARE_A")],
                     np.array([(o["geom"].x, o["geom"].y, o["sonde"])
                               for o in lire_couche(derives, "SOUNDG_P")]).reshape(-1, 3),
                     semer(lire_couche(derives, "DEPCNT_L")))
        if cellules:
            sondes = [np.column_stack((*PROJ(c[:, 0], c[:, 1]), c[:, 2])) for o in cellule().get("SOUNDG", ())
                      for c in [shapely.get_coordinates(o["geom"], include_z=True)]]
            controle("cellule", [(o["geom"], o["DRVAL1"]) for c in ("DEPARE", "DRGARE") for o in cellule().get(c, ())
                                 if o["DRVAL1"] is not None],
                     np.vstack(sondes + [np.empty((0, 3))]), semer(cellule().get("DEPCNT", ())), UNITE_S57)
        if not mesures:
            return "ni dérivés cartographiques ni cellule", None
        return " ; ".join(mesures) + " ; aucune violation tolérée", anomalies

    def bouees():
        e, profondeur = fond()
        terre = shapely.union_all([o["geom"] for o in objets if o["couche"] in ("LNDARE_A", "SLCONS_A")])
        livre = {i: b for i, b in json_livre("balisage.json")["objets"].items() if b["classe"].startswith("BOY")}
        anomalies, mini = [], math.inf
        for i, b in livre.items():
            # ESTIME (choix de recette) : « en eau » = fond sous le ZH, la bouée flotte à toute hauteur de marée.
            eau = float(profondeur[maille(e, b["x"], b["y"])])
            mini = min(mini, eau)
            if shapely.distance(shapely.Point(b["x"], b["y"]), terre) == 0:
                anomalies.append(f"{i} : sur la terre ou dans un ouvrage")
            elif not eau > 0:
                anomalies.append(f"{i} : fond à {-eau:.2f} m au-dessus du ZH, pas en eau")
        return f"{len(livre)} bouées de balisage.json ; fond le moins profond à {mini:.2f} m sous le ZH", anomalies

    def marques_fixes():
        portes = [o for o in objets if o["id_support"] in par_id]
        ecarts = {o["id_monde"]: float(shapely.distance(o["geom"], par_id[o["id_support"]]["geom"])) for o in portes}
        return (f"{len(portes)} objets portés ; distance maximale au support {max(ecarts.values(), default=0):.2f} m",
                [f"{i} : à {d:.1f} m de son support" for i, d in ecarts.items() if not d < ACCROCHAGE])

    def cotes():
        dessus = {i: float(s[:, 2].max()) for i, s in sommets("ouvrages.glb").items()}
        banque, balisage = json_livre("banque/catalogue.json")["modeles"], json_livre("balisage.json")["objets"]
        anomalies, nombre, sous = [], Counter(), []
        # Un modèle n'a qu'un nœud « feu » (§ 7.12.1) : sur un support à plusieurs feux, il est au plus haut foyer,
        # comme le pose donnees_moteur.py ; les autres feux sont listés.
        plus_haut = {}
        for b in balisage.values():
            if "feu" in b and b["feu"]["cote_foyer"] is not None:
                plus_haut[b["support"]] = max(b["feu"]["cote_foyer"], plus_haut.get(b["support"], -math.inf))

        def comparer_cote(quoi, texte, cote, attendue):
            nombre[quoi] += 1
            if cote is None or not abs(cote - attendue) <= TOL:
                anomalies.append(f"{texte} : {cote} m pour {attendue} m attendus")

        for i, haut in dessus.items():
            o = par_id.get(i, {})
            if o.get("x3d_hauteur") is not None:
                comparer_cote("dessus d'ouvrages", f"{i} : dessus du .glb", haut, o["x3d_hauteur"])
            elif o.get("classe") == "LNDMRK":   # fût d'un amer sans modèle, à son sommet (§ 7.8.4)
                comparer_cote("fûts d'amers", f"{i} : sommet du .glb", haut, o["HEIGHT"] + pm95)
            else:
                nombre["têtes de ducs-d'Albe sans cote au maître, non comparées"] += 1
        for i, b in balisage.items():
            if "feu" in b and par_id.get(i, {}).get("HEIGHT") is not None and not b["flottant"]:
                comparer_cote("foyers", f"{i} : cote du foyer", b["feu"]["cote_foyer"], par_id[i]["HEIGHT"] + pm95)
            # Marque posée comme un remarquable : sa cote est le dessus de son support (§ 7.8.4). Balise à modèle :
            # son pied, enfoncé pour que le nœud « feu » du modèle soit au foyer du feu qu'elle porte (§ 7.12.1).
            if b["modele"] is None and b["classe"] != "LIGHTS" and b["support"] in dessus:
                comparer_cote("marques posées comme un remarquable", f"{i} : cote dans balisage.json", b["cote"],
                              dessus[b["support"]])
            foyer = balisage.get(b["support"], {})
            if "feu" in b and b["feu"]["cote_foyer"] is not None and foyer.get("cote") is not None \
                    and foyer["modele"] in banque:
                if b["feu"]["cote_foyer"] < plus_haut[b["support"]]:   # autre feu du support : listé, admis
                    sous.append(f"{i} {b['feu']['cote_foyer'] - plus_haut[b['support']]:+.2f} m ({b['support']})")
                    continue
                comparer_cote("nœuds « feu » des balises", f"{i} : foyer", b["feu"]["cote_foyer"],
                              foyer["cote"] + banque[foyer["modele"]]["noeuds"]["feu"])
        modeles = json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))
        for p, _, x, y in poses_maitre():
            for i, b in balisage.items():   # feu porté par un modèle posé : foyer sous son sommet
                if b["support"] == p["id_monde"] and "feu" in b and b["feu"]["cote_foyer"] is not None:
                    nombre["foyers sous le sommet du modèle qui les porte"] += 1
                    if not b["feu"]["cote_foyer"] < (sommet := p["cote"] + modele_pose(p["fichier"])[:, 2].max()):
                        anomalies.append(f"{i} : foyer à {b['feu']['cote_foyer']} m, au-dessus de {p['id_monde']} "
                                         f"({sommet:.2f} m)")
            if p["reference_cote"] == "sol":   # sol du monde au point : entre les cotes des neuf mailles autour
                l, c = int((y - y0) // pas), int((x - x0) // pas)
                autour = mnt[max(l - 1, 0):l + 2, max(c - 1, 0):c + 2]
                comparer_cote("pieds au sol", f"{p['id_monde']} : pied", p["cote"],
                              float(np.clip(p["cote"], autour.min(), autour.max())))
            else:   # origine que la fiche du modèle met ailleurs qu'au sol, ramenée au niveau moyen (§ 7.8.4)
                comparer_cote("pieds à la cote de leur fiche", f"{p['id_monde']} : pied", p["cote"], modeles.get(
                    p["modele"], {}).get("charte", {}).get("origine_ign69_m", math.nan) - fiche["niveaux"]["nm_ign69"])
        for i, b in json_livre("obstacles.json")["objets"].items():   # sonde sous le ZH → cote (§ 7.3.4)
            if par_id.get(i, {}).get("VALSOU") is not None:
                comparer_cote("obstacles", f"{i} : cote dans obstacles.json", b["cote"], zh - par_id[i]["VALSOU"])
        # À plat dans la grille physique : une plate-forme à sa cote, un fond dragué à sa profondeur (§ 7.6.4) ; une
        # cale (CATSLC 12 ou 13, § 7.6.3) est en pente.
        e, profondeur = fond()
        for o in objets:
            attendue = (zh - o["DRVAL1"] if o["classe"] == "DRGARE" and o["DRVAL1"] is not None else o["x3d_hauteur"]
                        if o["couche"] in ("LNDARE_A", "SLCONS_A") and o.get("CATSLC") not in (12, 13) else None)
            ici = profondeur[graver(e, [(o["geom"], 1)], dtype="uint8") == 1] if attendue is not None else np.empty(0)
            nombre["mailles de plates-formes et de fonds dragués"] += ici.size
            if ici.size and not np.abs(zh - ici - attendue).max() <= TOL:
                anomalies.append(f"{o['id_monde']} : grille physique à {np.abs(zh - ici - attendue).max():.2f} m de "
                                 f"sa cote ({attendue:.2f} m) sur son emprise")
        # Deux dires du même sommet d'une marque fixe : HEIGHT, et VERLEN sur le dessus de son support. Listé, non
        # refusé : la référence de la hauteur des balises de la source est une question ouverte (§ 7.6.5).
        cimes = [f"{i} {o['HEIGHT'] + pm95 - dessus[o['id_support']] - o['VERLEN']:+.1f} m" for i, o in balises.items()
                 if o.get("HEIGHT") is not None and o.get("VERLEN") is not None and o["id_support"] in dessus]
        return (", ".join(f"{n} {quoi}" for quoi, n in nombre.items()) + f" ; tolérance {TOL * 100:.0f} cm ; HEIGHT "
                f"d'une marque fixe face au dessus de son support + VERLEN, listé : {', '.join(cimes) or 'aucune'} ; "
                f"feu sous le plus haut de son support (nœud « feu » au plus haut), admis : {', '.join(sous) or 'aucun'}"
                ), anomalies

    def journal():
        marques = [o for o in objets if o["ecart"]]
        return f"{len(marques)} écarts marqués sur {len(objets)} objets", (
            [f"{o['id_monde']} : écart sans motif" for o in marques if not o["ecart_motif"]]
            + [f"{o['id_monde']} : motif sans écart" for o in objets if o["ecart_motif"] and not o["ecart"]])

    etape = "le maître (outil de son étape, fiche de zone)"
    resultats = []
    for nom, controle, correction, gravite in (
            ("Maître : géométries, identifiants, supports, objets hors du patch", maitre, etape,
             "selon l'objet : un identifiant ou un support faux casse la concordance de toute la chaîne"),
            ("Monde livré : monde.json, index, fichiers, manifeste", monde,
             "outils/monde_3d (generer.py, donnees_moteur.py), puis régénérer",
             "moyenne : chargement et version du monde faussés, positions intactes"),
            ("Concordance maître ↔ balisage.json : positions, attributs, modèles, feux", concordance_balisage,
             "outils/monde_3d/donnees_moteur.py, sinon " + etape, "forte : aide à la navigation déplacée ou feu faux"),
            ("Obstacles du maître dans obstacles.json", obstacles, "outils/monde_3d/donnees_moteur.py",
             "forte : danger que la physique ne teste pas"),
            ("Concordance maître ↔ mobilier.json et remarquables : place, cap", concordance_mobilier,
             "outils/monde_3d/generer.py, sinon " + etape,
             "moyenne : amer relevé à une position ou sous un aspect faux"),
            ("Concordance maître ↔ ouvrages.glb et flottants.glb", concordance_ouvrages,
             "outils/monde_3d (generer.py, construire_blender.py), sinon " + etape,
             "forte : quai, digue, duc-d'Albe ou ponton que le navire longe, accoste ou touche"),
            ("Habillage ↔ fiche de zone : décor et mobilier des quais", habillage,
             "outils/monde_3d/decor.py, sinon la fiche de zone ([habillage])",
             "faible : sans collision, hors du moteur ; moyenne si un bollard ou une défense trompe à l'accostage"),
            ("Bâti collé ↔ maître", bati,
             "outils/monde_3d/bati.py ; hauteur ou exclusion : fiche de zone ([terre.bati])",
             "faible : décor à terre, sans effet sur la manœuvre ; moyenne s'il se voit du chenal"),
            ("Concordance maître ↔ cellule S-57 : objets, positions, attributs, groupe 1", concordance_cellule,
             "outils/monde_s57 (derives.py, exporteur.py), sinon " + etape,
             "forte : la carte ne décrit plus le monde simulé"),
            ("Fonds : grilles égales au MNT maître", fonds, "outils/monde_3d (generer.py, donnees_moteur.py)",
             "forte : la physique et le sondeur lisent ce fond"),
            ("Fonds : profondeur de la carte ≤ profondeur du fond", carte_fond,
             "outils/monde_s57 (derives.py ; fonds.py pour le MNT maître)",
             "forte : la carte annonce plus d'eau qu'il n'y en a"),
            ("Bouées en eau", bouees, etape, "forte : bouée à terre ou sur un fond qui découvre"),
            ("Marques fixes à moins de 20 m de leur support", marques_fixes, etape,
             "moyenne : marque détachée de l'ouvrage qui la porte"),
            ("Cotes", cotes, "le maître (x3d_hauteur, HEIGHT, VALSOU), sinon l'outil qui a écrit la sortie",
             "forte pour un quai, un obstacle ou un foyer ; faible pour le pied d'un modèle"),
            ("Journal des écarts : drapeau et motif", journal, etape, "nulle : traçabilité")):
        try:
            mesure, anomalies = controle()
        except Exception as erreur:   # un fichier illisible ou hors format est un échec du contrôle, pas de la recette
            mesure, anomalies = "contrôle interrompu", [f"{type(erreur).__name__} : {erreur}"]
        resultats.append((nom, "NON CONTROLE" if anomalies is None else "ECHEC" if anomalies else "OK", mesure,
                          anomalies or [], correction, gravite))
    return resultats


def ecrire(zone: str, resultats) -> Path:
    """Journal des écarts (§ 7.11.4) et rapport dans build/recette/<zone>/."""
    sortie = BUILD / "recette" / zone
    sortie.mkdir(parents=True, exist_ok=True)
    chemin = MAITRES / zone / "maitre.gpkg"
    champs = ("nature", "controle", "id_monde", "couche", "OBJNAM", "ecart", "correction", "gravite", "SORIND",
              "SORDAT")
    du_maitre = {o["id_monde"]: {**o, "couche": couche} for couche, _ in pyogrio.list_layers(chemin)
                 if re.fullmatch(r"[A-Z_]{6}_[PLA]", couche) for o in lire_couche(chemin, couche)}
    # UTF-8 avec marque d'ordre et point-virgule : s'ouvre tel quel dans un tableur en français
    with open(sortie / "journal_ecarts.csv", "w", newline="", encoding="utf-8-sig") as fichier:
        journal = csv.DictWriter(fichier, champs, delimiter=";", extrasaction="ignore")
        journal.writeheader()
        for nom, _, _, anomalies, correction, gravite in resultats:   # écarts relevés par la recette
            for a in anomalies:
                o = du_maitre.get((re.search(r"[A-Z]{3}-[A-Z_]{6}-\d+", a) or [""])[0], {})
                journal.writerow({k: v for k, v in o.items() if v is not None} | {
                    "nature": "relevé par la recette", "controle": nom, "ecart": a, "correction": correction,
                    "gravite": gravite})
        for o in du_maitre.values():   # écarts voulus, marqués au maître : un filtre sur ses champs (§ 7.11.4)
            if o["ecart"]:
                journal.writerow({k: v for k, v in o.items() if v is not None} | {
                    "nature": "marqué au maître", "ecart": o["ecart_motif"]})
    verdict = "NON CONFORME" if any(r[1] == "ECHEC" for r in resultats) else "CONFORME"
    lignes = [f"<!-- ETDEL © 2026 — rapport de recette croisée de la zone {zone}, régénéré à chaque recette -->",
              f"# Recette croisée — zone {zone} : {verdict}", "",
              "Produit par `python -m outils.monde_recette.recette --zone " + zone + "` (docs/30_monde.md, § 7.10.1). "
              "Un écart se corrige dans le maître ou dans l'outil, puis on régénère (§ 7.2).", "",
              "| Contrôle | Résultat | Écarts | Mesure |", "| --- | --- | --- | --- |"]
    lignes += [f"| {nom} | {etat} | {len(anomalies)} | {mesure} |" for nom, etat, mesure, anomalies, _, _ in resultats]
    lignes += ["", "## Écarts", "", "Tous dans `journal_ecarts.csv` ; ici les dix premiers de chaque contrôle.", ""]
    for nom, _, _, anomalies, correction, gravite in resultats:
        if anomalies:
            lignes += [f"### {nom} : {len(anomalies)}", "", f"- Où corriger : {correction}.", f"- Gravité : {gravite}."]
            lignes += [f"- {a}" for a in anomalies[:10]]
            lignes += [f"- … et {len(anomalies) - 10} autres"] * (len(anomalies) > 10)
            lignes.append("")
    lignes += ["Aucun."] * (verdict == "CONFORME") + ["", "## Non contrôlé", ""]
    lignes += [f"- {nom} : {mesure}." for nom, etat, mesure, *_ in resultats if etat == "NON CONTROLE"]
    lignes += [f"- {texte}" for texte in NON_CONTROLE]
    lignes += ["", "## Références", "", "### Documents utilisés", "",
               "- `docs/30_monde.md` : § 7.2, § 7.3, § 7.5, § 7.6, § 7.8, § 7.9.2, § 7.10.1, § 7.11.4, § 7.12.1.",
               f"- `maitres/{zone}/maitre.gpkg`, `mnt_maitre.tif`, `config/zones/{zone}.toml`, "
               "`config/region_manche.toml`, `banque/catalogue.json`.",
               "- Formats des fichiers livrés : en-têtes de `outils/monde_3d/generer.py`, `donnees_moteur.py`, "
               "`outils/monde_s57/gabarit.py`, `derives.py`, `exporteur.py`.",
               "- `journal_ecarts.csv`, à côté de ce rapport : écarts relevés ici, puis écarts marqués au maître "
               "(§ 7.11.4).", "",
               "### Documents utiles", "",
               "- OHI S-57 éd. 3.1, appendice B.1 (spécification ENC), § 3.10.1 : objets du groupe 1.",
               "- Khronos, glTF 2.0 : https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
               "- GDAL, pilote S-57 : https://gdal.org/en/stable/drivers/vector/s57.html",
               "- PROJ, conique conforme de Lambert : https://proj.org/en/stable/operations/projections/lcc.html", ""]
    (sortie / "rapport.md").write_text("\n".join(lignes), encoding="utf-8")
    return sortie


def afficher(resultats) -> None:
    for nom, etat, mesure, anomalies, _, _ in resultats:
        print(f"[{etat}] {nom} : {mesure}")
        for a in anomalies[:10] + [f"… et {len(anomalies) - 10} autres (journal_ecarts.csv)"] * (len(anomalies) > 10):
            print(f"    - {a}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = argparse.ArgumentParser(description="Recette croisée d'une zone (docs/30_monde.md, § 7.10.1)")
    arguments.add_argument("--zone", required=True)
    zone = arguments.parse_args().zone
    resultats = controler(zone)
    afficher(resultats)
    echecs = sum(r[1] == "ECHEC" for r in resultats)
    print(f"Rapport et journal des écarts : {ecrire(zone, resultats)}")
    print(f"Recette {'NON CONFORME' if echecs else 'CONFORME'} : {echecs} contrôle(s) en échec sur {len(resultats)}, "
          f"{sum(len(r[3]) for r in resultats)} écart(s)")
    sys.exit(1 if echecs else 0)
