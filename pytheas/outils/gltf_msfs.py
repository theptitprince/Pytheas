# ETDEL © 2026 — décor des zones : lecture des modèles glTF de Microsoft Flight Simulator (sources et compilés), textures DDS et KTX2
"""Modèles glTF des scènes MSFS (dossier `modelLib` des sources, ou glb compilés extraits d'un BGL par `bgl_msfs`).

Ce qui diffère d'un glTF 2.0 ordinaire (lu par `modele3d_gltf`) et que ce lecteur prend en charge :
- glTF compilés par le SDK de MSFS : primitives décrites par `extras.ASOBO_primitive` (ou `extensions`) :
  `BaseVertexIndex`, `StartIndex`, `PrimitiveCount` (triangles) sur un tampon de sommets et d'indices commun au
  maillage ; coordonnées de texture en demi-flottants (componentType 5131, hors norme glTF, ou 5122 sans « normalized » dans les
  BGL compilés : relevé le 05/11/2026 sur la scène de Calais, de 0 à 1 lus ainsi, sans sens lus en entiers) ; triangles en sens
  horaire (repris à l'envers, comme l'importeur msfs2blend de bestdani, GPL, lu le 03/11/2026 :
  github.com/bestdani/msfs2blend, io_msfs_gltf.py) ; le sens est de toute façon contrôlé ensuite par le décor
  (faces tournées vers le haut) ;
- textures : `MSFT_texture_dds` (source DDS), `KHR_texture_basisu` (source KTX2), fichiers `*.PNG.DDS` ou `*.KTX2`
  cherchés dans tout le paquet (dossiers `texture/`) par leur nom, sans tenir compte de la casse ;
  `KHR_texture_transform` (décalage et échelle) appliqué aux coordonnées de texture ;
- matériaux ASOBO : invisibles, ombre seule, occulteurs (`ASOBO_material_invisible`, `ASOBO_material_shadow_only`,
  `ASOBO_material_environment_occluder`, `ASOBO_material_code` « Invisible »…) écartés ; les autres extensions
  ASOBO (cartes de normales, détails, étiquettes, lumières…) sont ignorées (couleur de base seule) ;
- maillages compressés (KHR_draco_mesh_compression, EXT_meshopt_compression) : non lus, signalés.
Normales du fichier ignorées (formats compactés des glTF compilés) : le décor les recalcule.
Repère du fichier : glTF (Y vers le haut, mètres) ; pour une scène MSFS posée au cap 0, +Z vers le Nord et +X vers
l'Ouest (avant et gauche de la norme glTF 2.0 ; contrôlé le 05/11/2026 sur la scène de Calais, et par le MNS dans
`decor_msfs`).

Textures : `ouvrir_image` lit PNG, JPEG, DDS (BC1 à BC7, RGBA ; décodeur de Pillow) et KTX2 non supercompressé ou
supercompressé en Zstandard (module `compression.zstd`, Python ≥ 3.14) contenant BC1 à BC5, BC7 ou RGBA8
(Khronos, KTX File Format Specification 2.0) ; Basis Universal (BasisLZ, UASTC) : non pris en charge.
"""

from __future__ import annotations

import io
import json
import re
import struct
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import numpy as np

from pytheas.outils.modele3d_gltf import _matrice_noeud, _triangles

_TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32,
          5131: np.float16}
_NORMALISE = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}
_COMPOSANTES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
EXTENSIONS_INVISIBLES = ("ASOBO_material_invisible", "ASOBO_material_shadow_only",
                         "ASOBO_material_environment_occluder")
CODES_INVISIBLES = ("invisible", "shadow", "occluder", "collision")
EXTENSIONS_COMPRESSION = ("KHR_draco_mesh_compression", "EXT_meshopt_compression", "KHR_meshopt_compression")
MOTS_EAU = re.compile(r"(^|[^a-z])(water|sea|ocean|wasser|eau|mer|lake|lac|river|riviere)([^a-z]|$)", re.I)
EXTENSIONS_TEXTURES = (".dds", ".ktx2", ".png", ".jpg", ".jpeg")


class ErreurGltfMsfs(ValueError):
    pass


# --- Textures ---------------------------------------------------------------------------------------------------------

