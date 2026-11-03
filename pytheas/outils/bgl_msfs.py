# ETDEL © 2026 — décor des zones : lecture des fichiers BGL de Microsoft Flight Simulator (objets placés, bibliothèque de modèles)
"""Lecture des BGL de Microsoft Flight Simulator (2020 et 2024) utiles au décor : objets de bibliothèque placés
(section SceneryObject) et modèles glTF compilés dans une bibliothèque de modèles (section ModelData).

Format (wiki FSDeveloper, « BGL File Format », format commun à FSX, Prepar3D et MSFS ; vérifié sur les BGL que
fabriquent les essais, pas encore sur un BGL compilé par le SDK de MSFS) :
- en-tête de 0x38 octets : magique 01 02 92 19, taille de l'en-tête 0x38, date FILETIME, second magique
  03 18 05 08 (03 18 15 08 rencontré), nombre de sections, 8 QMID englobants ;
- pointeurs de section de 20 octets à partir de 0x38 : type, valeur v (taille d'une sous-section
  = ((v & 0x10000) | 0x40000) >> 0x0E : 16 ou 20 octets), nombre de sous-sections, position de la première,
  taille totale ;
- sous-section de 16 octets : QMID, nombre d'enregistrements, position des données, taille (20 octets : un second
  QMID s'intercale avant le nombre) ;
- section 0x25 (SceneryObject) : enregistrements (WORD id, WORD taille, …) ; objet de bibliothèque id 0x000B :
  longitude DWORD (lon = v·360/(3·2^28) − 180), latitude DWORD (lat = 90 − v·180/(2·2^28)), altitude DWORD signé
  en millimètres (convention « × 1000 » des autres altitudes du format ; ESTIME pour cet enregistrement, que le wiki
  ne précise pas : vérifiée par le recalage sur le MNS quand il est fourni), drapeaux WORD (bit 0 : altitude
  au-dessus du sol), tangage, roulis et cap WORD (angle = v·360/65536), complexité, WORD inconnu, GUID d'instance
  (0x1C), GUID du modèle (0x2C), échelle FLOAT (0x3C) ; MSFS allonge l'enregistrement (taille lue, champs
  supplémentaires ignorés) ;
- section 0x2B (ModelData) : enregistrements de 24 octets (GUID du modèle, position des données depuis le début
  des données de la sous-section, longueur). Dans MSFS, les données d'un modèle contiennent sa description XML
  (`<ModelInfo guid=… ><LODS><LOD ModelFile=… minSize=…/>`) et un fichier glb par niveau de détail (morceaux
  « glTF », version 2, longueur dans l'en-tête) : ils sont retrouvés par leur signature, quel que soit le nom des
  morceaux qui les entourent (non documenté). Si l'index ne se lit pas, le fichier entier est parcouru : chaque glb
  est rattaché à la dernière description XML qui le précède.
Les GUID sont rangés comme la structure GUID de Windows (Data1 à Data3 petit-boutistes) : `uuid.UUID(bytes_le=…)`.
"""

from __future__ import annotations

import mmap
import re
import struct
import uuid
from dataclasses import dataclass, field
from pathlib import Path

MAGIQUE_1 = b"\x01\x02\x92\x19"
MAGIQUES_2 = (b"\x03\x18\x05\x08", b"\x03\x18\x15\x08")
TAILLE_ENTETE = 0x38
SECTION_OBJETS = 0x25
SECTION_MODELES = 0x2B
ID_OBJET_BIBLIOTHEQUE = 0x000B
TAILLE_OBJET_BIBLIOTHEQUE = 0x40          # FSX ; MSFS : plus long
DRAPEAU_AGL = 0x0001
_ECHELLE_LON = 360.0 / (3 * 0x10000000)
_ECHELLE_LAT = 180.0 / (2 * 0x10000000)
_ECHELLE_ANGLE = 360.0 / 0x10000
SIGNATURE_GLB = b"glTF\x02\x00\x00\x00"
_JSON = 0x4E4F534A
_XML_MODELE = re.compile(rb"<ModelInfo\b[^>]*?guid\s*=\s*\"\{?([0-9A-Fa-f-]{36})\}?\"", re.S)
_LOD = re.compile(rb"<LOD\b([^>]*)/?>", re.S)
_ATTRIBUT = re.compile(rb"(\w+)\s*=\s*\"([^\"]*)\"")


class ErreurBgl(ValueError):
    pass


def normaliser_guid(texte: str) -> str:
    """GUID en minuscules, sans accolades (« {A0B1…} » → « a0b1… »)."""
    return texte.strip().strip("{}").lower()


def guid_octets(octets: bytes) -> str:
    return str(uuid.UUID(bytes_le=bytes(octets)))


@dataclass
class Section:
    genre: int
    sous_sections: list[tuple[int, int, int]]      # (nombre d'enregistrements, position, taille)


