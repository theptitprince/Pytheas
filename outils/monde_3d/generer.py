# ETDEL © 2026 — générateur 3D d'une zone : découpe du maître par tuile, construction par Blender, contrôle des sorties
"""Génération 3D d'une zone depuis son maître (docs/30_monde.md, § 7.8.4, § 7.5.2, § 7.3.3, § 7.12.1) :

    python -m outils.monde_3d.generer --zone essai

1. Découpe (ici) : le maître est coupé par tuile de 1 km. Chaque tuile reçoit sa grille d'altitude (le MNT maître tel
   quel), ses placements de mobilier, et les entrées de Blender dans build/monde_3d/<zone>/<i>_<j>/ : `maitre.geojson`
   (pièces d'ouvrages en coordonnées locales à la tuile, coin sud-ouest) et `sol.bin` (nœuds du terrain, avec un
   rang de nœuds des tuiles voisines).
2. Construction (construire_blender.py, Blender en arrière-plan) : terrain.glb, ouvrages.glb, deux vues de contrôle.
3. Contrôle (ici) : les fichiers produits sont relus et comparés au maître ; arrêt à la première anomalie.

Sortie dans build/godot/ : monde.json, tuiles/index.json, tuiles/1000/<i>_<j>/ ; vues dans build/apercus/<zone>/.
Rien n'est retouché à la main : on corrige le maître ou ce script, puis on régénère (§ 7.2).

Terrain et ouvrages : une plate-forme est une surface du maître qui porte une cote de dessus (`x3d_hauteur` d'une
LNDARE_A ou d'un SLCONS_A). Le MNT maître la porte à plat à cette cote ; le terrain 3D, lui, passe dessous : sous une
plate-forme il prend la cote du sol libre le plus proche, plafonnée sous la dalle. Le fond d'un bassin arrive ainsi
à sa cote au pied du quai, et la dalle et les parements de l'ouvrage, aux arêtes exactes du maître, ferment le reste.
Une cale (SLCONS_A de CATSLC 12 ou 13) est un ouvrage en plan incliné, de sa tête à `x3d_hauteur` à son pied, flancs
fermés par des parements : le même plan que dans le MNT maître (fonds.pente), aux arêtes exactes du maître ; le terrain
passe dessous. Aucun jour : une dalle a un parement sur tout bord où son voisin est plus bas (contrôle `jours`).
Navigation (étape 6) : chaque duc-d'Albe (MORFAC_P) est un pieu à la cote de sa tête ; un amer sans modèle de la banque
(LNDMRK_P, support de feu) un fût du sol à son sommet (HEIGHT), dans `ouvrages.glb`. Un ponton (PONTON_L) flotte
(§ 7.6.6) : il sort à part dans `flottants.glb`, coté depuis sa flottaison (0 = niveau de l'eau, que le poste donne).
Bouées, balises, voyants et feux ne sont pas du mobilier : ils sont dans balisage.json (donnees_moteur.py).
Vues de contrôle en plus du dessus et de l'oblique : table [vues_3d] de la fiche, nom = [œil x, y, cote, cible x, y,
cote] en mètres Lambert Manche et au-dessus du niveau moyen.
"""

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import pyogrio.raw
import rasterio
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES, RACINE
from outils.monde_s57 import gabarit
from outils.monde_s57.fonds import pente   # tête, pied et cote du pied d'une cale : le plan du MNT maître
from outils.monde_s57.squelette import PENTES   # CATSLC d'une cale

REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
COTE = REGION["tuiles"]["pas_m"]   # m : côté d'une tuile (§ 7.5.2)
# Blender à la version figée de la machine de référence (§ 7.11.2), dans _SIMU\outils\blender.
BLENDER = (next(p for p in RACINE.parents if (p / "outils" / "blender").is_dir()) / "outils" / "blender"
           / "blender-{}-windows-x64".format(tomllib.loads(
               (CONFIG / "machine_reference.toml").read_text(encoding="utf-8"))["outils"]["blender"]) / "blender.exe")

FORMAT = 1   # format des fichiers livrés (contrat du § 7.12.1), écrit dans chaque fichier JSON
ECART_MAX = 0.05   # m : concordance de position maître ↔ 3D (§ 7.10.1)
# ESTIME (choix de construction, sans effet sur ce qui est cartographié) :
RETRAIT_SOUS_DALLE = 0.5   # m : sous une plate-forme, le terrain reste au moins à cette distance sous la dalle, pour
                           # que deux surfaces ne se disputent pas le même plan ; toute valeur positive convient
ENFOUISSEMENT = 1.0        # m : un parement descend d'autant sous le sol le plus bas à son pied, pour qu'aucun jour
                           # n'apparaisse sous lui après simplification du terrain (dix fois sa tolérance de 0,1 m)
PAS_JOUR = 1.0             # m : pas du contrôle des jours le long du bord d'une dalle ; le plus court tronçon de
                           # quai du maître du Havre fait 20 m