class IndexTextures:
    """Fichiers de texture d'un paquet, par nom en minuscules (dernier rencontré en cas de doublon, signalé)."""

    def __init__(self, racines: list[Path]):
        self.fichiers: dict[str, Path] = {}
        self.doublons = 0
        for racine in racines:
            for f in sorted(racine.rglob("*")):
                if f.is_file() and f.suffix.lower() in EXTENSIONS_TEXTURES:
                    cle = f.name.lower()
                    if cle in self.fichiers and self.fichiers[cle] != f:
                        self.doublons += 1
                    self.fichiers.setdefault(cle, f)

    def chercher(self, uri: str, dossier: Path | None = None) -> Path | None:
        nom = unquote(uri).replace("\\", "/")
        if dossier is not None and not nom.startswith("data:"):
            direct = dossier / nom
            if direct.is_file():
                return direct
        base = nom.rsplit("/", 1)[-1].lower()
        candidats = [base, base + ".dds", base + ".ktx2"]
        for suffixe in (".dds", ".ktx2"):
            if base.endswith(suffixe):
                candidats.append(base[: -len(suffixe)])
        for c in candidats:
            if c in self.fichiers:
                return self.fichiers[c]
        return None


@dataclass
class SourceTexture:
    """Texture d'origine (fichier, ou octets intégrés au glb) ; décodée à l'écriture des tuiles."""
    cle: str
    chemin: Path | None = None
    octets: bytes | None = None

    def lire(self) -> bytes:
        return self.octets if self.octets is not None else self.chemin.read_bytes()


_KTX2 = b"\xabKTX 20\xbb\r\n\x1a\n"
# vkFormat (Vulkan) → format DXGI d'un DDS DX10 (Pillow le décode) ; RGBA8 lu directement.
_VK_DXGI = {131: 71, 132: 71, 133: 71, 134: 71, 135: 74, 136: 74, 137: 77, 138: 77, 139: 80, 141: 83, 145: 98,
            146: 98}
_VK_RGBA8 = (37, 43)


def dds_dx10(largeur: int, hauteur: int, dxgi: int, donnees: bytes) -> bytes:
    """Fichier DDS d'un seul niveau, en-tête DX10 (Microsoft, « DDS file layout », DDS_HEADER_DXT10)."""
    drapeaux = 0x1 | 0x2 | 0x4 | 0x1000 | 0x80000
    format_pixels = struct.pack("<II4s5I", 32, 0x4, b"DX10", 0, 0, 0, 0, 0)
    entete = struct.pack("<7I", 124, drapeaux, hauteur, largeur, len(donnees), 0, 1) + b"\x00" * 44
    entete += format_pixels + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    return b"DDS " + entete + struct.pack("<5I", dxgi, 3, 0, 1, 0) + donnees


def ktx2_vers_image(octets: bytes):
    """Image Pillow du niveau 0 d'un KTX2."""
    from PIL import Image
    if octets[:12] != _KTX2:
        raise ErreurGltfMsfs("signature KTX2 absente")
    vk, _, largeur, hauteur, _, _, _, niveaux, superc = struct.unpack_from("<9I", octets, 12)
    position, longueur, _ = struct.unpack_from("<3Q", octets, 80)
    donnees = octets[position:position + longueur]
    if superc == 2:
        try:
            from compression import zstd
        except ImportError as e:                       # Python < 3.14
            raise ErreurGltfMsfs("KTX2 en Zstandard : Python 3.14 ou plus requis") from e
        donnees = zstd.decompress(donnees)
    elif superc == 3:
        import zlib
        donnees = zlib.decompress(donnees)
    elif superc != 0:
        raise ErreurGltfMsfs(f"KTX2 supercompressé (schéma {superc}, Basis Universal) : non pris en charge")
    if vk in _VK_RGBA8:
        return Image.frombytes("RGBA", (largeur, hauteur), donnees[: largeur * hauteur * 4])
    if vk not in _VK_DXGI:
        raise ErreurGltfMsfs(f"KTX2 de format Vulkan {vk} : non pris en charge")
    return Image.open(io.BytesIO(dds_dx10(largeur, hauteur, _VK_DXGI[vk], donnees)))


def ouvrir_image(octets: bytes):
    """Image Pillow (RGB ou RGBA) d'une texture PNG, JPEG, DDS ou KTX2."""
    from PIL import Image
    im = ktx2_vers_image(octets) if octets[:12] == _KTX2 else Image.open(io.BytesIO(octets))
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    return im


# --- Modèle ---------------------------------------------------------------------------------------------------------

@dataclass
class MateriauMsfs:
    nom: str
    couleur: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)      # linéaire
    texture: str | None = None                                            # clé de SourceTexture
    alpha: str = "OPAQUE"
    seuil_alpha: float = 0.5
    double_face: bool = False
    ecarte: str | None = None                                             # raison (invisible…)
    eau: bool = False