@dataclass
class ObjetPlace:
    """Objet de bibliothèque placé (BGL compilé ou objects.xml des sources)."""
    guid: str | None                 # GUID du modèle, normalisé (None : nom seul)
    nom: str | None                  # nom du modèle quand la référence n'est pas un GUID
    lat: float
    lon: float
    alt: float                       # m
    agl: bool                        # altitude au-dessus du sol (sinon au-dessus du niveau moyen de la mer)
    cap: float = 0.0                 # degrés vrais
    tangage: float = 0.0
    roulis: float = 0.0
    echelle: float = 1.0
    source: str = ""
    autres_guid: list[str] = field(default_factory=list)   # GUID candidats ailleurs dans l'enregistrement


@dataclass
class LodBgl:
    position: int                    # position du glb dans le fichier
    longueur: int


@dataclass
class ModeleBgl:
    guid: str
    nom: str | None
    lods: list[LodBgl]
    fichier: Path
    min_sizes: list[float] = field(default_factory=list)


@dataclass
class ContenuBgl:
    objets: list[ObjetPlace] = field(default_factory=list)
    modeles: list[ModeleBgl] = field(default_factory=list)
    sections: dict[int, int] = field(default_factory=dict)     # genre → nombre d'enregistrements
    remarques: list[str] = field(default_factory=list)


def lire_entete(m) -> list[Section]:
    if len(m) < TAILLE_ENTETE or bytes(m[0:4]) != MAGIQUE_1:
        raise ErreurBgl("signature d'en-tête BGL absente")
    taille_entete, = struct.unpack_from("<I", m, 4)
    if taille_entete != TAILLE_ENTETE:
        raise ErreurBgl(f"taille d'en-tête inattendue : {taille_entete:#x}")
    nombre, = struct.unpack_from("<I", m, 0x14)
    sections = []
    for k in range(nombre):
        pos = TAILLE_ENTETE + 20 * k
        if pos + 20 > len(m):
            raise ErreurBgl("pointeurs de section tronqués")
        genre, valeur, nb_sous, debut, total = struct.unpack_from("<5I", m, pos)
        taille_sous = ((valeur & 0x10000) | 0x40000) >> 0x0E
        sous = []
        for s in range(nb_sous):
            p = debut + s * taille_sous
            if p + taille_sous > len(m):
                break
            if taille_sous == 16:
                _, n, position, taille = struct.unpack_from("<4I", m, p)
            else:
                _, _, n, position, taille = struct.unpack_from("<5I", m, p)
            if position + taille <= len(m):
                sous.append((n, position, taille))
        sections.append(Section(genre, sous))
    return sections


def _objets(m, section: Section, chemin: Path, contenu: ContenuBgl) -> None:
    for _, position, taille in section.sous_sections:
        p, fin = position, position + taille
        while p + 4 <= fin:
            ident, longueur = struct.unpack_from("<HH", m, p)
            if longueur < 4 or p + longueur > fin:
                contenu.remarques.append(f"{chemin.name} : enregistrement d'objet illisible à {p:#x}")
                break
            if ident == ID_OBJET_BIBLIOTHEQUE and longueur >= TAILLE_OBJET_BIBLIOTHEQUE:
                lon_b, lat_b, alt_b = struct.unpack_from("<IIi", m, p + 4)
                drapeaux, tangage, roulis, cap = struct.unpack_from("<4H", m, p + 0x10)
                guid = guid_octets(m[p + 0x2C:p + 0x3C])
                echelle, = struct.unpack_from("<f", m, p + 0x3C)
                autres = [guid_octets(m[q:q + 16]) for q in range(p + 0x1C, p + longueur - 15, 4) if q != p + 0x2C]
                contenu.objets.append(ObjetPlace(
                    guid=guid, nom=None, lat=90.0 - lat_b * _ECHELLE_LAT, lon=lon_b * _ECHELLE_LON - 180.0,
                    alt=alt_b / 1000.0, agl=bool(drapeaux & DRAPEAU_AGL), cap=cap * _ECHELLE_ANGLE,
                    tangage=tangage * _ECHELLE_ANGLE, roulis=roulis * _ECHELLE_ANGLE,
                    echelle=float(echelle) if echelle > 0.0 and echelle == echelle else 1.0,
                    source=f"bgl:{chemin.name}", autres_guid=autres))
            p += longueur


def glb_dans(m, debut: int, fin: int) -> list[LodBgl]:
    """glb (glTF 2.0 binaire) contenus dans m[debut:fin], reconnus à leur signature et à leur morceau JSON."""
    trouves = []
    p = debut
    while True:
        p = m.find(SIGNATURE_GLB, p, fin)
        if p < 0:
            break
        if p + 20 <= fin:
            longueur, = struct.unpack_from("<I", m, p + 8)
            _, genre = struct.unpack_from("<II", m, p + 12)
            if genre == _JSON and 20 <= longueur <= fin - p:
                trouves.append(LodBgl(p, longueur))
                p += longueur
                continue
        p += 4
    return trouves


