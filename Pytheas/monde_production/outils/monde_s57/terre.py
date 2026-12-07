# ETDEL © 2026 — terre d'une zone réelle : amers, leurs stations de signaux et de radar, modèle et cap, port ; bâti
"""Étape 7 de la recette d'une zone (docs/30_monde.md, § 7.8.1) : les amers et le port dans le maître, puis leurs
contrôles, l'inventaire (build/rapports/<zone>_amers.md) et les aperçus de relecture (build/apercus/<zone>/terre*.png) ;
puis le bâti du rectangle de la zone, ses contrôles et ses aperçus, quand la fiche en porte la règle ([terre.bati] :
bati.py) :

    python -m outils.monde_s57.terre le_havre [--ecraser]

Sans --ecraser, des amers déjà au maître sont gardés (ils se retouchent dans QGIS), un bâti déjà au maître aussi :
l'outil ne fait que les contrôler, refaire l'inventaire et les aperçus. Un maître plus ancien que le gabarit y est
d'abord mis (tables et champs ajoutés, vides). Squelette (gel 1), fonds (gel 2) et navigation (gel 3) ne sont pas
touchés, hors le modèle et le cap des amers porteurs de feu et des tours de feu que la fiche nomme, qui sont à la
navigation.

Méthode :
- amers : SHOM, Balisage maritime (couches lndmrk et siltnk ; ses champs sont les acronymes S-57), à sa position, dans
  le contour du patch ; hors du contour, ceux-là seuls que la fiche admet ([terre.hors_patch]) ; un amer qui porte un
  feu est à l'étape 6 (navigation.py), qui garde le modèle et le cap posés ici ; amer de l'étape 6 au maître : support
  d'un feu (même règle que navigation.py ; le SHOM ne lui donne pas toujours FUNCTN 33) ; un réservoir du SHOM sans
  hauteur, que la fiche ne nomme pas, est du bâti (SILTNK_A de bati.py) ;
- équipements : stations de signaux (SISTAT) et de radar (RADSTA) que le SHOM rattache à l'amer, écrites à sa position
  avec son identifiant (id_support) : ses esclaves dans la cellule (UOC, § 12.1.1 et 12.1.2) ;
- hauteur (HEIGHT, au-dessus de la PM du coefficient 95) : jamais celle du SHOM, dont la référence verticale change
  d'un amer à l'autre ; le sommet mesuré, plus haute maille du MNS LiDAR HD à moins de RAYON de l'amer (`rayon` de la
  fiche pour un amer étendu) ; quand le LiDAR HD ne voit pas l'amer (moins de VU au-dessus du sol) ou ne le voit pas
  en entier (moins de ENTIER de la hauteur de structure de sa source : le MNS perd les objets fins, flèches, mâts,
  lanternes), le sol mesuré (médiane du MNT dans la couronne ANNEAU) plus la hauteur de structure du SHOM (VERLEN),
  ESTIME ; quand le pied n'est pas le sol, le sommet que la fiche estime (`sommet` : pied et hauteur de structure,
  avec leur source et un recoupement) ; un amer qu'aucune fenêtre à 0,5 m ne couvre se mesure sur le relief à 1 m de
  la zone (`relief` de la fiche). Dans tous les cas la source est citée dans SORIND et l'amer marqué `ecart`,
  avec le `motif` que la fiche ajoute ; VERLEN reste celui du SHOM ;
- nom (OBJNAM) : celui du SHOM, sauf celui que la fiche lui préfère (`objnam` : nom et source), dit dans le motif ;
- attribut obligatoire que le SHOM ne donne pas : `attributs` de la fiche, avec le `motif` qui le propose ;
- modèle (x3d_modele) : celui de la bibliothèque d'ETDEL que la fiche donne à l'amer ([terre.amers]) ; cap (x3d_cap) :
  relèvement vrai vers lequel regarde la façade du modèle, d'après sa fiche : l'azimut de son grand axe − 90°, le
  modèle à la charte ayant son grand axe sur X et sa façade vers −Z (§ 7.9.3, question ouverte 14) ; la fiche d'un
  modèle donne un axe, non une face : le cap vaut à 180° près, sauf `cap` de la fiche de zone ; nul sans axe ;
- l'objet qui est à l'origine d'un modèle le nomme : la tour d'un feu (BCNLAT ou BCNSPP, étape 6) à laquelle la fiche donne un
  modèle de la bibliothèque le prend à la place de celui de la banque de balisage, avec son cap, rien d'autre ; un
  amer que ce modèle représente déjà (`dans` de la fiche : id_monde de cet objet) le désigne (x3d_dans), sans modèle
  à lui, à moins de la portée du modèle (son point le plus éloigné de l'origine, lu dans le .glb) ;
- `position = "modele"` de la fiche : l'amer est au point de son modèle et non à celui du SHOM, écart marqué ;
- modèle de la bibliothèque sans amer dans les sources ([[terre.ajouts]]) : à la date de sa fiche, attributs de la
  fiche de zone ; de même un modèle fait de zéro et entré dans la banque (NEUFS), à la date que donne la fiche de zone,
  sa fiche n'en portant pas ; marqué `ecart` avec son motif ; position calée sur une source ouverte : le centre de
  l'emprise qu'OSM en dessine (`osm`), retenu s'il s'écarte du point de la fiche du modèle de plus de POSITION, cité dans
  SORIND dans tous les cas ; sinon le point de la fiche du modèle, avec ce qui le recoupe (`position`) ; tout autre
  modèle positionné dans le rectangle de la zone est écarté par la fiche avec son motif ([terre.non_repris]), sinon
  l'outil s'arrête ;
- port ([[terre.port]]) : grues (CRANES ; UOC, § 4.6.9.3) et ponts sur l'eau navigable du patch (BRIDGE ; UOC,
  § 4.8.10), à la géométrie de leur nœud ou de leur voie fermée d'OSM, ou, pour un pont qu'OSM ne dessine pas, au
  tronçon de route hors sol de la BD TOPO élargi de sa chaussée (`bdtopo`), attributs et sources de la fiche ; une grue
  prend sommet (HEIGHT) et hauteur de structure (VERLEN) au MNS LiDAR HD comme un amer : fenêtres à 0,5 m, à défaut
  le relief à 1 m de la zone, qui écrête les objets fins (minorant) ; un pont qui déborde du contour est admis par
  la fiche comme un amer ([terre.hors_patch]) ; les ponts des ports sont mobiles et se dessinent ouverts (ordre
  d'ETDEL du 13/11/2026) : aucune hauteur libre, et pour la 3D le dessus du tablier (x3d_hauteur), médiane du MNS
  LiDAR HD à 1 m sur l'emprise ; ce qui n'entre pas est à la fiche avec son motif ([terre.port_ecartes]) et dans
  l'inventaire ;
- inventaire : où tombe chaque amer, dans le patch, dans celui d'une zone voisine ([terre].voisins : il est à son
  maître) ou hors des deux ; ses références : [terre].references, sinon celles du pilote.
Codes S-57 : catalogue OHI S-57 éd. 3.1, table livrée avec GDAL ; classes : UOC éd. 4.4.0, § 4.6.9.3, 4.8.10, 4.8.15,
12.11.3 et 13.4.
"""

import argparse
import functools
import json
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import shapely

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES, RACINE, SOURCES
from outils.monde_s57 import bati, gabarit, navigation, squelette
from outils.monde_s57.fonds import ecarts_au_gel, lire
from outils.monde_s57.maitre_essai import admis_hors_patch, controler_maitre, ok
from outils.monde_s57.navigation import DATE_SHOM, GELEES, NAVIGATION, SHOM, ecrire, lire_ids, lire_shom, nul, texte
from pytheas.commun import geo