@dataclass
class MaillageMsfs:
    positions: np.ndarray            # (n, 3) repère du fichier, transformations des nœuds appliquées
    triangles: np.ndarray            # (m, 3)
    uv: np.ndarray | None
    materiau: int


@dataclass
class ModeleMsfs:
    maillages: list[MaillageMsfs] = field(default_factory=list)
    materiaux: list[MateriauMsfs] = field(default_factory=list)
    compile: bool = False
    extensions: set[str] = field(default_factory=set)
    remarques: list[str] = field(default_factory=list)

    def triangles(self) -> int:
        return int(sum(len(m.triangles) for m in self.maillages))

    def boite(self) -> tuple[np.ndarray, np.ndarray]:
        pts = [m.positions for m in self.maillages if len(m.positions)]
        if not pts:
            return np.zeros(3), np.zeros(3)
        p = np.concatenate(pts)
        return p.min(axis=0), p.max(axis=0)


def _conteneur(octets: bytes, dossier: Path | None) -> tuple[dict, list[bytes]]:
    binaire = None
    if octets[:4] == b"glTF":
        _, longueur = struct.unpack_from("<II", octets, 4)
        pos, doc = 12, None
        while pos + 8 <= min(longueur, len(octets)):
            taille, genre = struct.unpack_from("<II", octets, pos)
            morceau = octets[pos + 8:pos + 8 + taille]
            if genre == 0x4E4F534A:
                # Le compilateur de MSFS complète ce morceau par des octets nuls (espaces dans la norme glTF).
                doc = json.loads(morceau.rstrip(b"\x00 ").decode("utf-8"))
            elif genre == 0x004E4942 and binaire is None:
                binaire = morceau
            pos += 8 + taille
        if doc is None:
            raise ErreurGltfMsfs("glb sans morceau JSON")
    else:
        doc = json.loads(octets.decode("utf-8-sig"))
    tampons = []
    for i, t in enumerate(doc.get("buffers", [])):
        uri = t.get("uri")
        if uri is None:
            if binaire is None:
                raise ErreurGltfMsfs(f"tampon {i} sans données")
            tampons.append(binaire)
        elif uri.startswith("data:"):
            import base64
            tampons.append(base64.b64decode(uri.split(",", 1)[1]))
        else:
            if dossier is None or not (dossier / unquote(uri)).is_file():
                raise ErreurGltfMsfs(f"tampon {uri} introuvable")
            tampons.append((dossier / unquote(uri)).read_bytes())
    return doc, tampons


class _Accesseurs:
    def __init__(self, doc: dict, tampons: list[bytes]):
        self.doc, self.tampons = doc, tampons
        self.cache: dict[int, np.ndarray] = {}

    def lire_uv(self, indice: int) -> np.ndarray:
        """Coordonnées de texture : un 5122 non normalisé des BGL compilés est un demi-flottant."""
        a = self.doc["accessors"][indice]
        if a["componentType"] == 5122 and not a.get("normalized"):
            a = dict(a, componentType=5131)
            ancien = self.doc["accessors"][indice]
            self.doc["accessors"][indice] = a
            try:
                return self.lire(indice)
            finally:
                self.doc["accessors"][indice] = ancien
        return self.lire(indice)

    def lire(self, indice: int) -> np.ndarray:
        if indice in self.cache:
            return self.cache[indice]
        a = self.doc["accessors"][indice]
        genre, n, k = a["componentType"], a["count"], _COMPOSANTES[a["type"]]
        if genre not in _TYPES:
            raise ErreurGltfMsfs(f"type de composante {genre} inconnu")
        dt = np.dtype(_TYPES[genre]).newbyteorder("<")
        flottant = genre in (5126, 5131) or a.get("normalized")
        if "bufferView" not in a or n == 0:
            valeurs = np.zeros((n, k), dtype=np.float64 if flottant else np.int64)
        else:
            v = self.doc["bufferViews"][a["bufferView"]]
            tampon = self.tampons[v.get("buffer", 0)]
            debut = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            taille = dt.itemsize * k
            pas = v.get("byteStride") or taille
            fin = debut + (n - 1) * pas + taille
            if fin > len(tampon):
                raise ErreurGltfMsfs(f"accesseur {indice} hors du tampon")
            brut = np.frombuffer(tampon, dtype=np.uint8, count=fin - debut, offset=debut)
            if pas != taille:
                brut = np.lib.stride_tricks.as_strided(brut, shape=(n, taille), strides=(pas, 1))
            valeurs = np.ascontiguousarray(brut).view(dt).reshape(n, k)
            valeurs = valeurs.astype(np.float64 if flottant else np.int64)
        if a.get("normalized") and genre in _NORMALISE:
            valeurs = np.maximum(valeurs / _NORMALISE[genre], -1.0)
        self.cache[indice] = valeurs
        return valeurs