# m : rayon du pieu d'un objet ponctuel, par classe ; le maître ne porte que sa position et sa cote. Duc-d'Albe : ordre
# de grandeur d'un monopieu tubulaire (2 à 4 m de diamètre). Amer support de feu : sans source, le rayon du sommet de
# la tourelle de la banque (banque_balisage.D_TOURELLE).
RAYONS = {"MORFAC": 1.5, "LNDMRK": 1.2}
# Ponton flottant, tracé au maître par son axe. Sans source : ordres de grandeur d'un ponton de plaisance.
LARGEUR_PONTON = 2.5       # m
FRANC_BORD_PONTON = 0.5    # m au-dessus de l'eau
TIRANT_PONTON = 0.5        # m sous l'eau : avec le franc-bord, 1 m d'épaisseur
# Drapeaux d'un placement de mobilier, en attendant ceux du catalogue de la banque (§ 7.9.4) : objet plein, qui
# renvoie un écho, posé d'aplomb.
DRAPEAUX = {"collision": True, "radar": True, "epouse_terrain": False}


def texte(contenu) -> bytes:
    return json.dumps(contenu, ensure_ascii=False, indent=1).encode("utf-8")


def balise(classe: str) -> bool:
    """Vrai pour une classe que porte balisage.json : bouée, balise, voyant, feu."""
    return classe[:3] in ("BOY", "BCN") or classe in ("LIGHTS", "TOPMAR")


def tetes_ducs(ducs: list[tuple]) -> dict[str, float]:
    """{id_monde: cote de la tête} des ducs-d'Albe donnés par (id_monde, x, y, CATMOR, x3d_hauteur ou None) : celle
    du maître. ESTIME quand il n'en a pas : celle du duc-d'Albe coté le plus proche, de même CATMOR d'abord (les
    ducs-d'Albe d'un même poste sont de même facture) ; aucun n'est coté : pas de cote, le pieu n'est pas construit."""
    cotes = [duc for duc in ducs if duc[4] is not None]
    return {i: h if h is not None else min(cotes, key=lambda c: (c[3] != categorie, np.hypot(c[1] - x, c[2] - y)))[4]
            for i, x, y, categorie, h in ducs if h is not None or cotes}


def lire_maitre(chemin: Path) -> dict[str, list[dict]]:
    """{couche: [objet]} : champs du gabarit et géométrie shapely de chaque objet ; un champ nul vaut None."""
    maitre = {}
    for couche in gabarit.COUCHES:
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=couche)
        # pyogrio rend en flottant une colonne qui contient des nuls : le nul y est NaN
        maitre[couche] = [dict(zip(meta["fields"], (None if isinstance(v, float) and v != v else v for v in ligne)),
                               geometry=g) for *ligne, g in zip(*valeurs, shapely.from_wkb(wkb))]
    return maitre


def cotes(maitre, couche: str) -> list[tuple]:
    """(objet, cote du dessus) des objets à dessus plat d'une couche : ceux qui ont x3d_hauteur, cales exclues."""
    return [(o, o["x3d_hauteur"]) for o in maitre[couche]
            if o["x3d_hauteur"] is not None and o.get("CATSLC") not in PENTES]


def pentes(maitre) -> dict:
    """{id_monde: (tête, pied, cote du pied)} des cales du maître."""
    terres = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    return {o["id_monde"]: pente(o, terres) for o in maitre["SLCONS_A"] if o["CATSLC"] in PENTES}


def plateformes(maitre) -> list[tuple]:
    """(surface, cote sous laquelle passe le terrain) des plates-formes du maître : leur dessus, le pied d'une cale."""
    cales = pentes(maitre)
    return ([(o["geometry"], haut) for couche in ("LNDARE_A", "SLCONS_A") for o, haut in cotes(maitre, couche)]
            + [(o["geometry"], cales[o["id_monde"]][2]) for o in maitre["SLCONS_A"] if o["id_monde"] in cales])


