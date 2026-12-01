# ETDEL © 2026 — banque 3D, amers de Seine aval modélisés de zéro : pylône de Radicatel en treillis, clocher de Quillebeuf
"""Deux remarquables de la question 79 (docs/30_monde.md), écrits dans la banque :

    python -m outils.monde_3d.banque_amers_seine_aval

banque/remarquables/<nom>.glb et <nom>.json (fiche lue par outils/monde_s57/terre.py), entrées du catalogue, puis une
planche par modèle : _SIMU/captures/monde_tuiles/banque_<nom>.png (vues de banque_remarquables_neufs_blender.py).
- pylone_radicatel : pylône électrique en treillis (SHOM FR000010179300003, RPJ-LNDMRK-0003), quatre pieds et quatre
  faces ajourées (montants d'angle, traverses, croix de Saint-André), sa grande console, sans isolateurs ; origine au point du
  SHOM, le treillis décalé dans le modèle au centre de ses pieds (journal monde_seine_aval_chiffrage_defauts, défaut c).
- clocher_quillebeuf : tour carrée et sa pyramide, au point du clocher de la BD TOPO ; la nef reste au bâti du maître
  (toit à pans posé par la fiche, écart volontaire d'ETDEL du 29/11/2026).
Géométrie, images et glTF réemployés : banque_remarquables_seine (tronc, dessin du treillis, lecture de la BD TOPO),
banque_remarquables_neufs (pans, cone, coller, ajouter_collision), bati.glb.
"""

import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import rasterio.warp
import shapely
from PIL import Image

from outils.chemins import BANQUE, BUILD, SOURCES
from outils.monde_3d import banque_remarquables_neufs as neufs
from outils.monde_3d import banque_remarquables_seine as seine
from outils.monde_3d import bati, generer
from outils.monde_3d.banque_balisage import PALETTE, lire_glb
from outils.monde_3d.banque_remarquables import video
from outils.monde_s57 import squelette
from pytheas.commun import geo

DOSSIER = BANQUE / "remarquables"
CATALOGUE = BANQUE / "catalogue.json"
PLANCHES = neufs.PLANCHES.parent / "monde_tuiles"
GENERATEUR = "ETDEL, outils/monde_3d/banque_amers_seine_aval.py"
TELE = SOURCES / "telechargements"
JUPE_M = neufs.JUPE_M

# --- Pylône de Radicatel. Point du SHOM (Balisage maritime 20260617, PYLONS FR000010179300003, CATPYL 1), WGS84.
PYLONE_SHOM = (49.48731, 0.48574)
# Pieds SO et SE, Lambert-93 : mesure sur la BD ORTHO 20 cm (dalle 517600_6934800 de ign_bd_ortho_seine_aval, prise de
# vue du 30/06/2025), pied lu au pixel (0,2 m) là où le montant blanc touche le sol. Seuls ces deux pieds se voient ; ils
# donnent l'orientation des faces (67,4° grille Lambert Manche).
PIEDS_L93 = ((517774.89, 6934864.73), (517797.59, 6934872.73))
# Centre des quatre pieds et côté : journal monde_seine_aval_pylone (BD ORTHO 20 cm, pieds SE et SO), fiche seine_aval
# ([terre.amers."FR000010179300003"]) : 631 772,1 / 472 368,3 Lambert Manche, 23,6 m. Recoupement par PIEDS_L93 : centre à
# 0,4 m, côté 24,05 m.
CENTRE_PIEDS, COTE_PIEDS = (631772.1, 472368.3), 23.6
STRUCTURE = 130.0   # m : ESTIME par l'ombre (71,4 m, soleil à 61,3°), même fiche, plage de lecture 124 à 133 m
# Fût tronconique, du carré des pieds à la tête de demi-côté seine.TREILLIS[1] (1,5 m, ESTIME des torchères), en
# tronçons dont le panneau (deux croix par image) est à peu près carré : étage de l'image = 2 × largeur moyenne du
# tronçon. Couleurs : blanc en bas, rouge en haut, à ROUGE m : ESTIME, BD ORTHO 20 cm (montants blancs au pied, rouges en
# tête et à la grande console ; la limite n'est pas mesurable, la vue est oblique) et ombre portée, où la grande console
# tombe à 43 m du pied, soit 78 m de haut. Teintes : rouge et blanc de la palette du balisage (RAL 3028, 9016).
ROUGE = 78.0
TRONCONS = (0.0, 30.0, 55.0, ROUGE, 104.0, STRUCTURE)   # m : ESTIME, coupes du fût (largeur moyenne de 21 à 4 m)
# Grande console, rouge, une seule (consoles hautes et isolateurs omis). ESTIME :
# - envergure 42 m : longueur lue sur la BD ORTHO 20 cm (même dalle), de bout en bout de la console vue en oblique ; un
#   segment horizontal est déplacé tout entier du même dépôt de relief, sa longueur est gardée (à ±2 m, bouts flous) ;
# - hauteur ROUGE (78 m) : son ombre portée, à 43 m du pied le long de l'ombre (71,4 m pour 130 m) ; plage de lecture 61 à
#   78 m, l'ombre se mêle à celle du fût ; le LiDAR HD à 0,5 m (ign_lidar_hd_seine_aval_pylone) n'en voit rien ;
# - parallèle à un côté du fût (relevé sur l'ortho : 75,6° Lambert-93 contre 67,4° pour les faces, écart d'oblique) ;
# - section carrée de 3 m (deux tiers de la largeur du fût à cette hauteur, ESTIME sans mesure), treillis à panneaux carrés.
CONSOLE = {"envergure": 42.0, "hauteur": ROUGE, "section": 3.0}


