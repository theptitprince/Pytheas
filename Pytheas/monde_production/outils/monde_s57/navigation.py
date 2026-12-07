# ETDEL © 2026 — navigation d'une zone réelle : balisage, feux, alignement, postes, ducs-d'Albe, obstacles, pontons
"""Étape 6 de la recette d'une zone (docs/30_monde.md, § 7.8.1) : premier jet de la navigation dans le maître, puis
ses contrôles et les aperçus de relecture (build/apercus/<zone>/navigation*.png) :

    python -m outils.monde_s57.navigation le_havre [--ecraser]

Sans --ecraser, une navigation déjà au maître est gardée (elle se retouche dans QGIS) : l'outil ne fait que la
contrôler et refaire les aperçus. Le squelette (gel 1) et les fonds (gel 2) ne sont jamais touchés.

Méthode, dans le contour du patch (§ 7.4.1) :
- balisage : SHOM, Balisage maritime, pour les positions et les attributs (ses champs sont les acronymes S-57) ; bouées,
  balises, ducs-d'Albe et pieux, et les amers qui portent un feu ; voyants, feux et signaux de brume rattachés à leur
  support par les identifiants que le SHOM donne (id_support) ; aucune position n'est déplacée ; hors du contour,
  seules les aides que la fiche nomme ([navigation.hors_patch]), à leur position du SHOM : les contrôles les admettent
  hors du patch et sans support du squelette, et le disent ; un feu, un voyant ou un signal de brume que la fiche
  écarte ([navigation.non_repris], identifiant SHOM et motif) n'entre pas ;
- feux : un feu scintillant continu sans période à la source prend celle de son rythme (PERIODE_SCINTILLANT) ; un feu
  porté par une bouée n'a pas de hauteur (UOC, § 12.8.1) ; une limite de secteur de 360° est écrite 0° ;
- amer dont la fiche donne le sommet ([navigation.sommets], m au-dessus du NM) : HEIGHT = sommet − PM du coefficient
  95, source citée dans SORIND, objet marqué `ecart` ;
- OpenSeaMap (extrait Overpass) apparié au SHOM, par le nom puis au plus proche, sur les abords du contour (les deux
  sources, pour que le tracé du contour ne coupe aucune paire), pour les marques retenues : tout désaccord est listé, la valeur
  du SHOM est retenue ; un attribut que le SHOM n'a pas est pris à OpenSeaMap (SORIND le dit) ; réflecteurs radar
  d'après OpenSeaMap, seule source ouverte qui en parle ;
- une balise prend pour support l'ouvrage du squelette ou le duc-d'Albe (du SHOM ou de la fiche) le plus proche, à
  moins de 20 m (§ 7.6.3) ; une balise en eau sans support (pieu isolé, appontement absent du maître) n'est admise
  que nommée par la fiche ([navigation.sans_support]) ; les feux d'un duc-d'Albe du SHOM lui sont rattachés ;
- hauteurs (HEIGHT) : au-dessus de la PM de vives-eaux réelle dans les sources, ramenées à la PM du coefficient 95
  du monde par la fiche ; sondes des épaves : sous le ZH réel, ramenées au ZH du monde ; une épave que le MNT maître
  met sous le fond est remontée au fond (écart marqué) : la carte n'est jamais plus profonde que le fond 3D ;
- épaves et obstructions : SHOM, Épaves et obstructions (CC BY-SA 4.0, usage interne) ;
- alignements ([navigation].alignement, un ou plusieurs) : droite de leurs deux feux ; avec une voie OSM, route
  recommandée du large (contour) jusqu'au bout Est de la voie et orientation de la voie ; sinon orientation lue sur le
  plan du SHOM et route du début de son tracé au bord de l'eau du maître ; avec la route recommandée du SHOM
  (Réglementation de la navigation, `rectrc`), son tracé coupé au contour, son orientation et son sens ; ligne de
  navigation de là au feu postérieur ; orientation contrôlée sur le relèvement vrai d'un feu à l'autre (grille +
  convergence) ;
- obstruction de brassiage inconnu à la source : QUASOU 2, sans VALSOU ni WATLEV (propositions de la fiche) ;
- pontons flottants : voies OSM man_made=pier et floating=yes, leur partie en eau (§ 7.6.6) ; postes : objets
  « berth » d'OSM ; ducs-d'Albe, pontons et postes absents de ces sources : relevés de la fiche ([navigation]) ;
- attributs que les sources ne donnent pas : propositions de la fiche ([navigation.propositions]), marquées `ecart` ;
- cote des ducs-d'Albe (x3d_hauteur) : sommet du MNS LiDAR HD à moins de RAYON_COTE, quand il est plausible ; celle
  de la fiche (`cote`) pour un relevé que le LiDAR HD ne voit pas, ou ([navigation.cotes]) pour un duc-d'Albe du
  SHOM ;
- x3d_modele : outils/monde_3d/banque_choisir.py ; une marque sans modèle est listée.
Codes S-57 : catalogue OHI S-57 éd. 3.1, table livrée avec GDAL (s57expectedinput.csv).
"""

import argparse
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import matplotlib
import numpy as np
import pyogrio
import pyogrio.raw
import rasterio
import rasterio.transform
import rasterio.vrt
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES, RACINE, SOURCES
from outils.monde_3d import banque_choisir
from outils.monde_s57 import gabarit
from outils.monde_s57.fonds import ecarts_au_gel, lire
from outils.monde_s57.maitre_essai import TOLERANCE_SUPPORT, admis_hors_patch, controler_maitre, ok
from outils.monde_s57.squelette import mosaique
from outils.monde_socle.ecarts_balisage import PREFIXES, RAYON_M, SUFFIXES, apparier
from pytheas.commun import geo

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402

NAVIGATION = ("BOYLAT_P", "BOYCAR_P", "BOYSPP_P", "BCNLAT_P", "BCNCAR_P", "BCNSPP_P", "MORFAC_P", "LNDMRK_P",
              "TOPMAR_P", "LIGHTS_P", "FOGSIG_P", "RADRFL_P", "WRECKS_P", "OBSTRN_P", "BERTHS_P", "PONTON_L",
              "NAVLNE_L", "RECTRC_L")
GELEES = ("SLCONS_L", "SLCONS_A", "LNDARE_A", "COALNE_L", "DRGARE_A", "plans_eau")   # gels 1 et 2
REPERE = "{zone}-gel-2"   # repère git du maître gelé
TELECHARGEMENTS = SOURCES / "telechargements"
SHOM = TELECHARGEMENTS / "shom_balisage/extrait/BALISAGE/GPKG/balisage.gpkg"
EPAVES = TELECHARGEMENTS / "shom_epaves/extrait/EPAVES_PACK/GPKG/EpavesObstructions.gpkg"
REGLEMENTATION = TELECHARGEMENTS / "shom_reglementation/extrait/REGLEMENTATION_NAVIGATION/SHAPE"
DATE_SHOM, DATE_EPAVES = "20260617", "20260217"   # révisions notées dans sources/registre.csv
DATE_REGLEMENTATION = "20210616"   # Réglementation de la navigation : création du jeu (ses métadonnées, BDML)
RAYON_COTE = 4.0       # m : ESTIME, demi-largeur d'une tête de duc-d'Albe et écart de position des sources
COTE_MAX = 10.0        # m NM : ESTIME ; au-dessus, le MNS a vu un navire à quai, pas le duc-d'Albe
PONTON_MIN = 5.0       # m : ESTIME, un ponton plus court en eau n'est qu'un bout de passerelle
MARGE_OUVRAGE = 3.0    # m : ESTIME, TOLERANCE du squelette ; un ponton OSM qui longe un ouvrage du squelette est cet ouvrage
ABORDS = 2000.0        # m : ESTIME, abords du contour où le SHOM est lu pour les aides que la fiche admet hors du patch,
                       # et où le SHOM et OpenSeaMap se rapprochent (apparies)