def ouvrages(maitre, pm95: float) -> list[tuple]:
    """Pièces à construire : (id_monde, catégorie, cote du dessus, géométrie, matière). Une surface donne une dalle à
    plat à cette cote (en plan incliné depuis cette cote pour une cale), une ligne un parement vertical de cette cote
    jusqu'au fond, un point un pieu (§ 7.8.4). La matière d'un parement est la surface qu'il retient : sa face
    regarde de l'autre côté. Catégorie « flottant » : cotes comptées depuis la flottaison."""
    pieces = []

    def massif(o, categorie, haut, contour=None):
        contour = o["geometry"].boundary if contour is None else contour
        pieces.append((o["id_monde"], categorie, haut, o["geometry"], None))
        if not contour.is_empty:   # vide : terre-plein bordé partout de quais et de digues
            pieces.append((o["id_monde"], categorie, haut, contour, o["geometry"]))

    digues = [o["geometry"] for o, _ in cotes(maitre, "SLCONS_A")]
    bords = [(o["geometry"], h) for o, h in cotes(maitre, "SLCONS_L")] + [
        (o["geometry"].boundary, h) for o, h in cotes(maitre, "SLCONS_A")]
    terres = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    for o, haut in cotes(maitre, "SLCONS_A"):   # jetée, digue : dessus et parements tout autour
        massif(o, "ouvrage", haut)
    for o in maitre["SLCONS_A"]:        # cale : plan incliné et flancs tout autour
        if o["CATSLC"] in PENTES:
            massif(o, "ouvrage", o["x3d_hauteur"])
    for o, haut in cotes(maitre, "SLCONS_L"):   # quai : parement de la terre qu'il borde
        pieces.append((o["id_monde"], "ouvrage", haut, o["geometry"], terres))
    # terre-plein : dalle, et parement là où ni quai ni digue ne le borde déjà à sa cote ou plus haut ; sous un quai
    # ou une digue plus bas que lui, son propre parement ferme le jour entre les deux cotes
    for o, haut in cotes(maitre, "LNDARE_A"):
        if not o["geometry"].covered_by(shapely.union_all(digues)):   # la terre d'une digue : déjà construite
            massif(o, "ouvrage", haut, o["geometry"].boundary.difference(
                shapely.union_all([g for g, h in bords if h >= haut])))
    ducs = tetes_ducs([(o["id_monde"], o["geometry"].x, o["geometry"].y, o["CATMOR"], o["x3d_hauteur"])
                       for o in maitre["MORFAC_P"]])
    for o in maitre["MORFAC_P"]:        # duc-d'Albe, sauf s'il vient de la banque
        if o["x3d_modele"] is None and o["id_monde"] in ducs:
            pieces.append((o["id_monde"], "ouvrage", ducs[o["id_monde"]], o["geometry"], None))
    for o in maitre["BUISGL_A"]:        # bâti extrudé : HEIGHT est la hauteur du sommet sur la PM du coefficient 95
        if o["HEIGHT"] is not None:
            massif(o, "bati", o["HEIGHT"] + pm95)
    for o in maitre["LNDMRK_P"]:        # amer sans modèle de la banque (support de feu) : fût du sol à son sommet
        if o["x3d_modele"] is None and o["HEIGHT"] is not None:
            pieces.append((o["id_monde"], "bati", o["HEIGHT"] + pm95, o["geometry"], None))
    for o in maitre["PONTON_L"]:        # ponton : son axe élargi, bouts droits et angles coupés
        massif(o | {"geometry": o["geometry"].buffer(LARGEUR_PONTON / 2, cap_style="flat", join_style="bevel")},
               "flottant", FRANC_BORD_PONTON)
    return pieces


def placements(maitre) -> list[dict]:
    """Objets ponctuels à modèle de la banque, hors balisage : position monde, modèle, référence de cote. L'objet
    posé sur un support qui a une cote de dessus la prend (cote absolue) ; sinon il est posé sur le sol."""
    par_id = {o["id_monde"]: o for objets in maitre.values() for o in objets}
    poses = []
    for couche, objets in maitre.items():
        for o in objets if couche.endswith("_P") and not balise(couche[:6]) else ():
            if o["x3d_modele"] is not None:
                dessus = par_id.get(o["id_support"], {}).get("x3d_hauteur")
                # rotation : cap grille vers lequel regarde la façade (§ 7.9.3), 0 faute de champ dans le maître
                poses.append({"id_monde": o["id_monde"], "modele": o["x3d_modele"],
                              "position": [o["geometry"].x, o["geometry"].y], "rotation_deg": 0.0,
                              "reference_cote": "sol" if dessus is None else "absolue", "cote": dessus or 0.0,
                              **DRAPEAUX})
    return poses


def sol(z: np.ndarray, pas: float, x0: float, y0: float, surfaces: list[tuple]) -> np.ndarray:
    """Mailles du terrain 3D (ligne 0 au Sud) : celles du MNT, sauf sous une plate-forme, où elles prennent la cote
    de la maille libre la plus proche, plafonnée sous la dalle."""
    X, Y = np.meshgrid(x0 + pas * (np.arange(z.shape[1]) + 0.5), y0 + pas * (np.arange(z.shape[0]) + 0.5))
    libre = ~shapely.contains_xy(shapely.union_all([g for g, _ in surfaces]), X, Y)
    arbre, mailles = shapely.STRtree(shapely.points(X[libre], Y[libre])), z.copy()
    for surface, haut in surfaces:
        ici = shapely.contains_xy(surface, X, Y)
        proches = arbre.nearest(shapely.points(X[ici], Y[ici]))
        mailles[ici] = np.minimum(z[libre][proches], haut - RETRAIT_SOUS_DALLE)
    return mailles


def aux_noeuds(mailles: np.ndarray) -> np.ndarray:
    """Cotes aux coins des mailles : moyenne des quatre mailles voisines. Calculées sur toute la zone, donc
    identiques au bord commun de deux tuiles ; au bord de la zone, la maille du bord se prolonge."""
    bord = np.pad(mailles, 1, mode="edge")
    return (bord[:-1, :-1] + bord[1:, :-1] + bord[:-1, 1:] + bord[1:, 1:]) / 4


