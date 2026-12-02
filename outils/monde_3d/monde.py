# ETDEL © 2026 — tuiles 3D du monde en pyramide : terrain, ouvrages et flottants par tuile z/x/y, et leur index
"""Tuiles 3D du monde et leur index (docs/30_monde.md, § 7.5, § 7.8.1 étape 8, § 7.8.4, § 7.12.1 ; contrat de la
pyramide, points 1, 2 et 6, tâche 5) :

    python -m outils.monde_3d.monde                                        # toutes les tuiles dont la grille existe
    python -m outils.monde_3d.monde --tuile 15/16393/11186 --tuile 9/256/174   # ces tuiles et leurs dépendantes, l'index
    python -m outils.monde_3d.monde --tuile ... --controle                 # deux passes (mêmes SHA-256), contrôles
    python -m outils.monde_3d.monde --tuile ... --sortie <dossier>         # le monde écrit ailleurs que build/monde

À lancer après grilles.py : il lit les grilles (build/monde/tuiles/<z>/<x>/<y>/altitude.*) sans jamais les réécrire.
Il écrit terrain.glb, ouvrages.glb et flottants.glb des tuiles, puis build/monde/tuiles/index.json, rien d'autre ; les
entrées de Blender (construire_blender.py) sont dans un dossier temporaire, effacé ensuite.
- Repère de tous les fichiers d'une tuile : origine à son coin sud-ouest (pyramide.coin_sud_ouest, au mm), axes Lambert
  Manche ; glTF X = Est, Y = haut, −Z = Nord (§ 7.3.3).
- terrain.glb : un nœud au centre de chaque maille de la grille, à sa cote. La maille entre quatre nœuds voisins est à
  la tuile qui possède la maille du nœud sud-ouest, et se construit si les quatre ont une cote (ceux des voisines sont
  lus dans leurs grilles) : les tuiles d'un niveau se partagent le réseau sans jour ni recouvrement. Simplification de
  construire_blender.terrain (tolérance 0,1 m, insertion gloutonne), tous les nœuds du bord gardés : ce sont ceux de
  la voisine. Au niveau 15, sous une plate-forme de maître (dalle cotée, cale), le terrain passe sous la dalle comme
  dans generer (generer.sol, mêmes valeurs) : la grille, elle, porte la dalle à sa cote ; sans cela le terrain
  doublerait le dessus des ouvrages et sortirait des parements. Tuile d'eau (sans ouvrage, aucun nœud au-dessus du ZH
  dans la terre ou l'estran de la carte, contour_carte) : pas de terrain.glb, sa grille seule. Entre niveaux, rien n'est recousu : la tuile grossière reste entière dessous.
- ouvrages.glb, flottants.glb : niveau 15 seulement. Pièces de chaque maître de la zone par generer.pieces_cotees (sur
  son MNT, comme generer --zone), coupées au contour de la tuile (pyramide.contour) au lieu du carré de 1 km, un point
  allant à la tuile de ses indices ; un nœud par id_monde. Rien ne se crée deux fois (étape 8) : deux objets de même
  classe de deux maîtres, de même clé de source (SHOM, BD TOPO) ou à moins de 5 cm (Hausdorff), sont un doublon ;
  seul celui du maître dont le contour le contient est construit, sinon celui du plus ancien ; les doublons sont listés.
- tuiles/index.json, format 2 : {"format": 2, "tuiles": [{z, x, y, coins, fichiers, source}]}, chaque tuile dont la
  grille existe une fois, triées par z, y, x ; `coins` : sud-ouest, sud-est, nord-est, nord-ouest en m Lambert au mm ;
  `fichiers` : ceux du dossier, terrain.glb d'abord ; `source` : maîtres par rang puis « base », ceux qui ont fourni
  une maille ou un ouvrage ; `placements` : {id: {modele, fichier, x, y, rotation_deg, cote, reference_cote, collision,
  radar, epouse_terrain, anneau}} triés, x et y absolus en m Lambert au mm (voir ci-dessous).
- Placements (placer) : remarquables et grues de chaque maître (generer.placements, au sol du monde au point,
  sol_maitre : MNT du maître dans son contour, terrain des grilles du monde hors de lui), et
  bâti collé (bati.construire) : un .glb par tuile z/x/y, celle de plus fine écrite (15, sinon 13) qui contient le
  centre du bâtiment, sommets depuis son coin sud-ouest, placement « bati_<z>_<x>_<y> » à ce coin, cap 0, cote 0 ;
  enrichi (bati_enrichi.py) d'après la distance d'où l'eau navigable le voit (visibilite.py, calculée une fois par
  lancement) : nœuds « corps » et « detail », contrat en tête de bati.py.
  Rien ne se crée deux fois : mêmes règle et fonction que les ouvrages (dedoublonner), doublons listés. Fichiers livrés
  dans build/monde/remarquables/ (refait en entier à chaque lancement, --tuile compris : quelques minutes au plus) ;
  un même nom venu de deux maîtres a les mêmes octets, sinon arrêt. `anneau` : « toujours » (amers, tours de feu :
  `x3d_modele` du maître), « moyen » (bâti collé, grues, portiques), « proche » (décor, mobilier collé).
- Habillage (étape 10, comme generer.decouper ; il ne déplace rien). Sol dessiné : chaque tuile qui a un terrain.glb,
  à tout niveau, a une image de sol.PIXELS de côté, Nord en haut, qui couvre le carré `cadre` : coin sud-ouest au coin
  sud-ouest de la boîte de son contour en axes Lambert (pyramide.contour), moins un pas de sa grille, au mm inférieur ;
  côté, le plus grand de la boîte élargie d'un pas de chaque côté, au mm supérieur (sommets du terrain compris, qui
  dépassent le contour d'au plus une maille). Tracée sol.FIN fois plus fin puis réduite par moyenne : pixel au centre
  dans le contour d'un maître qui porte [habillage], ses classes et ses couleurs (sol.preparer de ce maître) ; ailleurs
  (hors des contours, maître sans [habillage]), terre, estran et estran bas d'après la grille de la tuile, nœuds
  corrigés au contour de la carte (contour_carte : terre au moins à la PM95, estran de la carte juste sous elle), aux seuils et
  aux couleurs d'estran du Havre (HORS), puis sur la terre seule les classes du sol lointain (sol.lointain : OSM,
  couleurs mesurées sur la BD ORTHO hors des maîtres habillés ; terre sans classe à la sienne). Le matériau « terrain_emerge » la porte dans terrain.glb (seul à l'embarquer) et dans
  ouvrages.glb (coordonnées seules : Phileas prend l'image du premier .glb). Couleurs unies : flancs des ouvrages par
  classe, tabliers, pontons, pieux, aux couleurs mesurées du maître de l'objet (matériau « <nom>_<maître> »). Décor
  ([[habillage.decor]], remarquables/decor_<nom>.glb posé à son origine), portiques ([[habillage.portiques]], modèle
  de la banque ; de même les poses de [decor_lointain] d'un maître sans [habillage], ponts de la Seine) et mobilier des quais (remarquables/mobilier_<z>_<x>_<y>.glb, collé par tuile comme le bâti, posé à
  son coin) : decor.py, placements de l'index ; rien ne se crée deux fois (dedoublonner, par pose).
"""

import argparse
import collections
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import rasterio.features
import rasterio.transform
import shapely
from PIL import Image
from pytheas.commun import geo

from outils.chemins import BUILD, MAITRES
from outils.monde_3d import banque_choisir, banque_portuaire, bati, bati_enrichi, decor, generer as gen, grilles, pyramide
from outils.monde_3d import visibilite
from outils.monde_3d import sol as habillage
from outils.monde_s57 import gabarit

PAS, SORTIE = grilles.PAS, grilles.SORTIE
# ESTIME (décision d'ETDEL du 17/11/2026) : hors des contours des maîtres habillés, estran et estran bas d'après
# l'altitude, aux couleurs mesurées sur la BD ORTHO au Havre et à ses seuils (niveau de l'eau de sa BD ORTHO, PM du
# coefficient 95) : pas de marche d'estran au bord de son contour. La terre y prend les classes du sol lointain
# (constat d'ETDEL du 18/11/2026 : un seul gris, le lointain ne s'estime pas), mesurées sur la BD ORTHO de sa fiche.
HORS = "le_havre"
# couleurs unies de l'habillage (generer.decouper) : matériau → classe du sol dessiné dont il prend la couleur mesurée
UNIES = (*((f"parement_{c}", c) for c in ("quai", "digue", "cale", "appontement")), ("tablier", "tablier"),
         ("flottant", "ponton"), ("pieu", "pieu"))
TIRAGE_SOL = 10000   # contrôle du sol dessiné : points tirés dans chaque maître habillé (graine de grilles.py)
SEUIL_SOL = 0.0      # part admise des points qui diffèrent loin de tout bord de classe (en tête de controler_sol)
REMARQUABLES = SORTIE.parent / "remarquables"
GLB = ("terrain.glb", "ouvrages.glb", "flottants.glb")
DOUBLON = 0.05   # m : deux objets de même classe plus proches sont le même (§ 7.8.1, étape 8)
CLE = re.compile(r"\b(?:FR\d{6,}|[A-Z]{8}\d{16})\b")   # clé de source : SHOM Balisage maritime, cleabs de la BD TOPO
# Référence des contrôles : l'ancien découpage (tuiles de 1 km) refait des maîtres actuels, une zone à la fois :
# `generer --zone <zone>` puis build/godot copié dans build/ancien_decoupage/<zone> (le_havre, port_2000 ; antifer pour
# le sol dessiné seul, controler_sol : tout maître habillé en demande une). Celui livré à
# Pytheas (monde/<zone>, édition 3 du 15/11/2026) n'est plus la référence : les maîtres sont en édition 4 et le pied
# des ouvrages a changé avec generer.sol (départage, 19/11/2026).
ANCIEN = BUILD / "ancien_decoupage"


def dossier(z, x, y):
    return SORTIE / str(z) / str(x) / str(y)


def preparer(zone, monde):
    """Sources d'une zone : celles de grilles.preparer, plus le terrain sous les dalles au niveau 15 (sol5, abaisse),
    le maître de chaque maille de 5 m (bits : 1 << rang dans la zone), et les pièces des maîtres sans doublon."""
    S = grilles.preparer(zone, monde)
    fiches = {m: grilles._fiche(m) for m in S["maitres"]}
    # ZH de référence de la zone, celui du maître le plus ancien (décision du 23/11/2026) : coupe des matériaux du
    # terrain et tuile d'eau ; chaque maître convertit ses données à ses propres niveaux
    S["zh"], sols, objets, sorind, S["cales"] = fiches[S["maitres"][0]]["niveaux"]["zh"], {}, [], {}, {}
    S["rayons"], S["catmor"] = {}, {}
    dalles = {}
    S["habillage"], S["flancs"], S["couleurs"] = {}, {}, {}
    for m in S["maitres"]:
        maitre = gen.lire_maitre(MAITRES / m / "maitre.gpkg")
        z, (x0, y0, _, _) = S["mnt"][m]
        dalles[m] = gen.plateformes(maitre)
        sols[m] = gen.sol(z, 5, x0, y0, dalles[m])
        noeuds_m, pieces = gen.pieces_cotees(maitre, fiches[m], z, 5, x0, y0)
        objets += [(m, *p) for p in pieces]
        sorind |= {o["id_monde"]: o.get("SORIND") or "" for c in maitre.values() for o in c}
        S["cales"] |= gen.pentes(maitre)
        S["rayons"] |= gen.rayons(maitre)
        S["catmor"] |= {o["id_monde"]: str(o["CATMOR"]) for o in maitre["MORFAC_P"]}
        if "habillage" in fiches[m]:   # sol dessiné et couleurs unies du maître, comme generer.decouper
            palette, image = habillage.preparer(
                fiches[m], maitre, [g for i, c, _, g, mat, _ in pieces if c == "tablier" and mat is None
                                    and i not in gen.OUVERTURES] + [o["geometry"] for o in maitre["BRIDGE_A"]],
                noeuds_m, 5.0, x0, y0)
            S["habillage"][m], S["flancs"][m] = (palette, image, fiches[m]), habillage.materiaux(maitre)
            S["couleurs"] |= {f"{nom}_{m}": [*bati.lineaire(palette[classe]["couleur"]), 1.0]
                              for nom, classe in UNIES if classe in palette}
    assert HORS in S["habillage"], f"{HORS} sans [habillage] : pas de couleurs pour le sol hors des maîtres"
    fiche = S["habillage"][HORS][2]   # classes du sol lointain sur les tuiles de la zone, plus 1 km (le cadre déborde
    # d'un pas) ; palette mesurée sur les dalles de la BD ORTHO de la fiche, indépendante des tuiles (sol.lointain)
    coins_ = np.concatenate([pyramide.contour(n, x, y) for n in (15, 13, 11, 9) for x, y in zone[f"tuiles_{n}"]])
    S["lointain"] = habillage.lointain((*(coins_.min(axis=0) - 1000), *(coins_.max(axis=0) + 1000)),
                                       fiche["sources"]["ortho"], S["pm95"] + fiche["niveaux"]["nm_ign69"],
                                       [S["contour"][m] for m in S["habillage"]])
    assert "terre" in S["lointain"][1], "sol lointain : aucune terre sans classe mesurée"
    X0, Y0 = S["boite"]
    qui = np.full(S["f5"].shape, -1, np.int8)
    S["sol5"] = np.full(S["f5"].shape, np.nan, np.float32)
    S["abaisse"] = np.zeros(S["f5"].shape, bool)
    for k, m in enumerate(S["maitres"]):   # la règle de grilles.preparer : dans son contour seulement, par rang
        z, (x0, y0, _, _) = S["mnt"][m]
        l, c = round((y0 - Y0) / 5), round((x0 - X0) / 5)
        fen = (slice(l, l + z.shape[0]), slice(c, c + z.shape[1]))
        centres = np.meshgrid(x0 + 2.5 + 5 * np.arange(z.shape[1]), y0 + 2.5 + 5 * np.arange(z.shape[0]))
        libre = (qui[fen] < 0) & shapely.contains_xy(S["contour"][m], *centres)
        qui[fen][libre], S["sol5"][fen][libre] = k, sols[m][libre]
        # sous une plate-forme (le terrain de generer.sol), par la géométrie : une maille du MNT déjà à la cote que
        # generer.sol lui donne (pied d'une face de quai, fonds.devant_quais) reste sous la dalle
        S["abaisse"][fen][libre] = shapely.contains_xy(shapely.union_all([g for g, _ in dalles[m]]), *centres)[libre]
    assert np.array_equal(qui < 0, np.isnan(S["f5"])), "maître des mailles de 5 m autre que dans grilles.preparer"
    assert len(S["maitres"]) <= 8, "bits sur un octet : huit maîtres par zone au plus"
    S["bits"] = {15: np.where(qui >= 0, np.left_shift(1, np.maximum(qui, 0)), 0).astype(np.uint8)}
    for n in (13, 11, 9):   # blocs de F5 complets : les maîtres de leurs mailles
        k = PAS[n] // 5
        S["bits"][n] = np.where(~np.isnan(grilles._blocs(S["f5"], k)).any(axis=2),
                                np.bitwise_or.reduce(grilles._blocs(S["bits"][15], k), axis=2), 0).astype(np.uint8)
    # terrain sous les dalles, par niveau : (mailles abaissées, leur cote) ; au 13, maille de 10 m dont une maille de 5 m
    # est abaissée : le plus bas des quatre (generer.sol), pour passer sous la dalle comme au 15
    blocs = grilles._blocs(S["sol5"], 2)
    S["dessous"] = {15: (S["abaisse"], S["sol5"]), 13: (grilles._blocs(S["abaisse"], 2).any(axis=2),
                                                       np.where(np.isnan(blocs), np.inf, blocs).min(axis=2).astype(np.float32))}
    S["objets"], S["doublons"] = dedoublonner(S, objets, sorind)
    S["arbre"] = shapely.STRtree([o[4] for o in S["objets"]])
    S["terre_carte"], S["estran_carte"] = contour_carte(S, zone)
    return S