# Période d'un feu scintillant continu que la source laisse sans période, par LITCHR : Q, 60 éclats par minute ; VQ, 120
# (AISM, recommandation R0110 éd. 5.0, juin 2021, table 2, classes 5 et 6 : la source de la séquence du moteur,
# outils/monde_3d/donnees_moteur.py). SIGPER est obligatoire pour tout feu non fixe (App. B.1, § 3.5.2).
PERIODE_SCINTILLANT = {4: 1.0, 5: 0.5}
ECART_ALIGNEMENT = 0.1   # ° : ESTIME, l'orientation publiée d'un alignement est donnée au dixième de degré
# OpenSeaMap → codes S-57 (wiki OSM « Seamarks », catalogue S-57) : seules les valeurs rencontrées.
COULEURS = {"white": "1", "black": "2", "red": "3", "green": "4", "yellow": "6", "grey": "7"}
FORMES = {"conical": 1, "can": 2, "spherical": 3, "pillar": 4, "spar": 5}                    # BOYSHP
FORMES_BALISE = {"stake": 1, "pole": 1, "perch": 1, "tower": 3, "lattice": 4, "pile": 5}     # BCNSHP
CARDINALES = {"north": 1, "east": 2, "south": 3, "west": 4}                                  # CATCAM
VOYANTS = {"cone, point up": 1, "cylinder": 5, "x-shape": 7, "2 cones point together": 10,   # TOPSHP
           "2 cones base together": 11, "2 cones up": 13, "2 cones down": 14, "sphere": 3, "2 spheres": 4}
RYTHMES = {"F": 1, "Fl": 2, "LFl": 3, "Q": 4, "VQ": 5, "UQ": 6, "Iso": 7, "Oc": 8, "Al": 28}  # LITCHR
TEINTES = {"1": "gold", "2": "black", "3": "red", "4": "green", "5": "blue", "6": "yellow", "7": "grey",
           "10": "violet"}  # aperçus
LETTRES = {"1": "W", "3": "R", "4": "G", "5": "Bu", "6": "Y", "10": "Vi"}


def nul(v) -> bool:
    return v is None or v != v or v == ""


def texte(v) -> str | None:
    """Valeur d'attribut sous une seule écriture : 2, 2.0 et « 2 » se valent."""
    if nul(v):
        return None
    try:
        return f"{float(v):g}"
    except (TypeError, ValueError):
        return str(v).replace(" ", "")


def lire_ids(chemin: Path) -> dict[str, int]:
    """Table ids d'un maître : {id_monde: FIDN}."""
    _, _, _, (identifiants, fidn) = pyogrio.raw.read(chemin, layer="ids")
    return dict(zip(identifiants.tolist(), map(int, fidn)))


def caractere(feu: dict) -> str:
    """Caractère d'un feu comme sur la carte : « Fl(2)R.6s5m2M »."""
    groupe = "" if feu["SIGGRP"] in (None, "", "(1)") else feu["SIGGRP"]
    return ("".join(k for k, v in RYTHMES.items() if v == feu["LITCHR"]) + groupe
            + "".join(LETTRES.get(c, "?") for c in str(feu["COLOUR"]).split(",")) + "."
            + "".join(f"{feu[c]:g}{u}" for c, u in (("SIGPER", "s"), ("HEIGHT", "m"), ("VALNMR", "M")) if not nul(feu[c])))


# --- Sources ---------------------------------------------------------------------------------------------------------

def lire_shom(chemin: Path, emprise, admis=()) -> dict[str, list[dict]]:
    """Objets d'un GeoPackage du SHOM (WGS84) dans le contour : {couche: [{champ: valeur, "xy": (x, y)}]} ; hors du
    contour, à ses abords, ceux-là seuls que la fiche admet par leur identifiant ([navigation.hors_patch])."""
    lat, lon = geo.monde_vers_geo(*np.array(emprise.buffer(ABORDS).bounds).reshape(2, 2).T)
    objets = {}
    for couche in pyogrio.list_layers(chemin)[:, 0]:
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=couche, bbox=(lon[0], lat[0], lon[1], lat[1]))
        lignes = []
        for *ligne, point in zip(*valeurs, shapely.from_wkb(wkb)):
            m = dict(zip(meta["fields"], ligne), xy=tuple(np.round(geo.geo_vers_monde(point.y, point.x), 2).tolist()))
            if emprise.contains(shapely.Point(m["xy"])) or m.get("inspireid") in admis:
                lignes.append(m)
        objets[couche] = lignes
    return objets


def lire_osm(chemin: Path, emprise) -> tuple[list[dict], dict[int, tuple[dict, shapely.LineString]], str]:
    """Extrait Overpass : nœuds seamark:* du contour [{"id", "xy", étiquettes…}], voies {id: (étiquettes, ligne)}
    qui portent seamark:type ou man_made=pier, date des données."""
    donnees = json.loads(chemin.read_bytes())
    noeuds = {e["id"]: e for e in donnees["elements"] if e["type"] == "node"}

    def xy(*ids: int) -> np.ndarray:
        return np.column_stack(geo.geo_vers_monde([noeuds[i]["lat"] for i in ids],
                                                  [noeuds[i]["lon"] for i in ids])).round(2)

    marques = [{"id": e["id"], "xy": tuple(xy(e["id"])[0].tolist()), **e["tags"]} for e in noeuds.values()
               if "seamark:type" in e.get("tags", {}) and emprise.contains(shapely.Point(xy(e["id"])[0]))]
    voies = {e["id"]: (e["tags"], shapely.LineString(xy(*e["nodes"]))) for e in donnees["elements"]
             if e["type"] == "way" and ("seamark:type" in e.get("tags", {}) or e.get("tags", {}).get("man_made") == "pier")
             and all(n in noeuds for n in e["nodes"])}
    return marques, voies, donnees["osm3s"]["timestamp_osm_base"][:10].replace("-", "")


def selon_osm(e: dict) -> tuple[dict, dict, dict]:
    """Ce qu'OpenSeaMap dit d'une marque, de son voyant et de son feu, en champs du SHOM et codes S-57."""
    genre, _, categorie = e["seamark:type"].partition("_")
    p = f"seamark:{e['seamark:type']}:"

    def couleurs(v):
        return v and ",".join(COULEURS.get(c.strip(), c) for c in v.split(";"))

    marque = {"classe": PREFIXES.get(genre, "") + SUFFIXES.get(categorie, "") or None, "objnam": e.get("seamark:name"),
              "colour": couleurs(e.get(p + "colour")), "boyshp": FORMES.get(e.get(p + "shape")),
              "bcnshp": FORMES_BALISE.get(e.get(p + "shape")), "catcam": CARDINALES.get(e.get(p + "category"))}
    voyant = {"topshp": VOYANTS.get(e.get("seamark:topmark:shape")), "colour": couleurs(e.get("seamark:topmark:colour"))}
    groupe = e.get("seamark:light:group")
    feu = {"litchr": RYTHMES.get(e.get("seamark:light:character")), "siggrp": groupe and f"({groupe})",
           "sigper": e.get("seamark:light:period"), "colour": couleurs(e.get("seamark:light:colour")),
           "height": e.get("seamark:light:height"), "valnmr": e.get("seamark:light:range")}
    return marque, voyant, feu


