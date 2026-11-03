# ETDEL © 2026 — chaîne d'import des modèles 3D tiers : lecture Collada (.dae, aussi dans un .kmz ou un .zip)
"""Lecture de Collada 1.4.1 et 1.5 (Khronos, ISO/PAS 17506:2012), bibliothèque standard (xml.etree, zipfile) et numpy.

Lu : `asset/unit` (mètres par unité : SketchUp écrit des pouces, 0,0254) et `asset/up_axis` (Y_UP, Z_UP, X_UP),
ramenés en mètres et Y vers le haut ; `library_geometries` (triangles, polylist, polygons, découpés en éventails ;
entrées VERTEX, NORMAL, TEXCOORD, COLOR avec leurs décalages) ; `library_visual_scenes` et `library_nodes` (matrix,
translate, rotate, scale ; instance_geometry, instance_node ; bind_material) ; `library_materials`,
`library_effects` (profile_COMMON : couleur diffuse ou texture par sampler2D/surface, transparence, double face de
SketchUp) ; `library_images` (fichiers lus à côté du .dae ou dans l'archive). Les instance_camera et instance_light
sont comptées et écartées.

Couleurs : Collada ne fixe pas leur espace ; les exportateurs courants (SketchUp, Blender) écrivent les couleurs de
l'interface, en sRGB : elles sont passées en linéaire (formule de la norme sRGB, CEI 61966-2-1) pour suivre la
convention de glTF.

Un `.kmz` (Google Earth) ou un `.zip` (3D Warehouse) est lu dans l'archive : le `.dae` désigné par `doc.kml`
(`<Model><Link><href>`), sinon le premier `.dae` trouvé ; les textures sont lues dans l'archive.
"""

from __future__ import annotations

import posixpath
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from urllib.parse import unquote

import numpy as np

from pytheas.outils.modele3d_scene import Image3D, Materiau, Objet, Scene3D, appliquer, materiau_defaut


class ErreurCollada(ValueError):
    pass


def lineaire(c: np.ndarray) -> np.ndarray:
    """sRGB → linéaire (CEI 61966-2-1)."""
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _sans_espace_de_noms(racine: ET.Element) -> None:
    for el in racine.iter():
        el.tag = _local(el.tag)


def _flottants(texte: str | None) -> np.ndarray:
    return np.array(texte.split(), dtype=np.float64) if texte and texte.strip() else np.zeros(0)


def _entiers(texte: str | None) -> np.ndarray:
    return np.array(texte.split(), dtype=np.int64) if texte and texte.strip() else np.zeros(0, dtype=np.int64)


def _ref(url: str | None) -> str:
    return (url or "").lstrip("#")


class _Source:
    """Lecture des fichiers à côté du .dae (dossier ou archive)."""

    def __init__(self, dossier: Path | None = None, archive: zipfile.ZipFile | None = None, base: str = ""):
        self.dossier, self.archive, self.base = dossier, archive, base

    def lire(self, chemin: str) -> bytes | None:
        chemin = unquote(chemin)
        if chemin.startswith("file:///"):
            chemin = chemin[8:]
        elif chemin.startswith("file://"):
            chemin = chemin[7:]
        try:
            if self.archive is not None:
                nom = posixpath.normpath(posixpath.join(self.base, chemin.replace("\\", "/")))
                noms = {n.lower(): n for n in self.archive.namelist()}
                if nom.lower() in noms:
                    return self.archive.read(noms[nom.lower()])
                court = posixpath.basename(nom).lower()
                for n in self.archive.namelist():
                    if posixpath.basename(n).lower() == court:
                        return self.archive.read(n)
                return None
            p = Path(chemin)
            if not p.is_absolute():
                p = self.dossier / chemin
            if not p.exists():
                p = self.dossier / Path(chemin).name
            return p.read_bytes() if p.exists() else None
        except (OSError, KeyError, ValueError):
            return None


def lire_collada(chemin: str | Path) -> Scene3D:
    """Scène aplatie d'un .dae, .kmz ou .zip (mètres, Y vers le haut)."""
    chemin = Path(chemin)
    if chemin.suffix.lower() in (".kmz", ".zip"):
        with zipfile.ZipFile(chemin) as archive:
            dae = _dae_de_l_archive(archive)
            if dae is None:
                raise ErreurCollada(f"{chemin.name} : aucun fichier .dae dans l'archive")
            source = _Source(archive=archive, base=posixpath.dirname(dae))
            return _lire(archive.read(dae), source, f"{chemin.name}:{dae}")
    return _lire(chemin.read_bytes(), _Source(dossier=chemin.parent), chemin.name)


