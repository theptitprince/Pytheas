# ETDEL © 2026 — constructions posées sur le terrain (0.25.0) : liste de pose de la zone et bibliothèque 3D, vers objets3d/ du paquet
"""Terrain et constructions séparés (décision d'ETDEL, 07/11/2026), assemblés au chargement : modifier un amer ne touche ni aux
tuiles du décor ni au reste du port, et seuls ces fichiers changent sur les autres PC.

- Bibliothèque 3D : `modeles_tiers/batiments/<modele>/<modele>.glb`, hors dépôt, un fichier par modèle, réutilisable d'une zone à
  l'autre (X est vrai, Y haut, Z sud vrai, origine au pied du modèle).
- Liste de pose : `zones/<zone>/objets.toml`, une entrée par objet :

    [[objet]]
    nom = "Capitainerie"             # libre (journaux) ; défaut : le modèle
    modele = "capitainerie_calais"
    lat = 50.971996                  # WGS84, origine du modèle
    lon = 1.851131
    altitude = 6.80                  # m IGN69 de l'origine du modèle
    cap = 0.0                        # degrés vrais, facultatif : rotation du modèle, 0 = tel qu'il est dans son fichier
    echelle = 1.0                    # facultatif
    distance_max = 30000.0           # facultatif (m) : au-delà du navire, l'objet n'est pas posé

- Sortie : `paquet/objets3d/index.json` (rôle publié `objets3d`) et les modèles employés, recopiés pour partir avec le paquet.
  Y au-dessus du ZH de la zone, n et e dans le plan de calcul, comme les tuiles.

    python -m pytheas.outils.construire_zone --zone pas_de_calais --parties objets
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import tomllib
from dataclasses import dataclass
from pathlib import Path

from pytheas.commun.geo import PlanCalcul
from pytheas.commun.zone import ROLE_OBJETS3D

DOSSIER_BIBLIOTHEQUE = Path(__file__).resolve().parents[2] / "modeles_tiers" / "batiments"
FICHIER_LISTE = "objets.toml"
DOSSIER_PAQUET = "objets3d"
DISTANCE_MAX_DEFAUT = 30000.0       # m, ESTIME : un amer de 40 m reste à peine un point à cette distance, de la passerelle


class ErreurObjets(ValueError):
    """Liste de pose incorrecte ou modèle absent de la bibliothèque."""


@dataclass(frozen=True)
class ObjetPose:
    nom: str
    modele: str
    lat: float
    lon: float
    altitude: float
    cap: float = 0.0
    echelle: float = 1.0
    distance_max: float = DISTANCE_MAX_DEFAUT


def _sha256(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def _nombre(entree: dict, cle: str, ou: str, defaut: float | None = None) -> float:
    if cle not in entree:
        if defaut is None:
            raise ErreurObjets(f"{ou} : « {cle} » manque")
        return defaut
    valeur = entree[cle]
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        raise ErreurObjets(f"{ou} : « {cle} » doit être un nombre (reçu {valeur!r})")
    return float(valeur)


def lire_liste(chemin_liste: Path) -> list[ObjetPose]:
    """Objets de la liste de pose ; message clair à la moindre erreur : c'est un fichier écrit à la main."""
    try:
        brut = tomllib.loads(chemin_liste.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as panne:
        raise ErreurObjets(f"{chemin_liste} : illisible ({panne})") from panne
    objets = []
    for k, entree in enumerate(brut.get("objet", []), 1):
        modele = entree.get("modele")
        ou = f"{chemin_liste.name}, objet {k}" + (f" ({entree['nom']})" if "nom" in entree else "")
        if not isinstance(modele, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", modele):
            raise ErreurObjets(f"{ou} : « modele » attendu, lettres, chiffres, - et _ (reçu {modele!r})")
        objet = ObjetPose(nom=str(entree.get("nom", modele)), modele=modele, lat=_nombre(entree, "lat", ou), lon=_nombre(entree, "lon", ou),
                          altitude=_nombre(entree, "altitude", ou), cap=_nombre(entree, "cap", ou, 0.0),
                          echelle=_nombre(entree, "echelle", ou, 1.0), distance_max=_nombre(entree, "distance_max", ou, DISTANCE_MAX_DEFAUT))
        if not (-90.0 <= objet.lat <= 90.0 and -180.0 <= objet.lon <= 180.0):
            raise ErreurObjets(f"{ou} : position hors de WGS84 ({objet.lat}, {objet.lon})")
        if objet.echelle <= 0.0 or objet.distance_max <= 0.0:
            raise ErreurObjets(f"{ou} : « echelle » et « distance_max » doivent être positives")
        objets.append(objet)
    return objets


def signature(chemin_zone: Path, bibliotheque: Path | None = None) -> list:
    """Entrées de la partie : la liste de pose et chaque modèle employé. Un modèle absent ne casse pas la signature : `construire` le dira."""
    bibliotheque = bibliotheque or DOSSIER_BIBLIOTHEQUE
    liste = chemin_zone.parent / FICHIER_LISTE
    if not liste.is_file():
        return []
    morceaux: list = [_sha256(liste)]
    try:
        noms = sorted({o.modele for o in lire_liste(liste)})
    except ErreurObjets:
        return morceaux
    for nom in noms:
        fichier = bibliotheque / nom / f"{nom}.glb"
        morceaux.append([nom, _sha256(fichier) if fichier.is_file() else "absent"])
    return morceaux


def construire(brut: dict, chemin_zone: Path, paquet: Path, bibliotheque: Path | None = None, journal=print) -> list[dict]:
    """Écrit `objets3d/` du paquet ; rend les fichiers à publier. Sans liste de pose : dossier retiré, rien à publier."""
    bibliotheque = bibliotheque or DOSSIER_BIBLIOTHEQUE
    sortie = paquet / DOSSIER_PAQUET
    liste = chemin_zone.parent / FICHIER_LISTE
    if not liste.is_file():
        if sortie.is_dir():
            shutil.rmtree(sortie)
        return []
    objets = lire_liste(liste)
    plan = PlanCalcul(float(brut["centre"]["lat"]), float(brut["centre"]["lon"]))
    zh_ign69 = float(brut.get("verticale", {}).get("zh_ign69", 0.0))
    sortie.mkdir(parents=True, exist_ok=True)
    modeles = {}
    for nom in sorted({o.modele for o in objets}):
        source = bibliotheque / nom / f"{nom}.glb"
        if not source.is_file():
            raise ErreurObjets(f"{liste.name} : modèle « {nom} » absent de la bibliothèque 3D ({source})")
        cible = sortie / f"{nom}.glb"
        shutil.copyfile(source, cible)
        modeles[nom] = {"chemin": f"{DOSSIER_PAQUET}/{nom}.glb", "taille": cible.stat().st_size, "sha256": _sha256(cible)}
    for ancien in sortie.glob("*.glb"):
        if ancien.stem not in modeles:
            ancien.unlink()
    entrees = []
    for o in objets:
        n, e = plan.vers_plan(o.lat, o.lon)
        entrees.append({"nom": o.nom, "modele": o.modele, "n": round(float(n), 3), "e": round(float(e), 3),
                        "y": round(o.altitude - zh_ign69, 3),
                        # Godot : rotation.y = −ψ_g (docs/00 § 4.7), le modèle ayant le nord vrai au cap 0.
                        "rotation_y": round(-float(plan.cap_grille(o.cap, o.lat, o.lon)), 4),
                        "echelle": o.echelle, "distance_max": o.distance_max})
    index = {"format": 1, "zone": chemin_zone.absolute().parent.name, "reference_verticale": f"ZH ({zh_ign69:.3f} m IGN69)",
             "modeles": modeles, "objets": entrees}
    (sortie / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    journal(f"Objets posés : {len(entrees)}, modèles : {len(modeles)}")
    return [{"chemin": f"{DOSSIER_PAQUET}/index.json", "role": ROLE_OBJETS3D, "titre": "Constructions de la zone", "echelle": 0}]
