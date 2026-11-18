# ETDEL © 2026 — chaîne d'import des modèles 3D tiers : lecture et écriture glTF 2.0 (.gltf, .glb), bibliothèque standard et numpy
"""Lecture et écriture de glTF 2.0 (spécification Khronos glTF 2.0, 2021), sans bibliothèque tierce.

Lecture (`lire_gltf`) : `.glb` (en-tête, morceaux JSON et BIN) et `.gltf` (tampons externes ou en `data:` base64) ;
accesseurs de tous types (entiers normalisés compris, `byteStride`, accesseurs creux) ; nœuds par matrice ou par
TRS ; scène par défaut ; primitives triangles, bandes et éventails (points et lignes ignorés) ; attributs POSITION,
NORMAL, TEXCOORD_n, COLOR_0 ; matériaux PBR (couleur, texture de couleur, rugosité, métal, alpha, double face ;
extension KHR_materials_pbrSpecularGlossiness lue pour sa couleur diffuse) ; images intégrées ou en fichiers. Les
caméras et les lumières (KHR_lights_punctual) sont comptées et écartées. Le résultat est une `Scene3D` aplatie.

Écriture (`ecrire_glb`) : un `.glb` d'une scène, de ses maillages (un ou plusieurs lots par maillage), de nœuds vides
nommés (points des feux) et de matériaux PBR à texture intégrée.
"""

from __future__ import annotations

import base64
import json
import os
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.outils.modele3d_scene import Image3D, Materiau, Objet, Scene3D, materiau_defaut

_TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NORMALISE = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}
_COMPOSANTES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


class ErreurGltf(ValueError):
    pass


# --- Lecture --------------------------------------------------------------------------------------------------------

def _lire_conteneur(chemin: Path) -> tuple[dict, bytes | None]:
    octets = chemin.read_bytes()
    if octets[:4] == b"glTF":
        version, longueur = struct.unpack_from("<II", octets, 4)
        if version != 2:
            raise ErreurGltf(f"{chemin.name} : glb de version {version} (seule la 2 est lue)")
        pos, doc, binaire = 12, None, None
        while pos < min(longueur, len(octets)):
            taille, genre = struct.unpack_from("<II", octets, pos)
            morceau = octets[pos + 8:pos + 8 + taille]
            if genre == 0x4E4F534A:
                doc = json.loads(morceau.decode("utf-8"))
            elif genre == 0x004E4942 and binaire is None:
                binaire = morceau
            pos += 8 + taille
        if doc is None:
            raise ErreurGltf(f"{chemin.name} : morceau JSON absent")
        return doc, binaire
    return json.loads(octets.decode("utf-8-sig")), None


def _octets_uri(uri: str, dossier: Path) -> bytes:
    if uri.startswith("data:"):
        return base64.b64decode(uri.split(",", 1)[1])
    from urllib.parse import unquote
    return (dossier / unquote(uri)).read_bytes()


