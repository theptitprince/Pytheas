# ETDEL © 2026 — banque 3D, remarquables : modèles de la bibliothèque d'ETDEL remis à la charte, catalogue, contrôle, planche
"""Remarquables d'une zone (docs/30_monde.md, § 7.8.4, § 7.9.1, § 7.9.3, § 7.9.4 ; questions ouvertes 13 et 14) :

    python -m outils.monde_3d.banque_remarquables --zone le_havre
    python -m outils.monde_3d.banque_remarquables --zone seine_estuaire --lointain     # ponts de [decor_lointain]

1. Remise à la charte (ici) : chaque modèle que nomme un objet ponctuel du maître (`x3d_modele`, hors des modèles de
   la banque de balisage : amer, bâtiment, tour d'un feu) est lu dans la bibliothèque d'ETDEL
   (sources/<[sources].bibliotheque>/<nom>/ : son .glb et sa fiche .json ; lue seulement, jamais diffusée) et réécrit
   dans banque/remarquables/<nom>.glb. Son aspect n'est pas touché : mêmes sommets, mêmes triangles, mêmes coordonnées
   de texture, jupe sous le pied gardée (décision d'ETDEL du 12/11/2026 : elle comble la pente sous le pied), images
   recopiées octet pour octet, hors celles de REDUCTIONS, triangles gardés hors d'un immeuble que OTES ôte d'un groupe
   (motif au catalogue, `charte.otes`). Seuls changent :
   - l'orientation géographique cuite, défaite : la bibliothèque pose X à l'Est vrai et Z au Sud vrai ; la charte veut
     la façade vers −Z. Le modèle tourne de −cap, cap = azimut du premier axe de sa fiche − 90° (« u » à l'Est : 0° ;
     sans axe : objet de révolution, 0°) : c'est le `x3d_cap` du maître, à 180° près comme lui. L'outil s'arrête
     s'ils diffèrent, sauf là où la fiche de zone corrige le cap ([terre.amers], clé `cap`) : le modèle est alors
     posé tourné d'autant par rapport à sa fiche ;
   - l'origine, portée à l'aplomb du point cartographié : les sommets sont décalés de (position de la fiche du modèle
     − point du maître), pour que le modèle posé au point du maître occupe la place que la bibliothèque lui donnait.
     Un modèle posé plusieurs fois (mâts) garde son origine dans son axe ;
   - la collision simplifiée, ajoutée : la boîte englobante du modèle sans sa jupe, nœud « collision-colonly » ; le
     modèle est le nœud « corps ». Aucun nœud n'est déplacé ni tourné ;
   - l'échelle, pour une variante : quand la hauteur du modèle s'écarte de plus de generer.ECART_ECHELLE de celle de
     l'amer au maître (sommet − cote du pied posé), l'amer reçoit une variante à l'échelle uniforme, nommée
     <nom>_<hauteur>m, jupe et origine comprises (generer.variante).
   Un modèle générique de la bibliothèque que nomme la fiche de zone pour le décor ([[habillage.portiques]]) est remis
   à la charte de même, catégorie « mobilier » (fin de `produire`).
2. Catalogue (§ 7.9.4) : une entrée par modèle dans banque/catalogue.json, catégorie « remarquables » ; les autres
   entrées sont gardées. `charte` : ce que la remise à la charte a fait (cap défait, jupe, origine déplacée, échelle ;
   `origine_ign69_m` quand la fiche du modèle met son origine ailleurs qu'au sol : generer.py la pose à cette
   altitude) ; `variante_de` : modèle dont une variante est tirée ; `images` : nom, taille en pixels et octets en
   mémoire vidéo (RGBA 8 bits non compressé, avec ses niveaux de réduction : largeur × hauteur × 4 × 4/3), et
   `reduite_de` pour une image réduite.
3. Contrôle (ici) : les .glb écrits sont relus et comparés au catalogue et à la bibliothèque.
4. Planche (banque_remarquables_blender.py, Blender en arrière-plan) : build/apercus/<zone>/amers_planche.png, tous
   les remarquables posés à la même échelle, vus du large, sur un sol qui cache leur jupe ; les groupes d'immeubles
   sur leurs propres rangs.
5. Ponts lointains (--lointain ; produire_lointain) : les modèles que nomme [decor_lointain].poses de la fiche d'une zone
   sans amers (ponts de la Seine) sont remis à la charte comme au 1, sans maître : l'origine reste celle de la fiche du
   modèle (milieu des deux pylônes), son altitude (z = IGN69 0 m) va au catalogue (`origine_ign69_m`), le cap défait est
   celui de la fiche. La position, le cap grille et la cote de la fiche de zone sont contrôlés sur celle du modèle.
La pose dans le monde (position, cap grille, cote de l'origine) est faite par generer.py, qui contrôle aussi que
chaque modèle posé occupe la place que la bibliothèque lui donnait.
"""

import argparse
import hashlib
import io
import json
import re
import struct
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import shapely
from PIL import Image
from pytheas.commun import geo

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_3d import banque_balisage, generer
from outils.monde_3d.generer import ACCROCHAGE, JUPE, tableau   # ACCROCHAGE : au-delà, le modèle n'est pas celui de l'amer
from outils.monde_3d.inventaire_bibliotheque import FAMILLES, LICENCES, lire_gltf, taille_image

