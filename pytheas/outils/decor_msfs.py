# ETDEL © 2026 — décor des zones : scènes Microsoft Flight Simulator déposées par ETDEL, converties en tuiles du décor 3D
"""Scènes Microsoft Flight Simulator (MSFS 2020 et 2024) déposées par ETDEL dans `modeles_tiers/decor_msfs/<nom>/`
(règle 10 : décor des zones, toute licence admise pour cet usage privé, jamais versionné ni publié ; l'outil ne
télécharge rien et ne se connecte nulle part) : inventaire, décompression, lecture, pose dans le plan de calcul de la
zone, découpage en tuiles du décor 3D (spécification J11c, § 2 et § 3).

    python -m pytheas.outils.decor_msfs --zone pas_de_calais [--scene NOM] [--rapport] [--inventaire]

Appelé par l'atelier (`decor3d_zone`) : `construire_scenes_msfs(dossier_scenes, plan, emprise, taille_tuile, n_min,
e_min, zh_ign69, sortie, journal, mns=None)`.

Chaîne :
1. **Dépôt** : chaque sous-dossier de `decor_msfs/` est une scène (archives .zip, .rar, .7z et/ou dossiers déjà
   décompressés ; une archive posée directement dans `decor_msfs/` devient une scène de son nom). Les archives sont
   décompressées par 7-Zip (`C:\\Program Files\\7-Zip\\7z.exe`, installé par ETDEL) dans `<nom>/_extrait/<archive>/`,
   une seule fois (témoin `.extrait` : taille et date de l'archive), archives imbriquées comprises (un niveau) ; sans
   7-Zip, les .zip sont lus par la bibliothèque standard, les .rar et .7z sont signalés.
2. **Paquets** (SDK de MSFS, docs.flightsimulator.com : « Using the SDK », « Asset types », « Scenery XML
   properties ») : tout dossier qui contient `manifest.json` (titre, `creator`, `package_version` : source de la
   scène) et `layout.json` (liste des fichiers, contrôlée) ; projets de sources : `PackageDefinitions/*.xml`
   (`AssetPackage`, `ItemSettings` : titre, créateur, version) et `PackageSources/`. Fichier facultatif
   `<nom>/source.toml` d'ETDEL (titre, auteur, lien, version, licence) : prime sur le manifeste.
3. **Modèles** : descriptions `<ModelInfo guid=…><LODS><LOD ModelFile=… minSize=…/>` des dossiers `modelLib` avec
   leurs `.gltf` + `.bin` (sources), ou glb compilés dans les BGL de bibliothèque (`bgl_msfs`, section ModelData) ;
   textures `.PNG.DDS`, `.DDS`, `.KTX2`, `.PNG`, `.JPG` cherchées dans tout le paquet (`gltf_msfs`).
4. **Placement** : `<SceneryObject lat= lon= alt= altitudeIsAgl= heading= pitch= bank=><LibraryObject name=
   scale=/>` des fichiers XML de scène (sources), sinon section SceneryObject des BGL compilés (`bgl_msfs`) ; à
   défaut, glTF en coordonnées géocentriques (ECEF : photogrammétrie exportée telle quelle) posés par leurs
   coordonnées ; sinon « non_place » (rapport).
5. **Repère** : modèle glTF (Y haut ; au cap 0 : +Z vers le Nord, +X vers l'Ouest, l'avant et la gauche de la norme
   glTF 2.0 ; contrôlé le 05/11/2026 sur la scène de Calais : 80 modèles posés en un seul point), mis à
   l'échelle, incliné (roulis, tangage : convention ESTIME, signalée quand ils ne sont pas nuls), tourné du cap
   **grille** ψ_g = ψ − γ (convergence du plan, `geo.py`) et posé au point (n, e) du plan ; plan tangent local
   (courbure : 2 cm à 500 m du point de pose, négligée) ; facteur d'échelle de la transverse de Mercator (< 4·10⁻⁵
   sur la zone) négligé sur l'étendue d'un objet.
6. **Hauteurs** (au-dessus du ZH de la zone) : altitude « MSL » de MSFS = au-dessus du géoïde (le SDK distingue
   GEOID et ELLIPSOID pour les marqueurs ; modèle de géoïde du simulateur non publié, EGM2008 d'après la
   communauté) ; écart géoïde du simulateur − IGN69 pris nul (`ECART_MSL_IGN69`, ESTIME : différence EGM2008 − RAF20
   de quelques décimètres sur le littoral de la Manche, non chiffrée ici) ; hauteur = alt − zh_ign69. Objets « AGL »
   : sol = 10ᵉ centile du MNS sur l'emprise de l'objet (le MNS comprend les bâtiments : le centile bas prend le sol
   autour), sinon 0 m IGN69 (ESTIME, signalé). ECEF : hauteur ellipsoïdale ; sans MNS, l'ondulation n'est pas
   connue ici : le 2ᵉ centile des hauteurs de la scène est posé au niveau 0 m IGN69 (ESTIME : une scène côtière
   descend jusqu'à la mer) et c'est signalé.
7. **Recalage sur le MNS** (fonction `mns(n, e)` fournie par l'atelier, m au-dessus du ZH, NaN hors couverture) :
   pour les objets posés en altitude absolue (MSL ou ECEF), écart médian modèle − MNS sur des points du modèle :
   appliqué au-delà de 0,3 m si l'accord est bon (écart absolu médian < 3 m) ; la convention d'axes (cap 0 au Nord
   ou au Sud, miroir) est contrôlée de même (gardée si une autre ne réduit pas l'écart d'un tiers) ; objets ECEF :
   recherche d'un décalage horizontal (±32 m, pas de 4 m puis 1 m) gardé s'il réduit l'écart d'un cinquième.
8. **Tuiles** (§ 2) : triangle rangé dans la tuile (i, j) de son centre de gravité ; repère de la tuile : X = e − e_c,
   Y = hauteur au-dessus du ZH, Z = −(n − n_c). Niveau 0 : LOD le plus fin de chaque modèle, réduit au besoin
   (`modele3d_scene.decimer`) à `TRIANGLES_NIVEAU[0]` triangles, textures réduites jusqu'à tenir dans
   `BUDGET_TEXTURES_N0` (JPEG, PNG si transparence) ; niveau 1 : LOD le plus grossier (ou le niveau 0 décimé),
   couleur des textures cuite dans les sommets (un seul matériau), `TRIANGLES_NIVEAU[1]` triangles.
9. **Eau retirée** (la mer est celle du poste) : matériaux d'eau (nom ou extension : water, sea, ocean, eau, mer…) et
   matériaux ASOBO invisibles ; triangles « de mer » : presque horizontaux (normale à moins de 3° de la verticale),
   les trois sommets entre −1 et +2 m IGN69 (niveau moyen de Calais : +0,57 m IGN69, RAM 2025 : NM 4,03 m au-dessus
   du ZH à −3,459 m ; photographies prises à toute marée : ESTIME) **et**, si le MNS est fourni, sans terre en
   dessous (MNS absent ou plus bas de plus de 1 m) : les polders plats (Wateringues, 0 à +2 m IGN69) sont gardés
   quand le MNS est donné.
10. **Masques** : enveloppe convexe (plan) des triangles gardés de chaque objet placé : le décor généré y est retiré.

0.25.0 : **scène assemblée** : un dossier de scène qui contient `index.json` (`"scene_assemblee": true`) est déjà découpé dans
la grille de la zone (port de Calais : objets du modèle posés au LiDAR, sol et ouvrages du prototype, hors dépôt) : ses tuiles
sont contrôlées (sommes de contrôle, grille) et recopiées sans rien retirer ni décimer ; le terrain et les bâtiments générés sont
retirés dans l'emprise de son sol (`emprises`). Niveau unique : la scène n'est pas réduite.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tomllib
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.geo import PlanCalcul
from pytheas.outils import bgl_msfs as bgl
from pytheas.outils.gltf_msfs import (_Accesseurs, _conteneur, ErreurGltfMsfs, IndexTextures, ModeleMsfs, SourceTexture, lire_modele,
                                      ouvrir_image)
from pytheas.outils.modele3d_gltf import Lot, NoeudEcrit, ecrire_glb
from pytheas.outils.modele3d_scene import Image3D, Materiau, Soupe, concatener, decimer, sans_degeneres, souder

LICENCE = "usage privé, scène gratuite flightsim.to, déposée par ETDEL"
LIEN_DEFAUT = "flightsim.to (lien non donné : <nom>/source.toml)"
DOSSIER_EXTRAIT = "_extrait"
TEMOIN_EXTRAIT = ".extrait"
ARCHIVES = (".zip", ".rar", ".7z")
CHEMINS_7ZIP = (Path(r"C:\Program Files\7-Zip\7z.exe"), Path(r"C:\Program Files (x86)\7-Zip\7z.exe"))
DISTANCES_NIVEAUX = (4000.0, 15000.0)       # m : exemple de l'index de la spécification J11c (§ 2)
# Mesuré sur une ville d'essai décimée (500 000 → 140 000 triangles) : ~75 o par triangle au niveau 0 (deux sommets
# par triangle : position, normale, UV en float32 ; indices) et ~130 o au niveau 1 (couleurs par coin, sommets peu
# partagés) : 60 000 et 6 000 triangles tiennent sous 8 Mo (textures comprises) et 1 Mo (spécification J11c, § 2).
TRIANGLES_NIVEAU = (60_000, 6_000)
BUDGET_TEXTURES_N0 = 3_000_000              # octets de textures par tuile de niveau 0 (ESTIME, même raison)
COTE_TEXTURE_MAX = 1024                     # px : côté maximal d'une texture écrite (ESTIME)
COTE_TEXTURE_MIN = 16
QUALITE_JPEG = 82                           # ESTIME : compromis usuel taille/qualité
COTE_ECHANTILLON = 64                       # px des textures échantillonnées pour les couleurs du niveau 1
ACCUMULATION_MAX = 1_500_000                # triangles d'une tuile en mémoire avant réduction intermédiaire
ECART_MSL_IGN69 = 0.0                       # ESTIME : voir le point 6 de l'en-tête
SOL_DEFAUT_IGN69 = 0.0                      # ESTIME : sol des objets « AGL » sans MNS
BANDE_MER_IGN69 = (-1.0, 2.0)               # ESTIME : voir le point 9 de l'en-tête
PLAFOND_EAU_CARTE_IGN69 = 2.0               # m : sur l'eau de la carte, tout triangle entièrement sous cette cote est retiré :
                                            # nappes de mer, coutures et quadrillage des scènes ; le dessus des jetées, plus
                                            # haut, reste, et l'estran vient du terrain généré, découvert à la marée
PAS_RELIEF = 2.0                            # m : maille du relief d'une scène assemblée (ESTIME : le plus mince ouvrage de la zone fait 2 m)
PART_OUVRAGE_REEL = 0.75                    # ESTIME : part de sa ligne sur la matière de la scène à partir de laquelle un ouvrage de la zone existe (Calais : 0,73 au plus pour les pontons et épis absents, 0,82 au moins pour les ouvrages présents)
TOLERANCE_RELIEF = 6.0                      # m : ESTIME, écart courant entre une ligne OpenStreetMap et l'ouvrage du modèle ou du LiDAR
PAS_COUVERTURE = 20.0                       # m : grille de ce que la scène couvre, où le terrain généré est retiré (ESTIME)
COTE_ATLAS = 4096                           # px : une image par tuile au lieu d'une par morceau (ESTIME : limite de Godot,
                                            # 256 surfaces par maillage, et une image à afficher au lieu de centaines)
BORD_ATLAS = 2                              # px de débord autour de chaque case (ESTIME : évite les coutures)
PENTE_MER = math.cos(math.radians(3.0))
TERRE_SOUS_MER = 1.0                        # m : MNS plus bas que le triangle de plus de cette valeur : eau
SEUIL_RECALAGE_VERTICAL = 0.3               # m
ACCORD_RECALAGE = 3.0                       # m (écart absolu médian)
POINTS_PAR_OBJET = 200
POINTS_RECALAGE_MAX = 20_000
MODELES_EN_MEMOIRE = 48
RAYON_ECEF = (6_300_000.0, 6_420_000.0)     # m : norme des sommets d'un modèle géocentrique (WGS84 ± relief)
_GUID = re.compile(r"^\{?[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}?$")
CONVENTIONS_AXES = ((1, 1), (-1, -1), (-1, 1), (1, -1))   # (sx, sz) : droite = sx·X, avant = −sz·Z


class ErreurScene(ValueError):
    """Scène assemblée qui ne correspond pas à la zone, ou fichier modifié depuis son assemblage."""


def resultat_vide(rapport: list[str] | None = None) -> dict:
    return {"tuiles": [], "masques": [], "scenes": [], "rapport": rapport or ["aucune scène MSFS déposée"]}


def nom_scene(texte: str) -> str:
    """Nom de fichier d'une scène : minuscules ASCII, chiffres et soulignés."""
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_") or "scene"