def rapprocher(shom: dict, epaves: dict, osm: list[dict], gardes=None) -> tuple[dict[str, dict], list[str], list[str]]:
    """Marques du SHOM et d'OpenSeaMap appariées, par le nom puis au plus proche (voisins réciproques à moins de
    RAYON_M), par famille. Rend {inspireid: nœud OSM}, les écarts de position et les désaccords d'attributs ; un
    attribut nul au SHOM et connu d'OpenSeaMap est noté dans le nœud (« pris ») pour être repris. `gardes` :
    identifiants SHOM dont seuls les paires, écarts et désaccords sont rendus (toutes les marques sinon)."""
    familles = (([m for c in shom if c[:3] in ("boy", "bcn") for m in shom[c]]
                 + [m for m in shom["lndmrk"] if m["lights"]],
                 [e for e in osm if e["seamark:type"].split("_")[0] in ("buoy", "beacon", "light")]),
                (shom["morfac"], [e for e in osm if e["seamark:type"] == "mooring"]),
                (epaves["wrecks"] + epaves["obstrn"], [e for e in osm if e["seamark:type"] in ("wreck", "obstruction")]))
    paires, positions, desaccords = {}, [], []
    feux, voyants = ({m["inspireid"]: m for m in shom[c]} for c in ("lights", "topmar"))
    for du_shom, d_osm in familles:
        noms = {e["seamark:name"]: e for e in d_osm if e.get("seamark:name")}
        trouves = {m["inspireid"]: noms[m["objnam"]] for m in du_shom if m.get("objnam") in noms}
        a = [m for m in du_shom if m["inspireid"] not in trouves]
        b = [e for e in d_osm if e["id"] not in {e["id"] for e in trouves.values()}]
        trouves |= {a[i]["inspireid"]: b[j] for i, j in apparier(np.array([m["xy"] for m in a]).reshape(-1, 2),
                                                               np.array([e["xy"] for e in b]).reshape(-1, 2), RAYON_M)}
        if gardes is not None:
            du_shom = [m for m in du_shom if m["inspireid"] in gardes]
            trouves = {i: e for i, e in trouves.items() if i in gardes}
        for m in du_shom:
            nom = f"{m.get('objnam') or m.get('nom') or ''} {m['inspireid']} ({m['xy'][0]:.0f} / {m['xy'][1]:.0f})".strip()
            if (e := trouves.get(m["inspireid"])) is None:
                positions.append(f"{nom} : sans pendant dans OpenSeaMap")
                continue
            positions.append(f"{nom} ↔ OSM node/{e['id']} : {np.hypot(*np.subtract(e['xy'], m['xy'])):.1f} m")
            if "seamark:type" not in e or e["seamark:type"] in ("mooring", "wreck", "obstruction"):
                continue
            classe = next(c for c in shom if m in shom[c]).upper()
            for genre, objet, selon in zip(("marque", "voyant", "feu"), (
                    {**m, "classe": classe}, voyants.get((m.get("topmar") or "").split(",")[0]),
                    feux.get((m.get("lights") or "").split(",")[0])), selon_osm(e)):
                if objet is None:
                    if any(not nul(v) for v in selon.values()):
                        desaccords.append(f"{nom} : {genre} dans OpenSeaMap, absent du SHOM ; non créé")
                    continue
                for champ, valeur in selon.items():
                    if nul(valeur) or champ not in objet or (champ == "classe" and classe == "LNDMRK"):
                        continue
                    if nul(objet[champ]):
                        e.setdefault("pris", {})[(objet["inspireid"], champ)] = valeur
                        desaccords.append(f"{nom}, {champ} : SHOM néant, OpenSeaMap {valeur} ; retenu : OpenSeaMap")
                    elif texte(objet[champ]) != texte(valeur):
                        desaccords.append(f"{nom}, {champ} : SHOM {texte(objet[champ])}, OpenSeaMap {texte(valeur)} ; "
                                          "retenu : SHOM")
            if any(k.startswith("seamark:fog_signal") for k in e) and not m.get("fogsig"):
                desaccords.append(f"{nom} : signal de brume dans OpenSeaMap ({e.get('seamark:fog_signal:category')}, "
                                  f"{e.get('seamark:fog_signal:period')} s), absent du SHOM ; non créé")
        paires |= trouves
    return paires, positions, desaccords


def apparies(fiche: dict, emprise, shom: dict, epaves: dict) -> tuple[dict[str, dict], list[str], list[str]]:
    """rapprocher() pour les marques retenues (`shom`, `epaves`), fait sur les abords du contour (ABORDS) avec les deux
    sources entières : l'appariement ne dépend pas du tracé du contour. Un nœud d'OSM juste hors du contour perdait sa
    marque du SHOM, juste dedans (LHV-RADRFL-0002 : nœud à 0,41 m dehors depuis le sommet 5 recalé du 14/11/2026)."""
    abords = emprise.buffer(ABORDS)
    # Les aides admises hors du patch ne sont pas appariées : leurs attributs et leur réflecteur d'OSM n'ont pas la
    # source SHOM que le contrôle du maître exige hors du contour (A21 : OSM node/671277998 ; maître d'Antifer du gel 3).
    gardes = {m["inspireid"] for c in (*shom.values(), *epaves.values()) for m in c
              if emprise.contains(shapely.Point(m["xy"]))}
    return rapprocher(lire_shom(SHOM, abords), lire_shom(EPAVES, abords),
                      lire_osm(SOURCES / fiche["sources"]["osm"], abords)[0], gardes)


# --- Dessin ----------------------------------------------------------------------------------------------------------