def _ecarte(m: dict) -> str | None:
    ext = m.get("extensions", {}) or {}
    for nom in EXTENSIONS_INVISIBLES:
        if nom in ext:
            return nom
    for nom, valeur in ext.items():
        if nom.startswith("ASOBO_material_code") and isinstance(valeur, dict):
            code = str(valeur.get("code", "")).lower()
            if any(c in code for c in CODES_INVISIBLES):
                return f"{nom} {valeur.get('code')}"
    extras = m.get("extras", {}) or {}
    for nom in EXTENSIONS_INVISIBLES:
        if nom in extras:
            return nom
    return None


def lire_modele(octets: bytes, ident: str, textures: IndexTextures, sources: dict[str, SourceTexture],
                dossier: Path | None = None) -> ModeleMsfs:
    """Modèle d'un glb ou d'un .gltf (octets ; `dossier` : dossier du .gltf pour ses tampons et images).
    `sources` reçoit les textures employées (clé → SourceTexture), partagées entre modèles."""
    doc, tampons = _conteneur(octets, dossier)
    if not str(doc.get("asset", {}).get("version", "2")).startswith("2"):
        raise ErreurGltfMsfs(f"glTF {doc.get('asset', {}).get('version')} (seul glTF 2.0 est lu)")
    modele = ModeleMsfs(extensions=set(doc.get("extensionsUsed", [])))
    acc = _Accesseurs(doc, tampons)

    def image(i: int) -> str | None:
        images = doc.get("images", [])
        if i is None or not (0 <= i < len(images)):
            return None
        im = images[i]
        if "bufferView" in im:
            v = doc["bufferViews"][im["bufferView"]]
            debut = v.get("byteOffset", 0)
            cle = f"{ident}#image{i}"
            sources.setdefault(cle, SourceTexture(cle, octets=bytes(tampons[v.get("buffer", 0)][debut:debut
                                                                                              + v["byteLength"]])))
            return cle
        uri = im.get("uri", "")
        if uri.startswith("data:"):
            import base64
            cle = f"{ident}#image{i}"
            sources.setdefault(cle, SourceTexture(cle, octets=base64.b64decode(uri.split(",", 1)[1])))
            return cle
        chemin = textures.chercher(uri, dossier)
        if chemin is None:
            return None
        cle = str(chemin).lower()
        sources.setdefault(cle, SourceTexture(cle, chemin=chemin))
        return cle

    def texture(info: dict | None) -> tuple[str | None, str | None, dict | None]:
        if not info:
            return None, None, None
        textures_doc = doc.get("textures", [])
        if not (0 <= info.get("index", -1) < len(textures_doc)):
            return None, None, None
        t = textures_doc[info["index"]]
        candidats = [t.get("source")] + [e.get("source") for e in (t.get("extensions") or {}).values()
                                          if isinstance(e, dict)]
        noms = [doc["images"][c].get("uri", "") for c in candidats if c is not None
                and 0 <= c < len(doc.get("images", []))]
        for c in candidats:
            cle = image(c)
            if cle is not None:
                return cle, None, (info.get("extensions") or {}).get("KHR_texture_transform")
        return None, (noms[0] if noms else f"texture {info['index']}"), None

    transformations: list[dict | None] = []
    manquantes = set()
    for i, m in enumerate(doc.get("materials", [])):
        pbr = m.get("pbrMetallicRoughness", {})
        couleur = tuple(float(c) for c in pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0]))
        tex, manque, transfo = texture(pbr.get("baseColorTexture"))
        sg = (m.get("extensions") or {}).get("KHR_materials_pbrSpecularGlossiness")
        if sg:
            couleur = tuple(float(c) for c in sg.get("diffuseFactor", couleur))
            if tex is None:
                tex, manque, transfo = texture(sg.get("diffuseTexture"))
        if manque:
            manquantes.add(manque)
        nom = m.get("name", f"materiau_{i}")
        eau = bool(MOTS_EAU.search(nom)) or any("water" in e.lower() for e in (m.get("extensions") or {}))
        if not eau and tex is not None and MOTS_EAU.search(Path(tex).name.split(".")[0]):
            eau = True
        modele.materiaux.append(MateriauMsfs(
            nom=nom, couleur=couleur, texture=tex, alpha=m.get("alphaMode", "OPAQUE"),
            seuil_alpha=float(m.get("alphaCutoff", 0.5)), double_face=bool(m.get("doubleSided", False)),
            ecarte=_ecarte(m), eau=eau))
        transformations.append(transfo)
    if manquantes:
        modele.remarques.append(f"{len(manquantes)} texture(s) introuvable(s) (ex. {sorted(manquantes)[0]}) : "
                                "couleur de base seule")

    noeuds = doc.get("nodes", [])
    scenes = doc.get("scenes", [])
    if scenes:
        racines = scenes[doc.get("scene", 0)].get("nodes", [])
    else:
        enfants = {e for n in noeuds for e in n.get("children", [])}
        racines = [i for i in range(len(noeuds)) if i not in enfants]
    compressees = 0
    erreurs = 0

    def primitive(prim: dict, monde: np.ndarray) -> None:
        nonlocal compressees, erreurs
        if any(e in (prim.get("extensions") or {}) for e in EXTENSIONS_COMPRESSION):
            compressees += 1
            return
        attributs = prim.get("attributes", {})
        if "POSITION" not in attributs:
            return
        try:
            positions = acc.lire(attributs["POSITION"])[:, :3]
            asobo = (prim.get("extras") or {}).get("ASOBO_primitive") or \
                (prim.get("extensions") or {}).get("ASOBO_primitive")
            if "indices" in prim:
                indices = acc.lire(prim["indices"]).reshape(-1)
            else:
                indices = np.arange(len(positions), dtype=np.int64)
            if asobo:
                modele.compile = True
                debut = int(asobo.get("StartIndex", 0))
                nombre = asobo.get("PrimitiveCount")
                fin = len(indices) if nombre is None else debut + 3 * int(nombre)
                tri = indices[debut:fin]
                tri = tri[: len(tri) // 3 * 3].reshape(-1, 3) + int(asobo.get("BaseVertexIndex", 0))
                tri = tri[:, ::-1]
            else:
                tri = _triangles(prim.get("mode", 4), indices)
            if tri is None or len(tri) == 0:
                return
            if tri.min() < 0 or tri.max() >= len(positions):
                erreurs += 1
                return
            uv = None
            if "TEXCOORD_0" in attributs:
                try:
                    uv = acc.lire_uv(attributs["TEXCOORD_0"])[:, :2]
                    if len(uv) != len(positions):
                        uv = None
                except (ErreurGltfMsfs, KeyError, ValueError):
                    uv = None
        except (ErreurGltfMsfs, KeyError, ValueError, IndexError):
            erreurs += 1
            return
        utiles, inverse = np.unique(tri, return_inverse=True)
        tri = inverse.reshape(-1, 3).astype(np.int64)
        p = positions[utiles] @ monde[:3, :3].T + monde[:3, 3]
        if np.linalg.det(monde[:3, :3]) < 0.0:
            tri = tri[:, ::-1].copy()
        materiau = prim.get("material")
        if materiau is None or not (0 <= materiau < len(modele.materiaux)):
            modele.materiaux.append(MateriauMsfs("__defaut__", (0.8, 0.8, 0.8, 1.0)))
            transformations.append(None)
            materiau = len(modele.materiaux) - 1
        uv_m = uv[utiles] if uv is not None else None
        t = transformations[materiau]
        if uv_m is not None and t:
            uv_m = uv_m * np.asarray(t.get("scale", [1.0, 1.0])) + np.asarray(t.get("offset", [0.0, 0.0]))
        modele.maillages.append(MaillageMsfs(p, tri, uv_m, int(materiau)))

    def parcourir(i: int, parent: np.ndarray, profondeur: int) -> None:
        if profondeur > 64 or not (0 <= i < len(noeuds)):
            return
        n = noeuds[i]
        monde = parent @ _matrice_noeud(n)
        if "mesh" in n and 0 <= n["mesh"] < len(doc.get("meshes", [])):
            for prim in doc["meshes"][n["mesh"]].get("primitives", []):
                primitive(prim, monde)
        for e in n.get("children", []):
            parcourir(e, monde, profondeur + 1)

    for r in racines:
        parcourir(r, np.eye(4), 0)
    if compressees:
        modele.remarques.append(f"{compressees} primitive(s) compressée(s) (Draco ou meshopt) : non lues")
    if erreurs:
        modele.remarques.append(f"{erreurs} primitive(s) illisible(s) : ignorées")
    return modele