# --- Dépôt et décompression -----------------------------------------------------------------------------------------

def trouver_7zip() -> Path | None:
    for c in CHEMINS_7ZIP:
        if c.is_file():
            return c
    trouve = shutil.which("7z") or shutil.which("7z.exe")
    return Path(trouve) if trouve else None


def _extraire_archive(archive: Path, cible: Path, sept: Path | None) -> str | None:
    """Décompresse `archive` dans `cible` (témoin : taille et date) ; rend un avertissement ou None."""
    etat = archive.stat()
    temoin = cible / TEMOIN_EXTRAIT
    signature = f"{etat.st_size} {etat.st_mtime_ns}"
    if temoin.is_file() and temoin.read_text(encoding="utf-8").strip() == signature:
        return None
    if cible.exists():
        shutil.rmtree(cible)
    cible.mkdir(parents=True)
    if sept is not None:
        r = subprocess.run([str(sept), "x", str(archive), f"-o{cible}", "-y", "-bso0", "-bsp0"],
                           capture_output=True, text=True, errors="replace")
        if r.returncode not in (0, 1):            # 1 : avertissement de 7-Zip (fichiers verrouillés…), contenu lu
            return f"{archive.name} : 7-Zip a échoué (code {r.returncode}) : {r.stderr.strip()[:200]}"
    elif archive.suffix.lower() == ".zip":
        with zipfile.ZipFile(archive) as z:
            z.extractall(cible)                   # chemins absolus et « .. » neutralisés par zipfile
    else:
        return (f"{archive.name} : 7-Zip absent (attendu dans C:\\Program Files\\7-Zip) : archive "
                f"{archive.suffix} non lue — installer 7-Zip ou la décompresser à la main dans {archive.parent}")
    temoin.write_text(signature + "\n", encoding="utf-8")
    return None


def extraire(dossier_scene: Path, journal=print) -> list[str]:
    """Décompresse les archives de la scène (et celles qu'elles contiennent, un niveau) ; rend les avertissements."""
    sept = trouver_7zip()
    avertissements = []
    archives = [f for f in sorted(dossier_scene.iterdir()) if f.is_file() and f.suffix.lower() in ARCHIVES]
    for archive in archives:
        cible = dossier_scene / DOSSIER_EXTRAIT / archive.stem
        journal(f"  décompression de {archive.name}…")
        a = _extraire_archive(archive, cible, sept)
        if a:
            avertissements.append(a)
            continue
        for interne in sorted(cible.rglob("*")):
            if interne.is_file() and interne.suffix.lower() in ARCHIVES:
                a = _extraire_archive(interne, interne.parent / f"{interne.stem}_{DOSSIER_EXTRAIT}", sept)
                if a:
                    avertissements.append(a)
    return avertissements


# --- Inventaire -------------------------------------------------------------------------------------------------------

@dataclass
class Paquet:
    racine: Path
    titre: str = ""
    createur: str = ""
    version: str = ""
    genre: str = ""
    fichiers_layout: int = 0
    absents_layout: int = 0


@dataclass
class Inventaire:
    nom: str
    dossier: Path
    paquets: list[Paquet] = field(default_factory=list)
    bgl: list[Path] = field(default_factory=list)
    xml: list[Path] = field(default_factory=list)
    gltf: list[Path] = field(default_factory=list)
    textures: int = 0
    archives: list[Path] = field(default_factory=list)
    source: dict = field(default_factory=dict)        # source.toml d'ETDEL