class _Lecteur:
    def __init__(self, doc: dict, binaire: bytes | None, dossier: Path):
        self.doc, self.dossier = doc, dossier
        self.tampons = []
        for i, t in enumerate(doc.get("buffers", [])):
            if "uri" in t:
                self.tampons.append(_octets_uri(t["uri"], dossier))
            elif binaire is not None and i == 0:
                self.tampons.append(binaire)
            else:
                raise ErreurGltf(f"tampon {i} sans données")
        self._cache: dict[int, np.ndarray] = {}

    def vue(self, indice: int) -> tuple[bytes, int, int | None]:
        v = self.doc["bufferViews"][indice]
        tampon = self.tampons[v["buffer"]]
        debut = v.get("byteOffset", 0)
        return tampon[debut:debut + v["byteLength"]], 0, v.get("byteStride")

    def accesseur(self, indice: int) -> np.ndarray:
        if indice in self._cache:
            return self._cache[indice]
        a = self.doc["accessors"][indice]
        genre, n = a["componentType"], a["count"]
        k = _COMPOSANTES[a["type"]]
        dt = np.dtype(_TYPES[genre]).newbyteorder("<")
        if "bufferView" in a and n > 0:
            donnees, _, pas = self.vue(a["bufferView"])
            decalage = a.get("byteOffset", 0)
            taille = dt.itemsize * k
            if pas and pas != taille:
                brut = np.frombuffer(donnees, dtype=np.uint8, count=(n - 1) * pas + taille, offset=decalage)
                lignes = np.lib.stride_tricks.as_strided(brut, shape=(n, taille), strides=(pas, 1))
                valeurs = np.ascontiguousarray(lignes).view(dt).reshape(n, k)
            else:
                valeurs = np.frombuffer(donnees, dtype=dt, count=n * k, offset=decalage).reshape(n, k)
            valeurs = valeurs.astype(np.float64 if genre == 5126 or a.get("normalized") else np.int64)
        else:
            valeurs = np.zeros((n, k), dtype=np.float64 if genre == 5126 or a.get("normalized") else np.int64)
        if a.get("normalized") and genre in _NORMALISE:
            valeurs = np.maximum(valeurs / _NORMALISE[genre], -1.0)
        creux = a.get("sparse")
        if creux:
            idx_a = creux["indices"]
            d_i, _, _ = self.vue(idx_a["bufferView"])
            idx = np.frombuffer(d_i, dtype=np.dtype(_TYPES[idx_a["componentType"]]).newbyteorder("<"),
                                count=creux["count"], offset=idx_a.get("byteOffset", 0)).astype(np.int64)
            val_a = creux["values"]
            d_v, _, _ = self.vue(val_a["bufferView"])
            val = np.frombuffer(d_v, dtype=dt, count=creux["count"] * k, offset=val_a.get("byteOffset", 0))
            val = val.reshape(-1, k).astype(valeurs.dtype)
            if a.get("normalized") and genre in _NORMALISE:
                val = val / _NORMALISE[genre]
            valeurs = valeurs.copy()
            valeurs[idx] = val
        self._cache[indice] = valeurs
        return valeurs

    def image(self, indice: int) -> Image3D | None:
        im = self.doc["images"][indice]
        try:
            if "bufferView" in im:
                octets = self.vue(im["bufferView"])[0]
            else:
                octets = _octets_uri(im["uri"], self.dossier)
        except (OSError, KeyError, ValueError):
            return None
        mime = im.get("mimeType") or ("image/png" if octets[:4] == b"\x89PNG" else "image/jpeg")
        return Image3D(im.get("name", f"image_{indice}"), bytes(octets), mime)


def _matrice_noeud(n: dict) -> np.ndarray:
    if "matrix" in n:
        return np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T     # colonnes d'abord (spécification)
    t = np.array(n.get("translation", [0.0, 0.0, 0.0]), dtype=np.float64)
    x, y, z, w = n.get("rotation", [0.0, 0.0, 0.0, 1.0])
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    s = np.array(n.get("scale", [1.0, 1.0, 1.0]), dtype=np.float64)
    m = np.eye(4)
    m[:3, :3] = r * s
    m[:3, 3] = t
    return m