def _dae_de_l_archive(archive: zipfile.ZipFile) -> str | None:
    noms = archive.namelist()
    kml = next((n for n in noms if n.lower().endswith(".kml")), None)
    if kml is not None:
        try:
            racine = ET.fromstring(archive.read(kml))
            _sans_espace_de_noms(racine)
            for href in racine.iter("href"):
                cible = posixpath.normpath(posixpath.join(posixpath.dirname(kml), (href.text or "").strip()))
                for n in noms:
                    if n.lower() == cible.lower() and n.lower().endswith(".dae"):
                        return n
        except ET.ParseError:
            pass
    return next((n for n in noms if n.lower().endswith(".dae")), None)


def _matrice_noeud(noeud: ET.Element) -> np.ndarray:
    m = np.eye(4)
    for el in noeud:
        t = el.tag
        v = _flottants(el.text)
        if t == "matrix" and len(v) == 16:
            m = m @ v.reshape(4, 4)                     # Collada : rangée par lignes
        elif t == "translate" and len(v) == 3:
            tr = np.eye(4)
            tr[:3, 3] = v
            m = m @ tr
        elif t == "rotate" and len(v) == 4:
            axe = v[:3] / max(np.linalg.norm(v[:3]), 1e-30)
            a = np.radians(v[3])
            x, y, z = axe
            c, s, cc = np.cos(a), np.sin(a), 1.0 - np.cos(a)
            r = np.eye(4)
            r[:3, :3] = [[c + x * x * cc, x * y * cc - z * s, x * z * cc + y * s],
                         [y * x * cc + z * s, c + y * y * cc, y * z * cc - x * s],
                         [z * x * cc - y * s, z * y * cc + x * s, c + z * z * cc]]
            m = m @ r
        elif t == "scale" and len(v) == 3:
            m = m @ np.diag([v[0], v[1], v[2], 1.0])
    return m