def _lire_json(chemin: Path) -> dict:
    try:
        return json.loads(chemin.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def _paquet(racine: Path) -> Paquet:
    p = Paquet(racine)
    m = _lire_json(racine / "manifest.json")
    p.titre = str(m.get("title", "") or "")
    p.createur = str(m.get("creator", "") or m.get("manufacturer", "") or "")
    p.version = str(m.get("package_version", "") or "")
    p.genre = str(m.get("content_type", "") or "")
    layout = _lire_json(racine / "layout.json")
    contenu = layout.get("content", []) if isinstance(layout, dict) else []
    p.fichiers_layout = len(contenu)
    p.absents_layout = sum(1 for c in contenu if isinstance(c, dict) and "path" in c
                           and not (racine / c["path"]).is_file())
    if not p.titre:
        for d in sorted((racine / "PackageDefinitions").glob("*.xml")) if (racine / "PackageDefinitions").is_dir() \
                else []:
            try:
                r = ET.parse(d).getroot()
            except (ET.ParseError, OSError):
                continue
            if r.tag == "AssetPackage":
                p.version = p.version or r.get("Version", "")
                reglages = r.find("ItemSettings")
                if reglages is not None:
                    p.titre = (reglages.findtext("Title") or "").strip()
                    p.createur = (reglages.findtext("Creator") or reglages.findtext("Manufacturer") or "").strip()
                    p.genre = (reglages.findtext("ContentType") or "").strip()
                break
    return p


def inventorier(dossier_scene: Path, nom: str | None = None) -> Inventaire:
    inv = Inventaire(nom or dossier_scene.name, dossier_scene)
    racines = set()
    for f in sorted(dossier_scene.rglob("*")):
        if not f.is_file():
            continue
        s = f.suffix.lower()
        if f.name.lower() == "manifest.json":
            racines.add(f.parent)
        elif f.name.lower() == "packagedefinitions" or f.parent.name.lower() == "packagedefinitions":
            if s == ".xml":
                racines.add(f.parent.parent)
        if s == ".bgl":
            inv.bgl.append(f)
        elif s == ".xml" and f.parent.name.lower() != "packagedefinitions":
            inv.xml.append(f)
        elif s in (".gltf", ".glb"):
            inv.gltf.append(f)
        elif s in (".dds", ".ktx2", ".png", ".jpg", ".jpeg"):
            inv.textures += 1
        elif s in ARCHIVES and f.parent == dossier_scene:
            inv.archives.append(f)
    inv.paquets = [_paquet(r) for r in sorted(racines)]
    source = dossier_scene / "source.toml"
    if source.is_file():
        try:
            inv.source = tomllib.loads(source.read_text(encoding="utf-8-sig"))
        except (OSError, tomllib.TOMLDecodeError):
            inv.source = {}
    return inv


def metadonnees(inv: Inventaire) -> dict:
    s = inv.source
    titres = [p.titre for p in inv.paquets if p.titre]
    createurs = sorted({p.createur for p in inv.paquets if p.createur})
    versions = [p.version for p in inv.paquets if p.version]
    return {"nom": nom_scene(inv.nom), "titre": str(s.get("titre", "") or " ; ".join(titres) or inv.nom),
            "auteur": str(s.get("auteur", "") or ", ".join(createurs) or "inconnu"),
            "lien": str(s.get("lien", "") or LIEN_DEFAUT.replace("<nom>", inv.nom)),
            "version": str(s.get("version", "") or ", ".join(versions) or "inconnue"),
            "licence": str(s.get("licence", "") or LICENCE)}


# --- XML des sources -------------------------------------------------------------------------------------------------

def _angle(texte: str | None) -> float:
    """Latitude ou longitude : décimale, ou « N50 57.30 », « N50° 57' 18.0" » (hémisphère S et W négatifs)."""
    if texte is None:
        raise ValueError("coordonnée absente")
    t = texte.strip()
    try:
        return float(t)
    except ValueError:
        pass
    m = re.match(r"^([NSEWnsew])\s*(\d+(?:\.\d+)?)(?:[°*\s]+(\d+(?:\.\d+)?))?(?:['\s]+(\d+(?:\.\d+)?))?\"?\s*$", t)
    if not m:
        raise ValueError(f"coordonnée illisible : {texte}")
    v = float(m.group(2)) + float(m.group(3) or 0) / 60.0 + float(m.group(4) or 0) / 3600.0
    return -v if m.group(1).upper() in "SW" else v


def _altitude(texte: str | None) -> float:
    """Altitude du XML de scène : mètres par défaut, suffixe F : pieds, M : mètres (SDK MSFS)."""
    t = (texte or "0").strip().upper()
    if t.endswith("F"):
        return float(t[:-1]) * 0.3048          # pied international (exact)
    if t.endswith("M"):
        t = t[:-1]
    return float(t)


def _vrai(texte: str | None, defaut: bool) -> bool:
    return defaut if texte is None else texte.strip().upper() in ("TRUE", "1", "YES")


def lire_xml(chemin: Path) -> tuple[str, list[bgl.ObjetPlace], dict | None, int]:
    """Nature d'un XML (« scene », « modele », autre), objets placés, description de modèle, éléments non pris."""
    try:
        racine = ET.parse(chemin).getroot()
    except (ET.ParseError, OSError):
        return "illisible", [], None, 0
    if racine.tag == "ModelInfo":
        lods = []
        for lod in racine.iter("LOD"):
            fichier = lod.get("ModelFile") or lod.get("modelFile")
            if fichier:
                try:
                    taille = float(lod.get("minSize", "nan"))
                except ValueError:
                    taille = float("nan")
                lods.append((fichier, taille))
        return "modele", [], {"guid": bgl.normaliser_guid(racine.get("guid", "")) or None, "lods": lods}, 0
    if racine.tag != "FSData":
        return "autre", [], None, 0
    objets, autres = [], 0
    for so in racine.iter("SceneryObject"):
        lib = so.find("LibraryObject")
        if lib is None:
            autres += 1
            continue
        nom = (lib.get("name") or "").strip()
        try:
            objets.append(bgl.ObjetPlace(
                guid=bgl.normaliser_guid(nom) if _GUID.match(nom) else None,
                nom=None if _GUID.match(nom) else nom, lat=_angle(so.get("lat")), lon=_angle(so.get("lon")),
                alt=_altitude(so.get("alt")), agl=_vrai(so.get("altitudeIsAgl"), True),
                cap=float(so.get("heading", "0") or 0), tangage=float(so.get("pitch", "0") or 0),
                roulis=float(so.get("bank", "0") or 0), echelle=float(lib.get("scale", "1") or 1),
                source=f"xml:{chemin.name}"))
        except ValueError:
            autres += 1
    for genre in ("Polygon", "Rectangle", "ExclusionRectangle", "Taxiway", "Airport", "Landmark"):
        autres += sum(1 for _ in racine.iter(genre))
    return "scene", objets, None, autres


# --- Modèles et objets d'une scène -----------------------------------------------------------------------------------

@dataclass
class ModeleRef:
    cle: str
    nom: str
    lods: list[tuple]            # ("fichier", Path) ou ("bgl", Path, LodBgl)
    origine: str                 # « xml », « bgl », « gltf »


@dataclass
class Pose:
    """Transformation d'un modèle (repère du fichier) vers le plan : (n, e, hauteur au-dessus du ZH)."""
    mode: str                    # « local » ou « ecef »
    n0: float = 0.0
    e0: float = 0.0
    h0: float = 0.0
    cap: float = 0.0             # rad, cap grille
    tangage: float = 0.0         # rad
    roulis: float = 0.0          # rad
    echelle: float = 1.0
    axes: tuple[int, int] = (1, 1)
    ecef_y_haut: bool = False
    plan: PlanCalcul | None = None
    zh_ign69: float = 0.0
    dn: float = 0.0
    de: float = 0.0
    dh: float = 0.0
    agl: bool = False

    @property
    def miroir(self) -> bool:
        return self.mode == "local" and self.axes[0] * self.axes[1] < 0

    def appliquer(self, p: np.ndarray, axes: tuple[int, int] | None = None) -> np.ndarray:
        """(k, 3) repère du fichier → (k, 3) : n, e, hauteur au-dessus du ZH."""
        if self.mode == "ecef":
            x = p[:, [0, 2, 1]] * np.array([1.0, -1.0, 1.0]) if self.ecef_y_haut else p
            lat, lon, h = ecef_vers_geodesique(x)
            n, e = self.plan.vers_plan(lat, lon)
            return np.stack([np.asarray(n) + self.dn, np.asarray(e) + self.de,
                             h - self.zh_ign69 + self.h0 + self.dh], axis=1)
        sx, sz = axes or self.axes
        q = p * self.echelle
        r, u, f = -sx * q[:, 0], q[:, 1].copy(), sz * q[:, 2]     # glTF : +Z vers l'avant, +X à gauche
        if self.roulis:
            c, s = math.cos(self.roulis), math.sin(self.roulis)
            r, u = r * c + u * s, -r * s + u * c
        if self.tangage:
            c, s = math.cos(self.tangage), math.sin(self.tangage)
            f, u = f * c - u * s, f * s + u * c
        c, s = math.cos(self.cap), math.sin(self.cap)
        return np.stack([self.n0 + self.dn + f * c - r * s, self.e0 + self.de + f * s + r * c,
                         self.h0 + self.dh + u], axis=1)


def ecef_vers_geodesique(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Latitude, longitude (degrés) et hauteur ellipsoïdale (m) WGS84 de points géocentriques (itération de
    Bowring sur la latitude, convergée au millimètre en 5 tours)."""
    a, f = 6378137.0, 1.0 / 298.257223563     # WGS84 (NIMA TR8350.2)
    e2 = f * (2.0 - f)
    px, py, pz = x[:, 0], x[:, 1], x[:, 2]
    p = np.hypot(px, py)
    lon = np.arctan2(py, px)
    lat = np.arctan2(pz, p * (1.0 - e2))
    for _ in range(6):
        nn = a / np.sqrt(1.0 - e2 * np.sin(lat) ** 2)
        h = p / np.maximum(np.cos(lat), 1e-12) - nn
        lat = np.arctan2(pz, p * (1.0 - e2 * nn / (nn + h)))
    nn = a / np.sqrt(1.0 - e2 * np.sin(lat) ** 2)
    h = p / np.maximum(np.cos(lat), 1e-12) - nn
    return np.degrees(lat), np.degrees(lon), h


@dataclass
class Instance:
    ident: int
    modele: ModeleRef
    pose: Pose
    source: str                         # « bgl », « xml », « ecef »
    boite: tuple[np.ndarray, np.ndarray] = (np.zeros(3), np.zeros(3))
    echantillon: np.ndarray | None = None
    retourne: bool = False              # faces du modèle tournées vers le bas : sens des triangles inversé
    tuiles: set = field(default_factory=set)


class Scene:
    """Modèles, objets et textures d'une scène inventoriée."""

    def __init__(self, inv: Inventaire, rapport: list[str]):
        self.inv = inv
        self.rapport = rapport
        self.modeles: dict[str, ModeleRef] = {}
        self.noms: dict[str, str] = {}
        self.objets: list[bgl.ObjetPlace] = []
        self.compte = {"xml_objets": 0, "bgl_objets": 0, "bgl_modeles": 0, "xml_modeles": 0, "gltf_libres": 0,
                       "autres_elements": 0, "bgl_illisibles": 0}
        racines = [p.racine for p in inv.paquets] or [inv.dossier]
        self.textures = IndexTextures(sorted(set(racines) | {inv.dossier}))
        self.sources: dict[str, SourceTexture] = {}
        self._cache: OrderedDict = OrderedDict()
        self._lire()

    def _ajouter(self, ref: ModeleRef) -> None:
        if ref.cle not in self.modeles:
            self.modeles[ref.cle] = ref
            self.noms.setdefault(ref.nom.lower(), ref.cle)

    def _lire(self) -> None:
        gltf_par_nom: dict[str, Path] = {}
        for g in self.inv.gltf:
            gltf_par_nom.setdefault(g.name.lower(), g)
        employes: set[Path] = set()
        for x in self.inv.xml:
            nature, objets, modele, autres = lire_xml(x)
            if nature == "scene":
                self.objets += objets
                self.compte["xml_objets"] += len(objets)
                self.compte["autres_elements"] += autres
            elif nature == "modele" and modele and modele["guid"]:
                lods = modele["lods"]
                if not lods:
                    lods = [(x.stem + ".gltf", float("nan"))]
                if all(t == t for _, t in lods):
                    lods = sorted(lods, key=lambda l: -l[1])        # minSize décroissant : du plus fin au plus grossier
                fichiers = []
                for nom_f, _ in lods:
                    f = x.parent / nom_f
                    if not f.is_file():
                        f = gltf_par_nom.get(Path(nom_f).name.lower())
                    if f is not None and f.is_file():
                        fichiers.append(("fichier", f))
                        employes.add(f)
                if fichiers:
                    nom = re.sub(r"(_LOD\d+)?$", "", Path(lods[0][0]).stem, flags=re.I)
                    self._ajouter(ModeleRef(modele["guid"], nom, fichiers, "xml"))
                    self.compte["xml_modeles"] += 1
        for b in self.inv.bgl:
            try:
                contenu = bgl.lire_bgl(b)
            except (bgl.ErreurBgl, OSError, ValueError) as e:
                self.compte["bgl_illisibles"] += 1
                self.rapport.append(f"    BGL illisible : {b.name} ({e})")
                continue
            self.rapport += [f"    {r}" for r in contenu.remarques]
            for m in contenu.modeles:
                lods = [("bgl", m.fichier, l) for l in m.lods]
                self._ajouter(ModeleRef(m.guid, m.nom or m.guid, lods, "bgl"))
                self.compte["bgl_modeles"] += 1
            self.objets += contenu.objets
            self.compte["bgl_objets"] += len(contenu.objets)
        for g in self.inv.gltf:
            if g not in employes:
                cle = f"gltf:{g.relative_to(self.inv.dossier).as_posix().lower()}"
                self._ajouter(ModeleRef(cle, re.sub(r"(_LOD\d+)?$", "", g.stem, flags=re.I), [("fichier", g)],
                                        "gltf"))
                self.compte["gltf_libres"] += 1
        # Doublons (sources et paquet compilé déposés ensemble) : même modèle au même endroit.
        vus, uniques = set(), []
        for o in self.objets:
            cle = (o.guid or o.nom, round(o.lat, 7), round(o.lon, 7), round(o.alt, 2))
            if cle not in vus:
                vus.add(cle)
                uniques.append(o)
        if len(uniques) < len(self.objets):
            self.rapport.append(f"    {len(self.objets) - len(uniques)} objet(s) en double (sources et BGL) ignoré(s)")
        self.objets = uniques

    def modele_de(self, o: bgl.ObjetPlace) -> ModeleRef | None:
        if o.guid and o.guid in self.modeles:
            return self.modeles[o.guid]
        for g in o.autres_guid:
            if g in self.modeles:
                return self.modeles[g]
        if o.nom and o.nom.lower() in self.noms:
            return self.modeles[self.noms[o.nom.lower()]]
        return None

    def charger(self, ref: ModeleRef, k: int) -> ModeleMsfs | None:
        cle = (ref.cle, k)
        if cle in self._cache:
            self._cache.move_to_end(cle)
            return self._cache[cle]
        lod = ref.lods[k]
        try:
            if lod[0] == "bgl":
                octets, dossier = bgl.lire_glb_bgl(lod[2], lod[1]), None
            else:
                octets, dossier = lod[1].read_bytes(), lod[1].parent
            modele = lire_modele(octets, f"{ref.cle}#{k}", self.textures, self.sources, dossier)
        except (ErreurGltfMsfs, OSError, ValueError, KeyError) as e:
            self.rapport.append(f"    modèle {ref.nom} (LOD {k}) illisible : {e}")
            modele = None
        if modele is not None and modele.remarques:
            self.rapport += [f"    {ref.nom} : {r}" for r in modele.remarques[:3]]
            modele.remarques = []
        self._cache[cle] = modele
        while len(self._cache) > MODELES_EN_MEMOIRE:
            self._cache.popitem(last=False)
        return modele


# --- Géométrie ------------------------------------------------------------------------------------------------------

def _points(modele: ModeleMsfs) -> np.ndarray:
    pts = [m.positions for m in modele.maillages if len(m.positions)]
    return np.concatenate(pts) if pts else np.zeros((0, 3))


def _echantillon(p: np.ndarray, nombre: int = POINTS_PAR_OBJET) -> np.ndarray:
    if len(p) <= nombre:
        return p
    return p[np.linspace(0, len(p) - 1, nombre).astype(np.int64)]


def _sens_vers_haut(modele: ModeleMsfs, haut) -> float:
    """Σ(normale·haut × aire) / Σ aire : > 0 si les faces regardent surtout vers le haut (décor vu de dessus)."""
    total, haut_total = 0.0, 0.0
    for m in modele.maillages:
        p = m.positions
        c = np.cross(p[m.triangles[:, 1]] - p[m.triangles[:, 0]], p[m.triangles[:, 2]] - p[m.triangles[:, 0]])
        h = haut(p[m.triangles].mean(axis=1))
        haut_total += float(np.einsum("ij,ij->", c, h))
        total += float(np.linalg.norm(c, axis=1).sum())
    return haut_total / total if total > 0 else 0.0


def _normales_sommets(p: np.ndarray, tri: np.ndarray) -> np.ndarray:
    f = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, tri[:, k], f)
    norme = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(norme > 1e-20, n / np.maximum(norme, 1e-20), np.array([0.0, 1.0, 0.0]))
    return n


def enveloppe_convexe(points: np.ndarray) -> np.ndarray:
    """Enveloppe convexe 2D (chaîne monotone d'Andrew), sens direct ; points (k, 2)."""
    p = np.unique(np.round(points, 2), axis=0)
    if len(p) < 3:
        return p
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    bas, haut = [], []
    for q in p:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], q) <= 0:
            bas.pop()
        bas.append(q)
    for q in p[::-1]:
        while len(haut) >= 2 and croix(haut[-2], haut[-1], q) <= 0:
            haut.pop()
        haut.append(q)
    return np.array(bas[:-1] + haut[:-1])


