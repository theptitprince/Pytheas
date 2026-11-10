# ETDEL © 2026 — recette croisée d'une zone : maître ↔ cellule S-57 ↔ 3D ↔ fichiers moteur, journal des écarts, rapport
"""Recette croisée (docs/30_monde.md, § 7.10.1 ; § 7.8.1, étape 9), indépendante des contrôles que chaque outil lance
sur sa propre sortie : elle relit les fichiers livrés d'après leur format et les compare au maître.

    python -m outils.monde_recette.recette --zone essai        # code de sortie 0 (conforme) ou 1

Lit maitres/<zone>/, config/zones/<zone>.toml, build/godot/ et, s'ils existent, build/enc/ENC_ROOT/*.000 et
build/derives/<zone>/derives.gpkg. Écrit build/recette/<zone>/rapport.md et journal_ecarts.csv (§ 7.11.4).
Un écart relevé se corrige dans le maître ou dans l'outil qui a produit la sortie, jamais dans la sortie (§ 7.2).
Preuve que la recette sait échouer : python -m outils.monde_recette.preuve --zone essai.
"""

import argparse
import csv
import functools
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

from outils.chemins import BUILD, CONFIG, MAITRES

REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
COTE = REGION["tuiles"]["pas_m"]   # m : côté d'une tuile (§ 7.5.2)
# PROJ fait foi pour la recette : il ne passe par aucun des modules géo des outils contrôlés (§ 7.3.1).
VERS_PLAN = pyproj.Transformer.from_crs("EPSG:4326", REGION["projection"]["proj"], always_xy=True)

TOL = 0.05          # m : concordance de position par identifiant (§ 7.10.1) ; même valeur pour les cotes (5 cm)
ACCROCHAGE = 20.0   # m : distance d'une marque fixe à son support (§ 7.6.3, § 7.10.1)
# ESTIME : pas de densification d'un segment de la cellule avant projection, en degrés (11 m en latitude). Un segment
# droit en WGS84 n'est pas droit en Lambert Manche ; sur 11 m sa flèche est inférieure à 0,01 mm.
PAS_DENSIFICATION = 1e-4
OBSTACLES = ("WRECKS", "UWTROC", "OBSTRN")   # § 7.6.5
# Objets surfaciques du groupe 1 : OHI S-57 éd. 3.1, appendice B.1 (spécification ENC), § 3.10.1.
GROUPE_1 = ("DEPARE", "DRGARE", "FLODOC", "HULKES", "LNDARE", "PONTON", "UNSARE")
DERIVES = ("DEPARE", "DEPCNT", "SOUNDG", "M_COVR", "M_NSYS", "M_QUAL")   # classes de la cellule hors maître (§ 7.8.3)

