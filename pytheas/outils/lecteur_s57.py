# ETDEL © 2026 — lecteur de cellules ENC S-57 (.000) : objets, attributs et géométrie en latitude et longitude
"""Lecture d'une cellule ENC au format OHI S-57 éd. 3.1 (partie 3 : structure de données ; encapsulation ISO/IEC 8211,
annexe A), celle d'une zone (livrée par le projet Monde) ou toute ENC ouverte posée dans un dossier de cartes.
Bibliothèque standard seulement ; les définitions de champs viennent du DDR de chaque fichier (`pytheas.outils.iso8211`).

Ce qui est lu :
- DSID (nom, édition, mise à jour, date, usage, commentaire), DSSI (structure), DSPM (COMF, SOMF, échelle de
  compilation, référentiels) ;
- vecteurs : nœuds isolés (RCNM 110 : SG2D, ou SG3D pour les sondes), nœuds connectés (120), arêtes (130 : VRPT vers
  les nœuds de début et de fin, TOPI 1 et 2 ; à défaut de TOPI, l'ordre des pointeurs ; SG2D des points
  intermédiaires) ; les faces (140, topologie complète) ne servent pas : les surfaces se lisent par leurs arêtes ;
- objets : FRID (primitive, groupe, classe), FOID (LNAM), ATTF (attributs, texte ISO 8859-1), FFPT (objets liés),
  FSPT (pointeurs vers la géométrie : orientation ORNT 1 directe, 2 inverse, 255 sans objet ; usage USAG 1 contour
  extérieur, 2 intérieur, 3 extérieur tronqué par la limite des données ; masque MASK 1 : arête à ne pas tracer).

Géométrie rendue :
- point : liste de (lat, lon) ou de (lat, lon, sonde) ;
- ligne : polylignes (arêtes consécutives raccordées), avec pour chaque arête son masque ;
- surface : anneaux fermés (premier point non répété), chacun avec son usage ; les arêtes d'un anneau se suivent
  dans FSPT (S-57 partie 3 § 4.7.3) ; si elles ne se suivent pas, l'anneau est refait en raccordant les extrémités.

Non traités (signalés dans `avertissements`) : fichiers de mise à jour (.001…), champs nationaux NATF (niveau
lexical 2, UCS-2), primitives sans géométrie (méta-objets « collection »), coordonnées en projection (COUN ≠ 1).
Un champ illisible est ignoré et signalé, sans arrêter la lecture.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from pytheas.outils.catalogue_s57 import ATTRIBUTS, CLASSES
from pytheas.outils.iso8211 import FT, ErreurISO8211, _decouper, _lire_definition

RCNM_NOEUD_ISOLE, RCNM_NOEUD_CONNECTE, RCNM_ARETE, RCNM_FACE = 110, 120, 130, 140
PRIMITIVES = {1: "point", 2: "ligne", 3: "surface", 255: "aucune"}


class ErreurS57(ValueError):
    """Fichier qui n'est pas une cellule S-57 lisible."""


@dataclass
class ObjetS57:
    """Objet d'une cellule : classe (acronyme), primitive (1, 2, 3, 255), groupe (1 peau de la Terre, 2 autres),
    attributs (acronyme → texte), identifiant (AGEN, FIDN, FIDS), objets liés (identifiants) et géométrie."""

    classe: str
    code: int
    primitive: int
    groupe: int
    attributs: dict[str, str]
    identifiant: tuple[int, int, int]
    points: list[tuple[float, ...]] = field(default_factory=list)            # (lat, lon[, sonde])
    lignes: list[list[tuple[float, float]]] = field(default_factory=list)    # polylignes
    lignes_masques: list[list[bool]] = field(default_factory=list)          # par segment de chaque polyligne
    anneaux: list[list[tuple[float, float]]] = field(default_factory=list)  # fermés implicitement
    usages: list[int] = field(default_factory=list)                          # usage de chaque anneau
    anneaux_masques: list[list[bool]] = field(default_factory=list)         # par côté de chaque anneau
    lies: list[tuple[int, int, int]] = field(default_factory=list)          # FFPT : identifiants des objets liés

    def attribut(self, acronyme: str, defaut: str = "") -> str:
        return self.attributs.get(acronyme, defaut)

    def nombre(self, acronyme: str) -> float | None:
        """Attribut numérique (« 12.5 ») ; None s'il est absent ou illisible."""
        try:
            return float(self.attributs[acronyme])
        except (KeyError, ValueError):
            return None