DOSSIER = BANQUE / "remarquables"
# ESTIME : classe radar (§ 7.9.4) par famille de l'inventaire, d'après la matière dominante que disent les fiches des
# modèles du Havre (tours, silos et fûts de béton, églises et immeubles, conteneurs d'acier de la catène).
RADAR = {"eglise": "bati", "bati": "bati", "bati_agrege": "bati", "tour_mat": "beton", "industrie": "beton", "phare_feu": "beton",
         "monument": "metal", "pont": "metal",   # pont : ESTIME, câbles et tablier d'acier (Normandie, Tancarville)
         "chateau_eau": "beton"}   # château d'eau : ESTIME, cuve et fût de béton (Sainte-Adresse, urbanisme du 18/11/2026)
S57 = ("OBJNAM", "CATLMK", "FUNCTN", "COLOUR", "COLPAT", "CATSIL")   # attributs qu'un remarquable représente
# Images réduites, {modèle: {image: (largeur, hauteur)}}. Décision d'ETDEL du 12/11/2026 : l'inscription du fût de la
# vigie est gardée, son image de 1020 × 2044 (11,1 Mo en mémoire vidéo) est réduite à 128 × 256 (0,17 Mo) ; aucune
# autre image n'est touchée. ESTIME (choix de rendu, sans source) : filtre de Lanczos, JPEG de qualité 90.
REDUCTIONS = {"vigie_le_havre": {"fut.jpg": (128, 256)}}
# Parties ôtées d'un groupe d'immeubles, {modèle: [(point, motif)]} : l'immeuble ôté est la pièce de l'emprise vue de
# dessus (triangles réunis, jupe exclue) qui contient le point, en (X Est, Z Sud) du .glb de la bibliothèque ; ses
# triangles (les trois sommets à moins de OTE_MARGE de la pièce) ne sont pas écrits. Point mesuré le 18/11/2026 :
# centre de la seule pièce de perret_front_sud sous l'emprise du modèle neuf muma_le_havre (530,5 m², dont 527,6 dessous).
OTES = {"perret_front_sud": [((-224.54, 149.70), "ancien MuMa, remplacé par le modèle muma_le_havre, demande d'ETDEL "
                                                 "du 17/11/2026")]}
OTE_MARGE = 0.2   # m : ESTIME, les vitres débordent des murs de 0,1 m ; la pièce doit être à plus de 2 × OTE_MARGE des autres
PIED = 1.0   # m : ESTIME, sommets d'un modèle de décor générique comptés à son pied (bas des jambes d'un portique)


def famille(nom: str, fiche: dict) -> str:
    """Famille de l'inventaire de la bibliothèque (inventaire_bibliotheque.mesurer)."""
    if fiche["dimensions_m"].get("immeubles", 0) > 1:   # plusieurs immeubles dans un seul maillage
        return "bati_agrege"
    return next(f for f, motif in FAMILLES if re.match(motif, nom))


def cap_fiche(fiche: dict) -> float:
    """Relèvement vrai vers lequel regarde la façade du modèle de la bibliothèque : azimut de son premier axe − 90°."""
    axes = [v for v in fiche.get("orientation", {}).values() if isinstance(v, (int, float))]
    return (axes[0] - 90.0) % 360.0 if axes else 0.0   # « u » à l'Est, ou aucun axe : 0°


def origine_fiche(fiche: dict) -> float | None:
    """Altitude IGN69 de l'origine d'un modèle dont la fiche la met ailleurs qu'au sol (musoirs du Havre : « origine
    au niveau de la mer du LiDAR » ; groupes d'immeubles : « chaque immeuble garde sa propre altitude de pied dans
    le modèle », l'altitude de la fiche n'étant pas le sol au centre du groupe : posés au sol du monde, les tours de
    l'avenue Foch flottaient de 1 à 3 m, décision de conception du 12/11/2026) ; None : origine au sol, que
    generer.py pose au sol du monde."""
    lieu = fiche["position"]
    note = lieu.get("note", "")
    return lieu["altitude_sol_ign69_m"] if "origine au niveau de la mer" in note or "propre altitude de pied" in note else None


def video(pixels) -> int:
    """Octets d'une image en mémoire vidéo : RGBA 8 bits non compressé, avec ses niveaux de réduction."""
    return int(pixels[0]) * int(pixels[1]) * 4 * 4 // 3


def pieces_otees(g: dict, binaire: bytes, otes: list) -> list:
    """Pièces ôtées (OTES) d'un modèle de la bibliothèque, en (X, Z) du .glb."""
    faces = np.concatenate([tableau(g, binaire, p["attributes"]["POSITION"])[tableau(g, binaire, p["indices"]).reshape(-1, 3)]
                            for p in g["meshes"][0]["primitives"] if g["materials"][p["material"]]["name"] != JUPE])
    faces = shapely.polygons(faces[..., [0, 2]].astype(float))
    pieces = shapely.get_parts(shapely.union_all(faces[shapely.area(faces) > 1e-4]))
    sortie = []
    for point, _ in otes:
        (k,) = np.flatnonzero(shapely.contains_xy(pieces, *point))
        assert shapely.distance(pieces[k], shapely.union_all(np.delete(pieces, k))) > 2 * OTE_MARGE, (point, "pièce isolée")
        sortie.append(pieces[k])
    return sortie