def contour_carte(S, zone):
    """(terre, estran) de la carte, en Lambert, préparés (question 59, décision d'ETDEL du 26/11/2026 : le ZH du monde
    reste, la carte du SHOM sert au contour). Estran : DEPARE_A à DRVAL1 < 0 des dérivés du maître (derives.py, entre
    le trait de côte et l'isobathe 0, au ZH du lieu) ; terre : LNDARE_A de son maître, plus SLCONS_A pour un maître fin
    (la terre de derives.py). Raccords de grilles.preparer : chaque maître fin dans son contour, par rang, puis la
    fenêtre de base qui contient le point ; dans le liseré, aucun polygone (la cote seule)."""
    def lire(chemin, couche, champ=None):
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=couche)
        formes = shapely.from_wkb(wkb)
        if champ:   # estran : DRVAL1 < 0, une hauteur qui découvre
            v = np.asarray(valeurs[list(meta["fields"]).index(champ)], float)
            formes = formes[v < 0]
        return shapely.union_all(formes)

    def derives(nom, fichier):
        chemin = BUILD / "derives" / nom / fichier
        if not chemin.is_file():
            sys.exit(f"dérivés absents : {chemin} (python -m outils.monde_s57.derives --zone {nom}) ; le contour de "
                     f"l'estran en vient")
        return lire(chemin, "DEPARE_A", "DRVAL1")

    terres, estrans, pris = [], [], shapely.Polygon()
    for m in S["maitres"]:
        region = shapely.difference(S["contour"][m], pris)
        pris = shapely.union(pris, S["contour"][m])
        gpkg = MAITRES / m / "maitre.gpkg"
        terres.append(shapely.intersection(shapely.union(lire(gpkg, "LNDARE_A"), lire(gpkg, "SLCONS_A")), region))
        estrans.append(shapely.intersection(derives(m, "derives.gpkg"), region))
    for b in zone["base"]:   # fenêtres jointives (grilles._bases), hors des contours des maîtres fins
        fiche = grilles._fiche(b)
        region = shapely.difference(shapely.Polygon(fiche["emprise"]["contour"]), pris)
        terres.append(shapely.intersection(lire(MAITRES / b / "maitre.gpkg", "LNDARE_A"), region))
        if "s57" in fiche:   # sans [s57] (base_auge, base_risle, base_saint_lo, base_douve, toutes à terre) : la terre seule
            # ESTIME (côte anglaise : base_hastings, base_beachy_head et toute base sans carte du SHOM) : ce n'est pas
            # une carte. Leurs dérivés viennent de leur MNT (EMODnet ou MNT de façade, trait de côte OSM) découpé par
            # derives.py à l'isobathe 0 du ZH du lieu (surface ZH du socle) ; c'est la cellule de la base qui fait foi.
            estrans.append(shapely.intersection(derives(b, "derives_u3.gpkg"), region))
    terre, estran = shapely.union_all(terres), shapely.union_all(estrans)
    shapely.prepare(terre)
    shapely.prepare(estran)
    return terre, estran


def dans_carte(S, N, i0, j0, pas):
    """(terre, estran) de la carte aux nœuds N de noeuds : masques de sa forme ; un nœud de la terre n'est pas d'estran."""
    X, Y = np.meshgrid((i0 - 0.5 + np.arange(N.shape[1])) * pas, (j0 - 0.5 + np.arange(N.shape[0])) * pas)
    terre = shapely.contains_xy(S["terre_carte"], X, Y)
    return terre, ~terre & shapely.contains_xy(S["estran_carte"], X, Y)


def dedoublonner(S, objets, sorind):
    """(objets à construire, [(gardé, écarté)]) : rien ne se crée deux fois (§ 7.8.1, étape 8)."""
    rang = {m: k for k, m in enumerate(S["maitres"])}
    par_id = {}
    for o in objets:
        par_id.setdefault(o[1], [o[0], o[1].split("-")[1], []])[2].append(o[4])
    ids = list(par_id)
    formes = [shapely.union_all(par_id[i][2]) for i in ids]
    paires, cles = set(), {}
    for k, i in enumerate(ids):
        for cle in CLE.findall(sorind.get(i, "")):
            cles.setdefault((par_id[i][1], cle), []).append(k)
    paires |= {(a, b) for ks in cles.values() for a in ks for b in ks if a < b}
    for a, b in zip(*shapely.STRtree(formes).query(formes, predicate="dwithin", distance=DOUBLON).tolist()):
        if a < b and par_id[ids[a]][1] == par_id[ids[b]][1] and shapely.hausdorff_distance(formes[a], formes[b]) < DOUBLON:
            paires.add((a, b))
    ecartes, doublons = set(), []
    for a, b in sorted(p for p in paires if par_id[ids[p[0]]][0] != par_id[ids[p[1]]][0]):
        cle = lambda k: (not S["contour"][par_id[ids[k]][0]].contains(formes[k]), rang[par_id[ids[k]][0]])
        garde, ecarte = sorted((a, b), key=cle)
        ecartes.add(ids[ecarte])
        doublons.append((ids[garde], ids[ecarte]))
    return [o for o in objets if o[1] not in ecartes], doublons


def morceaux(geometrie, matiere, z, x, y, poly):
    """generer.morceaux coupé au contour de la tuile au lieu du carré de 1 km, en coordonnées Lambert : parties simples
    dans la tuile, un point à la tuile de ses indices, une ligne parcourue matière à droite.
    shortcut: une ligne posée exactement sur un bord de tuile sort dans les deux tuiles ; à traiter si un maître en a."""
    dimension = shapely.get_dimensions(geometrie)
    if dimension == 0:
        lat, lon = geo.monde_vers_geo(geometrie.x, geometrie.y)
        parties = [geometrie] if pyramide.tuile(float(lat), float(lon), z) == (x, y) and (
            z == 15 or not ecrite(15, *pyramide.tuile(float(lat), float(lon), 15))) else []
    else:
        parties = [p for p in shapely.get_parts(shapely.get_parts(shapely.intersection(geometrie, poly)))
                   if shapely.get_dimensions(p) == dimension and not p.is_empty]
    for k, partie in enumerate(parties if dimension == 1 else ()):
        a, b = shapely.get_coordinates(partie)[:2]
        droite = (a + b) / 2 + 0.01 * np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a))   # à 1 cm de la ligne
        if not shapely.contains_xy(matiere, *droite):
            parties[k] = partie.reverse()
    return parties


def ecrite(z, x, y):
    return (dossier(z, x, y) / "altitude.json").exists()


def emprise(z, x, y):
    """Où se construisent les ouvrages d'une tuile, la plus fine écrite qui porte l'objet (contrat, point 2) : au 15, son
    contour ; au 13, son contour moins ses tuiles de 15 écrites ; aux niveaux 11 et 9, nulle part (None)."""
    if z not in (13, 15):
        return None
    poly = shapely.Polygon(pyramide.contour(z, x, y))
    fines = [shapely.Polygon(pyramide.contour(*t)) for t in pyramide.enfants(z, x, y, 15) if z == 13 and ecrite(*t)]
    return shapely.difference(poly, shapely.union_all(fines)) if fines else poly


def entites(S, z, x, y):
    """Pièces de la tuile (niveaux 15 et 13, emprise) : [(objet, morceau en coordonnées Lambert)], dans l'ordre des
    objets."""
    poly = emprise(z, x, y)
    if poly is None or poly.is_empty:
        return []
    return [(S["objets"][k], m) for k in sorted(S["arbre"].query(poly).tolist())
            for m in morceaux(S["objets"][k][4], S["objets"][k][5], z, x, y, poly)]


def geojson(S, pieces, coin):
    """maitre.geojson de Blender (generer.decouper) : morceaux dans le repère de la tuile, cale en plan incliné."""
    sortie = []
    for (m, id_monde, categorie, haut, _, _, bas), morceau in pieces:
        if id_monde in S["cales"]:   # chaque sommet à sa cote sur le plan de la cale, lu en coordonnées Lambert
            morceau = shapely.transform(shapely.force_3d(morceau), lambda p: np.column_stack(
                [p[:, :2], gen.cote_dessus(haut, S["cales"][id_monde], p[:, 0], p[:, 1])]), include_z=True)
        local = shapely.transform(morceau, lambda p: p - np.array([*coin, 0.0])[:p.shape[1]], include_z=morceau.has_z)
        materiau = S["flancs"].get(m, {}).get(id_monde, categorie) if categorie == "ouvrage" else categorie
        if f"{materiau}_{m}" in S["couleurs"]:   # couleur unie mesurée du maître de l'objet
            materiau = f"{materiau}_{m}"
        sortie.append({"type": "Feature", "geometry": json.loads(shapely.to_geojson(local)),
                       "properties": {"id_monde": id_monde, "categorie": categorie, "haut": haut, "bas": bas,
                                      "materiau": materiau,
                                      **({"rayon": S["rayons"][id_monde]}
                                         if morceau.geom_type == "Point" else {})}})
    return {"type": "FeatureCollection", "features": sortie}


def grille(z, x, y):
    return grilles._lire(z, x, y) if (dossier(z, x, y) / "altitude.json").exists() else None


GRILLES_LUES = {}   # grilles lues par sol_monde, par (z, x, y) et racine du monde


