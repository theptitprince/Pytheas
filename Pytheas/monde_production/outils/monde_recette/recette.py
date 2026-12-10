# ETDEL © 2026 — recette croisée d'une zone : maître ↔ cellule S-57 ↔ 3D ↔ fichiers moteur, journal des écarts, rapport
"""Recette croisée (docs/30_monde.md, § 7.10.1 ; § 7.8.1, étape 9), indépendante des contrôles que chaque outil lance
sur sa propre sortie : elle relit les fichiers livrés d'après leur format et les compare au maître.

    python -m outils.monde_recette.recette --zone le_havre     # code de sortie 0 (conforme) ou 1
    python -m outils.monde_recette.recette --monde             # le monde en pyramide, build/monde/ ; 0 ou 1

Lit maitres/<zone>/, config/zones/<zone>.toml, banque/catalogue.json, build/godot/ (la dernière zone générée) et, s'ils
existent, la cellule de la zone dans build/enc/ENC_ROOT/ et build/derives/<zone>/derives.gpkg. Ne régénère rien.
Écrit build/recette/<zone>/rapport.md et journal_ecarts.csv : les écarts relevés ici, chacun avec le lieu de sa
correction et sa gravité pour un navire qui manœuvre, puis les écarts marqués au maître (§ 7.11.4).
Avec --monde : les maîtres de [maitres] de config/monde.toml, chacun face à build/monde/ (tuiles z/x/y, index au format
2 et ses placements, racine, ecdis/ENC_ROOT/ aux FIDN par rang), puis le monde lui-même (§ 7.10.1, « Monde en
pyramide ») ; écrit build/recette/manche/rapport.md (2e ligne : le verdict, que paquet --monde recopie) et
journal_ecarts.csv, et compare Le Havre et Port 2000 à la recette de leur édition 3 (build/paquet/<zone>/recette/).
Un écart relevé se corrige dans le maître ou dans l'outil qui a produit la sortie, jamais dans la sortie (§ 7.2).
Preuve que la recette sait échouer : python -m outils.monde_recette.preuve --zone le_havre (ou --monde).
"""

import argparse
import contextlib
import csv
import functools
import hashlib
import io
import json
import math
import re
import struct
import sys
import tomllib
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyogrio
import pyogrio.raw
import pyproj
import rasterio
import rasterio.features
import rasterio.transform
import shapely

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES, REGISTRE
from maree.evaluation import surface   # ZH du lieu (maree/ZH.f32) pour un maître sans [niveaux] : la base
from outils.monde_3d import donnees_moteur   # clé de garde des doublons (unir)
from outils.monde_3d.generer import balise, coffre, flottante, lire_maitre, non_construits   # ce que le générateur ne construit pas, avec son motif
from outils.monde_3d.bati import (AIRE_PENTE, DISTANCES as DISTANCES_BATI, PENTE_MAX,
                                  TOLERANCE as TOLERANCE_BATI)   # contrat du bâti collé
from outils.monde_3d.bati_enrichi import SAILLIE as SAILLIE_DETAIL   # saillie du nœud « detail » du bâti
from outils.monde_s57 import fonds as fonds_s57   # devant_quais, rejoué pour la classe des nœuds abaissés au bord
from outils.monde_3d.donnees_moteur import MAREE_LIVREE   # fichiers de maree/ livrés au monde (§ 7.12.1)

REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
COTE = REGION["tuiles"]["pas_m"]   # m : côté d'une tuile (§ 7.5.2)
# PROJ fait foi pour la recette : il ne passe par aucun des modules géo des outils contrôlés (§ 7.3.1).
PROJ = pyproj.Proj(REGION["projection"]["proj"])

TOL = 0.05          # m : concordance de position par identifiant (§ 7.10.1) ; même valeur pour les cotes (5 cm)
BORD_QUAI = 2.5     # m : nœud abaissé par devant_quais admis à moins de cette distance du bord d'une emprise cotée
#                     (décision de l'orchestrateur général, 29/11/2026)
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

# Monde en pyramide (§ 7.5.1, § 7.12.1)
PAS_NIVEAU = {15: 5, 13: 10, 11: 50, 9: 200}   # m : pas des grilles par niveau, confirmés par ETDEL le 17/11/2026
Z_FIN = 16   # le contour d'une tuile suit les lignes du carroyage du niveau le plus fin (§ 7.5.1 ; en tête de pyramide.py)
# Fonds de la base pour le moteur (§ 7.12.1, ETDEL 18/11/2026) : fonds_25.* des tuiles de 9, MNT de la base à 25 m ;
# lu par le moteur comme un niveau de pas 25 entre le 13 et le 11. Clé 25 des mosaïques, hors de PAS_NIVEAU.
FONDS_25 = 25
PAS_LECTURE = {15: 5, 13: 10, FONDS_25: 25, 11: 50, 9: 200}   # m ; ordre où répond le fond : le plus fin présent
FICHIERS_TUILE = ("terrain.glb", "altitude.bin", "altitude.json", "fonds_25.bin", "fonds_25.json", "ouvrages.glb",
                  "flottants.glb")   # § 7.12.1
CHAMPS_PLACEMENT = {"modele", "fichier", "x", "y", "rotation_deg", "cote", "reference_cote", "collision", "radar",
                    "epouse_terrain", "anneau"}   # § 7.12.1, index au format 2
FIDN_RANG = 10_000_000   # FIDN d'un objet dans la cellule : rang du maître × 10⁷ + FIDN de la table ids (§ 7.3.7)
# Clé de source d'un doublon entre maîtres : identifiant SHOM (FR…) ou cleabs de la BD TOPO cité par SORIND (§ 7.8.1,
# étape 8) ; même forme que celle de outils/monde_3d/monde.py, écrite ici à part.
CLE_SOURCE = re.compile(r"\b(?:FR\d{6,}|[A-Z]{8}\d{16})\b")
# ESTIME : aire des faces de toit d'un bâtiment sur celle de son emprise au maître. Construit une fois : près de 1 (le
# modèle suit l'emprise simplifiée à 0,5 m, § 7.8.4) ; deux fois : près de 2. Au-delà du milieu, il l'est deux fois.
TOIT_DOUBLE = 1.5
# Maîtres incomplets, admis (décisions d'ETDEL du 17/11/2026) : ce qui en est recetté (noms des contrôles) et pourquoi.
INCOMPLETS = {
    "base": ({"concordance_cellule", "carte_fond"},
             "la base ne porte au monde que sa cellule XX3SEINE et le relief et les fonds hors des contours des maîtres "
             "(§ 7.5.2) : sont recettés sa cellule, la carte face au fond du monde hors de ces contours, et les grilles "
             "hors de ces contours (contrôle du monde « Fonds du monde »)"),
}
# Foyers au-dessus du sommet du modèle qui les porte, admis : identifiant du feu → (écart maximal admis en m, motif).
FOYERS_ADMIS = {"LHV-LIGHTS-0034": (0.05, "phare de la Hève, foyer SHOM 126,04 m, modèle de la bibliothèque d'ETDEL à "
                                          "126,00 m, décision d'ETDEL du 19/11/2026")}
RENOMMES = {"Concordance maître ↔ mobilier.json et remarquables : place, cap":
            "Concordance maître ↔ placements de l'index et remarquables : place, cap"}   # monde : plus de mobilier.json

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


def noeud_corps(octets) -> tuple[dict, dict]:
    """(document JSON, nœud « corps ») d'un .glb de bâti ; le nœud est {} s'il manque."""
    doc = json.loads(bytes(octets[20:20 + struct.unpack_from("<I", octets, 12)[0]]))
    return doc, next((n for n in doc["nodes"] if n.get("name") == "corps"), {})


MOTIF_ABAISSE = f"pente bornée à {PENTE_MAX:g}°"   # motif de l'inscription `abaisse` (en tête de outils/monde_3d/bati.py)


MOTIF_POSE = "faîtage sous le sol 3D, posé sur le sol 3D (décision d'ETDEL du 19/11/2026)"   # motif de `pose_sol` (bati.py)


def erreurs_pose(inscrit: dict, faite_maitre: float, sommet: float, sols: np.ndarray) -> list[str]:
    """Anomalies d'un bâtiment inscrit à `pose_sol` ({"base", "hauteur", "motif"}, contrat de bati.py) : motif exact ;
    faîtage du maître non au-dessus du sol 3D le long des murs (`sols`), sinon l'inscription est abusive ; hauteur > 0 ;
    sommet construit = base + hauteur ; base au plus bas du sol le long des murs, à TOL près."""
    base, hauteur = inscrit.get("base"), inscrit.get("hauteur")
    if not isinstance(base, (int, float)) or not isinstance(hauteur, (int, float)):
        return [f"inscription `pose_sol` {inscrit} : base et hauteur attendues"]
    erreurs = []
    if inscrit.get("motif") != MOTIF_POSE:
        erreurs.append(f"inscription `pose_sol` : motif attendu « {MOTIF_POSE} »")
    if faite_maitre > sols.max():
        erreurs.append(f"inscription `pose_sol` abusive : faîtage du maître à {faite_maitre:.2f} m, au-dessus du sol 3D "
                       f"le long des murs ({sols.max():.2f} m)")
    if not hauteur > 0:
        erreurs.append(f"hauteur posée {hauteur} m, non strictement positive")
    if not abs(sommet - (base + hauteur)) <= TOL:
        erreurs.append(f"hauteur posée : sommet construit à {sommet:.2f} m pour base {base:.2f} + hauteur "
                       f"{hauteur:.2f} = {base + hauteur:.2f} m")
    if not abs(base - sols.min()) <= TOL:
        erreurs.append(f"base posée à {base:.2f} m, sol 3D le plus bas le long des murs à {sols.min():.2f} m")
    return erreurs


FORMES_CUVE = ("flottant", "fixe")


def erreurs_cuve(inscrit: dict, voulu: float, construit: float, couvert_au_sommet: float, aire: float) -> list[str]:
    """Anomalies d'une cuve inscrite à `cuves` ({"forme", "robe", "pont", "sommet"}, contrat de bati.py) : forme connue ;
    sommet = faîtage du maître (`voulu`) et = plus haut point construit de ses faces (`construit`), à TOL près ; flottant :
    robe = sommet, pont sous la robe, sans couvercle (faces au niveau du sommet couvrant au moins la moitié de l'emprise,
    `couvert_au_sommet` sur `aire`, règle de « construit ») ; fixe : robe sous le sommet."""
    forme, robe, pont, sommet = (inscrit.get(k) for k in ("forme", "robe", "pont", "sommet"))
    if forme not in FORMES_CUVE:
        return [f"inscription `cuves` : forme {forme!r} inconnue (flottant ou fixe)"]
    if not all(isinstance(v, (int, float)) for v in (robe, sommet)):
        return [f"inscription `cuves` {inscrit} : robe et sommet attendus"]
    erreurs = []
    if not abs(sommet - voulu) <= TOL:
        erreurs.append(f"cuve : sommet inscrit {sommet:.2f} m, faîtage du maître {voulu:.2f} m")
    if not abs(sommet - construit) <= TOL:
        erreurs.append(f"cuve : sommet inscrit {sommet:.2f} m, plus haut point construit {construit:.2f} m")
    if forme == "flottant":
        if not abs(robe - sommet) <= TOL:
            erreurs.append(f"cuve flottante : robe à {robe:.2f} m, sommet à {sommet:.2f} m")
        if not isinstance(pont, (int, float)) or not pont < robe:
            erreurs.append(f"cuve flottante : pont {pont} non sous la robe ({robe:.2f} m)")
        if couvert_au_sommet >= aire / 2:
            erreurs.append(f"cuve flottante : couvercle, {couvert_au_sommet:.0f} m² de faces au niveau du sommet "
                           f"sur {aire:.0f} m² d'emprise")
    elif not robe < sommet:
        erreurs.append(f"cuve fixe : robe à {robe:.2f} m, non sous le sommet ({sommet:.2f} m)")
    return erreurs


def de_voisin(voisins, hauteurs: np.ndarray, pm95: float, point, haut: float) -> bool:
    """Face plus haute que son bâtiment, expliquée par un voisin mitoyen : un bâtiment d'un maître (arbre `voisins`,
    HEIGHT `hauteurs`) à moins de 0,5 m de son centre, au faîtage pas plus bas qu'elle (TOL près)."""
    proches = voisins.query(shapely.Point(point), predicate="dwithin", distance=0.5 + TOL)
    return bool((hauteurs[proches] + pm95 + TOL >= haut).any())


def plus_haut_construit(hauts: np.ndarray, centres: np.ndarray, voulu: float, voisins, hauteurs: np.ndarray,
                        pm95: float) -> float:
    """Plus haut point construit d'une cuve parmi les faces à moins de 0,5 m de son emprise (`hauts`, `centres`) : une
    face au-dessus de son faîtage (`voulu` + TOL) expliquée par un voisin mitoyen (de_voisin, règle du bâti ordinaire)
    n'est pas la sienne."""
    siennes = [h for h, c in zip(hauts.tolist(), centres) if not (h > voulu + TOL and de_voisin(
        voisins, hauteurs, pm95, c, h))]
    return max(siennes, default=-math.inf)