def dessiner(fiche: dict, emprise, chemin: Path) -> dict[str, list[dict]]:
    """Objets de la navigation par table, avec la table ids entière ; un objet déjà au maître garde son id_monde."""
    code, niveaux, nav = fiche["zone"]["code"], fiche["niveaux"], fiche["navigation"]
    hauteur_monde = nav["pm_carte"] - niveaux["pm95"]    # à ajouter à une hauteur des sources
    sonde_monde = niveaux["zh"] - niveaux["zh_carte"]    # à ajouter à une profondeur des sources
    shom, epaves = lire_shom(SHOM, emprise, nav.get("hors_patch", ())), lire_shom(EPAVES, emprise)
    _, voies, date_osm = lire_osm(SOURCES / fiche["sources"]["osm"], emprise)
    paires, _, _ = apparies(fiche, emprise, shom, epaves)
    pris = {cle: (valeur, e["id"]) for e in paires.values() for cle, valeur in e.get("pris", {}).items()}

    # Identifiants : ceux du maître sont gardés (clé : couche, source première de SORIND, OBJNAM, rang), un nouveau
    # suit tous les autres ; un objet de la fiche dont la source ou le nom change y garde le sien (`id_monde`).
    # shortcut: si le dernier numéro d'une classe disparaît des sources, il peut être redonné à la régénération
    # suivante ; tenir un compteur par classe dans le maître le jour où une marque est retirée.
    ids = lire_ids(chemin)
    presentes = set(pyogrio.list_layers(chemin)[:, 0])
    # Les amers de l'étape 7 partagent LNDMRK_P : seuls les supports de feu sont à la navigation, reconnus à leurs feux
    # (le SHOM ne leur donne pas toujours FUNCTN 33 : « 32,33 » à une tour radar, rien à une cheminée).
    porteurs = {o["id_support"] for o in lire(chemin, "LIGHTS_P")} if "LIGHTS_P" in presentes else set()
    anciens, vus, remontees, poses = {}, {}, {}, {}
    for table in NAVIGATION:
        for o in lire(chemin, table) if table in presentes else []:
            if table != "LNDMRK_P" or o["id_monde"] in porteurs:
                cle = (table, o["SORIND"].split(" ; ")[0], o.get("OBJNAM"))
                anciens[(*cle, vus.setdefault(cle, 0))] = o["id_monde"]
                vus[cle] += 1
            if table == "LNDMRK_P":   # modèle, cap et modèle porteur d'un amer : étape 7 (terre.py), gardés ici
                poses[o["id_monde"]] = {c: o.get(c) for c in ("x3d_modele", "x3d_cap", "x3d_dans")}
            if table in ("WRECKS_P", "OBSTRN_P") and o["ecart"]:
                remontees[o["SORIND"]] = o   # épave ou obstruction déjà remontée au fond : écart protégé (§ 7.11.4)
    garde = {i: f for i, f in ids.items() if i not in anciens.values()}
    numeros = {}
    for i in ids:
        numeros[i.split("-")[1]] = max(numeros.get(i.split("-")[1], 0), int(i.rsplit("-", 1)[1]))
    fidn = max(ids.values(), default=0)
    objets = {table: [] for table in NAVIGATION} | {"ids": [{"id_monde": i, "fidn": f} for i, f in garde.items()]}
    if "LNDMRK_P" in presentes:
        objets["LNDMRK_P"] = [o for o in lire(chemin, "LNDMRK_P") if o["id_monde"] not in porteurs]
    vus = {}

    def objet(couche: str, geometrie, source: str, date: str, **attributs) -> str:
        nonlocal fidn
        champs = gabarit.SCHEMA[couche][1]
        attributs = {c: {"int32": lambda v: int(float(v)), "float64": float, "bool": bool, "object": str}[champs[c]](v)
                     for c, v in attributs.items() if not nul(v)}
        cle = (couche, source.split(" ; ")[0], attributs.get("OBJNAM"))
        id_monde = attributs.pop("id_monde", None) or anciens.get((*cle, vus.setdefault(cle, 0)))
        vus[cle] = vus.get(cle, 0) + 1
        if id_monde is None:
            numeros[couche[:6]] = numeros.get(couche[:6], 0) + 1
            id_monde = f"{code}-{couche[:6]}-{numeros[couche[:6]]:04d}"
        if id_monde not in ids:
            fidn += 1
        objets[couche].append({"geometry": geometrie, "id_monde": id_monde, "SORIND": source, "SORDAT": date,
                               "ecart": False, **poses.get(id_monde, {}), **attributs})
        objets["ids"].append({"id_monde": id_monde, "fidn": ids.get(id_monde, fidn)})
        return id_monde

    def du_shom(couche: str, m: dict, **attributs) -> str:
        """Objet du SHOM : ses champs sont les acronymes S-57 ; hauteur ramenée à la PM du coefficient 95 du monde."""
        champs, source = gabarit.SCHEMA[couche][1], f"SHOM Balisage maritime {m['inspireid']}"
        valeurs = {c.upper(): v for c, v in m.items() if c.upper() in champs and not nul(v)}
        for (identifiant, champ), (valeur, noeud) in pris.items():
            if identifiant == m["inspireid"]:
                valeurs[champ.upper()] = valeur
                source += f" ; {champ.upper()} OSM node/{noeud}"
        if "HEIGHT" in valeurs:
            valeurs["HEIGHT"] = round(float(valeurs["HEIGHT"]) + hauteur_monde, 2)
        if sommet := nav.get("sommets", {}).get(m["inspireid"]):   # amer dont la fiche donne le sommet, en m NM
            valeurs |= {"HEIGHT": round(sommet["cote"] - niveaux["pm95"], 2), "ecart": True,
                        "ecart_motif": sommet["motif"]}
            source += f" ; HEIGHT {sommet['source']}"
        if couche == "LIGHTS_P":
            if attributs["id_support"].split("-")[1].startswith("BOY"):
                valeurs.pop("HEIGHT", None)   # interdit à un feu flottant (UOC, § 12.8.1)
            periode = PERIODE_SCINTILLANT.get(valeurs.get("LITCHR"))
            if periode and "SIGPER" not in valeurs and valeurs.get("SIGGRP") in (None, "(1)"):
                valeurs["SIGPER"] = periode
                source += " ; SIGPER AISM R0110"
            for limite in ("SECTR1", "SECTR2"):   # le SHOM écrit parfois 360° (Antifer) : même relèvement que 0°
                if valeurs.get(limite) == 360:
                    valeurs[limite] = 0.0
        if couche[:6] in {entree["s57"]["classe"] for entree in banque_choisir.catalogue().values() if "s57" in entree}:
            try:
                valeurs["x3d_modele"] = banque_choisir.choisir(couche[:6], valeurs)
            except LookupError:
                pass   # listée par les contrôles
        return objet(couche, shapely.Point(m["xy"]), source, DATE_SHOM, **valeurs | attributs)

    # --- Ducs-d'Albe et pieux : SHOM, puis relevés de la fiche ; cote au MNS quand il la donne.
    points = [m["xy"] for m in shom["morfac"]] + [tuple(d["point"]) for d in nav["ducs"]]
    x0, y0, x1, y1 = shapely.MultiPoint(points).buffer(2 * RAYON_COTE).bounds
    boite = (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1))
    mns, transformation = mosaique(SOURCES / fiche["sources"]["relief"], "mns", boite, 1.0)
    X, Y = (np.asarray(v).reshape(mns.shape) for v in rasterio.transform.xy(transformation, *np.indices(mns.shape)))

    def cote(xy) -> float | None:
        pres = np.hypot(X - xy[0], Y - xy[1]) < RAYON_COTE
        sommet = np.nanmax(np.where(pres, mns, np.nan), initial=-np.inf) - niveaux["nm_ign69"]
        return round(float(sommet), 2) if niveaux["pm95"] < sommet < COTE_MAX else None

    ducs = {m["xy"]: du_shom("MORFAC_P", m, x3d_hauteur=nav.get("cotes", {}).get(m["inspireid"]) or cote(m["xy"]))
            for m in shom["morfac"]}
    for d in nav["ducs"]:   # `source` et `date` : ceux d'un relevé qui n'est pas fait sur la BD ORTHO
        ducs[tuple(d["point"])] = objet(
            "MORFAC_P", shapely.Point(d["point"]), d.get("source", "IGN BD ORTHO 20 cm, relevé de la fiche (ESTIME)"),
            d.get("date", nav["date_ortho"]), CATMOR=d["catmor"], x3d_hauteur=d.get("cote") or cote(d["point"]))

    # --- Bouées, balises, amers porteurs de feu, et leurs esclaves.
    ouvrages = {o["id_monde"]: o["geometry"] for table in ("SLCONS_A", "SLCONS_L") for o in lire(chemin, table)}
    ouvrages |= {i: shapely.Point(xy) for xy, i in ducs.items()}
    esclaves = {c: {m["inspireid"]: m for m in shom[c]} for c in ("topmar", "lights", "fogsig")}
    for couche in ("boylat", "boycar", "boyspp", "bcnlat", "bcncar", "bcnspp", "lndmrk"):
        for m in shom[couche]:
            if couche == "lndmrk" and not m["lights"]:
                continue   # amer sans feu : étape 7
            support = None
            if couche.startswith("bcn"):   # § 7.6.3 : l'ouvrage ou le duc-d'Albe le plus proche, dans la tolérance
                proche = min(ouvrages, key=lambda i: ouvrages[i].distance(shapely.Point(m["xy"])))
                support = proche if ouvrages[proche].distance(shapely.Point(m["xy"])) < TOLERANCE_SUPPORT else None
            porteur = du_shom(f"{couche.upper()}_P", m, id_support=support)
            for champ, table in (("topmar", "TOPMAR_P"), ("lights", "LIGHTS_P"), ("fogsig", "FOGSIG_P")):
                for identifiant in filter(None, (m.get(champ) or "").split(",")):
                    if identifiant not in nav.get("non_repris", {}):
                        du_shom(table, esclaves[champ][identifiant] | {"xy": m["xy"]}, id_support=porteur)
            if (e := paires.get(m["inspireid"])) and e.get("seamark:radar_reflector") == "yes":
                objet("RADRFL_P", shapely.Point(m["xy"]), f"OSM node/{e['id']}", date_osm, id_support=porteur)
    for m in shom["morfac"]:   # feux portés par un duc-d'Albe du SHOM (Port 2000 : deux)
        for identifiant in filter(None, (m.get("lights") or "").split(",")):
            du_shom("LIGHTS_P", esclaves["lights"][identifiant] | {"xy": m["xy"]}, id_support=ducs[m["xy"]])

    # --- Épaves et obstructions : brassiage sous le ZH réel ; découvrante si le brassiage est négatif (WATLEV 4,
    # CATWRK 5 : coque visible, comme OpenSeaMap le dit de la seule épave qu'il porte), immergée sinon (WATLEV 3) ;
    # QUASOU 6 : « brassiage minimal connu ». Une sonde déjà remontée au maître est gardée tant qu'elle reste au-dessus
    # du fond : fonds.py abaisse le fond du MNT maître à cette sonde, et la refaire sur lui la remonterait d'un
    # décimètre à chaque passe, MNT compris (gel 2). Brassiage inconnu à la source (« brassiage inconnu ») : QUASOU 2,
    # ni VALSOU ni WATLEV (UOC 4.4.0, § 6.2.2, tableau 6.3 : WATLEV 3 ou 4, VALSOU vide) ; l'export les exigeant,
    # la fiche les propose ([navigation.propositions]).
    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as fichier:
        z = fichier.read(1)
        for couche, table in (("wrecks", "WRECKS_P"), ("obstrn", "OBSTRN_P")):
            for m in epaves[couche]:
                sonde, fond = round(m["brassiage"] + sonde_monde, 2), niveaux["zh"] - z[fichier.index(*m["xy"])]
                source = f"SHOM Épaves et obstructions {m['inspireid'].replace(' ', '')} (CC BY-SA 4.0)"
                enfouie, deja = sonde >= fond, remontees.get(source)
                valsou, motif = (deja["VALSOU"], deja["ecart_motif"]) if deja and deja["VALSOU"] < fond else (
                    np.floor(fond * 10 - 1) / 10,
                    f"sonde source {sonde:.2f} m sous le fond du MNT maître ({fond:.2f} m) : remontée au-dessus du fond")
                inconnu = nul(m["brassiage"])
                objet(table, shapely.Point(m["xy"]), source, DATE_EPAVES,
                      OBJNAM=m.get("nom"), VALSOU=valsou if enfouie else sonde, QUASOU=2 if inconnu else 6,
                      WATLEV=None if inconnu else 4 if m["brassiage"] < 0 else 3, INFORM=m.get("caract_obj"),
                      CATWRK=5 if table == "WRECKS_P" and m["brassiage"] < 0 else None, ecart=enfouie,
                      ecart_motif=motif if enfouie else None)

    # --- Postes : objets « berth » d'OSM (point au centre de la surface, ou au milieu d'une voie ouverte : ponton de
    # plaisance), puis ceux de la fiche.
    for voie, (etiquettes, ligne) in voies.items():
        if etiquettes.get("seamark:type") == "berth" and emprise.contains(ligne.centroid):
            centre = (shapely.Polygon(ligne).centroid if ligne.is_closed and len(ligne.coords) >= 4
                      else ligne.interpolate(0.5, normalized=True))
            objet("BERTHS_P", shapely.Point(np.round(centre.coords[0], 2)), f"OSM way/{voie}",
                  date_osm, OBJNAM=etiquettes.get("seamark:name"),
                  INFORM=etiquettes.get("description") or etiquettes.get("note"))
    for p in nav["postes"]:
        objet("BERTHS_P", shapely.Point(p["point"]), p["source"], p.get("date", date_osm), OBJNAM=p["nom"],
              id_monde=p.get("id_monde"))

    # --- Pontons flottants : la plus longue partie en eau de chaque voie OSM, puis ceux de la fiche.
    solide = shapely.union_all([o["geometry"] for table in ("LNDARE_A", "SLCONS_A") for o in lire(chemin, table)])
    for voie, (etiquettes, ligne) in voies.items():
        if etiquettes.get("man_made") == "pier" and etiquettes.get("floating") == "yes":
            parties = shapely.get_parts(ligne.intersection(emprise).difference(solide.buffer(MARGE_OUVRAGE)))
            en_eau = max(parties, key=shapely.length, default=None)
            if en_eau is not None and en_eau.length >= PONTON_MIN:
                objet("PONTON_L", shapely.set_precision(en_eau, 0.01), f"OSM way/{voie}", date_osm,
                      OBJNAM=etiquettes.get("ref"))
    for p in nav["pontons"]:   # `source` et `date` : ceux d'un relevé qui n'est pas fait sur la BD ORTHO
        objet("PONTON_L", shapely.LineString(p["ligne"]),
              f"{p.get('source', 'IGN BD ORTHO 20 cm, relevé de la fiche (ESTIME)')} : {p['lieu']}",
              p.get("date", nav["date_ortho"]))

    # --- Alignement à deux marques (UOC, § 10.1.1, tableau 10.1 et figure 10, cas 1) : l'axe est la droite des deux
    # feux ; route recommandée (RECTRC, CATTRK 1 : sur des marques fixes) du large, au contour, jusqu'au bout Est de la
    # voie OSM ; ligne de navigation (NAVLNE, CATNAV 3 : alignement portant une route recommandée) de là au feu
    # postérieur, par le feu antérieur. ORIENT : l'orientation publiée, que porte la voie OSM. Sans voie OSM (`osm`
    # absent), l'orientation est celle que le plan du SHOM écrit sur la ligne (`orient`, `source`, `date`) et la route
    # va du début du tracé du plan (`debut`, ramené sur l'axe) au bord de l'eau du maître, ou au feu antérieur s'il est
    # en eau. Avec `rectrc` (Antifer) : la route recommandée du SHOM (Réglementation de la navigation), coupée au
    # contour, avec son orientation et son sens (TRAFIC) ; `navlne` : la ligne de navigation du SHOM qui la prolonge par
    # les deux feux, citée dans SORIND. `alignement` : une table ou une liste ; absent, aucun (un alignement dont les
    # sources se contredisent n'est pas écrit). Supports des feux : toute marque du SHOM.
    alignements = nav.get("alignement", [])
    for alignement in [alignements] if isinstance(alignements, dict) else alignements:
        feux = [alignement[feu] for feu in ("feu_avant", "feu_arriere")]
        avant, arriere = (np.array(next(m["xy"] for c in shom for m in shom[c] if m["inspireid"] == feu)) for feu in feux)
        trafic = None
        if "rectrc" in alignement:
            meta, _, wkb, valeurs = pyogrio.raw.read(REGLEMENTATION / "RECTRC_line.shp",
                                                     where=f"inspireId = '{alignement['rectrc']}'")
            route = dict(zip(meta["fields"], (v[0] for v in valeurs)))
            (ligne,) = shapely.from_wkb(wkb)
            route_monde = shapely.LineString(np.column_stack(geo.geo_vers_monde(*np.array(ligne.coords)[:, ::-1].T)))
            coupee = route_monde.intersection(emprise)
            debut, bout = sorted((coupee.coords[0], coupee.coords[-1]), key=lambda p: -np.hypot(*np.subtract(p, avant)))
            orientation, trafic = float(route["ORIENT"]), route.get("TRAFIC")
            source = (f"SHOM Réglementation de la navigation {alignement['rectrc']}, {alignement['navlne']} ; "
                      f"SHOM Balisage maritime {', '.join(feux)}")
            date = DATE_REGLEMENTATION
        elif "osm" in alignement:
            etiquettes, voie = voies[alignement["osm"]]
            orientation = float(etiquettes["seamark:navigation_line:orientation"])
            axe = shapely.LineString([avant, avant + 20000.0 * (avant - arriere) / np.hypot(*(avant - arriere))])
            axe = min(shapely.get_parts(axe.intersection(emprise)), key=lambda g: g.distance(shapely.Point(avant)))
            debut = min(axe.coords)
            bout = axe.interpolate(axe.project(shapely.Point(max(voie.coords)))).coords[0]   # bout Est de la voie, sur l'axe
            source, date = f"OSM way/{alignement['osm']} (orientation) ; SHOM Balisage maritime {', '.join(feux)}", date_osm
        else:
            orientation, u = alignement["orient"], (avant - arriere) / np.hypot(*(avant - arriere))
            debut = tuple(arriere + u * np.dot(np.subtract(alignement["debut"], arriere), u))
            terre = shapely.LineString([debut, avant]).intersection(solide)
            bout = min(shapely.get_coordinates(terre), key=lambda p: np.hypot(*(p - debut)), default=avant)
            source = f"{alignement['source']} ; SHOM Balisage maritime {', '.join(feux)}"
            date = alignement["date"]
        objet("RECTRC_L", shapely.set_precision(shapely.LineString([debut, bout]), 0.01), source, date,
              CATTRK=1, ORIENT=orientation, TRAFIC=trafic)
        trace = [bout, avant, arriere] if np.hypot(*np.subtract(bout, avant)) > 0.01 else [avant, arriere]
        objet("NAVLNE_L", shapely.set_precision(shapely.LineString(trace), 0.01), source, date,
              CATNAV=3, ORIENT=orientation)

    # --- Propositions de la fiche ([navigation.propositions]) : attributs que les sources ne donnent pas, écrits au
    # maître et marqués `ecart` avec leur motif, pour la relecture.
    propositions = dict(nav.get("propositions", {}))
    for o in (o for table in NAVIGATION for o in objets[table] if o["id_monde"] in propositions):
        p = propositions.pop(o["id_monde"])
        o |= {c: v for c, v in p.items() if c != "motif"} | {"ecart": True, "ecart_motif": p["motif"]}
    assert not propositions, f"[navigation.propositions] : objets absents de la navigation, {sorted(propositions)}"
    return objets