def _lire(octets: bytes, source: _Source, nom_fichier: str) -> Scene3D:
    try:
        racine = ET.fromstring(octets)
    except ET.ParseError as e:
        raise ErreurCollada(f"{nom_fichier} : XML illisible ({e})") from e
    _sans_espace_de_noms(racine)
    if racine.tag != "COLLADA":
        raise ErreurCollada(f"{nom_fichier} : pas un document Collada")
    scene = Scene3D(format=f"Collada {racine.get('version', '?')}")
    unite = racine.find("asset/unit")
    scene.unite = float(unite.get("meter", "1")) if unite is not None else 1.0
    haut = (racine.findtext("asset/up_axis") or "Y_UP").strip().upper()
    scene.haut_fichier = haut[0] if haut[:1] in ("X", "Y", "Z") else "Y"
    ids = {el.get("id"): el for el in racine.iter() if el.get("id")}

    # Images.
    images: dict[str, int] = {}
    for im in racine.iter("image"):
        init = im.find("init_from")
        chemin = (init.findtext("ref") if init is not None and init.find("ref") is not None
                  else (init.text if init is not None else None))
        if not chemin:
            continue
        donnees = source.lire(chemin.strip())
        if donnees is None:
            scene.remarques.append(f"texture introuvable : {chemin.strip()}")
            continue
        mime = "image/png" if donnees[:4] == b"\x89PNG" else "image/jpeg"
        if mime == "image/jpeg" and donnees[:2] != b"\xff\xd8":
            scene.remarques.append(f"texture {chemin.strip()} ni PNG ni JPEG : ignorée")
            continue
        images[im.get("id")] = len(scene.images)
        scene.images.append(Image3D(Path(chemin.strip()).name, donnees, mime))

    # Effets → matériaux.
    def materiau_effet(effet: ET.Element, nom: str) -> Materiau:
        m = Materiau(nom=nom)
        params = {p.get("sid"): p for p in effet.iter("newparam")}
        technique = None
        for t in ("phong", "lambert", "blinn", "constant"):
            technique = effet.find(f".//technique/{t}")
            if technique is not None:
                break
        if technique is None:
            return m
        diffuse = technique.find("diffuse")
        if technique.tag == "constant":
            diffuse = technique.find("emission")
        if diffuse is not None:
            couleur = diffuse.find("color")
            tex = diffuse.find("texture")
            if couleur is not None:
                v = _flottants(couleur.text)
                if len(v) >= 3:
                    rgb = lineaire(v[:3])
                    m.couleur = (float(rgb[0]), float(rgb[1]), float(rgb[2]), float(v[3]) if len(v) > 3 else 1.0)
            if tex is not None:
                nom_tex = tex.get("texture")
                image = None
                p = params.get(nom_tex)
                if p is not None and p.find("sampler2D") is not None:
                    s2d = p.find("sampler2D")
                    src = s2d.findtext("source")
                    inst = s2d.find("instance_image")
                    if inst is not None:
                        image = _ref(inst.get("url"))
                    elif src and src in params and params[src].find("surface") is not None:
                        image = params[src].find("surface").findtext("init_from")
                if image is None and nom_tex in images:
                    image = nom_tex
                if image is not None and image.strip() in images:
                    m.texture = images[image.strip()]
                    m.couleur = (1.0, 1.0, 1.0, m.couleur[3])
        transparence = technique.find("transparency/float")
        transparent = technique.find("transparent")
        if transparence is not None and transparent is not None:
            t = float(transparence.text or 1.0)
            mode = transparent.get("opaque", "A_ONE")
            couleur_t = _flottants(transparent.findtext("color"))
            a = t * (couleur_t[3] if mode == "A_ONE" and len(couleur_t) > 3 else 1.0)
            if mode == "RGB_ZERO" and len(couleur_t) >= 3:
                a = 1.0 - t * float(np.mean(couleur_t[:3]))
            if a < 0.999:
                m.couleur = (*m.couleur[:3], float(a))
        if m.couleur[3] < 0.999:
            m.alpha = "BLEND"
        for d in effet.iter("double_sided"):
            if (d.text or "").strip() in ("1", "true"):
                m.double_face = True
        if technique.tag == "constant":
            m.rugosite = 1.0
        return m

    materiaux: dict[str, int] = {}
    for mat in racine.iter("material"):
        inst = mat.find("instance_effect")
        effet = ids.get(_ref(inst.get("url"))) if inst is not None else None
        nom = mat.get("name") or mat.get("id") or "materiau"
        m = materiau_effet(effet, nom) if effet is not None else Materiau(nom=nom)
        materiaux[mat.get("id")] = len(scene.materiaux)
        scene.materiaux.append(m)

    cache_geometries: dict[str, list[tuple[str, np.ndarray, np.ndarray, np.ndarray | None, np.ndarray | None,
                                           np.ndarray | None]]] = {}

    def lire_source(id_source: str) -> np.ndarray:
        el = ids.get(id_source)
        if el is None:
            raise ErreurCollada(f"{nom_fichier} : source {id_source} introuvable")
        if el.tag == "vertices":
            pos = next(i for i in el.findall("input") if i.get("semantic") == "POSITION")
            return lire_source(_ref(pos.get("source")))
        tableau = _flottants(el.findtext("float_array"))
        acc = el.find("technique_common/accessor")
        pas = int(acc.get("stride", "1")) if acc is not None else 1
        compte = int(acc.get("count", len(tableau) // max(pas, 1))) if acc is not None else len(tableau) // pas
        decal = int(acc.get("offset", "0")) if acc is not None else 0
        params = [p for p in acc.findall("param")] if acc is not None else []
        utiles = [k for k, p in enumerate(params) if p.get("name")] or list(range(pas))
        t = tableau[decal:decal + compte * pas].reshape(compte, pas)
        return t[:, utiles] if len(utiles) < pas else t

    def geometrie(id_geo: str):
        if id_geo in cache_geometries:
            return cache_geometries[id_geo]
        geo = ids.get(id_geo)
        lots = []
        maillage = geo.find("mesh") if geo is not None else None
        if maillage is None:
            cache_geometries[id_geo] = lots
            return lots
        for prim in maillage:
            if prim.tag not in ("triangles", "polylist", "polygons", "trifans", "tristrips"):
                continue
            entrees = prim.findall("input")
            if not entrees:
                continue
            decalage_max = max(int(i.get("offset", "0")) for i in entrees) + 1
            listes = [_entiers(p.text) for p in prim.findall("p")]
            if prim.tag == "triangles":
                coins = listes[0].reshape(-1, decalage_max) if listes else np.zeros((0, decalage_max), np.int64)
                faces = coins.reshape(-1, 3, decalage_max)
            else:
                if prim.tag == "polylist":
                    vcount = _entiers(prim.findtext("vcount"))
                    tout = listes[0].reshape(-1, decalage_max) if listes else np.zeros((0, decalage_max), np.int64)
                    polys, k = [], 0
                    for n in vcount:
                        polys.append(tout[k:k + n])
                        k += n
                else:
                    polys = [p.reshape(-1, decalage_max) for p in listes]
                morceaux = []
                for poly in polys:
                    if len(poly) < 3:
                        continue
                    if prim.tag == "tristrips":
                        for j in range(len(poly) - 2):
                            t = poly[[j, j + 1, j + 2]] if j % 2 == 0 else poly[[j + 1, j, j + 2]]
                            morceaux.append(t[None])
                    else:
                        idx = np.arange(1, len(poly) - 1)
                        morceaux.append(np.stack([np.repeat(poly[:1], len(idx), axis=0), poly[idx], poly[idx + 1]],
                                                 axis=1))
                faces = np.concatenate(morceaux) if morceaux else np.zeros((0, 3, decalage_max), np.int64)
            if len(faces) == 0:
                continue
            coins = faces.reshape(-1, decalage_max)
            uniques, inverse = np.unique(coins, axis=0, return_inverse=True)
            tri = inverse.reshape(-1, 3)
            positions = normales = uv = couleurs = None
            for e in entrees:
                sem, off = e.get("semantic"), int(e.get("offset", "0"))
                ensemble = int(e.get("set", "0"))
                if sem == "VERTEX":
                    positions = lire_source(_ref(e.get("source")))[uniques[:, off]][:, :3]
                    sommets = ids.get(_ref(e.get("source")))
                    for sous in (sommets.findall("input") if sommets is not None else []):
                        if sous.get("semantic") == "NORMAL" and normales is None:
                            normales = lire_source(_ref(sous.get("source")))[uniques[:, off]][:, :3]
                        if sous.get("semantic") == "TEXCOORD" and uv is None:
                            uv = lire_source(_ref(sous.get("source")))[uniques[:, off]][:, :2]
                elif sem == "NORMAL":
                    normales = lire_source(_ref(e.get("source")))[uniques[:, off]][:, :3]
                elif sem == "TEXCOORD" and (uv is None or ensemble == 0):
                    uv = lire_source(_ref(e.get("source")))[uniques[:, off]][:, :2]
                elif sem == "COLOR" and couleurs is None:
                    c = lire_source(_ref(e.get("source")))[uniques[:, off]]
                    rgb = lineaire(c[:, :3])
                    couleurs = np.concatenate([rgb, c[:, 3:4] if c.shape[1] > 3 else np.ones((len(c), 1))], axis=1)
            if positions is None:
                continue
            if uv is not None:
                uv = uv.copy()
                uv[:, 1] = 1.0 - uv[:, 1]                  # Collada : v vers le haut ; glTF : v vers le bas
            lots.append((prim.get("material", ""), positions, tri, normales, uv, couleurs))
        cache_geometries[id_geo] = lots
        return lots

    def parcourir(noeud: ET.Element, parent: np.ndarray, chemin: str, profondeur: int = 0) -> None:
        if profondeur > 64:
            return
        monde = parent @ _matrice_noeud(noeud)
        nom = noeud.get("name") or noeud.get("id") or "noeud"
        chemin_n = f"{chemin}/{nom}" if chemin else nom
        for el in noeud:
            if el.tag == "instance_camera":
                scene.cameras += 1
            elif el.tag == "instance_light":
                scene.lumieres += 1
            elif el.tag in ("instance_geometry", "instance_controller"):
                id_geo = _ref(el.get("url"))
                if el.tag == "instance_controller":
                    ctrl = ids.get(id_geo)
                    skin = ctrl.find("skin") if ctrl is not None else None
                    id_geo = _ref(skin.get("source")) if skin is not None else ""
                liaisons = {im.get("symbol"): _ref(im.get("target")) for im in el.iter("instance_material")}
                geo = ids.get(id_geo)
                nom_geo = (geo.get("name") or id_geo) if geo is not None else id_geo
                for k, (symbole, pos, tri, nrm, uv, coul) in enumerate(geometrie(id_geo)):
                    cible = liaisons.get(symbole, symbole)
                    indice_mat = materiaux.get(cible)
                    if indice_mat is None:
                        indice_mat = materiau_defaut(scene)
                    objet = Objet(nom=f"{chemin_n}/{nom_geo}#{k}", nom_maillage=nom_geo, positions=pos.copy(),
                                  triangles=tri.copy(), materiau=indice_mat,
                                  normales=None if nrm is None else nrm.copy(), uv=uv, couleurs=coul)
                    appliquer(objet, monde)
                    scene.objets.append(objet)
            elif el.tag == "instance_node":
                cible = ids.get(_ref(el.get("url")))
                if cible is not None:
                    parcourir(cible, monde, chemin_n, profondeur + 1)
            elif el.tag == "node":
                parcourir(el, monde, chemin_n, profondeur + 1)

    inst = racine.find("scene/instance_visual_scene")
    vs = ids.get(_ref(inst.get("url"))) if inst is not None else None
    if vs is None:
        vs = racine.find("library_visual_scenes/visual_scene")
    if vs is None:
        raise ErreurCollada(f"{nom_fichier} : aucune scène visuelle")
    # Unité et axe vertical : mètres, Y vers le haut.
    base = np.eye(4) * scene.unite
    base[3, 3] = 1.0
    if scene.haut_fichier == "Z":
        axes = np.array([[1.0, 0, 0, 0], [0, 0, 1.0, 0], [0, -1.0, 0, 0], [0, 0, 0, 1.0]])
    elif scene.haut_fichier == "X":
        axes = np.array([[0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]])
    else:
        axes = np.eye(4)
    for n in vs.findall("node"):
        parcourir(n, axes @ base, "")
    return scene