AMERS = {"lndmrk": "LNDMRK_P", "siltnk": "SILTNK_P"}          # couche du SHOM → table du maître
NOMMES = {"pylons": "LNDMRK_P"}   # couche dont seul l'objet que la fiche nomme ([terre.amers]) entre, en amer
EQUIPEMENTS = {"sistat": "SISTAT_P", "radsta": "RADSTA_P"}   # champ où le SHOM cite les équipements d'un amer → table
PORT = ("CRANES_P", "BRIDGE_A")                              # grues et ponts de la fiche ([[terre.port]])
TERRE = (*AMERS.values(), "BUISGL_P", *EQUIPEMENTS.values(), *PORT)
POSE = ("x3d_modele", "x3d_cap", "x3d_dans")   # seuls champs que l'étape 7 écrit sur un objet de l'étape 6
GEL = "{zone}-gel-3"   # repère git de la navigation gelée ; [gels].repere_3 de la fiche le remplace (gel proposé, non posé)
TOURS = ("BCNLAT_P", "BCNSPP_P")   # tours des feux de l'étape 6 qui peuvent prendre un modèle de la bibliothèque
RAYON = 5.0            # m : ESTIME, demi-largeur d'une tour et précision des positions du SHOM (posacc : 0,2 à 3,2 m)
ANNEAU = (3.0, 12.0)   # m : couronne où se lit le sol, comme pour le pylône antérieur de l'alignement à l'étape 6
VU = 5.0               # m : ESTIME ; au-dessus du sol, plus qu'un véhicule ou une armoire au pied de l'amer
ENTIER = 0.9           # part de la hauteur de structure de la source sous laquelle le LiDAR HD ne voit pas l'amer en
#                        entier (décision d'ETDEL du 12/11/2026 sur la tour-lanterne de Saint-Vincent-de-Paul ; sa liste
#                        des amers : « le MNS du LiDAR HD perd les objets fins ; la hauteur vient alors du SHOM »)
POSITION = 2.0         # m : écart admis d'un amer à sa position de source (consigne de l'étape 7)
SOMMET = 0.5           # m : écart admis du sommet du maître au sommet mesuré (consigne de l'étape 7)
PROCHE = 20.0          # m : un modèle de la bibliothèque à moins de cela d'un amer des sources est le sien (§ 7.6.3)
LOIN = 6000.0          # m : ESTIME, abords du rectangle de la zone où les amers sont listés, sans entrer au maître
FLECHE = 25.0          # m : ESTIME, longueur de la flèche du cap sur les aperçus
# Fiches des modèles faits de zéro (outils/monde_3d/banque_remarquables_neufs.py), versionnées à côté de leur .glb :
# banque/remarquables/<nom>.json.
NEUFS = BANQUE / "remarquables"
# Modèles faits de zéro pas encore entrés dans la banque ([sources].neufs de la fiche, relatif à sources/ : sortie de
# outils/monde_3d/banque_remarquables_seine.py, gardée dans sources/reprises/banque_neufs_seine/ pour la Seine) ; lus par
# modeles() comme NEUFS, en lecture seule (main).
SUPPLEMENTS: list[Path] = []


def fr(valeur: float) -> str:
    return f"{valeur:.2f}".replace(".", ",")


def dit(valeur) -> str:
    return "néant" if nul(valeur) else f"{valeur:g}"


# --- Sources ---------------------------------------------------------------------------------------------------------

@functools.cache
def modeles(dossier: Path) -> dict[str, dict]:
    """Fiches des modèles positionnés de la bibliothèque : {nom: fiche, "xy": (x, y) Lambert Manche} ; puis ceux faits
    de zéro et entrés dans la banque (banque/remarquables/<nom>.glb), d'après leur fiche versionnée (NEUFS) : nom, origine en
    Lambert Manche, sources, et `origine`, la citation de SORIND ; sans date (la fiche de zone la donne)."""
    fiches = {c.stem: json.loads(c.read_text(encoding="utf-8")) for c in sorted(dossier.glob("*/*.json"))}
    neufs = {c.stem: (json.loads(c.read_text(encoding="utf-8")), d) for d in (NEUFS, *SUPPLEMENTS)
             for c in sorted(d.glob("*.json")) if c.with_suffix(".glb").is_file()}
    return {nom: f | {"xy": tuple(np.round(geo.geo_vers_monde(f["position"]["lat"], f["position"]["lon"]), 2).tolist())}
            for nom, f in fiches.items() if f.get("position") and (dossier / nom / f"{nom}.glb").is_file()} | {
        nom: {"nom": f["objet"], "xy": tuple(f["origine"]["lambert_manche_m"]), "sources": f["sources"],
              "origine": "ETDEL, modèle fait de zéro (outils/monde_3d/banque_remarquables_neufs.py, banque/remarquables)"
              if d == NEUFS else f"ETDEL, modèle fait de zéro (outils/monde_3d/banque_remarquables_seine.py, {d.name})"}
        for nom, (f, d) in neufs.items()}


def source(o: dict) -> str:
    """Identifiant de source d'un objet du maître : le dernier mot de la tête de son SORIND."""
    return o["SORIND"].split(" ; ")[0].rsplit(" ", 1)[-1]


def pose(dossier: Path, entree: dict) -> dict:
    """Modèle et cap d'un objet d'après la fiche de zone et celle du modèle, nuls sans modèle ; `dans` : l'objet dont
    le modèle le représente déjà."""
    if "modele" not in entree:
        return {"x3d_modele": None, "x3d_cap": None, "x3d_dans": entree.get("dans")}
    axe = modeles(dossier)[entree["modele"]].get("orientation", {}).get("axe_u_azimut_deg")
    return {"x3d_modele": entree["modele"], "x3d_cap": entree.get("cap", None if axe is None else (axe - 90.0) % 360.0),
            "x3d_dans": entree.get("dans")}


@functools.cache
def portee(dossier: Path, nom: str) -> float:
    """Distance en plan de l'origine d'un modèle au coin le plus éloigné de son emprise, lue dans son .glb (bornes des
    accesseurs de position, Y vers le haut). La fiche d'un modèle ne donne pas d'emprise sous une forme commune, et
    l'origine n'est pas au centre (feu_digue_nord : dans l'axe de la tour, au bout du fort)."""
    # shortcut: transformations de nœud ignorées (aucune dans la bibliothèque) ; à lire le jour où un modèle en porte.
    octets = (dossier / nom / f"{nom}.glb").read_bytes()
    gltf = json.loads(octets[20:20 + int.from_bytes(octets[12:16], "little")])   # glTF 2.0 binaire : bloc JSON en tête
    positions = {p["attributes"]["POSITION"] for m in gltf["meshes"] for p in m["primitives"]}
    bornes = np.abs([gltf["accessors"][i][c] for i in positions for c in ("min", "max")])
    return float(np.hypot(bornes[:, 0].max(), bornes[:, 2].max()))


@functools.cache
def _osm(chemin: Path) -> tuple[dict, str]:
    """Éléments de l'extrait OSM par (type, identifiant), et sa date (AAAAMMJJ)."""
    extrait = json.loads(chemin.read_bytes())
    return ({(e["type"], e["id"]): e for e in extrait["elements"]},
            extrait["osm3s"]["timestamp_osm_base"][:10].replace("-", ""))


def centre_osm(chemin: Path, voie: str) -> tuple[float, float]:
    """Centre de l'emprise d'une voie fermée de l'extrait OSM (« way/<identifiant> »), en mètres Lambert Manche."""
    elements, identifiant = _osm(chemin)[0], int(voie.removeprefix("way/"))
    noeuds = [elements["node", n] for n in elements["way", identifiant]["nodes"]]
    contour = np.column_stack(geo.geo_vers_monde([n["lat"] for n in noeuds], [n["lon"] for n in noeuds]))
    return tuple(np.round(shapely.Polygon(contour).centroid.coords[0], 2).tolist())


def forme_osm(chemin: Path, element: str):
    """Géométrie d'un élément de l'extrait OSM en mètres Lambert Manche, au centimètre : point d'un nœud
    (« node/<identifiant> »), surface d'une voie fermée (« way/<identifiant> »)."""
    elements, (genre, identifiant) = _osm(chemin)[0], element.split("/")
    e = elements[genre, int(identifiant)]
    noeuds = [e] if genre == "node" else [elements["node", n] for n in e["nodes"]]
    xy = np.round(np.column_stack(geo.geo_vers_monde([n["lat"] for n in noeuds], [n["lon"] for n in noeuds])), 2)
    return shapely.Point(xy[0]) if genre == "node" else shapely.Polygon(xy)