def remettre(chemin: Path, cap: float, decalage, echelle: float = 1.0, reductions: dict = {},
             otes: list = []) -> tuple[bytes, dict]:
    """Modèle de la bibliothèque remis à la charte : octets du .glb et ce qui en a été mesuré. `decalage` : (Est,
    Nord) vrais, en mètres, de l'origine de la bibliothèque depuis la nouvelle origine ; `echelle` : celle d'une
    variante ; `reductions` : {image: (largeur, hauteur)} ; `otes` : parties ôtées, OTES."""
    g, (binaire,) = lire_gltf(chemin)
    (noeud,) = g["nodes"]
    assert set(noeud) <= {"name", "mesh"} and len(g["meshes"]) == 1, f"{chemin} : un seul nœud, sans déplacement"
    pieces, otes_triangles = pieces_otees(g, binaire, otes) if otes else [], 0
    a = np.radians(cap)
    # (Est, haut, Sud) vrais → charte : le relèvement `cap` devient −Z. x' = e cos a − n sin a, n' = e sin a + n cos a.
    tourner = np.array([[np.cos(a), 0.0, np.sin(a)], [0.0, 1.0, 0.0], [-np.sin(a), 0.0, np.cos(a)]])
    vues, accesseurs, tampon = [], [], bytearray()

    def vue(octets: bytes, cible: int | None = None) -> int:
        tampon.extend(b"\0" * (-len(tampon) % 4))
        vues.append({"buffer": 0, "byteOffset": len(tampon), "byteLength": len(octets),
                     **({"target": cible} if cible else {})})
        tampon.extend(octets)
        return len(vues) - 1

    def acces(valeurs: np.ndarray, bornes: bool = False) -> int:
        indices = valeurs.dtype.kind == "u"
        accesseurs.append({
            "bufferView": vue(valeurs.tobytes(), 34963 if indices else 34962), "count": len(valeurs),
            "componentType": {"<u2": 5123, "<u4": 5125, "<f4": 5126}[valeurs.dtype.str],
            "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3"}[valeurs.shape[1]],
            **({"min": valeurs.min(0).tolist(), "max": valeurs.max(0).tolist()} if bornes else {})})
        return len(accesseurs) - 1

    primitives, points, jupe, triangles = [], [], 0.0, 0
    for p in g["meshes"][0]["primitives"]:
        assert p.get("mode", 4) == 4 and set(p["attributes"]) <= {"POSITION", "NORMAL", "TEXCOORD_0"}, chemin
        position = (((tableau(g, binaire, p["attributes"]["POSITION"]).astype(float)
                      + (decalage[0], 0.0, -decalage[1])) @ tourner.T) * echelle).astype("<f4")
        if g["materials"][p["material"]]["name"] == JUPE:
            assert position[:, 1].max() <= 1e-6, f"{chemin} : jupe au-dessus du pied"
            jupe = max(jupe, float(-position[:, 1].min()))
        else:
            points.append(position)
        attributs = {"POSITION": acces(position, bornes=True)}
        if "NORMAL" in p["attributes"]:
            attributs["NORMAL"] = acces((tableau(g, binaire, p["attributes"]["NORMAL"]) @ tourner.T).astype("<f4"))
        if "TEXCOORD_0" in p["attributes"]:
            attributs["TEXCOORD_0"] = acces(tableau(g, binaire, p["attributes"]["TEXCOORD_0"]))
        indices = tableau(g, binaire, p["indices"])
        if pieces:   # shortcut: les sommets de la partie ôtée restent dans le tampon, sans triangle (le contrôle de
            # generer.py compare les sommets à ceux de la bibliothèque) ; à compacter si la taille du .glb compte
            brut = tableau(g, binaire, p["attributes"]["POSITION"]).astype(float)[indices.reshape(-1, 3)]
            ote = np.any([shapely.contains_xy(q.buffer(OTE_MARGE), brut[..., 0], brut[..., 2]).all(axis=1) for q in pieces], axis=0)
            otes_triangles += int(ote.sum())
            indices = indices.reshape(-1, 3)[~ote].reshape(-1, 1)
        triangles += len(indices) // 3
        primitives.append({"attributes": attributs, "indices": acces(indices), "material": p["material"]})
    points = np.concatenate(points)
    mini, maxi = points.min(0), points.max(0)
    # Collision simplifiée : la boîte englobante du modèle sans sa jupe, douze triangles tournés vers le dehors.
    coins = np.array([[x, y, z] for x in (mini[0], maxi[0]) for y in (mini[1], maxi[1]) for z in (mini[2], maxi[2])],
                     "<f4")
    faces = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                      [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], "<u2").reshape(-1, 1)
    collision = {"attributes": {"POSITION": acces(coins, bornes=True)}, "indices": acces(faces)}
    images = []
    for image in g.get("images", []):
        source = g["bufferViews"][image["bufferView"]]
        octets = binaire[source.get("byteOffset", 0):source.get("byteOffset", 0) + source["byteLength"]]
        pixels, reduite_de = [int(v) for v in taille_image(octets)], {}
        if image.get("name") in reductions:
            assert image["mimeType"] == "image/jpeg", f"{chemin} : {image['name']} à réduire n'est pas un JPEG"
            reduite, reduite_de = io.BytesIO(), {"reduite_de": pixels}
            pixels = list(reductions[image["name"]])
            Image.open(io.BytesIO(octets)).resize(tuple(pixels), Image.Resampling.LANCZOS).save(
                reduite, "JPEG", quality=90)
            octets = reduite.getvalue()
        images.append({"nom": image.get("name", ""), "pixels": pixels, "octets_video": video(pixels), **reduite_de,
                       "sha256": hashlib.sha256(octets).hexdigest()})
        image["bufferView"] = vue(octets)
    gltf = {"asset": {"version": "2.0", "generator": "ETDEL, outils/monde_3d/banque_remarquables.py"},
            "scene": 0, "scenes": [{"nodes": [0, 1]}],
            "nodes": [{"name": "corps", "mesh": 0}, {"name": "collision-colonly", "mesh": 1}],
            "meshes": [{"name": "corps", "primitives": primitives}, {"name": "collision", "primitives": [collision]}],
            **{cle: g[cle] for cle in ("materials", "textures", "samplers", "images") if cle in g},
            "accessors": accesseurs, "bufferViews": vues, "buffers": [{"byteLength": len(tampon)}]}
    texte = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    texte += b" " * (-len(texte) % 4)
    tampon.extend(b"\0" * (-len(tampon) % 4))
    octets = (struct.pack("<4sII", b"glTF", 2, 28 + len(texte) + len(tampon))
              + struct.pack("<I4s", len(texte), b"JSON") + texte + struct.pack("<I4s", len(tampon), b"BIN\0") + tampon)
    return octets, {"boite": [round(float(v), 3) + 0.0 for v in (*mini, *maxi)], "triangles": triangles,
                    "jupe": round(jupe, 3), "images": images, "generateur": g["asset"].get("generator", ""),
                    "otes_triangles": otes_triangles,
                    "otes": [{"point": list(point), "emprise_m2": round(q.area, 1), "motif": motif}
                             for (point, motif), q in zip(otes, pieces)]}