@dataclass
class CelluleS57:
    nom: str
    edition: str
    mise_a_jour: str
    date: str
    usage: int
    commentaire: str
    echelle: int
    comf: int
    somf: int
    objets: list[ObjetS57]
    avertissements: list[str] = field(default_factory=list)

    def par_identifiant(self) -> dict[tuple[int, int, int], ObjetS57]:
        return {o.identifiant: o for o in self.objets}

    def emprise(self) -> tuple[float, float, float, float] | None:
        """(lat_min, lon_min, lat_max, lon_max) de tous les points, anneaux et lignes ; None si vide."""
        lats, lons = [], []
        for objet in self.objets:
            for p in objet.points:
                lats.append(p[0])
                lons.append(p[1])
            for groupe in (objet.lignes, objet.anneaux):
                for suite in groupe:
                    lats.extend(p[0] for p in suite)
                    lons.extend(p[1] for p in suite)
        if not lats:
            return None
        return min(lats), min(lons), max(lats), max(lons)

    def compter(self) -> dict[str, int]:
        compte: dict[str, int] = {}
        for objet in self.objets:
            compte[objet.classe] = compte.get(objet.classe, 0) + 1
        return dict(sorted(compte.items()))


def _nom_vecteur(octets: bytes) -> tuple[int, int]:
    """NAME (B(40)) : RCNM sur un octet, RCID sur quatre (petit-boutiste)."""
    return octets[0], int.from_bytes(octets[1:5], "little")


def _lnam(octets: bytes) -> tuple[int, int, int]:
    """LNAM (B(64)) : AGEN (2 octets), FIDN (4), FIDS (2)."""
    return (int.from_bytes(octets[0:2], "little"), int.from_bytes(octets[2:6], "little"),
            int.from_bytes(octets[6:8], "little"))