def troncon(fiche: dict, cleabs: str) -> tuple:
    """Tablier d'un pont que la BD TOPO porte seulement en tronçon de route hors sol (cleabs) : le tronçon élargi de
    la moitié de sa largeur de chaussée de part et d'autre, bouts francs (ESTIME : minorant du tablier), au centimètre ;
    avec sa citation et la date de l'extrait ([sources].bati)."""
    dossier = SOURCES / fiche["sources"]["bati"]
    rectangle = shapely.box(*(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max")))
    o = next(o for o in bati.lire_source(dossier, "troncon_de_route", rectangle) if o["cleabs"] == cleabs)
    forme = shapely.set_precision(o["geometry"].buffer(o["largeur_de_chaussee"] / 2, cap_style="flat"), 0.01)
    date = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["date_telechargement"]
    return (forme, f"IGN BD TOPO {cleabs} (tronçon de route hors sol « {o['nom_collaboratif_gauche']} », élargi de sa "
                   f"chaussée de {o['largeur_de_chaussee']:g} m, ESTIME)", date.replace("-", ""))


@functools.cache
def _fenetres(dossier: Path) -> dict:
    """Fichiers de relief d'un dossier, {nom: boîte, hauteur, largeur, genre (mns ou mnt)} : index.json des fenêtres
    des amers, sinon source.toml d'un relief de zone (telecharger_lidar.py : un fichier par genre, dans son dossier)."""
    if (dossier / "index.json").is_file():
        return json.loads((dossier / "index.json").read_text(encoding="utf-8"))["fichiers"]
    fichiers = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["fichiers"]
    return {f["nom"]: f | {"genre": f["nom"].split("/")[0]} for f in fichiers}


def mesurer(dossier: Path, xy, rayon: float, nm_ign69: float) -> tuple[float, float]:
    """Sommet et sol d'un amer au LiDAR HD, en m au-dessus du NM : plus haute maille du MNS à moins de `rayon`, médiane
    du MNT dans la couronne ANNEAU, sur les fenêtres du dossier (à 0,5 m autour des amers, à 1 m pour le relief d'une
    zone ; boîte WGS84, lignes du Nord au Sud, flottants 32 bits, altitudes NGF-IGN69) qui couvrent le point ; nan
    sans fenêtre."""
    lat, lon = geo.monde_vers_geo(*xy)
    mailles = {"mns": [np.empty(0)], "mnt": [np.empty(0)]}
    for nom, f in _fenetres(dossier).items():
        sud, ouest, nord, est = f["boite"]
        if sud < lat < nord and ouest < lon < est:
            x, y = geo.geo_vers_monde(*np.meshgrid(
                nord - (np.arange(f["hauteur"]) + 0.5) * (nord - sud) / f["hauteur"],
                ouest + (np.arange(f["largeur"]) + 0.5) * (est - ouest) / f["largeur"], indexing="ij"))
            d, z = np.hypot(x - xy[0], y - xy[1]).ravel(), np.fromfile(dossier / nom, "<f4").astype("float64")
            ici = (d < rayon if f["genre"] == "mns" else (d > ANNEAU[0]) & (d < ANNEAU[1])) & (z > -1000.0)
            mailles[f["genre"]].append(z[ici])
    mns, mnt = (np.concatenate(mailles[genre]) for genre in ("mns", "mnt"))
    return (float(mns.max()) - nm_ign69 if mns.size else np.nan,
            float(np.median(mnt)) - nm_ign69 if mnt.size else np.nan)


MARQUE = "feu d'obstacle aérien posé à l'étape 7"   # dans SORIND d'un feu de cette étape : l'étape 6 ne le possède pas
# Feu d'obstacle aérien d'un ouvrage de 45 à moins de 150 m, que le SHOM donne sans couleur ni caractère : arrêté du
# 23/04/2018 relatif à la réalisation du balisage des obstacles à la navigation aérienne (Légifrance, TRAA1809923A ;
# texte lu le 30/11/2026, non conservé : Légifrance refuse le téléchargement automatique), annexe I :
# § 2.2.1, de 45 m à moins de 150 m, le balisage de nuit est « constitué de feux MI de type B et BI de type B » ;
# § 4.1.1, MI type B : feux « rouges à éclats », 2 000 cd ; BI type B : feux « fixes de couleur rouge », 32 cd ;
# fréquence : 20 éclats par minute (obstacle terrestre non côtier), 30 (côtier et maritime), 20 à 60 admis en cas de
# risque de confusion avec une signalisation maritime ; § 4.2.1, feux de sommet au plus près du sommet. Le feu du
# sommet est donc le MI type B : rouge (COLOUR 3), à éclats (LITCHR 2), 20 éclats/min, SIGPER 3 s ; le feu BI fixe
# n'est pas posé (les feux intermédiaires, au plus 52 m d'écart, § 4.2.3, ne sont pas au SHOM). Le jour (§ 2.2.2) le
# balisage est assuré par marques ou feux MI de type A (blancs) : non porté, un feu S-57 n'a que la nuit.
# L'arrêté ne dit pas si l'ouvrage est côtier : 20 éclats/min pris partout (# ESTIME ; 30 pour un ouvrage côtier).
HAUTEUR_AERIEN = 150.0   # m : borne haute de la tranche de l'arrêté ; au-delà, le feu n'est pas posé
FOYER_SOUS_SOMMET = 1.0  # m : # ESTIME, précédent de la Hève et des cheminées de Port 2000 (ETDEL, 15/11/2026)
PORTEE_AERIEN = 2.0      # M : # ESTIME, même précédent
FEU_AERIEN = {"COLOUR": "3", "LITCHR": 2, "SIGGRP": "(1)", "SIGPER": 3.0}   # rouge ; Fl ; 20 éclats/min = 3 s


def feu_obstacle(valeurs: dict, hauteur_amer) -> tuple[dict | None, str]:
    """Feu d'un pylône du SHOM, `valeurs` : ses champs S-57 non nuls. Un feu d'obstacle aérien (CATLIT 6) reçoit ce que
    le SHOM n'écrit pas : couleur, caractère et période de l'arrêté, portée, foyer un mètre sous le sommet de l'amer
    (HEIGHT du maître). Hors de la tranche de l'arrêté (HAUTEUR_AERIEN) : (None, motif). Retourne (attributs, note)."""
    if "6" not in str(valeurs.get("CATLIT", "")).split(","):
        return valeurs, MARQUE
    if not nul(hauteur_amer) and hauteur_amer >= HAUTEUR_AERIEN:
        return None, f"amer de {hauteur_amer:g} m, au-delà de la tranche de 45 à 150 m de l'arrêté du 23/04/2018"
    ajouts = {c: v for c, v in (FEU_AERIEN | {"VALNMR": PORTEE_AERIEN}).items() if c not in valeurs}
    if "HEIGHT" not in valeurs and not nul(hauteur_amer):
        ajouts["HEIGHT"] = round(hauteur_amer - FOYER_SOUS_SOMMET, 2)
    return valeurs | ajouts, (f"{MARQUE} ; {', '.join(sorted(ajouts))} : arrêté du 23/04/2018 (annexe I, § 2.2.1 et 4.1.1), "
                              f"# ESTIME pour la portée et le foyer sous le sommet (précédent de la Hève)")


def porteurs(chemin: Path) -> set[str]:
    """Amers de l'étape 6 (navigation.py, même règle) : ceux qui portent un feu, reconnus à leurs feux, et non à FUNCTN
    33, que le SHOM ne leur donne pas toujours (« 32,33 » à une tour radar, rien à une cheminée)."""
    return ({o["id_support"] for o in lire(chemin, "LIGHTS_P") if MARQUE not in o["SORIND"]}
            if "LIGHTS_P" in set(pyogrio.list_layers(chemin)[:, 0]) else set())


def mobile(pont: dict) -> bool:
    """Pont ouvrant : CATBRG, liste du catalogue S-57, porte 2 (« opening bridge » ; UOC, § 4.8.10, tableau 4.1)."""
    return "2" in str(pont["CATBRG"]).split(",")


# --- Dessin ----------------------------------------------------------------------------------------------------------

def dessiner(fiche: dict, emprise, chemin: Path) -> tuple[dict[str, list[dict]], dict[str, dict]]:
    """Amers et équipements par table, avec la table ids entière et celle des tours des feux (BCNLAT_P, où seule la
    pose change), et les mesures de chaque amer {id_monde: sommet, sol, vu, hauteur et structure de la source} ; un
    objet déjà au maître garde son id_monde, un nouveau suit tous ceux de la table ids, où un identifiant retiré reste
    (§ 7.3.7)."""
    code, niveaux, terre = fiche["zone"]["code"], fiche["niveaux"], fiche["terre"]
    bibliotheque, fenetres = SOURCES / fiche["sources"]["bibliotheque"], SOURCES / fiche["sources"]["amers"]
    shom, ids = lire_shom(SHOM, emprise, admis_hors_patch(fiche)), lire_ids(chemin)
    presentes = set(pyogrio.list_layers(chemin)[:, 0])
    au_maitre = {table: lire(chemin, table) if table in presentes else [] for table in TERRE}
    lus = porteurs(chemin)
    feux = [o for o in au_maitre["LNDMRK_P"] if o["id_monde"] in lus]   # à la navigation : seuls modèle et cap changent
    anciens = {(table, o["SORIND"].split(" ; ")[0]): o["id_monde"] for table in TERRE for o in au_maitre[table]}
    lumieres = lire(chemin, "LIGHTS_P") if "LIGHTS_P" in presentes else []   # feux de l'étape 6, gardés ; ceux d'ici refaits
    anciens |= {("LIGHTS_P", o["SORIND"].split(" ; ")[0]): o["id_monde"] for o in lumieres if MARQUE in o["SORIND"]}
    numeros = {}
    for i in ids:
        numeros[i.split("-")[1]] = max(numeros.get(i.split("-")[1], 0), int(i.rsplit("-", 1)[1]))
    objets = {table: [] for table in (*TERRE, "LIGHTS_P")} | {"ids": [{"id_monde": i, "fidn": f} for i, f in ids.items()]}
    mesures = {}

    def objet(table: str, xy, source: str, date: str, **attributs) -> str:
        id_monde = anciens.get((table, source.split(" ; ")[0]))
        if id_monde is None:
            numeros[table[:6]] = numeros.get(table[:6], 0) + 1
            id_monde = f"{code}-{table[:6]}-{numeros[table[:6]]:04d}"
        if id_monde not in ids:
            objets["ids"].append({"id_monde": id_monde, "fidn": 1 + max((o["fidn"] for o in objets["ids"]), default=0)})
        forme = xy if isinstance(xy, shapely.Geometry) else shapely.Point(xy)
        objets[table].append({"geometry": forme, "id_monde": id_monde, "SORIND": source, "SORDAT": date,
                              "ecart": False, **attributs})
        return id_monde

    def amer(table: str, xy, source: str, date: str, entree: dict, valeurs: dict, motifs: list[str]) -> str:
        """Amer à sa hauteur mesurée ou estimée ; `valeurs` : ses attributs de source, HEIGHT compris. `relief` de la
        fiche : aucune fenêtre à 0,5 m ne le couvre, il se mesure sur le relief à 1 m de la zone, comme une grue ; un
        nom de clé de [sources] à la place de `true` : ce relief-là (`relief_bati`, LiDAR HD du bâti hors de la boîte)."""
        cle = entree.get("relief")
        maille = " à 1 m" if cle else ""
        sommet, sol = mesurer(SOURCES / fiche["sources"][cle if isinstance(cle, str) else "relief"] if maille
                              else fenetres, xy,
                              entree.get("rayon", RAYON), niveaux["nm_ign69"])
        donne = entree.get("sommet")   # la fiche estime le sommet : pied et hauteur de structure, avec leur source
        lue, structure = valeurs.pop("HEIGHT", None), valeurs.get("VERLEN")
        # Vu : le LiDAR HD voit l'amer, et en entier, soit ENTIER au moins de la hauteur de structure de sa source.
        vu = not donne and sommet - sol > VU and (structure is None or sommet - sol >= ENTIER * float(structure))
        dite = f"hauteur du SHOM ({lue:g} m) remplacée par le" if lue is not None else "hauteur d'après le"
        if choisi := entree.get("objnam"):   # nom que la fiche préfère à celui de la source, et d'où il vient
            source += f" ; OBJNAM {choisi['source']}"
            motifs = [*motifs, f"nom « {choisi['nom']} » d'après {choisi['source']}, au lieu de "
                               f"« {valeurs.get('OBJNAM')} » au SHOM"]
            valeurs["OBJNAM"] = choisi["nom"]
        if donne:
            cote, source = donne["pied"] + donne["structure"], f"{source} ; HEIGHT ESTIME : {donne['source']}"
            motifs = [*motifs, f"{dite} sommet estimé, le MNS LiDAR HD ne voyant l'amer que jusqu'à {fr(sommet)} m NM "
                               f": {donne['source']} = {fr(cote)} m NM ; {donne['recoupement']}"]
        elif vu:
            cote = sommet
            source += f" ; HEIGHT IGN LiDAR HD (MNS{maille}) : sommet à {fr(sommet)} m au-dessus du NM"
            motifs = [*motifs, f"{dite} sommet mesuré au MNS LiDAR HD{maille} ({fr(sommet)} m NM)"]
        elif structure is not None and np.isfinite(sol):
            cote = sol + float(structure)
            somme = f"sol IGN LiDAR HD (MNT), {fr(sol)} m NM, + structure de {structure:g} m (VERLEN)"
            source += f" ; HEIGHT ESTIME : {somme}"
            tronque = (f"le MNS LiDAR HD ne voyant l'amer que jusqu'à {fr(sommet)} m NM, moins de {100 * ENTIER:g} % "
                       "de sa structure" if sommet - sol > VU else "le LiDAR HD ne voyant pas l'amer")
            motifs = [*motifs, f"{dite} sommet estimé, {tronque} : {somme} = {fr(cote)} m NM"]
        else:   # ni sommet ni structure : sans hauteur, dit dans le motif et listé par les contrôles
            cote, motifs = None, [*motifs, "sans hauteur : " + (
                "le LiDAR HD ne voit pas l'amer" if np.isfinite(sommet) else
                "aucune fenêtre du LiDAR HD à 0,5 m ne le couvre") + ", et sa source ne donne pas de hauteur de structure"]
        id_monde = objet(table, xy, source, date, **valeurs, **pose(bibliotheque, entree), ecart=bool(motifs),
                         HEIGHT=None if cote is None else round(cote - niveaux["pm95"], 2),
                         ecart_motif=" ; ".join(motifs) or None)
        mesures[id_monde] = {"sommet": sommet, "sol": sol, "vu": vu, "lue": lue, "structure": structure,
                             "fiche": bool(donne)}
        return id_monde

    # --- Amers du SHOM et leurs équipements.
    for couche, table in (AMERS | NOMMES).items():
        champs = gabarit.SCHEMA[table][1]
        for m in shom[couche]:
            # Réservoir du SHOM sans hauteur ni entrée de fiche : bâti (SILTNK_A de la BD TOPO), comme à l'inventaire.
            if (m.get("lights") if couche in AMERS else m["inspireid"] not in terre.get("amers", {})) or (
                    couche == "siltnk" and nul(m.get("height")) and m["inspireid"] not in terre.get("amers", {})):
                continue
            entree = terre.get("amers", {}).get(m["inspireid"], {})
            ailleurs = entree.get("position") == "modele"
            porteur = amer(table, modeles(bibliotheque)[entree["modele"]]["xy"] if ailleurs else m["xy"],
                           f"SHOM Balisage maritime {m['inspireid']}", DATE_SHOM, entree,
                           {c.upper(): v for c, v in m.items() if c.upper() in champs and not nul(v)}
                           | entree.get("attributs", {}),   # attribut obligatoire que le SHOM ne donne pas : la fiche
                           [entree["motif"]] if "motif" in entree else [])
            for champ, station in EQUIPEMENTS.items():   # à la position de l'amer, qui les porte
                for identifiant in filter(None, (m.get(champ) or "").split(",")):
                    e = next(e for e in shom[champ] if e["inspireid"] == identifiant)
                    objet(station, objets[table][-1]["geometry"].coords[0], f"SHOM Balisage maritime {identifiant}",
                          DATE_SHOM, id_support=porteur, **{c.upper(): v for c, v in e.items()
                                                            if c.upper() in gabarit.SCHEMA[station][1] and not nul(v)})
            if couche in NOMMES:   # le feu d'un pylône : seul feu que l'étape 7 pose (un amer à feu est à l'étape 6)
                for identifiant in filter(None, (m.get("lights") or "").split(",")):
                    e = next(e for e in shom["lights"] if e["inspireid"] == identifiant)
                    valeurs = {c.upper(): v for c, v in e.items() if c.upper() in gabarit.SCHEMA["LIGHTS_P"][1]
                               and not nul(v)}
                    valeurs, note = feu_obstacle(valeurs, objets[table][-1]["HEIGHT"])
                    if valeurs is None:
                        print(f"  feu {identifiant} non posé : {note}")
                        continue
                    source = f"SHOM Balisage maritime {identifiant}"
                    objet("LIGHTS_P", objets[table][-1]["geometry"].coords[0], f"{source} ; {note}", DATE_SHOM,
                          id_support=porteur, **valeurs)
    # --- Modèles de la bibliothèque sans amer dans les sources : à la date de leur fiche ; au point de leur fiche, ou
    # au centre de l'emprise qu'OSM en dessine (`osm`) quand il s'en écarte de plus de POSITION ; `position` : ce qui
    # recoupe le point de la fiche quand aucune source ouverte ne porte l'objet.
    for ajout in terre.get("ajouts", ()):
        modele = modeles(bibliotheque)[ajout["modele"]]
        xy, calage, motifs = modele["xy"], ajout.get("position"), [ajout["motif"]]
        if "osm" in ajout:
            centre = centre_osm(SOURCES / fiche["sources"]["osm"], ajout["osm"])
            ecart = float(np.hypot(*np.subtract(centre, xy)))
            calage = f"OSM {ajout['osm']} (centre de l'emprise), à {fr(ecart)} m du point de la fiche du modèle"
            if ecart > POSITION:
                xy, motifs = centre, [*motifs, f"position : {calage}"]
            else:
                calage = f"de la fiche du modèle, recoupée par {calage}"
        date = ajout.get("date") or modele["date"]   # un modèle fait de zéro : date de la fiche de zone
        amer(ajout["table"], xy, f"{modele.get('origine', 'ETDEL, bibliothèque 3D')} : fiche {ajout['modele']} du {date}"
             + (f" ; position {calage}" if calage else ""), date.replace("-", ""), ajout,
             {"OBJNAM": ajout["nom"]} | ajout.get("attributs", {}), motifs)
    # --- Port : grues et ponts de la fiche, à la géométrie de leur nœud ou de leur voie fermée d'OSM. Une grue prend
    # son sommet et sa hauteur de structure au MNS LiDAR HD comme un amer : fenêtres à 0,5 m, à défaut le relief à 1 m
    # de la zone, qui écrête les objets fins.
    # shortcut: une grue hors de tout LiDAR HD arrête l'outil ; lui donner alors sa hauteur à la fiche.
    for p in terre.get("port", ()):
        if "bdtopo" in p:   # pont qu'OSM ne dessine pas : tronçon hors sol de la BD TOPO, élargi de sa chaussée
            forme, origine, date = troncon(fiche, p["bdtopo"])
        else:
            forme, origine = forme_osm(SOURCES / fiche["sources"]["osm"], p["osm"]), f"OSM {p['osm']}"
            date = _osm(SOURCES / fiche["sources"]["osm"])[1]
        attributs = {}
        if p["table"] == "CRANES_P":
            for dossier, maille in ((fenetres, "0,5"), (SOURCES / fiche["sources"]["relief"], "1")):
                sommet, sol = mesurer(dossier, forme.coords[0], RAYON, niveaux["nm_ign69"])
                if np.isfinite(sommet):
                    break
            assert np.isfinite(sommet - sol), f"{origine} : grue hors du LiDAR HD"
            attributs = {"HEIGHT": round(sommet - niveaux["pm95"], 2), "VERLEN": round(sommet - sol, 2)}
            origine += (f" ; HEIGHT et VERLEN IGN LiDAR HD (MNS à {maille} m) : sommet à {fr(sommet)} m au-dessus du "
                        f"NM, sol à {fr(sol)}")
        else:   # pont : dessus du tablier, pour la 3D
            boite = (*np.floor(forme.bounds[:2]), *np.ceil(forme.bounds[2:]))
            mns = squelette.mosaique(SOURCES / fiche["sources"]["relief"], "mns", boite, bati.PAS)[0]
            attributs = {"x3d_hauteur": round(bati.mediane(mns, boite, forme) - niveaux["nm_ign69"], 2)}
        objet(p["table"], forme, f"{origine} ; {p['source']}", date, **attributs, **p.get("attributs", {}))
    # --- Amers porteurs de feu, de l'étape 6 : gardés tels quels, après les autres comme
    # navigation.py les écrit, avec le modèle et le cap que la fiche leur donne.
    for o in feux:
        objets["LNDMRK_P"].append(o | pose(bibliotheque, terre.get("amers", {}).get(source(o), {})))
    # --- Tours des feux, de l'étape 6 : celle à laquelle la fiche donne un modèle de la bibliothèque le prend, avec
    # son cap ; les autres gardent le modèle de la banque de balisage.
    donnes = {i: entree for i, entree in terre.get("amers", {}).items() if "modele" in entree}
    for table in TOURS:
        objets[table] = [o | pose(bibliotheque, donnes[source(o)]) if source(o) in donnes else o
                         for o in lire(chemin, table)]
    if objets["LIGHTS_P"] or any(MARQUE in o["SORIND"] for o in lumieres):   # sinon la table de la navigation n'est pas touchée
        objets["LIGHTS_P"] = [o for o in lumieres if MARQUE not in o["SORIND"]] + objets["LIGHTS_P"]
    else:
        del objets["LIGHTS_P"]
    return objets, mesures


def mettre_au_gabarit(chemin: Path) -> None:
    """Maître plus ancien que le gabarit : une table de classe qui manque est créée vide, une table qui n'a pas tous
    les champs du gabarit est réécrite avec eux, nuls ; objets, géométries et valeurs ne changent pas."""
    presentes = set(pyogrio.list_layers(chemin)[:, 0])
    vieilles = {table: lire(chemin, table) if table in presentes else [] for table in gabarit.COUCHES
                if table not in presentes
                or list(pyogrio.read_info(chemin, layer=table)["fields"]) != list(gabarit.SCHEMA[table][1])}
    ecrire(chemin, vieilles)
    if vieilles:
        print(f"Maître mis au gabarit : {', '.join(vieilles)}")


# --- Contrôles et inventaire -----------------------------------------------------------------------------------------

def controler(zone: str, fiche: dict, emprise, chemin: Path) -> dict[str, list[dict]]:
    niveaux, terre = fiche["niveaux"], fiche["terre"]
    bibliotheque = SOURCES / fiche["sources"]["bibliotheque"]
    maitre = controler_maitre(chemin, fiche["zone"]["code"], emprise, admis_hors_patch(fiche))
    print("  objets :", ", ".join(f"{table} {len(maitre[table])}" for table in TERRE if maitre[table]))
    objets = {o["id_monde"]: o | {"table": table} for table in gabarit.COUCHES for o in maitre[table]}
    amers = {i: o for i, o in objets.items() if o["table"] in (*AMERS.values(), "BUISGL_P")}

    # Le maître face à ce que les sources et la fiche donnent aujourd'hui : mêmes objets, positions, modèles et caps.
    attendus, mesures = dessiner(fiche, emprise, chemin)
    voulus = {o["id_monde"]: o for table in TERRE for o in attendus[table]}
    ok(set(voulus) == {i for i, o in objets.items() if o["table"] in TERRE},
       f"{len(voulus)} amers, équipements et objets du port : ceux des sources et de la fiche, ni plus ni moins")
    ecarts = {i: objets[i]["geometry"].distance(o["geometry"]) for i, o in voulus.items()}
    ok(max(ecarts.values()) < POSITION, f"chacun à moins de {POSITION:g} m de sa position de source : "
                                         f"{max(ecarts.values()):.2f} m au plus")
    # Tours des feux (étape 6) auxquelles la fiche donne un modèle : leur pose se contrôle comme celle des amers.
    tours = {o["id_monde"]: o for table in TOURS for o in attendus[table]
             if "modele" in terre.get("amers", {}).get(source(o), {})}
    # Une tour que la fiche ne nomme plus reprend son modèle de balisage par `navigation --ecraser`, non ici.
    ok(all(texte(objets[i][c]) == texte(o.get(c)) for i, o in (voulus | tours).items() for c in POSE)
       and not any(o["x3d_modele"] in modeles(bibliotheque) for table in TOURS for o in maitre[table]
                   if o["id_monde"] not in tours),
       f"modèle et cap de la fiche : {sum(not nul(o['x3d_modele']) for o in amers.values())} amers à modèle de la "
       f"bibliothèque sur {len(amers)}, {sum(not nul(o['x3d_cap']) for o in amers.values())} à cap, les autres de "
       f"révolution ; {len(tours)} tours de feu à modèle de la bibliothèque, aucune autre : " + ", ".join(
           f"{i} {o['x3d_modele']}, cap {dit(o['x3d_cap'])}, origine du modèle à "
           f"{np.hypot(*np.subtract(o['geometry'].coords[0], modeles(bibliotheque)[o['x3d_modele']]['xy'])):.2f} m"
           for i, o in tours.items()))
    # Objet que le modèle d'un autre représente déjà : sans modèle à lui, dans la portée de ce modèle.
    contenus = [(o, objets.get(o["x3d_dans"], {})) for o in objets.values() if not nul(o["x3d_dans"])]
    ok(all(nul(o["x3d_modele"]) and p.get("x3d_modele") in modeles(bibliotheque) for o, p in contenus),
       f"{len(contenus)} objets dans le modèle d'un autre (x3d_dans) : sans modèle à eux, l'objet désigné existe et "
       "nomme un modèle de la bibliothèque")
    ok(all(o["geometry"].distance(p["geometry"]) < portee(bibliotheque, p["x3d_modele"]) for o, p in contenus),
       "chacun à moins de la portée de ce modèle (coin le plus éloigné de son origine, lu dans le .glb) : " + ", ".join(
           f"{o['id_monde']} à {o['geometry'].distance(p['geometry']):.2f} m de {p['id_monde']} ({p['x3d_modele']}, "
           f"{portee(bibliotheque, p['x3d_modele']):.2f} m)" for o, p in contenus))
    employes = {o["x3d_modele"] for o in objets.values()} | set(terre.get("non_repris", {}))
    zone_bati = bati.zone_du_bati(fiche)   # rectangle de la zone, et emprise de l'urbanisme visible du navire
    oublies = [nom for nom, f in modeles(bibliotheque).items() if zone_bati.contains(shapely.Point(f["xy"]))
               and nom not in employes]
    ok(not oublies, "chaque modèle positionné de la bibliothèque dans le rectangle de la zone ou l'emprise de "
                    "l'urbanisme est celui d'un objet du maître, ou écarté par la fiche ([terre.non_repris])"
                    + "".join(f" ; à traiter : {nom}" for nom in oublies))
    # Sommet du maître face au sommet mesuré ; un sommet estimé (amer que le LiDAR HD ne voit pas, ou pas en entier)
    # est un écart dit.
    cotes = {i: amers[i]["HEIGHT"] + niveaux["pm95"] for i in mesures}
    mesures_ok = [i for i, m in mesures.items() if m["vu"]]
    sans = [i for i in mesures if voulus[i]["HEIGHT"] is None]
    ok(all(nul(amers[i]["HEIGHT"]) if i in sans else
           abs(cotes[i] - (m["sommet"] if m["vu"] else voulus[i]["HEIGHT"] + niveaux["pm95"])) <= SOMMET
           for i, m in mesures.items()),
       f"{len(mesures_ok)} amers : sommet du maître égal au sommet mesuré au MNS LiDAR HD, à {SOMMET:g} m près ; "
       f"{len(mesures) - len(mesures_ok) - len(sans)} que le LiDAR HD ne voit pas, ou pas en entier (moins de "
       f"{100 * ENTIER:g} % de la structure de la source), à leur sommet estimé (pied + structure) : "
       + ", ".join(i for i in mesures if i not in mesures_ok + sans)
       + f" ; {len(sans)} sans hauteur, ni sommet mesuré ni structure à la source : " + ", ".join(sans))
    feux = [(o, objets[o["id_support"]]) for o in maitre["LIGHTS_P"] if o["id_support"] in amers]
    # Un feu ou un amer sans hauteur (feu d'obstacle, tour que le LiDAR HD ne voit pas) ne se compare pas : listé.
    cotes_feux = [(f, p) for f, p in feux if not (nul(f["HEIGHT"]) or nul(p["HEIGHT"]))]
    ok(all(feu["HEIGHT"] < porteur["HEIGHT"] for feu, porteur in cotes_feux),
       f"{len(cotes_feux)} feux portés par un amer, chacun sous son sommet : " + ", ".join(
           f"{feu['id_monde']} {feu['HEIGHT']:g} m sous {porteur['id_monde']} {porteur['HEIGHT']:g} m"
           for feu, porteur in cotes_feux) + "".join(
           f" ; sans hauteur, non comparé : {feu['id_monde']} {dit(feu['HEIGHT'])} sur {porteur['id_monde']} "
           f"{dit(porteur['HEIGHT'])}" for feu, porteur in feux if nul(feu["HEIGHT"]) or nul(porteur["HEIGHT"])))
    equipements = [o for table in EQUIPEMENTS.values() for o in maitre[table]]
    ok(all(o["id_support"] in amers and o["geometry"].equals(amers[o["id_support"]]["geometry"]) for o in equipements)
       and not any(nul(o["CATSIT"]) for o in maitre["SISTAT_P"]),
       f"{len(equipements)} stations de signaux et de radar, chacune sur l'amer qui la porte ; CATSIT présent")
    # Port : la grue à terre, au sommet et à la hauteur de structure mesurés ; le pont sur l'eau navigable du patch.
    solide = shapely.union_all([o["geometry"] for table in ("LNDARE_A", "SLCONS_A") for o in maitre[table]])
    eau = emprise.difference(solide)
    ok(all(texte(objets[o["id_monde"]].get(c)) == texte(o.get(c)) for table in PORT for o in attendus[table]
           for c in ("HEIGHT", "VERLEN", "CATBRG", "OBJNAM", "x3d_hauteur"))
       and all(solide.contains(o["geometry"]) and o["VERLEN"] > VU for o in maitre["CRANES_P"])
       and all(o["geometry"].intersects(eau) and not nul(o["CATBRG"]) and np.isfinite(o["x3d_hauteur"])
               and not (mobile(o) and any(not nul(o.get(c)) for c in ("VERCLR", "VERCCL", "VERCOP")))
               for o in maitre["BRIDGE_A"]),
       f"port : {len(maitre['CRANES_P'])} grues sur les terres du maître, sommet et hauteur de structure mesurés au "
       f"LiDAR HD ; {len(maitre['BRIDGE_A'])} ponts sur l'eau navigable du patch, catégorie présente, dessus du "
       "tablier coté, aucune hauteur libre aux ponts mobiles : " + ", ".join(
           f"{o['id_monde']} {o['OBJNAM']}, {o['geometry'].intersection(eau).area:.0f} m² sur l'eau du patch"
           for o in maitre["BRIDGE_A"]))

    # Gel 3 : la navigation telle qu'au repère, hors les amers ajoutés ici et la pose (modèle, cap) des amers porteurs
    # de feu et des tours de feu que la fiche nomme.
    gel = fiche.get("gels", {}).get("repere_3", GEL.format(zone=zone))
    aeriens = {o["id_monde"] for o in maitre["LIGHTS_P"] if MARQUE in o["SORIND"]}   # feux de l'étape 7 : admis au gel 3
    ecarts_gel = ecarts_au_gel(zone, gel, NAVIGATION, chemin, lambda i, champ: i in mesures or i in aeriens or (
        champ in POSE and (i in amers or i in tours)))
    ok(not ecarts_gel, f"navigation inchangée depuis {gel} ({len(NAVIGATION)} tables et identifiants), hors les "
                       "amers de l'étape 7 et le modèle et le cap des amers porteurs de feu et des tours de feu "
                       "que la fiche nomme")

    # Listes pour la relecture : rien n'arrête l'outil.
    hors = admis_hors_patch(fiche)
    print(f"  amers : {len(amers)} ; tours de feu à modèle de la bibliothèque : {len(tours)}")
    for i, o in (amers | {i: objets[i] for i in tours}).items():
        m = mesures.get(i)
        print(f"    {i} {o['OBJNAM'] or ''} ({o['geometry'].x:.2f} / {o['geometry'].y:.2f}) {o['table'][:6]}"
              + "".join(f" {c} {o[c]}" for c in ("CATLMK", "FUNCTN") if o.get(c))
              + (f" ; source {dit(m['lue'])} / {dit(m['structure'])} m ; LiDAR HD : sommet {fr(m['sommet'])}, sol "
                 f"{fr(m['sol'])} m NM" + (" (sommet de la fiche)" if m["fiche"] else "" if not m["structure"] else
                                           f", {100 * (m['sommet'] - m['sol']) / m['structure']:.0f} % de la structure"
                                           + ("" if m["vu"] else " (sommet estimé)")) if m else " ; étape 6")
              + f" ; HEIGHT {dit(o['HEIGHT'])}, VERLEN {dit(o['VERLEN'])} ; modèle {o['x3d_modele'] or 'aucun'}, cap "
              + dit(o["x3d_cap"]) + (f", dans le modèle de {o['x3d_dans']}" if o["x3d_dans"] else "")
              + (" ; hors du patch" if any(a in o["SORIND"] for a in hors) else " ; dans le patch"))
    print(f"  port : {sum(len(maitre[table]) for table in PORT)} objets ; écartés par la fiche : "
          f"{len(terre.get('port_ecartes', {}))}")
    for o in (o for table in PORT for o in maitre[table]):
        centre = o["geometry"].centroid
        print(f"    {o['id_monde']} {o['OBJNAM'] or ''} ({centre.x:.2f} / {centre.y:.2f})"
              + "".join(f" {c} {o[c]:g}" if isinstance(o[c], float) else f" {c} {o[c]}"
                        for c in ("CATCRN", "HEIGHT", "VERLEN", "CATBRG", "VERCLR", "x3d_hauteur") if not nul(o.get(c)))
              + ("" if "VERCCL" not in o or not nul(o["VERCLR"]) else
                 " ; pont mobile, dessiné ouvert : sans hauteur libre (ordre d'ETDEL du 13/11/2026)" if mobile(o) else
                 " ; sans hauteur libre (VERCLR), qu'aucune source ne donne") + f" ; {o['SORIND']}"
              + (" ; déborde du patch, admis par la fiche" if any(a in o["SORIND"] for a in hors) else ""))
    for quoi, motif in terre.get("port_ecartes", {}).items():
        print(f"    écarté : {quoi} : {motif}")
    return maitre


def rapport(zone: str, fiche: dict, emprise, maitre: dict) -> None:
    """Inventaire des amers des sources et des modèles de la bibliothèque, dans le rectangle de la zone et à ses
    abords : build/rapports/<zone>_amers.md."""
    niveaux, terre = fiche["niveaux"], fiche["terre"]
    bibliotheque, fenetres = SOURCES / fiche["sources"]["bibliotheque"], SOURCES / fiche["sources"]["amers"]
    rectangle = shapely.box(*(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max")))
    urbanisme = bati.zone_du_bati(fiche)   # le rectangle et l'emprise de l'urbanisme visible du navire
    shom = lire_shom(SHOM, rectangle.buffer(LOIN))
    au_maitre = {source(o): o for table in TERRE for o in maitre[table]}
    amers = [m | {"table": table} for couche, table in (AMERS | NOMMES).items() for m in shom[couche]
             if couche == "lndmrk" or (couche in AMERS and not nul(m.get("height"))) or m["inspireid"] in au_maitre]
    donnes = {}   # {modèle: amers des sources auxquels la fiche le donne}
    for i, entree in terre.get("amers", {}).items():
        donnes.setdefault(entree.get("modele"), []).append(i)

    # Zones voisines ([terre].voisins) : un amer de leur patch est à leur maître, l'inventaire le dit.
    voisins = {v: shapely.Polygon(tomllib.loads((CONFIG / "zones" / f"{v}.toml").read_text(encoding="utf-8"))
                                  ["emprise"]["contour"]) for v in terre.get("voisins", ())}

    def lieu(xy) -> str:
        point = shapely.Point(xy)
        chez = next((f"patch de {v}" for v, contour in voisins.items() if contour.contains(point)), None)
        return ("dans le patch" if emprise.contains(point) else
                f"rectangle, {chez}" if chez and rectangle.contains(point) else
                f"rectangle, hors du patch{' et des voisins' * bool(voisins)}" if rectangle.contains(point)
                else "emprise de l'urbanisme, hors du rectangle" if urbanisme.contains(point)
                else f"hors du rectangle, à {rectangle.distance(point):.0f} m" + (f", {chez}" if chez else ""))

    def modele_de(m: dict) -> str:
        """Modèle de la fiche de zone, sinon le modèle positionné le plus proche à moins de PROCHE ; écart au SHOM."""
        if dans := terre.get("amers", {}).get(m["inspireid"], {}).get("dans"):
            return f"dans le modèle de {dans}"
        nom = terre.get("amers", {}).get(m["inspireid"], {}).get("modele") or min(
            (n for n, f in modeles(bibliotheque).items() if np.hypot(*np.subtract(f["xy"], m["xy"])) < PROCHE),
            key=lambda n: np.hypot(*np.subtract(modeles(bibliotheque)[n]["xy"], m["xy"])), default=None)
        return "aucun" if nom is None else (
            f"`{nom}`, fiche à {np.hypot(*np.subtract(modeles(bibliotheque)[nom]['xy'], m['xy'])):.1f} m")

    lignes = [f"# Amers de la zone {fiche['zone']['nom']} : inventaire de l'étape 7", "",
              f"Produit par `python -m outils.monde_s57.terre {zone}` ; ne pas retoucher. Positions en mètres Lambert "
              "Manche, cotes en mètres au-dessus du niveau moyen (NM). Hauteurs de source : `height` / `verlen` du "
              f"SHOM. LiDAR HD : plus haute maille du MNS à moins de {RAYON:g} m (ou du rayon de la fiche) et médiane "
              f"du MNT de {ANNEAU[0]:g} à {ANNEAU[1]:g} m autour de l'amer. Jamais diffusé.", "",
              "## 1. Amers des sources dans le rectangle de la zone", "",
              "| Source | Classe | Nom | x / y | SHOM h / v | Sommet / sol LiDAR HD | Plan du SHOM, Pub 114, Pub 191 | "
              "Modèle de la bibliothèque | Où | Au maître |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m in sorted((m for m in amers if rectangle.contains(shapely.Point(m["xy"]))), key=lambda m: m["xy"]):
        entree, o = terre.get("amers", {}).get(m["inspireid"], {}), au_maitre.get(m["inspireid"])
        sommet, sol = mesurer(fenetres, o["geometry"].coords[0] if o else m["xy"], entree.get("rayon", RAYON),
                              niveaux["nm_ign69"])   # au point du maître, quand la fiche l'a placé ailleurs
        classe = m["table"][:6] + "".join(f" {c.upper()} {m[c]:g}" if isinstance(m[c], (int, float, np.number))
                                          else f" {c.upper()} {m[c]}" for c in ("catlmk", "functn", "catsil", "convis")
                                          if not nul(m.get(c)))
        classe += "".join(f" + {c.upper()}" for c in ("lights", *EQUIPEMENTS) if m.get(c))
        lignes.append(f"| {m['inspireid']} | {classe} | {m.get('objnam') or ''} | {m['xy'][0]:.2f} / {m['xy'][1]:.2f} "
                      f"| {dit(m.get('height'))} / {dit(m.get('verlen'))} | {fr(sommet)} / {fr(sol)} | "
                      f"{entree.get('lu', '')} | {modele_de(m)} | {lieu(m['xy'])} | "
                      + (f"{o['id_monde']}, HEIGHT {o['HEIGHT']:g}" if o else "non") + " |")
    reservoirs = [m for m in shom["siltnk"] if m["inspireid"] not in {a["inspireid"] for a in amers}
                  and rectangle.contains(shapely.Point(m["xy"]))]
    lignes += ["", "Réservoirs du SHOM (siltnk sans hauteur) dans le rectangle, non repris ici (bâti) : "
               f"{len(reservoirs)}, dont {sum(emprise.contains(shapely.Point(m['xy'])) for m in reservoirs)} dans le "
               "patch.", ""]
    lignes += [f"- {ligne}" for ligne in terre.get("autres", ())]
    lignes += ["", "## 2. Modèles positionnés de la bibliothèque dans le rectangle de la zone", "",
               "| Modèle | x / y | Où | Emploi | Sources de sa fiche |", "|---|---|---|---|---|"]
    for nom, f in modeles(bibliotheque).items():
        if rectangle.contains(shapely.Point(f["xy"])):
            emploi = (f"amer ou tour de feu {', '.join(donnes[nom])}" if nom in donnes else
                      "sans amer dans les sources : ajouté ([[terre.ajouts]])"
                      if any(a["modele"] == nom for a in terre.get("ajouts", ())) else
                      "non repris : " + terre.get("non_repris", {}).get(nom, "À TRAITER"))
            lignes.append(f"| `{nom}` | {f['xy'][0]:.2f} / {f['xy'][1]:.2f} | {lieu(f['xy'])} | {emploi} | "
                          + " ; ".join(f["sources"]) + " |")
    lignes += ["", f"## 3. Hors du rectangle, à moins de {LOIN / 1000:g} km : listés seulement", "",
               "| Amer du SHOM ou modèle de la bibliothèque | Nom | x / y | Distance au rectangle (m) |",
               "|---|---|---|---|"]
    dehors = [(rectangle.distance(shapely.Point(m["xy"])), f"{m['inspireid']} ({m['table'][:6]})",
               m.get("objnam") or "", m["xy"]) for m in amers]
    dehors += [(rectangle.distance(shapely.Point(f["xy"])), f"`{nom}`", f["nom"], f["xy"])
               for nom, f in modeles(bibliotheque).items()]
    lignes += [f"| {qui} | {nom} | {xy[0]:.0f} / {xy[1]:.0f} | {d:.0f} |" for d, qui, nom, xy in sorted(dehors)
               if 0 < d <= LOIN]
    lignes += ["", "## 4. Port : grues et ponts sur l'eau navigable du patch", "",
               "| Au maître | Classe | Nom | x / y | Attributs | Source |", "|---|---|---|---|---|---|"]
    for o in (o for table in PORT for o in maitre[table]):
        centre = o["geometry"].centroid
        attributs = ", ".join(f"{c} {dit(o[c]) if isinstance(o[c], float) else o[c]}"
                              for c in ("CATCRN", "HEIGHT", "VERLEN", "CATBRG", "VERCLR", "x3d_hauteur")
                              if not nul(o.get(c)))
        lignes.append(f"| {o['id_monde']} | {o['id_monde'].split('-')[1]} | {o['OBJNAM'] or ''} | {centre.x:.2f} / "
                      f"{centre.y:.2f} | {attributs} | {o['SORIND']} |")
    lignes += ["", "Écartés par la fiche (`[terre.port_ecartes]`) :", ""]
    lignes += [f"- {quoi} : {motif}" for quoi, motif in terre.get("port_ecartes", {}).items()]
    lignes += ["", "## Références", "", "### Documents utilisés", ""]
    # Sources propres à une zone ([terre].references), sinon celles du pilote, le Havre.
    lignes += [f"- {ligne}" for ligne in terre["references"]] if "references" in terre else [
               "- OpenStreetMap, extrait de la baie de Seine (état du 02/11/2026) ; IGN, BD TOPO (routes hors sol), "
               "LiDAR HD à 1 m du relief de la zone : le port.",
               "- SHOM, Balisage maritime (révision 20260617) ; carte marine raster du Havre à 1 m et à 2,5 m par "
               "pixel (vues du 11/11/2026), consultée.",
               "- IGN, LiDAR HD, MNS et MNT à 0,5 m, fenêtres des amers (téléchargées les 07 et 08/11/2026) ; BD "
               "ORTHO à 20 cm.",
               "- NGA, Pub 114 (capture du 14/09/2026) et Pub 191 (capture du 07/12/2024), consultées.",
               "- ETDEL, bibliothèque 3D (`sources/bibliotheque_3d_ancienne`) et sa liste "
               "`sources/releves_amers/le_havre/LISTE_AMERS.md`."]
    lignes += [f"- `config/zones/{zone}.toml`, `[terre]` ; `docs/30_monde.md`, § 7.6.5, 7.8.1, 7.9.", "",
               "### Documents utiles", "",
               "- OHI, S-57 App. B.1 annexe A (UOC) éd. 4.4.0, § 4.5.2, 4.6.2, 4.6.6.4, 4.6.9.3, 4.8.10, 4.8.15, "
               "12.11.3, 13.4.", ""]
    sortie = BUILD / "rapports" / f"{zone}_amers.md"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text("\n".join(lignes), encoding="utf-8")
    print(f"  inventaire : {sortie}")


def tracer(axe, maitre: dict, convergence: float, noms: bool) -> None:
    """Navigation du maître, puis bâtiments, silos, grues et ponts, sigle des stations (SS, Ra) et flèche du cap de
    chaque modèle."""
    navigation.tracer(axe, maitre, convergence, noms)
    for o in maitre["BRIDGE_A"]:
        axe.plot(*np.array(o["geometry"].exterior.coords).T, color="yellow", lw=1.5)
        axe.annotate(o["OBJNAM"] or o["id_monde"].split("-", 1)[1], o["geometry"].centroid.coords[0], ha="center",
                     fontsize=6, bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5})
    for o in maitre["CRANES_P"]:   # cercle vide : la grue reste visible sur la photographie
        axe.plot(o["geometry"].x, o["geometry"].y, marker="o", ls="none", mfc="none", mec="yellow", mew=1.2, ms=22)
        axe.annotate(f"grue, {o['HEIGHT']:g} m", (o["geometry"].x, o["geometry"].y), xytext=(14, 10), fontsize=6,
                     textcoords="offset points", bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5})
    for table, forme in (("BUISGL_P", "p"), ("SILTNK_P", "h")):
        for o in maitre[table]:
            axe.plot(o["geometry"].x, o["geometry"].y, marker=forme, ls="none", mfc="white", mec="black", mew=0.6, ms=9)
            axe.annotate(o["OBJNAM"] or o["id_monde"].split("-", 1)[1], (o["geometry"].x, o["geometry"].y),
                         xytext=(4, -9), textcoords="offset points", fontsize=6,
                         bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5})
    for table, sigle in (("SISTAT_P", "SS"), ("RADSTA_P", "Ra")):
        for o in maitre[table]:
            axe.annotate(sigle, (o["geometry"].x, o["geometry"].y), xytext=(-14, 5), textcoords="offset points",
                         fontsize=6, color="darkmagenta", fontweight="bold")
    for o in (o for table in (*AMERS.values(), "BUISGL_P", *TOURS) for o in maitre[table] if not nul(o["x3d_cap"])):
        cap = np.radians(o["x3d_cap"] - convergence)   # relèvement vrai → grille (§ 4.7 : ψ_g = ψ − γ)
        axe.annotate("", (o["geometry"].x + FLECHE * np.sin(cap), o["geometry"].y + FLECHE * np.cos(cap)),
                     (o["geometry"].x, o["geometry"].y), arrowprops={"arrowstyle": "->", "color": "cyan", "lw": 1.2})


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait les amers et le bâti depuis les sources : les corrections faites à la main sont "
                              "perdues")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    emprise, chemin = shapely.Polygon(fiche["emprise"]["contour"]), MAITRES / arguments.zone / "maitre.gpkg"
    if "neufs" in fiche["sources"]:
        SUPPLEMENTS.append((SOURCES / fiche["sources"]["neufs"]).resolve())
    mettre_au_gabarit(chemin)
    if not arguments.ecraser and {o["id_monde"] for o in lire(chemin, "LNDMRK_P")} - porteurs(chemin):
        print(f"Amers du maître gardés tels quels : {chemin} (--ecraser pour les refaire depuis les sources)")
    else:
        ecrire(chemin, dessiner(fiche, emprise, chemin)[0])
        print(f"Amers écrits : {chemin}")
    batir = "bati" in fiche["terre"]   # la règle du bâti est à la fiche : seconde partie de l'étape
    if batir and not arguments.ecraser and lire(chemin, "BUISGL_A"):
        print("Bâti du maître gardé tel quel (--ecraser pour le refaire depuis les sources)")
    elif batir:
        ecrire(chemin, bati.dessiner(fiche, chemin)[0])
        print(f"Bâti écrit : {chemin}")
    navigation.refaire_a_neuf(chemin)   # tout est écrit : octets indépendants du fichier de départ
    maitre = controler(arguments.zone, fiche, emprise, chemin)
    rapport(arguments.zone, fiche, emprise, maitre)
    navigation.apercus(BUILD / "apercus" / arguments.zone, fiche, emprise, chemin, maitre, "terre", tracer)
    if batir:
        bati.controler(fiche, emprise, chemin, maitre)
        bati.apercus(BUILD / "apercus" / arguments.zone, fiche, emprise, maitre)
    # Étages gelés : squelette et fonds face au repère du gel 2, puis la navigation, qui rejoue leurs contrôles.
    gel = navigation.REPERE.format(zone=arguments.zone)
    ecarts = ecarts_au_gel(arguments.zone, gel, GELEES, chemin)
    print(f"  squelette et fonds face à {gel} ({', '.join(GELEES)}) : " + (
        f"{len(ecarts)} écarts sur {sorted({e[0] for e in ecarts})}, listés ci-dessus" if ecarts else
        "inchangés, hors les écarts admis listés ci-dessus"))
    resultat = subprocess.run([sys.executable, "-m", "outils.monde_s57.navigation", arguments.zone], cwd=RACINE,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"  python -m outils.monde_s57.navigation {arguments.zone} : "
          + ("passe" if resultat.returncode == 0 else "ÉCHEC, " + resultat.stderr.strip().splitlines()[-1]))
    echecs = [f"le gel ({gel})"] * bool(ecarts) + ["navigation"] * (resultat.returncode != 0)
    sys.exit(f"Amers contrôlés, mais {' et '.join(echecs)} ne passe plus." if echecs else None)


if __name__ == "__main__":
    main()