# --- Recalage sur le MNS ---------------------------------------------------------------------------------------------

def _ecarts(points: np.ndarray, mns) -> np.ndarray:
    if len(points) == 0:
        return np.zeros(0)
    ref = np.asarray(mns(points[:, 0], points[:, 1]), dtype=np.float64)
    d = points[:, 2] - ref
    return d[np.isfinite(d)]


def _dispersion(d: np.ndarray) -> float:
    return float(np.median(np.abs(d - np.median(d)))) if len(d) else float("inf")


def recalage_horizontal(points: np.ndarray, mns, portee: float = 32.0) -> tuple[float, float, float, float]:
    """Décalage (dn, de) qui minimise la dispersion des écarts au MNS (grossier puis fin) ; rend aussi la dispersion
    avant et après."""
    base = _dispersion(_ecarts(points, mns))
    meilleur = (0.0, 0.0, base)
    for pas, etendue, centre in ((4.0, portee, (0.0, 0.0)), (1.0, 4.0, None)):
        c = centre if centre is not None else meilleur[:2]
        for dn in np.arange(-etendue, etendue + 1e-9, pas):
            for de in np.arange(-etendue, etendue + 1e-9, pas):
                q = points.copy()
                q[:, 0] += c[0] + dn
                q[:, 1] += c[1] + de
                d = _dispersion(_ecarts(q, mns))
                if d < meilleur[2] - 1e-9:
                    meilleur = (c[0] + dn, c[1] + de, d)
    return meilleur[0], meilleur[1], base, meilleur[2]


# --- Tuiles -----------------------------------------------------------------------------------------------------------