def ecrire(chemin: Path, objets: dict[str, list[dict]]) -> None:
    """Remplace ces tables du maître, sans toucher aux autres : même écriture que gabarit.creer, table par table."""
    for table, lignes in objets.items():
        geometrie, champs = gabarit.SCHEMA[table]
        if inconnus := {c for ligne in lignes for c in ligne} - set(champs) - {"geometry"}:
            raise ValueError(f"{table} : champs hors gabarit {sorted(inconnus)}")
        valeurs = {c: [None if nul(ligne.get(c)) else ligne[c] for ligne in lignes] for c in champs}
        with gabarit.date_fixe():
            pyogrio.raw.write(
                chemin, shapely.to_wkb(np.array([ligne["geometry"] for ligne in lignes], dtype=object)) if geometrie else None,
                [np.array([np.zeros(1, type_)[0] if v is None else v for v in valeurs[c]], dtype=type_)
                 for c, type_ in champs.items()], list(champs),
                field_mask=[np.array([v is None for v in valeurs[c]], dtype=bool) for c in champs],
                layer=table, driver="GPKG", geometry_type=geometrie, crs=gabarit.scr() if geometrie else None)



def refaire_a_neuf(chemin: Path) -> None:
    """Refait le GeoPackage d'un trait : ses octets ne dépendent plus du fichier de départ. Les tables du système
    perdent l'ordre que leur laissent les réécritures de tables (lignes remises dans l'ordre de leur clé), puis
    `VACUUM INTO` et remplacement ; le cookie de schéma, qui suit celui du fichier de départ, est remis à 1."""
    cles = {"gpkg_contents": "table_name", "gpkg_ogr_contents": "table_name", "gpkg_geometry_columns": "table_name",
            "gpkg_extensions": "table_name, column_name, extension_name", "sqlite_sequence": "name"}
    neuf = chemin.with_name(chemin.name + ".neuf")
    neuf.unlink(missing_ok=True)
    base = sqlite3.connect(chemin)
    for table, cle in cles.items():
        base.execute(f"CREATE TEMP TABLE rangee AS SELECT * FROM {table} ORDER BY {cle}")
        base.execute(f"DELETE FROM {table}")
        base.execute(f"INSERT INTO {table} SELECT * FROM rangee ORDER BY rowid")
        base.execute("DROP TABLE rangee")
    base.commit()
    base.execute("VACUUM INTO ?", (str(neuf),))
    base.close()
    base = sqlite3.connect(neuf)
    base.execute("PRAGMA schema_version = 1")
    base.close()
    os.replace(neuf, chemin)