def lire_octets(octets: bytes, nom: str = "") -> CelluleS57:
    """Cellule S-57 (contenu d'un fichier .000) → CelluleS57 ; ErreurS57 si le fichier n'est pas lisible."""
    if len(octets) < 24:
        raise ErreurS57(f"{nom or 'cellule'} : fichier trop court")
    avertissements: list[str] = []
    try:
        guide, champs, position = _decouper(octets, 0)
    except (ErreurISO8211, ValueError, IndexError) as panne:
        raise ErreurS57(f"{nom or 'cellule'} : DDR illisible ({panne})") from panne
    if guide[6] != "L":
        raise ErreurS57(f"{nom or 'cellule'} : le premier enregistrement n'est pas un DDR")
    definitions = {}
    for etiquette, donnees in champs:
        try:
            definitions[etiquette] = _lire_definition(etiquette, donnees)
        except (ErreurISO8211, ValueError, IndexError):
            avertissements.append(f"définition du champ {etiquette} illisible")
    ignores: set[str] = set()

    def decoder(etiquette: str, donnees: bytes) -> list[dict] | None:
        definition = definitions.get(etiquette)
        if definition is None:
            ignores.add(etiquette)
            return None
        try:
            return definition.decoder(donnees)
        except (ErreurISO8211, ValueError, IndexError, UnicodeDecodeError):
            ignores.add(etiquette)
            return None

    dsid: dict = {}
    dspm: dict = {}
    noeuds: dict[tuple[int, int], list[tuple[float, ...]]] = {}
    aretes: dict[int, tuple[tuple[int, int] | None, tuple[int, int] | None, list[tuple[float, float]]]] = {}
    bruts: list[dict[str, list[dict]]] = []
    comf, somf = 10_000_000, 10
    while position < len(octets):
        if octets[position:position + 1] in (b"", bytes([FT])) or position + 24 > len(octets):
            break
        try:
            _, champs, position = _decouper(octets, position)
        except (ErreurISO8211, ValueError, IndexError) as panne:
            avertissements.append(f"enregistrement illisible à l'octet {position} ({panne}) : lecture arrêtée")
            break
        enregistrement: dict[str, list[dict]] = {}
        for etiquette, donnees in champs:
            if etiquette in ("0001", "NATF"):
                if etiquette == "NATF":
                    ignores.add("NATF")
                continue
            lignes = decoder(etiquette, donnees)
            if lignes is not None:
                enregistrement[etiquette] = lignes
        if "DSID" in enregistrement:
            dsid = enregistrement["DSID"][0]
        elif "DSPM" in enregistrement:
            dspm = enregistrement["DSPM"][0]
            comf = int(dspm.get("COMF") or comf)
            somf = int(dspm.get("SOMF") or somf)
            if int(dspm.get("COUN") or 1) != 1:
                avertissements.append("coordonnées en projection (DSPM.COUN ≠ 1) : non traitées")
        elif "VRID" in enregistrement:
            vrid = enregistrement["VRID"][0]
            rcnm, rcid = int(vrid["RCNM"]), int(vrid["RCID"])
            if int(vrid.get("RUIN", 1)) != 1:
                continue
            if rcnm == RCNM_ARETE:
                debut = fin = None
                pointeurs = enregistrement.get("VRPT", [])
                for rang, pointeur in enumerate(pointeurs):
                    topi = int(pointeur.get("TOPI", 255))
                    nom_noeud = _nom_vecteur(pointeur["NAME"])
                    if topi == 1 or (topi not in (1, 2) and rang == 0):
                        debut = nom_noeud
                    elif topi == 2 or (topi not in (1, 2) and rang == 1):
                        fin = nom_noeud
                points = [(p["YCOO"] / comf, p["XCOO"] / comf) for p in enregistrement.get("SG2D", [])]
                aretes[rcid] = (debut, fin, points)
            elif rcnm in (RCNM_NOEUD_ISOLE, RCNM_NOEUD_CONNECTE):
                if "SG3D" in enregistrement:
                    noeuds[(rcnm, rcid)] = [(p["YCOO"] / comf, p["XCOO"] / comf, p["VE3D"] / somf)
                                            for p in enregistrement["SG3D"]]
                elif "SG2D" in enregistrement:
                    noeuds[(rcnm, rcid)] = [(p["YCOO"] / comf, p["XCOO"] / comf) for p in enregistrement["SG2D"]]
        elif "FRID" in enregistrement:
            bruts.append(enregistrement)
    if not dsid:
        raise ErreurS57(f"{nom or 'cellule'} : aucun enregistrement DSID (ce n'est pas une cellule S-57)")
    if int(dsid.get("UPDN") or 0) != 0 or str(dsid.get("DSNM", "")).upper()[-3:] not in ("000", ""):
        avertissements.append("fichier de mise à jour : non appliqué (seule la cellule de base .000 est lue)")
    if ignores:
        avertissements.append("champs ignorés : " + ", ".join(sorted(ignores)))

    def points_arete(rcid: int, sens: int) -> list[tuple[float, float]]:
        debut, fin, milieu = aretes[rcid]
        tete = [noeuds[debut][0][:2]] if debut in noeuds else []
        queue = [noeuds[fin][0][:2]] if fin in noeuds else []
        points = tete + milieu + queue
        return points[::-1] if sens == 2 else points

    objets: list[ObjetS57] = []
    for enregistrement in bruts:
        frid = enregistrement["FRID"][0]
        if int(frid.get("RUIN", 1)) != 1:
            continue
        code = int(frid["OBJL"])
        foid = (enregistrement.get("FOID") or [{}])[0]
        identifiant = (int(foid.get("AGEN", 0)), int(foid.get("FIDN", 0)), int(foid.get("FIDS", 0)))
        attributs = {}
        for attribut in enregistrement.get("ATTF", []):
            acronyme = ATTRIBUTS.get(int(attribut["ATTL"]), (str(attribut["ATTL"]), "S"))[0]
            attributs[acronyme] = str(attribut.get("ATVL", "")).strip()
        objet = ObjetS57(CLASSES.get(code, str(code)), code, int(frid["PRIM"]), int(frid.get("GRUP", 2)), attributs,
                         identifiant, lies=[_lnam(p["LNAM"]) for p in enregistrement.get("FFPT", [])])
        pointeurs = enregistrement.get("FSPT", [])
        try:
            if objet.primitive == 1:
                for pointeur in pointeurs:
                    objet.points.extend(noeuds.get(_nom_vecteur(pointeur["NAME"]), []))
            elif objet.primitive == 2:
                _assembler_lignes(objet, pointeurs, points_arete)
            elif objet.primitive == 3:
                _assembler_anneaux(objet, pointeurs, points_arete)
        except KeyError as panne:
            avertissements.append(f"{objet.classe} {identifiant[1]} : vecteur absent ({panne})")
            continue
        objets.append(objet)
    return CelluleS57(
        nom=Path(str(dsid.get("DSNM", nom or ""))).stem or nom, edition=str(dsid.get("EDTN", "")),
        mise_a_jour=str(dsid.get("UPDN", "")), date=str(dsid.get("ISDT", "")), usage=int(dsid.get("INTU") or 0),
        commentaire=str(dsid.get("COMT", "")), echelle=int(dspm.get("CSCL") or 0), comf=comf, somf=somf,
        objets=objets, avertissements=avertissements)