def classer_fonds_15(livre: np.ndarray, mnt: np.ndarray, present: np.ndarray, fin: np.ndarray, mer: np.ndarray
                     ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mailles de 15 présentes (`present`) d'un maître, face à son MNT (float32) : hors de `fin` (contour d'un maître
    fin, jugé par le contrôle de ce maître), égales au bit près ; une différente en mer de la base (`mer`), où la toile
    du § 7.12.1 la change, est renvoyée au contrôle « Fonds du monde ». Rend (au bit, renvoyées, fausses)."""
    juge = present & ~fin
    differentes = juge & (livre.view(np.uint32) != np.ascontiguousarray(mnt).view(np.uint32))
    return juge & ~differentes, differentes & mer, differentes & ~mer


def ecart_faite(faite: float, voulu: float, inscrit: dict | None) -> tuple[float, str | None]:
    """(écart, anomalie ou None) du faîtage construit au faîtage du maître `voulu` (HEIGHT + PM95). Contrat de bati.py :
    construit = voulu, sauf un bâtiment inscrit à `abaisse` ({"m": a, "motif": MOTIF_ABAISSE}, a ≥ 0 : bati.py l'arrondit au cm), construit à
    voulu − a ; tout autre écart est une anomalie, comme une inscription qui n'a pas ce motif ou ce a."""
    if inscrit is None:
        attendu, erreur = voulu, None
    else:
        attendu = voulu - inscrit.get("m", 0.0)
        erreur = (None if inscrit.get("motif") == MOTIF_ABAISSE and inscrit.get("m", -1.0) >= 0
                  else f"inscription `abaisse` {inscrit} : motif attendu « {MOTIF_ABAISSE} » et m >= 0")
    ecart = abs(faite - attendu)
    if erreur is None and not ecart < TOL:
        erreur = (f"faîtage à {faite:.2f} m, {voulu:.2f} m au maître" + (
            "" if inscrit is None else f", moins {inscrit['m']:.2f} m inscrits à `abaisse` ({attendu:.2f} m)"))
    return ecart, erreur


def pentes_toits(octets) -> tuple[float, int]:
    """(pente la plus forte en degrés, nombre de triangles de toit de plus de AIRE_PENTE m² en plan au-delà de PENTE_MAX
    à 0,1° près) du nœud « corps » d'un .glb de bâti : matériaux « toit_* » et « mur_reservoir » (dessus du cône ; ses
    murs, verticaux, n'ont pas d'aire en plan)."""
    doc, _ = noeud_corps(octets)
    pire, trop = 0.0, 0
    for nom in {m["name"] for m in doc["materials"] if m["name"].startswith("toit_") or m["name"] == "mur_reservoir"}:
        t = lire_glb(octets, True, nom).get("corps")
        if t is None:
            continue
        a, b = (t[:, 1] - t[:, 0]).astype(float), (t[:, 2] - t[:, 0]).astype(float)
        n = np.cross(a, b)   # normale ; Y est la verticale
        haut = np.abs(n[:, 1]) / 2 > AIRE_PENTE
        pente = np.degrees(np.arccos(np.abs(n[haut, 1]) / np.linalg.norm(n[haut], axis=1)))
        pire, trop = max(pire, pente.max(initial=0.0)), trop + int((pente > PENTE_MAX + 0.1).sum())
    return pire, trop


def ecart_dragage(altitude: np.ndarray, attendue: float, un_cote: bool) -> tuple[float, int, float]:
    """Fond dragué (§ 7.6.4) : (échec, mailles plus profondes que la cote, écart maximal de ces mailles). Échec : à plat,
    l'écart absolu maximal ; d'un seul côté (chenal à sondes, les fosses sont gardées, DRVAL1 est la moindre profondeur),
    la plus haute maille au-dessus de la cote, comme monde_s57/fonds.py."""
    ecart = altitude - attendue
    return (float(ecart.max()) if un_cote else float(np.abs(ecart).max()),
            int((ecart < -TOL).sum()) if un_cote else 0, float(-ecart.min()) if un_cote and (ecart < -TOL).any() else 0.0)


def noeuds_devant_quais(fiche: dict, chemin: Path, mnt_nord: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """x, y des nœuds que monde_s57/fonds.py devant_quais abaisse dans une emprise cotée, rejoué sur le maître et le
    MNT maître (lignes du Nord au Sud) : plates-formes remises à leur cote, puis lecture étroite des faces de quai."""
    g = fonds_s57.Grille(fiche)
    if g.forme != mnt_nord.shape:
        return np.empty(0), np.empty(0)
    terres, ouvrages = fonds_s57.lire(chemin, "LNDARE_A"), fonds_s57.lire(chemin, "SLCONS_A")
    quais = [o for o in fonds_s57.lire(chemin, "SLCONS_L") if o["CATSLC"] not in fonds_s57.TALUS]
    z = mnt_nord.copy()
    for o in terres + ouvrages:
        if o.get("x3d_hauteur") is not None and np.isfinite(o["x3d_hauteur"]) and o.get("CATSLC") not in (12, 13):
            z[g.trame([o["geometry"]])] = o["x3d_hauteur"]
    solide = shapely.union_all([o["geometry"] for o in terres + ouvrages])
    with contextlib.redirect_stdout(io.StringIO()):   # ses messages sont ceux de fonds.py, pas de la recette
        change = fonds_s57.devant_quais(g, SimpleNamespace(quais=quais, solide_quais=solide), z, fiche["niveaux"]["pm95"])
    return g.X[change], g.Y[change]


def juger_emprise(cote: np.ndarray, abaisse: np.ndarray, x: np.ndarray, y: np.ndarray, forme, attendue: float
                  ) -> tuple[np.ndarray, list[tuple[float, float]]]:
    """Mailles d'une emprise cotée (cote au NM, abaissée par devant_quais ou non, centre x, y) → cotes à juger, et nœuds
    admis [(distance au bord, écart)] : un nœud abaissé à moins de BORD_QUAI du bord sort du jugement ; tout autre reste."""
    d = shapely.distance(shapely.points(x[abaisse], y[abaisse]), forme.boundary)
    admis = np.zeros(cote.size, bool)
    admis[np.flatnonzero(abaisse)[d < BORD_QUAI]] = True
    return cote[~admis], [(float(a), float(abs(c - attendue))) for a, c in zip(d[d < BORD_QUAI], cote[abaisse][d < BORD_QUAI])]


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


def controler(zone: str, godot: Path = BUILD / "godot", chemin: Path | None = None, monde: dict | None = None
              ) -> list[tuple]:
    """Déroule les contrôles : [(contrôle, « OK » | « ECHEC » | « NON CONTROLE », mesure, anomalies, où un écart se
    corrige, gravité pour un navire qui manœuvre)]. `godot` et `chemin` (le maître) : des copies, pour la preuve.
    `monde` : le maître `zone` relu dans le monde en pyramide `godot` (build/monde/) : {"rang", "ecartes" ({écarté:
    gardé}, doublons de tous les maîtres), "niveaux" (ceux de monde.json), "autres" (contours des autres maîtres fins),
    "batiments" (arbre des emprises du bâti de tous les maîtres, et leur HEIGHT), "base" (vrai pour une fenêtre de la
    base)}."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    niveaux = fiche["niveaux"] if monde is None else fiche.get("niveaux", monde["niveaux"])   # la base n'en a pas
    zh, pm95 = niveaux["zh"], niveaux["pm95"]
    chemin = chemin or MAITRES / zone / "maitre.gpkg"
    couches = [c for c, _ in pyogrio.list_layers(chemin) if re.fullmatch(r"[A-Z_]{6}_[PLA]", c)]
    objets = [dict(o, couche=c, classe=c[:6]) for c in couches for o in lire_couche(chemin, c)]
    par_id = {o["id_monde"]: o for o in objets}
    # Monde : un objet écarté comme doublon d'un autre maître n'est pas construit (§ 7.8.1, étape 8) ; les fichiers du
    # monde portent les objets de tous les maîtres, ceux de ce maître ont son préfixe (§ 7.3.7).
    ecartes = monde["ecartes"] if monde else set()

    def propre(i) -> bool:
        return monde is None or str(i).startswith(fiche["zone"]["code"] + "-")

    balises = {i: o for i, o in par_id.items()
               if balise(o["classe"]) and i not in ecartes}   # § 7.8.5
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as raster:
        mnt, x0, y0, pas = raster.read(1)[::-1], raster.bounds.left, raster.bounds.bottom, raster.res[0]
    # Zone à données : le contour du patch, où le maître fait foi ; à défaut le rectangle de la zone (§ 7.5.1).
    emprise = fiche["emprise"]
    contour = (shapely.Polygon(emprise["contour"]) if "contour" in emprise
               else shapely.box(emprise["x_min"], emprise["y_min"], emprise["x_max"], emprise["y_max"]))
    # Monde : toutes les cellules dans ecdis/ENC_ROOT/ du monde, FIDN décalés du rang du maître (§ 7.3.7) ; la base n'a
    # que les dérivés de sa bande (derives_u3).
    cellules = sorted((godot / "ecdis" / "ENC_ROOT" if monde else BUILD / "enc" / "ENC_ROOT").glob(
        f"*{fiche.get('s57', {}).get('cellule', zone.upper())}.000"))
    derives = BUILD / "derives" / zone / "derives.gpkg"
    if monde and cellules and not derives.is_file():
        derives = derives.with_name(f"derives_u{cellules[0].stem[2]}.gpkg")

    def json_livre(nom):
        return json.loads((godot / nom).read_text(encoding="utf-8"))

    @functools.cache
    def tuiles() -> list[dict]:
        index = json_livre("tuiles/index.json")
        return index["tuiles"] if monde else index["niveaux"][str(COTE)]

    def coin(t) -> tuple:
        """Origine du repère local des fichiers d'une tuile : coins[0] dans le monde (§ 7.12.1)."""
        return tuple(t["coins"][0]) if monde else (t["i"] * COTE, t["j"] * COTE)

    def dossier(t) -> str:
        return f"{t['z']}/{t['x']}/{t['y']}" if monde else t["dossier"]

    @functools.cache
    def pieces(fichier: str) -> dict[str, list]:
        """{id_monde: [(tuile, sommets (n, 3) en x, y Lambert Manche et cote)]} d'un .glb de toutes les tuiles
        (§ 7.3.3) ; dans le monde, les seuls objets de ce maître."""
        lus = {}
        for t in tuiles():
            if fichier in t["fichiers"]:
                x0, y0 = coin(t)
                for nom, s in lire_glb((godot / "tuiles" / dossier(t) / fichier).read_bytes()).items():
                    if propre(nom):
                        lus.setdefault(nom, []).append((t, np.column_stack(
                            (x0 + s[:, 0].astype(float), y0 - s[:, 2].astype(float), s[:, 1]))))
        return lus

    @functools.cache
    def sommets(fichier: str) -> dict[str, np.ndarray]:
        """{id_monde: sommets (n, 3) en x, y Lambert Manche et cote} d'un .glb de toutes les tuiles (§ 7.3.3)."""
        return {nom: np.concatenate([s for _, s in p]) for nom, p in pieces(fichier).items()}

    @functools.cache
    def placements() -> list[tuple]:
        """(placement, tuile, x, y Lambert Manche) de tous les mobilier.json ; dans le monde, ceux de l'index (x, y
        absolus, sans tuile), l'identifiant mis sous « id_monde »."""
        if monde:
            return [(dict(p, id_monde=i), None, p["x"], p["y"])
                    for i, p in json_livre("tuiles/index.json")["placements"].items()]
        return [(p, t, t["i"] * COTE + p["position"][0], t["j"] * COTE + p["position"][1])
                for t in tuiles() if "mobilier.json" in t["fichiers"]
                for p in json_livre(f"tuiles/{t['dossier']}/mobilier.json")["placements"]]

    @functools.cache
    def modele_pose(fichier: str, triangles: bool = False, matiere: str | None = None) -> np.ndarray:
        """Corps d'un modèle livré, en (Est, Nord à cap nul, haut) depuis son origine (§ 7.3.3) ; vide s'il n'a rien
        du matériau demandé."""
        corps = lire_glb((godot / fichier).read_bytes(), triangles, matiere).get("corps", np.empty((0, 3, 3)))
        return corps[..., [0, 2, 1]].astype(float) * (1, -1, 1)

    # Portiques de [habillage] et poses de [decor_lointain] (ponts vus de loin, § 7.5.3) : même placement « portique_<nom> »
    portiques = {"portique_" + q["nom"]: q for q in [*fiche.get("habillage", {}).get("portiques", ()),
                                                     *fiche.get("decor_lointain", {}).get("poses", ())]}

    @functools.cache
    def habilles() -> dict[str, tuple]:
        """{id: (placement, tuile, x, y)} des placements que la fiche déclare ([habillage], § 7.8.1, étape 10), qui
        ne viennent pas du maître : un décor par entrée de [[habillage.decor]], et le mobilier des quais, collé par
        tuile ; un portique par entrée de [habillage].portiques, « portique_<nom> ». Un placement « decor » ou
        « mobilier » que la fiche ne déclare pas n'en est pas."""
        decors = {"decor_" + d["nom"] for d in fiche.get("habillage", {}).get("decor", ())}
        # Monde : le mobilier collé est par tuile, tous maîtres mêlés : contrôle du monde (bati_et_mobilier).
        return {p["id_monde"]: (p, t, x, y) for p, t, x, y in placements()
                if p["modele"] == "decor" and p["id_monde"] in decors or p["id_monde"] in portiques or monde is None
                and "habillage" in fiche and (p["modele"], p["id_monde"]) == ("mobilier", f"mobilier_{t['i']}_{t['j']}")}

    def poses_maitre() -> list[tuple]:
        """Placements à retrouver au maître : tous, hors le bâti collé et ce que la fiche déclare en habillage ; dans le
        monde, ceux de ce maître."""
        return [pose for pose in placements() if pose[0]["modele"] != "bati" and pose[0]["id_monde"] not in habilles()
                and propre(pose[0]["id_monde"])]

    @functools.cache
    def fond() -> tuple[dict, np.ndarray]:
        """Grille physique livrée : en-tête, et profondeur du fond sous le ZH en chaque maille (§ 7.3.4). Dans le
        monde, sur le cadre du MNT maître : le fond du monde au centre de chaque maille, lu au niveau le plus fin
        présent (§ 7.12.1) ; NaN hors du monde."""
        if monde:
            e = {"origine": {"x": x0, "y": y0}, "pas_m": pas, "lignes": mnt.shape[0], "colonnes": mnt.shape[1]}
            # la base n'a pas de [niveaux] : son ZH est celui du lieu, la surface maree/ZH.f32, que lit aussi derives.py
            ici = zh if "niveaux" in fiche else surface("ZH", *centres()).astype(float)
            return e, ici - fond_niveau()[0].astype(float)
        e, grille = lire_grille(godot / "bathy" / f"{zone}.json")
        return e, zh - grille.astype(float)

    @functools.cache
    def centres() -> list[np.ndarray]:
        return np.meshgrid(x0 + pas * (np.arange(mnt.shape[1]) + 0.5), y0 + pas * (np.arange(mnt.shape[0]) + 0.5))

    @functools.cache
    def fond_niveau() -> tuple[np.ndarray, np.ndarray]:
        """Monde : cote et niveau qui répond au centre de chaque maille du cadre du MNT maître ; NaN et 0 hors du monde,
        même dans une maille de 200 m qui déborde du bord du monde (hors_du_monde)."""
        cote, niveau = altitude_monde(godot, *centres())
        dehors = hors_du_monde(godot, *centres())
        cote[dehors], niveau[dehors] = np.nan, 0
        return cote, niveau

    def quinze():
        """Mailles du cadre où le niveau 15 répond : celles où une cote se juge à plat (§ 7.5.1) ; partout hors du
        monde."""
        return fond_niveau()[1] == 15 if monde else True

    @functools.cache
    def exclus() -> np.ndarray:
        """Monde : mailles du cadre dans le contour d'un autre maître fin, dont la carte y répond."""
        e, _ = fond()
        return graver(e, [(monde["autres"], 1)], dtype="uint8") == 1 if not monde["autres"].is_empty \
            else np.zeros((e["lignes"], e["colonnes"]), bool)

    @functools.cache
    def abaisse() -> np.ndarray:
        """Mailles de la grille du fond où devant_quais abaisse un nœud d'une emprise cotée (maître à [niveaux])."""
        e, _ = fond()
        m = np.zeros((e["lignes"], e["colonnes"]), bool)
        if "niveaux" in fiche:
            x, y = noeuds_devant_quais(fiche, chemin, mnt[::-1])
            dedans = ((x >= e["origine"]["x"]) & (x < e["origine"]["x"] + e["colonnes"] * e["pas_m"])
                      & (y >= e["origine"]["y"]) & (y < e["origine"]["y"] + e["lignes"] * e["pas_m"]))
            m[maille(e, x[dedans], y[dedans])] = True
        return m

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

    def monde_livre():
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

    def objets_livres(nom: str) -> dict:
        """Objets de balisage.json ou d'obstacles.json ; dans le monde, ceux de ce maître."""
        return {i: e for i, e in json_livre(nom)["objets"].items() if propre(i)}

    def concordance_balisage():
        livre, banque = objets_livres("balisage.json"), json_livre("banque/catalogue.json")["modeles"]
        poses = {p["id_monde"] for p, *_ in placements()}
        pire, anomalies = comparer(balises, {i: (e["x"], e["y"]) for i, e in livre.items()})
        anomalies += attributs(livre, balises)
        anomalies += [f"{nom} : modèle livré, employé par aucune marque"   # monde : banque de tous les maîtres
                      for nom in sorted(set(banque) - {e["modele"] for e in livre.values()})] * (monde is None)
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
            if (e["support"], e["flottant"]) != (o["id_support"], flottante(o["classe"]) or flottante(porteur["classe"])):
                anomalies.append(f"{i} : support {e['support']}, flottant {e['flottant']} : pas ceux du maître")
            if e["cible_radar"] != (flottante(o["classe"]) or o["classe"][:3] == "BCN"):
                anomalies.append(f"{i} : cible_radar {e['cible_radar']} : pas celle de la classe {o['classe']}")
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
        livre = objets_livres("obstacles.json")
        attendus = {i: o for i, o in par_id.items() if o["classe"] in OBSTACLES and i not in ecartes}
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
        attendus = {i: o for i, o in par_id.items() if (o["x3d_modele"] is not None and o["x3d_modele"] not in banque
                    or o["classe"] == "CRANES" and o["HEIGHT"] is not None) and i not in ecartes}
        poses = poses_maitre()
        pire, anomalies = comparer(attendus, {p["id_monde"]: (x, y) for p, _, x, y in poses})
        anomalies += [f"{i} : placé {n} fois" for i, n in Counter(p["id_monde"] for p, *_ in poses).items() if n > 1]
        caps, hauts = 0.0, []
        for p, t, x, y in poses:
            i, o = p["id_monde"], attendus.get(p["id_monde"])
            if t is not None and (x // COTE, y // COTE) != (t["i"], t["j"]):   # monde : placements sans tuile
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
            or o["classe"] == "LNDMRK" and o.get("x3d_dans") is None and o["HEIGHT"] is not None) and i not in ecartes}
        livres = {**ouvrages, **flottants}
        # Un pont que generer.py liste comme non construit, avec son motif, est admis (décision d'ETDEL du 15/11/2026 :
        # ponts du sas Quinette) ; tout autre objet manquant est un écart.
        listes = non_construits(lire_maitre(chemin), pm95)
        admis = {i: listes[i] for i in set(attendus) - set(livres) if attendus[i]["classe"] == "BRIDGE" and i in listes}
        anomalies = [f"{i} : manquant" for i in sorted(set(attendus) - set(livres) - set(admis))]
        anomalies += [f"{i} : en trop" for i in sorted(set(livres) - set(attendus))]
        # Flotte : un ponton, et un coffre d'amarrage (MORFAC de CATMOR 7, décidé au maître, comme generer.coffre).
        anomalies += [f"{i} : pas dans le bon fichier (un ponton et un coffre CATMOR 7 flottent : flottants.glb, § 7.6.6)"
                      for i in livres
                      if (i in flottants) != (i.split("-")[1] == "PONTON" or i.split("-")[1] == "MORFAC"
                                              and coffre(par_id.get(i, {"CATMOR": None})))
                      or i in ouvrages and i in flottants]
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
        niveaux_pieces = Counter()
        if monde:   # un morceau est dans la tuile la plus fine écrite (15, sinon 13), qui nomme son maître (§ 7.12.1)
            quinze_ecrites = union_tuiles(godot, 15).buffer(-PRECISION)
            shapely.prepare(quinze_ecrites)
            for fichier in ("ouvrages.glb", "flottants.glb"):
                for i, morceaux in pieces(fichier).items():
                    for t, s in morceaux:
                        niveaux_pieces[t["z"]] += 1
                        centre = shapely.Point(s[:, :2].mean(axis=0))
                        if t["z"] not in (13, 15) or t["z"] == 13 and quinze_ecrites.contains(centre):
                            anomalies.append(f"{i} : morceau dans la tuile {dossier(t)}, pas la plus fine écrite")
                        if zone not in t["source"]:
                            anomalies.append(f"{i} : dans la tuile {dossier(t)}, dont la source ne nomme pas {zone}")
        return (f"{len(livres)} ouvrages 3D pour {len(attendus)} attendus, dont {len(flottants)} flottants ; "
                + "".join(f"{n} morceaux au niveau {z}, " for z, n in sorted(niveaux_pieces.items(), reverse=True))
                + "écart "
                f"maximal en plan {pire * 1000:.2f} mm ; " + " ; ".join(
                    [f"{len(ids)} ligne(s) en volume de {largeur:g} m de large"
                     for largeur, ids in sorted(largeurs.items())] + ponts
                    + [f"{i} non construit, admis, listé par generer.py : {motif}" for i, motif in sorted(admis.items())]
                )), anomalies

    def bati():
        batiments = [o for o in objets if o["couche"] in BATI]
        arbre = shapely.STRtree([o["geom"] for o in batiments])
        faites, anomalies = np.full(len(batiments), -np.inf), []
        abaisses = {i: r["abaisse"] for i, r in json.loads((BUILD / "monde_3d" / zone / "bati.json").read_text(
            encoding="utf-8")).items() if "abaisse" in r}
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
                # HEIGHT : sur la PM du coefficient 95 (§ 7.3.4) ; `abaisse` : inscription du registre
                _, erreur = ecart_faite(faites[k], o["HEIGHT"] + pm95, r.get("abaisse"))
                if erreur:
                    anomalies.append(f"{id_monde} : {erreur} (dans {i})")
        # Emprise au sol de chaque remarquable posé : ses triangles vus de dessus, réunis (§ 7.8.4).
        emprises = []
        for p, _, x, y in poses_maitre():
            if (godot / p["fichier"]).is_file():
                faces = shapely.polygons(modele_pose(p["fichier"], True)[..., :2])
                emprises.append(shapely.transform(shapely.union_all(faces[shapely.area(faces) > 1e-4]),
                                                  lambda q: tourner(q, x, y, p["rotation_deg"])))
        construits = np.isfinite(faites)
        ecart = max((ecart_faite(faites[k], batiments[k]["HEIGHT"] + pm95, abaisses.get(batiments[k]["id_monde"]))[0]
                     for k in np.nonzero(construits)[0]), default=0.0)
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
                        != (q["modele"], f"remarquables/{q['modele']}.glb", "sol" if "cote" not in q else "absolue", False)
                        or ("cote" in q and not abs(p["cote"] - q["cote"]) < TOL)   # cote absolue de la fiche
                        or "cote" not in q and not autour.min() - TOL <= p["cote"] <= autour.max() + TOL):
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
        decalage = monde["rang"] * FIDN_RANG if monde else 0   # § 7.3.7
        fidn = {l["id_monde"]: l["fidn"] + decalage for l in lire_couche(chemin, "ids")}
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
            if monde:   # dans le contour d'un autre maître fin, sa carte répond ; hors du monde, rien à juger
                carte[exclus()] = np.nan
                dehors = int((np.isfinite(carte) & np.isnan(profondeur)).sum())
                garde = ~shapely.contains_xy(monde["autres"], sondes[:, 0], sondes[:, 1])
                sondes, isobathes = sondes[garde], isobathes[~shapely.contains_xy(monde["autres"], *isobathes[:, :2].T)]
            if (n := int((faux := carte > profondeur + PRECISION).sum())):
                anomalies.append(f"{nom} : DRVAL1 plus profond que le fond sur {n} mailles, jusqu'à "
                                 f"{np.nanmax(carte - profondeur):.2f} m" + (" (niveau qui répond : " + ", ".join(
                                     f"{'fonds_25' if z == FONDS_25 else z} : {k}" for z, k in sorted(Counter(fond_niveau()[1][faux].tolist()).items(),
                                                                     reverse=True)) + ")" if monde else ""))
            hors = []   # sous un fond NaN : hors du monde, non jugés (autour : une maille NaN des neuf suffit)
            for quoi, points, sous in (("sondes", sondes, profondeur), ("points d'isobathe", isobathes, autour)):
                exces = points[:, 2] - sous[maille(e, points[:, 0], points[:, 1])]
                hors.append(int(np.isnan(exces).sum()))
                if (n := int((exces > PRECISION).sum())):
                    k = int(np.where(np.isnan(exces), -np.inf, exces).argmax())   # hors du monde : NaN
                    anomalies.append(f"{nom} : {n} {quoi} plus profonds que le fond, jusqu'à {exces[k]:.2f} m en "
                                     f"x = {points[k, 0]:.1f}, y = {points[k, 1]:.1f}")
            au_pied = int((isobathes[:, 2] - profondeur[maille(e, isobathes[:, 0], isobathes[:, 1])] > PRECISION).sum())
            mesures.append(f"{nom} : {int(np.isfinite(carte).sum())} mailles de {len(zones)} zones" + (
                f" ({int(np.sum(pres))} à moins de {limite * 1000:.1f} mm d'une limite, non jugées)" if limite else "")
                + f", {len(sondes)} "
                           f"sondes, {len(isobathes)} points d'isobathe dont {au_pied} jugés sur une maille voisine"
                + (f" ; hors des contours des autres maîtres fins ; {dehors} mailles, {hors[0]} sondes et {hors[1]} "
                   "points d'isobathe hors du monde, non jugés"
                   if monde else ""))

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
        livre = {i: b for i, b in objets_livres("balisage.json").items() if flottante(b["classe"])}   # bouées, LITFLT, LITVES
        # Estran de la cellule : DEPARE dont DRVAL1 < 0 (la zone découvre au-dessus du ZH, sous le trait de côte de la PM95).
        # Seul un flottant contenu dans l'un d'eux est toléré ; classe à part, listée, jamais un passage silencieux.
        depare = [o for o in cellule().get("DEPARE", ()) if o["geom"] is not None] if cellules else []
        estran = shapely.union_all([o["geom"] for o in depare if o["DRVAL1"] is not None and o["DRVAL1"] < 0] or [shapely.Polygon()])
        anomalies, toleres, mini = [], [], math.inf
        for i, b in livre.items():
            # ESTIME (choix de recette) : « en eau » = fond sous le ZH, la bouée flotte à toute hauteur de marée.
            eau = float(profondeur[maille(e, b["x"], b["y"])])
            mini = min(mini, eau)
            point = shapely.Point(b["x"], b["y"])
            if shapely.distance(point, terre) == 0:
                anomalies.append(f"{i} : sur la terre ou dans un ouvrage")
            elif not eau > 0:
                # Fond rapporté au NM comme fond() : cote = ZH du lieu − profondeur sous le ZH ; PM95 du lieu : la fiche si le
                # maître a des [niveaux], sinon la surface maree/PM95.f32 (maree.evaluation.surface, comme base_fonds.py).
                lieu_zh = zh if "niveaux" in fiche else float(surface("ZH", b["x"], b["y"]))
                lieu_pm95 = pm95 if "niveaux" in fiche else float(surface("PM95", b["x"], b["y"]))
                cote = lieu_zh - eau
                if estran.covers(point) and cote < lieu_pm95:
                    toleres.append(f"{i} (fond {cote:.2f} m au NM, {-eau:.2f} m au-dessus du ZH, PM95 {lieu_pm95:.2f} m)")
                elif estran.covers(point):
                    anomalies.append(f"{i} : fond à {cote:.2f} m au NM, au-dessus de la PM95 du lieu ({lieu_pm95:.2f} m), "
                                     f"dans un estran de la cellule ; x = {b['x']:.1f}, y = {b['y']:.1f}")
                else:
                    drval = [o["DRVAL1"] for o in depare if o["geom"].covers(point)]
                    anomalies.append(f"{i} : fond à {-eau:.2f} m au-dessus du ZH, pas en eau, hors d'un estran de la cellule "
                                     f"(DEPARE DRVAL1 : {', '.join(f'{d:g}' for d in drval) if drval else 'aucune DEPARE'} à cet endroit ; "
                                     f"x = {b['x']:.1f}, y = {b['y']:.1f})")
        mesure = f"{len(livre)} bouées de balisage.json ; fond le moins profond à {mini:.2f} m sous le ZH"
        if toleres:
            mesure += (f" ; {len(toleres)} tolérés sur un estran de la cellule (DEPARE, DRVAL1 < 0, fond sous la PM95 ; classe à part, sans échec) : "
                       + ", ".join(toleres))
        return mesure, anomalies

    def marques_fixes():
        portes = [o for o in objets if o["id_support"] in par_id]
        ecarts = {o["id_monde"]: float(shapely.distance(o["geom"], par_id[o["id_support"]]["geom"])) for o in portes}
        return (f"{len(portes)} objets portés ; distance maximale au support {max(ecarts.values(), default=0):.2f} m",
                [f"{i} : à {d:.1f} m de son support" for i, d in ecarts.items() if not d < ACCROCHAGE])

    def cotes():
        dessus = {i: float(s[:, 2].max()) for i, s in sommets("ouvrages.glb").items()}
        banque, balisage = json_livre("banque/catalogue.json")["modeles"], objets_livres("balisage.json")
        anomalies, nombre, sous, admis = [], Counter(), [], []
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
                        if i in FOYERS_ADMIS and b["feu"]["cote_foyer"] - sommet <= FOYERS_ADMIS[i][0]:
                            admis.append(f"{i} {b['feu']['cote_foyer'] - sommet:+.2f} m au-dessus de {p['id_monde']} "
                                         f"(max {FOYERS_ADMIS[i][0] * 100:.0f} cm ; {FOYERS_ADMIS[i][1]})")
                            continue
                        anomalies.append(f"{i} : foyer à {b['feu']['cote_foyer']} m, au-dessus de {p['id_monde']} "
                                         f"({sommet:.2f} m)")
            if p["reference_cote"] == "sol":   # sol du monde au point : entre les cotes des neuf mailles autour
                l, c = int((y - y0) // pas), int((x - x0) // pas)
                autour = mnt[max(l - 1, 0):l + 2, max(c - 1, 0):c + 2]
                if monde is not None and not contour.contains(shapely.Point(x, y)):   # hors du contour : le monde
                    autour = sol_monde_autour(godot, x, y)
                comparer_cote("pieds au sol", f"{p['id_monde']} : pied", p["cote"],
                              float(np.clip(p["cote"], np.nanmin(autour), np.nanmax(autour))))
            else:   # origine que la fiche du modèle met ailleurs qu'au sol, ramenée au niveau moyen (§ 7.8.4)
                comparer_cote("pieds à la cote de leur fiche", f"{p['id_monde']} : pied", p["cote"], modeles.get(
                    p["modele"], {}).get("charte", {}).get("origine_ign69_m", math.nan) - fiche["niveaux"]["nm_ign69"])
        for i, b in objets_livres("obstacles.json").items():   # sonde sous le ZH → cote (§ 7.3.4)
            if par_id.get(i, {}).get("VALSOU") is not None:
                comparer_cote("obstacles", f"{i} : cote dans obstacles.json", b["cote"], zh - par_id[i]["VALSOU"])
        # À plat dans la grille physique : une plate-forme à sa cote, un fond dragué à sa profondeur (§ 7.6.4) ; une
        # cale (CATSLC 12 ou 13, § 7.6.3) est en pente.
        e, profondeur = fond()
        creux = []   # fonds dragués jugés d'un seul côté : information, non arrêtante
        bord = []    # nœuds abaissés par devant_quais à moins de BORD_QUAI du bord d'une emprise cotée : admis, listés
        for o in objets:
            attendue = (zh - o["DRVAL1"] if o["classe"] == "DRGARE" and o["DRVAL1"] is not None else o["x3d_hauteur"]
                        if o["couche"] in ("LNDARE_A", "SLCONS_A") and o.get("CATSLC") not in (12, 13) else None)
            masque = (graver(e, [(o["geom"], 1)], dtype="uint8") == 1) & quinze() if attendue is not None else None
            ici = profondeur[masque] if attendue is not None else np.empty(0)
            nombre["mailles de plates-formes et de fonds dragués"] += ici.size
            if ici.size and o["classe"] != "DRGARE":
                r, c = np.nonzero(masque)
                cote, pris = juger_emprise(zh - ici, abaisse()[masque], e["origine"]["x"] + e["pas_m"] * (c + 0.5),
                                           e["origine"]["y"] + e["pas_m"] * (r + 0.5), o["geom"], attendue)
                ici = zh - cote
                bord += [f"{o['id_monde']} à {d:.2f} m du bord, écart {ec:.2f} m" for d, ec in pris]
            un_cote = o["classe"] == "DRGARE" and bool(fiche.get("fonds", {}).get("sondes_dans_dragues"))
            if ici.size:
                echec, plus_profondes, creux_max = ecart_dragage(zh - ici, attendue, un_cote)
                if un_cote:
                    creux.append(f"{o['id_monde']} {plus_profondes} mailles plus profondes, jusqu'à {creux_max:.2f} m")
                if not echec <= TOL:
                    anomalies.append(f"{o['id_monde']} : grille physique à {echec:.2f} m de sa cote ({attendue:.2f} m) "
                                     f"sur son emprise" + (", côté moins profond" if un_cote else ""))
        # Deux dires du même sommet d'une marque fixe : HEIGHT, et VERLEN sur le dessus de son support. Listé, non
        # refusé : la référence de la hauteur des balises de la source est une question ouverte (§ 7.6.5).
        cimes = [f"{i} {o['HEIGHT'] + pm95 - dessus[o['id_support']] - o['VERLEN']:+.1f} m" for i, o in balises.items()
                 if o.get("HEIGHT") is not None and o.get("VERLEN") is not None and o["id_support"] in dessus]
        return (", ".join(f"{n} {quoi}" for quoi, n in nombre.items()) + f" ; tolérance {TOL * 100:.0f} cm ; HEIGHT "
                f"d'une marque fixe face au dessus de son support + VERLEN, listé : {', '.join(cimes) or 'aucune'} ; "
                f"feu sous le plus haut de son support (nœud « feu » au plus haut), admis : {', '.join(sous) or 'aucun'} ; "
                f"foyer au-dessus du sommet de son modèle, admis : {', '.join(admis) or 'aucun'} ; fonds dragués d'un seul "
                f"côté (sondes_dans_dragues), information : {', '.join(creux) or 'aucun'} ; nœud abaissé devant une face de quai "
                f"à moins de {BORD_QUAI:g} m du bord d'une emprise cotée, admis : {', '.join(bord) or 'aucun'}"), anomalies

    def journal():
        marques = [o for o in objets if o["ecart"]]
        return f"{len(marques)} écarts marqués sur {len(objets)} objets", (
            [f"{o['id_monde']} : écart sans motif" for o in marques if not o["ecart_motif"]]
            + [f"{o['id_monde']} : motif sans écart" for o in objets if o["ecart_motif"] and not o["ecart"]])

    def fonds_monde():
        """Monde : au niveau 15, chaque maille dont le centre est dans le contour du maître est égale au MNT maître au
        bit près (§ 7.5.1, § 7.10.1) ; une maille du contour sans tuile de 15 écrite est comptée : le 13 y répond, comme
        le veut la fiche du monde (§ 7.5.2, règle 5). Fenêtre de la base : une maille dans le contour d'un maître fin est
        jugée par le contrôle de ce maître (son MNT y fait foi) ; une maille différente en mer de la base est renvoyée
        au contrôle « Fonds du monde », qui recalcule la toile (§ 7.12.1, à 1 mm) ; toute autre est égale au MNT au bit
        près. Raccourci : l'appartenance à la toile n'est pas lue ici (calculée dans grilles.py et fonds_du_monde),
        seule sa condition « en mer de la base »."""
        xs, ys = np.meshgrid(x0 + pas * (np.arange(mnt.shape[1]) + 0.5), y0 + pas * (np.arange(mnt.shape[0]) + 0.5))
        dedans = shapely.contains_xy(contour, xs, ys)
        livre = valeurs_niveau(godot, 15, xs, ys)
        present = dedans & ~np.isnan(livre)
        fin, mer = np.zeros_like(present), np.zeros_like(present)
        if monde.get("base") and present.any():
            fin[present] = shapely.contains_xy(monde["autres"], xs[present], ys[present])
            mer[present] = mnt[present] < surface("PM95", xs[present], ys[present])   # comme mer_b de fonds_du_monde
        au_bit, renvoyees, fausses = classer_fonds_15(livre, mnt, present, fin, mer)
        anomalies = []
        if (n := int(fausses.sum())):
            anomalies.append(f"niveau 15 : {n} mailles du contour différentes du MNT maître, jusqu'à "
                             f"{np.abs(livre - mnt)[fausses].max():.3f} m")
        voies = (f" : {int(fin.sum())} dans le contour d'un maître fin, jugées par le contrôle de ce maître ; "
                 f"{int(renvoyees.sum())} différentes du MNT en mer de la base (toile), renvoyées au contrôle « Fonds "
                 f"du monde » ; {int(au_bit.sum())} hors de ces contours" if monde.get("base") else "")
        return (f"{int(dedans.sum())} mailles de {pas:g} m dans le contour : {int(present.sum())} au niveau 15{voies}, "
                f"égales au MNT maître au bit près (écart toléré nul), {int(fausses.sum())} non ; "
                f"{int((dedans & ~present).sum())} sans tuile de 15 écrite, où le 13 répond (fiche du monde)"), anomalies

    def bati_monde():
        """Monde : monde.py tient le registre du bâti en mémoire, sans l'écrire ; le bâti se lit ici par ses faces de
        toit (tournées vers le haut), rattachées au bâtiment qui contient leur centre. Construit : ses faces couvrent au
        moins la moitié de son emprise (ESTIME : son toit la couvre, au 0,5 m de la simplification près, § 7.8.4 ; le
        toit d'un voisin mitoyen n'y déborde que d'une bande), et au plus TOIT_DOUBLE fois (construit une fois).
        Faîtage : le plus haut de ses faces à sa cote ; une face plus haute doit être celle d'un voisin mitoyen (centre
        à moins de 0,5 m de lui, et pas plus haute que lui). Fichiers, placements et sommets : contrôle du monde."""
        batiments = [o for o in objets if o["couche"] in BATI]
        milieux, hauts, aires = toits(godot)
        formes = np.array([o["geom"] for o in batiments], dtype=object)
        voulu = np.array([o["HEIGHT"] for o in batiments], float) + pm95   # HEIGHT : sur la PM du coef. 95 (§ 7.3.4)
        k_bat, k_toit = shapely.STRtree(shapely.points(milieux)).query(formes, predicate="contains")
        couvert, faites = np.zeros(len(batiments)), np.full(len(batiments), -np.inf)
        np.add.at(couvert, k_bat, aires[k_toit])
        propre = hauts[k_toit] <= voulu[k_bat] + TOL
        np.maximum.at(faites, k_bat[propre], hauts[k_toit][propre])
        sommets_tous = np.full(len(batiments), -np.inf)   # plus haut de toutes les faces, pour un bâtiment posé
        np.maximum.at(sommets_tous, k_bat, hauts[k_toit])
        voisins, hauteurs = monde["batiments"]   # bâtiments de tous les maîtres : arbre et faîtage au maître
        trop_hautes = Counter()
        for k, t in zip(k_bat[~propre].tolist(), k_toit[~propre].tolist()):
            if not de_voisin(voisins, hauteurs, pm95, milieux[t], hauts[t]):
                trop_hautes[k] += 1
        emprises, ecrites = list(emprises_remarquables(godot).values()), union_tuiles(godot, 15, 13)
        anomalies, motifs, sur_carte, pire, construits = [], Counter(), Counter(), 0.0, 0
        abaisses, faits = abaisses_du_monde(godot), set()   # inscriptions `abaisse` des .glb, et leurs bâtiments construits
        poses_sol, posees = inscrits_du_monde(godot, "pose_sol"), 0   # inscriptions `pose_sol` (contrat de bati.py)
        cuves, nb_cuves = inscrits_du_monde(godot, "cuves"), Counter()   # inscriptions `cuves`, comptées par forme
        centres_tous, hauts_tous = faces_toutes(godot)
        arbre_tous = shapely.STRtree(shapely.points(centres_tous))

        def sols_des_murs(forme):
            """Sol 3D affiché le long des murs construits (seule entrée de erreurs_pose) : emprise simplifiée comme
            bati.py, un point par mètre ; au niveau le plus fin présent, bilinéaire entre les centres de ses mailles,
            qui sont les nœuds de terrain.glb (dalles comprises au 15) ; la valeur de la maille où un voisin manque.
            La maille seule s'écartait du terrain affiché de −1,0 à +1,9 m sur les pentes du 13 (19/11/2026)."""
            bord = shapely.get_coordinates(shapely.segmentize(
                shapely.simplify(forme, TOLERANCE_BATI, preserve_topology=True).exterior, 1.0))
            if monde is not None:
                valeurs, niveaux = altitude_monde(godot, bord[:, 0], bord[:, 1])
                valeurs = valeurs.astype(float)
                for z in set(niveaux.tolist()) - {0}:
                    k, p = niveaux == z, PAS_LECTURE[z]
                    u, v = bord[k, 0] / p - 0.5, bord[k, 1] / p - 0.5
                    c, l = np.floor(u), np.floor(v)
                    fx, fy = u - c, v - l
                    a, b, d, e = (valeurs_niveau(godot, z, (c + i + 0.5) * p, (l + j + 0.5) * p).astype(float)
                                  for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)))
                    bil = (1 - fx) * (1 - fy) * a + fx * (1 - fy) * b + (1 - fx) * fy * d + fx * fy * e
                    valeurs[k] = np.where(np.isnan(bil), valeurs[k], bil)
                # dessus d'une dalle du maître qui couvre le point (quai, terre-plein à cote ; cales exclues), affiché
                # par ouvrages.glb : la grille du 15 ne le porte qu'aux centres de ses mailles
                from outils.monde_s57.squelette import PENTES
                for o in objets:
                    if (o["couche"] in ("LNDARE_A", "SLCONS_A") and o.get("x3d_hauteur") is not None
                            and o.get("CATSLC") not in PENTES and o["geom"].intersects(forme)):
                        sur = shapely.intersects_xy(o["geom"], bord[:, 0], bord[:, 1])
                        valeurs[sur] = np.maximum(valeurs[sur], o["x3d_hauteur"])
            else:
                valeurs = mnt[np.clip(((bord[:, 1] - y0) // pas).astype(int), 0, mnt.shape[0] - 1),
                              np.clip(((bord[:, 0] - x0) // pas).astype(int), 0, mnt.shape[1] - 1)]
            valeurs = np.asarray(valeurs, float)
            return valeurs[np.isfinite(valeurs)]
        for k, o in enumerate(batiments):
            i, forme = o["id_monde"], o["geom"]
            if i in ecartes:   # le même bâtiment d'un autre maître est construit à sa place (§ 7.8.1, étape 8)
                motif = "doublons écartés"
            elif i in cuves:   # cuve inscrite : sommet = faîtage du maître = plus haut point construit (murs compris)
                faits.add(i)
                propres = arbre_tous.query(forme, predicate="dwithin", distance=0.5)   # murs sur le bord de l'emprise
                if not (couvert[k] >= forme.area / 2 and propres.size):
                    anomalies.append(f"{i} : inscrite à `cuves`, et non construite")
                else:
                    nb_cuves[cuves[i].get("forme")] += 1
                    sommet = cuves[i].get("sommet", math.nan)
                    haut = (k_bat == k) & (hauts[k_toit] >= sommet - TOL)   # faces vers le haut au niveau du sommet
                    anomalies += [f"{i} : {e}" for e in erreurs_cuve(
                        cuves[i], float(voulu[k]), plus_haut_construit(hauts_tous[propres], centres_tous[propres],
                                                                       float(voulu[k]), voisins, hauteurs, pm95),
                        float(aires[k_toit][haut].sum()),
                        forme.area)]
                continue
            elif i in poses_sol:   # faîtage sous le sol 3D, posé sur le sol 3D : contrôles de erreurs_pose
                faits.add(i)
                if not (couvert[k] >= forme.area / 2 and np.isfinite(sommets_tous[k])):
                    anomalies.append(f"{i} : inscrit à `pose_sol`, et non construit")
                else:
                    posees += 1
                    sols = sols_des_murs(forme)
                    anomalies += [f"{i} : {e}" for e in erreurs_pose(
                        poses_sol[i], o["HEIGHT"] + pm95, float(sommets_tous[k]), sols if sols.size else np.zeros(1))]
                continue
            # sinon, toutes les faces sont d'un voisin (un bâtiment de moins de SEUIL_BATI sous le toit d'un voisin aussi)
            elif couvert[k] >= forme.area / 2 and np.isfinite(faites[k]) and forme.area >= SEUIL_BATI:
                construits += 1
                faits.add(i)
                ecart, erreur = ecart_faite(faites[k], voulu[k], abaisses.get(i))
                pire = max(pire, ecart)
                if erreur or trop_hautes[k]:
                    anomalies.append(f"{i} : {erreur or 'faîtage à sa cote'} ; {trop_hautes[k]} faces plus hautes, "
                                     "d'aucun voisin")
                if any(g.intersects(forme) and forme.intersection(g).area > forme.area / 2 for g in emprises):
                    anomalies.append(f"{i} : construit sous un modèle posé (plus de la moitié de son emprise), à "
                                     "écarter du bâti collé (§ 7.8.4)")
                if couvert[k] > TOIT_DOUBLE * forme.area:
                    anomalies.append(f"{i} : toits sur {couvert[k] / forme.area:.1f} fois son emprise, construit "
                                     "plusieurs fois")
                continue
            else:   # non construit : il faut un motif du § 7.8.4
                (l0, c0), (l1, c1) = (np.clip(((np.array(q) - (y0, x0)) // pas).astype(int) + d, 0, None)
                                      for q, d in ((forme.bounds[1::-1], -1), (forme.bounds[:1:-1], 2)))
                sol = float(mnt[l0:l1, c0:c1].max(initial=-math.inf))
                if monde is not None and not contour.contains(forme.centroid):   # hors du contour : le terrain du monde,
                    # comme la 3D (outils/monde_3d/monde.sol_maitre)
                    bord = shapely.get_coordinates(shapely.segmentize(forme.exterior, 1.0))
                    sol = float(np.nanmax(altitude_monde(godot, bord[:, 0], bord[:, 1])[0], initial=-math.inf))
                faite = o["HEIGHT"] + pm95
                if forme.area < SEUIL_BATI:
                    motif = f"de moins de {SEUIL_BATI:g} m²"
                elif any(g.intersects(forme) and forme.intersection(g).area > forme.area / 2 for g in emprises):
                    motif = "portés par le modèle d'un remarquable"
                elif not ecrites.contains(forme.centroid):
                    motif = "hors des tuiles écrites"
                else:
                    motif = "au faîtage sous le terrain (écart)" if faite <= sol else "sans motif (écart)"
                    anomalies.append(f"{i} : non construit, faîtage du maître à {faite:.2f} m, " + (
                        f"sous le terrain du MNT maître ({sol:.2f} m)" if faite <= sol else "sans motif"))
            motifs[motif] += 1
            sur_carte[motif] += forme.covered_by(contour)
        anomalies += [f"{i} : inscrit à `abaisse` d'un .glb, et non construit" for i in sorted(
            (set(abaisses) & {o["id_monde"] for o in batiments}) - faits)]   # les autres, d'un autre maître
        return (f"{posees} bâtiments posés sur le sol 3D (`pose_sol`) ; cuves inscrites : "
                f"{nb_cuves['flottant']} flottantes, {nb_cuves['fixe']} fixes ;{construits} bâtiments et réservoirs construits sur {len(batiments)}, faîtage à sa cote, ou abaissé "
                f"comme l'inscrit `abaisse` ({len(abaisses)} bâtiments) (écart maximal {pire * 1000:.2f} mm ; {int((~propre).sum()) - sum(trop_hautes.values())} faces plus hautes, "
                "d'un voisin mitoyen), "
                "toits une fois sur leur emprise ; non construits : " + ", ".join(
                    f"{n} {motif}, dont {sur_carte[motif]} sur la carte" for motif, n in sorted(motifs.items()))
                ), anomalies

    etape = "le maître (outil de son étape, fiche de zone)"
    resultats = []
    liste = (
            ("Maître : géométries, identifiants, supports, objets hors du patch", maitre, etape,
             "selon l'objet : un identifiant ou un support faux casse la concordance de toute la chaîne"),
            ("Monde livré : monde.json, index, fichiers, manifeste", monde_livre,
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
            ("Journal des écarts : drapeau et motif", journal, etape, "nulle : traçabilité"))
    if monde:   # le monde livré se recette une fois pour tous (controler_monde) ; fonds et bâti s'y lisent autrement
        seuls = INCOMPLETS.get(zone, (None,))[0]
        liste = [(RENOMMES.get(nom, nom), {"fonds": fonds_monde, "bati": bati_monde}.get(c.__name__, c),
                  correction.replace("generer.py", "monde.py") + (
                      " ; fond du monde : le contrat des grilles (§ 7.12.1 : raccord des niveaux 15 et 13 hors des "
                      "contours, question 27), à décider par ETDEL, puis outils/monde_3d/grilles.py"
                      if c is carte_fond else ""), gravite) for nom, c, correction, gravite in liste
                 if c is not monde_livre and (seuls is None or c.__name__ in seuls)]
    for nom, controle, correction, gravite in liste:
        try:
            mesure, anomalies = controle()
        except Exception as erreur:   # un fichier illisible ou hors format est un échec du contrôle, pas de la recette
            mesure, anomalies = "contrôle interrompu", [f"{type(erreur).__name__} : {erreur}"]
        resultats.append((nom, "NON CONTROLE" if anomalies is None else "ECHEC" if anomalies else "OK", mesure,
                          anomalies or [], correction, gravite))
    return resultats


# ---- monde en pyramide (§ 7.5, § 7.10.1 « Monde en pyramide », § 7.12.1) ----

def noeuds16(i, j) -> np.ndarray:
    """(x, y) Lambert Manche des nœuds (i, j) du carroyage du niveau 16 (i vers l'Est, j vers le Sud ; § 7.5.1), par
    PROJ, sans le module géo des outils contrôlés."""
    n = 2 ** Z_FIN
    lon = np.asarray(i, float) / n * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * np.asarray(j, float) / n))))
    return np.column_stack(PROJ(lon, lat))


@functools.cache
def contour_tuile(z: int, x: int, y: int) -> tuple:
    """(polygone, coins) d'une tuile z/x/y en Lambert Manche : côtés (méridiens et parallèles, courbes en Lambert)
    densifiés à chaque ligne du niveau 16 (§ 7.5.1) ; coins sud-ouest, sud-est, nord-est, nord-ouest."""
    p = 1 << (Z_FIN - z)
    i0, i1, j0, j1 = x * p, (x + 1) * p, y * p, (y + 1) * p   # j1 : côté sud
    k = np.arange(p)
    anneau = noeuds16(np.concatenate([i0 + k, np.full(p, i1), i1 - k, np.full(p, i0)]),
                      np.concatenate([np.full(p, j1), j1 - k, np.full(p, j0), j0 + k]))
    poly = shapely.Polygon(anneau)
    shapely.prepare(poly)
    return poly, anneau[[0, p, 2 * p, 3 * p]]


@functools.cache
def index_monde(racine: Path) -> dict:
    return json.loads((racine / "tuiles" / "index.json").read_text(encoding="utf-8"))


def tuiles_du_monde(racine: Path, *niveaux: int) -> list[dict]:
    return [t for t in index_monde(racine)["tuiles"] if not niveaux or t["z"] in niveaux]


def chemin_tuile(racine: Path, t: dict, fichier: str = "") -> Path:
    return racine / "tuiles" / str(t["z"]) / str(t["x"]) / str(t["y"]) / fichier


@functools.cache
def mosaiques(racine: Path) -> tuple[dict, dict]:
    """({z: (i0, j0, valeurs)} : les grilles des tuiles d'un niveau posées sur son réseau commun (§ 7.5.1), maille
    (i, j) en valeurs[j − j0, i − i0], NaN hors des mailles livrées ; {z: mailles à qui deux tuiles donnent une valeur})."""
    sortie, recouvrements = {}, {}
    for z, pas in PAS_LECTURE.items():
        lues = [lire_grille(chemin_tuile(racine, t, "fonds_25.json")) for t in tuiles_du_monde(racine, 9)
                if "fonds_25.json" in t["fichiers"]] if z == FONDS_25 \
            else [lire_grille(chemin_tuile(racine, t, "altitude.json")) for t in tuiles_du_monde(racine, z)]
        if not lues:
            continue
        cadres = [(round(e["origine"]["x"] / pas), round(e["origine"]["y"] / pas), e["colonnes"], e["lignes"])
                  for e, _ in lues]
        i0, j0 = min(c[0] for c in cadres), min(c[1] for c in cadres)
        valeurs = np.full((max(c[1] + c[3] for c in cadres) - j0, max(c[0] + c[2] for c in cadres) - i0), np.nan,
                          np.float32)
        nombre = np.zeros(valeurs.shape, np.int8)
        for (_, g), (i, j, colonnes, lignes) in zip(lues, cadres):
            fenetre = (slice(j - j0, j - j0 + lignes), slice(i - i0, i - i0 + colonnes))
            donne = ~np.isnan(g)
            valeurs[fenetre][donne] = g[donne]
            nombre[fenetre][donne] += 1
        sortie[z], recouvrements[z] = (i0, j0, valeurs), int((nombre > 1).sum())
    return sortie, recouvrements


def valeurs_niveau(racine: Path, z: int, x, y) -> np.ndarray:
    """Valeur de la maille du niveau z qui contient chaque point (x, y) ; NaN hors des mailles livrées."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sortie = np.full(x.shape, np.nan, np.float32)
    if z in mosaiques(racine)[0]:
        i0, j0, valeurs = mosaiques(racine)[0][z]
        c, l = np.floor(x / PAS_LECTURE[z]).astype(int) - i0, np.floor(y / PAS_LECTURE[z]).astype(int) - j0
        dans = (c >= 0) & (c < valeurs.shape[1]) & (l >= 0) & (l < valeurs.shape[0])
        sortie[dans] = valeurs[l[dans], c[dans]]
    return sortie


def sol_monde_autour(racine: Path, x: float, y: float) -> np.ndarray:
    """Cotes du monde aux centres des neuf mailles autour du point, au niveau le plus fin présent (NaN hors du monde) :
    le terrain que la 3D tend entre eux (outils/monde_3d/monde.sol_monde, bilinéaire) y est compris."""
    pas = PAS_LECTURE.get(int(altitude_monde(racine, [x], [y])[1][0]), 5.0)   # hors du monde : niveau 0
    X, Y = np.meshgrid(x + np.array([-pas, 0.0, pas]), y + np.array([-pas, 0.0, pas]))
    return altitude_monde(racine, X.ravel(), Y.ravel())[0]


def hors_du_monde(racine: Path, x, y) -> np.ndarray:
    """Points hors de l'union des tuiles de 9 écrites : hors du monde (§ 7.12.1), même là où une maille dont le centre est
    dans une tuile déborde du bord (jusqu'à 100 m au niveau 9), que altitude_monde lit encore."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    monde = union_tuiles(racine, 9)
    if not x.size or monde.contains(shapely.box(x.min(), y.min(), x.max(), y.max())):   # cadre tout dans le monde
        return np.zeros(x.shape, bool)
    return ~shapely.intersects_xy(monde, x, y)


def altitude_monde(racine: Path, x, y) -> tuple[np.ndarray, np.ndarray]:
    """Cote du monde en chaque point et niveau qui la donne (FONDS_25 pour fonds_25.*) : le plus fin présent l'emporte,
    15, 13, fonds_25, 11 puis 9, comme le lit le moteur (§ 7.5.2, § 7.12.1), lu dans la maille qui contient le point
    comme sur la grille physique d'avant (choix de recette) ; NaN et 0 hors du monde."""
    cote, niveau = np.full(np.shape(x), np.nan, np.float32), np.zeros(np.shape(x), np.int8)
    for z in PAS_LECTURE:
        v = valeurs_niveau(racine, z, x, y)
        prend = np.isnan(cote) & ~np.isnan(v)
        cote[prend], niveau[prend] = v[prend], z
    return cote, niveau


@functools.cache
def pose(chemin: Path, triangles: bool = False, matiere: str | None = None, noeud: str = "corps") -> np.ndarray:
    """Corps (ou autre nœud) d'un modèle livré, en (Est, Nord à cap nul, haut) depuis son origine (§ 7.3.3)."""
    corps = lire_glb(chemin.read_bytes(), triangles, matiere).get(noeud, np.empty((0, 3, 3)))
    return corps[..., [0, 2, 1]].astype(float) * (1, -1, 1)


@functools.cache
def toits(racine: Path) -> tuple:
    """Faces de toit du bâti collé du monde : centre (n, 2), plus haut sommet (n) et aire vue de dessus (n) de chaque
    triangle tourné vers le haut (faces avant en sens trigonométrique, glTF 2.0 ; aire de plus de 1 cm², comme pour
    l'emprise d'un remarquable). Le fichier est posé au coin de sa tuile, cap et cote nuls (contrôle du monde)."""
    centres, hauts, aires = [np.empty((0, 2))], [np.empty(0)], [np.empty(0)]
    for p in index_monde(racine)["placements"].values():
        if p["modele"] == "bati" and (racine / p["fichier"]).is_file():
            s = pose(racine / p["fichier"], True) + (p["x"], p["y"], 0.0)
            u, v = s[:, 1, :2] - s[:, 0, :2], s[:, 2, :2] - s[:, 0, :2]
            aire = (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
            haut = aire > 1e-4
            centres.append(s[haut, :, :2].mean(axis=1))
            hauts.append(s[haut, :, 2].max(axis=1))
            aires.append(aire[haut])
    return np.concatenate(centres), np.concatenate(hauts), np.concatenate(aires)


@functools.cache
def faces_toutes(racine: Path) -> tuple:
    """Toutes les faces du bâti collé du monde, murs compris : centre (n, 2) et plus haut sommet (n) de chaque triangle."""
    centres, hauts = [np.empty((0, 2))], [np.empty(0)]
    for p in index_monde(racine)["placements"].values():
        if p["modele"] == "bati" and (racine / p["fichier"]).is_file():
            s = pose(racine / p["fichier"], True) + (p["x"], p["y"], 0.0)
            centres.append(s[:, :, :2].mean(axis=1))
            hauts.append(s[:, :, 2].max(axis=1))
    return np.concatenate(centres), np.concatenate(hauts)


@functools.cache
def inscrits_du_monde(racine: Path, cle: str) -> dict:
    """{id_monde: inscription} : `extras.<cle>` du nœud « corps » de chaque .glb de bâti du monde (bati.py)."""
    inscrits = {}
    for p in index_monde(racine)["placements"].values():
        if p["modele"] == "bati" and (racine / p["fichier"]).is_file():
            inscrits.update(noeud_corps((racine / p["fichier"]).read_bytes())[1].get("extras", {}).get(cle, {}))
    return inscrits


def abaisses_du_monde(racine: Path) -> dict:
    """{id_monde: {"m", "motif"}} : `extras.abaisse` des .glb de bâti du monde."""
    return inscrits_du_monde(racine, "abaisse")


@functools.cache
def emprises_remarquables(racine: Path) -> dict:
    """Emprise au sol de chaque modèle posé (objet d'un maître, ajout de fiche, décor lointain, hors bâti collé, sol
    du décor et mobilier des quais) : ses triangles vus de dessus, réunis (§ 7.8.4) ; un bâtiment qu'elle couvre à plus
    de moitié n'est pas construit (seuil : la moitié, comme l'emprise du toit qui le dit construit)."""
    sortie = {}
    for i, p in index_monde(racine)["placements"].items():
        if p["modele"] not in ("bati", "decor") and not i.startswith("mobilier_") and (racine / p["fichier"]).is_file():
            faces = shapely.polygons(pose(racine / p["fichier"], True)[..., :2])
            sortie[i] = shapely.transform(shapely.union_all(faces[shapely.area(faces) > 1e-4]),
                                          lambda q: tourner(q, p["x"], p["y"], p["rotation_deg"]))
    return sortie


@functools.cache
def union_tuiles(racine: Path, *niveaux: int):
    """Union des contours des tuiles écrites de ces niveaux."""
    forme = shapely.union_all([contour_tuile(t["z"], t["x"], t["y"])[0] for t in tuiles_du_monde(racine, *niveaux)])
    shapely.prepare(forme)
    return forme


def objets_maitre(nom: str) -> list[dict]:
    """Objets d'un maître, comme les lit controler."""
    chemin = MAITRES / nom / "maitre.gpkg"
    return [dict(o, couche=c, classe=c[:6]) for c, _ in pyogrio.list_layers(chemin)
            if re.fullmatch(r"[A-Z_]{6}_[PLA]", c) for o in lire_couche(chemin, c)]


def doublons(objets: dict, contours: dict, rangs: dict, bases: frozenset | set = frozenset()) -> list[tuple[str, str, str]]:
    """[(gardé, écarté, « base », « contour » ou « rang »)] : rien ne se crée deux fois entre maîtres (§ 7.5.2 ; § 7.8.1, étape
    8). Doublon : même classe (couche du maître) et même clé de source, sinon même classe à moins de 5 cm (distance de
    Hausdorff) ; gardé l'objet d'un maître fin face à celui d'une fenêtre de la base `bases`, quel que soit le rang (règle
    de donnees_moteur.unir, tâche monde_balisage_base), puis celui du maître dont le contour le contient, sinon celui du
    plus ancien. Écrit ici à part de
    outils/monde_3d (monde.py, donnees_moteur.py), qui l'appliquent chacun à ce qu'ils construisent."""
    tous = [(m, o) for m in objets for o in objets[m] if o["geom"] is not None and not o["geom"].is_empty]
    formes = np.array([o["geom"] for _, o in tous], dtype=object)
    paires, cles = set(), {}
    for k, (_, o) in enumerate(tous):
        for cle in CLE_SOURCE.findall(o.get("SORIND") or ""):
            cles.setdefault((o["couche"], cle), []).append(k)
    paires |= {(a, b) for ks in cles.values() for a in ks for b in ks if a < b}
    for a, b in zip(*shapely.STRtree(formes).query(formes, predicate="dwithin", distance=TOL).tolist()):
        if a < b and tous[a][1]["couche"] == tous[b][1]["couche"] and tous[a][0] != tous[b][0] \
                and shapely.hausdorff_distance(formes[a], formes[b]) < TOL:
            paires.add((a, b))

    def cle(k):   # règle de donnees_moteur.unir : la plus grande clé l'emporte, à égalité le plus ancien
        return donnees_moteur.cle_de_garde(tous[k][0], bases, contours[tous[k][0]], formes[k])
    return [(tous[g][1]["id_monde"], tous[e][1]["id_monde"], donnees_moteur.motif_de_garde(cle(g), cle(e)))
            for a, b in sorted(p for p in paires if tous[p[0]][0] != tous[p[1]][0])
            for g, e in [sorted((a, b), key=lambda k: (cle(k), -rangs[tous[k][0]]), reverse=True)]]


def lire_json(chemin: Path) -> tuple[dict, list]:
    """Un fichier JSON et les clés qu'un même objet y porte deux fois (json.loads ne garde que la dernière)."""
    doubles = []

    def crochet(paires):
        doubles.extend(k for k, n in Counter(k for k, _ in paires).items() if n > 1)
        return dict(paires)
    return json.loads(chemin.read_text(encoding="utf-8"), object_pairs_hook=crochet), doubles


def monde_livre(racine: Path, fiche_monde: dict, rangs: dict, fiches: dict, bases: set):
    """monde.json, index (tuiles et placements), fichiers livrés, manifeste, paquet.json et mentions.md (§ 7.12.1)."""
    anomalies, nom = [], fiche_monde["monde"]
    m = json.loads((racine / "monde.json").read_text(encoding="utf-8"))
    index = index_monde(racine)
    tuiles = index["tuiles"]
    entetes = [json.loads(chemin_tuile(racine, t, "altitude.json").read_text(encoding="utf-8")) for t in tuiles
               if "altitude.json" in t["fichiers"]]
    boite = {"x_min": min(e["origine"]["x"] for e in entetes), "y_min": min(e["origine"]["y"] for e in entetes),
             "x_max": max(e["origine"]["x"] + e["colonnes"] * e["pas_m"] for e in entetes),
             "y_max": max(e["origine"]["y"] + e["lignes"] * e["pas_m"] for e in entetes)}
    anomalies += [f"monde.json : {cle} {livre} pour {voulu}" for cle, livre, voulu in (
        ("format", m.get("format"), 1), ("zone", m.get("zone"), nom),
        ("projection", m["projection"]["proj"], REGION["projection"]["proj"]),
        ("emprise (boîte des grilles)", m.get("emprise"), boite), ("tuiles", m.get("tuiles"), {"index": "tuiles/index.json"}),
        ("bati (nœuds et distances de vue, en tête de outils/monde_3d/bati.py)", m.get("bati"), {"noeuds": DISTANCES_BATI}))
        if livre != voulu]
    # niveaux de référence : ceux du maître le plus ancien des zones (décision du 23/11/2026)
    ancien = min((rangs[a], a) for zone in fiche_monde["zones"] for a in zone["maitres"])[1]
    anomalies += [f"monde.json : niveaux, {k} {m['niveaux'].get(k)} pour {v} à la fiche de {ancien}"
                  for k, v in fiches[ancien]["niveaux"].items() if m["niveaux"].get(k) != v]
    # Index au format 2 : chaque tuile une fois, triée par z, y, x ; dossier z/x/y, fichiers présents et eux seuls,
    # terrain.glb d'abord ; coins au millimètre ; source : les maîtres par rang, puis la base ; parent listé.
    if index.get("format") != 2 or set(index) != {"format", "tuiles", "placements"}:
        anomalies.append("index : format ou clés hors contrat (format 2 : tuiles, placements)")
    cles = [(t["z"], t["y"], t["x"]) for t in tuiles]
    if cles != sorted(set(cles)):
        anomalies.append("index : tuiles en double ou pas triées par z, y, x")
    noms = {(t["z"], t["x"], t["y"]) for t in tuiles}
    listees = {(n, x, y) for zone in fiche_monde["zones"] for n in PAS_NIVEAU for x, y in zone.get(f"tuiles_{n}", ())}
    ecart_coins = 0.0
    for t in tuiles:
        n, d = f"{t['z']}/{t['x']}/{t['y']}", chemin_tuile(racine, t)
        if set(t) != {"z", "x", "y", "coins", "fichiers", "source"}:
            anomalies.append(f"tuile {n} : champs hors contrat")
            continue
        if (t["z"], t["x"], t["y"]) not in listees:
            anomalies.append(f"tuile {n} : absente de la fiche du monde")
        if t["z"] != 9 and (t["z"] - 2, t["x"] >> 2, t["y"] >> 2) not in noms:
            anomalies.append(f"tuile {n} : sa tuile parente n'est pas écrite (§ 7.5.2, règle 2)")
        presents = sorted(f.name for f in d.iterdir() if f.is_file()) if d.is_dir() else []
        f = t["fichiers"]
        if (sorted(f) != presents or len(set(f)) != len(f) or not set(f) <= set(FICHIERS_TUILE)
                or not {"altitude.bin", "altitude.json"} <= set(f) or "terrain.glb" in f and f[0] != "terrain.glb"
                or any((g in f) != (t["z"] == 9) for g in ("fonds_25.bin", "fonds_25.json"))):
            anomalies.append(f"tuile {n} : fichiers {f}, dossier {presents} (terrain.glb d'abord, grille toujours, "
                             "fonds_25.* au 9 seulement et partout au 9)")
        ecart = float(np.abs(np.array(t["coins"], float) - contour_tuile(t["z"], t["x"], t["y"])[1]).max())
        ecart_coins = max(ecart_coins, ecart)
        if not ecart <= PRECISION + 1e-6:   # arrondis au millimètre des deux côtés
            anomalies.append(f"tuile {n} : coins à {ecart * 1000:.1f} mm de ceux que donne PROJ")
        ordre = sorted(t["source"], key=lambda s: (s in bases, rangs.get(s, math.inf)))
        if not t["source"] or not set(t["source"]) <= set(rangs) or t["source"] != ordre or len(set(ordre)) != len(ordre):
            anomalies.append(f"tuile {n} : source {t['source']} (maîtres de la fiche par rang, puis la base)")
    lointain = {"portique_" + d["nom"] for f in fiches.values() for d in f.get("decor_lointain", {}).get("poses", ())}
    for i, p in index["placements"].items():
        anneau = ("toujours" if i in lointain
                  else "moyen" if p.get("modele") == "bati" or i.startswith("portique_") or "-CRANES-" in i
                  else "proche" if p.get("modele") in ("mobilier", "decor") else "toujours")   # § 7.5.3
        if set(p) != CHAMPS_PLACEMENT or p["anneau"] != anneau:
            anomalies.append(f"{i} : placement hors contrat, ou anneau {p.get('anneau')} pour {anneau} (§ 7.5.3)")
    # Fichiers : tout fichier livré est appelé par un autre, et réciproquement ; manifeste exact (§ 7.12.1).
    catalogue = json.loads((racine / "banque" / "catalogue.json").read_text(encoding="utf-8"))["modeles"]
    paquet = json.loads((racine / "paquet.json").read_text(encoding="utf-8"))
    cellules = {f.stem: f for f in (racine / "ecdis" / "ENC_ROOT").glob("*.000")}
    appeles = {"monde.json", "manifeste.json", "paquet.json", "mentions.md", "tuiles/index.json", "balisage.json",
               "obstacles.json", "banque/catalogue.json", "ecdis/ENC_ROOT/CATALOG.031",
               *(f"tuiles/{t['z']}/{t['x']}/{t['y']}/{f}" for t in tuiles for f in t["fichiers"]),
               *(p["fichier"] for p in index["placements"].values()),
               *(f"banque/{e['chemin']}" for e in catalogue.values()),
               *(f"ecdis/ENC_ROOT/{c}.000" for c in paquet.get("cellules", {})),
               *(f"maree/{n}" for n in MAREE_LIVREE), "plans_eau.json"}   # marée du moteur (§ 7.12.1)
    presents = {f.relative_to(racine).as_posix(): f for f in racine.rglob("*") if f.is_file()}
    anomalies += [f"{f} : appelé, absent" for f in sorted(appeles - set(presents))]
    anomalies += [f"{f} : livré, appelé par aucun fichier du monde" for f in sorted(set(presents) - appeles)]
    modeles = {f: BANQUE / f.removeprefix("banque/") for f in presents if f.startswith("banque/") and f.endswith(".glb")}
    anomalies += [f"{f} : diffère du modèle de la banque, ou absent d'elle" for f, source in modeles.items()
                  if not source.is_file() or presents[f].read_bytes() != source.read_bytes()]
    employes = {e["modele"] for e in json.loads((racine / "balisage.json").read_text(encoding="utf-8"))["objets"].values()}
    anomalies += [f"{n} : modèle du catalogue employé par aucune marque, ou l'inverse"
                  for n in sorted(set(catalogue) ^ (employes - {None}))]
    manifeste = json.loads((racine / "manifeste.json").read_text(encoding="utf-8"))
    inscrits = manifeste["fichiers"]
    anomalies += [f"{f} : au manifeste ou livré, pas les deux"
                  for f in sorted(set(inscrits) ^ (set(presents) - {"manifeste.json", "paquet.json"}))]
    anomalies += [f"{f} : taille ou empreinte différente de celle du manifeste" for f, e in inscrits.items()
                  if f in presents and e != {"taille": len(octets := presents[f].read_bytes()),
                                             "sha256": hashlib.sha256(octets).hexdigest()}]
    version = hashlib.sha256(json.dumps(sorted([f, e["sha256"]] for f, e in inscrits.items() if f != "monde.json"),
                                        ensure_ascii=False, indent=1).encode("utf-8")).hexdigest()[:12]
    if (manifeste.get("format"), manifeste.get("zone"), list(inscrits)) != (1, nom, sorted(inscrits)) \
            or not m["version"] == manifeste["version"] == version == paquet.get("version"):
        anomalies.append(f"version {m['version']} de monde.json, {manifeste['version']} du manifeste, "
                         f"{paquet.get('version')} de paquet.json : pas toutes l'empreinte des fichiers ({version}), "
                         "ou manifeste hors format")
    # paquet.json (format 2) : cellules de ENC_ROOT, maître et édition relus dans la cellule, date la plus récente.
    lues = {c: lire_couche(f, "DSID")[0] for c, f in cellules.items()}
    proprietaire = {c: next((z for z, f in fiches.items() if c[3:] in (f.get("s57", {}).get("cellule"),
                                                                          f.get("s57", {}).get("cellule_u4"))), None)
                    for c in cellules}
    voulu = {"format": 2, "monde": nom, "version": version,
             "date": (d := max((l["DSID_ISDT"] for l in lues.values()), default="")) and f"{d[:4]}-{d[4:6]}-{d[6:]}",
             "cellules": {c: {"maitre": proprietaire[c], "edition": int(l["DSID_EDTN"])} for c, l in sorted(lues.items())}}
    anomalies += [f"paquet.json : {k} {paquet.get(k)} pour {v}" for k, v in voulu.items() if paquet.get(k) != v]
    if set(paquet) != {*voulu, "recette"} or paquet["recette"] is not None \
            and not str(paquet["recette"]).startswith("Recette croisée"):
        anomalies.append(f"paquet.json : champs {sorted(paquet)} ou recette {paquet.get('recette')} hors contrat")
    # mentions.md : chaque jeu du registre que nomme un maître (attribution et licence), et ses sources hors registre.
    with open(REGISTRE, newline="", encoding="utf-8") as fichier:
        registre = {ligne["jeu"]: ligne for ligne in csv.DictReader(fichier)}
    mentions = (racine / "mentions.md").read_text(encoding="utf-8")
    jeux = {j for f in fiches.values() for j in f.get("mentions", {}).get("registre", ())}
    anomalies += [f"mentions.md : jeu {j} absent du registre, ou son attribution et sa licence absentes" for j in
                  sorted(jeux) if j not in registre
                  or f"| {registre[j]['attribution']} | {registre[j]['licence']} |" not in mentions]
    anomalies += [f"mentions.md : source hors registre absente : {a[:60]}…" for f in fiches.values()
                  for a in f.get("mentions", {}).get("autres", ()) if f"- {a}" not in mentions]
    par_niveau = Counter(t["z"] for t in tuiles)
    return (f"{len(tuiles)} tuiles (" + ", ".join(f"{n} de {z}" for z, n in sorted(par_niveau.items(), reverse=True))
            + f"), une fois, triées, coins à {ecart_coins * 1000:.1f} mm de PROJ au plus, parents écrits ; "
            f"{len(index['placements'])} placements ; {len(presents)} fichiers livrés, tous appelés et au manifeste "
            f"sauf paquet.json, {sum(e['taille'] for e in inscrits.values())} octets ; version {m['version']} ; "
            f"paquet.json : {len(cellules)} cellules, recette {paquet.get('recette')} ; mentions de {len(jeux)} jeux"
            ), anomalies


def rien_deux_fois(racine: Path, paires: list, codes: dict, fiches: dict):
    """Un objet n'est construit qu'une fois dans le monde : aucun doublon écarté dans balisage.json, obstacles.json,
    les placements ni les nœuds des ouvrages ; tout identifiant est d'un maître de la fiche ou de l'habillage ; aucune
    clé écrite deux fois dans un fichier JSON (§ 7.8.1, étape 8 ; § 7.12.1)."""
    balisage, d1 = lire_json(racine / "balisage.json")
    obstacles, d2 = lire_json(racine / "obstacles.json")
    index, d3 = lire_json(racine / "tuiles" / "index.json")
    anomalies = [f"{i} : clé écrite deux fois dans un fichier JSON" for i in d1 + d2 + d3]
    noeuds = {n for t in index["tuiles"] for f in ("ouvrages.glb", "flottants.glb") if f in t["fichiers"]
              for n in lire_glb(chemin_tuile(racine, t, f).read_bytes())}
    habillage = {f"{genre}_{d['nom']}" for f in fiches.values()
                 for genre, cle in (("decor", "decor"), ("portique", "portiques"))
                 for d in f.get("habillage", {}).get(cle, ())} | {
        "portique_" + d["nom"] for f in fiches.values() for d in f.get("decor_lointain", {}).get("poses", ())}
    ecartes = {e: g for g, e, _ in paires}
    for lieu, ids in (("balisage.json", set(balisage["objets"])), ("obstacles.json", set(obstacles["objets"])),
                      ("placements de l'index", set(index["placements"])), ("ouvrages.glb et flottants.glb", noeuds)):
        anomalies += [f"{i} : doublon écarté (gardé : {ecartes[i]}), construit dans {lieu}"
                      for i in sorted(ids & set(ecartes))]
        anomalies += [f"{i} : identifiant d'aucun maître de la fiche du monde ni de l'habillage, dans {lieu}"
                      for i in sorted(ids) if not (re.fullmatch(r"[A-Z]+-[A-Z_]{6}-\d+", i) and i.split("-")[0] in codes
                                                    or re.fullmatch(r"(bati|mobilier)_\d+_\d+_\d+", i) or i in habillage)]
    classes = Counter(e.split("-")[1] for e in ecartes)
    raisons = Counter(r for *_, r in paires)
    return (f"{len(ecartes)} objets écartés comme doublons d'un autre maître (" + ", ".join(
        f"{n} {c}" for c, n in sorted(classes.items())) + f" ; {len(paires)} paires, gardé face à la base "
        f"{raisons['base']}, par le contour {raisons['contour']}, par le rang {raisons['rang']}), aucun construit ; "
            f"identifiants de {len(codes)} maîtres et de l'habillage seulement ; aucune clé JSON en double"), anomalies


def cellules_du_monde(racine: Path, fiches: dict):
    """Cellules du monde relues par GDAL, chacune d'un maître ; LNAM uniques dans une cellule et entre maîtres (un même
    objet dans deux bandes d'un maître est admis) ; CATALOG.031 les liste, elles seules (§ 7.5.2, § 7.10.1)."""
    dossier = racine / "ecdis" / "ENC_ROOT"
    anomalies, maitres_lnam, cellules_lnam, nombre = [], {}, Counter(), 0
    cellules = sorted(dossier.glob("*.000"))
    for f in cellules:
        z = next((z for z, fiche in fiches.items() if f.stem[3:] in (fiche.get("s57", {}).get("cellule"),
                                                                       fiche.get("s57", {}).get("cellule_u4"))), None)
        if z is None:
            anomalies.append(f"{f.name} : cellule d'aucun maître de la fiche du monde")
        try:
            vus = Counter(o["LNAM"] for c, _ in pyogrio.list_layers(f) if c != "DSID" for o in lire_couche(f, c))
        except Exception as erreur:
            anomalies.append(f"{f.name} : illisible par GDAL ({type(erreur).__name__} : {erreur})")
            continue
        nombre += sum(vus.values())
        anomalies += [f"{f.stem} : LNAM {n} porté par {k} objets" for n, k in vus.items() if k > 1]
        for n in vus:
            maitres_lnam.setdefault(n, set()).add(z)
            cellules_lnam[n] += 1
    anomalies += [f"LNAM {n} : dans les cellules de {', '.join(sorted(map(str, ms)))}"
                  for n, ms in maitres_lnam.items() if len(ms) > 1]
    listees = {c.decode() for c in re.findall(rb"([A-Z0-9]{8})\.000", (dossier / "CATALOG.031").read_bytes())}
    if listees != {f.stem for f in cellules}:
        anomalies.append(f"CATALOG.031 : liste {sorted(listees)}, dossier {sorted(f.stem for f in cellules)}")
    return (f"{len(cellules)} cellules relues par GDAL ({nombre} objets), chacune d'un maître ; LNAM uniques entre "
            f"maîtres, {sum(k > 1 for k in cellules_lnam.values())} communs à deux bandes d'un même maître, admis ; "
            "CATALOG.031 les liste, elles seules"), anomalies


def bati_et_mobilier(racine: Path, objets: dict, bases: set):
    """Bâti et mobilier collés par tuile, tous maîtres mêlés : un placement par fichier, au coin de la tuile écrite
    (15, sinon 13) que nomme son identifiant, cap et cote nuls, sans collision, à son anneau (§ 7.5.3, § 7.12.1) ;
    chaque sommet du bâti dans une emprise de bâtiment d'un maître, nœud « detail » compris (à sa saillie près) ;
    bollards à terre, défenses hors des terres."""
    index = index_monde(racine)
    tuiles = {(t["z"], t["x"], t["y"]): t for t in index["tuiles"]}
    anomalies, poses = [], {}
    for genre, anneau in (("bati", "moyen"), ("mobilier", "proche")):
        poses[genre] = {i: p for i, p in index["placements"].items() if p["modele"] == genre}
        fichiers = {f.stem for f in (racine / "remarquables").glob(f"{genre}_*.glb")}
        anomalies += [f"{i} : fichier sans placement, ou placement sans fichier"
                      for i in sorted(set(poses[genre]) ^ fichiers)]
        for i, p in poses[genre].items():
            cle = re.fullmatch(rf"{genre}_(\d+)_(\d+)_(\d+)", i)
            t = tuiles.get(tuple(map(int, cle.groups()))) if cle else None
            voulu = {"fichier": f"remarquables/{i}.glb", "rotation_deg": 0.0, "cote": 0.0, "reference_cote": "absolue",
                     "collision": False, "anneau": anneau}
            if t is None or t["z"] not in (13, 15) or any(p.get(k) != v for k, v in voulu.items()) \
                    or not math.dist((p["x"], p["y"]), t["coins"][0]) < PRECISION:
                anomalies.append(f"{i} : pas au coin de la tuile écrite qu'il nomme, tourné, coté, à collision ou "
                                 "hors de son anneau")
    batiments = [o["geom"] for m in objets for o in objets[m] if o["couche"] in BATI]
    anomalies += [f"{i} : inscrit à `abaisse` d'un .glb, bâtiment d'aucun maître" for i in sorted(
        set(abaisses_du_monde(racine)) - {o["id_monde"] for m in objets for o in objets[m] if o["couche"] in BATI})]
    anomalies += [f"{i} : inscrit à `pose_sol` d'un .glb, bâtiment d'aucun maître" for i in sorted(
        set(inscrits_du_monde(racine, "pose_sol")) - {o["id_monde"] for m in objets for o in objets[m]
                                                      if o["couche"] in BATI})]
    anomalies += [f"{i} : inscrit à `cuves` d'un .glb, bâtiment d'aucun maître" for i in sorted(
        set(inscrits_du_monde(racine, "cuves")) - {o["id_monde"] for m in objets for o in objets[m]
                                                   if o["couche"] in BATI})]
    sommets = [pose(racine / p["fichier"])[:, :2] + (p["x"], p["y"]) for p in poses["bati"].values()
               if (racine / p["fichier"]).is_file()]
    plan = np.unique(np.concatenate(sommets + [np.empty((0, 2))]), axis=0)
    hors = ~np.isin(np.arange(len(plan)), shapely.STRtree(batiments).query(
        shapely.points(plan), predicate="dwithin", distance=TOLERANCE_BATI + TOL)[0])   # sommet sur un côté de
    # l'emprise simplifiée (pignon, faîtage des toits tirés du LiDAR, bati_enrichi.py) : à TOLERANCE_BATI au plus
    if hors.any():
        anomalies.append(f"bâti : {int(hors.sum())} sommets hors de toute emprise de bâtiment des maîtres, vers "
                         f"({plan[hors][0][0]:.1f} ; {plan[hors][0][1]:.1f})")
    # Nœuds du bâti (en tête de outils/monde_3d/bati.py) : « corps », lu plus haut et par le contrôle du bâti ;
    # « detail », ce qui sort de l'emprise, d'au plus la simplification et la saillie du détail (corniche, débord),
    # que l'onglet de shapely (limite 5) peut quintupler à un angle aigu ; aucun autre (« simple » n'est pas fait).
    marge, details, pentes = TOLERANCE_BATI + 5 * SAILLIE_DETAIL + TOL, [], 0.0
    for i, p in poses["bati"].items():
        if not (racine / p["fichier"]).is_file():
            continue
        noeuds = set(lire_glb((racine / p["fichier"]).read_bytes()))
        if noeuds - {"corps", "detail"} or "corps" not in noeuds:
            anomalies.append(f"{i} : nœuds {sorted(noeuds)}, contrat : « corps », et « detail » s'il y en a")
        pire_pente, trop = pentes_toits((racine / p["fichier"]).read_bytes())
        pentes = max(pentes, pire_pente)
        if trop:
            anomalies.append(f"{i} : {trop} triangles de toit à plus de {PENTE_MAX:g}° (au plus {pire_pente:.1f}°) ; "
                             "contrat de bati.py : pente bornée")
        d = pose(racine / p["fichier"], noeud="detail").reshape(-1, 3)[:, :2] + (p["x"], p["y"])
        loin = ~np.isin(np.arange(len(d)), shapely.STRtree(batiments).query(
            shapely.points(d), predicate="dwithin", distance=marge)[0])
        details.append(len(d))
        if loin.any():
            anomalies.append(f"{i} : {int(loin.sum())} sommets du nœud « detail » à plus de {marge:.2f} m de toute "
                             f"emprise de bâtiment, vers ({d[loin][0][0]:.1f} ; {d[loin][0][1]:.1f})")
    # Mobilier : des boîtes de la banque portuaire, par matériau ; terres des maîtres fins, pas celle de la base, qui
    # ignore les ports (§ 7.5.2 : trait de côte OSM tel quel, ni quai ni bassin).
    terre = shapely.union_all([o["geom"] for m in objets if m not in bases for o in objets[m]
                               if o["couche"] in ("LNDARE_A", "SLCONS_A")])
    banque = json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))
    nombre = Counter()
    for i, p in poses["mobilier"].items():
        chemin = racine / p["fichier"]
        if not chemin.is_file():
            continue
        parties = {m: pose(chemin, True, "mobilier_" + m).reshape(-1, 3 * banque[m]["triangles"], 3)
                   + (p["x"], p["y"], 0.0) for m in ("bollard", "defense")}
        if sum(map(np.size, parties.values())) != pose(chemin, True).size:
            anomalies.append(f"{i} : autre chose que des bollards et des défenses entiers")
        a_l_eau = int((shapely.distance(shapely.points(parties["bollard"][..., :2]), terre) > 0).any(axis=1).sum())
        a_terre = int(shapely.contains_xy(terre, *parties["defense"][..., :2].mean(axis=1).T).sum())
        nombre["bollards"] += len(parties["bollard"])
        nombre["défenses"] += len(parties["defense"])
        if a_l_eau or a_terre:
            anomalies.append(f"{i} : {a_l_eau} bollard(s) hors des terres, {a_terre} défense(s) à terre")
    return (f"{len(poses['bati'])} fichiers de bâti ({len(plan)} sommets, tous dans une emprise de bâtiment ; "
            f"{sum(details)} sommets de détail dans {sum(map(bool, details))} fichiers, à {marge:.2f} m d'une emprise "
            "au plus ; "
            f"pente des toits au plus {pentes:.1f}° pour {PENTE_MAX:g}° permis) et "
            f"{len(poses['mobilier'])} de mobilier, chacun au coin de sa tuile ; {nombre['bollards']} bollards à "
            f"terre, {nombre['défenses']} défenses hors des terres"), anomalies


def fonds_du_monde(racine: Path, rangs: dict, fiches: dict, bases: list, objets: dict):
    """Grilles du monde, toutes les mailles de toutes les tuiles (§ 7.5.1, § 7.12.1) : en-tête sur le réseau du
    niveau ; NaN hors des mailles de la tuile (centre dans son contour) ; chaque maille d'un niveau à une seule tuile,
    aucun jour dans l'union de leurs contours ; valeurs recalculées ici depuis les MNT, par la règle du § 7.12.1 : au
    15, MNT du maître dont le contour contient la maille (au bit près), sinon la base en bilinéaire « eau seule »
    (ETDEL, 18/11/2026 : hors des contours la base fait foi, pas son MNT) ; au 13, 11 et 9, fond dragué à sa cote,
    sinon majorité terre ou eau des mailles de 5 m et moyenne
    de ce côté, sinon la base (bilinéaire « eau seule » au 13, moyenne des mailles de 25 m au 11 et au 9) ; au 15 et
    au 13, la base tendue vers le bord des maîtres (toile, points 1 à 7 du § 7.12.1) ; à PRECISION près hors du
    bit. Une maille sans source vaut NaN (§ 7.5.2, règle 5) : comptée. fonds_25.* des tuiles de 9 : mêmes contrôles sur
    le réseau de la base à 25 m, chaque maille le MNT de la base au bit près ; mailles de la base sans tuile de 9 (hors
    du monde, admis : § 7.12.1) comptées à part, sans écart."""
    maitres = sorted((z for z in rangs if z not in bases), key=rangs.get)
    mnt, contours = {}, {}
    for z in maitres:
        with rasterio.open(MAITRES / z / "mnt_maitre.tif") as r:
            mnt[z] = (r.read(1)[::-1], r.bounds.left, r.bounds.bottom)
        contours[z] = shapely.Polygon(fiches[z]["emprise"]["contour"])
        shapely.prepare(contours[z])
    # Base : une ou plusieurs fenêtres jointives (`base` de la zone, dans l'ordre de la fiche du monde) ; une maille de
    # 25 m est à la fenêtre qui contient son centre, hors de toutes au premier MNT de la liste qui la couvre, NaN
    # ailleurs. drval : DRVAL1 des DEPARE_A des dérivés de bande 3 de sa fenêtre (plancher, point 6), NaN sans carte.
    lus, fiches_b, cartes = {}, {}, {}
    for b in bases:
        with rasterio.open(MAITRES / b / "mnt_maitre.tif") as r:
            lus[b] = (r.read(1)[::-1].astype(np.float32), r.bounds.left, r.bounds.bottom, r.res[0])
        fiches_b[b] = fiches.get(b) or tomllib.loads((CONFIG / "zones" / f"{b}.toml").read_text(encoding="utf-8"))
        if "s57" in fiches_b[b]:   # DEPARE_A gravées par DRVAL1 croissant : la plus profonde reste
            g, x0, y0, p = lus[b]
            zones = sorted(((o["geom"], o["DRVAL1"]) for o in lire_couche(
                BUILD / "derives" / b / "derives_u3.gpkg", "DEPARE_A") if o["DRVAL1"] is not None),
                key=lambda zone: zone[1])
            cartes[b] = rasterio.features.rasterize(zones, out_shape=g.shape, fill=np.nan, dtype="float64", transform=(
                rasterio.transform.from_origin(x0, y0 + g.shape[0] * p, p, p)))[::-1]
    pb = lus[bases[0]][3]
    if any(v[3] != pb for v in lus.values()):
        return "", [f"base : fenêtres de pas différents {sorted({v[3] for v in lus.values()})}"]
    bx0, by0 = min(v[1] for v in lus.values()), min(v[2] for v in lus.values())
    forme = (round((max(v[2] + pb * v[0].shape[0] for v in lus.values()) - by0) / pb),
             round((max(v[1] + pb * v[0].shape[1] for v in lus.values()) - bx0) / pb))
    zb32, drval = np.full(forme, np.nan, np.float32), np.full(forme, np.nan)
    dans_base, terre_b, prise = np.zeros(forme, bool), np.zeros(forme, bool), np.zeros(forme, bool)
    bcx, bcy = np.meshgrid(bx0 + pb * (np.arange(forme[1]) + 0.5), by0 + pb * (np.arange(forme[0]) + 0.5))
    for lisere in (False, True):
        for b in bases:
            g, x0, y0, _ = lus[b]
            f = (slice(round((y0 - by0) / pb), round((y0 - by0) / pb) + g.shape[0]),
                 slice(round((x0 - bx0) / pb), round((x0 - bx0) / pb) + g.shape[1]))
            if lisere:
                prend = ~prise[f]
            else:
                prend = shapely.contains_xy(shapely.Polygon(fiches_b[b]["emprise"]["contour"]), bcx[f], bcy[f])
                if (prend & prise[f]).any():
                    return "", [f"base : fenêtre {b} sur une autre (chevauchement)"]
                dans_base[f] |= prend
                terre_b[f] |= prend & shapely.contains_xy(shapely.union_all(
                    [o["geom"] for o in lire_couche(MAITRES / b / "maitre.gpkg", "LNDARE_A")]), bcx[f], bcy[f])
            zb32[f][prend] = g[prend]
            prise[f] |= prend
            if b in cartes:
                drval[f][prend] = cartes[b][prend]
    zb, couvert = zb32.astype(np.float64), np.zeros(zb32.shape, bool)   # couvert : mailles de 25 m d'une tuile de 9
    # PM95 du maître de chaque maille de 5 m (pm5, ci-dessous ; décision du 23/11/2026) ; toute comparaison à la PM95
    # en float32 (§ 7.12.1, toile, point 7)
    # Mailles de 25 m de la base (toile, point 1) : en eau dans le contour de sa fenêtre hors de ses LNDARE_A, ailleurs
    # sous la PM95 du lieu ; en mer sous la PM95 du lieu. La base n'a pas de [niveaux] : PM95 du lieu = surface
    # maree/PM95.f32 au centre de la maille (comme son ZH, plus bas et dans fond()) ; un plan d'eau posé à sa PM95
    # n'est pas la mer.
    mer_b = zb32 < surface("PM95", bcx, bcy)
    eau_b = np.where(dans_base, ~terre_b, mer_b)
    fins = shapely.union_all(list(contours.values()))
    shapely.prepare(fins)
    # Champ à 5 m des maîtres, sur la boîte de leurs MNT calée sur 200 m (le plus grand pas)
    X0 = 200 * math.floor(min(v[1] for v in mnt.values()) / 200)
    Y0 = 200 * math.floor(min(v[2] for v in mnt.values()) / 200)
    X1 = 200 * math.ceil(max(v[1] + 5 * v[0].shape[1] for v in mnt.values()) / 200)
    Y1 = 200 * math.ceil(max(v[2] + 5 * v[0].shape[0] for v in mnt.values()) / 200)
    f5 = np.full((round((Y1 - Y0) / 5), round((X1 - X0) / 5)), np.nan, np.float32)
    pris, pm5 = np.zeros(f5.shape, bool), np.full(f5.shape, np.nan, np.float32)
    for z in maitres:   # le MNT d'un maître dans son contour seulement ; hors des contours, la base
        g, x0, y0 = mnt[z]
        fenetre = (slice(round((y0 - Y0) / 5), round((y0 - Y0) / 5) + g.shape[0]),
                   slice(round((x0 - X0) / 5), round((x0 - X0) / 5) + g.shape[1]))
        libre = ~pris[fenetre] & shapely.contains_xy(contours[z], *np.meshgrid(x0 + 2.5 + 5 * np.arange(g.shape[1]),
                                                                               y0 + 2.5 + 5 * np.arange(g.shape[0])))
        f5[fenetre][libre] = g[libre]
        pm5[fenetre][libre] = np.float32(fiches[z]["niveaux"]["pm95"])
        pris[fenetre] |= libre
    dragues = [(o["geom"], np.float32(fiches[z]["niveaux"]["zh"] - o["DRVAL1"])) for z in maitres for o in objets[z]
               if o["couche"] == "DRGARE_A" and o["DRVAL1"] is not None]

    def blocs(a, k):
        lignes, colonnes = a.shape[0] // k, a.shape[1] // k
        return a[:lignes * k, :colonnes * k].reshape(lignes, k, colonnes, k).transpose(0, 2, 1, 3).reshape(
            lignes, colonnes, k * k)

    def agreger(k):
        b = blocs(f5.astype(np.float64), k)
        terre = b > blocs(pm5.astype(np.float64), k)
        cote = np.where((2 * terre.sum(axis=2) > k * k)[..., None], terre, ~terre)   # égalité → eau
        with np.errstate(invalid="ignore", divide="ignore"):
            moyenne = np.where(cote, b, 0.0).sum(axis=2) / cote.sum(axis=2)
        return np.where(np.isnan(b).any(axis=2), np.nan, moyenne).astype(np.float32)

    agreges = {z: agreger(PAS_NIVEAU[z] // 5) for z in (13, 11, 9)}
    base_agregee = {p: blocs(zb, round(p / pb)).mean(axis=2) for p in (50, 200)}

    def de_la_base(pas, i, j):
        sortie = np.full(i.shape, np.nan)
        if pas <= 10:   # bilinéaire au centre, sans extrapoler au bord
            x, y = (i + 0.5) * pas, (j + 0.5) * pas
            dans = (x >= bx0) & (x <= bx0 + zb.shape[1] * pb) & (y >= by0) & (y <= by0 + zb.shape[0] * pb)
            # repéré depuis l'origine de la première fenêtre (comme grilles.py) : mêmes bits qu'elle seule
            ox, oy = lus[bases[0]][1], lus[bases[0]][2]
            dc, dl = round((ox - bx0) / pb), round((oy - by0) / pb)
            u, v = (x[dans] - ox) / pb - 0.5, (y[dans] - oy) / pb - 0.5
            c = np.clip(np.floor(u).astype(int) + dc, 0, zb.shape[1] - 2)
            l = np.clip(np.floor(v).astype(int) + dl, 0, zb.shape[0] - 2)
            fx, fy = np.clip(u - (c - dc), 0.0, 1.0), np.clip(v - (l - dl), 0.0, 1.0)
            poids = np.stack([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy])
            noeuds = np.stack([zb[l, c], zb[l, c + 1], zb[l + 1, c], zb[l + 1, c + 1]])
            # « eau seule » (toile, point 2) : si la maille de 25 m du nœud est en eau, seuls les coins en eau comptent
            eau = np.stack([eau_b[l, c], eau_b[l, c + 1], eau_b[l + 1, c], eau_b[l + 1, c + 1]])
            garde = eau | ~eau_b[maille_25(x[dans], y[dans])]
            sortie[dans] = (poids * np.where(garde, noeuds, 0.0)).sum(axis=0) / (poids * garde).sum(axis=0)
        else:
            a = base_agregee[pas]
            c, l = i - round(bx0 / pas), j - round(by0 / pas)
            dans = (c >= 0) & (c < a.shape[1]) & (l >= 0) & (l < a.shape[0])
            sortie[dans] = a[l[dans], c[dans]]
        return sortie.astype(np.float32)

    def maille_25(x, y):
        """(ligne, colonne) de la maille de 25 m de la base d'un point (toile, point 1)."""
        return (np.clip(np.floor((y - by0) / pb).astype(int), 0, zb.shape[0] - 1),
                np.clip(np.floor((x - bx0) / pb).astype(int), 0, zb.shape[1] - 1))

    # Toile au contour des maîtres (§ 7.12.1, points 3 à 6), écrite d'après le contrat. Bords : mailles de F5 dont un
    # voisin de côté est hors de F5, sous la PM95, de base existante à leur centre, en mer ; rang : ordre de np.nonzero.
    plein = np.pad(~np.isnan(f5), 1)
    jb, ib = np.nonzero(plein[1:-1, 1:-1] & (f5 < pm5) & ~(plein[:-2, 1:-1] & plein[2:, 1:-1] & plein[1:-1, :-2]
                                                           & plein[1:-1, 2:]))
    marche = f5[jb, ib].astype(np.float64)
    ib, jb = ib + X0 // 5, jb + Y0 // 5   # indices sur le réseau de 5 m
    xbord, ybord = (ib + 0.5) * 5, (jb + 0.5) * 5
    base_bord = de_la_base(5, ib, jb)
    garde = ~np.isnan(base_bord) & mer_b[maille_25(xbord, ybord)]
    xbord, ybord, marche = xbord[garde], ybord[garde], marche[garde] - base_bord[garde].astype(np.float64)
    longueur = np.maximum(50.0, np.abs(marche) / 0.01007)   # point 4 : 50 m et pente p75, ESTIME (§ 7.12.1)
    arbre = shapely.STRtree(shapely.points(xbord, ybord))   # indice dans l'arbre = rang
    dragages = shapely.union_all([o["geom"] for z in maitres for o in objets[z] if o["couche"] == "DRGARE_A"])
    # Plancher (point 6) : drval, DEPARE_A des dérivés de la fenêtre de la base, plus haut

    def toile(pas, i, j, v):
        """Nœuds touchés par la toile (points 5 et 6) parmi ceux de base v (float32, retouché sur place) : leurs
        indices."""
        x, y = (i + 0.5) * pas, (j + 0.5) * pas
        l25, c25 = maille_25(x, y)
        k = np.flatnonzero(~np.isnan(v) & mer_b[l25, c25])
        k = k[~shapely.contains_xy(fins, x[k], y[k]) & ~shapely.contains_xy(dragages, x[k], y[k])]
        if not k.size or not len(xbord):
            return k[:0]
        noeud, bord = arbre.query_nearest(shapely.points(x[k], y[k]), max_distance=longueur.max(), all_matches=True)
        ordre = np.lexsort((bord, noeud))   # à égalité de distance, le plus petit rang
        noeud, bord = noeud[ordre], bord[ordre]
        premier = np.unique(noeud, return_index=True)[1]
        n, bord = k[noeud[premier]], bord[premier]
        w = 1.0 - np.sqrt((x[n] - xbord[bord]) ** 2 + (y[n] - ybord[bord]) ** 2) / longueur[bord]
        n, bord, w = n[w > 0], bord[w > 0], w[w > 0]
        l, c = l25[n], c25[n]
        plancher = np.where(shapely.contains_xy(fins, bcx[l, c], bcy[l, c]), np.nan, np.where(
            np.isnan(drval[l, c]), np.inf, surface("ZH", bcx[l, c], bcy[l, c]).astype(np.float64) - drval[l, c]))
        # plancher NaN (maille de 25 m dans un contour) : pas de plancher (fmin), le contrat ne le dit pas encore
        v[n] = np.fmin(v[n].astype(np.float64) + w * marche[bord], plancher).astype(np.float32)
        return n

    def attendue(z, i, j):
        if z == FONDS_25:   # MNT de la base tel quel, au bit près ; NaN hors de la base
            c, l = i - round(bx0 / 25), j - round(by0 / 25)
            dans = (c >= 0) & (c < zb32.shape[1]) & (l >= 0) & (l < zb32.shape[0])
            v = np.full(i.shape, np.nan, np.float32)
            v[dans] = zb32[l[dans], c[dans]]
            return v, ~np.isnan(v), np.zeros(i.shape, bool), np.zeros(i.shape, bool)
        pas = PAS_NIVEAU[z]
        source = f5 if z == 15 else agreges[z]
        c, l = i - X0 // pas, j - Y0 // pas
        dans = (c >= 0) & (c < source.shape[1]) & (l >= 0) & (l < source.shape[0])
        v = np.full(i.shape, np.nan, np.float32)
        v[dans] = source[l[dans], c[dans]]
        exacte = ~np.isnan(v) if z == 15 else np.zeros(i.shape, bool)
        if z != 15:   # fonds dragués des maîtres, par rang puis dans l'ordre du maître : le premier l'emporte
            cx, cy, fait = (i + 0.5) * pas, (j + 0.5) * pas, np.zeros(i.shape, bool)
            for forme, cote in dragues:
                xa, ya, xb, yb = forme.bounds
                k = np.flatnonzero(~fait & (cx >= xa) & (cx <= xb) & (cy >= ya) & (cy <= yb))
                k = k[shapely.contains_xy(forme, cx[k], cy[k])]
                v[k], fait[k] = cote, True
        manque = np.isnan(v)
        v[manque] = de_la_base(pas, i[manque], j[manque])
        tendue = np.zeros(i.shape, bool)
        if z in (15, 13):
            valeurs = v[manque]
            tendue[np.flatnonzero(manque)[toile(pas, i[manque], j[manque], valeurs)]] = True
            v[manque] = valeurs
        return v, exacte, manque, tendue

    anomalies, mesures = [], []
    for z in sorted(PAS_NIVEAU, reverse=True) + [FONDS_25]:
        pas, cadres, compte = PAS_LECTURE[z], [], Counter()
        if z == FONDS_25 and pb != 25:
            anomalies.append(f"fonds_25 : MNT de la base au pas de {pb} m, pas de 25 m")
            continue
        for t in tuiles_du_monde(racine, 9 if z == FONDS_25 else z):
            nom = f"fonds_25 de 9/{t['x']}/{t['y']}" if z == FONDS_25 else f"{z}/{t['x']}/{t['y']}"
            e, g = lire_grille(chemin_tuile(racine, t, "fonds_25.json" if z == FONDS_25 else "altitude.json"))
            poly = contour_tuile(9 if z == FONDS_25 else z, t["x"], t["y"])[0]
            xa, ya, xb, yb = poly.bounds
            i0, j0 = math.floor(xa / pas), math.floor(ya / pas)
            colonnes, lignes = math.floor(xb / pas) - i0 + 1, math.floor(yb / pas) - j0 + 1
            if (e["pas_m"], e["origine"]["x"], e["origine"]["y"], e["colonnes"], e["lignes"], e["format"],
                    e["unite"], e["reference"]) != (pas, i0 * pas, j0 * pas, colonnes, lignes, 1, "m", "niveau moyen"):
                anomalies.append(f"tuile {nom} : en-tête hors du réseau du niveau ou du contrat")
                continue
            i, j = np.meshgrid(i0 + np.arange(colonnes), j0 + np.arange(lignes))
            cx, cy = (i + 0.5) * pas, (j + 0.5) * pas
            # une maille à moins de PRECISION d'un côté n'est d'aucune tuile ici (arrondi des sommets du contour)
            dedans = shapely.contains_xy(poly.buffer(-PRECISION), cx, cy)
            bord = shapely.contains_xy(poly.buffer(PRECISION), cx, cy) & ~dedans
            cadres.append((i0, j0, dedans, bord))
            if z == FONDS_25:   # mailles de la base de la tuile, ou à moins de 1 mm de son côté
                c, l = i - round(bx0 / 25), j - round(by0 / 25)
                dans = (dedans | bord) & (c >= 0) & (c < zb32.shape[1]) & (l >= 0) & (l < zb32.shape[0])
                couvert[l[dans], c[dans]] = True
            if (n := int((~np.isnan(g) & ~dedans & ~bord).sum())):
                anomalies.append(f"tuile {nom} : {n} mailles hors de la tuile portent une valeur (NaN attendu)")
            v, exacte, base, tendue = attendue(z, i[dedans], j[dedans])
            d = g[dedans]
            nd, nv = np.isnan(d), np.isnan(v)
            ecart = np.abs(d.astype(float) - v)
            faux = (nd != nv) | exacte & ~nd & (d.view(np.uint32) != v.view(np.uint32)) \
                | ~exacte & ~nd & ~nv & ~(ecart <= PRECISION)
            compte["mailles"] += int(dedans.sum())
            compte["bord"] += int(bord.sum())
            compte["sans source"] += int((nd & nv).sum())
            compte["au bit"] += int((exacte & ~nd).sum())
            compte["base"] += int(base.sum())
            compte["toile"] += int(tendue.sum())
            compte["base au bit"] += int((base & ~nd & (d.view(np.uint32) == v.view(np.uint32))).sum())
            if faux.any():
                anomalies.append(f"tuile {nom} : {int(faux.sum())} mailles hors de la règle des grilles "
                                 f"({int((faux & tendue).sum())} sur la toile), jusqu'à "
                                 f"{np.nanmax(np.where(faux, ecart, np.nan)) if (faux & ~nd & ~nv).any() else math.nan:.3f}"
                                 f" m (ou NaN d'un seul côté), dont {int((faux & base).sum())} là où la base fait foi "
                                 "(hors des contours des maîtres)")
        if not cadres:
            continue
        a0, b0 = min(c[0] for c in cadres), min(c[1] for c in cadres)
        forme = (max(c[1] + c[2].shape[0] for c in cadres) - b0, max(c[0] + c[2].shape[1] for c in cadres) - a0)
        nombre, flou, cadre = np.zeros(forme, np.int8), np.zeros(forme, bool), np.zeros(forme, bool)
        for i0, j0, dedans, bord in cadres:
            fenetre = (slice(j0 - b0, j0 - b0 + dedans.shape[0]), slice(i0 - a0, i0 - a0 + dedans.shape[1]))
            nombre[fenetre] += dedans
            flou[fenetre] |= bord
            cadre[fenetre] = True
        jj, ii = np.nonzero(cadre & (nombre == 0) & ~flou)
        jours = int(shapely.contains_xy(union_tuiles(racine, 9 if z == FONDS_25 else z), (ii + a0 + 0.5) * pas,
                                        (jj + b0 + 0.5) * pas).sum())
        quoi = "fonds_25 des tuiles de 9" if z == FONDS_25 else f"niveau {z}"
        if (doubles := int((nombre > 1).sum())) or jours:
            anomalies.append(f"{quoi} : {doubles} mailles à plusieurs tuiles, {jours} mailles à aucune dans l'union "
                             "de leurs contours (jour)")
        if z == FONDS_25:
            mesures.append(f"{quoi} : {len(cadres)} tuiles, {compte['mailles']} mailles chacune à une seule tuile "
                           f"({compte['bord']} à moins de 1 mm d'un côté, non jugées), aucun jour ; {compte['au bit']} "
                           f"égales au MNT de la base au bit près, {compte['sans source']} hors de la base ; "
                           f"{int((~couvert & ~np.isnan(zb32)).sum())} mailles de la base hors de toute tuile de 9 "
                           "(hors du monde, admis, § 7.12.1)")
            continue
        mesures.append(f"{quoi} : {len(cadres)} tuiles, {compte['mailles']} mailles chacune à une seule tuile "
                       f"({compte['bord']} à moins de 1 mm d'un côté, non jugées), aucun jour ; "
                       + (f"{compte['au bit']} égales à un MNT de maître au bit près, " if z == 15 else "")
                       + f"les autres à la règle à {PRECISION * 1000:g} mm ({compte['base']} de la base, dont "
                       f"{compte['toile']} sur la toile ; {compte['base au bit']} au bit près) ; "
                       f"{compte['sans source']} sans source")
    recouvrements = mosaiques(racine)[1]
    if any(recouvrements.values()):
        anomalies.append(f"grilles : mailles à qui deux tuiles donnent une valeur, par niveau {recouvrements}")
    return " ; ".join(mesures), anomalies


LECTEUR = """
import json, sys
from types import SimpleNamespace
import pytheas
from pytheas.serveur.environnement.maree_monde import maree_monde
racine = sys.argv[1]
m = maree_monde(SimpleNamespace(cote_terre=True, paquet={"dossier": racine}, verticale={"zh": 0.0}), 0.0)
print(json.dumps(None if m is None else [len(m.plans), len(m.masques), len(m.portes), pytheas.__version__]))
"""


def pytheas_distribue() -> Path | None:
    """Dossier du Pytheas distribué : le premier parent qui a un dossier Pytheas avec pytheas/__init__.py (comme chemins.SOURCES)."""
    from outils.chemins import PYTHEAS
    return PYTHEAS if (PYTHEAS / "pytheas" / "__init__.py").is_file() else None


def plans_eau_lus(racine: Path):
    """plans_eau.json livré, chargé par le lecteur du serveur (pytheas.serveur.environnement.maree_monde, importé, non
    recopié) dans un sous-processus du même Python, PYTHONPATH sur le Pytheas distribué (le venv de Monde en installe un
    autre, plus ancien) : toute exception, une marée non livrée ou des comptes (plans, masques, portes) qui ne suivent
    pas le fichier sont un échec. La mesure donne la version et le commit du Pytheas employé."""
    import os, subprocess
    dossier = pytheas_distribue()
    if dossier is None:
        return "Pytheas introuvable", ["aucun parent de la copie n'a Pytheas/pytheas/__init__.py"]
    git = subprocess.run(["git", "-C", str(dossier), "log", "-1", "--format=%h"], capture_output=True, text=True)
    commit = git.stdout.strip() or "commit inconnu"
    env = {**os.environ, "PYTHONPATH": str(dossier), "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, "-c", LECTEUR, str(racine)], capture_output=True, text=True, encoding="utf-8",
                       env=env)
    if r.returncode:
        derniere = (r.stderr.strip().splitlines() or ["sans message"])[-1]
        return f"lecteur en échec (Pytheas {commit})", [derniere]
    try:
        doc = json.loads((racine / "plans_eau.json").read_text(encoding="utf-8"))
        lus = json.loads(r.stdout)
    except ValueError as erreur:
        return f"plans_eau.json illisible (Pytheas {commit})", [f"{type(erreur).__name__} : {erreur}"]
    if lus is None:
        return f"marée non livrée (Pytheas {commit})", [f"{racine / 'maree' / 'VE.json'} absent : le lecteur ne charge pas le monde"]
    voulus = tuple(len(doc.get(c, ())) for c in ("plans", "masques", "portes"))
    # un plan « maree » est lu sans plan d'eau propre : seuls ses voisins comptent
    anomalies = [] if tuple(lus[:3]) == voulus or lus[1:3] == list(voulus[1:]) and lus[0] <= voulus[0] else [
        f"lus (plans, masques, portes) {tuple(lus[:3])} pour {voulus} écrits"]
    return f"{lus[0]} plans, {lus[1]} masques, {lus[2]} portes lus par le serveur (Pytheas {lus[3]}, commit {commit})", anomalies


def controler_monde(racine: Path = BUILD / "monde") -> dict:
    """Recette du monde en pyramide : chaque maître de [maitres] de config/monde.toml face au monde (controler), puis
    le monde lui-même. Rend {"resultats": {maître ou « monde »: [résultats]}, "doublons", "rangs", "bases", "objets",
    "monde"}."""
    fiche_monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
    rangs = fiche_monde["maitres"]
    bases = list(dict.fromkeys(b for zone in fiche_monde["zones"] for b in zone["base"]))   # ordre de la fiche du monde
    ordre = sorted(rangs, key=rangs.get)
    fiches = {z: tomllib.loads((CONFIG / "zones" / f"{z}.toml").read_text(encoding="utf-8")) for z in ordre}
    objets = {z: objets_maitre(z) for z in ordre}
    contours = {z: shapely.Polygon(fiches[z]["emprise"]["contour"]) for z in ordre}
    paires = doublons(objets, contours, rangs, set(bases))
    ecartes = {e: g for g, e, _ in paires}
    niveaux = json.loads((racine / "monde.json").read_text(encoding="utf-8"))["niveaux"]
    batiments = [o for z in ordre for o in objets[z] if o["couche"] in BATI]
    voisins = (shapely.STRtree([o["geom"] for o in batiments]), np.array([o["HEIGHT"] for o in batiments], float))
    resultats = {}
    for z in ordre:
        autres = shapely.union_all([contours[a] for a in ordre if a != z and a not in bases])
        shapely.prepare(autres)
        print(f"recette du maître {z}…", flush=True)
        resultats[z] = controler(z, racine, None, {"rang": rangs[z], "ecartes": ecartes, "niveaux": niveaux,
                                                   "autres": autres, "batiments": voisins, "base": z in bases})
    codes = {fiches[z]["zone"]["code"]: z for z in ordre}
    print("recette du monde…", flush=True)
    resultats["monde"] = []
    for nom, controle, correction, gravite in (
            ("Monde livré : monde.json, index, placements, fichiers, manifeste, paquet.json, mentions",
             lambda: monde_livre(racine, fiche_monde, rangs, fiches, bases),
             "outils/monde_3d (monde.py, donnees_moteur.py) ou outils/monde_s57/paquet.py, puis régénérer",
             "moyenne : chargement et version du monde faussés, positions intactes"),
            ("Marée : plans_eau.json lu par le lecteur du serveur",
             lambda: plans_eau_lus(racine), "outils/monde_socle (plans_eau.json) ou le lecteur de Pytheas (maree_monde.py)",
             "forte : le monde ne se charge pas dans le serveur"),
            ("Rien ne se crée deux fois : doublons entre maîtres, identifiants",
             lambda: rien_deux_fois(racine, paires, codes, fiches),
             "outils/monde_3d (monde.py, donnees_moteur.py), sinon le maître",
             "forte : un objet construit deux fois, ou à deux places"),
            ("Cellules du monde : relecture GDAL, catalogue, LNAM entre maîtres",
             lambda: cellules_du_monde(racine, fiches), "outils/monde_s57 (exporteur.py, paquet.py)",
             "forte : deux objets confondus par le moteur, qui ne garde qu'un objet par LNAM"),
            ("Bâti collé et mobilier des quais : placements par tuile, sommets",
             lambda: bati_et_mobilier(racine, objets, bases),
             "outils/monde_3d (monde.py, bati.py, decor.py)",
             "faible : décor à terre ; moyenne si un bollard ou une défense trompe à l'accostage"),
            ("Fonds du monde : réseau des niveaux, règle des grilles du 15 au 9, base hors des contours",
             lambda: fonds_du_monde(racine, rangs, fiches, bases, objets),
             "outils/monde_3d/grilles.py, sinon le MNT du maître ou de la base",
             "forte : la physique et le sondeur lisent ce fond")):
        try:
            mesure, anomalies = controle()
        except Exception as erreur:   # un fichier illisible ou hors format est un échec du contrôle, pas de la recette
            mesure, anomalies = "contrôle interrompu", [f"{type(erreur).__name__} : {erreur}"]
        resultats["monde"].append((nom, "ECHEC" if anomalies else "OK", mesure, anomalies, correction, gravite))
    return {"resultats": resultats, "doublons": paires, "rangs": rangs, "bases": bases, "objets": objets,
            "monde": fiche_monde["monde"]}


def edition3(zone: str) -> tuple[str, dict, list]:
    """Recette d'une zone à son édition 3 (build/paquet/<zone>/recette/) : verdict, {contrôle: (état, écarts,
    mesure)} du rapport, lignes du journal des écarts."""
    dossier = BUILD / "paquet" / zone / "recette"
    lignes = (dossier / "rapport.md").read_text(encoding="utf-8").splitlines()
    table = {c[0]: tuple(c[1:]) for l in lignes if l.startswith("| ") and l.endswith(" |")
             for c in [l[2:-2].split(" | ", 3)] if len(c) == 4 and c[1] in ("OK", "ECHEC", "NON CONTROLE")}
    with open(dossier / "journal_ecarts.csv", newline="", encoding="utf-8-sig") as fichier:
        journal = list(csv.DictReader(fichier, delimiter=";"))
    return lignes[1].lstrip("# "), table, journal


def ecrire_monde(bilan: dict) -> Path:
    """Journal des écarts et rapport du monde dans build/recette/<monde>/ (même présentation que ceux d'une zone)."""
    nom, resultats, objets = bilan["monde"], bilan["resultats"], bilan["objets"]
    sortie = BUILD / "recette" / nom
    sortie.mkdir(parents=True, exist_ok=True)
    champs = ("nature", "controle", "id_monde", "couche", "OBJNAM", "ecart", "correction", "gravite", "SORIND",
              "SORDAT")
    du_maitre = {o["id_monde"]: o for z in objets for o in objets[z]}
    with open(sortie / "journal_ecarts.csv", "w", newline="", encoding="utf-8-sig") as fichier:
        journal = csv.DictWriter(fichier, champs, delimiter=";", extrasaction="ignore")
        journal.writeheader()
        for qui, res in resultats.items():   # écarts relevés par la recette, maître par maître puis le monde
            for controle, _, _, anomalies, correction, gravite in res:
                for a in anomalies:
                    o = du_maitre.get((re.search(r"[A-Z]{3,4}-[A-Z_]{6}-\d+", a) or [""])[0], {})
                    journal.writerow({k: v for k, v in o.items() if v is not None} | {
                        "nature": "relevé par la recette", "controle": f"{qui} : {controle}", "ecart": a,
                        "correction": correction, "gravite": gravite})
        for z in objets:   # écarts voulus, marqués aux maîtres : un filtre sur leurs champs (§ 7.11.4)
            for o in objets[z]:
                if o.get("ecart"):
                    journal.writerow({k: v for k, v in o.items() if v is not None} | {
                        "nature": "marqué au maître", "ecart": o["ecart_motif"]})
    tous = [r for res in resultats.values() for r in res]
    verdict = "NON CONFORME" if any(r[1] == "ECHEC" for r in tous) else "CONFORME"
    lignes = [f"<!-- ETDEL © 2026 — rapport de recette croisée du monde {nom}, régénéré à chaque recette -->",
              f"# Recette croisée — monde {nom} : {verdict}", "",
              "Produit par `python -m outils.monde_recette.recette --monde` (docs/30_monde.md, § 7.10.1, « Monde en "
              "pyramide ») sur `build/monde/`, maître par maître (rang de `config/monde.toml`), puis le monde. Un écart "
              "se corrige dans le maître ou dans l'outil, puis on régénère (§ 7.2).", "",
              "| Maître | Rang | Contrôles | En échec | Écarts | Non recetté |", "| --- | --- | --- | --- | --- | --- |"]
    lignes += [f"| {qui} | {bilan['rangs'].get(qui, '—')} | {len(res)} | {sum(r[1] == 'ECHEC' for r in res)} | "
               f"{sum(len(r[3]) for r in res)} | {'voir ce maître' if qui in INCOMPLETS else '—'} |"
               for qui, res in resultats.items()]
    complet = next(r for qui, r in resultats.items() if qui not in INCOMPLETS and qui != "monde")
    for qui, res in resultats.items():
        titre = "Monde" if qui == "monde" else f"Maître {qui} (rang {bilan['rangs'][qui]})"
        lignes += ["", f"## {titre}", ""]
        if qui in INCOMPLETS:
            lignes += [f"Maître incomplet, admis : {INCOMPLETS[qui][1]}.", "",
                       "Non recetté pour lui, sans écart : " + " ; ".join(
                           r[0] for r in complet if r[0] not in {s[0] for s in res}) + ".", ""]
        lignes += ["| Contrôle | Résultat | Écarts | Mesure |", "| --- | --- | --- | --- |"]
        lignes += [f"| {n} | {etat} | {len(a)} | {mesure} |" for n, etat, mesure, a, _, _ in res]
    lignes += ["", "## Doublons écartés entre maîtres", "",
               "Rien ne se crée deux fois (§ 7.8.1, étape 8) : l'écarté n'est pas construit, le gardé l'est ; la cellule "
               "de chaque maître garde ses objets.", ""]
    bati = [p for p in bilan["doublons"] if p[1].split("-")[1] in ("BUISGL", "SILTNK")]
    lignes += [f"- {g} gardé, {e} écarté ({r})" for g, e, r in bilan["doublons"] if (g, e, r) not in bati]
    lignes += [f"- bâti : {len(bati)} bâtiments et réservoirs écartés, dont : "
               + ", ".join(f"{e} ({g})" for g, e, _ in bati[:10]) + (" …" if len(bati) > 10 else "")] * bool(bati)
    lignes += ["", "## Face aux recettes de l'édition 3", "",
               "Les écarts du monde doivent être ceux de la recette de l'édition 3 de chaque zone, hors ce que la "
               "pyramide explique : doublons entre maîtres écartés, FIDN décalés du rang (§ 7.3.7), fond lu au niveau "
               "le plus fin et non plus dans `bathy/`, placements absolus de l'index.", ""]
    for z in (z for z in resultats if (BUILD / "paquet" / z / "recette" / "rapport.md").is_file()):
        verdict3, table, journal3 = edition3(z)
        res = {r[0]: r[1:] for r in resultats[z]}   # état, mesure, anomalies, correction, gravité
        releves3 = {(l["controle"], l["ecart"]) for l in journal3 if l["nature"] == "relevé par la recette"}
        releves = {(n, a) for n, _, _, anomalies, *_ in resultats[z] for a in anomalies}
        marques3 = {l["id_monde"] for l in journal3 if l["nature"] == "marqué au maître"}
        marques = {o["id_monde"] for o in objets[z] if o.get("ecart")}
        lignes += [f"### {z} : édition 3 « {verdict3} »", "",
                   f"- Écarts relevés : édition 3 : {len(releves3)} ; monde : {len(releves)} ; " + (
                       "les mêmes." if {(RENOMMES.get(n, n), a) for n, a in releves3} == releves else
                       "différents : " + " ; ".join(f"{n} : {a}" for n, a in sorted(
                           releves ^ {(RENOMMES.get(n, n), a) for n, a in releves3})[:20])),
                   f"- Écarts marqués au maître : édition 3 : {len(marques3)} ; monde : {len(marques)} ; " + (
                       "mêmes identifiants." if marques3 == marques else
                       "différents : " + ", ".join(sorted(marques ^ marques3))), "",
                   "| Contrôle | Édition 3 | Monde |", "| --- | --- | --- |"]
        noms = list(dict.fromkeys([RENOMMES.get(n, n) for n in table] + list(res)))
        anciens = {RENOMMES.get(n, n): v for n, v in table.items()}
        lignes += [f"| {n} | " + (f"{anciens[n][0]} ({anciens[n][1]})" if n in anciens else "—") + " | "
                   + (f"{res[n][0]} ({len(res[n][2])})" if n in res else "pour tout le monde : contrôles du monde")
                   + " |" for n in noms]
        lignes += ["", "Mesures qui diffèrent :", ""]
        lignes += [f"- {n} — édition 3 : {anciens[n][2]} — monde : {res[n][1]}" for n in noms
                   if n in anciens and n in res and anciens[n][2] != res[n][1]]
        lignes.append("")
    lignes += ["## Écarts", "", "Tous dans `journal_ecarts.csv` ; ici les dix premiers de chaque contrôle.", ""]
    for qui, res in resultats.items():
        for n, _, _, anomalies, correction, gravite in res:
            if anomalies:
                lignes += [f"### {qui} : {n} : {len(anomalies)}", "", f"- Où corriger : {correction}.",
                           f"- Gravité : {gravite}."]
                lignes += [f"- {a}" for a in anomalies[:10]]
                lignes += [f"- … et {len(anomalies) - 10} autres"] * (len(anomalies) > 10)
                lignes.append("")
    lignes += ["Aucun."] * (verdict == "CONFORME") + ["", "## Non contrôlé", ""]
    lignes += [f"- {texte}" for texte in NON_CONTROLE if not texte.startswith("terrain.glb")]
    lignes += ["- terrain.glb : maillage simplifié des grilles, sans identifiant ; bords communs entre voisines, jours "
               "et marches entre niveaux, image du sol : contrôles de monde.py (`--controle`). Seules les grilles, que "
               "lit la physique, sont recalculées ici.",
               "- Cellules de bande 4 (XX4LHAPP, XX4P2APP) : relues par GDAL et LNAM uniques (contrôle du monde) ; leur "
               "contenu généralisé face au maître et leurs fonds, comme à l'édition 3 : contrôles de l'exporteur.",
               "- Moteur (BathymetrieNiveaux sur 10 000 points tirés, banc d'essais) et Phileas (verifier_tuiles_monde.gd) "
               ": à leur tour, côté Pytheas et Phileas (§ 7.10.1).",
               "- Registre du bâti du monde : monde.py ne l'écrit pas ; le bâti se lit ici par ses faces de toit.",
               "", "## Références", "", "### Documents utilisés", "",
               "- `docs/30_monde.md` : § 7.2, § 7.3, § 7.5, § 7.6, § 7.8, § 7.9.2, § 7.10.1, § 7.11.4, § 7.12.1.",
               "- `config/monde.toml`, `config/zones/<maître>.toml`, `maitres/<maître>/maitre.gpkg` et `mnt_maitre.tif`, "
               "`config/region_manche.toml`, `banque/catalogue.json`, `sources/registre.csv`.",
               "- `.claude/taches/journal/monde_pyramide_contrat.md` (points 2 et 6) ; recettes de l'édition 3 : "
               "`build/paquet/le_havre/recette/`, `build/paquet/port_2000/recette/`.",
               "- `journal_ecarts.csv`, à côté de ce rapport : écarts relevés ici, puis écarts marqués aux maîtres "
               "(§ 7.11.4).", "",
               "### Documents utiles", "",
               "- OHI S-57 éd. 3.1, appendice B.1 (spécification ENC), § 3.10.1 : objets du groupe 1 ; partie 3, § 2.1 : "
               "FOID et LNAM.",
               "- Khronos, glTF 2.0 : https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
               "- GDAL, pilote S-57 : https://gdal.org/en/stable/drivers/vector/s57.html",
               "- PROJ, conique conforme de Lambert : https://proj.org/en/stable/operations/projections/lcc.html",
               "- Carroyage z/x/y des cartes en ligne : https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames", ""]
    (sortie / "rapport.md").write_text("\n".join(lignes), encoding="utf-8")
    return sortie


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
    arguments = argparse.ArgumentParser(description="Recette croisée d'une zone ou du monde (docs/30_monde.md, § 7.10.1)")
    choix = arguments.add_mutually_exclusive_group(required=True)
    choix.add_argument("--zone", help="zone de l'ancien découpage, lue dans build/godot/")
    choix.add_argument("--monde", action="store_true", help="le monde en pyramide, build/monde/")
    choix.add_argument("--plans-eau", metavar="RACINE", help="le seul contrôle de plans_eau.json, dans un monde livré")
    lus = arguments.parse_args()
    if lus.plans_eau:
        mesure, anomalies = plans_eau_lus(Path(lus.plans_eau))
        afficher([("plans_eau.json", "ECHEC" if anomalies else "OK", mesure, anomalies, None, None)])
        sys.exit(1 if anomalies else 0)
    if lus.monde:
        bilan = controler_monde()
        for qui, res in bilan["resultats"].items():
            print(f"== {qui}")
            afficher(res)
        tous = [r for res in bilan["resultats"].values() for r in res]
        echecs = sum(r[1] == "ECHEC" for r in tous)
        print(f"Rapport et journal des écarts : {ecrire_monde(bilan)}")
        print(f"Recette {'NON CONFORME' if echecs else 'CONFORME'} : {echecs} contrôle(s) en échec sur {len(tous)}, "
              f"{sum(len(r[3]) for r in tous)} écart(s)")
        sys.exit(1 if echecs else 0)
    zone = lus.zone
    resultats = controler(zone)
    afficher(resultats)
    echecs = sum(r[1] == "ECHEC" for r in resultats)
    print(f"Rapport et journal des écarts : {ecrire(zone, resultats)}")
    print(f"Recette {'NON CONFORME' if echecs else 'CONFORME'} : {echecs} contrôle(s) en échec sur {len(resultats)}, "
          f"{sum(len(r[3]) for r in resultats)} écart(s)")
    sys.exit(1 if echecs else 0)