# --- Contrôles -------------------------------------------------------------------------------------------------------

def controler(zone: str, fiche: dict, emprise, chemin: Path, repere: str = REPERE) -> dict[str, list[dict]]:
    niveaux, nav = fiche["niveaux"], fiche["navigation"]
    admis = admis_hors_patch(fiche)   # identifiants SHOM des aides et des amers admis hors du patch, et leur motif
    maitre = controler_maitre(chemin, fiche["zone"]["code"], emprise, admis)
    print("  objets :", ", ".join(f"{table} {len(maitre[table])}" for table in NAVIGATION if maitre[table]))
    objets = {o["id_monde"]: o | {"table": table} for table in gabarit.COUCHES for o in maitre[table]}
    hors = {o["id_monde"]: motif for o in objets.values() for i, motif in admis.items()
            if str(o["SORIND"]).startswith(f"SHOM Balisage maritime {i}")}

    # Gels : identifiants tels qu'au repère git ; squelette et fonds : écarts listés par main, sans arrêt.
    gel = subprocess.run(["git", "show", f"{repere.format(zone=zone)}:maitres/{zone}/maitre.gpkg"], cwd=RACINE,
                         capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as dossier:
        (Path(dossier) / "gel.gpkg").write_bytes(gel)
        avant = lire_ids(Path(dossier) / "gel.gpkg")
    apres = {o["id_monde"]: o["fidn"] for o in maitre["ids"]}
    ok(all(apres.get(i) == f for i, f in avant.items()),
       f"les {len(avant)} identifiants du gel gardés, aucun FIDN réattribué ; {len(apres) - len(avant)} nouveaux")
    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as fichier:   # fond sous les bouées et les obstacles
        z = fichier.read(1)
        grille = shapely.box(*fichier.bounds)   # une aide admise hors du rectangle n'a pas de fond lu (§ 7.8.5)
        fond = {i: float(niveaux["zh"] - z[fichier.index(o["geometry"].x, o["geometry"].y)])
                for i, o in objets.items() if o["table"][:3] in ("BOY", "WRE", "OBS") and grille.contains(o["geometry"])}

    # Flottants en eau, fixes portés.
    solide = shapely.union_all([o["geometry"] for table in ("LNDARE_A", "SLCONS_A") for o in maitre[table]])
    flottants = [o for o in objets.values() if o["table"][:3] in ("BOY", "PON")]
    ok(not [o["id_monde"] for o in flottants if o["geometry"].intersects(solide)],
       f"{len(flottants)} bouées et pontons en eau, hors terres et ouvrages")
    balises = [o for o in objets.values() if o["table"].startswith("BCN")]
    # Balise en eau qui est sa propre structure (pieu, tourelle) ou dont le support n'est pas au maître : admise une à
    # une par la fiche ([navigation.sans_support], identifiant SHOM et motif).
    libres = {o["id_monde"]: motif for o in balises for i, motif in nav.get("sans_support", {}).items()
              if str(o["SORIND"]).startswith(f"SHOM Balisage maritime {i}")}
    ok(all(o["id_support"] or solide.contains(o["geometry"]) or o["id_monde"] in hors or o["id_monde"] in libres
           for o in balises),
       f"{len(balises)} balises : aucune en pleine eau sans support, hors celles que la fiche admet hors du patch ou "
       f"sans support ({len(libres)})")
    portes = [o for o in objets.values() if o["id_support"]]
    ok(all(o["id_support"] in objets and o["geometry"].distance(objets[o["id_support"]]["geometry"])
           < TOLERANCE_SUPPORT for o in portes), f"{len(portes)} objets portés, chacun à moins de 20 m de son support")
    esclaves = [o for t in ("TOPMAR_P", "LIGHTS_P", "FOGSIG_P", "RADRFL_P") for o in maitre[t]]
    ok(all(o["id_support"] and o["geometry"].equals(objets[o["id_support"]]["geometry"]) for o in esclaves),
       f"{len(esclaves)} voyants, feux, signaux de brume et réflecteurs : chacun sur son support")
    catalogue = banque_choisir.catalogue()
    defaut = max(e["dimensions"]["enfoncement"] for e in catalogue.values() if e.get("famille") == "bouee")
    bouees = [o for o in objets.values() if o["table"].startswith("BOY")]
    tirants = {o["id_monde"]: catalogue[o["x3d_modele"]]["dimensions"]["enfoncement"] if o["x3d_modele"] else defaut
               for o in bouees}   # sans modèle : ESTIME, le plus grand enfoncement des bouées de la banque
    sans_fond = sorted(set(tirants) - set(fond))
    ok(all(fond[i] >= t for i, t in tirants.items() if i in fond),
       f"{len(bouees)} bouées : fond au ZH d'au moins leur tirant d'eau ({min(tirants.values()):.2f} à "
       f"{max(tirants.values()):.2f} m) ; le moins profond {min(fond[i] for i in tirants if i in fond):.1f} m"
       + (f" ; hors de la grille du MNT, sans fond lu : {', '.join(sans_fond)}" if sans_fond else ""))
    obstacles = maitre["WRECKS_P"] + maitre["OBSTRN_P"]
    ok(all(not nul(o["VALSOU"]) and o["VALSOU"] < fond[o["id_monde"]] for o in obstacles),
       f"{len(obstacles)} épaves et obstructions cotées, au-dessus du fond du MNT maître")
    feux = [o for o in objets.values() if o["table"] == "LIGHTS_P"]
    ok(all(nul(o["SECTR1"]) == nul(o["SECTR2"]) and (nul(o["SECTR1"]) or (
        0 <= o["SECTR1"] < 360 and 0 <= o["SECTR2"] < 360 and o["SECTR1"] != o["SECTR2"])) for o in feux),
       f"secteurs fermés : {sum(not nul(o['SECTR1']) for o in feux)} feux à secteur, deux limites chacun")
    # Alignement : la ligne passe par ses deux feux, et le relèvement vrai de l'un à l'autre est son orientation.
    for o in maitre["NAVLNE_L"]:
        (xa, ya), (xp, yp) = o["geometry"].coords[-2:]   # feu antérieur, feu postérieur
        releve = (np.degrees(np.arctan2(xp - xa, yp - ya)) + geo.convergence(xa, ya)) % 360.0
        bouts = shapely.MultiPoint(o["geometry"].coords[-2:])
        marques = [s["id_monde"] for s in objets.values() if (s["table"] == "LNDMRK_P" or s["table"][:3] in ("BCN", "BOY"))
                   and s["geometry"].distance(bouts) < 0.01]
        ok(len(marques) == 2 and abs(releve - o["ORIENT"]) < ECART_ALIGNEMENT,
           f"alignement {o['id_monde']} par ses deux marques ({', '.join(marques)}) : feu postérieur relevé du feu "
           f"antérieur au {releve:.2f}° vrai, à {np.hypot(xp - xa, yp - ya):.0f} m, pour ORIENT {o['ORIENT']:g}°")

    # Listes pour la relecture : rien n'arrête l'outil.
    def liste(titre: str, lignes: list[str]) -> None:
        print(f"  {titre} : {len(lignes)}" + "".join(f"\n    {ligne}" for ligne in lignes))

    def nom(o: dict) -> str:
        porteur = objets.get(o["id_support"], {}) if o["table"] in ("LIGHTS_P", "TOPMAR_P") else {}
        return (f"{o['id_monde']} {o.get('OBJNAM') or porteur.get('OBJNAM') or ''} "
                f"({o['geometry'].centroid.x:.0f} / {o['geometry'].centroid.y:.0f})")

    liste("aides et amers hors du contour du patch, admis par la fiche", [f"{nom(objets[i])} : {motif}"
                                                                   for i, motif in hors.items()])
    liste("balises en eau sans support, admises par la fiche", [f"{nom(objets[i])} : {motif}"
                                                              for i, motif in libres.items()])
    if nav.get("non_repris"):
        liste("objets du SHOM non repris, écartés par la fiche", [f"{i} : {m}" for i, m in nav["non_repris"].items()])

    liste("feux (caractère, support)", [f"{nom(o)} {caractere(o)}"
                                        + (f" secteur {o['SECTR1']:g}-{o['SECTR2']:g}" if not nul(o["SECTR1"]) else "")
                                        + f" sur {o['id_support']}" for o in feux])
    incomplets = []
    for o in feux:
        fixe = not o["id_support"].split("-")[1].startswith("BOY")
        manque = [c for c in ("LITCHR", "COLOUR", "VALNMR") if nul(o[c])] + (["HEIGHT"] if fixe and nul(o["HEIGHT"]) else [])
        if nul(o["SIGPER"]) and not (o["LITCHR"] in (1, 4, 5, 6) and o["SIGGRP"] in (None, "", "(1)")):
            manque.append("SIGPER")
        if manque:
            incomplets.append(f"{nom(o)} : sans {', '.join(manque)}")
    liste("feux à compléter (rythme, couleur, portée ; hauteur pour un feu fixe)", incomplets)
    liste("marques sans modèle de la banque", [
        nom(o) + " " + ", ".join(f"{c}={o[c]}" for c in ("BOYSHP", "BCNSHP", "TOPSHP", "CATLAM", "COLOUR", "COLPAT")
                                 if not nul(o.get(c)))
        for o in objets.values() if o["table"][:3] in ("BOY", "BCN", "TOP") and not o["x3d_modele"]])
    liste("ducs-d'Albe et pieux sans cote au LiDAR HD", [nom(o) for o in objets.values()
                                                         if o["table"] == "MORFAC_P" and nul(o["x3d_hauteur"])])
    liste("écarts marqués", [f"{nom(o)} : {o['ecart_motif']}" for o in objets.values()
                             if o["table"] in NAVIGATION and o["ecart"]])
    shom, epaves = lire_shom(SHOM, emprise, admis), lire_shom(EPAVES, emprise)
    _, positions, desaccords = apparies(fiche, emprise, shom, epaves)
    liste("écart de position SHOM ↔ OpenSeaMap", positions)
    liste("désaccords d'attributs SHOM ↔ OpenSeaMap", desaccords)
    du_shom = {m["inspireid"]: m for m in shom["lights"]}
    liste("feux ↔ NGA Pub 114", [
        f"{p['numero']} : " + ("conforme" if all(texte(a) == texte(b) or (nul(a) and not b) for a, b in zip(
            (du_shom[p["feu"]][c] for c in ("litchr", "siggrp", "sigper", "colour", "height", "valnmr")), p["attendu"]))
            else f"ÉCART, SHOM {[du_shom[p['feu']][c] for c in ('litchr', 'siggrp', 'sigper', 'colour', 'height', 'valnmr')]}, "
                 f"Pub 114 {p['attendu']}") for p in nav["pub114"]])
    return maitre


# --- Aperçus ---------------------------------------------------------------------------------------------------------

def tracer(axe, maitre: dict, convergence: float, noms: bool) -> None:
    """Navigation du maître sur un fond déjà posé : symboles simples, secteurs des feux, alignement, noms."""
    objets = {o["id_monde"]: o for table in NAVIGATION for o in maitre[table]}
    for table, style in (("PONTON_L", {"color": "orange", "lw": 1.5}), ("RECTRC_L", {"color": "black", "lw": 1.0}),
                         ("NAVLNE_L", {"color": "black", "lw": 1.0, "ls": "--"})):
        for o in maitre[table]:
            axe.plot(*np.array(o["geometry"].coords).T, **style)
    for table, forme, taille in (("BOYLAT_P", "o", 7), ("BOYCAR_P", "D", 7), ("BOYSPP_P", "X", 7), ("BCNLAT_P", "^", 6),
                                 ("BCNCAR_P", "^", 6), ("BCNSPP_P", "^", 6), ("MORFAC_P", "s", 4), ("LNDMRK_P", "*", 9),
                                 ("WRECKS_P", "+", 9), ("OBSTRN_P", "x", 7), ("BERTHS_P", "$B$", 7)):
        for o in maitre[table]:
            couleur = TEINTES.get(str(o.get("COLOUR")).split(",")[0], "white")
            axe.plot(o["geometry"].x, o["geometry"].y, marker=forme, ls="none", mfc=couleur, mec="black", mew=0.6,
                     ms=taille)
            libelle = o.get("OBJNAM") or ("" if table == "MORFAC_P" else o["id_monde"].split("-", 1)[1])
            if table in ("WRECKS_P", "OBSTRN_P"):
                libelle = f"{libelle} {o['VALSOU']:g}".strip()
            if noms and libelle:
                axe.annotate(libelle, (o["geometry"].x, o["geometry"].y), xytext=(4, -9), textcoords="offset points",
                             fontsize=6, color="black", bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5})
    par_support = {}
    for o in maitre["LIGHTS_P"]:
        par_support.setdefault(o["id_support"], []).append(o)
        teinte = TEINTES.get(str(o["COLOUR"]).split(",")[0], "magenta")
        if not nul(o["SECTR1"]):   # relèvements vrais pris du large : rayons du feu vers le large, en grille
            portee = 1852.0 * min(o["VALNMR"] if not nul(o["VALNMR"]) else 1.0, 1.0)   # 1 M au plus sur le dessin
            for limite in (o["SECTR1"], o["SECTR2"]):
                cap = np.radians(limite + 180.0 - convergence)
                axe.plot(o["geometry"].x + np.array([0, portee * np.sin(cap)]),
                         o["geometry"].y + np.array([0, portee * np.cos(cap)]), color=teinte, lw=0.8, ls=":")
    for support, feux in par_support.items():
        p = objets[support]["geometry"]
        axe.plot(p.x, p.y, marker=(3, 0, 200), ms=11, mfc="none", mec="magenta", mew=1.2)
        if noms:
            axe.annotate(" ; ".join(dict.fromkeys(caractere(o) for o in feux)), (p.x, p.y), xytext=(4, 4),
                         textcoords="offset points", fontsize=6, color="darkmagenta",
                         bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5})