def sol_monde(x, y):
    """Cote du terrain que le monde dessine aux points (m Lambert, tableaux) : grille de la tuile écrite la plus fine
    qui les contient (15, 13, 11, 9 ; § 7.5.1), bilinéaire entre les centres de ses mailles, qui sont les nœuds de
    terrain.glb (simplifié à 0,1 m près), valeur de la maille au bord de la grille ; NaN hors des grilles."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sortie = np.full(x.shape, np.nan)
    if not x.size:
        return sortie
    lat, lon = geo.monde_vers_geo(x, y)
    for z in (15, 13, 11, 9):   # comme pyramide.tuile, en tableaux
        n = 2 ** z
        tx = np.floor((np.asarray(lon) + 180.0) / 360.0 * n).astype(int)
        ty = np.floor((1.0 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2.0 * n).astype(int)
        reste = np.isnan(sortie)
        for t in sorted(set(zip(tx[reste].tolist(), ty[reste].tolist()))):
            cle = (SORTIE, z, *t)
            if cle not in GRILLES_LUES:
                GRILLES_LUES[cle] = grille(z, *t)
            if GRILLES_LUES[cle] is None:
                continue
            e, g = GRILLES_LUES[cle]
            k = reste & (tx == t[0]) & (ty == t[1])
            u, v = (x[k] - e["origine"]["x"]) / e["pas_m"] - 0.5, (y[k] - e["origine"]["y"]) / e["pas_m"] - 0.5
            c, l = np.clip(np.floor(u).astype(int), 0, g.shape[1] - 2), np.clip(np.floor(v).astype(int), 0, g.shape[0] - 2)
            fx, fy = np.clip(u - c, 0.0, 1.0), np.clip(v - l, 0.0, 1.0)
            sortie[k] = ((1 - fx) * (1 - fy) * g[l, c] + fx * (1 - fy) * g[l, c + 1] + (1 - fx) * fy * g[l + 1, c]
                         + fx * fy * g[l + 1, c + 1])   # une maille sans valeur : NaN, au niveau suivant
    return sortie


def sol_maitre(fiche, sol_zone):
    """Sol du monde au point pour les objets d'un maître (ordre de l'orchestrateur du 18/11/2026 : la règle vaut
    partout) : dans son contour, son MNT (`sol_zone` : generer.sol_zone, terrain passé sous les dalles, comme le
    terrain du 15 et de la 3D) ; hors de lui, le terrain que le monde dessine (sol_monde : la base, § 7.5.2) ; le MNT
    du maître là où le monde n'a pas de grille."""
    contour = shapely.Polygon(fiche["emprise"]["contour"]) if "contour" in fiche.get("emprise", {}) else None

    def sol(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = sol_monde(x, y)
        prend = np.isnan(z) | (shapely.contains_xy(contour, x, y) if contour is not None else True)
        if prend.any():
            z[prend] = sol_zone(x[prend], y[prend])
        return z
    return sol


def noeuds(S, z, x, y, sous_dalle=True):
    """Nœuds du terrain : (cotes (R + 3) × (C + 3) aux centres des mailles i0 - 1 … i0 + C + 1 et j0 - 1 … j0 + R + 1,
    NaN hors du monde ; masque R × C des mailles à construire, repérées par leur nœud sud-ouest ; i0 ; j0 ; nœuds
    passés sous une dalle), (R, C, i0, j0) étant le rectangle de la grille de la tuile (grilles.rectangle). Cotes lues
    dans les grilles de la tuile et de ses huit voisines du même niveau ; `sous_dalle` faux : celles des grilles seules,
    dalles comprises (sol dessiné hors des maîtres habillés)."""
    _, i0, j0, C, R, _, _, possede = grilles.rectangle(z, x, y)
    pas, N = PAS[z], np.full((R + 3, C + 3), np.nan, np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            lu = grille(z, x + dx, y + dy)
            if lu is None:
                continue
            e, g = lu
            gj, gi = round(e["origine"]["y"] / pas) - (j0 - 1), round(e["origine"]["x"] / pas) - (i0 - 1)
            a0, a1, b0, b1 = max(gj, 0), min(gj + g.shape[0], R + 3), max(gi, 0), min(gi + g.shape[1], C + 3)
            if a0 < a1 and b0 < b1:
                bloc, vue = g[a0 - gj:a1 - gj, b0 - gi:b1 - gi], N[a0:a1, b0:b1]
                vue[~np.isnan(bloc)] = bloc[~np.isnan(bloc)]   # une maille n'est qu'à une tuile
    abaisse = np.zeros(N.shape, bool)
    if z in S["dessous"] and sous_dalle:   # sous une dalle de maître : le terrain de generer.sol
        (X0, Y0), (bas, cote) = S["boite"], S["dessous"][z]
        L, K = np.meshgrid(j0 - 1 + np.arange(R + 3) - round(Y0 / pas), i0 - 1 + np.arange(C + 3) - round(X0 / pas),
                           indexing="ij")
        dans = (L >= 0) & (L < bas.shape[0]) & (K >= 0) & (K < bas.shape[1])
        abaisse[dans] = bas[L[dans], K[dans]]
        abaisse &= ~np.isnan(N)
        N[abaisse] = cote[L[abaisse], K[abaisse]]
    v = ~np.isnan(N[1:-1, 1:-1])
    return N, possede & v[:-1, :-1] & v[1:, :-1] & v[:-1, 1:] & v[1:, 1:], i0, j0, abaisse


def cadre(z, x, y):
    """(x0, y0, côté) en m Lambert du carré que couvre l'image du sol de la tuile (en tête du fichier)."""
    c, pas = pyramide.contour(z, x, y), PAS[z]
    x0, y0 = np.floor((c.min(axis=0) - pas) * 1000) / 1000
    return float(x0), float(y0), float(np.ceil((c.max(axis=0) + pas - (x0, y0)).max() * 1000) / 1000)


def image_sol(S, z, x, y):
    """PNG du sol dessiné de la tuile (en tête du fichier)."""
    x0, y0, cote = cadre(z, x, y)
    n, boite = habillage.PIXELS * habillage.FIN, (x0, y0, x0 + cote, y0 + cote)
    maille = cote / n
    # hors des maîtres habillés : grille de la tuile (dalles comprises), bilinéaire au centre des pixels, ligne 0 au Nord
    N, _, i0, j0, _ = noeuds(S, z, x, y, sous_dalle=False)
    pas = PAS[z]
    # contour de la carte (contour_carte) : la terre n'est jamais d'estran, l'estran de la carte jamais de la terre ;
    # ailleurs la cote seule. NaN gardés (hors du monde).
    terre_c, estran_c = dans_carte(S, N, i0, j0, pas)
    N[terre_c] = np.maximum(N[terre_c], np.float32(S["pm95"]))
    N[estran_c] = np.minimum(N[estran_c], np.nextafter(np.float32(S["pm95"]), np.float32(-np.inf)))   # juste sous
    u =(x0 + maille * (np.arange(n) + 0.5)) / pas - 0.5 - (i0 - 1)
    v = (y0 + cote - maille * (np.arange(n) + 0.5)) / pas - 0.5 - (j0 - 1)
    k, l = np.clip(np.floor(u).astype(int), 0, N.shape[1] - 2), np.clip(np.floor(v).astype(int), 0, N.shape[0] - 2)
    u, v = (u - k)[None, :], (v - l)[:, None]
    cotes = (N[np.ix_(l, k)] * (1 - u) * (1 - v) + N[np.ix_(l, k + 1)] * u * (1 - v)
             + N[np.ix_(l + 1, k)] * (1 - u) * v + N[np.ix_(l + 1, k + 1)] * u * v)   # NaN : hors du monde, estran bas
    (palette, _, fiche), (formes, lointaine) = S["habillage"][HORS], S["lointain"]
    table = np.zeros((256, 3), np.uint8)
    for nom in habillage.CLASSES[:2]:
        table[habillage.NOMS.index(nom)] = palette[nom]["couleur"]
    for nom, m in lointaine.items():   # « terre » : la terre sans classe
        table[habillage.NOMS.index(nom)] = m["couleur"]
    seuils = (fiche["habillage"]["niveau_ortho"], S["pm95"])
    rangs = habillage.grille({}, (), cotes, seuils, boite, maille, False)
    terre = rangs == habillage.NOMS.index("terre")   # l'estran reste celui de l'altitude
    rangs[terre] = habillage.grille(formes, tuple(c for c in habillage.LOINTAINS if c in lointaine), cotes, seuils,
                                    boite, maille, False)[terre]
    rvb = table[rangs]
    passage = rasterio.transform.from_origin(x0, y0 + cote, maille, maille)
    for m, (_, image, _) in S["habillage"].items():
        if S["contour"][m].intersects(shapely.box(*boite)):
            dans = rasterio.features.rasterize([(S["contour"][m], 1)], out_shape=(n, n), transform=passage) > 0
            if dans.any():
                rvb[dans], rangs[dans] = image(boite, rvb=True)[dans], habillage.RIEN
    # à plus d'un pas (sur chaque axe) dans la terre de la carte, les quatre nœuds du pixel y sont : pas d'estran ;
    # hors des pixels extrapolés au bord du réseau de nœuds (u ou v hors de [0, 1], bord du cadre)
    loin = (terre_c[np.ix_(l, k)] & terre_c[np.ix_(l, k + 1)] & terre_c[np.ix_(l + 1, k)] & terre_c[np.ix_(l + 1, k + 1)]
            & ((u >= 0) & (u <= 1)) & ((v >= 0) & (v <= 1)))
    faux = loin & ~np.isnan(cotes) & np.isin(rangs, [habillage.NOMS.index(c) for c in habillage.CLASSES[:2]])
    assert not faux.any(), ((z, x, y), "estran peint dans la terre de la carte", int(faux.sum()))
    S.setdefault("parts", {}).setdefault(z, np.zeros(256, np.int64))[:] += np.bincount(rangs.ravel(), minlength=256)
    octets = io.BytesIO()
    Image.fromarray(rvb, "RGB").resize((habillage.PIXELS,) * 2, Image.BOX).save(octets, "PNG", optimize=True)
    return octets.getvalue()


def construire(S, tuiles):
    """Écrit terrain.glb, ouvrages.glb et flottants.glb des tuiles, par un seul lancement de Blender ; rend
    {tuile construite: secondes de Blender} (la première compte le démarrage)."""
    bilan = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp, description = Path(tmp), {"zh": S["zh"], "tuiles": [], "couleurs": S["couleurs"]}
        for t in tuiles:
            z, x, y = t
            for f in GLB:
                (dossier(*t) / f).unlink(missing_ok=True)
            N, masque, i0, j0, _ = noeuds(S, *t)
            pieces = entites(S, *t)
            utiles = np.zeros((masque.shape[0] + 1, masque.shape[1] + 1), bool)
            for a in (slice(None, -1), slice(1, None)):
                for b in (slice(None, -1), slice(1, None)):
                    utiles[a, b] |= masque
            terre_c, estran_c = dans_carte(S, N, i0, j0, PAS[z])   # au-dessus du ZH du monde : dans la carte seulement
            if not pieces and not ((N >= S["zh"]) & (terre_c | estran_c))[1:-1, 1:-1][utiles].any():
                continue   # tuile d'eau : sa grille seule (§ 7.12.1)
            assert masque.any(), (t, "des ouvrages sans terrain")
            coin, nom = pyramide.coin_sud_ouest(*t), "_".join(map(str, t))
            (tmp / nom).mkdir()
            (tmp / nom / "sol.bin").write_bytes(N.astype("<f4").tobytes())
            (tmp / nom / "masque.bin").write_bytes(masque.astype("u1").tobytes())
            (tmp / nom / "maitre.geojson").write_bytes(gen.texte(geojson(S, pieces, coin)))
            (tmp / nom / "sol.png").write_bytes(image_sol(S, *t))
            pas, (cx, cy, cote) = PAS[z], cadre(*t)
            description["tuiles"].append({"nom": nom, "sortie": str(dossier(*t)), "pas_m": float(pas),
                                          "forme": list(N.shape), "origine": [(i0 + 0.5) * pas - coin[0],
                                                                              (j0 + 0.5) * pas - coin[1]],
                                          "cadre": [cx - coin[0], cy - coin[1], cote]})
        (tmp / "zone.json").write_bytes(gen.texte(description))
        if not description["tuiles"]:
            return bilan
        t0 = time.perf_counter()
        blender = subprocess.Popen(
            [str(gen.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
             "--python", str(Path(__file__).with_name("construire_blender.py")), "--", str(tmp / "zone.json")],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        journal, avant = [], t0
        for ligne in blender.stdout:
            journal.append(ligne)
            if ligne.startswith(">> "):
                z, x, y = map(int, ligne[3:].split(" ")[0].split("_"))
                bilan[(z, x, y)], avant = time.perf_counter() - avant, time.perf_counter()
                print("  " + ligne[3:].rstrip(), f"({bilan[(z, x, y)]:.1f} s)", flush=True)
        if blender.wait():
            raise SystemExit("".join(journal) + "\nBlender a échoué")
    return bilan


def coins(z, x, y):
    """Les quatre coins (sud-ouest, sud-est, nord-est, nord-ouest), m Lambert au mm : sommets de pyramide."""
    p = 1 << (pyramide.Z_FIN - z)
    return [[round(v, 3) for v in pyramide._sommet(i, j)]
            for i, j in ((x * p, (y + 1) * p), ((x + 1) * p, (y + 1) * p), ((x + 1) * p, y * p), (x * p, y * p))]


def source(S, z, x, y):
    """Maîtres (par rang dans le monde) puis « base », ceux qui ont fourni une maille ou un ouvrage à la tuile."""
    e, g = grilles._lire(z, x, y)
    poly, i0, j0, C, R, i, j, possede = grilles.rectangle(z, x, y)
    pas, (X0, Y0) = PAS[z], S["boite"]
    mos = S["f5"] if z == 15 else S["agr"][z]
    l, c = j - round(Y0 / pas), i - round(X0 / pas)
    dans = possede & (l >= 0) & (l < mos.shape[0]) & (c >= 0) & (c < mos.shape[1])
    bits = int(np.bitwise_or.reduce(S["bits"][z][l[dans], c[dans]], initial=0))
    noms = {S["maitres"][k] for k in range(len(S["maitres"])) if bits >> k & 1}
    noms |= {o[0] for o, _ in entites(S, z, x, y)}
    if z != 15:   # fond dragué posé à sa cote sur une maille sans F5 complet
        centres = ((i[possede] + 0.5) * pas, (j[possede] + 0.5) * pas)
        noms |= {m for m, _, p, _ in S["drague"] if poly.intersects(p) and shapely.contains_xy(p, *centres).any()}
    pris = np.zeros(possede.shape, bool)
    pris[dans] = ~np.isnan(mos[l[dans], c[dans]])
    return sorted(noms, key=S["maitres"].index) + (["base"] if (possede & ~np.isnan(g) & ~pris).any() else [])


def tuile_du_bati(x, y):
    """((z, x, y), coin sud-ouest) de la tuile écrite la plus fine, 15 puis 13, qui contient le point (m Lambert) ;
    (None, None) hors des tuiles écrites : même règle que les ouvrages (emprise)."""
    lat, lon = geo.monde_vers_geo(x, y)
    for n in (15, 13):
        t = (n, *pyramide.tuile(float(lat), float(lon), n))
        if ecrite(*t):
            return t, pyramide.coin_sud_ouest(*t)
    return None, None


VUS = {}   # distances des bâtiments vus de l'eau (visibilite.py), par maîtres de zone : une fois par lancement


def sol_affiche(maitre, sol):
    """Fonction (x, y) → cote du sol affiché : le terrain des grilles (sol_monde, bilinéaire entre les nœuds de
    terrain.glb ; `sol`, sol_maitre, là où le monde n'a pas de grille), et le dessus d'une dalle du maître qui couvre le
    point (generer.sol_visible). Le MNT maître lu par sol_maitre dans le contour (generer.sol_zone, nœuds aux coins des
    mailles) s'en écarte de quelques cm à 0,15 m (PDM-SILTNK-0206, 19/11/2026)."""
    dalles = [(o["geometry"], haut) for couche in ("LNDARE_A", "SLCONS_A") for o, haut in gen.cotes(maitre, couche)]
    arbre = shapely.STRtree([g for g, _ in dalles])

    def lire(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z = sol_monde(x, y)
        if np.isnan(z).any():
            z[np.isnan(z)] = sol(x[np.isnan(z)], y[np.isnan(z)])
        for point, dalle in zip(*arbre.query(shapely.points(x, y), predicate="intersects")):
            z[point] = max(z[point], dalles[dalle][1])
        return z
    return lire


def sol_source(fiches):
    """Sol de la source d'un bâtiment du maître, en m NM (bati.construire, bâtiment posé sur le sol 3D) : celui de
    outils/monde_s57/bati.py (cotes), `altitude_minimale_sol` de la BD TOPO ([sources].bati) − nm_ign69, par le cleabs
    en tête de SORIND ; à défaut la médiane du MNT du même dossier sur l'emprise, sur la même boîte. Seuls les
    attributs des dalles qui couvrent l'emprise sont lus."""
    from outils.chemins import SOURCES
    from outils.monde_s57 import bati as bati_s57, squelette
    codes, dalles, mnt = {f["zone"]["code"]: f for f in fiches.values() if "zone" in f}, {}, {}

    def sol(o):
        f = codes[o["id_monde"].split("-")[0]]
        dossier, nm, g = SOURCES / f["sources"]["bati"], f["niveaux"]["nm_ign69"], o["geometry"]
        cleabs = re.search(r"[A-Z]{8}\d{16}", o["SORIND"] or "")[0]
        x0, y0, x1, y1 = g.bounds
        lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
        theme = {"BATIMENT": "batiment", "RESERVOI": "reservoir"}[cleabs[:8]]
        for d in tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["fichiers"]:
            sud, ouest, nord, est = d["boite"]
            if (d["nom"].startswith(f"bdtopo/{theme}/") and sud < lat.max() and nord > lat.min()
                    and ouest < lon.max() and est > lon.min() and d["nom"] not in dalles):
                dalles[d["nom"]] = {p["properties"]["cleabs"]: p["properties"]["altitude_minimale_sol"]
                                    for p in json.loads((dossier / d["nom"]).read_bytes())["features"]}
        z = next(v[cleabs] for v in dalles.values() if cleabs in v)
        if z is not None:
            return z - nm
        rectangle = tuple(f["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max"))
        boite = rectangle if shapely.box(*rectangle).contains(g.centroid) else bati_s57.zone_du_bati(f).bounds
        if (dossier, boite) not in mnt:
            mnt[dossier, boite] = squelette.mosaique(dossier, "mnt", boite, bati_s57.PAS)[0]
        return bati_s57.mediane(mnt[dossier, boite], boite, g) - nm

    return sol


def placer(S, jumeaux=False):
    """Placements d'une zone : remarquables et grues de ses maîtres, bâti collé, sans doublon entre maîtres. Rend
    {"placements": {id: entrée de l'index}, "fichiers": {nom: octets} (remarquables/), "batis": {tuile: octets},
    "registre": {id du bâtiment: entrée de bati.construire}, "maitre": {id: maître}, "doublons": [(gardé, écarté)],
    "emprises": {id du bâtiment: emprise au maître}}. Bâti enrichi (bati_enrichi.py, nœuds en tête de bati.py) sauf
    `jumeaux` (contrôle : bâti de bati.py, sans écart de doublon)."""
    catalogue, maitres, fiches, soles, poses, objets, sorind = banque_choisir.catalogue(), {}, {}, {}, {}, [], {}
    affiches = {}
    for m in S["maitres"]:
        maitres[m], fiches[m] = gen.lire_maitre(MAITRES / m / "maitre.gpkg"), grilles._fiche(m)
        soles[m] = sol_maitre(fiches[m], gen.sol_zone(m, maitres[m]))   # sol du monde au point
        affiches[m] = sol_affiche(maitres[m], soles[m])   # base d'un bâtiment posé (bati.py)
        poses[m] = gen.placements(maitres[m], soles[m], fiches[m]["niveaux"])
        sorind |= {o["id_monde"]: o.get("SORIND") or "" for c in maitres[m].values() for o in c}
        objets += [(m, p["id_monde"], None, None, shapely.Point(*p["position"]), None, None) for p in poses[m]]
    gardes, doublons = dedoublonner(S, objets, sorind)
    ecartes = {e for _, e in doublons}
    placements, fichiers, maitre = {}, {}, {}
    for m in S["maitres"]:
        grues = {o["id_monde"]: o for o in maitres[m]["CRANES_P"]}
        for p in poses[m]:
            maitre[p["id_monde"]] = m
            if p["id_monde"] in ecartes:
                continue
            if p["id_monde"] in grues:   # modèle de la banque portuaire, à l'échelle de la hauteur de la grue
                echelle = ((grues[p["id_monde"]]["HEIGHT"] + fiches[m]["niveaux"]["pm95"] - p["cote"])
                           / catalogue[p["modele"]]["dimensions"]["hauteur"])
                octets = banque_portuaire.glb(p["modele"], echelle)
            else:
                octets = (gen.BANQUE / p["fichier"]).read_bytes()
            nom = p["fichier"].split("/", 1)[1]
            assert fichiers.setdefault(nom, octets) == octets, f"{nom} : octets différents d'un maître à l'autre"
            placements[p["id_monde"]] = {
                "modele": p["modele"], "fichier": p["fichier"], "x": round(p["position"][0], 3),
                "y": round(p["position"][1], 3), "rotation_deg": p["rotation_deg"], "cote": p["cote"],
                "reference_cote": p["reference_cote"], "collision": p["collision"], "radar": p["radar"],
                "epouse_terrain": p["epouse_terrain"], "anneau": "moyen" if p["id_monde"] in grues else "toujours"}
    # bâti collé : un seul appel pour tous les maîtres (une tuile peut en recevoir de deux), sol et PM de chacun
    couches = {c: [o for m in S["maitres"] for o in maitres[m][c]] for c in gabarit.BATI}
    maitre |= {o["id_monde"]: m for m in S["maitres"] for c in gabarit.BATI for o in maitres[m][c]}
    toutes = [(m, o["id_monde"], c, None, o["geometry"], None, None) for m in S["maitres"] for c in gabarit.BATI
              for o in maitres[m][c]]
    _, doublons_bati = dedoublonner(S, toutes, sorind) if not jumeaux else (None, [])   # jumeaux : contrôle seulement
    doublons += doublons_bati
    sans = {e for _, e in doublons_bati}
    couches = {c: [o for o in objs if o["id_monde"] not in sans] for c, objs in couches.items()}
    sols = {o["id_monde"]: soles[m] for m in S["maitres"] for c in gabarit.BATI for o in maitres[m][c]}
    grues = {i for m in S["maitres"] for i in (o["id_monde"] for o in maitres[m]["CRANES_P"])}
    pm95 = {o["id_monde"]: fiches[m]["niveaux"]["pm95"] for m in S["maitres"] for c in gabarit.BATI
            for o in maitres[m][c]}   # faîtage : HEIGHT sur la PM95 du maître qui fournit le bâtiment
    enrichir = None
    if not jumeaux:
        cle = tuple(S["maitres"])
        if cle not in VUS:
            t0 = time.perf_counter()
            VUS[cle] = visibilite.distances(couches, fiches, pm95)
            print(f"  bati vu de l'eau : {len(VUS[cle])} batiments a moins de {bati_enrichi.LIDAR:g} m, dont "
                  f"{sum(d <= bati_enrichi.DETAIL for d in VUS[cle].values())} a moins de {bati_enrichi.DETAIL:g} m "
                  f"({time.perf_counter() - t0:.0f} s)")
        enrichir = bati_enrichi.Enrichir(fiches, VUS[cle])
    batis, registre = bati.construire(
        couches, pm95, sols,
        [(i, p["modele"], gen.poser(gen.emprise_sol(gen.BANQUE / p["fichier"]), p["x"], p["y"], p["rotation_deg"]))
         for i, p in placements.items() if i not in grues], tuile_du_bati, gen.ENFOUISSEMENT, enrichir, sol_source(fiches),
        {o["id_monde"]: affiches[m] for m in S["maitres"] for c in gabarit.BATI for o in maitres[m][c]})
    for (z, x, y), octets in batis.items():
        placements[f"bati_{z}_{x}_{y}"] = {
            "modele": "bati", "fichier": f"remarquables/bati_{z}_{x}_{y}.glb", "x": pyramide.coin_sud_ouest(z, x, y)[0],
            "y": pyramide.coin_sud_ouest(z, x, y)[1], "rotation_deg": 0.0, "cote": 0.0, "reference_cote": "absolue",
            **gen.DRAPEAUX, "collision": False, "anneau": "moyen"}
        fichiers[f"bati_{z}_{x}_{y}.glb"] = octets
    couverts = shapely.union_all([o["geometry"] for objs in couches.values() for o in objs
                                  if registre[o["id_monde"]].get("motif", "").startswith("couvert")])
    r = {"placements": placements, "fichiers": fichiers, "batis": batis, "registre": registre, "maitre": maitre,
         "doublons": doublons, "couverts": couverts, "maitres": list(S["maitres"]),
         "emprises": {o["id_monde"]: o["geometry"] for objs in couches.values() for o in objs}}
    return r if jumeaux else habiller(S, r, maitres, fiches, soles)


def habiller(S, r, maitres, fiches, soles):
    """Décor, portiques et mobilier des quais des maîtres habillés (en tête du fichier), ajoutés au résultat de placer :
    placements, fichiers, et r["habillage"] = {"poses" gardées, "doublons", "hors" (mobilier hors des tuiles écrites),
    "registre" (decor.coller)}."""
    absolu = lambda x, y: ((), (0, 0))   # placement à sa position Lambert : aucune tuile
    poses = []   # (maître, genre, placement ou pose de decor.mobilier, octets)
    for m in S["maitres"]:   # portiques et ponts lointains de la fiche de chaque maître ; le reste, des maîtres habillés
        palette, fiche, maitre = S["habillage"].get(m, (None,))[0], fiches[m], maitres[m]
        if m in S["habillage"]:
            poses += [(m, "decor", p, o) for p, o in decor.modeles(fiche, palette, absolu)[0]]
        poses += [(m, "portique", p, (gen.BANQUE / p["fichier"]).read_bytes())
                  for (p,) in decor.portiques(fiche, soles[m], absolu)]
        if m not in S["habillage"]:
            continue
        tetes = gen.tetes_ducs([(o["id_monde"], o["geometry"].x, o["geometry"].y, o["CATMOR"], o["x3d_hauteur"])
                                for o in maitre["MORFAC_P"]])
        ducs = {o["id_monde"]: (o["geometry"].x, o["geometry"].y, tetes[o["id_monde"]])
                for o in maitre["MORFAC_P"] if o["id_monde"] in tetes}
        poses += [(m, p[0], p, None) for p in decor.mobilier(fiche, maitre, soles[m], ducs, gen.RAYONS["MORFAC"])]
    # rien ne se crée deux fois : une pose par objet « <maître>-<genre>-<rang> » (genre = classe de dedoublonner)
    point = lambda p: shapely.Point(p[1], p[2]) if isinstance(p, tuple) else shapely.Point(*p["position"])
    objets = [(m, f"{m}-{genre}-{k}", None, None, point(p), None, None) for k, (m, genre, p, _) in enumerate(poses)]
    gardes, doublons = dedoublonner(S, objets, {})
    gardes = {o[1] for o in gardes}
    ici = [q for k, q in enumerate(poses) if f"{q[0]}-{q[1]}-{k}" in gardes]
    ecartes = [q for k, q in enumerate(poses) if f"{q[0]}-{q[1]}-{k}" not in gardes]
    for m, genre, p, octets in ici:
        if isinstance(p, dict):   # décor et portiques
            nom = p["fichier"].split("/", 1)[1]
            assert p["id_monde"] not in r["placements"], f"{p['id_monde']} : deux fois"
            assert r["fichiers"].setdefault(nom, octets) == octets, f"{nom} : octets différents d'un maître à l'autre"
            r["placements"][p["id_monde"]] = {
                "modele": p["modele"], "fichier": p["fichier"], "x": round(p["position"][0], 3),
                "y": round(p["position"][1], 3), "rotation_deg": p["rotation_deg"], "cote": p["cote"],
                "reference_cote": p["reference_cote"], "collision": p["collision"], "radar": p["radar"],
                "epouse_terrain": p["epouse_terrain"],
                "anneau": p.get("anneau", "proche" if genre == "decor" else "moyen")}
    mobilier = [p for _, _, p, octets in ici if octets is None]
    hors = [p for p in mobilier if tuile_du_bati(p[1], p[2])[0] is None]
    colles, registre = decor.coller(mobilier, tuile_du_bati)
    for z, x, y, p, octets in colles:
        coin = pyramide.coin_sud_ouest(z, x, y)
        r["placements"][p["id_monde"]] = {
            "modele": p["modele"], "fichier": p["fichier"], "x": round(coin[0] + p["position"][0], 3),
            "y": round(coin[1] + p["position"][1], 3), "rotation_deg": p["rotation_deg"], "cote": p["cote"],
            "reference_cote": p["reference_cote"], "collision": p["collision"], "radar": p["radar"],
            "epouse_terrain": p["epouse_terrain"], "anneau": "proche"}
        r["fichiers"][p["fichier"].split("/", 1)[1]] = octets
    r["placements"] = dict(sorted(r["placements"].items()))
    r["habillage"] = {"poses": ici, "doublons": doublons, "ecartes": ecartes, "hors": hors, "registre": registre}
    print(f"  habillage : {sum(q[1] == 'decor' for q in ici)} decors, {sum(q[1] == 'portique' for q in ici)} portiques, "
          f"{len(mobilier)} poses de mobilier en {len(colles)} fichiers ; doublons {doublons or 'aucun'} ; mobilier hors "
          f"des tuiles ecrites : {len(hors)}")
    return r


def livrer(zones):
    """Écrit remarquables/ (refait en entier) ; rend les placements de toutes les zones, triés par identifiant."""
    shutil.rmtree(REMARQUABLES, ignore_errors=True)
    REMARQUABLES.mkdir(parents=True)
    placements, fichiers = {}, {}
    for r in zones:
        assert not placements.keys() & r["placements"].keys(), "placement dans deux zones"
        placements |= r["placements"]
        for nom, octets in r["fichiers"].items():
            assert fichiers.setdefault(nom, octets) == octets, f"{nom} : octets différents d'une zone à l'autre"
    for nom, octets in fichiers.items():
        (REMARQUABLES / nom).write_bytes(octets)
    return dict(sorted(placements.items()))


def indexer(monde, preparees, placements):
    """Écrit tuiles/index.json (format 2) : toutes les tuiles de la fiche du monde dont la grille existe."""
    entrees = {}
    for zone in monde["zones"]:
        S = preparees[zone["nom"]]
        for z in (9, 11, 13, 15):
            for x, y in zone[f"tuiles_{z}"]:
                d = dossier(z, x, y)
                if (z, x, y) in entrees or not (d / "altitude.json").exists():
                    continue
                fichiers = sorted(f.name for f in d.iterdir())
                entrees[(z, x, y)] = {"z": z, "x": x, "y": y, "coins": coins(z, x, y),
                                      "fichiers": [f for f in GLB[:1] if f in fichiers] + [f for f in fichiers
                                                                                           if f != GLB[0]],
                                      "source": source(S, z, x, y)}
    tuiles = [entrees[t] for t in sorted(entrees, key=lambda t: (t[0], t[2], t[1]))]
    (SORTIE / "index.json").write_bytes(gen.texte({"format": 2, "tuiles": tuiles, "placements": placements}))
    return tuiles


def lire_glb(chemin):
    """{nom: (sommets (Est, Nord, haut), triangles)} des nœuds à maillage d'un .glb (generer.lire_glb, triangles en plus)."""
    gen.lire_glb(chemin)   # .glb entier, aucun nœud déplacé
    octets = chemin.read_bytes()
    taille = struct.unpack_from("<I", octets, 12)[0]
    gltf, binaire, sortie = json.loads(octets[20:20 + taille]), octets[20 + taille + 8:], {}
    for noeud in gltf["nodes"]:
        if "mesh" in noeud:
            ps, ts, r = [], [], 0
            for q in gltf["meshes"][noeud["mesh"]]["primitives"]:
                ps.append(gen.tableau(gltf, binaire, q["attributes"]["POSITION"]).astype(float))
                ts.append(gen.tableau(gltf, binaire, q["indices"]).astype(int).reshape(-1, 3) + r)
                r += len(ps[-1])
            p = np.concatenate(ps)
            sortie[noeud["name"]] = (np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]), np.concatenate(ts))
    return sortie


def apparies(a, b, tolerance):
    """Pour chaque point de a (n × 3), vrai s'il a un point de b à moins de `tolerance` en plan et en cote."""
    if not len(a) or not len(b):
        return np.zeros(len(a), bool)
    qa, qb = shapely.STRtree(shapely.points(b[:, :2])).query(shapely.points(a[:, :2]), predicate="dwithin",
                                                            distance=tolerance)
    ok = np.zeros(len(a), bool)
    ok[qa[np.abs(a[qa, 2] - b[qb, 2]) <= tolerance]] = True
    return ok


def controler_terrain(S, tuiles):
    """Sommets à leur nœud et à sa cote (ou au ZH, coupe de bisect_plane), faces sur les mailles du masque, bords
    communs de deux voisines du même niveau identiques."""
    lus, pire, bas, poids = {}, 0.0, 0, {}
    for t in tuiles:
        if not (dossier(*t) / "terrain.glb").exists():
            continue
        z, pas = t[0], PAS[t[0]]
        N, masque, i0, j0, abaisse = noeuds(S, *t)
        (p, tri), = lire_glb(dossier(*t) / "terrain.glb").values()
        monde = p + (*pyramide.coin_sud_ouest(*t), 0.0)
        u, v = monde[:, 0] / pas - 0.5 - i0, monde[:, 1] / pas - 0.5 - j0   # indices de nœud, fractionnaires
        # en plan : 1 mm, plus le pas des flottants du .glb (float32 : 3,9 mm à 51 km du coin, niveau 9)
        tol = 1e-3 + float(np.spacing(np.float32(np.abs(p[:, :2]).max())))
        sur = (np.abs(u - np.round(u)) * pas < tol) & (np.abs(v - np.round(v)) * pas < tol)
        cote = N[1:-1, 1:-1][np.round(v[sur]).astype(int), np.round(u[sur]).astype(int)]
        assert not np.isnan(cote).any(), (t, "sommet sur un nœud sans cote")
        coupe = ~sur | (np.abs(p[:, 2] - S["zh"]) < 1e-5)   # coupe au ZH, parfois au droit d'un nœud non gardé
        ecart = max(np.abs(p[sur & ~coupe, 2] - cote[~coupe[sur]]).max(), np.abs(p[coupe, 2] - S["zh"]).max(initial=0.0))
        assert (np.abs(cote[coupe[sur]] - S["zh"]) <= 0.1 + 1e-3).all(), (t, "coupe au ZH loin de la cote du nœud")
        assert ecart < 1e-3, (t, "sommet hors de la cote de la grille", ecart)
        gu, gv = np.floor(u[tri].mean(axis=1)).astype(int), np.floor(v[tri].mean(axis=1)).astype(int)
        assert ((gu >= 0) & (gu < masque.shape[1]) & (gv >= 0) & (gv < masque.shape[0])).all()
        assert masque[gv, gu].all(), (t, "face sur une maille hors du masque (NaN ou à la voisine)")
        pire = max(pire, ecart)
        bas += int(abaisse[1:-1, 1:-1][np.round(v[sur]).astype(int), np.round(u[sur]).astype(int)].sum())
        lus[t] = (monde, masque, i0, j0, u + i0, v + j0, tol / pas, tol - 1e-3)
        poids[t] = len(tri)
    print(f"controle : terrain de {len(lus)} tuiles, sommets des noeuds a la cote de la grille, ceux de la coupe "
          f"au ZH : ecart max {pire * 1000:.3f} mm ; {bas} sommets sous une dalle (generer.sol) ; aucune face hors "
          "des mailles du masque")
    paires = 0
    for (z, x, y) in lus:
        for dx, dy in ((1, 0), (0, 1)):
            b = (z, x + dx, y + dy)
            if b not in lus:
                continue
            pa, pb = commun(lus[(z, x, y)], lus[b])
            tol = 1e-3 + lus[(z, x, y)][7] + lus[b][7]   # 1 mm et les deux arrondis float32
            assert len(pa) and len(pa) == len(pb) and apparies(pa, pb, tol).all() and apparies(pb, pa, tol).all(), \
                ((z, x, y), b, len(pa), len(pb))
            paires += 1
            print(f"controle : bord commun {z}/{x}/{y} - {b[0]}/{b[1]}/{b[2]} : {len(pa)} sommets identiques des deux "
                  f"cotes (tolerance {tol * 1000:.2f} mm)")
    return poids, paires


def commun(a, b):
    """Sommets de deux tuiles voisines posés sur leur bord commun : arêtes du réseau entre une maille de l'une et une
    maille de l'autre, et leurs nœuds."""
    def mailles(t):
        _, masque, i0, j0, _, _, _, _ = t
        jj, ii = np.nonzero(masque)
        return set(zip((ii + i0).tolist(), (jj + j0).tolist()))
    ma, mb = mailles(a), mailles(b)
    aretes, noeuds_ = set(), set()
    for gi, gj in ma:   # arête d'une maille de a avec la maille voisine de b : (nœud de départ, sens)
        for (di, dj), arete in (((1, 0), (gi + 1, gj, "v")), ((-1, 0), (gi, gj, "v")),
                                ((0, 1), (gi, gj + 1, "h")), ((0, -1), (gi, gj, "h"))):
            if (gi + di, gj + dj) in mb:
                aretes.add(arete)
                noeuds_ |= {arete[:2], (arete[0] + (arete[2] == "h"), arete[1] + (arete[2] == "v"))}

    def sur_bord(t):
        monde, _, _, _, U, V, tol, _ = t
        ru, rv = np.round(U), np.round(V)
        eu, ev = np.abs(U - ru) < tol, np.abs(V - rv) < tol
        garde = [(eu[k] and ev[k] and (int(ru[k]), int(rv[k])) in noeuds_)
                 or (ev[k] and not eu[k] and (int(np.floor(U[k])), int(rv[k]), "h") in aretes)
                 or (eu[k] and not ev[k] and (int(ru[k]), int(np.floor(V[k])), "v") in aretes) for k in range(len(U))]
        return np.unique(np.round(monde[garde], 4), axis=0)
    return sur_bord(a), sur_bord(b)


def mesure(g):
    """Longueur d'une ligne, aire d'une surface, 1 pour un point."""
    return {0: 1.0, 1: g.length, 2: g.area}[int(shapely.get_dimensions(g))]


def cle_catmor(catmor):
    """Clé de RAYONS_CATMOR d'un MORFAC, comme generer.rayons : le coffre (7) d'abord, sinon le premier CATMOR."""
    liste = catmor.split(",")
    return "7" if "7" in liste else liste[0]


def controler_rayons(S, tuiles):
    """Rayon de chaque MORFAC construit (sommet le plus loin de son point au maître) égal à RAYONS_CATMOR de son CATMOR
    (RAYON_PIEU sans entrée) ; le coffre (CATMOR 7) dans flottants.glb et dans aucun ouvrages.glb."""
    points = {o[1]: o[4] for o in S["objets"] if o[1] in S["catmor"]}
    loin, ou = {}, {}
    for t in tuiles:
        if t[0] not in (13, 15):
            continue
        for f in GLB[1:]:
            if (dossier(*t) / f).exists():
                for nom, (p, _) in lire_glb(dossier(*t) / f).items():
                    if nom in S["catmor"]:
                        c = shapely.get_coordinates(points[nom])[0]
                        xy = p[:, :2] + pyramide.coin_sud_ouest(*t)
                        loin[nom] = max(loin.get(nom, 0.0), float(np.hypot(*(xy - c).T).max()))
                        ou.setdefault(nom, set()).add(f)
    comptes = {}
    for nom, r in loin.items():
        cle = cle_catmor(S["catmor"][nom])
        attendu = gen.RAYONS_CATMOR.get(cle, gen.RAYON_PIEU)
        assert abs(r - attendu) < 1e-3, (nom, S["catmor"][nom], r, attendu)
        assert ou[nom] == ({"flottants.glb"} if cle == "7" else {"ouvrages.glb"}), (nom, cle, ou[nom])
        comptes[cle] = comptes.get(cle, 0) + 1
    print(f"controle : rayon de {len(loin)} MORFAC egal a RAYONS_CATMOR de leur CATMOR {dict(sorted(comptes.items()))} "
          f"(1 mm) ; coffres (7) dans flottants.glb seul")


def controler_ouvrages(S, tuiles):
    """Chaque id_monde construit une fois ; morceaux sommés égaux à l'objet ; Le Havre et Port 2000 : sommets à la
    place de l'ancien découpage (ANCIEN, <zone>/tuiles/1000, lus en place), tous les objets en écart listés."""
    polys = {t: emprise(*t) for t in tuiles if t[0] in (13, 15)}
    if not polys:
        return
    union = shapely.union_all(list(polys.values()))
    ecartes = {e for _, e in S["doublons"]}
    neufs, prevus = {}, {}
    for t in polys:
        noms = set()
        for f in GLB[1:]:
            if (dossier(*t) / f).exists():
                for nom, (p, _) in lire_glb(dossier(*t) / f).items():
                    if not nom.endswith("-colonly"):
                        neufs.setdefault(nom, []).append((p + (*pyramide.coin_sud_ouest(*t), 0.0), polys[t]))
                        noms.add(nom)
        attendus = {o[1] for o, _ in entites(S, *t)}
        assert noms == attendus, (t, sorted(noms ^ attendus))
        for o, m in entites(S, *t):
            prevus.setdefault((o[1], id(o[4])), [o[4], 0.0])[1] += mesure(m)
    assert not ecartes & set(neufs), "doublon construit"
    pire = 0.0
    for (id_monde, _), (g, somme) in prevus.items():
        attendu = mesure(g.intersection(union)) if shapely.get_dimensions(g) else 1.0
        pire = max(pire, abs(somme - attendu))
        assert abs(somme - attendu) < 1e-4, (id_monde, somme, attendu)
    print(f"controle : {len(neufs)} id_monde dans les tuiles de 15 et de 13, ceux de leurs morceaux et eux seuls dans chaque "
          f"tuile, aucun des {len(S['doublons'])} doublons construit ; {len(prevus)} pieces coupees : longueurs et aires "
          f"des morceaux sommees egales a la piece dans les tuiles a {pire:.2e} pres (m ou m2), points une fois")
    anciens = {}
    for zone in ("le_havre", "port_2000"):
        for d in sorted((ANCIEN / zone / "tuiles" / "1000").iterdir()):
            i, j = map(int, d.name.split("_"))
            for f in GLB[1:]:
                if (d / f).exists():
                    for nom, (p, _) in lire_glb(d / f).items():
                        if not nom.endswith("-colonly"):
                            anciens.setdefault(nom, []).append(p + (i * 1000.0, j * 1000.0, 0.0))
    dedans, du_maitre = union.buffer(-1e-3), {}
    for o in S["objets"]:
        du_maitre.setdefault(o[1], []).append(shapely.get_coordinates(o[4]))
    compares, sommets, ecarts, pire_centre, par_catmor = 0, 0, [], 0.0, {}
    for nom, paquets in sorted(neufs.items()):
        if nom.split("-")[0] not in ("LHV", "PDM"):
            continue
        if nom not in anciens:
            ecarts.append(f"{nom} : absent de l'ancien decoupage")
            continue
        neuf = np.concatenate([p[shapely.distance(shapely.points(p[:, :2]), poly.boundary) > 1e-3]
                               for p, poly in paquets])   # hors de la coupe d'une tuile
        ancien = np.concatenate(anciens[nom])
        if "-MORFAC-" in nom:   # règle par le CATMOR du maître, jamais par le résultat (pas de repli au centre)
            cle = cle_catmor(S["catmor"][nom])
            if cle not in ("1", "2"):   # lot morfac : l'ancien découpage garde l'ancien rayon, seul le centre se compare (1 cm)
                d = float(np.hypot(*(neuf[:, :2].mean(axis=0) - ancien[:, :2].mean(axis=0))))
                if d > 0.01:
                    ecarts.append(f"{nom} : centre ecarte de {d:.4f} m")
                pire_centre = max(pire_centre, d)
                par_catmor.setdefault(f"{cle} (centre)", [nom.split("-")[0], 0])[1] += 1
                continue
            par_catmor.setdefault(f"{cle} (mm)", [nom.split("-")[0], 0])[1] += 1
        # coupe de l'ancien carré de 1 km : sommet sur une ligne du kilomètre qui n'est pas un sommet du maître (un
        # sommet du maître peut y tomber : PDM-LNDARE-0047 et PDM-SLCONS-0038 à x = 610 000)
        sommet = shapely.dwithin(shapely.points(ancien[:, :2]), shapely.multipoints(np.concatenate(du_maitre[nom])), 1e-3)
        coupe = (np.minimum(ancien[:, :2] % 1000.0, 1000.0 - ancien[:, :2] % 1000.0) < 1e-3).any(axis=1) & ~sommet
        a = apparies(neuf, ancien, 1e-3)   # neuf contre tout l'ancien, coupes comprises
        ancien = ancien[~coupe & shapely.contains_xy(dedans, ancien[:, 0], ancien[:, 1])]
        b = apparies(ancien, np.concatenate([p for p, _ in paquets]), 1e-3)
        if not (a.all() and b.all()):
            ecarts.append(f"{nom} : {int((~a).sum())} sommets neufs sans ancien {np.round(neuf[~a][:2], 3).tolist()}, "
                          f"{int((~b).sum())} anciens sans neuf {np.round(ancien[~b][:2], 3).tolist()}")
        compares, sommets = compares + 1, sommets + len(neuf) + len(ancien)
    for e in ecarts:
        print("  ecart a l'ancien decoupage :", e)
    assert not ecarts, f"{len(ecarts)} ouvrages en ecart a l'ancien decoupage"
    print(f"controle : {compares} ouvrages de Le Havre et Port 2000 a la place de l'ancien decoupage au mm "
          f"({sommets} sommets apparies dans les deux sens, coupes de tuile exclues)")
    print(f"controle : MORFAC par CATMOR {dict(sorted(par_catmor.items()))} ; ducs-d'Albe (1, 2) au mm, les autres au meme "
          f"centre a {pire_centre:.2e} m pres (1 cm), leur rayon par controler_rayons")


def primitives(octets, noeud="corps"):
    """({matériau: sommets (Est, Nord, haut)}, glTF) des primitives d'un nœud du .glb d'un bâti (octets) ; {} sans ce
    nœud (bâti : nœuds en tête de bati.py)."""
    taille = struct.unpack_from("<I", octets, 12)[0]
    gltf, binaire = json.loads(octets[20:20 + taille]), octets[20 + taille + 8:]
    sortie = {}
    maillage = next((gltf["meshes"][n["mesh"]] for n in gltf["nodes"] if n.get("name") == noeud and "mesh" in n),
                    {"primitives": []})
    for q in maillage["primitives"]:
        p = gen.tableau(gltf, binaire, q["attributes"]["POSITION"]).astype(float)
        sortie[gltf["materials"][q["material"]]["name"]] = np.column_stack([p[:, 0], -p[:, 2], p[:, 1]])
    return sortie, gltf


def sommets(r):
    """{id: sommets (m Lambert, cote) de chaque bâtiment construit} d'un résultat de placer, d'après ses plages."""
    sortie = {}
    for t, octets in r["batis"].items():
        prim, _ = primitives(octets)
        coin = np.array([*pyramide.coin_sud_ouest(*t), 0.0])
        for i, e in r["registre"].items():
            if tuple(e.get("tuile", ())) == t:
                sortie[i] = np.concatenate([prim[nom][a:a + k] + coin for nom, (a, k, _, _) in e["plages"].items()])
    return sortie


def controler_placements(resultats, complets, placements):
    """Chaque placement une fois, son fichier présent, chaque .glb de remarquables/ nommé par un placement ; Le Havre et
    Port 2000 : remarquables et grues de l'ancien découpage (ANCIEN, <zone>/tuiles/1000, lus en place) à la
    même position (mm), au même cap, à la même cote (pied « sol » hors du contour de son maître : au terrain du monde),
    mêmes drapeaux, fichier aux mêmes octets, et aucun de plus que les amers de l'urbanisme, hors du rectangle de leur
    maître ; bâti : chaque bâtiment construit une fois dans le nœud « corps », son détail sur son emprise, sommets de
    bati.py (`complets`) au pied des murs près, images présentes."""
    racine = SORTIE.parent
    ecrit = json.loads((SORTIE / "index.json").read_text(encoding="utf-8"))["placements"]
    assert ecrit == placements and list(ecrit) == sorted(ecrit), "placements de index.json"
    assert all((racine / p["fichier"]).is_file() for p in placements.values()), "fichier de placement absent"
    assert {f"remarquables/{f.name}" for f in REMARQUABLES.iterdir()} == {p["fichier"] for p in placements.values()}, \
        "un .glb de remarquables/ sans placement, ou un placement sans fichier"
    ecartes = {e for r in resultats for _, e in r["doublons"]}
    anciens = {}
    for zone in ("le_havre", "port_2000"):
        for d in sorted((ANCIEN / zone / "tuiles" / "1000").iterdir()):
            i, j = map(int, d.name.split("_"))
            if (d / "mobilier.json").exists():
                for p in json.loads((d / "mobilier.json").read_text(encoding="utf-8"))["placements"]:
                    if p["modele"] not in ("decor", "mobilier", "bati") and not p["modele"].startswith("portique"):
                        anciens[p["id_monde"]] = (zone, p, i * 1000.0, j * 1000.0)
    pire_pos = pire_autre = 0.0
    catalogue, retouches, au_monde = banque_choisir.catalogue(), [], []
    zones = {"LHV": "le_havre", "PDM": "port_2000"}
    fiches = {z: grilles._fiche(z) for z in zones.values()}

    def cote_sol(i, n):   # pied « sol » hors du contour de son maître : le terrain que le monde dessine (sol_maitre)
        if n["reference_cote"] != "sol" or shapely.Polygon(fiches[zones[i.split("-")[0]]]["emprise"]["contour"]).contains(
                shapely.Point(n["x"], n["y"])):
            return None
        au_monde.append(i)
        return float(sol_monde(np.array([n["x"]]), np.array([n["y"]]))[0])
    for i, (zone, a, dx, dy) in sorted(anciens.items()):
        if i in ecartes:
            continue
        n = placements[i]
        attendu = cote_sol(i, n)
        pire_pos = max(pire_pos, abs(n["x"] - a["position"][0] - dx), abs(n["y"] - a["position"][1] - dy))
        pire_autre = max(pire_autre, abs(n["cote"] - (a["cote"] if attendu is None else attendu)),
                         abs(n["rotation_deg"] - a["rotation_deg"]))
        assert pire_pos <= 1e-3 and pire_autre < 1e-6, (i, n, a)
        assert (n["fichier"], n["reference_cote"], n["collision"], n["radar"], n["epouse_terrain"]) == (
            a["fichier"], a["reference_cote"], a["collision"], a["radar"], a["epouse_terrain"]), (i, n, a)
        if catalogue.get(n["modele"], {}).get("charte", {}).get("otes"):   # partie ôtée depuis l'ancien découpage
            retouches.append(f"{i} {n['modele']} : " + " ; ".join(o["motif"] for o in catalogue[n["modele"]]["charte"]["otes"]))
            continue
        assert (racine / n["fichier"]).read_bytes() == (ANCIEN / zone / a["fichier"]).read_bytes(), (i, "octets")
    # amers faits de zéro (MuMa, ENSM : [[terre.ajouts]] des maîtres, absents de l'ancien découpage) : posés à la cote du
    # pied de leur fiche, charte.origine_ign69_m du catalogue moins le niveau moyen de la zone de leur maître, absolue
    neufs = sorted(i for i in placements if i.split("-")[0] in zones and i not in anciens
                   and catalogue[placements[i]["modele"]]["provenance"].startswith("modélisé de zéro"))
    for i in neufs:
        n, e = placements[i], catalogue[placements[i]["modele"]]
        nm = grilles._fiche(zones[i.split("-")[0]])["niveaux"]["nm_ign69"]
        assert n["reference_cote"] == "absolue" and abs(n["cote"] - (e["charte"]["origine_ign69_m"] - nm)) < 1e-9, (i, n, e["charte"])
    # urbanisme visible (§ 7.5.2, « Port d'une ville ») : amers hors du rectangle de leur maître, absents de l'ancien
    # découpage, pied au sol du monde ou à la cote de leur fiche
    rectangle = lambda i: shapely.box(*(fiches[zones[i.split("-")[0]]]["emprise"][k]
                                        for k in ("x_min", "y_min", "x_max", "y_max")))
    en_plus = sorted(i for i in placements if i.split("-")[0] in zones and i not in anciens and i not in neufs)
    urbanisme = [i for i in en_plus if not rectangle(i).contains(shapely.Point(placements[i]["x"], placements[i]["y"]))]
    for i in urbanisme:
        n, attendu = placements[i], cote_sol(i, placements[i])
        if attendu is None:
            attendu = catalogue[n["modele"]]["charte"]["origine_ign69_m"] - fiches[zones[i.split("-")[0]]]["niveaux"]["nm_ign69"]
        assert abs(n["cote"] - attendu) < 1e-6, (i, n, attendu)
    assert not set(en_plus) - set(urbanisme), f"placements sans ancien : {sorted(set(en_plus) - set(urbanisme))}"
    print(f"controle : {len(placements)} placements une fois, fichiers presents et eux seuls ; {len(anciens)} remarquables "
          f"et grues de Le Havre et Port 2000 de l'ancien decoupage retrouves (doublons ecartes : "
          f"{sorted(i for i in anciens if i in ecartes)}), position au mm (ecart max {pire_pos:.2e} m), cap et cote "
          f"(ecart max {pire_autre:.2e}), drapeaux, octets des fichiers (hors parties otees : {retouches or 'aucune'}) ; aucun de plus ; amers faits de zero a la cote de "
          f"leur fiche : {[(i, placements[i]['cote']) for i in neufs]} ; pieds au sol hors du contour de leur maitre, au "
          f"terrain du monde : {sorted(set(au_monde))} ; urbanisme hors du rectangle : {urbanisme}")
    registre, maitre, emprises = {}, {}, {}
    palette = json.loads(bati.PALETTE.read_text(encoding="utf-8"))
    for r in resultats:
        registre |= r["registre"]
        maitre |= r["maitre"]
        emprises |= r["emprises"]
    # sommets du détail : hors de l'emprise simplifiée (TOLERANCE) d'au plus la saillie, que l'onglet de shapely
    # (limite 5, valeur par défaut) peut quintupler à un angle aigu
    marge = bati.TOLERANCE + 5 * bati_enrichi.SAILLIE + 1e-3
    vus, fichiers, details, enrichis = 0, 0, 0, {i for i, e in registre.items() if "enrichi" in e}
    for r in resultats:
        for t, octets in r["batis"].items():
            assert (REMARQUABLES / f"bati_{t[0]}_{t[1]}_{t[2]}.glb").read_bytes() == octets
            ici = {i: e for i, e in registre.items() if tuple(e.get("tuile", ())) == t}
            coin = np.array([*pyramide.coin_sud_ouest(*t), 0.0])
            prims = {}
            for noeud, plages in (("corps", "plages"), ("detail", "plages_detail")):
                prim, gltf = prims[noeud] = primitives(octets, noeud)
                assert {nom for e in ici.values() for nom in e.get(plages, {})} == set(prim), (t, noeud)
                for nom, v in prim.items():
                    debut = 0
                    for a, k, i in sorted((e[plages][nom][0], e[plages][nom][1], i) for i, e in ici.items()
                                          if nom in e.get(plages, {})):
                        assert a == debut, (t, noeud, nom, i)   # les plages recouvrent la primitive, sans trou
                        debut += k
                    assert debut == len(v), (t, noeud, nom)
                    genre, cle = nom.split("_", 1)
                    materiau = next(m for m in gltf["materials"] if m["name"] == nom)["pbrMetallicRoughness"]
                    image = genre == "rdc" or bool(palette["murs" if genre == "mur" else "toits"][cle].get("image"))
                    assert ("baseColorTexture" in materiau) == image, (t, nom)
            assert [n["name"] for n in gltf["nodes"]] == ["corps", "detail"][:1 + bool(prims["detail"][0])], t
            assert len(gltf.get("images", [])) == sum("baseColorTexture" in m["pbrMetallicRoughness"] for m in gltf["materials"])
            for i, e in ici.items():   # bâtiment enrichi : corps sur son emprise, détail autour et sous son faîtage
                if i not in enrichis:
                    continue
                corps = np.concatenate([prims["corps"][0][nom][a:a + k] + coin for nom, (a, k, _, _) in e["plages"].items()])
                assert shapely.distance(shapely.points(corps[:, :2]), emprises[i]).max() <= bati.TOLERANCE + 1e-3, i
                if "plages_detail" in e:
                    assert e["enrichi"]["detail"], i
                    d = np.concatenate([prims["detail"][0][nom][a:a + k] + coin
                                        for nom, (a, k, _, _) in e["plages_detail"].items()])
                    assert shapely.distance(shapely.points(d[:, :2]), emprises[i]).max() <= marge, i
                    assert d[:, 2].max() <= corps[:, 2].max() + 1e-3, i
                    details += 1
            vus, fichiers = vus + len(ici), fichiers + 1
    assert vus == sum("tuile" in e for e in registre.values()), "un bâtiment construit dans aucun fichier"
    # Bâti livré face au bâti de bati.py sans enrichissement ni écart de doublon, sur le même sol (`complets` :
    # placer(S, True)). La comparaison à l'ancien découpage (Pytheas, tuiles de 1 km) est retirée : les maîtres de
    # l'édition 4 s'en écartent déjà (9 960 sommets au commit 7673266) et le sol du monde au point (sol_maitre) la rend
    # caduque. Un bâtiment livré non enrichi a les sommets de son jumeau de bati.py au mm.
    livre, complet = {}, {}
    for z in resultats:
        livre |= sommets(z)
    for z in complets:
        complet |= sommets(z)
    egaux = 0
    for i, v in livre.items():
        if i not in enrichis:
            c = complet[i]
            assert c.shape == v.shape and np.abs(v - c).max() < 1e-3, i
            egaux += 1
    doublons = {e for r in resultats for _, e in r["doublons"]}
    assert set(complet) - set(livre) <= doublons, sorted(set(complet) - set(livre) - doublons)[:5]
    # sol du monde au point (sol_maitre) : faîtage dessous, non construit (registre) ; égout dessous, toit seul dehors
    sous_toit = sorted(i for i, e in registre.items() if e.get("motif", "").startswith("faîtage sous"))
    sous_egout = sum(e["bas"] < e["sol"] - gen.ENFOUISSEMENT - 1e-6 for e in registre.values() if "bas" in e)
    poses = collections.Counter(i.split("-")[0] for i, e in registre.items() if "pose_sol" in e)
    print(f"controle : {vus} batiments construits une fois dans le noeud corps, plages des registres = primitives des "
          f"{fichiers} .glb (corps et detail), images des murs presentes ; {len(enrichis)} enrichis (corps sur leur "
          f"emprise), dont {details} avec un noeud detail sur leur emprise (a {marge:.2f} m) et sous leur faitage ; "
          f"{egaux} non enrichis aux sommets de bati.py au mm ; {len(set(complet) - set(livre))} doublons ecartes ; "
          f"sol du monde : {len(sous_toit)} non construits, faitage dessous {sous_toit[:10]}, poses sur lui (pose_sol) "
          f"{dict(sorted(poses.items()))}, {sous_egout} construits a l'egout dessous (toit seul hors de terre)")


def controler_habillage(resultats, placements):
    """Décor et portiques de l'ancien découpage (ANCIEN, <zone>/tuiles/1000, lus en place) à la même position
    (mm), même cap, même cote, mêmes drapeaux, mêmes octets, aucun de plus ; mobilier collé : sommets à la même place,
    au mm, dans les deux sens, hors doublons et poses hors des tuiles écrites (listés) ; anneaux."""
    anciens, vieux, neufs, retires = {}, {}, {}, {}
    for zone in ("le_havre", "port_2000"):
        for d in sorted((ANCIEN / zone / "tuiles" / "1000").iterdir()):
            i, j = map(int, d.name.split("_"))
            if not (d / "mobilier.json").exists():
                continue
            for p in json.loads((d / "mobilier.json").read_text(encoding="utf-8"))["placements"]:
                if p["id_monde"].startswith(("decor_", "portique_")):
                    anciens[p["id_monde"]] = (zone, p, i * 1000.0, j * 1000.0)
                elif p["modele"] == "mobilier":
                    for nom, v in primitives((ANCIEN / zone / p["fichier"]).read_bytes())[0].items():
                        vieux.setdefault(nom, []).append(v + (i * 1000.0 + p["position"][0],
                                                              j * 1000.0 + p["position"][1], p["cote"]))
    pire = 0.0
    for i, (zone, a, dx, dy) in sorted(anciens.items()):
        n = placements[i]
        pire = max(pire, abs(n["x"] - a["position"][0] - dx), abs(n["y"] - a["position"][1] - dy))
        assert pire <= 1e-3 and abs(n["cote"] - a["cote"]) < 1e-6 and abs(n["rotation_deg"] - a["rotation_deg"]) < 1e-6, (i, n, a)
        assert (n["fichier"], n["modele"], n["reference_cote"], n["collision"], n["radar"], n["epouse_terrain"]) == (
            a["fichier"], a["modele"], a["reference_cote"], a["collision"], a["radar"], a["epouse_terrain"]), (i, n, a)
        assert (SORTIE.parent / n["fichier"]).read_bytes() == (ANCIEN / zone / a["fichier"]).read_bytes(), (i, "octets")
        assert n["anneau"] == ("proche" if i.startswith("decor_") else "moyen"), (i, n["anneau"])
    # ponts de la Seine, [decor_lointain].poses (sans maître : ni amer ni bâti) : à la position, au cap et à la cote de la
    # fiche, anneau de la fiche, octets de la banque (plus bas)
    fiches = {m: grilles._fiche(m) for m in sorted({m for r in resultats for m in r["maitres"]})}
    lointains = {f"portique_{p['nom']}": (m, p) for m, f in fiches.items() for p in f.get("decor_lointain", {}).get("poses", [])}
    en_plus = sorted(i for i in placements if i.startswith(("decor_", "portique_")) and i not in anciens
                     and i not in lointains)
    assert not en_plus, f"decor ou portiques sans ancien : {en_plus}"
    lignes_neufs = []
    catalogue = banque_choisir.catalogue()
    for i, (m, f) in sorted(lointains.items()):   # à la position, au cap, à la cote de la fiche ; modèle de la banque
        n, e = placements[i], catalogue[f["modele"]]
        ecart = max(abs(n["x"] - f["position"][0]), abs(n["y"] - f["position"][1]))
        assert ecart < 1e-3 and n["rotation_deg"] == f["cap"] and n["cote"] == f["cote"], (i, n, f)
        assert (n["modele"], n["fichier"], n["reference_cote"], n["anneau"], n["collision"], n["radar"],
                n["epouse_terrain"]) == (f["modele"], f"remarquables/{f['modele']}.glb", "absolue", f["anneau"], False, True,
                                         False), (i, n, f)
        assert (SORTIE.parent / n["fichier"]).read_bytes() == (gen.BANQUE / n["fichier"]).read_bytes(), (i, "octets")
        # cote de l'origine du modèle = son altitude IGN69 (catalogue) moins celle du niveau moyen de la fiche du maître
        assert e["categorie"] == "remarquables" and abs(n["cote"] - (e["charte"]["origine_ign69_m"]
                                                                   - fiches[m]["niveaux"]["nm_ign69"])) < 1e-9, (i, e["charte"])
        lignes_neufs.append(f"{i} : écart {ecart * 1000:.3f} mm, cap {n['rotation_deg']}, cote {n['cote']} m NM (origine à "
                            f"{e['charte']['origine_ign69_m']:g} m IGN69), anneau {n['anneau']}, sans collision, radar {e['classe_radar']}")
    for i, p in placements.items():
        if p["modele"] == "mobilier":
            assert p["anneau"] == "proche" and p["fichier"] == f"remarquables/{i}.glb", (i, p)
            for nom, v in primitives((SORTIE.parent / p["fichier"]).read_bytes())[0].items():
                neufs.setdefault(nom, []).append(v + (p["x"], p["y"], p["cote"]))
    listes = [q for r in resultats for q in r["habillage"]["ecartes"] + [(None, q[0], q, None) for q in r["habillage"]["hors"]]]
    for _, genre, q, _ in listes:
        if isinstance(q, tuple):   # pose de mobilier écartée : ses sommets, pour excuser ceux de l'ancien
            for p, _, _ in decor.exemplaire(*q):
                retires.setdefault(f"mobilier_{genre}", []).append(p)
    sommets_ = 0
    for nom in sorted(set(vieux) | set(neufs)):
        a, b = np.concatenate(neufs.get(nom, [np.zeros((0, 3))])), np.concatenate(vieux.get(nom, [np.zeros((0, 3))]))
        excuse = apparies(b, np.concatenate(retires.get(nom, [np.zeros((0, 3))])), 1e-3)
        assert apparies(a, b, 1e-3).all() and (apparies(b, a, 1e-3) | excuse).all(), (
            nom, int((~apparies(a, b, 1e-3)).sum()), int((~(apparies(b, a, 1e-3) | excuse)).sum()))
        sommets_ += len(a) + len(b)
    print(f"controle : {len(anciens)} decors et portiques de Le Havre et Port 2000 de l'ancien decoupage a la meme "
          f"position (ecart max {pire:.2e} m), cap, cote, drapeaux et octets, aucun de plus, anneaux proche (decor) et "
          f"moyen (portiques) ; " + " ; ".join(lignes_neufs) + f" ; mobilier colle ({sum(p['modele'] == 'mobilier' for p in placements.values())} fichiers, "
          f"anneau proche) : {sommets_} sommets apparies au mm dans les deux sens ({ {n: len(np.concatenate(v)) for n, v in neufs.items()} } "
          f"neufs), hors {len(listes)} poses ecartees ou hors des tuiles ecrites")


def images_glb(chemin):
    """(glTF, binaire, [octets de chaque image]) d'un .glb."""
    octets = chemin.read_bytes()
    taille = struct.unpack_from("<I", octets, 12)[0]
    gltf, binaire = json.loads(octets[20:20 + taille]), octets[20 + taille + 8:]
    vues = [gltf["bufferViews"][e["bufferView"]] for e in gltf.get("images", [])]
    return gltf, binaire, [binaire[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in vues]


def pixels(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))


def uni(img, l, c):
    """Vrai si le pixel (l, c) et ses huit voisins ont la même couleur : loin d'un bord de classe."""
    return bool((img[max(l - 1, 0):l + 2, max(c - 1, 0):c + 2] == img[l, c]).all())


def controler_sol(S, tuiles, index):
    """Image du sol dans terrain.glb seul (ouvrages.glb, flottants.glb : aucune), sur le seul « terrain_emerge »,
    coordonnées = position dans le carré `cadre` ; puis, en TIRAGE_SOL points tirés dans chaque maître habillé, couleur
    du pixel du monde (tuile construite la plus fine qui a un terrain.glb) égale à celle de l'ancienne image (ANCIEN,
    <maître>/tuiles/1000) au même point, sauf au bord d'une classe dans l'une des deux images."""
    neuves, pire, lignes = {}, 0.0, []
    for t in (t for t in tuiles if (dossier(*t) / "terrain.glb").exists()):
        (cx, cy, cote), coin = cadre(*t), pyramide.coin_sud_ouest(*t)
        for f in (f for f in GLB if (dossier(*t) / f).exists()):
            g, binaire, images = images_glb(dossier(*t) / f)
            dessines = [m["name"] for m in g["materials"] if "baseColorTexture" in m.get("pbrMetallicRoughness", {})]
            if f == GLB[0] and all(m["name"] != "terrain_emerge" for m in g["materials"]):
                # terrain tout sous le ZH (ouvrages en mer : appontement d'Antifer, 15/16395/11159) : rien où poser l'image
                assert not images and not dessines, (t, dessines, len(images))
                lignes.append(f"{'/'.join(map(str, t))} : sans terre émergée, sans image, terrain.glb "
                              f"{(dossier(*t) / f).stat().st_size} octets")
            elif f == GLB[0]:
                assert dessines == ["terrain_emerge"] and len(images) == 1, (t, dessines, len(images))
                neuves[t] = pixels(images[0])
                assert neuves[t].shape == (habillage.PIXELS, habillage.PIXELS, 3), (t, neuves[t].shape)
                lignes.append(f"{'/'.join(map(str, t))} : image {len(images[0])} octets, terrain.glb "
                              f"{(dossier(*t) / f).stat().st_size} octets")
            else:
                assert not images and not dessines, (t, f, "image embarquee")
            for q in (q for m in g["meshes"] for q in m["primitives"]):
                if g["materials"][q["material"]]["name"] == "terrain_emerge":
                    p = gen.tableau(g, binaire, q["attributes"]["POSITION"]).astype(float)
                    attendu = np.column_stack([p[:, 0] + coin[0] - cx, cy + cote - coin[1] + p[:, 2]]) / cote
                    pire = max(pire, float(np.abs(gen.tableau(g, binaire, q["attributes"]["TEXCOORD_0"]) - attendu).max()))
    assert pire < 1e-4, pire
    print(f"controle : sol dessine de {len(neuves)} tuiles, image dans terrain.glb seul, sur le seul terrain_emerge, "
          f"{habillage.PIXELS} px ; ouvrages.glb et flottants.glb sans image ; coordonnees = position dans le cadre "
          f"(ecart max {pire:.1e})" + "".join("\n    " + l for l in lignes))
    avec = {(e["z"], e["x"], e["y"]) for e in index if "terrain.glb" in e["fichiers"]}
    visibles = {}
    for t in neuves:
        fines = [shapely.Polygon(pyramide.contour(*f)) for f in avec if f[0] > t[0] and pyramide.parent(*f, t[0]) == t]
        visibles[t] = shapely.difference(shapely.Polygon(pyramide.contour(*t)), shapely.union_all(fines))
    union, rng, vieilles = shapely.union_all(list(visibles.values())), np.random.default_rng(grilles.GRAINE), {}
    for m in S["habillage"]:
        ici = S["contour"][m].intersection(union)
        if ici.is_empty:
            print(f"controle : sol, {m} : aucune tuile construite dans son contour")
            continue
        b, pts = np.array(ici.bounds), np.zeros((0, 2))
        while len(pts) < TIRAGE_SOL:
            xy = rng.uniform(b[:2], b[2:], (4 * TIRAGE_SOL, 2))
            pts = np.concatenate([pts, xy[shapely.contains_xy(ici, xy[:, 0], xy[:, 1])]])
        pts, laquelle = pts[:TIRAGE_SOL], np.full(TIRAGE_SOL, -1)
        tuiles_ = list(visibles)
        for k, t in enumerate(tuiles_):
            laquelle[shapely.contains_xy(visibles[t], pts[:, 0], pts[:, 1])] = k
        egaux = bords = sans = 0
        interieurs = []
        for (x, y), k in zip(pts, laquelle):
            i, j = int(x // 1000), int(y // 1000)
            chemin = ANCIEN / m / "tuiles" / "1000" / f"{i}_{j}" / "terrain.glb"
            if k < 0 or not chemin.exists():
                sans += 1
                continue
            if (m, i, j) not in vieilles:
                # terrain tout sous le ZH : l'ancienne image n'est que dans ouvrages.glb (generer.controler_sol)
                vieilles[(m, i, j)] = pixels((images_glb(chemin)[2] or images_glb(chemin.with_name(GLB[1]))[2])[0])
            old, new, (cx, cy, cote) = vieilles[(m, i, j)], neuves[tuiles_[k]], cadre(*tuiles_[k])
            lo, co = min(int(((j + 1) * 1000 - y) / 1000 * old.shape[0]), old.shape[0] - 1), \
                min(int((x - i * 1000) / 1000 * old.shape[1]), old.shape[1] - 1)
            ln, cn = min(int((cy + cote - y) / cote * new.shape[0]), new.shape[0] - 1), \
                min(int((x - cx) / cote * new.shape[1]), new.shape[1] - 1)
            if (old[lo, co] == new[ln, cn]).all():
                egaux += 1
            elif not (uni(old, lo, co) and uni(new, ln, cn)):
                bords += 1
            else:
                interieurs.append((round(x, 2), round(y, 2), old[lo, co].tolist(), new[ln, cn].tolist()))
        n = egaux + bords + len(interieurs)
        print(f"controle : sol, {m} : {n} points (+ {sans} sans ancienne image), {egaux} egaux, {bords} differents au "
              f"bord d'une classe ({bords / max(n, 1):.2%}), {len(interieurs)} differents loin d'un bord {interieurs[:5]}")
        assert n and len(interieurs) <= SEUIL_SOL * n, (m, len(interieurs), n)


def bilan_placements(resultats, placements):
    """Comptes imprimés : placements par anneau, bâti construit, non construit et doublon par maître, remarquables/."""
    anneaux = {}
    for p in placements.values():
        anneaux[p["anneau"]] = anneaux.get(p["anneau"], 0) + 1
    print(f"placements : {len(placements)} ; par anneau {dict(sorted(anneaux.items()))}")
    for r in resultats:
        for m in sorted({r["maitre"][i] for i in r["registre"]}):
            ids = [i for i in r["registre"] if r["maitre"][i] == m]
            pas = {}
            for i in ids:
                if "tuile" not in r["registre"][i]:
                    motif = r["registre"][i]["motif"].split(" par ")[0]
                    pas[motif] = pas.get(motif, 0) + 1
            ecartes = [e for _, e in r["doublons"] if r["maitre"][e] == m]
            print(f"  bati {m} : {len(ids) - sum(pas.values())} construits, non construits {pas or 0}, "
                  f"doublons ecartes (placements compris) {len(ecartes)}")
        print(f"  doublons (placements et bati) : {r['doublons'] or 'aucun'}")
    fichiers = sorted(REMARQUABLES.iterdir())
    print(f"remarquables/ : {len(fichiers)} fichiers, {sum(f.stat().st_size for f in fichiers)} octets, dont "
          f"{sum(f.name.startswith('bati_') for f in fichiers)} de bati")


def controler_index(tuiles_index):
    vues = [(t["z"], t["x"], t["y"]) for t in tuiles_index]
    assert len(vues) == len(set(vues)) and vues == sorted(vues, key=lambda t: (t[0], t[2], t[1]))
    for t in tuiles_index:
        d = dossier(t["z"], t["x"], t["y"])
        presents = sorted(f.name for f in d.iterdir())
        assert d.is_dir() and sorted(t["fichiers"]) == presents and t["source"], t
        assert t["fichiers"][0] == "terrain.glb" or "terrain.glb" not in presents, t
        c, n = pyramide.contour(t["z"], t["x"], t["y"]), 1 << (pyramide.Z_FIN - t["z"])
        assert t["coins"] == [[round(float(v), 3) for v in c[k * n]] for k in range(4)], t
        assert t["coins"][0] == list(pyramide.coin_sud_ouest(t["z"], t["x"], t["y"])), t
    print(f"controle : index, {len(vues)} tuiles une fois, triees par z, y, x ; dossier present, fichiers = ceux du "
          "dossier (terrain.glb d'abord), source non vide, coins recalcules par pyramide.contour egaux au mm")


def empreintes(tuiles):
    return {f"{'/'.join(map(str, t))}/{f}": hashlib.sha256((dossier(*t) / f).read_bytes()).hexdigest()
            for t in tuiles for f in GLB if (dossier(*t) / f).exists()} | {
        "index.json": hashlib.sha256((SORTIE / "index.json").read_bytes()).hexdigest()} | {
        f"remarquables/{f.name}": hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(REMARQUABLES.iterdir())}


def dependantes(demandees, listees):
    """Tuiles écrites de la fiche du monde à refaire avec les demandées (--tuile), hors d'elles, triées par z, y, x :
    terrain.glb d'une tuile lit les nœuds de ses huit voisines du même niveau (maillage au Nord et à l'Est, normales et
    image du sol sur la marge), et une tuile de 13 coupe ses ouvrages hors de ses tuiles de 15 écrites (emprise)."""
    autour = {(z, x + dx, y + dy) for z, x, y in demandees for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    meres = {(13, x // 4, y // 4) for z, x, y in demandees if z == 15}
    return sorted((t for t in (autour | meres) - set(demandees) if t in listees and grille(*t) is not None),
                  key=lambda t: (t[0], t[2], t[1]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tuile", action="append", default=[], help="z/x/y (répétable) : ces tuiles, leurs huit voisines du "
                    "même niveau et la mère de 13 d'une tuile de 15 écrites, puis l'index")
    ap.add_argument("--controle", action="store_true", help="deux passes (mêmes SHA-256), puis contrôles par assert")
    ap.add_argument("--sortie", type=Path, help="racine du monde où écrire, au lieu de build/monde (contrôle) : "
                    "les grilles de build/monde/tuiles y sont copiées d'abord")
    a = ap.parse_args()
    if a.sortie:   # tuiles, index et remarquables/ écrits ailleurs ; grilles lues dans leur copie
        global SORTIE, REMARQUABLES
        # effacé avant la copie : jamais build/monde ni un dossier qui le contient, ni un dossier qui n'est pas une sortie
        assert not SORTIE.resolve().is_relative_to(a.sortie.resolve()), f"--sortie {a.sortie} : contient build/monde"
        assert not a.sortie.exists() or (a.sortie / "tuiles").is_dir(), f"--sortie {a.sortie} : pas une sortie de monde.py"
        shutil.rmtree(a.sortie, ignore_errors=True)
        shutil.copytree(SORTIE, a.sortie / "tuiles", ignore=shutil.ignore_patterns("*.glb", "index.json"))
        SORTIE = grilles.SORTIE = a.sortie / "tuiles"
        REMARQUABLES = a.sortie / "remarquables"
    demandees = {tuple(int(v) for v in t.split("/")) for t in a.tuile}
    monde = pyramide.lire_monde()
    listees = {(n, x, y): zone["nom"] for zone in monde["zones"] for n in (15, 13, 11, 9) for x, y in zone[f"tuiles_{n}"]}
    assert not demandees - set(listees), f"tuiles hors de la fiche du monde : {sorted(demandees - set(listees))}"
    sans = sorted(t for t in demandees if grille(*t) is None)
    assert not sans, f"tuiles sans grille (grilles.py d'abord) : {sans}"
    plus = dependantes(demandees, listees)
    if plus:
        print(f"tuiles refaites avec les demandees (voisines du meme niveau, mere de 13 d'une tuile de 15) : "
              f"{['/'.join(map(str, t)) for t in plus]}")
    demandees |= set(plus)
    preparees, faites, placees, t0 = {}, [], [], time.perf_counter()
    for zone in monde["zones"]:
        tuiles = sorted((t for t, nom in listees.items() if nom == zone["nom"] and (not demandees or t in demandees)
                         and grille(*t) is not None), key=lambda t: (t[0], t[2], t[1]))
        t1 = time.perf_counter()
        S = preparees[zone["nom"]] = preparer(zone, monde)
        print(f"zone {zone['nom']} : sources preparees en {time.perf_counter() - t1:.1f} s ; maitres {S['maitres']}, "
              f"{len(S['objets'])} pieces a construire, doublons {S['doublons'] or 'aucun'}")
        couverts = shapely.union_all([shapely.Polygon(pyramide.contour(n, x, y)) for n in (15, 13)
                                      for x, y in zone[f"tuiles_{n}"] if ecrite(n, x, y)])
        dehors = sorted({o[1] for o in S["objets"] if not o[4].difference(couverts).is_empty})
        print(f"  hors des tuiles de 15 et de 13 ecrites, non construits en tout ou partie : {len(dehors)} {dehors}")
        print(f"  {len(tuiles)} tuiles a construire, Blender :")
        bilan = construire(S, tuiles)
        print(f"  Blender : {sum(bilan.values()):.0f} s pour {len(bilan)} tuiles ; tuiles d'eau (grille seule) : "
              f"{sorted(set(tuiles) - set(bilan))}")
        for n, compte in sorted(S.get("parts", {}).items()):   # tracé fin, avant réduction
            noms = {**dict(enumerate(habillage.NOMS)), habillage.RIEN: "maitres"}
            print(f"  sol, niveau {n} : " + ", ".join(f"{noms[k]} {v / compte.sum():.1%}" for k, v in enumerate(compte) if v))
        faites.append((S, tuiles, bilan))
        t1 = time.perf_counter()
        placees.append(placer(S))
        print(f"  placements et bati : {time.perf_counter() - t1:.0f} s")
    placements = livrer(placees)
    index = indexer(monde, preparees, placements)
    bilan_placements(placees, placements)
    print(f"index : {len(index)} tuiles ; en tout {time.perf_counter() - t0:.0f} s")
    for S, tuiles, bilan in faites:
        for t in tuiles:
            octets = {f: (dossier(*t) / f).stat().st_size for f in GLB if (dossier(*t) / f).exists()}
            tri = {f: sum(len(v[1]) for v in lire_glb(dossier(*t) / f).values()) for f in octets}
            print(f"  {'/'.join(map(str, t))} : " + (", ".join(f"{f} {tri[f]} triangles {octets[f]} octets"
                                                               for f in octets) or "grille seule"))
    if a.controle:
        premiere = empreintes([t for _, tuiles, _ in faites for t in tuiles])
        for S, tuiles, _ in faites:
            construire(S, tuiles)
        indexer(monde, preparees, livrer([placer(S) for S, _, _ in faites]))
        assert empreintes([t for _, tuiles, _ in faites for t in tuiles]) == premiere, "deux passes, octets differents"
        print(f"controle : deux passes, memes SHA-256 sur {len(premiere)} fichiers")
        controler_index(index)
        for nom, S in preparees.items():   # bords : toutes les tuiles écrites de la zone, pas le seul lot (fente
            controler_terrain(S, [t for t, n in listees.items() if n == nom and grille(*t) is not None])   # d'une périmée)
        for S, tuiles, _ in faites:
            controler_ouvrages(S, tuiles)
            controler_rayons(S, tuiles)
        controler_placements(placees, [placer(S, True) for S, _, _ in faites], placements)
        controler_habillage(placees, placements)
        for S, tuiles, _ in faites:
            controler_sol(S, tuiles, index)


if __name__ == "__main__":
    main()