def echelonner(octets: bytes, echelle: float) -> bytes:
    """Un .glb de la charte à l'échelle uniforme autour de son origine (jupe et collision comprises) : seuls les
    sommets changent ; coordonnées de texture, normales et images sont gardées."""
    taille = struct.unpack_from("<I", octets, 12)[0]
    gltf, binaire = json.loads(octets[20:20 + taille]), bytearray(octets[28 + taille:])
    for acces in {p["attributes"]["POSITION"] for m in gltf["meshes"] for p in m["primitives"]}:
        a = gltf["accessors"][acces]
        v = gltf["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and "byteStride" not in v and not a.get("byteOffset", 0)
        sommets = (np.frombuffer(binaire, "<f4", 3 * a["count"], v["byteOffset"]) * np.float32(echelle)).astype("<f4")
        binaire[v["byteOffset"]:v["byteOffset"] + 12 * a["count"]] = sommets.tobytes()
        sommets = sommets.reshape(-1, 3)
        a["min"], a["max"] = sommets.min(0).tolist(), sommets.max(0).tolist()
    texte = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    texte += b" " * (-len(texte) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(texte) + len(binaire))
            + struct.pack("<I4s", len(texte), b"JSON") + texte + struct.pack("<I4s", len(binaire), b"BIN\0") + binaire)


def variantes_neufs(neufs_poses: dict, maitre: dict, sol, niveaux: dict, catalogue: dict) -> None:
    """Variantes à l'échelle des modèles faits de zéro (generer.variante, ECART_ECHELLE) que posent les objets du
    maître : le modèle neuf entré dans la banque est gardé tel quel, sa variante en est tirée par l'échelle."""
    for nom, objets in sorted(neufs_poses.items()):
        base = catalogue[nom]
        for o in objets:
            absolue = base["charte"].get("origine_ign69_m")
            cote = (float(sol(np.array([o["geometry"].x]), np.array([o["geometry"].y]))[0]) if absolue is None
                    else absolue - niveaux["nm_ign69"])
            modele, echelle = generer.variante(nom, base["dimensions"]["hauteur"],
                                               generer.hauteur_amer(o, maitre, niveaux["pm95"], cote))
            if echelle == 1.0:
                continue
            (DOSSIER / f"{modele}.glb").write_bytes(echelonner((BANQUE / base["chemin"]).read_bytes(), echelle))
            d = base["dimensions"]
            boite = [round(v * echelle, 3) + 0.0 for v in d["boite"]]
            catalogue[modele] = {
                **{k: v for k, v in base.items() if k not in ("dimensions", "variantes", "chemin", "charte")},
                "dimensions": {**d, "largeur": round(d["largeur"] * echelle, 3),
                               "longueur": round(d["longueur"] * echelle, 3), "hauteur": boite[4],
                               "enfoncement": round(-boite[1], 3) + 0.0, "boite": boite},
                "variantes": [], "variante_de": nom, "chemin": f"remarquables/{modele}.glb",
                "charte": {**base["charte"], "jupe_m": round(base["charte"]["jupe_m"] * echelle, 3),
                           "echelle": echelle}}
            base["variantes"] = sorted({*base["variantes"], modele})
            print(f"  {modele} : variante de {nom} (modèle neuf), échelle {echelle:.4f} pour {o['id_monde']}")