def apercus(dossier: Path, fiche: dict, emprise, chemin: Path, maitre: dict, etape="navigation",
            dessin=tracer) -> None:
    """Aperçus d'un étage du maître : <etape>.png sur les sondes du MNT maître, <etape>_<vue>.png sur la BD ORTHO
    pour chaque vue de [<etape>.vues] de la fiche ; `dessin` y trace les objets."""
    niveaux = fiche["niveaux"]
    convergence = geo.convergence(*emprise.centroid.coords[0])

    def image(nom: str, boite, fond: np.ndarray, **rendu) -> None:
        x0, y0, x1, y1 = boite
        figure = plt.figure(figsize=((x1 - x0) / (y1 - y0) * 12, 12), dpi=150)
        axe = figure.add_axes([0, 0, 1, 1])
        axe.imshow(fond, extent=(x0, x1, y0, y1), **rendu)
        for table, style in (("LNDARE_A", {"fc": "#e8dcae", "ec": "none"}), ("SLCONS_A", {"fc": "#9c9c9c", "ec": "none"})):
            for o in maitre[table] if rendu else []:
                axe.fill(*np.array(o["geometry"].exterior.coords).T, **style)
        axe.plot(*np.array(emprise.exterior.coords).T, color="white", lw=0.6)
        dessin(axe, maitre, convergence, True)
        axe.set(xlim=(x0, x1), ylim=(y0, y1))
        axe.axis("off")
        axe.text(0.5, 0.005, "Ne pas utiliser pour la navigation", transform=axe.transAxes, ha="center", fontsize=7)
        figure.savefig(dossier / f"{nom}.png")
        plt.close(figure)

    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as fichier:   # sondes sous le ZH, de 0 à 20 m
        image(etape, tuple(fichier.bounds), niveaux["zh"] - fichier.read(1), cmap="Blues_r", vmin=-2, vmax=20)
    ortho = dossier / "ortho.vrt"   # BD ORTHO à 20 cm assemblée par outils/monde_recette/projet_qgis.py
    assert ortho.is_file(), f"{ortho} absent : lancer d'abord outils/monde_recette/projet_qgis.py"
    for nom, (x0, y0, x1, y1, pas) in fiche[etape]["vues"].items():
        with rasterio.open(ortho) as source, rasterio.vrt.WarpedVRT(
                source, crs=gabarit.scr(), transform=rasterio.transform.from_origin(x0, y1, pas, pas),
                width=round((x1 - x0) / pas), height=round((y1 - y0) / pas)) as vue:
            image(f"{etape}_{nom}", (x0, y0, x1, y1), vue.read([1, 2, 3]).transpose(1, 2, 0))
    print(f"  aperçus : {dossier}/{etape}*.png")


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait la navigation depuis les sources : les corrections faites à la main sont perdues")
    analyse.add_argument("--repere", default=REPERE,
                         help="référence git du gel 2 face auquel contrôler (défaut : le repère <zone>-gel-2) ; un commit "
                              "de travail en cours tant que le gel 2 n'est pas validé")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    emprise, chemin = shapely.Polygon(fiche["emprise"]["contour"]), MAITRES / arguments.zone / "maitre.gpkg"
    presentes = set(pyogrio.list_layers(chemin)[:, 0])
    if not arguments.ecraser and any(lire(chemin, table) for table in NAVIGATION if table in presentes):
        print(f"Navigation du maître gardée telle quelle : {chemin} (--ecraser pour la refaire depuis les sources)")
    else:
        ecrire(chemin, dessiner(fiche, emprise, chemin))
        print(f"Navigation écrite : {chemin}")
    maitre = controler(arguments.zone, fiche, emprise, chemin, arguments.repere)
    apercus(BUILD / "apercus" / arguments.zone, fiche, emprise, chemin, maitre)
    # Squelette et fonds face au repère du gel : tous les écarts sont listés (objet, champ), sans arrêt.
    gel = arguments.repere.format(zone=arguments.zone)
    ecarts = ecarts_au_gel(arguments.zone, gel, GELEES, chemin)
    print(f"  squelette et fonds face à {gel} ({', '.join(GELEES)}) : " + (
        f"{len(ecarts)} écarts sur {sorted({e[0] for e in ecarts})}, listés ci-dessus" if ecarts else
        "inchangés, hors les écarts admis listés ci-dessus"))
    echecs = [f"le gel ({gel})"] * bool(ecarts)   # les étages gelés passent toujours leurs contrôles
    for outil in ("squelette", "fonds"):
        resultat = subprocess.run([sys.executable, "-m", f"outils.monde_s57.{outil}", arguments.zone], cwd=RACINE,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"  python -m outils.monde_s57.{outil} {arguments.zone} : "
              + ("passe" if resultat.returncode == 0 else "ÉCHEC, " + resultat.stderr.strip().splitlines()[-1]))
        echecs += [outil] * (resultat.returncode != 0)
    sys.exit(f"Navigation contrôlée, mais {' et '.join(echecs)} ne passe plus." if echecs else None)


if __name__ == "__main__":
    main()