def _triangles(mode: int, indices: np.ndarray) -> np.ndarray | None:
    if mode == 4:
        return indices[: len(indices) // 3 * 3].reshape(-1, 3)
    if mode == 5:          # bande : sens alterné
        if len(indices) < 3:
            return np.zeros((0, 3), dtype=np.int64)
        t = np.stack([indices[:-2], indices[1:-1], indices[2:]], axis=1)
        impairs = np.arange(len(t)) % 2 == 1
        t[impairs] = t[impairs][:, [1, 0, 2]]
        return t
    if mode == 6:          # éventail
        if len(indices) < 3:
            return np.zeros((0, 3), dtype=np.int64)
        return np.stack([np.full(len(indices) - 2, indices[0]), indices[1:-1], indices[2:]], axis=1)
    return None


def lire_gltf(chemin: str | Path) -> Scene3D:
    """Scène aplatie d'un fichier .gltf ou .glb (repère du fichier : Y vers le haut, mètres)."""
    chemin = Path(chemin)
    doc, binaire = _lire_conteneur(chemin)
    if not str(doc.get("asset", {}).get("version", "2")).startswith("2"):
        raise ErreurGltf(f"{chemin.name} : glTF {doc['asset'].get('version')} (seul glTF 2.0 est lu)")
    lecteur = _Lecteur(doc, binaire, chemin.parent)
    scene = Scene3D(format="glTF 2.0", haut_fichier="Y")
    # Images et matériaux.
    correspondance_images: dict[int, int] = {}
    for i in range(len(doc.get("images", []))):
        image = lecteur.image(i)
        if image is not None:
            correspondance_images[i] = len(scene.images)
            scene.images.append(image)
        else:
            scene.remarques.append(f"image {i} illisible : texture ignorée")

    def texture(info: dict | None) -> int | None:
        if not info:
            return None
        tex = doc.get("textures", [])[info["index"]]
        source = tex.get("source")
        if source is None:
            for ext in tex.get("extensions", {}).values():
                source = ext.get("source", source)
        return correspondance_images.get(source) if source is not None else None

    for i, m in enumerate(doc.get("materials", [])):
        pbr = m.get("pbrMetallicRoughness", {})
        couleur = tuple(pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0]))
        tex = texture(pbr.get("baseColorTexture"))
        sg = m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness")
        if sg:
            couleur = tuple(sg.get("diffuseFactor", couleur))
            tex = texture(sg.get("diffuseTexture")) if tex is None else tex
        scene.materiaux.append(Materiau(
            nom=m.get("name", f"materiau_{i}"), couleur=couleur, texture=tex,
            rugosite=float(pbr.get("roughnessFactor", 1.0)), metal=float(pbr.get("metallicFactor", 1.0 if not sg
                                                                                              else 0.0)),
            alpha=m.get("alphaMode", "OPAQUE"), seuil_alpha=float(m.get("alphaCutoff", 0.5)),
            double_face=bool(m.get("doubleSided", False))))
    noeuds = doc.get("nodes", [])
    scenes = doc.get("scenes", [])
    if scenes:
        racines = scenes[doc.get("scene", 0)].get("nodes", [])
    else:
        enfants = {e for n in noeuds for e in n.get("children", [])}
        racines = [i for i in range(len(noeuds)) if i not in enfants]

    def parcourir(i: int, parent: np.ndarray, chemin_noeud: str) -> None:
        n = noeuds[i]
        monde = parent @ _matrice_noeud(n)
        nom = n.get("name", f"noeud_{i}")
        chemin_n = f"{chemin_noeud}/{nom}" if chemin_noeud else nom
        if "camera" in n:
            scene.cameras += 1
        if "KHR_lights_punctual" in n.get("extensions", {}):
            scene.lumieres += 1
        if "mesh" in n:
            _ajouter_maillage(scene, lecteur, doc["meshes"][n["mesh"]], monde, chemin_n, n["mesh"])
        for e in n.get("children", []):
            parcourir(e, monde, chemin_n)

    for r in racines:
        parcourir(r, np.eye(4), "")
    return scene


def _ajouter_maillage(scene: Scene3D, lecteur: _Lecteur, maillage: dict, monde: np.ndarray, chemin: str,
                      indice: int) -> None:
    from pytheas.outils.modele3d_scene import appliquer
    nom_maillage = maillage.get("name", f"maillage_{indice}")
    for k, prim in enumerate(maillage.get("primitives", [])):
        attributs = prim.get("attributes", {})
        if "POSITION" not in attributs:
            continue
        positions = lecteur.accesseur(attributs["POSITION"]).astype(np.float64)
        n = len(positions)
        indices = (lecteur.accesseur(prim["indices"]).reshape(-1) if "indices" in prim
                   else np.arange(n, dtype=np.int64)).astype(np.int64)
        tri = _triangles(prim.get("mode", 4), indices)
        if tri is None or len(tri) == 0:
            continue
        materiau = prim.get("material")
        if materiau is None:
            materiau = materiau_defaut(scene)
        uv = None
        if "TEXCOORD_0" in attributs:
            uv = lecteur.accesseur(attributs["TEXCOORD_0"]).astype(np.float64)
        couleurs = None
        if "COLOR_0" in attributs:
            c = lecteur.accesseur(attributs["COLOR_0"]).astype(np.float64)
            couleurs = np.concatenate([c, np.ones((n, 1))], axis=1) if c.shape[1] == 3 else c
        normales = lecteur.accesseur(attributs["NORMAL"]).astype(np.float64) if "NORMAL" in attributs else None
        objet = Objet(nom=chemin + (f"#{k}" if len(maillage["primitives"]) > 1 else ""), nom_maillage=nom_maillage,
                      positions=positions, triangles=tri, materiau=int(materiau), normales=normales, uv=uv,
                      couleurs=couleurs)
        appliquer(objet, monde)
        scene.objets.append(objet)