def entree(nom: str, de: str, fiche: dict, mesure: dict, cap: float, decalage, echelle: float, objets: list[dict],
           classe: str) -> dict:
    """Entrée du catalogue (§ 7.9.4) du remarquable `nom`, tiré du modèle `de` de la bibliothèque (lui-même, ou celui
    dont il est la variante à l'échelle) ; source et licence reprises de la fiche du modèle."""
    x0, y0, z0, x1, y1, z1 = mesure["boite"]
    communs = {a: objets[0][a] for a in S57
               if objets[0].get(a) is not None and all(o[a] == objets[0][a] for o in objets)}
    licences, origine = sorted(set(re.findall(LICENCES, " ".join(fiche["sources"])))), origine_fiche(fiche)
    return {
        "famille": famille(de, fiche), "categorie": "remarquables",
        "dimensions": {"largeur": round(x1 - x0, 3), "longueur": round(z1 - z0, 3), "hauteur": y1,
                       "enfoncement": round(-y0, 3) + 0.0, "boite": mesure["boite"],
                       **{k: v - len(mesure["otes"]) for k, v in fiche["dimensions_m"].items() if k == "immeubles"}},
        "variantes": [], **({"variante_de": de} if de != nom else {}),
        "collision": "collision-colonly", "noeuds": {}, "classe_radar": RADAR[famille(de, fiche)],
        "s57": {"classe": classe, "attributs": {a: v.item() if isinstance(v, np.generic) else v
                                                for a, v in communs.items()}},
        "placement": "au point du maître, façade au cap du maître (x3d_cap) ; origine "
                     + ("au sol du monde en ce point, la jupe comble la pente" if origine is None else
                        f"à {origine:g} m IGN69, où la met la fiche du modèle"),
        "provenance": f"bibliothèque 3D d'ETDEL, {de}.glb du {fiche['date']} (« {mesure['generateur']} », "
                      f"{fiche['triangles']} triangles), remis à la charte par outils/monde_3d/banque_remarquables.py",
        "source": " | ".join(fiche["sources"]),
        "licence": "modèle produit par ETDEL, bibliothèque jamais diffusée ; licences que citent ses sources : "
                   + (" ; ".join(licences) or "aucune"),
        "chemin": f"remarquables/{nom}.glb", "triangles": mesure["triangles"],
        "charte": {"cap_deg": cap, "jupe_m": mesure["jupe"], "origine_m": [round(float(d), 3) for d in decalage],
                   **({"echelle": echelle} if echelle != 1.0 else {}),
                   **({"origine_ign69_m": origine} if origine is not None else {}),
                   **({"otes": mesure["otes"], "triangles_otes": mesure["otes_triangles"]} if mesure["otes"] else {})},
        "images": [{k: v for k, v in image.items() if k != "sha256"} for image in mesure["images"]],
    }


def vrai(decalage, gamma: float) -> np.ndarray:
    """Vecteur (x, y) du Lambert Manche en (Est, Nord) vrais : relèvement vrai = relèvement grille + γ (degrés)."""
    c, s = np.cos(np.radians(gamma)), np.sin(np.radians(gamma))
    return np.array([decalage[0] * c + decalage[1] * s, -decalage[0] * s + decalage[1] * c])