NON_CONTROLE = (   # ce que cette recette ne contrôle pas, et pourquoi (rapport)
    "Bon côté du chenal pour une marque latérale (§ 7.10.1) : le maître ne porte ni axe de chenal ni sens "
    "conventionnel de balisage. Méthode prévue : pour chaque latérale, signe du produit vectoriel entre la direction "
    "du chenal (axe FAIRWY ou RECTRC, orienté par le sens de balisage de M_NSYS) et le vecteur axe → marque ; bâbord "
    "(CATLAM 1) à gauche en entrant, tribord (CATLAM 2) à droite, région A.",
    "OpenSeaMap ↔ SHOM Balisage maritime et feux ↔ NGA Pub 114 (§ 7.10.1) : zone fictive, sans source réelle.",
    "Attributs obligatoires selon l'UOC et relations maître-esclave des feux dans la cellule (§ 7.8.3) : laissés aux "
    "contrôles de l'exporteur et à la validation S-58 (§ 7.10.4).",
    "terrain.glb : maillage simplifié du MNT, sans identifiant ; seules les grilles d'altitude, que lit la physique, "
    "sont comparées au MNT maître.",
    "Cote des placements de mobilier « sol » : posés par Godot sur le terrain, sans cote à comparer.",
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


def lire_glb(octets) -> dict[str, np.ndarray]:
    """{nom du nœud: sommets (n, 3) en X, Y, Z du fichier} d'un glTF binaire 2.0, hors nœuds de collision. Les
    tableaux sont des vues sur `octets` : sur un bytearray, les modifier modifie le fichier (preuve.py)."""
    taille = struct.unpack_from("<I", octets, 12)[0]   # en-tête de 12 octets, puis bloc JSON, puis bloc binaire
    doc, debut = json.loads(bytes(octets[20:20 + taille])), 20 + taille + 8
    noeuds = {}
    for noeud in doc["nodes"]:
        if {"translation", "rotation", "scale", "matrix"} & set(noeud):
            raise ValueError(f"nœud {noeud.get('name')} transformé : lecture non prévue")
        if "mesh" not in noeud or noeud["name"].endswith("-colonly"):
            continue
        sommets = []
        for primitive in doc["meshes"][noeud["mesh"]]["primitives"]:
            acces = doc["accessors"][primitive["attributes"]["POSITION"]]
            vue = doc["bufferViews"][acces["bufferView"]]
            sommets.append(np.ndarray((acces["count"], 3), "<f4", octets,
                                      debut + vue.get("byteOffset", 0) + acces.get("byteOffset", 0),
                                      (vue.get("byteStride", 12), 4)))
        noeuds[noeud["name"]] = sommets[0] if len(sommets) == 1 else np.concatenate(sommets)
    return noeuds


def vers_plan(forme):
    """Géométrie WGS84 de la cellule → Lambert Manche, segments densifiés avant projection."""
    return shapely.transform(shapely.segmentize(forme, PAS_DENSIFICATION),
                             lambda c: np.column_stack(VERS_PLAN.transform(c[:, 0], c[:, 1])))


def ecart_formes(a, b) -> float:
    """Distance de Hausdorff entre deux formes, contour contre contour pour des surfaces."""
    a, b = (g.boundary if "Polygon" in g.geom_type else g for g in (a, b))
    return float(shapely.hausdorff_distance(a, b))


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


def controler(zone: str, godot: Path = BUILD / "godot") -> list[tuple[str, str, str, list[str]]]:
    """Déroule les contrôles : [(contrôle, « OK » | « ECHEC » | « NON CONTROLE », mesure, anomalies)]."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    zh, pm95 = fiche["niveaux"]["zh"], fiche["niveaux"]["pm95"]
    chemin = MAITRES / zone / "maitre.gpkg"
    couches = [c for c, _ in pyogrio.list_layers(chemin) if re.fullmatch(r"[A-Z_]{6}_[PLA]", c)]
    objets = [dict(o, couche=c, classe=c[:6]) for c in couches for o in lire_couche(chemin, c)]
    par_id = {o["id_monde"]: o for o in objets}
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as raster:
        mnt, x0, y0, pas = raster.read(1)[::-1], raster.bounds.left, raster.bounds.bottom, raster.res[0]
    cellules = sorted((BUILD / "enc" / "ENC_ROOT").glob("*.000"))
    derives = BUILD / "derives" / zone / "derives.gpkg"

    def json_livre(nom):
        return json.loads((godot / nom).read_text(encoding="utf-8"))

    @functools.cache
    def tuiles() -> list[dict]:
        return json_livre("tuiles/index.json")["niveaux"][str(COTE)]

    @functools.cache
    def sommets() -> dict[str, np.ndarray]:
        """{id_monde: sommets (n, 3) en x, y Lambert Manche et cote} des ouvrages.glb de toutes les tuiles (§ 7.3.3)."""
        monde = {}
        for t in tuiles():
            if "ouvrages.glb" in t["fichiers"]:
                for nom, s in lire_glb((godot / "tuiles" / t["dossier"] / "ouvrages.glb").read_bytes()).items():
                    monde.setdefault(nom, []).append(np.column_stack(
                        (t["i"] * COTE + s[:, 0].astype(float), t["j"] * COTE - s[:, 2].astype(float), s[:, 1])))
        return {nom: np.concatenate(s) for nom, s in monde.items()}

    @functools.cache
    def placements() -> list[tuple[dict, dict]]:
        return [(t, p) for t in tuiles() if "mobilier.json" in t["fichiers"]
                for p in json_livre(f"tuiles/{t['dossier']}/mobilier.json")["placements"]]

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
        return {c: [dict(o, geom=o["geom"] if c == "SOUNDG" else vers_plan(o["geom"]))
                    for o in lire_couche(cellules[0], c)]
                for c, _ in pyogrio.list_layers(cellules[0]) if c != "DSID"}

    # ---- contrôles ----

    def maitre():
        anomalies = [f"{i} : identifiant porté {n} fois" for i, n in Counter(o["id_monde"] for o in objets).items()
                     if n > 1]
        for o in objets:
            i, forme = o["id_monde"], o["geom"]
            if not re.fullmatch(f"{fiche['zone']['code']}-{o['classe']}-\\d+", str(i)):
                anomalies.append(f"{i} ({o['couche']}) : identifiant hors format (§ 7.3.7)")
            if forme is None or forme.is_empty or not forme.is_valid:
                anomalies.append(f"{i} : géométrie vide ou invalide")
            if o["id_support"] is not None and o["id_support"] not in par_id:
                anomalies.append(f"{i} : support {o['id_support']} absent du maître")
        table = lire_couche(chemin, "ids")
        anomalies += [f"{i} : absent de la table ids" for i in sorted(set(par_id) - {l["id_monde"] for l in table})]
        anomalies += [f"{l['id_monde']} : dans la table ids, absent des couches" for l in table
                      if l["id_monde"] not in par_id]
        anomalies += [f"FIDN {f} : attribué {n} fois" for f, n in Counter(l["fidn"] for l in table).items() if n > 1]
        return f"{len(objets)} objets dans {len(couches)} couches, {len(table)} FIDN", anomalies

    def monde():
        m = json_livre("monde.json")
        anomalies = [f"monde.json : {cle} diffère de la fiche de zone ou de la région"
                     for cle, livre, attendu in (
                         ("projection", m["projection"]["proj"], REGION["projection"]["proj"]),
                         ("emprise", m["emprise"], fiche["emprise"]),
                         ("niveaux", (m["niveaux"]["zh"], m["niveaux"]["pm95"]), (zh, pm95))) if livre != attendu]
        fichiers = [godot / "tuiles" / t["dossier"] / f for t in tuiles() for f in t["fichiers"]]
        anomalies += [f"{f.relative_to(godot)} : indexé, absent" for f in fichiers if not f.is_file()]
        return f"{len(tuiles())} tuiles, {len(fichiers)} fichiers indexés", anomalies

    def concordance_balisage():
        livre, banque = json_livre("balisage.json")["objets"], json_livre("banque/catalogue.json")["modeles"]
        attendus = {i: o for i, o in par_id.items()
                    if o["classe"][:3] in ("BOY", "BCN") or o["classe"] in ("TOPMAR", "LIGHTS")}   # § 7.8.5
        pire, anomalies = comparer(attendus, {i: (e["x"], e["y"]) for i, e in livre.items()})
        wgs = 0.0
        for i, e in livre.items():
            ecart = math.dist(VERS_PLAN.transform(e["lon"], e["lat"]), (e["x"], e["y"]))
            wgs = max(wgs, ecart)
            if not ecart < TOL:
                anomalies.append(f"{i} : lat, lon à {ecart * 100:.1f} cm de x, y")
            if i in attendus and e["support"] != attendus[i]["id_support"]:
                anomalies.append(f"{i} : support {e['support']} au lieu de {attendus[i]['id_support']}")
            # modèle de la banque livrée avec le monde (§ 7.9.1) : un par bouée, balise ou voyant, aucun pour un feu
            if (e["modele"] is None) != (e["classe"] == "LIGHTS") or (e["modele"] is not None and not (
                    godot / "banque" / banque.get(e["modele"], {}).get("chemin", "absent")).is_file()):
                anomalies.append(f"{i} : modèle {e['modele']} absent de la banque livrée, ou feu à modèle")
        return (f"{len(livre)} objets pour {len(attendus)} attendus ; écart maximal {pire * 1000:.2f} mm, "
                f"lat, lon ↔ x, y {wgs * 1000:.2f} mm"), anomalies

    def obstacles():
        livre = json_livre("obstacles.json")["objets"]
        attendus = {i: o for i, o in par_id.items() if o["classe"] in OBSTACLES}
        pire, anomalies = comparer(attendus, {i: (e["x"], e["y"]) for i, e in livre.items()})
        return f"{len(livre)} obstacles pour {len(attendus)} attendus ; écart maximal {pire * 1000:.2f} mm", anomalies

    def concordance_mobilier():
        attendus = {i: o for i, o in par_id.items() if o["x3d_modele"] is not None}   # § 7.6.2
        poses = [(p["id_monde"], t, t["i"] * COTE + p["position"][0], t["j"] * COTE + p["position"][1])
                 for t, p in placements()]
        pire, anomalies = comparer(attendus, {i: (x, y) for i, _, x, y in poses})
        anomalies += [f"{i} : placé {n} fois" for i, n in Counter(p[0] for p in poses).items() if n > 1]
        anomalies += [f"{i} : dans la tuile {t['dossier']}, hors de sa tuile" for i, t, x, y in poses
                      if (x // COTE, y // COTE) != (t["i"], t["j"])]
        return f"{len(poses)} placements pour {len(attendus)} attendus ; écart maximal {pire * 1000:.2f} mm", anomalies

    def concordance_ouvrages():
        dalles = [o["geom"] for o in objets if o["couche"] == "SLCONS_A" and o["x3d_hauteur"] is not None]
        # Un ouvrage 3D par objet qui porte une cote de dessus, et par bâtiment (§ 7.8.4). Une LNDARE de même surface
        # qu'un SLCONS_A (jetée) est portée par le nœud de cet ouvrage : elle n'a pas le sien.
        attendus = {i: o for i, o in par_id.items()
                    if (o["x3d_hauteur"] is not None or o["classe"] == "BUISGL")
                    and not (o["classe"] == "LNDARE" and any(o["geom"].equals(d) for d in dalles))}
        anomalies = [f"{i} : manquant" for i in sorted(set(attendus) - set(sommets()))]
        anomalies += [f"{i} : en trop" for i in sorted(set(sommets()) - set(attendus))]
        pire = 0.0
        for i in sorted(set(attendus) & set(sommets())):
            forme, plan = attendus[i]["geom"], sommets()[i][:, :2]
            if forme.geom_type == "Point":   # pieu : son axe, milieu de la boîte englobante
                ecart = math.dist((plan.min(0) + plan.max(0)) / 2, (forme.x, forme.y))
            else:   # aucun sommet 3D hors de la forme du maître, et chaque sommet du maître a son sommet 3D
                ecart = max(shapely.distance(shapely.points(plan), forme).max(),
                            shapely.distance(shapely.points(shapely.get_coordinates(forme)),
                                             shapely.multipoints(plan)).max())
            pire = max(pire, ecart)
            if not ecart < TOL:
                anomalies.append(f"{i} : écart de position {ecart * 100:.1f} cm")
        return (f"{len(sommets())} ouvrages 3D pour {len(attendus)} attendus ; écart maximal en plan "
                f"{pire * 1000:.2f} mm"), anomalies

    def concordance_cellule():
        if not cellules:
            return "aucune cellule dans build/enc/ENC_ROOT", None
        fidn = {l["id_monde"]: l["fidn"] for l in lire_couche(chemin, "ids")}
        du_maitre = {(o["classe"], fidn.get(i)): i for i, o in par_id.items()}
        trouves, anomalies = {}, []
        for classe, relus in cellule().items():
            for o in relus if classe not in DERIVES else ():
                i = du_maitre.get((classe, o["FIDN"]))
                if i is None:
                    anomalies.append(f"{classe} FIDN {o['FIDN']} : en trop, absent du maître")
                else:
                    trouves[i] = o["geom"]
        pire, ecarts = comparer(par_id, trouves)
        noms = Counter(o["LNAM"] for relus in cellule().values() for o in relus)
        anomalies += ecarts + [f"LNAM {n} : porté par {k} objets" for n, k in noms.items() if k > 1]
        # Groupe 1 : chaque centre de maille de la grille du fond couvert une fois et une seule (§ 7.10.1).
        e, _ = fond()
        surfaces = [(o["geom"], 1) for c in GROUPE_1 for o in cellule().get(c, ()) if "Polygon" in o["geom"].geom_type]
        couvert = graver(e, surfaces, dtype="uint8", merge_alg=rasterio.features.MergeAlg.add)
        if (couvert != 1).any():
            anomalies.append(f"groupe 1 : {int((couvert == 0).sum())} mailles non couvertes, "
                             f"{int((couvert > 1).sum())} couvertes plusieurs fois")
        return (f"{cellules[0].name} relue par GDAL : {sum(map(len, cellule().values()))} objets, dont {len(trouves)} "
                f"du maître pour {len(par_id)} attendus ; écart maximal {pire * 1000:.2f} mm ; groupe 1 sur "
                f"{couvert.size} mailles"), anomalies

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
        anomalies, mesures = [], []

        def controle(nom, zones, points):
            """zones [(surface, DRVAL1)], points (n, 3) x, y, profondeur portée par la carte."""
            # la plus profonde gravée en dernier : c'est elle que garde une maille couverte deux fois
            carte = graver(e, sorted(zones, key=lambda z: z[1]), fill=np.nan, dtype="float64")
            if (n := int((carte > profondeur).sum())):
                anomalies.append(f"{nom} : DRVAL1 plus profond que le fond sur {n} mailles, jusqu'à "
                                 f"{np.nanmax(carte - profondeur):.2f} m")
            exces = points[:, 2] - profondeur[maille(e, points[:, 0], points[:, 1])]
            if (n := int((exces > 0).sum())):
                k = int(exces.argmax())
                anomalies.append(f"{nom} : {n} sondes ou points d'isobathe plus profonds que le fond, jusqu'à "
                                 f"{exces[k]:.2f} m en x = {points[k, 0]:.1f}, y = {points[k, 1]:.1f}")
            mesures.append(f"{nom} : {int(np.isfinite(carte).sum())} mailles de {len(zones)} zones, "
                           f"{len(points)} sondes et points d'isobathe")

        def isobathes(lignes, champ):
            return [np.column_stack((c := shapely.get_coordinates(shapely.segmentize(o["geom"], e["pas_m"] / 2)),
                                     np.full(len(c), o[champ]))) for o in lignes]

        dragages = [(o["geom"], o["DRVAL1"]) for o in objets if o["classe"] == "DRGARE" and o["DRVAL1"] is not None]
        if derives.is_file():
            controle("dérivés", dragages + [(o["geom"], o["DRVAL1"]) for o in lire_couche(derives, "DEPARE_A")],
                     np.vstack([np.array([(o["geom"].x, o["geom"].y, o["sonde"])
                                          for o in lire_couche(derives, "SOUNDG_P")]).reshape(-1, 3)]
                               + isobathes(lire_couche(derives, "DEPCNT_L"), "VALDCO")))
        if cellules:
            sondes = [np.column_stack((*VERS_PLAN.transform(c[:, 0], c[:, 1]), c[:, 2])) for o in cellule().get(
                "SOUNDG", ()) for c in [shapely.get_coordinates(o["geom"], include_z=True)]]
            controle("cellule", [(o["geom"], o["DRVAL1"]) for c in ("DEPARE", "DRGARE") for o in cellule().get(c, ())
                                 if o["DRVAL1"] is not None],
                     np.vstack(sondes + isobathes(cellule().get("DEPCNT", ()), "VALDCO") + [np.empty((0, 3))]))
        if not mesures:
            return "ni dérivés cartographiques ni cellule", None
        return " ; ".join(mesures) + " ; aucune violation tolérée", anomalies

    def bouees():
        e, profondeur = fond()
        terre = shapely.union_all([o["geom"] for o in objets if o["couche"] in ("LNDARE_A", "SLCONS_A", "BUISGL_A")
                                   or o["x3d_hauteur"] is not None])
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
        dessus = {i: float(s[:, 2].max()) for i, s in sommets().items()}
        anomalies, nombre = [], Counter()

        def comparer_cote(quoi, texte, cote, attendue):
            nombre[quoi] += 1
            if cote is None or not abs(cote - attendue) <= TOL:
                anomalies.append(f"{texte} : {cote} m pour {attendue} m attendus")

        for i, haut in dessus.items():
            o = par_id.get(i, {})
            if o.get("x3d_hauteur") is not None:
                comparer_cote("dessus d'ouvrages", f"{i} : dessus du .glb", haut, o["x3d_hauteur"])
            elif o.get("HEIGHT") is not None:   # hauteur d'un bâtiment au-dessus de la PM du coefficient 95 (§ 7.3.4)
                comparer_cote("faîtes de bâtiments", f"{i} : faîte du .glb", haut, o["HEIGHT"] + pm95)
        balisage = json_livre("balisage.json")["objets"]
        for i, b in balisage.items():   # marque posée sur un ouvrage : cote réelle du dessus de cet ouvrage
            if not b["flottant"] and b["support"] in dessus:
                comparer_cote("marques sur ouvrage", f"{i} : cote dans balisage.json", b["cote"], dessus[b["support"]])
            if "feu" in b and not b["flottant"] and par_id.get(i, {}).get("HEIGHT") is not None:
                comparer_cote("foyers", f"{i} : cote du foyer", b["feu"]["cote_foyer"], par_id[i]["HEIGHT"] + pm95)
        for _, p in placements():
            support = par_id.get(p["id_monde"], {}).get("id_support")
            if p["reference_cote"] == "absolue" and support in dessus:
                comparer_cote("placements sur ouvrage", f"{p['id_monde']} : cote dans mobilier.json", p["cote"],
                              dessus[support])
        for i, b in json_livre("obstacles.json")["objets"].items():   # sonde sous le ZH → cote (§ 7.3.4)
            if par_id.get(i, {}).get("VALSOU") is not None:
                comparer_cote("obstacles", f"{i} : cote dans obstacles.json", b["cote"], zh - par_id[i]["VALSOU"])
        return ", ".join(f"{n} {quoi}" for quoi, n in nombre.items()) + f" ; tolérance {TOL * 100:.0f} cm", anomalies

    def journal():
        marques = [o for o in objets if o["ecart"]]
        return f"{len(marques)} écarts marqués sur {len(objets)} objets", (
            [f"{o['id_monde']} : écart sans motif" for o in marques if not o["ecart_motif"]]
            + [f"{o['id_monde']} : motif sans écart" for o in objets if o["ecart_motif"] and not o["ecart"]])

    resultats = []
    for nom, controle in (
            ("Maître : géométries valides, identifiants uniques", maitre),
            ("monde.json et index des tuiles", monde),
            ("Concordance maître ↔ balisage.json", concordance_balisage),
            ("Obstacles du maître dans obstacles.json", obstacles),
            ("Concordance maître ↔ mobilier.json", concordance_mobilier),
            ("Concordance maître ↔ ouvrages.glb", concordance_ouvrages),
            ("Concordance maître ↔ cellule S-57", concordance_cellule),
            ("Fonds : grilles égales au MNT maître", fonds),
            ("Fonds : profondeur de la carte ≤ profondeur du fond", carte_fond),
            ("Bouées en eau", bouees),
            ("Marques fixes à moins de 20 m de leur support", marques_fixes),
            ("Cotes", cotes),
            ("Journal des écarts : drapeau et motif", journal)):
        try:
            mesure, anomalies = controle()
        except Exception as erreur:   # un fichier illisible ou hors format est un échec du contrôle, pas de la recette
            mesure, anomalies = "contrôle interrompu", [f"{type(erreur).__name__} : {erreur}"]
        resultats.append((nom, "NON CONTROLE" if anomalies is None else "ECHEC" if anomalies else "OK", mesure,
                          anomalies or []))
    return resultats


def ecrire(zone: str, resultats) -> Path:
    """Journal des écarts (§ 7.11.4) et rapport dans build/recette/<zone>/."""
    sortie = BUILD / "recette" / zone
    sortie.mkdir(parents=True, exist_ok=True)
    chemin = MAITRES / zone / "maitre.gpkg"
    champs = ("id_monde", "couche", "OBJNAM", "ecart_motif", "SORIND", "SORDAT")
    # UTF-8 avec marque d'ordre et point-virgule : s'ouvre tel quel dans un tableur en français
    with open(sortie / "journal_ecarts.csv", "w", newline="", encoding="utf-8-sig") as fichier:
        journal = csv.writer(fichier, delimiter=";")
        journal.writerow(champs)
        for couche, _ in pyogrio.list_layers(chemin):
            for o in lire_couche(chemin, couche) if couche != "ids" else ():
                if o.get("ecart"):
                    journal.writerow([{**o, "couche": couche}.get(c) or "" for c in champs])
    verdict = "NON CONFORME" if any(etat == "ECHEC" for _, etat, _, _ in resultats) else "CONFORME"
    lignes = [f"<!-- ETDEL © 2026 — rapport de recette croisée de la zone {zone}, régénéré à chaque recette -->",
              f"# Recette croisée — zone {zone} : {verdict}", "",
              "Produit par `python -m outils.monde_recette.recette --zone " + zone + "` (docs/30_monde.md, § 7.10.1). "
              "Un écart se corrige dans le maître ou dans l'outil, puis on régénère (§ 7.2).", "",
              "| Contrôle | Résultat | Mesure |", "| --- | --- | --- |"]
    lignes += [f"| {nom} | {etat} | {mesure} |" for nom, etat, mesure, _ in resultats]
    lignes += ["", "## Anomalies", ""]
    lignes += [f"- {nom} : {a}" for nom, _, _, anomalies in resultats for a in anomalies] or ["Aucune."]
    lignes += ["", "## Non contrôlé", ""]
    lignes += [f"- {nom} : {mesure}." for nom, etat, mesure, _ in resultats if etat == "NON CONTROLE"]
    lignes += [f"- {texte}" for texte in NON_CONTROLE]
    lignes += ["", "## Références", "", "### Documents utilisés", "",
               "- `docs/30_monde.md` : § 7.2, § 7.3.1, § 7.3.3, § 7.3.4, § 7.3.7, § 7.5.2, § 7.6, § 7.8, § 7.10.1, "
               "§ 7.11.4, § 7.12.1.",
               f"- `maitres/{zone}/maitre.gpkg`, `mnt_maitre.tif`, `config/zones/{zone}.toml`, "
               "`config/region_manche.toml`.",
               "- Formats des fichiers livrés : en-têtes de `outils/monde_3d/generer.py`, `donnees_moteur.py`, "
               "`outils/monde_s57/gabarit.py`, `derives.py`, `exporteur.py`.",
               "- `journal_ecarts.csv`, à côté de ce rapport : écarts marqués du maître (§ 7.11.4).", "",
               "### Documents utiles", "",
               "- OHI S-57 éd. 3.1, appendice B.1 (spécification ENC), § 3.10.1 : objets du groupe 1.",
               "- Khronos, glTF 2.0 : https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
               "- GDAL, pilote S-57 : https://gdal.org/en/stable/drivers/vector/s57.html",
               "- PROJ, conique conforme de Lambert : https://proj.org/en/stable/operations/projections/lcc.html", ""]
    (sortie / "rapport.md").write_text("\n".join(lignes), encoding="utf-8")
    return sortie


def afficher(resultats) -> None:
    for nom, etat, mesure, anomalies in resultats:
        print(f"[{etat}] {nom} : {mesure}")
        for a in anomalies:
            print(f"    - {a}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = argparse.ArgumentParser(description="Recette croisée d'une zone (docs/30_monde.md, § 7.10.1)")
    arguments.add_argument("--zone", required=True)
    zone = arguments.parse_args().zone
    resultats = controler(zone)
    afficher(resultats)
    echecs = sum(etat == "ECHEC" for _, etat, _, _ in resultats)
    print(f"Rapport et journal des écarts : {ecrire(zone, resultats)}")
    print(f"Recette {'NON CONFORME' if echecs else 'CONFORME'} : {echecs} contrôle(s) en échec sur {len(resultats)}")
    sys.exit(1 if echecs else 0)