# --- Écriture -------------------------------------------------------------------------------------------------------

@dataclass
class Lot:
    """Une primitive d'un maillage écrit : sommets uniques (float32) et indices."""
    positions: np.ndarray
    normales: np.ndarray
    uv: np.ndarray | None
    couleurs: np.ndarray | None
    indices: np.ndarray            # (m, 3) uint32
    materiau: int


@dataclass
class NoeudEcrit:
    nom: str
    lots: list[Lot] = field(default_factory=list)          # vide : nœud sans maillage (point repère)
    translation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotation: tuple[float, float, float, float] | None = None     # quaternion (x, y, z, w)
    echelle: tuple[float, float, float] | None = None
    camera: bool = False                                           # nœud porteur d'une caméra (essais)
    extras: dict | None = None
    enfants: list["NoeudEcrit"] = field(default_factory=list)


class _Ecrivain:
    def __init__(self):
        self.binaire = bytearray()
        self.vues: list[dict] = []
        self.accesseurs: list[dict] = []

    def _aligner(self) -> None:
        while len(self.binaire) % 4:
            self.binaire.append(0)

    def vue(self, octets: bytes, cible: int | None = None) -> int:
        self._aligner()
        v = {"buffer": 0, "byteOffset": len(self.binaire), "byteLength": len(octets)}
        if cible is not None:
            v["target"] = cible
        self.binaire.extend(octets)
        self.vues.append(v)
        return len(self.vues) - 1

    def accesseur(self, tableau: np.ndarray, genre: str, cible: int, bornes: bool = False) -> int:
        if tableau.dtype == np.uint32:
            composant = 5125
        else:
            tableau = tableau.astype(np.float32)
            composant = 5126
        a = {"bufferView": self.vue(np.ascontiguousarray(tableau).astype("<" + tableau.dtype.str[1:]).tobytes(),
                                    cible),
             "componentType": composant, "count": int(len(tableau)), "type": genre}
        if bornes:
            a["min"] = [float(v) for v in tableau.min(axis=0)]
            a["max"] = [float(v) for v in tableau.max(axis=0)]
        self.accesseurs.append(a)
        return len(self.accesseurs) - 1