def produire(zone: str) -> tuple[dict, dict]:
    """Remet à la charte les modèles que nomme le maître (banque et catalogue), variantes à l'échelle comprises ;
    rend la description de la planche et {modèle: mesure} pour le contrôle."""
    fiche_zone = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    bibliotheque, niveaux = SOURCES / fiche_zone["sources"]["bibliotheque"], fiche_zone["niveaux"]
    maitre = generer.lire_maitre(MAITRES / zone / "maitre.gpkg")
    # sol du monde au point (monde.sol_maitre) : lit les grilles de build/monde, grilles.py d'abord ; import ici, car
    # monde importe banque_bati, qui importe ce module
    from outils.monde_3d import monde
    sol = monde.sol_maitre(fiche_zone, generer.sol_zone(zone, maitre))
    catalogue = json.loads(banque_balisage.CATALOGUE.read_text(encoding="utf-8"))
    poses = {}   # {modèle: [(classe, objet)]}
    neufs_poses = {}   # {modèle fait de zéro: [objet]}
    for classe, o in generer.a_modele(maitre, catalogue):
        if catalogue.get(o["x3d_modele"], {}).get("provenance", "").startswith("modélisé de zéro"):
            neufs_poses.setdefault(o["x3d_modele"], []).append(o)   # leurs variantes seules : variantes_neufs
            continue   # MuMa, ENSM, Honfleur : hors de la bibliothèque, faits par banque_remarquables_neufs.py ou _seine.py
        poses.setdefault(o["x3d_modele"], []).append((classe, o))
    # caps que la fiche de zone corrige ([terre.amers], clé `cap`) : {modèle: cap}
    corriges = {a["modele"]: a["cap"] for a in fiche_zone.get("terre", {}).get("amers", {}).values()
                if "modele" in a and "cap" in a}
    DOSSIER.mkdir(parents=True, exist_ok=True)
    mesures, simples, groupes = {}, [], []
    print(f"Remarquables de {zone} : {len(poses)} modèles pour {sum(map(len, poses.values()))} objets du maître")
    for nom, objets in sorted(poses.items()):
        source = bibliotheque / nom / f"{nom}.glb"
        fiche = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
        position = np.array(geo.geo_vers_monde(fiche["position"]["lat"], fiche["position"]["lon"]))
        cap, origine = cap_fiche(fiche), origine_fiche(fiche)
        for _, o in objets:
            if abs((o["x3d_cap"] or 0.0) - cap) > 1e-6 and corriges.get(nom) != o["x3d_cap"]:
                raise SystemExit(f"{o['id_monde']} : x3d_cap {o['x3d_cap']} au maître, {cap} d'après la fiche de {nom}")
        ecarts = [position - (o["geometry"].x, o["geometry"].y) for _, o in objets]
        proche = min(ecarts, key=lambda e: np.hypot(*e))
        if np.hypot(*proche) > ACCROCHAGE:
            raise SystemExit(f"{nom} : aucun objet à moins de {ACCROCHAGE:g} m de la position de sa fiche")
        # un seul objet : l'origine va à son point ; plusieurs poses : l'origine reste dans l'axe du modèle
        decalage = vrai(proche, float(geo.convergence(*position))) if len(objets) == 1 else np.zeros(2)
        base = remettre(source, cap, decalage, reductions=REDUCTIONS.get(nom, {}), otes=OTES.get(nom, []))
        # modèle à poser pour chaque objet : celui-ci, ou sa variante à l'échelle de l'amer
        a_poser, hauteurs = {(nom, 1.0): []}, []
        for classe, o in objets:
            cote = (float(sol(np.array([o["geometry"].x]), np.array([o["geometry"].y]))[0]) if origine is None
                    else origine - niveaux["nm_ign69"])
            amer = generer.hauteur_amer(o, maitre, niveaux["pm95"], cote)
            a_poser.setdefault(generer.variante(nom, base[1]["boite"][4], amer), []).append((classe, o))
            hauteurs.append(f"{o['id_monde']} " + ("sans sommet au maître" if amer is None else
                                                   f"{amer:.2f} m ({abs(base[1]['boite'][4] - amer) / amer:.0%})"))
        for (modele, echelle), choisis in sorted(a_poser.items()):
            octets, mesure = base if echelle == 1.0 else remettre(source, cap, decalage, echelle,
                                                                  REDUCTIONS.get(nom, {}), OTES.get(nom, []))
            (DOSSIER / f"{modele}.glb").write_bytes(octets)
            catalogue[modele] = entree(modele, nom, fiche, mesure, cap, decalage, echelle,
                                       [o for _, o in choisis or objets], (choisis or objets)[0][0])
            mesures[modele] = mesure | {"fiche": fiche, "octets": len(octets)}
            if choisis:
                (groupes if famille(nom, fiche) == "bati_agrege" else simples).append({
                    "fichier": str(DOSSIER / f"{modele}.glb"), "cap": cap, "nom": modele,
                    "titre": f"{fiche['nom']}\n{modele}\n{mesure['boite'][4]:.1f} m".replace(".", ",")})
            avant = sum(video(i.get("reduite_de", i["pixels"])) for i in mesure["images"])
            print(f"  {modele} : {len(choisis)} pose(s), cap défait {cap:g}°, jupe gardée {mesure['jupe']:g} m, origine "
                  f"déplacée de {np.hypot(*decalage):.2f} m"
                  + (f", posée à {origine:g} m IGN69 d'après sa fiche" if origine is not None else "")
                  + (f", échelle {echelle:.4f}" if echelle != 1.0 else "")
                  + f" ; {mesure['triangles']} triangles, {source.stat().st_size} → {len(octets)} octets ; corps de "
                  f"{mesure['boite'][1]:g} à {mesure['boite'][4]:g} m ; {len(mesure['images'])} images, "
                  f"{avant / 1e6:.2f} → {sum(i['octets_video'] for i in mesure['images']) / 1e6:.2f} Mo en mémoire vidéo")
        catalogue[nom]["variantes"] = sorted(modele for modele, _ in a_poser if modele != nom)
        print(f"    hauteur de l'amer au maître (sommet − pied posé) et écart du modèle, haut de "
              f"{base[1]['boite'][4]:g} m : " + " ; ".join(hauteurs))
    variantes_neufs(neufs_poses, maitre, sol, niveaux, catalogue)
    # Décor de l'habillage tiré de la bibliothèque (§ 7.9.1, mobilier ; étape 10) : modèles génériques, sans position,
    # que nomme la fiche de zone ([[habillage.portiques]] ; outils/monde_3d/decor.py). Mêmes règles, sauf : façade (le
    # côté de l'eau, +Z de la bibliothèque, où porte la flèche) tournée vers −Z, et origine au centre de l'emprise de
    # ses pieds, ses sommets à moins de PIED m du sol (§ 7.9.3 : centre de l'emprise pour le mobilier).
    for nom in sorted({p["modele"] for p in fiche_zone.get("habillage", {}).get("portiques", [])}):
        source = bibliotheque / nom / f"{nom}.glb"
        fiche = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
        g, (binaire,) = lire_gltf(source)
        sommets = np.concatenate([tableau(g, binaire, p["attributes"]["POSITION"]) for p in g["meshes"][0]["primitives"]])
        pieds = sommets[sommets[:, 1] < PIED]
        centre = (pieds.min(0) + pieds.max(0)) / 2   # (Est, haut, Sud) de la bibliothèque
        decalage = np.array([-centre[0], centre[2]])
        octets, mesure = remettre(source, 180.0, decalage)
        (DOSSIER / f"{nom}.glb").write_bytes(octets)
        x0, y0, z0, x1, y1, z1 = mesure["boite"]
        catalogue[nom] = {
            "famille": "portique", "categorie": "mobilier",
            "dimensions": {"largeur": round(x1 - x0, 3), "longueur": round(z1 - z0, 3), "hauteur": y1,
                           "enfoncement": round(-y0, 3) + 0.0, "boite": mesure["boite"]},
            "variantes": [], "collision": "collision-colonly", "noeuds": {}, "classe_radar": "metal",
            "s57": {"classe": None, "attributs": {}},
            "placement": "décor de l'habillage ([[habillage.portiques]] de la fiche de zone) : origine au centre de "
                         "l'emprise de ses pieds, façade (côté de l'eau) au cap grille de la fiche, pied au sol du "
                         "monde, sans collision",
            "provenance": f"bibliothèque 3D d'ETDEL, {nom}.glb du {fiche['date']} (« {fiche['nom']} », "
                          f"{fiche['triangles']} triangles), remis à la charte par outils/monde_3d/banque_remarquables.py",
            "source": " | ".join(fiche["sources"]),
            "licence": "modèle tiers adapté par ETDEL, bibliothèque jamais diffusée ; licence que cite sa source : "
                       + (" ; ".join(sorted(set(re.findall(LICENCES, " ".join(fiche["sources"]))))) or "aucune"),
            "chemin": f"remarquables/{nom}.glb", "triangles": mesure["triangles"],
            "charte": {"cap_deg": 180.0, "jupe_m": mesure["jupe"], "origine_m": [round(float(d), 3) for d in decalage]},
            "images": []}
        mesures[nom] = mesure | {"fiche": fiche, "octets": len(octets)}
        print(f"  {nom} : décor générique, façade (côté de l'eau) vers −Z, origine au centre de ses pieds, déplacée de "
              f"{np.hypot(*decalage):.2f} m ; {mesure['triangles']} triangles, {source.stat().st_size} → {len(octets)} "
              f"octets ; emprise des pieds {pieds.max(0)[0] - pieds.min(0)[0]:.2f} × {pieds.max(0)[2] - pieds.min(0)[2]:.2f} "
              f"m ; corps de {y0:g} à {y1:g} m")
    banque_balisage.CATALOGUE.write_text(json.dumps(dict(sorted(catalogue.items())), ensure_ascii=False, indent=1)
                                         + "\n", encoding="utf-8")
    planche = {"sortie": str(BUILD / "apercus" / zone / "amers_planche.png"),   # groupes d'immeubles : deux par rang
               "rangs": [simples, *(groupes[k:k + 2] for k in range(0, len(groupes), 2))]}
    return planche, mesures