def poutre(centre, longueur: float, z: float, section: float, materiau: str) -> dict:
    """Poutre en treillis horizontale le long de X (console) : quatre faces de `longueur`, section carrée, {matériau :
    maillage} ; une image par face en travers, un motif tous les `etage_m` (FACADES) en long."""
    x0, x1 = centre[0] - longueur / 2, centre[0] + longueur / 2
    y0, y1, z0, z1 = centre[1] - section / 2, centre[1] + section / 2, z - section / 2, z + section / 2
    faces = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)),
             ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))]
    pos = np.array(faces, float)
    n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 3] - pos[:, 0])
    n = np.repeat(n / np.linalg.norm(n, axis=1, keepdims=True), 4, axis=0)
    v = -longueur / seine.FACADES[materiau]["etage_m"]
    uv = np.tile([(0.0, 0.0), (0.0, v), (1.0, v), (1.0, 0.0)], (4, 1)).astype(float)
    tris = (4 * np.arange(4)[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3)
    return {materiau: (pos.reshape(-1, 3), n, uv, tris)}


def demi(z: float) -> float:
    """Demi-côté du fût à la hauteur z : linéaire du pied à la tête."""
    return COTE_PIEDS / 2 + (seine.TREILLIS[1] - COTE_PIEDS / 2) * z / STRUCTURE


def pylone() -> dict:
    x, y = geo.geo_vers_monde(np.array([PYLONE_SHOM[0]]), np.array([PYLONE_SHOM[1]]))
    origine = np.array([float(x[0]), float(y[0])])
    lon, lat = rasterio.warp.transform("EPSG:2154", "EPSG:4326", *zip(*PIEDS_L93))
    pieds = np.column_stack(geo.geo_vers_monde(np.array(lat), np.array(lon)))
    cap = float(np.degrees(np.arctan2(*(pieds[1] - pieds[0]))) % 90.0)   # relèvement grille d'un côté, modulo 90°
    centre = local(np.array(CENTRE_PIEDS) - origine, cap)
    pieces, couleurs = {}, {}
    for k, (bas, haut) in enumerate(zip(TRONCONS[:-1], TRONCONS[1:])):
        teinte = "rouge" if bas >= ROUGE else "blanc"
        nom = f"pylone_{teinte}_{k + 1}"
        seine.FACADES[nom] = {"pixels": (64, 128), "travee_m": None, "etage_m": round(2 * (demi(bas) + demi(haut))),
                              "ajoure": True, "acier": PALETTE[teinte]}
        pieces |= seine.tronc(centre, demi(bas), demi(haut), bas - (JUPE_M if k == 0 else 0.0), haut, nom)
    seine.FACADES["pylone_console"] = {"pixels": (64, 128), "travee_m": None, "etage_m": 2 * CONSOLE["section"],
                                       "ajoure": True, "acier": PALETTE["rouge"]}
    pieces |= poutre(centre, CONSOLE["envergure"], CONSOLE["hauteur"], CONSOLE["section"], "pylone_console")
    return {"titre": "Pylône électrique de Radicatel", "origine": origine, "cap_grille": cap, "pied": 0.0,
            "maillages": pieces, "couleurs": couleurs, "sommet_ref": STRUCTURE, "famille": "tour_mat", "radar": "metal",
            "s57": {"classe": "LNDMRK", "attributs": {"CATLMK": "7"}},
            "emprise": shapely.box(*(centre - COTE_PIEDS / 2), *(centre + COTE_PIEDS / 2)),
            "methode_origine": "point du SHOM FR000010179300003, au sol ; treillis centré sur ses quatre pieds",
            "pied_source": "sol du monde au point du SHOM (pieds à 4,66 m NM, LiDAR HD à 0,5 m, fiche seine_aval)",
            "sommet_source": "structure de 130 m, ESTIME par l'ombre portée (fiche seine_aval, [terre.amers])",
            "sources": [
                "SHOM, Balisage maritime (20260617) : PYLONS FR000010179300003 (CATPYL 1), point d'origine",
                "IGN, BD ORTHO 20 cm (ign_bd_ortho_seine_aval, prise de vue du 30/06/2025, Licence Ouverte 2.0) : pieds SO et "
                "SE et orientation des faces, mesurés ; couleurs regardées",
                "journal monde_seine_aval_pylone (28/11/2026) : centre des pieds, côté de 23,6 m, structure de 130 m ESTIME "
                "par l'ombre",
                "grande console de 42 m à 78 m, ESTIME (longueur sur la BD ORTHO, hauteur par l'ombre ; LiDAR HD muet) ; "
                "fût, tronçons, tête de 3 m et limite des couleurs ESTIME ; rouge et blanc de la palette du balisage "
                "(AISM G1094, RAL 3028 et 9016)"]}


# --- Clocher de Quillebeuf (Mérimée PA00099527, église, 15e siècle, classée MH en 1862 ; BD TOPO CONSPONC0000000000858568
# « Clocher », sur le bâtiment BATIMENT0000000338763007, « Eglise », 697 m²). MNS et MNT LiDAR HD au pas de 1 m
# (ign_lidar_hd_seine_aval_bati, Licence Ouverte 2.0). Tour carrée alignée sur la nef (enveloppe orientée de la BD TOPO),
# demi-côté DEMI_TOUR ; pyramide à quatre pans dont la pointe est le maximum du MNS ; égout par moindres carrés sur les
# mailles de la tour (cote = pointe − pente × distance au centre, en norme du maximum), à DEMI_TOUR du centre.
CLOCHER, EGLISE = "CONSPONC0000000000858568", "BATIMENT0000000338763007"
CLOCHER_CENTRE = (49.47266, 0.52519)   # Mérimée PA00099527 (49,47266 ; 0,52519) : lecture de la BD TOPO autour
LIDAR_BATI = TELE / "ign_lidar_hd_seine_aval_bati"
DEMI_TOUR = 4.5   # m. ESTIME, profils du MNS à 1 m dans les axes de la nef : la cote tombe de 12–16 m à 7 m entre 4 et
                  # 5 m du point du clocher, au Nord, au Sud et à l'Ouest (à l'Est, le toit du chœur la prolonge)
AJUSTE = 3.5      # m : mailles prises pour la pente, à 3,5 m au plus du centre (en dedans des murs, hors bord mélangé)
# Murs : maçonnerie pleine, sans autre ouverture que les baies d'abat-son de l'étage haut. Source : « Mondes normands »
# (université de Caen, Patrimoine architectural, Roumois, Quillebeuf, lu le 01/12/2026) : tour carrée à deux niveaux et
# tourelle d'escalier, au niveau haut de grands arcs ouvrant sur des baies géminées. Deux baies cintrées par face
# (géminées) ; leur taille (largeur, hauteur, sous l'égout, m) ESTIME, sans mesure ; tourelle et arcatures du bas omises.
# Pierre : PIERRE_CAEN de banque_remarquables_neufs (ESTIME, calcaire clair) ; baies sombres (abat-son, ESTIME).
ABAT_SON = (1.0, 3.5, 1.0)
ABAT_SON_TEINTE = (44, 46, 52)


def local(xy: np.ndarray, cap: float) -> np.ndarray:
    """(Est, Nord) relatifs à l'origine → repère du modèle (X, façade), comme banque_remarquables_seine.construire."""
    c = np.radians(cap)
    return xy @ np.array([[np.cos(c), np.sin(c)], [-np.sin(c), np.cos(c)]])


def clocher() -> dict:
    zone = seine.autour(*CLOCHER_CENTRE, 60.0)
    (point,) = [g for c, _, g in seine.lire("construction_ponctuelle", zone) if c == CLOCHER]
    (eglise,) = [g for c, _, g in seine.lire("batiment", zone) if c == EGLISE]
    origine = np.array([point.x, point.y])
    _, _, cap = neufs.cote_vers(shapely.oriented_envelope(eglise), 0.0)   # côté vers le Nord, vers la Seine
    x0, y0, x1, y1 = np.floor(shapely.bounds(point.buffer(20.0)))
    boite = (x0, y0, x1, y1)
    mns, t = squelette.mosaique(LIDAR_BATI, "mns", boite, 1.0)
    mnt, _ = squelette.mosaique(LIDAR_BATI, "mnt", boite, 1.0)
    xs, ys = np.meshgrid(t.c + np.arange(mns.shape[1]) + 0.5, t.f - np.arange(mns.shape[0]) - 0.5)
    uv = local(np.stack([xs - origine[0], ys - origine[1]], -1), cap)
    d = np.abs(uv).max(-1)   # distance au centre en norme du maximum, dans les axes de la tour
    sol = float(np.nanmedian(mnt[d <= DEMI_TOUR]))   # m IGN69
    pointe = float(np.nanmax(mns[d <= DEMI_TOUR]))
    garde = (d <= AJUSTE) & np.isfinite(mns)
    pente = float(np.sum((pointe - mns[garde]) * d[garde]) / np.sum(d[garde] ** 2))   # moindres carrés, pointe fixée
    egout = pointe - pente * DEMI_TOUR
    residu = float(np.sqrt(np.mean((pointe - pente * d[garde] - mns[garde]) ** 2)))
    carre = shapely.box(-DEMI_TOUR, -DEMI_TOUR, DEMI_TOUR, DEMI_TOUR)
    mur = egout - sol + JUPE_M   # hauteur de l'image : une seule sur tout le mur, jupe comprise
    largeur, haut, sous = ABAT_SON
    neufs.FACADES["quillebeuf_tour"] = {"pixels": (64, 256), "travee_m": 2 * DEMI_TOUR, "etage_m": None, "motif": {
        "fond": neufs.PIERRE_CAEN, "baies": 2, "baie": (largeur / DEMI_TOUR, haut / mur, sous / mur),
        "vitre": ABAT_SON_TEINTE, "arc": True}}
    maillages = neufs.pans(carre, -JUPE_M, egout - sol, "quillebeuf_tour")
    maillages["clocher_toit"] = neufs.cone((0.0, 0.0), DEMI_TOUR * np.sqrt(2.0), egout - sol, pointe - sol, 4)
    # teinte du toit : BD ORTHO à 1 m (ign_decor_baie_de_seine), médiane sur la tour
    lieu = seine.relief(point.buffer(DEMI_TOUR), 5.0)
    tour = shapely.Polygon(local(shapely.get_coordinates(carre)[:4], -cap) + origine)   # repère inverse : cap opposé
    valeurs = seine.fenetre(lieu, "ortho", tour)[0]
    toit = [int(v) for v in np.median(valeurs[valeurs.any(axis=1)], axis=0)]
    return {"titre": "Clocher de l'église Notre-Dame-de-Bon-Port, Quillebeuf-sur-Seine", "origine": origine,
            "cap_grille": cap, "pied": 0.0, "maillages": maillages, "couleurs": {"clocher_toit": toit},
            "sommet_ref": pointe - sol, "famille": "eglise", "radar": "bati",
            "s57": {"classe": "BUISGL", "attributs": {"OBJNAM": "Église de Quillebeuf (clocher)"}},
            "emprise": carre, "methode_origine": "point du clocher de la BD TOPO, au sol",
            "mesures": {"sol_ign69_m": round(sol, 2), "pointe_ign69_m": round(pointe, 2), "egout_ign69_m": round(egout, 2),
                        "pente": round(pente, 3), "residu_m": round(residu, 2), "mailles": int(garde.sum())},
            "pied_source": "LiDAR HD, MNT à 1 m, médiane sous la tour",
            "sommet_source": "LiDAR HD, MNS à 1 m, maximum sur la tour",
            "sources": [
                "Ministère de la Culture, base Mérimée PA00099527 (culture_merimee_seine) : église, 15e siècle, classée MH "
                "en 1862",
                "IGN, BD TOPO (extrait ign_decor_baie_de_seine du 03/11/2026, Licence Ouverte 2.0) : point du clocher "
                f"{CLOCHER}, axe de la nef {EGLISE}",
                "IGN, LiDAR HD, MNS et MNT au pas de 1 m (ign_lidar_hd_seine_aval_bati, 27/11/2026, Licence Ouverte 2.0) : "
                "sol, pointe et pente de la pyramide",
                "IGN, BD ORTHO, maille de 1 m (ign_decor_baie_de_seine) : couleur du toit, mesurée (médiane)",
                "Mondes normands (université de Caen), Quillebeuf : tour carrée à deux niveaux, baies géminées au niveau "
                "haut",
                "demi-côté de la tour ESTIME (profils du MNS) ; maçonnerie pleine de pierre claire et deux baies "
                "d'abat-son par face, tailles et teintes ESTIME"]}


MODELES = {"pylone_radicatel": pylone, "clocher_quillebeuf": clocher}


def construire(nom: str) -> tuple[bytes, dict, dict, dict]:
    """Octets du .glb (repère du modèle : origine au sol, X et façade selon le cap), fiche, entrée du catalogue, planche."""
    m = MODELES[nom]()
    parties, images = [], []
    for materiau, maillage in sorted(m["maillages"].items()):
        p, n, uv, t = neufs.coller([maillage])
        image = seine.dessiner(materiau) if materiau in seine.FACADES else None
        if image:
            images.append({"nom": f"{materiau}.png", "pixels": list(seine.FACADES[materiau]["pixels"]),
                           "octets_video": video(seine.FACADES[materiau]["pixels"])})
        parties.append({"nom": materiau, "couleur": None if image else m["couleurs"][materiau], "image": image,
                        "positions": p, "normales": n, "uv": uv, "triangles": t})
    sommets = np.concatenate([q["positions"] for q in parties])
    mini, maxi = sommets.min(0), sommets.max(0)
    boite_gltf = ([mini[0], mini[2], -maxi[1]], [maxi[0], maxi[2], -mini[1]])
    octets = neufs.ajouter_collision(bati.glb(parties, GENERATEUR), boite_gltf)
    assert abs(float(maxi[2]) - m["sommet_ref"]) <= seine.SOMMET_MAX, f"{nom} : sommet {maxi[2]:.2f}, {m['sommet_ref']:.2f}"
    o = m["origine"]
    lat, lon = geo.monde_vers_geo(np.array([o[0]]), np.array([o[1]]))
    gamma = float(geo.convergence(o[0], o[1]))
    cap_vrai = round((m["cap_grille"] + gamma) % 360.0, 1)
    triangles = int(sum(len(q["triangles"]) for q in parties))
    fiche = {"format": 1, "nom": nom, "objet": m["titre"],
             "origine": {"lambert_manche_m": [round(float(o[0]), 2), round(float(o[1]), 2)],
                         "wgs84_deg": [round(float(lat[0]), 7), round(float(lon[0]), 7)], "methode": m["methode_origine"]},
             "cap": {"x3d_cap_vrai_deg": cap_vrai, "grille_deg": round(m["cap_grille"], 2),
                     "convergence_deg": round(gamma, 3), "methode": "côté du modèle, grand axe sur X"},
             "pied": {"source": m["pied_source"]},
             "sommet": {"hauteur_m": round(float(maxi[2]), 2), "source": m["sommet_source"]},
             **({"mesures": m["mesures"]} if "mesures" in m else {}),
             "triangles": triangles, "sources": m["sources"]}
    entree = {
        "famille": m["famille"], "categorie": "remarquables",
        "dimensions": {"largeur": round(float(maxi[0] - mini[0]), 3), "longueur": round(float(maxi[1] - mini[1]), 3),
                       "hauteur": round(float(maxi[2]), 3), "enfoncement": JUPE_M,
                       "boite": [round(float(v), 3) + 0.0 for v in (*boite_gltf[0], *boite_gltf[1])]},
        "variantes": [], "collision": "collision-colonly", "noeuds": {}, "classe_radar": m["radar"], "s57": m["s57"],
        "placement": "au point du maître, façade au cap du maître (x3d_cap) ; origine au sol du monde en ce point, murs "
                     "prolongés sous le sol",
        "provenance": "modélisé de zéro par outils/monde_3d/banque_amers_seine_aval.py",
        "source": " | ".join(m["sources"]),
        "licence": "production ETDEL, aucun élément tiers ; mesures sur des données de l'IGN, du SHOM et de la base "
                   "Mérimée",
        "chemin": f"remarquables/{nom}.glb", "triangles": triangles,
        "charte": {"cap_deg": cap_vrai, "jupe_m": 0.0, "origine_m": [0.0, 0.0]}, "images": images}
    # emprise relative à l'origine, axes de la grille (la planche tourne le modèle du cap)
    anneaux = [local(shapely.get_coordinates(m["emprise"].exterior), -m["cap_grille"]).round(3).tolist()]
    planche = {"nom": nom, "titre": m["titre"], "cap_grille": m["cap_grille"], "pied": m["pied"],
               "hauteur": float(maxi[2]), "emprise": anneaux}
    return octets, fiche, entree, planche


def produire() -> tuple[dict, dict, list]:
    fichiers, catalogue, planches = {}, {}, []
    for nom in MODELES:
        octets, fiche, entree, planche = construire(nom)
        fichiers[f"{nom}.glb"] = octets
        fichiers[f"{nom}.json"] = (json.dumps(fiche, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
        catalogue[nom] = entree
        planches.append(planche)
    return fichiers, catalogue, planches


def main() -> None:
    premiere, catalogue, planches = produire()
    seconde, _, _ = produire()
    empreintes = {f: hashlib.sha256(o).hexdigest() for f, o in premiere.items()}
    assert empreintes == {f: hashlib.sha256(o).hexdigest() for f, o in seconde.items()}, "deux passes, octets différents"
    for fichier, octets in premiere.items():
        (DOSSIER / fichier).write_bytes(octets)
    tout = json.loads(CATALOGUE.read_text(encoding="utf-8")) | catalogue
    CATALOGUE.write_text(json.dumps(dict(sorted(tout.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for nom, e in catalogue.items():   # relecture
        gltf, noeuds = lire_glb(DOSSIER / f"{nom}.glb")
        assert set(noeuds) == {"corps", "collision-colonly"} and noeuds["corps"]["triangles"] == e["triangles"], nom
        assert np.allclose(noeuds["collision-colonly"]["boite"], e["dimensions"]["boite"], atol=1e-3), nom
        f = json.loads(premiere[f"{nom}.json"])
        print(f"  ok : {nom}, {e['triangles']} triangles (+ 12 de collision), {len(gltf['materials'])} matériaux, "
              f"{len(e['images'])} images, {len(premiere[nom + '.glb'])} octets ; {e['dimensions']['largeur']:.1f} × "
              f"{e['dimensions']['longueur']:.1f} × {e['dimensions']['hauteur']:.1f} m ; origine "
              f"{f['origine']['lambert_manche_m']} ; x3d_cap {f['cap']['x3d_cap_vrai_deg']}° ; {f.get('mesures', '')}")
    print("  deux passes : mêmes SHA-256 " + ", ".join(f"{f} {e[:12]}" for f, e in empreintes.items()))
    # planches : cinq vues par modèle (banque_remarquables_neufs_blender.py), assemblées en une image
    vues = BUILD / "planches_amers_seine_aval"
    vues.mkdir(parents=True, exist_ok=True)
    description = vues / "planche.json"
    description.write_text(json.dumps({"modeles": planches, "dossier": str(DOSSIER), "sortie": str(vues)},
                                      ensure_ascii=False, indent=1), encoding="utf-8")
    blender = subprocess.run(
        [str(generer.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
         str(Path(neufs.__file__).with_name("banque_remarquables_neufs_blender.py")), "--", str(description)],
        capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    PLANCHES.mkdir(parents=True, exist_ok=True)
    for nom in MODELES:
        images = [Image.open(p).convert("RGB") for p in sorted(vues.glob(f"{nom}_*.png"))]
        cases = [i.resize((960, round(960 * i.height / i.width))) for i in images]
        planche = Image.new("RGB", (1920, sum(c.height for c in cases[::2])), (255, 255, 255))
        y = 0
        for k in range(0, len(cases), 2):
            for j, c in enumerate(cases[k:k + 2]):
                planche.paste(c, (960 * j, y))
            y += cases[k].height
        planche.save(PLANCHES / f"banque_{nom}.png")
        print(f"  planche : {PLANCHES / f'banque_{nom}.png'}")


if __name__ == "__main__":
    main()