def fond(noeuds: np.ndarray, pas: float, x0: float, y0: float, geometrie) -> float:
    """Cote où s'arrête un parement : le sol le plus bas à moins d'une maille et demie, moins l'enfouissement."""
    x_min, y_min, x_max, y_max = geometrie.bounds
    c = slice(max(int((x_min - x0) / pas) - 1, 0), int((x_max - x0) / pas) + 3)
    l = slice(max(int((y_min - y0) / pas) - 1, 0), int((y_max - y0) / pas) + 3)
    X, Y = np.meshgrid(x0 + pas * np.arange(noeuds.shape[1])[c], y0 + pas * np.arange(noeuds.shape[0])[l])
    return float(noeuds[l, c][shapely.dwithin(shapely.points(X, Y), geometrie, 1.5 * pas)].min()) - ENFOUISSEMENT


def cote_dessus(haut: float, pente, x, y):
    """Cote du dessus d'une pièce en (x, y) : `haut`, ou pour une cale le plan incliné de sa tête, à `haut`, à son
    pied (pente = tête, pied, cote du pied : celle du MNT maître, outils/monde_s57/fonds.py)."""
    if pente is None:
        return haut + 0 * x
    tete, pied, bas = pente
    t = ((x - tete[0]) * (pied - tete)[0] + (y - tete[1]) * (pied - tete)[1]) / ((pied - tete) ** 2).sum()
    return haut + np.clip(t, 0.0, 1.0) * (bas - haut)


def pieces_cotees(maitre, fiche: dict, z: np.ndarray, pas: float, x0: float, y0: float) -> tuple:
    """Nœuds du terrain 3D et pièces à construire, chacune suivie de la cote où elle s'arrête : un ouvrage descend
    jusqu'au terrain 3D ; le bâti, posé sur les plates-formes, jusqu'au sol du MNT maître ; un flottant, jusqu'à
    son tirant d'eau."""
    noeuds, sol_maitre = aux_noeuds(sol(z, pas, x0, y0, plateformes(maitre))), aux_noeuds(z)
    return noeuds, [(*piece, -TIRANT_PONTON if piece[1] == "flottant" else
                     fond(sol_maitre if piece[1] == "bati" else noeuds, pas, x0, y0, piece[3]))
                    for piece in ouvrages(maitre, fiche["niveaux"]["pm95"])]


def jours(pieces: list[tuple], pentes: dict, noeuds: np.ndarray, pas: float, x0: float, y0: float) -> list[str]:
    """Jours au bord des dalles, un texte par dalle et par cause. Tous les PAS_JOUR le long du bord de chaque dalle :
    ce qui la jouxte au-dehors (une autre dalle, sinon le terrain 3D, au plus bas des quatre nœuds de la maille) est
    aussi haut qu'elle, ou bien un parement posé sur ce bord va du dessus de la dalle jusqu'à ce plancher. Les
    flottants, cotés depuis l'eau, n'y entrent pas."""
    pieces = [piece for piece in pieces if piece[1] != "flottant"]
    dalles = [(i, h, g) for i, _, h, g, matiere, _ in pieces if matiere is None and g.geom_type == "Polygon"]
    murs = [(i, h, bas, g) for i, _, h, g, matiere, bas in pieces if matiere is not None]
    arbre_dalles, arbre_murs = shapely.STRtree([d[2] for d in dalles]), shapely.STRtree([m[3] for m in murs])
    trouves = {}
    for id_monde, haut, surface in dalles:
        c = shapely.get_coordinates(shapely.get_parts(shapely.segmentize(surface.boundary, PAS_JOUR)))
        a, b = c[:-1], c[1:]
        garde = np.hypot(*(b - a).T) > 1e-6   # d'un anneau au suivant, et sommets doubles
        p, n = (a + b)[garde] / 2, (0.05 * (b - a)[:, ::-1] * (1, -1) / np.hypot(*(b - a).T)[:, None])[garde]
        dehors = np.where(shapely.contains_xy(surface, *(p + n).T)[:, None], p - n, p + n)   # à 5 cm du bord
        for (x, y), (xd, yd) in zip(p, dehors):
            dessus = float(cote_dessus(haut, pentes.get(id_monde), x, y))
            voisines = [dalles[k] for k in arbre_dalles.query(shapely.Point(xd, yd), predicate="intersects")]
            l, k = int((yd - y0) / pas), int((xd - x0) / pas)
            plancher = max((float(cote_dessus(h, pentes.get(i), xd, yd)) for i, h, _ in voisines),
                           default=float(noeuds[l:l + 2, k:k + 2].min()))
            if plancher >= dessus - 1e-3:
                continue
            ici = [murs[k] for k in arbre_murs.query(shapely.Point(x, y), predicate="dwithin", distance=0.01)]
            hauts = {i: float(cote_dessus(h, pentes.get(i), x, y)) for i, h, bas, _ in ici if bas <= plancher}
            if max(hauts.values(), default=plancher) < dessus - 1e-3:
                cause = max(hauts, key=hauts.get, default="aucun parement")
                trouves.setdefault((id_monde, cause), []).append((dessus - hauts.get(cause, plancher), x, y))
    return [f"{id_monde} sur {len(cas) * PAS_JOUR:.0f} m, jour de {max(cas)[0]:.2f} m au plus vers "
            f"({max(cas)[1]:.0f} ; {max(cas)[2]:.0f}), {cause}" for (id_monde, cause), cas in sorted(trouves.items())]