def produire_lointain(zone: str) -> dict:
    """Remet à la charte les modèles de [decor_lointain].poses de la fiche de zone (banque et catalogue) ; rend
    {modèle: mesure} pour le contrôle. Arrête si la fiche de zone et la fiche du modèle ne disent pas la même chose."""
    fiche_zone = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    table = fiche_zone["decor_lointain"]
    bibliotheque, nm = SOURCES / table["bibliotheque"], fiche_zone["niveaux"]["nm_ign69"]
    catalogue = json.loads(banque_balisage.CATALOGUE.read_text(encoding="utf-8"))
    DOSSIER.mkdir(parents=True, exist_ok=True)
    mesures = {}
    for pose in table["poses"]:
        nom = pose["modele"]
        source = bibliotheque / nom / f"{nom}.glb"
        fiche = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
        x, y = (float(v) for v in geo.geo_vers_monde(fiche["position"]["lat"], fiche["position"]["lon"]))
        cap, origine = cap_fiche(fiche), fiche["position"]["altitude_sol_ign69_m"]   # origine : z = 0 du modèle, en IGN69
        gamma = float(geo.convergence(x, y))
        # la fiche de zone arrondit : position au centième, cap grille à 1e-6 ° (0,02 mm à 1 km), cote exacte
        assert max(abs(x - pose["position"][0]), abs(y - pose["position"][1])) <= 0.005 + 1e-9, (nom, "position", x, y)
        assert abs((cap - gamma - pose["cap"] + 180.0) % 360.0 - 180.0) <= 5e-7, (nom, "cap", cap - gamma)
        assert abs(pose["cote"] - (origine - nm)) < 1e-9, (nom, "cote", origine - nm)
        octets, mesure = remettre(source, cap, np.zeros(2))
        (DOSSIER / f"{nom}.glb").write_bytes(octets)
        x0, y0, z0, x1, y1, z1 = mesure["boite"]
        catalogue[nom] = {
            "famille": famille(nom, fiche), "categorie": "remarquables",
            "dimensions": {"largeur": round(x1 - x0, 3), "longueur": round(z1 - z0, 3), "hauteur": y1,
                           "enfoncement": round(-y0, 3) + 0.0, "boite": mesure["boite"]},
            "variantes": [], "collision": "collision-colonly", "noeuds": {}, "classe_radar": RADAR[famille(nom, fiche)],
            "s57": {"classe": None, "attributs": {}},
            "placement": "décor vu de loin ([decor_lointain] de la fiche de zone), sans objet au maître : origine au milieu "
                         "des deux pylônes, celle de la fiche du modèle, à l'altitude IGN69 de la fiche (z du modèle = "
                         "altitude IGN69), au cap grille de la fiche de zone (cap défait − convergence), sans collision "
                         "(la boîte du modèle couvre le chenal), anneau toujours",
            "provenance": f"bibliothèque 3D d'ETDEL, {nom}.glb du {fiche['date']} (« {mesure['generateur']} », "
                          f"{fiche['triangles']} triangles), remis à la charte par outils/monde_3d/banque_remarquables.py",
            "source": " | ".join(fiche["sources"]),
            "licence": "modèle produit par ETDEL, bibliothèque jamais diffusée ; licences que citent ses sources : "
                       + (" ; ".join(sorted(set(re.findall(LICENCES, " ".join(fiche["sources"]))))) or "aucune"),
            "chemin": f"remarquables/{nom}.glb", "triangles": mesure["triangles"],
            "charte": {"cap_deg": cap, "jupe_m": mesure["jupe"], "origine_m": [0.0, 0.0], "origine_ign69_m": origine},
            "images": [{k: v for k, v in image.items() if k != "sha256"} for image in mesure["images"]]}
        mesures[nom] = mesure | {"fiche": fiche, "octets": len(octets)}
        print(f"  {nom} : cap défait {cap:g}°, origine gardée (milieu des pylônes) à {origine:g} m IGN69, jupe {mesure['jupe']:g} m ; "
              f"{mesure['triangles']} triangles, {source.stat().st_size} → {len(octets)} octets ; corps de {y0:g} à {y1:g} m, "
              f"{len(mesure['images'])} images, {sum(i['octets_video'] for i in mesure['images']) / 1e6:.2f} Mo en mémoire vidéo")
    banque_balisage.CATALOGUE.write_text(json.dumps(dict(sorted(catalogue.items())), ensure_ascii=False, indent=1)
                                         + "\n", encoding="utf-8")
    return mesures