def _assembler_lignes(objet: ObjetS57, pointeurs: list[dict], points_arete) -> None:
    for pointeur in pointeurs:
        rcnm, rcid = _nom_vecteur(pointeur["NAME"])
        if rcnm != RCNM_ARETE:
            continue
        points = points_arete(rcid, int(pointeur.get("ORNT", 1)))
        if len(points) < 2:
            continue
        masque = int(pointeur.get("MASK", 255)) == 1
        if objet.lignes and objet.lignes[-1][-1] == points[0]:
            objet.lignes[-1].extend(points[1:])
            objet.lignes_masques[-1].extend([masque] * (len(points) - 1))
        else:
            objet.lignes.append(list(points))
            objet.lignes_masques.append([masque] * (len(points) - 1))


def _assembler_anneaux(objet: ObjetS57, pointeurs: list[dict], points_arete) -> None:
    """Anneaux d'une surface : arêtes consécutives raccordées ; un anneau se ferme quand il revient à son départ."""
    morceaux = []                                   # (points, usage, masque)
    for pointeur in pointeurs:
        rcnm, rcid = _nom_vecteur(pointeur["NAME"])
        if rcnm != RCNM_ARETE:
            continue
        points = points_arete(rcid, int(pointeur.get("ORNT", 1)))
        if len(points) >= 2:
            morceaux.append((points, int(pointeur.get("USAG", 1)), int(pointeur.get("MASK", 255)) == 1))
    courant: list = []
    masques: list[bool] = []
    usage = 1
    restants = []
    for points, usage_arete, masque in morceaux:
        if not courant:
            courant, masques, usage = list(points), [masque] * (len(points) - 1), usage_arete
        elif courant[-1] == points[0]:
            courant.extend(points[1:])
            masques.extend([masque] * (len(points) - 1))
        else:
            restants.append((courant, masques, usage))
            courant, masques, usage = list(points), [masque] * (len(points) - 1), usage_arete
        if len(courant) > 2 and courant[0] == courant[-1]:
            _ajouter_anneau(objet, courant, masques, usage)
            courant, masques = [], []
    if courant:
        restants.append((courant, masques, usage))
    # Morceaux qui ne se suivent pas dans FSPT : raccordés par leurs extrémités.
    while restants:
        chaine, masques, usage = restants.pop(0)
        progres = True
        while progres and not (len(chaine) > 2 and chaine[0] == chaine[-1]):
            progres = False
            for k, (autre, autres_masques, _) in enumerate(restants):
                if autre[0] == chaine[-1]:
                    chaine, masques = chaine + autre[1:], masques + autres_masques
                elif autre[-1] == chaine[-1]:
                    chaine, masques = chaine + autre[::-1][1:], masques + autres_masques[::-1]
                else:
                    continue
                restants.pop(k)
                progres = True
                break
        if len(chaine) > 2:
            if chaine[0] != chaine[-1]:
                chaine = chaine + [chaine[0]]
                masques = masques + [True]
            _ajouter_anneau(objet, chaine, masques, usage)


def _ajouter_anneau(objet: ObjetS57, points: list, masques: list[bool], usage: int) -> None:
    objet.anneaux.append(points[:-1])
    objet.anneaux_masques.append(masques)
    objet.usages.append(usage)


def lire(chemin: str | Path) -> CelluleS57:
    """Cellule S-57 d'un fichier .000."""
    chemin = Path(chemin)
    return lire_octets(chemin.read_bytes(), chemin.stem)


def chercher_cellules(dossier: str | Path) -> list[Path]:
    """Cellules de base (.000) d'un dossier et de ses sous-dossiers (ENC_ROOT d'un échange S-57 compris), triées."""
    dossier = Path(dossier)
    if not dossier.is_dir():
        return []
    return sorted(p for p in dossier.rglob("*") if p.is_file() and p.suffix == ".000")