def _description(m, debut: int, fin: int) -> tuple[str | None, str | None, list[float], int]:
    """GUID, nom, minSize des LOD et position de la description XML `<ModelInfo>` dans m[debut:fin]."""
    t = _XML_MODELE.search(m, debut, fin)          # re lit les bytes comme les projections mémoire
    if t is None:
        return None, None, [], -1
    fin_xml = m.find(b"</ModelInfo>", t.start(), fin)
    texte = bytes(m[t.start():fin_xml if fin_xml > 0 else min(fin, t.end() + 4096)])
    nom, tailles = None, []
    for lod in _LOD.finditer(texte):
        attributs = {k.decode().lower(): v.decode("utf-8", "replace") for k, v in _ATTRIBUT.findall(lod.group(1))}
        if nom is None and attributs.get("modelfile"):
            nom = re.sub(r"(_LOD\d+)?\.(gltf|glb)$", "", attributs["modelfile"], flags=re.I)
        try:
            tailles.append(float(attributs.get("minsize", "nan")))
        except ValueError:
            tailles.append(float("nan"))
    return normaliser_guid(t.group(1).decode()), nom, tailles, t.start()


def _modeles_index(m, section: Section, chemin: Path, contenu: ContenuBgl) -> int:
    lus = 0
    for n, position, taille in section.sous_sections:
        for k in range(n):
            q = position + 24 * k
            if q + 24 > len(m):
                break
            guid = guid_octets(m[q:q + 16])
            decalage, longueur = struct.unpack_from("<II", m, q + 16)
            debut = position + decalage
            if longueur == 0 or debut + longueur > len(m):
                continue
            lods = glb_dans(m, debut, debut + longueur)
            g_xml, nom, tailles, _ = _description(m, debut, debut + longueur)
            if g_xml and g_xml != guid:
                contenu.remarques.append(f"{chemin.name} : GUID de l'index {guid} ≠ GUID de la description {g_xml} "
                                         "(celui de l'index est gardé)")
            if lods:
                contenu.modeles.append(ModeleBgl(guid, nom, lods, chemin, tailles))
                lus += 1
    return lus


def _modeles_parcours(m, chemin: Path, contenu: ContenuBgl) -> int:
    """Repli : glb rattachés à la description XML qui les précède."""
    descriptions = []
    p = 0
    while True:
        p = m.find(b"<ModelInfo", p)
        if p < 0:
            break
        g, nom, tailles, debut = _description(m, p, min(len(m), p + 65536))
        if g:
            descriptions.append((debut, g, nom, tailles))
        p += 10
    glbs = glb_dans(m, 0, len(m))
    if not descriptions:
        if glbs:
            contenu.remarques.append(f"{chemin.name} : {len(glbs)} glb sans description de modèle (GUID inconnu)")
        return 0
    lus = 0
    for k, (debut, g, nom, tailles) in enumerate(descriptions):
        fin = descriptions[k + 1][0] if k + 1 < len(descriptions) else len(m)
        lods = [l for l in glbs if debut <= l.position < fin]
        if lods:
            contenu.modeles.append(ModeleBgl(g, nom, lods, chemin, tailles))
            lus += 1
    return lus


def lire_bgl(chemin: str | Path) -> ContenuBgl:
    """Objets de bibliothèque placés et modèles glTF d'un BGL (fichier ouvert en projection mémoire)."""
    chemin = Path(chemin)
    contenu = ContenuBgl()
    with open(chemin, "rb") as f:
        if chemin.stat().st_size < TAILLE_ENTETE:
            raise ErreurBgl(f"{chemin.name} : fichier trop court")
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            sections = lire_entete(m)
            if bytes(m[0x10:0x14]) not in MAGIQUES_2:
                contenu.remarques.append(f"{chemin.name} : second magique inattendu {bytes(m[0x10:0x14]).hex()}")
            for s in sections:
                contenu.sections[s.genre] = contenu.sections.get(s.genre, 0) + sum(n for n, _, _ in s.sous_sections)
            for s in sections:
                if s.genre == SECTION_OBJETS:
                    _objets(m, s, chemin, contenu)
            lus = sum(_modeles_index(m, s, chemin, contenu) for s in sections if s.genre == SECTION_MODELES)
            if lus == 0 and m.find(SIGNATURE_GLB) >= 0:
                lus = _modeles_parcours(m, chemin, contenu)
                if lus:
                    contenu.remarques.append(f"{chemin.name} : index des modèles illisible, {lus} modèle(s) "
                                             "retrouvé(s) par parcours du fichier")
    return contenu


def lire_glb_bgl(lod: LodBgl, fichier: Path) -> bytes:
    with open(fichier, "rb") as f:
        f.seek(lod.position)
        return f.read(lod.longueur)