def controler(mesures: dict) -> None:
    """Relit les .glb de la banque qui viennent d'être écrits et arrête à la première anomalie."""
    catalogue = json.loads(banque_balisage.CATALOGUE.read_text(encoding="utf-8"))
    for nom, e in sorted(catalogue.items()):
        if e["categorie"] not in ("remarquables", "mobilier") or nom not in mesures:
            continue

        def ok(condition, libelle: str) -> None:
            if not condition:
                raise AssertionError(f"{nom} : {libelle}")

        chemin, mesure = BANQUE / e["chemin"], mesures[nom]
        ok(chemin.is_file() and chemin.stem == nom and chemin.name.isascii()
           and chemin.name.replace("_", "").replace(".", "").isalnum(), "fichier absent, ou nom de fichier")
        gltf, noeuds = banque_balisage.lire_glb(chemin)
        ok(set(noeuds) == {"corps", "collision-colonly"}
           and not any({"translation", "rotation", "scale", "matrix"} & set(n) for n in noeuds.values()),
           "nœuds attendus : corps et collision-colonly, sans déplacement")
        corps, d = noeuds["corps"], e["dimensions"]
        avec_jupe = [*d["boite"][:1], min(d["boite"][1], -e["charte"]["jupe_m"]), *d["boite"][2:]]
        ok(np.allclose(corps["boite"], avec_jupe, atol=1e-3)
           and np.allclose(noeuds["collision-colonly"]["boite"], d["boite"], atol=1e-3),
           f"boîte du corps {corps['boite']} ou de la collision, autre que celle du catalogue {d['boite']}, jupe de "
           f"{e['charte']['jupe_m']} m en plus sous le corps")
        # pied à la cote 0, hors un modèle sans jupe (pièces inclinées) et un groupe d'immeubles, chacun à sa cote
        ok(d["enfoncement"] == 0.0 or mesure["jupe"] == 0.0 or "immeubles" in d,
           f"pied à {-d['enfoncement']} m au-dessus de la jupe")
        ok(corps["triangles"] == e["triangles"] == mesure["fiche"]["triangles"] - mesure["otes_triangles"]
           and (JUPE in corps["materiaux"]) == (mesure["jupe"] > 0.0), "triangles : ceux de la fiche, jupe comprise")
        octets = chemin.read_bytes()
        binaire = octets[20 + struct.unpack_from("<I", octets, 12)[0] + 8:]
        relues = [hashlib.sha256(binaire[v["byteOffset"]:v["byteOffset"] + v["byteLength"]]).hexdigest()
                  for v in (gltf["bufferViews"][i["bufferView"]] for i in gltf.get("images", []))]
        ok(relues == [i["sha256"] for i in mesure["images"]], "images autres que celles de la bibliothèque, ou que "
                                                             "leur réduction")
        reduites = [f"{i['nom']} {i['reduite_de'][0]} × {i['reduite_de'][1]} → {i['pixels'][0]} × {i['pixels'][1]}"
                    for i in e["images"] if "reduite_de" in i]
        print(f"  ok : {nom:27} {d['largeur']:6.1f} x {d['longueur']:6.1f} x {d['hauteur']:5.1f} m, pied à "
              f"{0.0 - d['enfoncement']:g} m, jupe de {e['charte']['jupe_m']:g} m, {e['triangles']:4} triangles, "
              f"{len(octets):6} octets, {len(relues) - len(reduites):2} images identiques à la bibliothèque"
              f"{', réduite : ' + ', '.join(reduites) if reduites else ''} ("
              f"{sum(video(i.get('reduite_de', i['pixels'])) for i in e['images']) / 1e6:5.2f} → "
              f"{sum(i['octets_video'] for i in e['images']) / 1e6:5.2f} Mo en mémoire vidéo), collision, "
              f"{e['classe_radar']}, {e['s57']['classe']} {e['s57']['attributs']}")
        for image in sorted(e["images"], key=lambda i: -i["octets_video"])[:2]:
            print(f"       {image['nom']:10} {image['pixels'][0]:4} x {image['pixels'][1]:4} px, "
                  f"{image['octets_video'] / 1e6:5.2f} Mo")
    print("  remarquables conformes au catalogue : fichier, nœuds, boîte, pied, jupe, triangles, images, collision")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Remet à la charte les remarquables d'une zone.")
    arguments.add_argument("--zone", required=True, help="nom de la zone : config/zones/<zone>.toml, maitres/<zone>/")
    arguments.add_argument("--lointain", action="store_true", help="ponts de [decor_lointain] seuls (ni maître, ni planche)")
    lu = arguments.parse_args()
    zone = lu.zone
    if lu.lointain:
        print(f"Ponts lointains de {zone} :")
        mesures = produire_lointain(zone)
        print("Contrôle des .glb relus :")
        controler(mesures)
        return
    planche, mesures = produire(zone)
    print("Contrôle des .glb relus :")
    controler(mesures)
    description = BUILD / "planche_remarquables" / zone / "planche.json"
    description.parent.mkdir(parents=True, exist_ok=True)
    description.write_text(json.dumps(planche, ensure_ascii=False, indent=1), encoding="utf-8")
    blender = subprocess.run(
        [str(generer.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
         "--python", str(Path(__file__).with_name("banque_remarquables_blender.py")), "--", str(description)],
        capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    print("Images, d'après Blender (étendue des valeurs de l'image, sur 255 ; une étendue faible : image à peu près "
          "unie, qu'une couleur de matériau remplacerait) :")
    print("\n".join("  " + ligne[3:] for ligne in blender.stdout.splitlines() if ligne.startswith(">> ")))
    print(f"Planche : {planche['sortie']}")


if __name__ == "__main__":
    main()