@dataclass
class Grille:
    taille: float
    n_min: float
    e_min: float
    ni: int
    nj: int

    def indices(self, n: np.ndarray, e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return (np.floor((n - self.n_min) / self.taille).astype(np.int64),
                np.floor((e - self.e_min) / self.taille).astype(np.int64))

    def centre(self, i: int, j: int) -> tuple[float, float]:
        return self.n_min + (i + 0.5) * self.taille, self.e_min + (j + 0.5) * self.taille


def _emprise(emprise: dict) -> tuple[float, float, float, float]:
    if "n_min" in emprise:
        return float(emprise["n_min"]), float(emprise["n_max"]), float(emprise["e_min"]), float(emprise["e_max"])
    n, e = emprise["n"], emprise["e"]
    return float(n[0]), float(n[1]), float(e[0]), float(e[1])


class Accumulateur:
    """Soupe d'une tuile et d'un niveau ; matériaux de sortie par (texture, couleur, alpha, double face)."""

    def __init__(self, texture: bool):
        self.texture = texture
        self.soupes: list[Soupe] = []
        self.triangles = 0
        self.cles: dict[tuple, int] = {}
        self.materiaux: list[Materiau] = [Materiau("couleurs", (1.0, 1.0, 1.0, 1.0), rugosite=0.9),
                                          Materiau("couleurs_double_face", (1.0, 1.0, 1.0, 1.0), rugosite=0.9,
                                                   double_face=True)]
        self.textures: list[str] = []

    def groupe(self, materiau, avec_texture: bool) -> int:
        if not (avec_texture and self.texture and materiau.texture):
            return 1 if materiau.double_face else 0
        cle = (materiau.texture, tuple(round(c, 3) for c in materiau.couleur), materiau.alpha,
               round(materiau.seuil_alpha, 3), materiau.double_face)
        if cle not in self.cles:
            self.cles[cle] = len(self.materiaux)
            if materiau.texture not in self.textures:
                self.textures.append(materiau.texture)
            self.materiaux.append(Materiau(f"msfs_{len(self.materiaux)}", tuple(materiau.couleur),
                                           texture=self.textures.index(materiau.texture), rugosite=0.9,
                                           alpha=materiau.alpha, seuil_alpha=materiau.seuil_alpha,
                                           double_face=materiau.double_face))
        return self.cles[cle]

    def ajouter(self, s: Soupe) -> None:
        if len(s):
            self.soupes.append(s)
            self.triangles += len(s)
        if self.triangles > ACCUMULATION_MAX:
            tout = concatener(self.soupes)
            r, _ = decimer(tout, ACCUMULATION_MAX // 2, lots_couleurs={0, 1} if self.texture else None)
            self.soupes, self.triangles = [r], len(r)


class Echantillonneur:
    """Couleurs (linéaires) des textures aux coordonnées de texture, pour le niveau 1."""

    def __init__(self, sources: dict[str, SourceTexture]):
        self.sources = sources
        self.cache: dict[str, np.ndarray | None] = {}

    def couleurs(self, cle: str | None, uv: np.ndarray) -> np.ndarray | None:
        if cle is None:
            return None
        if cle not in self.cache:
            try:
                im = ouvrir_image(self.sources[cle].lire()).convert("RGBA")
                im = im.resize((COTE_ECHANTILLON, COTE_ECHANTILLON))
                a = np.asarray(im, dtype=np.float64) / 255.0
                a[..., :3] = np.where(a[..., :3] <= 0.04045, a[..., :3] / 12.92,
                                      ((a[..., :3] + 0.055) / 1.055) ** 2.4)   # sRGB → linéaire (IEC 61966-2-1)
                self.cache[cle] = a
            except (OSError, ValueError, ErreurGltfMsfs, KeyError):
                self.cache[cle] = None
        a = self.cache[cle]
        if a is None:
            return None
        u = np.mod(uv[..., 0], 1.0)
        v = np.mod(uv[..., 1], 1.0)
        x = np.minimum((u * COTE_ECHANTILLON).astype(np.int64), COTE_ECHANTILLON - 1)
        y = np.minimum((v * COTE_ECHANTILLON).astype(np.int64), COTE_ECHANTILLON - 1)
        return a[y, x]


class Textures:
    """Textures décodées et réduites pour l'écriture des tuiles de niveau 0."""

    def __init__(self, sources: dict[str, SourceTexture]):
        self.sources = sources
        self.cache: OrderedDict = OrderedDict()
        self.illisibles: set[str] = set()

    def image(self, cle: str):
        if cle in self.cache:
            self.cache.move_to_end(cle)
            return self.cache[cle]
        try:
            im = ouvrir_image(self.sources[cle].lire())
            if max(im.size) > COTE_TEXTURE_MAX:
                im.thumbnail((COTE_TEXTURE_MAX, COTE_TEXTURE_MAX))
        except (OSError, ValueError, ErreurGltfMsfs, KeyError):
            self.illisibles.add(cle)
            im = None
        self.cache[cle] = im
        while len(self.cache) > 128:
            self.cache.popitem(last=False)
        return im

    def encoder(self, cles: list[str], transparentes: set[str]) -> list[Image3D | None]:
        images = {c: self.image(c) for c in cles}
        facteur = 1.0
        for _ in range(6):
            sortie = []
            total = 0
            for c in cles:
                im = images[c]
                if im is None:
                    sortie.append(None)
                    continue
                cote = max(COTE_TEXTURE_MIN, int(max(im.size) * facteur))
                r = im if cote >= max(im.size) else im.resize(
                    (max(1, round(im.size[0] * cote / max(im.size))), max(1, round(im.size[1] * cote / max(im.size)))))
                tampon = io.BytesIO()
                if c in transparentes and r.mode == "RGBA":
                    r.save(tampon, "PNG", optimize=True)
                    mime = "image/png"
                else:
                    r.convert("RGB").save(tampon, "JPEG", quality=QUALITE_JPEG)
                    mime = "image/jpeg"
                octets = tampon.getvalue()
                total += len(octets)
                sortie.append(Image3D(Path(c).name, octets, mime))
            if total <= BUDGET_TEXTURES_N0:
                return sortie
            facteur *= max(0.25, math.sqrt(BUDGET_TEXTURES_N0 / total) * 0.9)
        return sortie


def construire_atlas(soupe: Soupe, materiaux: list[Materiau], noms: list[str], textures: "Textures",
                     cote: int = COTE_ATLAS) -> tuple[Soupe, list[Materiau], list[Image3D]]:
    """Rassemble les textures d'une tuile en une seule image : une case carrée par texture, avec un débord ; UV ramenés
    dans leur case. Rend la soupe, les matériaux (couleurs, couleurs double face, atlas, atlas double face) et l'image.
    Les textures transparentes perdent leur transparence : aucun verre ni feuillage à trier au rendu, plus léger."""
    from PIL import Image

    groupes = np.array(sorted(int(g) for g in np.unique(soupe.groupe) if materiaux[int(g)].texture is not None), dtype=np.int64)
    utiles = sorted({materiaux[int(g)].texture for g in groupes})
    sortie = [materiaux[0], materiaux[1]]
    if not utiles:
        return soupe, sortie, []
    colonnes = math.ceil(math.sqrt(len(utiles)))
    case = cote // colonnes
    largeur = colonnes * case
    atlas = Image.new("RGB", (largeur, math.ceil(len(utiles) / colonnes) * case), (128, 128, 128))
    interieur = max(1, case - 2 * BORD_ATLAS)
    place = {}
    for k, t in enumerate(utiles):
        x0, y0 = (k % colonnes) * case, (k // colonnes) * case
        place[t] = (x0, y0)
        im = textures.image(noms[t])
        if im is None:
            continue
        rgb = im.convert("RGB")
        atlas.paste(rgb.resize((case, case)), (x0, y0))           # le débord prend les bords de la texture
        atlas.paste(rgb.resize((interieur, interieur)), (x0 + BORD_ATLAS, y0 + BORD_ATLAS))
    uv = soupe.uv.copy()
    groupe = soupe.groupe.copy()
    hauteur = atlas.size[1]
    for g in groupes:
        m = materiaux[int(g)]
        x0, y0 = place[m.texture]
        q = soupe.groupe == g
        p = uv[q]
        # Texture répétée : chaque triangle est ramené dans [0, 1] par sa moyenne, puis borné à la case.
        p = np.clip(p - np.floor(p.mean(axis=1, keepdims=True)), 0.0, 1.0)
        uv[q] = np.stack([(x0 + BORD_ATLAS + p[..., 0] * interieur) / largeur,
                          (y0 + BORD_ATLAS + p[..., 1] * interieur) / hauteur], axis=-1)
        groupe[q] = 3 if m.double_face else 2
    sortie += [Materiau("atlas", (1.0, 1.0, 1.0, 1.0), texture=0, rugosite=0.9),
               Materiau("atlas_double_face", (1.0, 1.0, 1.0, 1.0), texture=0, rugosite=0.9, double_face=True)]
    tampon = io.BytesIO()
    atlas.save(tampon, "JPEG", quality=QUALITE_JPEG)
    return Soupe(soupe.positions, soupe.normales, uv, soupe.couleurs, groupe), sortie, [
        Image3D("atlas", tampon.getvalue(), "image/jpeg")]


def _lots(soupe: Soupe, materiaux: list[Materiau]) -> list[Lot]:
    lots = []
    for g in np.unique(soupe.groupe):
        partie = soupe.extraire(soupe.groupe == g)
        texture = materiaux[int(g)].texture is not None
        if texture:
            partie.couleurs = np.ones_like(partie.couleurs)
        pos, nrm, uv, coul, idx = souder(partie)
        lots.append(Lot(pos, nrm, uv if texture else None, None if texture else coul, idx, int(g)))
    return lots


def _sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


# --- Construction d'une scène ----------------------------------------------------------------------------------------

def _sol(mns, plan_pts: np.ndarray) -> float | None:
    """Sol sous un objet : 10e centile du MNS sur son emprise élargie de 2 m (grille de 6 × 6 points)."""
    if mns is None:
        return None
    n0, e0 = plan_pts[:, 0], plan_pts[:, 1]
    gn, ge = np.meshgrid(np.linspace(n0.min() - 2.0, n0.max() + 2.0, 6), np.linspace(e0.min() - 2.0, e0.max() + 2.0, 6))
    v = np.asarray(mns(gn.ravel(), ge.ravel()), dtype=np.float64)
    v = v[np.isfinite(v)]
    return float(np.quantile(v, 0.10)) if len(v) else None


def construire_scene(inv: Inventaire, plan: PlanCalcul, bornes: tuple[float, float, float, float], grille: Grille,
                     zh_ign69: float, sortie: Path, journal, mns=None,
                    *, fabrique_visibilite=None, fabrique_eau=None, exclusions=()) -> dict:
    """Une scène : tuiles écrites dans sortie/msfs/<scène>/, masques, fiche et lignes du rapport."""
    rapport: list[str] = []
    meta = metadonnees(inv)
    scene = Scene(inv, rapport)
    c = scene.compte
    rapport.insert(0, f"  paquets : {len(inv.paquets)} ({', '.join(p.titre or p.racine.name for p in inv.paquets)}) ; "
                      f"BGL {len(inv.bgl)}, XML {len(inv.xml)}, glTF {len(inv.gltf)}, textures {inv.textures}")
    for p in inv.paquets:
        if p.absents_layout:
            rapport.append(f"    {p.racine.name} : {p.absents_layout} fichier(s) de layout.json absent(s)")
    rapport.append(f"  objets lus : {len(scene.objets)} (XML {c['xml_objets']}, BGL {c['bgl_objets']}) ; modèles : "
                   f"{len(scene.modeles)} (descriptions XML {c['xml_modeles']}, compilés dans un BGL "
                   f"{c['bgl_modeles']}, glTF sans description {c['gltf_libres']}) ; autres éléments de scène non "
                   f"repris : {c['autres_elements']}")
    n_lo, n_hi, e_lo, e_hi = bornes
    instances: list[Instance] = []
    introuvables, hors_zone, inclines = 0, 0, 0
    references = set()
    for o in scene.objets:
        ref = scene.modele_de(o)
        if ref is None:
            introuvables += 1
            continue
        references.add(ref.cle)
        n0, e0 = plan.vers_plan(o.lat, o.lon)
        marge = grille.taille
        if not (n_lo - marge <= n0 <= n_hi + marge and e_lo - marge <= e0 <= e_hi + marge):
            hors_zone += 1
            continue
        gamma = float(plan.convergence(o.lat, o.lon))
        if abs(o.tangage) > 1e-6 and abs(o.tangage - 360.0) > 1e-6 or abs(o.roulis) > 1e-6 and \
                abs(o.roulis - 360.0) > 1e-6:
            inclines += 1
        pose = Pose("local", n0=float(n0), e0=float(e0), cap=math.radians(o.cap - gamma),
                    tangage=math.radians(o.tangage), roulis=math.radians(o.roulis), echelle=o.echelle, plan=plan,
                    zh_ign69=zh_ign69, agl=o.agl,
                    h0=(o.alt if o.agl else o.alt - zh_ign69 + ECART_MSL_IGN69))
        instances.append(Instance(len(instances), ref, pose, "xml" if o.source.startswith("xml") else "bgl"))
    if introuvables:
        rapport.append(f"  avertissement : {introuvables} objet(s) dont le modèle n'est pas dans la scène "
                       "(bibliothèque d'Asobo ou d'un autre paquet) : ignorés")
    if inclines:
        rapport.append(f"  avertissement : {inclines} objet(s) inclinés (tangage ou roulis) : convention ESTIME")
    # Modèles non référencés : géocentriques (ECEF) posés par leurs coordonnées, les autres non placés.
    non_places = 0
    for ref in scene.modeles.values():
        if ref.cle in references or ref.origine == "bgl" and scene.objets:
            continue
        m = scene.charger(ref, 0)
        p = _points(m) if m is not None else np.zeros((0, 3))
        if len(p) == 0:
            continue
        r = np.linalg.norm(p, axis=1)
        if not (RAYON_ECEF[0] < np.median(r) < RAYON_ECEF[1]):
            non_places += 1
            continue
        place = False
        for y_haut in (False, True):
            pose = Pose("ecef", plan=plan, zh_ign69=zh_ign69, ecef_y_haut=y_haut)
            q = pose.appliquer(_echantillon(p, 50))
            if n_lo <= np.median(q[:, 0]) <= n_hi and e_lo <= np.median(q[:, 1]) <= e_hi:
                instances.append(Instance(len(instances), ref, pose, "ecef"))
                place = True
                break
        if not place:
            hors_zone += 1
    if hors_zone:
        rapport.append(f"  {hors_zone} objet(s) ou modèle(s) géocentrique(s) hors de l'emprise de la zone : ignorés")
    if non_places:
        rapport.append(f"  avertissement : {non_places} modèle(s) sans placement (ni objet BGL/XML ni coordonnées "
                       "géocentriques) : non placés")
    # Passe 1 : boîtes, échantillons, sens des faces, sol des objets AGL.
    sans_sol = 0
    gardees = []
    for inst in instances:
        m = scene.charger(inst.modele, 0)
        if m is None or not m.maillages:
            continue
        p = _points(m)
        inst.boite = (p.min(axis=0), p.max(axis=0))
        inst.echantillon = _echantillon(p)
        if inst.pose.mode == "ecef":
            sens = _sens_vers_haut(m, lambda q: _ecef_haut(q, inst.pose.ecef_y_haut))
        else:
            sens = _sens_vers_haut(m, lambda q: np.broadcast_to(np.array([0.0, 1.0, 0.0]), q.shape))
        inst.retourne = sens < -0.1
        if inst.pose.mode == "local" and inst.pose.agl:
            lo, hi = inst.boite
            coins = np.array([[x, 0.0, z] for x in (lo[0], hi[0]) for z in (lo[2], hi[2])])
            plan_pts = inst.pose.appliquer(coins)
            sol = _sol(mns, plan_pts)
            if sol is None:
                sans_sol += 1
                sol = SOL_DEFAUT_IGN69 - zh_ign69
            inst.pose.h0 = sol + inst.pose.h0
        gardees.append(inst)
    instances = gardees
    retournes = sum(1 for i in instances if i.retourne)
    if retournes:
        rapport.append(f"  {retournes} objet(s) aux faces tournées vers le bas : sens des triangles inversé")
    if sans_sol:
        rapport.append(f"  avertissement : {sans_sol} objet(s) posé(s) sur le sol (AGL) sans MNS : sol pris à "
                       f"{SOL_DEFAUT_IGN69:+.1f} m IGN69 (ESTIME)")
    # Recalage sur le MNS (objets en altitude absolue).
    absolus = [i for i in instances if not (i.pose.mode == "local" and i.pose.agl)]
    ecef = [i for i in absolus if i.pose.mode == "ecef"]
    if ecef:
        q = np.concatenate([i.pose.appliquer(i.echantillon) for i in ecef])
        d = _ecarts(q, mns) if mns is not None else np.zeros(0)
        if len(d) >= 50:
            for i in ecef:
                i.pose.h0 = -float(np.median(d))
            q[:, 2] -= float(np.median(d))
            dn, de, avant, apres = recalage_horizontal(q[:POINTS_RECALAGE_MAX], mns)
            if apres < 0.8 * avant and (dn or de):
                for i in ecef:
                    i.pose.dn, i.pose.de = dn, de
                rapport.append(f"  recalage horizontal (ECEF) : dn {dn:+.1f} m, de {de:+.1f} m (écart absolu "
                               f"médian {avant:.2f} → {apres:.2f} m)")
        else:
            decal = -float(np.quantile(q[:, 2] + zh_ign69, 0.02))
            for i in ecef:
                i.pose.h0 = decal
            rapport.append(f"  avertissement : coordonnées géocentriques sans MNS qui les couvre : hauteurs "
                           f"ellipsoïdales ramenées de {decal:+.1f} m (2ᵉ centile posé à 0 m IGN69, ESTIME)")
    if mns is not None and absolus:
        locaux = [i for i in absolus if i.pose.mode == "local"]
        if locaux:
            dispersions = {}
            for axes in CONVENTIONS_AXES:
                q = np.concatenate([i.pose.appliquer(i.echantillon, axes) for i in locaux])[:POINTS_RECALAGE_MAX * 4]
                dispersions[axes] = _dispersion(_ecarts(q, mns))
            meilleure = min(dispersions, key=dispersions.get)
            if meilleure != (1, 1) and dispersions[meilleure] < dispersions[(1, 1)] / 1.5:
                for i in locaux:
                    i.pose.axes = meilleure
                rapport.append(f"  avertissement : convention d'axes {meilleure} retenue par le MNS (écart absolu "
                               f"médian {dispersions[meilleure]:.2f} m contre {dispersions[(1, 1)]:.2f} m)")
        q = np.concatenate([i.pose.appliquer(i.echantillon) for i in absolus])
        d = _ecarts(q, mns)
        if len(d) >= 50:
            med, disp = float(np.median(d)), _dispersion(d)
            applique = abs(med) > SEUIL_RECALAGE_VERTICAL and disp < ACCORD_RECALAGE
            if applique:
                for i in absolus:
                    i.pose.dh -= med
            rapport.append(f"  recalage vertical sur le MNS : écart médian {med:+.2f} m, écart absolu médian "
                           f"{disp:.2f} m sur {len(d)} points : {'appliqué' if applique else 'non appliqué'}")
        else:
            rapport.append("  recalage sur le MNS : trop peu de points couverts par le MNS")
    # Tuiles touchées.
    par_tuile: dict[tuple[int, int], list[Instance]] = {}
    for inst in instances:
        lo, hi = inst.boite
        coins = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        if inst.pose.mode == "ecef":
            q = inst.pose.appliquer(inst.echantillon)
        else:
            q = inst.pose.appliquer(coins)
        i0, j0 = grille.indices(np.array([q[:, 0].min() - 1.0]), np.array([q[:, 1].min() - 1.0]))
        i1, j1 = grille.indices(np.array([q[:, 0].max() + 1.0]), np.array([q[:, 1].max() + 1.0]))
        for i in range(max(0, int(i0[0])), min(grille.ni - 1, int(i1[0])) + 1):
            for j in range(max(0, int(j0[0])), min(grille.nj - 1, int(j1[0])) + 1):
                par_tuile.setdefault((i, j), []).append(inst)
    # Ce qui se voit depuis la mer (ETDEL, 05/11/2026) : carte calculée sur l'étendue de la scène, relief compris.
    visibilite = None
    eau_carte = None
    if fabrique_eau is not None and par_tuile:
        tous = np.concatenate([i.pose.appliquer(i.echantillon) for i in instances])
        eau_carte = fabrique_eau((float(tous[:, 0].min()) - 200.0, float(tous[:, 0].max()) + 200.0,
                                  float(tous[:, 1].min()) - 200.0, float(tous[:, 1].max()) + 200.0))
    if fabrique_visibilite is not None and par_tuile:
        tous = np.concatenate([i.pose.appliquer(i.echantillon) for i in instances])
        visibilite = fabrique_visibilite((float(tous[:, 0].min()) - 200.0, float(tous[:, 0].max()) + 200.0,
                                          float(tous[:, 1].min()) - 200.0, float(tous[:, 1].max()) + 200.0))
    # Passe 2 : tuiles.
    nom = meta["nom"]
    dossier = sortie / "msfs" / nom
    if dossier.exists():
        for ancien in dossier.glob("*.glb"):
            ancien.unlink()
    dossier.mkdir(parents=True, exist_ok=True)
    echant = Echantillonneur(scene.sources)
    textures = Textures(scene.sources)
    contours: dict[int, list[np.ndarray]] = {}
    couverts: list[np.ndarray] = []
    tuiles = []
    stats = {"eau_materiaux": 0, "eau_plats": 0, "eau_carte": 0, "ecartes": 0, "caches": 0, "exclus": 0, "triangles_0": 0, "triangles_1": 0,
             "octets": 0}
    for (i, j) in sorted(par_tuile):
        n_c, e_c = grille.centre(i, j)
        acc = [Accumulateur(True), Accumulateur(False)]
        for inst in par_tuile[(i, j)]:
            ref = inst.modele
            k1 = len(ref.lods) - 1
            for niveau, k in ((0, 0), (1, k1)):
                m = scene.charger(ref, k)
                if m is None:
                    continue
                for mm in m.maillages:
                    mat = m.materiaux[mm.materiau]
                    if mat.ecarte:
                        stats["ecartes"] += len(mm.triangles) if niveau == 0 else 0
                        continue
                    if mat.eau:
                        stats["eau_materiaux"] += len(mm.triangles) if niveau == 0 else 0
                        continue
                    w = inst.pose.appliquer(mm.positions)
                    tri = mm.triangles[:, ::-1] if inst.retourne != inst.pose.miroir else mm.triangles
                    centre = w[tri].mean(axis=1)
                    ti, tj = grille.indices(centre[:, 0], centre[:, 1])
                    dedans = (ti == i) & (tj == j)
                    if not dedans.any():
                        continue
                    tri = tri[dedans]
                    x = np.stack([w[:, 1] - e_c, w[:, 2], -(w[:, 0] - n_c)], axis=1)
                    pts = x[tri]
                    nf = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
                    aire2 = np.linalg.norm(nf, axis=1)
                    plat = nf[:, 1] >= PENTE_MER * np.maximum(aire2, 1e-30)
                    h_ign = pts[:, :, 1] + zh_ign69
                    bande = ((h_ign >= BANDE_MER_IGN69[0]) & (h_ign <= BANDE_MER_IGN69[1])).all(axis=1)
                    mer = plat & bande
                    if mer.any() and mns is not None:
                        cm = w[tri[mer]].mean(axis=1)
                        sous = np.asarray(mns(cm[:, 0], cm[:, 1]), dtype=np.float64)
                        terre = np.isfinite(sous) & (sous >= cm[:, 2] - TERRE_SOUS_MER)
                        idx = np.flatnonzero(mer)
                        mer[idx[terre]] = False
                    if mer.any():
                        stats["eau_plats"] += int(mer.sum()) if niveau == 0 else 0
                        tri, pts = tri[~mer], pts[~mer]
                    if len(tri) and eau_carte is not None:
                        cm = w[tri].mean(axis=1)
                        bas = (w[tri][:, :, 2] + zh_ign69 <= PLAFOND_EAU_CARTE_IGN69).all(axis=1)
                        sur_eau = bas & eau_carte(cm[:, 0], cm[:, 1])
                        stats["eau_carte"] += int(sur_eau.sum()) if niveau == 0 else 0
                        tri, pts = tri[~sur_eau], pts[~sur_eau]
                    if len(tri) and exclusions:
                        cm = w[tri].mean(axis=1)
                        dehors = ~dans_polygones(cm[:, 0], cm[:, 1], exclusions)
                        stats["exclus"] += int((~dehors).sum()) if niveau == 0 else 0
                        tri, pts = tri[dehors], pts[dehors]
                    if len(tri) and visibilite is not None:
                        sommets = w[tri].reshape(-1, 3)
                        vu = visibilite.visible(sommets[:, 0], sommets[:, 1], sommets[:, 2]).reshape(-1, 3).any(axis=1)
                        stats["caches"] += int((~vu).sum()) if niveau == 0 else 0
                        tri, pts = tri[vu], pts[vu]
                    if len(tri) == 0:
                        continue
                    nrm = _normales_sommets(x, tri)[tri]
                    uv = mm.uv[tri] if mm.uv is not None else np.zeros((len(tri), 3, 2))
                    couleur = np.asarray(mat.couleur, dtype=np.float64)
                    a = acc[niveau]
                    if niveau == 0 and mat.texture and mm.uv is not None:
                        g = a.groupe(mat, True)
                        coul = np.ones((len(tri), 3, 4))
                    else:
                        g = a.groupe(mat, False)
                        t = echant.couleurs(mat.texture, uv) if mm.uv is not None else None
                        coul = np.broadcast_to(couleur, (len(tri), 3, 4)).copy()
                        if t is not None:
                            coul = coul * t
                    a.ajouter(Soupe(pts, nrm, uv, coul, np.full(len(tri), g, dtype=np.int64)))
                    if niveau == 0:
                        v = np.unique(tri)
                        contours.setdefault(inst.ident, []).append(_echantillon(w[v][:, :2], 2000))
                        couverts.append(np.unique(codes_cases(w[v][:, 0], w[v][:, 1])))
        niveaux = []
        for niveau, a in enumerate(acc):
            if not a.soupes:
                continue
            soupe = sans_degeneres(concatener(a.soupes))
            if len(soupe) > TRIANGLES_NIVEAU[niveau]:
                soupe, _ = decimer(soupe, TRIANGLES_NIVEAU[niveau], lots_couleurs={0, 1} if niveau == 0 else None)
            if len(soupe) == 0:
                continue
            stats[f"triangles_{niveau}"] += len(soupe)
            images = []
            materiaux = a.materiaux
            if niveau == 0 and a.textures:
                soupe, materiaux, images = construire_atlas(soupe, a.materiaux, a.textures, textures)
            relatif = f"msfs/{nom}/{i}_{j}_{niveau}.glb"
            chemin = sortie / relatif
            racine = NoeudEcrit(f"msfs_{nom}_{i}_{j}_{niveau}", lots=_lots(soupe, materiaux))
            taille = ecrire_glb(chemin, racine, materiaux, images, generateur="Pytheas (decor_msfs)")
            stats["octets"] += taille
            niveaux.append({"chemin": f"{sortie.name}/{relatif}", "taille": taille, "sha256": _sha256(chemin),
                            "distance_max": DISTANCES_NIVEAUX[niveau]})
        if niveaux:
            tuiles.append({"i": i, "j": j, "n_c": n_c, "e_c": e_c, "source": f"msfs:{nom}", "niveaux": niveaux})
    masques = []
    for ident in sorted(contours):
        env = enveloppe_convexe(np.concatenate(contours[ident]))
        if len(env) >= 3:
            masques.append([[float(a), float(b)] for a, b in env])
    places = len({i for i in contours})
    if textures.illisibles:
        rapport.append(f"  avertissement : {len(textures.illisibles)} texture(s) illisible(s) (format non pris en "
                       "charge) : couleur de base seule")
    rapport.append(f"  eau retirée : {stats['eau_materiaux']} triangles de matériaux d'eau, {stats['eau_plats']} "
                   f"triangles plats à la cote de la mer, {stats['eau_carte']} sur l'eau de la carte ; "
                   f"{stats['ecartes']} triangles de matériaux invisibles")
    if visibilite is not None:
        rapport.append(f"  cachés depuis la mer (œil à 60 m, relief compris) : {stats['caches']} triangles retirés, "
                       f"{visibilite.observateurs} observateurs")
    if exclusions:
        rapport.append(f"  zones exclues : {stats['exclus']} triangles retirés")
    rapport.append(f"  objets placés : {places} ; tuiles écrites : {len(tuiles)} ({stats['triangles_0']} triangles au "
                   f"niveau 0, {stats['triangles_1']} au niveau 1, {stats['octets'] / 1e6:.1f} Mo)")
    sources_pose = {i.source for i in instances if i.ident in contours}
    place_par = ("bgl" if sources_pose & {"bgl", "xml"} else "correlation" if "ecef" in sources_pose
                 else "non_place")
    fiche = dict(meta)
    fiche.update({"objets": len(scene.objets), "objets_places": places, "place_par": place_par,
                  "placement": sorted(sources_pose), "tuiles": len(tuiles), "masques": len(masques)})
    entete = (f"scène {inv.nom} : « {meta['titre']} » de {meta['auteur']}, version {meta['version']} — {meta['lien']} "
              f"— licence : {meta['licence']} — placement : {place_par}")
    couverture = np.unique(np.concatenate(couverts)) if couverts else np.zeros(0, dtype=np.int64)
    return {"tuiles": tuiles, "masques": masques, "scene": fiche, "rapport": [entete] + rapport,
            "couverture": couverture}


def _ecef_haut(q: np.ndarray, y_haut: bool) -> np.ndarray:
    x = q[:, [0, 2, 1]] * np.array([1.0, -1.0, 1.0]) if y_haut else q
    h = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
    return h[:, [0, 2, 1]] * np.array([1.0, 1.0, -1.0]) if y_haut else h


# --- Scène assemblée --------------------------------------------------------------------------------------------------

def est_scene_assemblee(dossier: Path) -> bool:
    chemin = Path(dossier) / "index.json"
    return chemin.is_file() and bool(_lire_json(chemin).get("scene_assemblee"))


def construire_scene_assemblee(dossier: Path, nom: str, grille: Grille, sortie: Path, journal=print) -> dict:
    """Tuiles d'une scène déjà découpée dans la grille de la zone : contrôlées, recopiées dans sortie/msfs/<scène>/ ;
    emprise de son sol : le terrain et les bâtiments générés y sont retirés. Grille ou somme différente : ErreurScene."""
    index = _lire_json(Path(dossier) / "index.json")
    for cle, attendu in (("taille_tuile", grille.taille), ("n_min", grille.n_min), ("e_min", grille.e_min)):
        if abs(float(index.get(cle, float("nan"))) - attendu) > 0.5:
            raise ErreurScene(f"scène {nom} : {cle} = {index.get(cle)} au lieu de {attendu} : relancer son assemblage")
    inv = inventorier(Path(dossier), nom)
    meta = metadonnees(inv)
    cible = sortie / "msfs" / meta["nom"]
    if cible.exists():
        shutil.rmtree(cible)
    cible.mkdir(parents=True)
    tuiles = []
    octets = 0
    for t in index["tuiles"]:
        i, j = int(t["i"]), int(t["j"])
        n_c, e_c = grille.centre(i, j)
        if abs(float(t["n_c"]) - n_c) > 0.5 or abs(float(t["e_c"]) - e_c) > 0.5:
            raise ErreurScene(f"scène {nom} : tuile {i}_{j} hors de la grille de la zone")
        niveaux = []
        for k, niveau in enumerate(t["niveaux"]):
            source = Path(dossier) / niveau["chemin"]
            if not source.is_file() or _sha256(source) != niveau["sha256"]:
                raise ErreurScene(f"scène {nom} : {niveau['chemin']} absent ou modifié : relancer son assemblage")
            relatif = f"msfs/{meta['nom']}/{i}_{j}_{k}.glb"
            shutil.copyfile(source, sortie / relatif)
            octets += source.stat().st_size
            niveaux.append({"chemin": f"{sortie.name}/{relatif}", "taille": source.stat().st_size,
                            "sha256": niveau["sha256"], "distance_max": float(niveau["distance_max"])})
        tuiles.append({"i": i, "j": j, "n_c": n_c, "e_c": e_c, "source": f"msfs:{meta['nom']}", "niveaux": niveaux})
    e = index["emprise_sol"]
    rectangle = [[float(e["n_min"]), float(e["e_min"])], [float(e["n_min"]), float(e["e_max"])],
                 [float(e["n_max"]), float(e["e_max"])], [float(e["n_max"]), float(e["e_min"])]]
    bilan = index.get("bilan", {})
    rapport = [f"scène {inv.nom} : « {meta['titre']} » de {meta['auteur']}, version {meta['version']} — {meta['lien']} — "
               f"licence : {meta['licence']} — placement : scène assemblée",
               f"  {len(tuiles)} tuiles recopiées, {octets / 1e6:.1f} Mo, {bilan.get('triangles', '?')} triangles ; "
               f"décor généré retiré dans n {e['n_min']:.0f} à {e['n_max']:.0f}, e {e['e_min']:.0f} à {e['e_max']:.0f} m"]
    for ligne in rapport:
        journal(ligne)
    fiche = dict(meta, objets=len(tuiles), objets_places=len(tuiles), place_par="assemblee", placement=["assemblee"],
                 tuiles=len(tuiles), masques=1)
    return {"tuiles": tuiles, "masques": [rectangle], "emprises": [rectangle], "scene": fiche, "rapport": rapport,
            "couverture": np.zeros(0, dtype=np.int64), "dossier": Path(dossier)}


def _triangles_tuile(chemin: Path) -> np.ndarray:
    """Triangles (t, 3, 3) d'une tuile de scène assemblée dans le repère de la tuile (X est, Y haut, Z sud)."""
    doc, tampons = _conteneur(chemin.read_bytes(), None)
    lecture = _Accesseurs(doc, tampons)
    morceaux = []

    def parcourir(k: int, origine: np.ndarray) -> None:
        noeud = doc["nodes"][k]
        if "matrix" in noeud or "rotation" in noeud or "scale" in noeud:
            raise ErreurScene(f"{chemin.name} : nœud {noeud.get('name', k)} tourné ou mis à l'échelle (translation seule attendue)")
        origine = origine + np.asarray(noeud.get("translation", (0.0, 0.0, 0.0)), dtype=float)
        if "mesh" in noeud:
            for prim in doc["meshes"][noeud["mesh"]]["primitives"]:
                sommets = lecture.lire(prim["attributes"]["POSITION"])
                indices = lecture.lire(prim["indices"]).reshape(-1, 3)
                morceaux.append(sommets[indices] + origine)
        for enfant in noeud.get("children", ()):
            parcourir(enfant, origine)

    for racine in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        parcourir(racine, np.zeros(3))
    return np.concatenate(morceaux) if morceaux else np.zeros((0, 3, 3))


def relief_scene(dossier: Path, grille: Grille, seuil: float, pas: float = PAS_RELIEF) -> tuple[float, float, np.ndarray]:
    """Ce que la scène assemblée dresse au-dessus de `seuil` (m au-dessus du ZH), vu de dessus : (n0, e0, masque), masque
    [i, j] vrai si la maille de `pas` m au coin (n0 + i·pas, e0 + j·pas) contient de la matière. Chaque triangle dont un
    sommet dépasse le seuil est échantillonné à moins de `pas` / 2 ; seuls les points au-dessus du seuil marquent."""
    index = _lire_json(Path(dossier) / "index.json")
    e = index["emprise_sol"]
    n0, e0 = float(e["n_min"]), float(e["e_min"])
    masque = np.zeros((math.ceil((float(e["n_max"]) - n0) / pas) + 1, math.ceil((float(e["e_max"]) - e0) / pas) + 1), dtype=bool)
    for t in index["tuiles"]:
        n_c, e_c = grille.centre(int(t["i"]), int(t["j"]))
        for niveau in t["niveaux"][:1]:
            tri = _triangles_tuile(Path(dossier) / niveau["chemin"])
            tri = tri[tri[:, :, 1].max(axis=1) > seuil]
            if not len(tri):
                continue
            aretes = np.max(np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2), axis=1)
            divisions = np.ceil(aretes / (0.5 * pas)).astype(int).clip(1, 256)
            for d in np.unique(divisions):
                a, b = np.meshgrid(np.arange(d + 1), np.arange(d + 1), indexing="ij")
                garde = a + b <= d
                poids = np.column_stack((a[garde], b[garde], d - a[garde] - b[garde])) / d
                lot = tri[divisions == d]
                for debut in range(0, len(lot), 20000):
                    points = np.einsum("pk,tkc->tpc", poids, lot[debut:debut + 20000]).reshape(-1, 3)
                    points = points[points[:, 1] > seuil]
                    i = np.floor((n_c - points[:, 2] - n0) / pas).astype(int)
                    j = np.floor((e_c + points[:, 0] - e0) / pas).astype(int)
                    dans = (i >= 0) & (i < masque.shape[0]) & (j >= 0) & (j < masque.shape[1])
                    masque[i[dans], j[dans]] = True
    return n0, e0, masque


def part_sur_relief(points: np.ndarray, relief: tuple[float, float, np.ndarray], pas: float = PAS_RELIEF,
                    tolerance: float = TOLERANCE_RELIEF) -> float:
    """Part de la ligne `points` (n, e), échantillonnée tous les `pas` m, à moins de `tolerance` m de la matière du relief."""
    n0, e0, masque = relief
    points = np.asarray(points, dtype=float)
    echantillons = [points[:1]]
    for a, b in zip(points[:-1], points[1:]):
        k = max(1, math.ceil(float(np.hypot(*(b - a))) / pas))
        echantillons.append(a + (b - a) * (np.arange(1, k + 1) / k)[:, None])
    points = np.concatenate(echantillons)
    r = math.ceil(tolerance / pas)
    touche = np.zeros(len(points), dtype=bool)
    for di in range(-r, r + 1):
        for dj in range(-r, r + 1):
            if di * di + dj * dj > r * r:
                continue
            i = np.floor((points[:, 0] - n0) / pas).astype(int) + di
            j = np.floor((points[:, 1] - e0) / pas).astype(int) + dj
            dans = (i >= 0) & (i < masque.shape[0]) & (j >= 0) & (j < masque.shape[1])
            touche[dans] |= masque[i[dans], j[dans]]
    return float(touche.mean())


# --- Point d'entrée de l'atelier --------------------------------------------------------------------------------------

def lister_scenes(dossier_scenes: Path) -> list[tuple[str, Path]]:
    """(nom, dossier) des scènes déposées ; une archive posée à la racine devient la scène de son nom."""
    if not dossier_scenes.is_dir():
        return []
    scenes = []
    for f in sorted(dossier_scenes.iterdir()):
        if f.name.startswith((".", "_")):
            continue
        if f.is_dir():
            scenes.append((f.name, f))
        elif f.is_file() and f.suffix.lower() in ARCHIVES:
            scenes.append((f.stem, dossier_scenes / f"_{nom_scene(f.stem)}"))
    return scenes


def codes_cases(n: np.ndarray, e: np.ndarray) -> np.ndarray:
    """Code entier de la case de couverture de chaque point (n, e)."""
    i = np.floor(np.asarray(n, dtype=float) / PAS_COUVERTURE).astype(np.int64)
    j = np.floor(np.asarray(e, dtype=float) / PAS_COUVERTURE).astype(np.int64)
    return i * 10_000_000 + j


def sous_la_scene(n: np.ndarray, e: np.ndarray, couverture: np.ndarray, cases: int = 2) -> np.ndarray:
    """Vrai pour les points couverts par une scène, à `cases` cases près (les triangles sont plus grands qu'une case)."""
    n, e = np.asarray(n, dtype=float), np.asarray(e, dtype=float)
    r = np.zeros(n.shape, dtype=bool)
    if len(couverture) == 0:
        return r
    for a in range(-cases, cases + 1):
        for b in range(-cases, cases + 1):
            r |= np.isin(codes_cases(n + a * PAS_COUVERTURE, e + b * PAS_COUVERTURE), couverture)
    return r


def dans_polygones(n: np.ndarray, e: np.ndarray, polygones) -> np.ndarray:
    """Vrai pour les points (n, e) dans l'un des polygones (k, 2) en (n, e) ; règle du nombre de croisements."""
    n, e = np.asarray(n, dtype=float), np.asarray(e, dtype=float)
    dedans = np.zeros(n.shape, dtype=bool)
    for p in polygones:
        p = np.asarray(p, dtype=float)
        impair = np.zeros(n.shape, dtype=bool)
        for (n1, e1), (n2, e2) in zip(p, np.roll(p, -1, axis=0)):
            if n1 == n2:
                continue
            croise = ((n1 > n) != (n2 > n)) & (e < e1 + (n - n1) * (e2 - e1) / (n2 - n1))
            impair ^= croise
        dedans |= impair
    return dedans


def construire_scenes_msfs(dossier_scenes: Path, plan: PlanCalcul, emprise: dict, taille_tuile: float, n_min: float,
                           e_min: float, zh_ign69: float, sortie: Path, journal=print, mns=None, *,
                           scenes: list[str] | None = None, fabrique_visibilite=None, fabrique_eau=None,
                           exclusions=()) -> dict:
    """Spécification J11c, § 3 : tuiles `sortie/msfs/<scène>/<i>_<j>_<niveau>.glb`, masques, fiches et rapport.
    `scenes` : noms des scènes à traiter (toutes par défaut)."""
    dossier_scenes = Path(dossier_scenes)
    sortie = Path(sortie)
    deposees = lister_scenes(dossier_scenes)
    if scenes:
        voulues = {nom_scene(s) for s in scenes}
        deposees = [(n, d) for n, d in deposees if nom_scene(n) in voulues]
    if not deposees:
        return resultat_vide()
    bornes = _emprise(emprise)
    grille = Grille(float(taille_tuile), float(n_min), float(e_min),
                    max(1, math.ceil((bornes[1] - n_min) / taille_tuile)),
                    max(1, math.ceil((bornes[3] - e_min) / taille_tuile)))
    resultat = {"tuiles": [], "masques": [], "scenes": [], "emprises": [], "rapport": [],
                "couverture": np.zeros(0, dtype=np.int64)}
    for nom, dossier in deposees:
        journal(f"scène MSFS {nom}")
        if est_scene_assemblee(dossier):
            r = construire_scene_assemblee(dossier, nom, grille, sortie, journal)
            for cle in ("tuiles", "masques", "emprises", "rapport"):
                resultat[cle] += r[cle]
            resultat.setdefault("assemblees", []).append({"dossier": r["dossier"], "grille": grille, "emprise": r["emprises"][0]})
            resultat["scenes"].append(r["scene"])
            continue
        if not dossier.exists():                              # archive posée à la racine
            dossier.mkdir(parents=True)
        avertissements = []
        if dossier.name.startswith("_"):
            archive = next(f for f in dossier_scenes.iterdir() if f.is_file() and f.stem == nom
                           and f.suffix.lower() in ARCHIVES)
            a = _extraire_archive(archive, dossier / DOSSIER_EXTRAIT / archive.stem, trouver_7zip())
            avertissements += [a] if a else []
        else:
            avertissements += extraire(dossier, journal)
        inv = inventorier(dossier, nom)
        if not (inv.bgl or inv.xml or inv.gltf):
            meta = metadonnees(inv)
            fiche = dict(meta, objets=0, objets_places=0, place_par="non_place", placement=[], tuiles=0, masques=0)
            resultat["scenes"].append(fiche)
            resultat["rapport"] += [f"scène {nom} : aucun BGL, XML ni glTF trouvé — non placée"] + \
                [f"  avertissement : {a}" for a in avertissements]
            continue
        r = construire_scene(inv, plan, bornes, grille, zh_ign69, sortie, journal, mns,
                             fabrique_visibilite=fabrique_visibilite, fabrique_eau=fabrique_eau,
                             exclusions=exclusions)
        resultat["tuiles"] += r["tuiles"]
        resultat["masques"] += r["masques"]
        resultat["couverture"] = np.union1d(resultat["couverture"], r["couverture"])
        resultat["scenes"].append(r["scene"])
        resultat["rapport"] += r["rapport"][:1] + [f"  avertissement : {a}" for a in avertissements] + r["rapport"][1:]
        for ligne in r["rapport"]:
            journal(ligne)
    return resultat


# --- Ligne de commande ------------------------------------------------------------------------------------------------

def _zone(nom_ou_chemin: str) -> tuple[Path, dict]:
    from pytheas.commun.bibliotheque import chemin_zone
    chemin = Path(nom_ou_chemin)
    if not (chemin.suffix == ".toml" and chemin.is_file()):
        chemin = chemin_zone(nom_ou_chemin)
    if not chemin.is_file():
        raise SystemExit(f"zone introuvable : {chemin}")
    return chemin, tomllib.loads(chemin.read_text(encoding="utf-8-sig"))


def main(arguments: list[str] | None = None) -> int:
    from pytheas.commun.bibliotheque import dossier_paquet
    from pytheas.commun.chemins import RACINE
    analyseur = argparse.ArgumentParser(
        prog="python -m pytheas.outils.decor_msfs",
        description="Scènes Microsoft Flight Simulator déposées dans modeles_tiers/decor_msfs/<nom>/ : inventaire et "
                    "import en tuiles du décor 3D de la zone (paquet/decor3d/msfs/). Relancer ensuite "
                    "« python -m pytheas.outils.construire_zone --zone <zone> --parties decor » pour l'index.")
    analyseur.add_argument("--zone", required=True, help="nom de la zone (zones/<zone>) ou zone.toml")
    analyseur.add_argument("--scene", action="append", help="scène à traiter (répétable ; toutes par défaut)")
    analyseur.add_argument("--rapport", action="store_true", help="afficher le rapport complet")
    analyseur.add_argument("--inventaire", action="store_true", help="inventaire seul (décompresse, n'importe rien)")
    analyseur.add_argument("--depot", type=Path, default=None, help="dossier des scènes (défaut : "
                                                                    "modeles_tiers/decor_msfs)")
    args = analyseur.parse_args(arguments)
    chemin, brut = _zone(args.zone)
    depot = args.depot or RACINE / "modeles_tiers" / "decor_msfs"
    if args.inventaire:
        scenes = lister_scenes(depot)
        if not scenes:
            print(f"aucune scène MSFS déposée dans {depot}")
            return 0
        for nom, dossier in scenes:
            if args.scene and nom_scene(nom) not in {nom_scene(s) for s in args.scene}:
                continue
            if dossier.is_dir() and not dossier.name.startswith("_"):
                for a in extraire(dossier):
                    print(f"  avertissement : {a}")
            if not dossier.is_dir():
                print(f"scène {nom} : archive à la racine (décompressée à l'import)")
                continue
            inv = inventorier(dossier, nom)
            meta = metadonnees(inv)
            print(f"scène {nom} : « {meta['titre']} » de {meta['auteur']}, version {meta['version']}")
            for p in inv.paquets:
                print(f"  paquet {p.racine.relative_to(dossier)} : {p.titre} ({p.genre}, {p.createur}, {p.version}) ; "
                      f"layout.json : {p.fichiers_layout} fichiers, {p.absents_layout} absents")
            print(f"  BGL {len(inv.bgl)}, XML {len(inv.xml)}, glTF {len(inv.gltf)}, textures {inv.textures}")
        return 0
    emprise = brut["emprise"]
    decor = brut.get("decor", {})
    taille = float(decor.get("taille_tuile", 2000.0))
    plan = PlanCalcul(float(brut["centre"]["lat"]), float(brut["centre"]["lon"]))
    zh = float(brut["verticale"]["zh_ign69"])
    sortie = dossier_paquet(chemin) / "decor3d"
    lignes: list[str] = []
    r = construire_scenes_msfs(depot, plan, emprise, taille, float(emprise["n_min"]), float(emprise["e_min"]), zh,
                               sortie, journal=lignes.append, mns=None, scenes=args.scene)
    if not r["scenes"]:
        print(f"{r['rapport'][0]} ({depot})")
        return 0
    (sortie / "msfs").mkdir(parents=True, exist_ok=True)
    (sortie / "msfs" / "rapport.txt").write_text("\n".join(r["rapport"]) + "\n", encoding="utf-8", newline="\n")
    r.pop("couverture", None)
    (sortie / "msfs" / "resultat.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n",
                                                   encoding="utf-8", newline="\n")
    print("\n".join(r["rapport"] if args.rapport else [l for l in r["rapport"] if l.startswith("scène")
                                                       or "avertissement" in l or "aucune" in l]))
    print(f"{len(r['tuiles'])} tuile(s), {len(r['masques'])} masque(s) ; rapport : {sortie / 'msfs' / 'rapport.txt'}"
          " ; sans MNS ici : relancer construire_zone --parties decor pour le recalage et l'index")
    return 0


if __name__ == "__main__":
    sys.exit(main())