def morceaux(geometrie, matiere, i: int, j: int) -> list:
    """Parties simples de la géométrie dans la tuile (i, j), en coordonnées locales à son coin sud-ouest. Un point
    appartient à la tuile de ses indices ; un simple contact d'une ligne ou d'une surface avec le bord ne compte pas.
    Une ligne est parcourue matière à droite : Blender tourne la face du parement vers la gauche.
    shortcut: une ligne posée exactement sur un bord de tuile sort dans les deux tuiles ; à traiter si un maître en a.
    """
    origine, dimension = np.array([i * COTE, j * COTE]), shapely.get_dimensions(geometrie)
    if dimension == 0:
        parties = [geometrie] if (geometrie.x // COTE, geometrie.y // COTE) == (i, j) else []
    else:
        coupe = shapely.intersection(geometrie, shapely.box(*origine, *(origine + COTE)))
        parties = [p for p in shapely.get_parts(shapely.get_parts(coupe))
                   if shapely.get_dimensions(p) == dimension and not p.is_empty]
    for k, partie in enumerate(parties if dimension == 1 else ()):
        a, b = shapely.get_coordinates(partie)[:2]
        droite = (a + b) / 2 + 0.01 * np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a))   # à 1 cm de la ligne
        if not shapely.contains_xy(matiere, *droite):
            parties[k] = partie.reverse()
    return [shapely.transform(p, lambda xy: xy - origine) for p in parties]