def ecrire_glb(chemin: str | Path, racine: NoeudEcrit, materiaux: list[Materiau], images: list[Image3D],
               generateur: str = "Pytheas") -> int:
    """Écrit un .glb (scène unique de racine `racine`) ; rend sa taille en octets."""
    e = _Ecrivain()
    doc: dict = {"asset": {"version": "2.0", "generator": generateur}, "scene": 0, "nodes": [], "meshes": []}
    # Images et textures : seules celles employées par un matériau écrit.
    images_ecrites: dict[int, int] = {}
    textures: list[dict] = []
    images_doc: list[dict] = []
    for m in materiaux:
        if m.texture is not None and m.texture not in images_ecrites:
            im = images[m.texture]
            images_doc.append({"name": im.nom, "mimeType": im.type_mime, "bufferView": e.vue(im.octets)})
            textures.append({"source": len(images_doc) - 1, "sampler": 0})
            images_ecrites[m.texture] = len(textures) - 1
    mats_doc = []
    for m in materiaux:
        pbr = {"baseColorFactor": [float(c) for c in m.couleur], "metallicFactor": float(m.metal),
               "roughnessFactor": float(m.rugosite)}
        if m.texture is not None:
            pbr["baseColorTexture"] = {"index": images_ecrites[m.texture]}
        md = {"name": m.nom, "pbrMetallicRoughness": pbr}
        if m.alpha != "OPAQUE":
            md["alphaMode"] = m.alpha
            if m.alpha == "MASK":
                md["alphaCutoff"] = float(m.seuil_alpha)
        if m.double_face:
            md["doubleSided"] = True
        mats_doc.append(md)

    def ecrire_noeud(n: NoeudEcrit) -> int:
        nd: dict = {"name": n.nom}
        if any(abs(v) > 0.0 for v in n.translation):
            nd["translation"] = [float(v) for v in n.translation]
        if n.rotation is not None:
            nd["rotation"] = [float(v) for v in n.rotation]
        if n.echelle is not None:
            nd["scale"] = [float(v) for v in n.echelle]
        if n.camera:
            doc.setdefault("cameras", []).append({"type": "perspective",
                                                  "perspective": {"yfov": 0.8, "znear": 0.1}})
            nd["camera"] = len(doc["cameras"]) - 1
        if n.extras:
            nd["extras"] = n.extras
        if n.lots:
            prims = []
            for lot in n.lots:
                attrs = {"POSITION": e.accesseur(lot.positions, "VEC3", 34962, bornes=True),
                         "NORMAL": e.accesseur(lot.normales, "VEC3", 34962)}
                if lot.uv is not None:
                    attrs["TEXCOORD_0"] = e.accesseur(lot.uv, "VEC2", 34962)
                if lot.couleurs is not None:
                    attrs["COLOR_0"] = e.accesseur(lot.couleurs, "VEC4", 34962)
                prims.append({"attributes": attrs, "indices": e.accesseur(lot.indices.reshape(-1).astype(np.uint32),
                                                                          "SCALAR", 34963),
                              "material": int(lot.materiau), "mode": 4})
            doc["meshes"].append({"name": n.nom, "primitives": prims})
            nd["mesh"] = len(doc["meshes"]) - 1
        doc["nodes"].append(nd)
        indice = len(doc["nodes"]) - 1
        if n.enfants:
            nd["children"] = [ecrire_noeud(c) for c in n.enfants]
        return indice

    doc["scenes"] = [{"nodes": [ecrire_noeud(racine)]}]
    if not doc["meshes"]:
        del doc["meshes"]
    if mats_doc:
        doc["materials"] = mats_doc
    if textures:
        doc["textures"] = textures
        doc["images"] = images_doc
        doc["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    e._aligner()
    doc["buffers"] = [{"byteLength": len(e.binaire)}]
    doc["bufferViews"] = e.vues
    doc["accessors"] = e.accesseurs
    texte = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    texte += b" " * ((4 - len(texte) % 4) % 4)
    binaire = bytes(e.binaire)
    total = 12 + 8 + len(texte) + 8 + len(binaire)
    ecrire_fichier(chemin, b"".join((struct.pack("<4sII", b"glTF", 2, total), struct.pack("<II", len(texte), 0x4E4F534A), texte,
                                struct.pack("<II", len(binaire), 0x004E4942), binaire)))
    return total


def ecrire_fichier(chemin: str | Path, octets: bytes) -> None:
    """Écrit `chemin` par un fichier temporaire du même dossier puis os.replace : un lien dur vers ce fichier (autre
    copie de travail) garde l'ancien contenu au lieu d'être réécrit."""
    temporaire = Path(f"{chemin}.tmp")
    temporaire.write_bytes(octets)
    os.replace(temporaire, chemin)


def noeuds_glb(chemin: str | Path) -> list[dict]:
    """Nœuds d'un .glb (relecture : nom, translation, maillage, extras)."""
    doc, _ = _lire_conteneur(Path(chemin))
    return doc.get("nodes", [])