def decouper(zone: str, fiche: dict, maitre: dict, z: np.ndarray, pas: float, x0: float, y0: float) -> dict:
    """Premier temps : écrit pour chaque tuile qui a une 3D sa grille d'altitude, ses placements et les entrées de
    Blender ; rend la description de la zone passée à Blender, dont les tuiles telles que les liste l'index."""
    intermediaire, sortie = BUILD / "monde_3d" / zone, BUILD / "godot" / "tuiles"
    for dossier in (intermediaire, sortie):
        shutil.rmtree(dossier, ignore_errors=True)
    zh, n = fiche["niveaux"]["zh"], round(COTE / pas)
    noeuds, pieces = pieces_cotees(maitre, fiche, z, pas, x0, y0)
    marges = np.pad(noeuds, 1, mode="edge")   # un rang de nœuds de plus autour de chaque tuile, pour ses normales
    poses, tuiles, cales = placements(maitre), [], pentes(maitre)

    def en_pente(morceau, id_monde, haut, i, j):
        """Morceau d'une cale : chaque sommet reçoit sa cote sur le plan incliné (coordonnées à trois composantes)."""
        if id_monde not in cales:
            return morceau
        return shapely.transform(shapely.force_3d(morceau), lambda p: np.column_stack([p[:, :2], cote_dessus(
            haut, cales[id_monde], p[:, 0] + i * COTE, p[:, 1] + j * COTE)]), include_z=True)

    for i in range(int(x0 // COTE), int(x0 // COTE) + z.shape[1] // n):
        for j in range(int(y0 // COTE), int(y0 // COTE) + z.shape[0] // n):
            l, c = round((j * COTE - y0) / pas), round((i * COTE - x0) / pas)
            terrain = marges[l:l + n + 3, c:c + n + 3]
            entites = [{"type": "Feature",
                        "geometry": json.loads(shapely.to_geojson(en_pente(morceau, id_monde, haut, i, j))),
                        "properties": {"id_monde": id_monde, "categorie": categorie, "haut": haut, "bas": bas,
                                       **({"rayon": RAYONS[id_monde.split("-")[1]]}
                                          if morceau.geom_type == "Point" else {})}}
                       for id_monde, categorie, haut, geometrie, matiere, bas in pieces
                       for morceau in morceaux(geometrie, matiere, i, j)]
            mobilier = [{**p, "position": [p["position"][0] - i * COTE, p["position"][1] - j * COTE]}
                        for p in poses if (p["position"][0] // COTE, p["position"][1] // COTE) == (i, j)]
            if terrain[1:-1, 1:-1].max() < zh and not entites and not mobilier:
                continue   # entièrement sous le zéro hydrographique et sans ouvrage : pas de 3D (§ 7.5.2)
            entrees = {"sol.bin": terrain.astype("<f4").tobytes(),
                       "maitre.geojson": texte({"type": "FeatureCollection", "features": entites})}
            fichiers = {"altitude.bin": z[l:l + n, c:c + n].astype("<f4").tobytes(),
                        "altitude.json": texte({
                            "format": FORMAT, "fichier": "altitude.bin", "type": "float32", "boutisme": "petit",
                            "colonnes": n, "lignes": n, "pas_m": pas, "origine": {"x": i * COTE, "y": j * COTE},
                            "calage": "centre_de_maille", "ordre_lignes": "sud_vers_nord", "unite": "m",
                            "reference": "niveau moyen"})}
            if mobilier:
                fichiers["mobilier.json"] = texte({"format": FORMAT, "placements": mobilier})
            nom = f"{i}_{j}"
            for dossier, contenus in ((intermediaire / nom, entrees), (sortie / str(COTE) / nom, fichiers)):
                dossier.mkdir(parents=True)
                for fichier, contenu in contenus.items():
                    (dossier / fichier).write_bytes(contenu)
            tuiles.append({"i": i, "j": j, "dossier": f"{COTE}/{nom}", "source": "base" if zone == "base" else "patch",
                           "fichiers": sorted({*fichiers, "terrain.glb", *(
                               "flottants.glb" if e["properties"]["categorie"] == "flottant" else "ouvrages.glb"
                               for e in entites)})})

    # Vue oblique de contrôle : vers le centre des ouvrages, depuis le large (côté du barycentre des mailles sous le
    # zéro hydrographique), à 1,2 fois la diagonale de leur emprise ; sans ouvrage, toute la zone. ESTIME (cadrage).
    emprise = [x0, y0, x0 + pas * z.shape[1], y0 + pas * z.shape[0]]
    x_min, y_min, x_max, y_max = shapely.total_bounds([piece[3] for piece in pieces if piece[1] == "ouvrage"]
                                                      or [shapely.box(*emprise)])
    cible = np.array([(x_min + x_max) / 2, (y_min + y_max) / 2])
    l, c = np.nonzero(z < zh)
    large = np.array([x0 + pas * (c.mean() + 0.5), y0 + pas * (l.mean() + 0.5)]) - cible
    description = {"sortie": str(sortie / str(COTE)), "apercus": str(BUILD / "apercus" / zone), "cote_m": COTE,
                   "pas_m": pas, "zh": zh, "emprise": emprise,
                   "tuiles": tuiles, "vues": fiche.get("vues_3d", {}),
                   "vue": {"cible": cible.tolist(), "large": (large / np.hypot(*large)).tolist(),
                           "recul": 1.2 * float(np.hypot(x_max - x_min, y_max - y_min))}}
    (intermediaire / "zone.json").write_bytes(texte(description))
    return description


def lire_glb(chemin: Path) -> tuple[dict[str, np.ndarray], int]:
    """Relit un .glb : positions (Est, Nord, haut) des sommets de chaque nœud à maillage, dans le repère de la tuile,
    et nombre de triangles. glTF est « +Y up » : X = Est, Y = haut, −Z = Nord (§ 7.3.3)."""
    octets = chemin.read_bytes()
    magie, _, longueur, taille_json = struct.unpack_from("<4sIII", octets)
    assert magie == b"glTF" and longueur == len(octets), f"{chemin} : pas un .glb entier"
    gltf, binaire = json.loads(octets[20:20 + taille_json]), octets[20 + taille_json + 8:]

    def tableau(indice, type_):
        acces = gltf["accessors"][indice]
        vue = gltf["bufferViews"][acces["bufferView"]]
        assert "byteStride" not in vue, f"{chemin} : tampon entrelacé"
        return np.frombuffer(binaire, type_, acces["count"] * (3 if acces["type"] == "VEC3" else 1),
                             vue.get("byteOffset", 0) + acces.get("byteOffset", 0))

    noeuds = {}
    for noeud in gltf["nodes"]:
        assert not {"translation", "rotation", "scale", "matrix"} & set(noeud), f"{chemin} : {noeud['name']} déplacé"
        if "mesh" in noeud:
            p = np.concatenate([tableau(primitive["attributes"]["POSITION"], "<f4").reshape(-1, 3)
                                for primitive in gltf["meshes"][noeud["mesh"]]["primitives"]])
            noeuds[noeud["name"]] = np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]).astype(float)
    triangles = sum(gltf["accessors"][primitive["indices"]]["count"] // 3
                    for maillage in gltf["meshes"] for primitive in maillage["primitives"])
    return noeuds, triangles


def controler(zone: str, fiche: dict, maitre: dict) -> None:
    """Relit les fichiers produits et arrête à la première anomalie (§ 7.10.1 pour ce qui touche la 3D)."""
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    racine = BUILD / "godot"
    monde = json.loads((racine / "monde.json").read_text(encoding="utf-8"))
    tuiles = {(t["i"], t["j"]): t for t in json.loads(
        (racine / "tuiles" / "index.json").read_text(encoding="utf-8"))["niveaux"][str(COTE)]}
    dossiers = {cle: racine / "tuiles" / t["dossier"] for cle, t in tuiles.items()}
    ok({p.name for p in (racine / "tuiles" / str(COTE)).iterdir()} == {f"{i}_{j}" for i, j in tuiles}
       and all({p.name for p in dossiers[cle].iterdir()} == set(t["fichiers"]) for cle, t in tuiles.items())
       and monde["emprise"] == fiche["emprise"] and monde["niveaux"]["zh"] == fiche["niveaux"]["zh"],
       f"index cohérent avec les fichiers : {len(tuiles)} tuiles de {COTE} m, monde.json à l'emprise de la fiche")

    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as mnt:
        z, egales = mnt.read(1), True
        for cle, dossier in dossiers.items():
            e = json.loads((dossier / "altitude.json").read_text(encoding="utf-8"))
            grille = np.fromfile(dossier / e["fichier"], "<f4").reshape(e["lignes"], e["colonnes"])
            l, c = mnt.index(e["origine"]["x"], e["origine"]["y"] + e["lignes"] * e["pas_m"])   # coin nord-ouest
            egales &= ((e["origine"]["x"], e["origine"]["y"]) == (cle[0] * COTE, cle[1] * COTE)
                       and e["ordre_lignes"] == "sud_vers_nord"
                       and np.array_equal(grille[::-1], z[l:l + e["lignes"], c:c + e["colonnes"]]))
    ok(egales, "grille d'altitude de chaque tuile égale au MNT maître, à sa place")

    def bord(sommets, axe, valeur):
        """Sommets du bord d'une tuile (coordonnée le long du bord, cote), uniques au millimètre et triés."""
        return np.unique(np.round(sommets[np.abs(sommets[:, axe] - valeur) < 1e-3][:, [1 - axe, 2]], 3), axis=0)

    def memes(a, b):
        return a.shape == b.shape and np.abs(a - b).max() < 2e-3

    terrains, poids = {}, {}
    for cle, dossier in dossiers.items():
        noeuds, triangles = lire_glb(dossier / "terrain.glb")
        (terrains[cle],), poids[cle] = noeuds.values(), [triangles, 0]
    ok(all((s[:, :2] >= -1e-3).all() and (s[:, :2] <= COTE + 1e-3).all() for s in terrains.values()),
       "terrain de chaque tuile dans son carré")
    voisines = [(a, b, axe) for a in terrains for axe, b in enumerate(((a[0] + 1, a[1]), (a[0], a[1] + 1)))
                if b in terrains]
    ok(voisines and all(memes(bord(terrains[a], axe, COTE), bord(terrains[b], axe, 0.0)) for a, b, axe in voisines),
       f"sommets de bord du terrain identiques entre tuiles voisines ({len(voisines)} bords communs)")

    # Ouvrages : chaque sommet sur un sommet du maître, ou sur la coupe d'une tuile et alors sur l'objet ; chaque
    # sommet du maître retrouvé ; dessus à sa cote. Un pieu se juge à son axe.
    # Un ponton se juge à son bord, à une demi-largeur de son axe (en deçà sur une coupe).
    par_id = {o["id_monde"]: o["geometry"] for objets in maitre.values() for o in objets}
    attendus = {id_monde: haut for id_monde, _, haut, _, _ in ouvrages(maitre, fiche["niveaux"]["pm95"])}
    vus, dans_carre, ecart, ecart_cote, fichiers = {}, True, 0.0, 0.0, {}
    for (i, j), dossier in dossiers.items():
        for fichier in ("ouvrages.glb", "flottants.glb"):
            if not (dossier / fichier).exists():
                continue
            noeuds, triangles = lire_glb(dossier / fichier)
            poids[i, j][1] += triangles
            for nom, sommets in noeuds.items():
                id_monde, local = nom.removesuffix("-colonly"), sommets[:, :2]
                geometrie, monde_xy = par_id[id_monde], sommets[:, :2] + (i * COTE, j * COTE)
                marge = 1e-3 + (RAYONS[id_monde.split("-")[1]] if geometrie.geom_type == "Point" else 0.0)
                dans_carre &= (local >= -marge).all() and (local <= COTE + marge).all()
                ecart_cote = max(ecart_cote, abs(sommets[:, 2].max() - attendus[id_monde]))
                vus.setdefault(id_monde, []).append(monde_xy)
                fichiers.setdefault(id_monde, set()).add(fichier)
                if geometrie.geom_type == "Point":
                    axe = np.unique(np.round(monde_xy, 4), axis=0).mean(axis=0)
                    ecart = max(ecart, float(np.hypot(*(axe - (geometrie.x, geometrie.y)))))
                    continue
                points = shapely.points(monde_xy)
                coupe = (np.abs(local) < 1e-3).any(axis=1) | (np.abs(local - COTE) < 1e-3).any(axis=1)
                if fichier == "flottants.glb":
                    au_bord = shapely.distance(points, geometrie) - LARGEUR_PONTON / 2
                    ecart = max(ecart, np.where(coupe, np.maximum(au_bord, 0.0), np.abs(au_bord)).max())
                else:
                    ecart = max(ecart, np.where(coupe, shapely.distance(points, geometrie), shapely.distance(
                        points, shapely.multipoints(shapely.get_coordinates(geometrie)))).max())
    for id_monde, paquets in vus.items():
        if par_id[id_monde].geom_type != "Point":
            ecart = max(ecart, shapely.distance(shapely.points(shapely.get_coordinates(par_id[id_monde])),
                                                shapely.multipoints(np.concatenate(paquets))).max()
                        - (LARGEUR_PONTON / 2 if "flottants.glb" in fichiers[id_monde] else 0.0))
    flottants = {id_monde for id_monde, categorie, *_ in ouvrages(maitre, fiche["niveaux"]["pm95"])
                 if categorie == "flottant"}
    ok(dans_carre, "ouvrages de chaque tuile dans son carré")
    ok(set(attendus) == set(vus) and ecart < ECART_MAX
       and all((fichiers[i] == {"flottants.glb"}) == (i in flottants) for i in vus),
       f"{len(attendus)} ouvrages, nommés par leur id_monde, à leur position du maître : écart max "
       f"{ecart * 1000:.2f} mm ; {len(flottants)} flottants à part, bord à {LARGEUR_PONTON / 2:g} m de leur axe")
    ok(ecart_cote < 1e-3, f"dessus de chaque ouvrage à sa cote (x3d_hauteur, HEIGHT du bâti et des amers, tête "
                          f"ESTIME d'un duc-d'Albe non coté, franc-bord d'un ponton) : écart max "
                          f"{ecart_cote * 1000:.3f} mm")
    # Jours : sur les pièces passées à Blender (leurs positions et leurs dessus viennent d'être relus dans les .glb).
    noeuds, pieces = pieces_cotees(maitre, fiche, z[::-1], mnt.res[0], *mnt.bounds[:2])
    ouverts = jours(pieces, pentes(maitre), noeuds, mnt.res[0], *mnt.bounds[:2])
    ok(not ouverts, "aucun jour au bord d'une dalle (voisin aussi haut, ou parement jusqu'à lui)"
       + "".join("\n    " + cas for cas in ouverts))

    print(f"  monde {monde['version']} ; tuile : version, triangles du terrain et des ouvrages, octets par fichier")
    for cle, t in sorted(tuiles.items()):
        tailles = ", ".join(f"{f} {(dossiers[cle] / f).stat().st_size}" for f in t["fichiers"])
        print(f"    {cle[0]}_{cle[1]} : {t['version']}, {poids[cle][0]} + {poids[cle][1]} triangles ; {tailles}")
    total = sum(f.stat().st_size for f in (racine / "tuiles").rglob("*") if f.is_file())
    print(f"  total : {sum(a for a, _ in poids.values())} + {sum(b for _, b in poids.values())} triangles, "
          f"{total} octets")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Génère la 3D d'une zone depuis son maître.")
    arguments.add_argument("--zone", required=True, help="nom de la zone : config/zones/<zone>.toml, maitres/<zone>/")
    zone = arguments.parse_args().zone
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    maitre = lire_maitre(MAITRES / zone / "maitre.gpkg")
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as mnt:
        z, pas, (x0, y0, x1, y1) = mnt.read(1)[::-1], mnt.res[0], mnt.bounds   # ligne 0 au Sud
    # shortcut: sans base pour compléter une tuile entamée, le MNT d'une zone doit couvrir des tuiles entières ;
    # à lever quand le patch remplacera la base dans les données (§ 7.5.1)
    if COTE % pas or any(b % COTE for b in (x0, y0, x1, y1)):
        raise SystemExit(f"MNT de {zone} : emprise et pas à caler sur la grille de tuiles de {COTE} m")

    tuiles = decouper(zone, fiche, maitre, z, pas, x0, y0)["tuiles"]
    print(f"Découpe de {zone} : {len(tuiles)} tuiles à construire")
    sans_cote = ({o["id_monde"] for couche in ("SLCONS_L", "SLCONS_A", "BUISGL_A") for o in maitre[couche]}
                 - {piece[0] for piece in ouvrages(maitre, fiche["niveaux"]["pm95"])})
    if sans_cote:
        print(f"  non construits, sans x3d_hauteur (ouvrage) ou HEIGHT (bâti) : {', '.join(sorted(sans_cote))}")
    estimes = sorted(o["id_monde"] for o in maitre["MORFAC_P"] if o["x3d_hauteur"] is None)
    if estimes:
        print(f"  ducs-d'Albe sans cote au maître, tête ESTIME à celle du plus proche coté : {', '.join(estimes)}")

    blender = subprocess.run(
        [str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
         "--python", str(Path(__file__).with_name("construire_blender.py")), "--",
         str(BUILD / "monde_3d" / zone / "zone.json")], capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    print("Construction par Blender :")
    print("\n".join("  " + ligne[3:] for ligne in blender.stdout.splitlines() if ligne.startswith(">> ")))

    # Version d'une tuile : empreinte de ses fichiers ; version du monde : empreinte de l'index. Deux générations
    # du même maître par le même outillage donnent les mêmes octets, donc les mêmes versions.
    racine = BUILD / "godot"
    for tuile in tuiles:
        contenu = b"".join((racine / "tuiles" / tuile["dossier"] / f).read_bytes() for f in tuile["fichiers"])
        tuile["version"] = hashlib.sha256(contenu).hexdigest()[:12]
    index = texte({"format": FORMAT, "niveaux": {str(COTE): tuiles}})
    (racine / "tuiles" / "index.json").write_bytes(index)
    (racine / "monde.json").write_bytes(texte({
        "format": FORMAT, "zone": fiche["zone"]["code"], "nom": fiche["zone"]["nom"],
        "version": hashlib.sha256(index).hexdigest()[:12], "projection": REGION["projection"],
        "emprise": fiche["emprise"], "niveaux": {"reference": "niveau moyen", **fiche["niveaux"]},
        "tuiles": {"index": "tuiles/index.json", "niveaux_m": [COTE]}}))
    print(f"Contrôle des fichiers de {BUILD / 'godot'} :")
    controler(zone, fiche, maitre)


if __name__ == "__main__":
    main()
