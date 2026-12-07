# ETDEL © 2026 — cellule S-57 → données de rendu de la carte marine du poste instructeur et de Phileas ECDIS (JSON, plan de la zone)
"""Conversion d'une cellule ENC S-57 lue par `pytheas.outils.lecteur_s57` en données de rendu pour Godot : Python
calcule (projection dans le plan de calcul de la zone, triangulation des aplats, classement des objets, textes des
feux et des sondes), Godot affiche (`Phileas/socle/carte_s57/carte_s57.gd`, commun au poste instructeur et à Phileas
ECDIS : palettes Day Bright, Dusk et Night de la S-52, traits fins, symboles à taille constante).

Choix du lecteur en Python plutôt qu'en GDScript (J11) : l'encodage ISO 8211 et la structure S-57 sont déjà écrits
en Python (`iso8211`, `lecteur_s57`), la cellule est lue une fois et convertie (cache par empreinte), la
triangulation des surfaces à trous (`pytheas.outils.triangulation`) et la topologie chaîne-nœud restent du calcul ; le
poste reçoit des sommets et des triangles prêts à dessiner, par le paquet de la zone ou par le réseau.

Format (JSON, version FORMAT_RENDU ; positions en m dans le plan de calcul de la zone, n vers le Nord grille, e vers
l'Est, arrondies au décimètre ; listes plates pour la taille du fichier) :
    format, cellule, titre, edition, date, echelle (CSCL), usage (INTU), zone (nom), centre {lat, lon},
    emprise {n_min, n_max, e_min, e_max}, mentions (M_NPUB INFORM, attributions), avertissements (lecteur),
    surfaces : [{c: classe, s: [n, e, …] sommets, t: [i, j, k, …] triangles, a: attributs utiles}],
    contours : [{c: classe, p: [n, e, …] polyligne, a}] (bords à tracer des surfaces : arêtes non masquées),
    lignes   : [{c, p, a}] (objets linéaires),
    points   : [{c, n, e, a, k: symbole, x: texte}] (balisage, feux, amers, ouvrages ponctuels…),
    sondes   : [n, e, z, …] (m au zéro hydrographique ; z < 0 : hauteur découvrante).
Attributs gardés (`ATTRIBUTS_UTILES`) : profondeurs, noms, couleurs, formes, catégories, secteurs et caractères des
feux, voyants, SCAMIN (J11c), et ce que lisent Chart Query et le contrôle de la route de Phileas ECDIS (J18) ; le
reste de la cellule n'est pas transmis.

J11c (0.21.0), niveaux de détail pour un rendu fluide des grandes zones (ajouts compatibles, même FORMAT_RENDU) :
    lod : tolérances (m) des niveaux de détail, croissantes (TOLERANCES_LOD) ;
    contours[].g, lignes[].g : la polyligne simplifiée (Douglas-Peucker) à chaque tolérance de lod, tant qu'elle perd
        des sommets (liste plus courte que lod : les niveaux suivants reprennent le dernier) ;
    scamin_sondes : SCAMIN des sondes de la cellule (le plus grand de ses objets SOUNDG ; 0 : aucun).
Le poste choisit le niveau dont la tolérance reste sous un demi-pixel à l'échelle d'affichage.

Symboles (k) : famille de la marque d'après la classe, sa forme (BOYSHP, BCNSHP) et sa catégorie, que Godot dessine ;
texte (x) : nom (OBJNAM) d'une marque, caractère abrégé d'un feu (« Fl(2)R.6s12m17M », ordre de la symbologie S-52 :
caractère, groupe, couleur, période, hauteur, portée).

Commande (§ 7.16 : la carte marine de l'instructeur se refait depuis les cellules du paquet) :

    python -m pytheas.outils.rendu_s57 --zone essai

rend chaque cellule de `paquet/ecdis/ENC_ROOT` qui recoupe la zone en `paquet/carte/rendu_s57/<cellule>.json` (rôle
publié `carte_s57`, les anciens rendus retirés) et tient à jour `paquet/empreinte.toml` (fichiers publiés, taille et
SHA-256 de chaque fichier, empreinte globale), que le serveur publie aux postes au chargement de la zone.

Zone livrée par le projet Monde (0.28.0, § 7.12.1 ; pas d'empreinte.toml) : le chargement de la zone rend les cellules
de `ecdis/ENC_ROOT` dans le plan de la zone (Lambert Manche), en `carte/rendu_s57/<cellule>.json`, refaits quand la
cellule ou le code du rendu change (`rendre_monde`) ; la commande ci-dessus ne fait alors que charger la zone.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tomllib
from pathlib import Path

import numpy as np

from pytheas.commun.geo import PlanMonde
from pytheas.outils.lecteur_s57 import CelluleS57, ObjetS57, chercher_cellules, lire
from pytheas.outils.triangulation import trianguler

FORMAT_RENDU = 1
DECIMALES = 1                       # m : positions au décimètre (la carte la plus fine, 1:4 000, en montre 0,025 mm)
ATTRIBUTS_UTILES = ("DRVAL1", "DRVAL2", "VALDCO", "VALSOU", "OBJNAM", "COLOUR", "COLPAT", "BOYSHP", "BCNSHP",
                    "CATLAM", "CATCAM", "CATSPM", "CATLMK", "CATMOR", "CATSLC", "CATLIT", "LITCHR", "SIGGRP",
                    "SIGPER", "HEIGHT", "VALNMR", "SECTR1", "SECTR2", "ORIENT", "TOPSHP", "FUNCTN", "CONVIS",
                    "RESTRN", "CATREA", "INFORM", "CATTRK", "WATLEV", "CATOBS", "CATWRK", "NOBJNM", "STATUS",
                    "SCAMIN",
                    # J18 : Chart Query et contrôle de la route de Phileas ECDIS (hauteurs libres, qualité et
                    # exposition des sondes, nature du fond, visibilité des feux, dates, CATZOC).
                    "VERCLR", "VERCCL", "ELEVAT", "NATSUR", "QUASOU", "EXPSOU", "TECSOU", "LITVIS", "EXCLIT",
                    "DATSTA", "DATEND", "SORDAT", "CATZOC")
# J11c : tolérances des niveaux de détail des traits (m), du plus fin au plus grossier (rapport 4 ; ESTIME, choix
# d'affichage : un demi-pixel de 0,28 mm vaut 2 m au 1:14 000 et 128 m au 1:900 000).
TOLERANCES_LOD = (2.0, 8.0, 32.0, 128.0)
# Classes dont le bord est tracé (traits fins, tirets pour les limites réglementaires) ; les autres surfaces sont
# des aplats seuls (DEPARE : isobathes DEPCNT ; LNDARE : trait de côte COALNE).
BORDS_TRACES = {"DRGARE", "RESARE", "DMPGRD", "ISTZNE", "TSEZNE", "TSSLPT", "ACHARE", "FAIRWY", "CTNARE", "LOKBSN",
                "BUISGL", "SLCONS", "MORFAC", "PONTON", "BERTHS", "UNSARE", "CBLARE", "PIPARE", "HRBARE", "DOCARE",
                "SILTNK", "OBSTRN", "PRCARE", "CTSARE", "MIPARE", "SPLARE", "SEAARE", "FSHZNE", "TWRTPT", "DWRTPT",
                "PRDARE", "OFSPLF", "HULKES", "CAUSWY", "DRYDOC", "FLODOC", "GATCON", "DAMCON", "WEDKLP"}
META = {"M_COVR", "M_NPUB", "M_NSYS", "M_QUAL", "M_ACCY", "M_CSCL", "M_HOPA", "M_PROD", "M_SDAT", "M_SREL", "M_UNIT",
        "M_VDAT", "C_AGGR", "C_ASSO", "C_STAC"}
LETTRES = {"1": "W", "3": "R", "4": "G", "6": "Y"}
RYTHMES = {"1": "F", "2": "Fl", "3": "LFl", "4": "Q", "5": "VQ", "6": "UQ", "7": "Iso", "8": "Oc", "9": "IQ",
           "10": "IVQ", "11": "IUQ", "12": "Mo", "25": "Q+LFl", "26": "VQ+LFl", "27": "UQ+LFl", "28": "Al"}
FAMILLES_BOUEES = {"BOYLAT": "laterale", "BOYCAR": "cardinale", "BOYSAW": "eaux_saines", "BOYSPP": "speciale",
                   "BOYISD": "danger_isole", "BOYINB": "speciale"}
FAMILLES_BALISES = {"BCNLAT": "laterale", "BCNCAR": "cardinale", "BCNSAW": "eaux_saines", "BCNSPP": "speciale",
                    "BCNISD": "danger_isole"}
FORMES_BOUEES = {"1": "conique", "2": "cylindrique", "3": "spherique", "4": "charpente", "5": "espar", "6": "tonne",
                 "7": "super_bouee", "8": "bouee_glace"}
FORMES_BALISES = {"1": "perche", "2": "perche", "3": "tourelle", "4": "treillis", "5": "pieu", "6": "cairn",
                  "7": "bouee"}


def _arrondi(valeur: float) -> float:
    return round(float(valeur), DECIMALES) + 0.0


def texte_feu(attributs: dict[str, str]) -> str:
    """Caractère abrégé d'un feu à la manière de la symbologie S-52 (« Fl(2)R.6s12m17M ») depuis ses attributs."""
    rythme = RYTHMES.get(attributs.get("LITCHR", ""), "")
    groupe = attributs.get("SIGGRP", "")
    if groupe in ("(1)", "()"):
        groupe = ""
    couleurs = "".join(LETTRES.get(c, "") for c in attributs.get("COLOUR", "").split(","))
    texte = rythme + groupe + ("." if couleurs and not groupe else "") + couleurs
    if attributs.get("SIGPER"):
        texte += f".{_court(attributs['SIGPER'])}s"
    if attributs.get("HEIGHT"):
        texte += f"{_court(attributs['HEIGHT'])}m"
    if attributs.get("VALNMR"):
        texte += f"{_court(attributs['VALNMR'])}M"
    return texte


def _court(texte: str) -> str:
    try:
        return f"{float(texte):g}"
    except ValueError:
        return texte


def symbole(objet: ObjetS57) -> str:
    """Famille du symbole d'un objet ponctuel (voir l'en-tête)."""
    a = objet.attributs
    if objet.classe in FAMILLES_BOUEES:
        forme = FORMES_BOUEES.get(a.get("BOYSHP", ""), "charpente")
        famille = FAMILLES_BOUEES[objet.classe]
        if famille == "laterale":
            famille += {"1": "_babord", "2": "_tribord"}.get(a.get("CATLAM", ""), "")
        elif famille == "cardinale":
            famille += {"1": "_nord", "2": "_est", "3": "_sud", "4": "_ouest"}.get(a.get("CATCAM", ""), "")
        return f"bouee:{forme}:{famille}"
    if objet.classe in FAMILLES_BALISES:
        forme = FORMES_BALISES.get(a.get("BCNSHP", ""), "perche")
        famille = FAMILLES_BALISES[objet.classe]
        if famille == "laterale":
            famille += {"1": "_babord", "2": "_tribord"}.get(a.get("CATLAM", ""), "")
        elif famille == "cardinale":
            famille += {"1": "_nord", "2": "_est", "3": "_sud", "4": "_ouest"}.get(a.get("CATCAM", ""), "")
        return f"balise:{forme}:{famille}"
    return {"LIGHTS": "feu", "LNDMRK": "amer", "TOPMAR": "voyant", "DAYMAR": "voyant", "BERTHS": "poste",
            "MORFAC": "amarrage", "CRANES": "grue", "PILBOP": "pilote", "SISTAT": "signaux", "RSCSTA": "sauvetage",
            "HRBFAC": "port", "GATCON": "porte", "PILPNT": "pieu", "RADSTA": "radar", "BUISGL": "batiment",
            "SILTNK": "reservoir", "WRECKS": "epave", "OBSTRN": "obstruction", "UWTROC": "roche",
            "FOGSIG": "signal_brume", "RTPBCN": "racon", "RDOSTA": "radio", "SEAARE": "nom", "LNDRGN": "nom",
            "LITFLT": "bateau_feu", "LITVES": "bateau_feu"}.get(objet.classe, "point")


def rendre(cellule: CelluleS57, plan: PlanMonde, nom_zone: str = "") -> dict:
    """Données de rendu d'une cellule dans le plan de calcul `plan` (voir l'en-tête)."""

    def projeter(points) -> np.ndarray:
        latlon = np.asarray(points, dtype=float)[:, :2]
        n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
        return np.column_stack((np.atleast_1d(n), np.atleast_1d(e)))

    def plat(points: np.ndarray) -> list[float]:
        return [_arrondi(v) for v in points.ravel()]

    def utiles(objet: ObjetS57) -> dict[str, str]:
        return {k: v for k, v in objet.attributs.items() if k in ATTRIBUTS_UTILES and v != ""}

    sortie = {"format": FORMAT_RENDU, "cellule": cellule.nom, "titre": cellule.commentaire,
              "edition": cellule.edition, "date": cellule.date, "echelle": cellule.echelle, "usage": cellule.usage,
              "zone": nom_zone, "centre": {"lat": float(plan.lat0), "lon": float(plan.lon0)},
              "mentions": [], "avertissements": list(cellule.avertissements),
              "surfaces": [], "contours": [], "lignes": [], "points": [], "sondes": [],
              "lod": list(TOLERANCES_LOD), "scamin_sondes": 0}
    toutes = []
    for objet in cellule.objets:
        if objet.classe == "M_NPUB" and objet.attribut("INFORM"):
            sortie["mentions"].append(objet.attribut("INFORM"))
        if objet.classe in META:
            continue
        a = utiles(objet)
        if objet.primitive == 3 and objet.anneaux:
            anneaux = [projeter(r) for r in objet.anneaux]
            toutes.extend(anneaux)
            exterieurs = [k for k, u in enumerate(objet.usages) if u != 2]
            interieurs = [k for k, u in enumerate(objet.usages) if u == 2]
            for k in exterieurs:
                trous = [anneaux[i] for i in interieurs if _dans(anneaux[i][0], anneaux[k])]
                sommets, triangles = trianguler([[(p[1], p[0]) for p in anneaux[k]]]
                                                + [[(p[1], p[0]) for p in t] for t in trous])
                if triangles:
                    plats = np.array([(n, e) for e, n in sommets])
                    sortie["surfaces"].append({"c": objet.classe, "s": plat(plats), "t": triangles, "a": a})
            if objet.classe in BORDS_TRACES:
                for anneau, masques in zip(anneaux, objet.anneaux_masques):
                    for morceau in _morceaux_visibles(anneau, masques, ferme=True):
                        sortie["contours"].append({"c": objet.classe, "p": plat(morceau), "a": a,
                                                   **_niveaux(morceau)})
        elif objet.primitive == 2 and objet.lignes:
            for ligne, masques in zip(objet.lignes, objet.lignes_masques):
                points = projeter(ligne)
                toutes.append(points)
                for morceau in _morceaux_visibles(points, masques, ferme=False):
                    sortie["lignes"].append({"c": objet.classe, "p": plat(morceau), "a": a, **_niveaux(morceau)})
        elif objet.primitive == 1 and objet.points:
            if objet.classe == "SOUNDG":
                if a.get("SCAMIN"):
                    sortie["scamin_sondes"] = max(sortie["scamin_sondes"], int(float(a["SCAMIN"])))
                points = np.asarray(objet.points, dtype=float)
                plan_pts = projeter(points)
                for (n, e), p in zip(plan_pts, points):
                    if len(p) > 2:
                        sortie["sondes"] += [_arrondi(n), _arrondi(e), round(float(p[2]), 1) + 0.0]
                continue
            (n, e), = projeter(objet.points[:1])
            point = {"c": objet.classe, "n": _arrondi(n), "e": _arrondi(e), "a": a, "k": symbole(objet)}
            if objet.classe == "LIGHTS":
                point["x"] = texte_feu(objet.attributs)
            elif a.get("OBJNAM"):     # bateau-feu : « LtV » devant son nom, comme la S-52 (TE('LtV %s','OBJNAM'…))
                point["x"] = ("LtV " if objet.classe == "LITVES" else "") + a["OBJNAM"]
            sortie["points"].append(point)
    if toutes:
        tout = np.vstack(toutes)
        sortie["emprise"] = {"n_min": _arrondi(tout[:, 0].min()), "n_max": _arrondi(tout[:, 0].max()),
                             "e_min": _arrondi(tout[:, 1].min()), "e_max": _arrondi(tout[:, 1].max())}
    else:
        sortie["emprise"] = {"n_min": 0.0, "n_max": 0.0, "e_min": 0.0, "e_max": 0.0}
    _ordonner(sortie)
    return sortie


def _niveaux(points: np.ndarray) -> dict:
    """J11c : {"g": [polyligne plate simplifiée à chaque tolérance de TOLERANCES_LOD]} tant que la simplification
    retire des sommets ; {} pour une polyligne déjà minimale."""
    niveaux = []
    precedente = len(points)
    for tolerance in TOLERANCES_LOD:
        if precedente <= 2:
            break
        simple = _douglas_peucker(points, tolerance)
        if len(simple) >= precedente:
            break
        niveaux.append([_arrondi(v) for v in simple.ravel()])
        precedente = len(simple)
    return {"g": niveaux} if niveaux else {}


def _douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Polyligne (k, 2) simplifiée, extrémités gardées (une polyligne fermée le reste)."""
    garder = np.zeros(len(points), dtype=bool)
    garder[0] = garder[-1] = True
    piles = [(0, len(points) - 1)]
    while piles:
        debut, fin = piles.pop()
        if fin - debut < 2:
            continue
        a, b = points[debut], points[fin]
        milieu = points[debut + 1:fin]
        ab = b - a
        longueur = float(np.hypot(*ab))
        if longueur == 0.0:
            ecarts = np.hypot(*(milieu - a).T)
        else:
            ecarts = np.abs(ab[0] * (milieu[:, 1] - a[1]) - ab[1] * (milieu[:, 0] - a[0])) / longueur
        k = int(np.argmax(ecarts))
        if ecarts[k] > tolerance:
            garder[debut + 1 + k] = True
            piles += [(debut, debut + 1 + k), (debut + 1 + k, fin)]
    return points[garder]


def _ordonner(sortie: dict) -> None:
    """Ordre de dessin des aplats : profondeurs, chenaux dragués, terres, puis le reste (stable)."""
    rang = {"DEPARE": 0, "UNSARE": 0, "DRGARE": 1, "LNDARE": 2, "SLCONS": 3, "PONTON": 3, "BUISGL": 4}
    sortie["surfaces"].sort(key=lambda s: rang.get(s["c"], 5))


def _dans(point: np.ndarray, anneau: np.ndarray) -> bool:
    y, x = float(point[0]), float(point[1])
    y1, x1 = anneau[:, 0], anneau[:, 1]
    y2, x2 = np.roll(y1, -1), np.roll(x1, -1)
    coupe = (y1 > y) != (y2 > y)
    if not coupe.any():
        return False
    xc = x1[coupe] + (y - y1[coupe]) * (x2[coupe] - x1[coupe]) / (y2[coupe] - y1[coupe])
    return bool(np.count_nonzero(x < xc) % 2)


def _morceaux_visibles(points: np.ndarray, masques: list[bool], ferme: bool) -> list[np.ndarray]:
    """Polylignes des côtés non masqués (MASK 1 : côté de la limite des données, à ne pas tracer)."""
    if ferme:
        points = np.vstack((points, points[:1]))
    nombre = len(points) - 1
    masques = list(masques) + [False] * max(0, nombre - len(masques))
    morceaux, courant = [], []
    for k in range(nombre):
        if masques[k]:
            if len(courant) >= 2:
                morceaux.append(np.array(courant))
            courant = []
            continue
        if not courant:
            courant = [points[k]]
        courant.append(points[k + 1])
    if len(courant) >= 2:
        morceaux.append(np.array(courant))
    return morceaux


def empreinte_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def convertir(chemin_cellule: Path, plan: PlanMonde, sortie: Path, nom_zone: str = "",
              emprise: dict | None = None) -> dict | None:
    """Lit une cellule, la convertit et écrit son rendu en JSON (compact, UTF-8, clés triées) ; rend un résumé (nom,
    titre, échelle, objets) ou None si la cellule ne recoupe pas `emprise` (plan de la zone)."""
    cellule = lire(chemin_cellule)
    rendu = rendre(cellule, plan, nom_zone)
    if emprise is not None:
        e = rendu["emprise"]
        if (e["n_max"] < emprise["n_min"] or e["n_min"] > emprise["n_max"] or e["e_max"] < emprise["e_min"]
                or e["e_min"] > emprise["e_max"]):
            return None
    rendu["source"] = {"fichier": Path(chemin_cellule).name, "sha256": empreinte_fichier(Path(chemin_cellule))}
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(rendu, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8",
                      newline="\n")
    return {"nom": cellule.nom, "titre": cellule.commentaire, "echelle": cellule.echelle,
            "objets": len(cellule.objets), "avertissements": cellule.avertissements}


DOSSIER_CELLULES = "ecdis/ENC_ROOT"
DOSSIER_RENDUS = "carte/rendu_s57"
ROLE_CARTE_S57 = "carte_s57"


def rendre_paquet(nom_zone: str, journal=print) -> list[dict]:
    """Rendus S-57 du paquet de la zone et son empreinte.toml (voir la docstring du module) ; rend les fichiers publiés
    de rôle carte_s57. ValueError (ErreurBibliotheque) pour une zone introuvable ou un paquet sans empreinte.toml."""
    import tomli_w

    import pytheas
    from pytheas.commun.bibliotheque import FICHIER_MONDE, chemin_zone, dossier_paquet
    from pytheas.commun.zone import charger_zone

    zone = charger_zone(nom_zone)
    if chemin_zone(nom_zone).name == FICHIER_MONDE:   # zone du monde : rendus faits au chargement (rendre_monde)
        return [f for f in zone.paquet["fichiers"] if f["role"] == ROLE_CARTE_S57]
    paquet = dossier_paquet(chemin_zone(nom_zone))
    fichier_empreinte = paquet / "empreinte.toml"
    try:
        empreinte = tomllib.loads(fichier_empreinte.read_text(encoding="utf-8"))
    except OSError as panne:
        raise ValueError(f"{fichier_empreinte} : illisible ({panne}) ; le paquet est livré avec la zone") from panne
    for ancien in (paquet / DOSSIER_RENDUS).glob("*.json"):
        ancien.unlink()
    emprise = {"n_min": zone.n_min, "n_max": zone.n_max, "e_min": zone.e_min, "e_max": zone.e_max}
    publies = []
    for chemin_cellule in chercher_cellules(paquet / DOSSIER_CELLULES):
        relatif = f"{DOSSIER_RENDUS}/{chemin_cellule.stem}.json"
        try:
            resume = convertir(chemin_cellule, zone.plan, paquet / relatif, zone.nom, emprise)
        except (ValueError, OSError) as panne:
            journal(f"{chemin_cellule.name} : illisible ({panne}), ignorée")
            continue
        if resume is None:
            journal(f"{chemin_cellule.name} : hors de la zone, ignorée")
            continue
        for avertissement in resume["avertissements"]:
            journal(f"{chemin_cellule.name} : {avertissement}")
        publies.append({"chemin": relatif, "role": ROLE_CARTE_S57, "titre": resume["titre"] or resume["nom"],
                        "echelle": int(resume["echelle"])})
        journal(f"Rendu S-57 : {relatif} ({resume['objets']} objets)")
    fichiers = [{"chemin": chemin.relative_to(paquet).as_posix(), "taille": chemin.stat().st_size,
                 "sha256": empreinte_fichier(chemin)}
                for chemin in sorted(p for p in paquet.rglob("*") if p.is_file() and p.name != "empreinte.toml")]
    par_chemin = {f["chemin"]: f for f in fichiers}
    publies = [{**publie, "taille": par_chemin[publie["chemin"]]["taille"],
                "sha256": par_chemin[publie["chemin"]]["sha256"]} for publie in publies]
    empreinte.update({
        "version_pytheas": pytheas.__version__,
        # même calcul que celui qui a produit le paquet : chemin et SHA-256 de chaque fichier, une ligne chacun
        "empreinte": hashlib.sha256("\n".join(f"{f['chemin']} {f['sha256']}" for f in fichiers).encode()).hexdigest(),
        "publies": [p for p in empreinte.get("publies", []) if p.get("role") != ROLE_CARTE_S57] + publies,
        "fichiers": fichiers,
    })
    entete = (f"# ETDEL © 2026 — empreinte du paquet de la zone « {zone.nom} » ; rendus S-57 et empreinte tenus par\n"
              "# python -m pytheas.outils.rendu_s57 : ne pas retoucher.\n")
    fichier_empreinte.write_text(entete + tomli_w.dumps(empreinte), encoding="utf-8", newline="\n")
    return publies


# --- Zone livrée par le projet Monde (§ 7.12.1) : cellules dans ecdis/ENC_ROOT, pas d'empreinte.toml ---------------
FICHIER_CLES = "carte/cles_rendu_s57.json"   # clés des rendus d'une zone du monde (dérivé de Pytheas, jamais publié)


def empreinte_code() -> str:
    """SHA-256 du code qui fait un rendu (ce module, le lecteur et le catalogue S-57) : un rendu d'un autre code est
    périmé."""
    h = hashlib.sha256()
    try:
        for nom in ("rendu_s57.py", "lecteur_s57.py", "catalogue_s57.py"):
            h.update((Path(__file__).parent / nom).read_bytes())
    except OSError:      # exe construit, sans sources : un rendu d'une autre construction est périmé
        etat = Path(sys.executable).stat()
        h.update(f"{etat.st_size}:{etat.st_mtime_ns}".encode())
    return h.hexdigest()


def rendre_monde(dossier: Path, plan, nom_zone: str, emprise: dict, journal=print) -> list[dict]:
    """Rendus des cellules de `ecdis/ENC_ROOT` d'une zone du monde, dans le plan de la zone, écrits dans
    `carte/rendu_s57/` et refaits quand ils manquent ou sont périmés (clé : SHA-256 de la cellule et `empreinte_code`,
    notées dans FICHIER_CLES) ; les rendus de cellules retirées sont effacés, les fichiers livrés jamais touchés. Rend
    les fichiers publiés de rôle carte_s57 (chemin, rôle, titre, échelle, taille, SHA-256), cellules triées."""
    dossier = Path(dossier)
    code = empreinte_code()
    try:
        cles = json.loads((dossier / FICHIER_CLES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cles = {}
    anciennes = cles.get("cellules", {}) if cles.get("code") == code else {}
    cellules, publies = {}, []
    for chemin_cellule in chercher_cellules(dossier / DOSSIER_CELLULES):
        relatif = f"{DOSSIER_RENDUS}/{chemin_cellule.stem}.json"
        sha = empreinte_fichier(chemin_cellule)
        cle = anciennes.get(chemin_cellule.name)
        if cle is None or cle.get("sha256") != sha or (cle.get("titre") is not None and not (dossier / relatif).is_file()):
            temporaire = dossier / f"{relatif}.tmp"
            try:
                resume = convertir(chemin_cellule, plan, temporaire, nom_zone, emprise)
                if resume is not None:
                    os.replace(temporaire, dossier / relatif)
            except (ValueError, OSError) as panne:
                journal(f"{chemin_cellule.name} : illisible ({panne}), ignorée")
                continue
            cle = ({"sha256": sha, "titre": None, "echelle": 0} if resume is None else
                   {"sha256": sha, "titre": resume["titre"] or resume["nom"], "echelle": int(resume["echelle"])})
            journal(f"Rendu S-57 : {chemin_cellule.name} " + ("hors de la zone, ignorée" if resume is None else
                                                               f"→ {relatif} ({resume['objets']} objets)"))
        cellules[chemin_cellule.name] = cle
        if cle["titre"] is not None:
            chemin = dossier / relatif
            publies.append({"chemin": relatif, "role": ROLE_CARTE_S57, "titre": cle["titre"], "echelle": cle["echelle"],
                            "taille": chemin.stat().st_size, "sha256": empreinte_fichier(chemin)})
    gardes = {p["chemin"] for p in publies}
    for ancien in (dossier / DOSSIER_RENDUS).glob("*.json"):
        if f"{DOSSIER_RENDUS}/{ancien.name}" not in gardes:
            ancien.unlink()
    if cellules != anciennes or cles.get("code") != code:
        (dossier / FICHIER_CLES).parent.mkdir(parents=True, exist_ok=True)
        (dossier / FICHIER_CLES).write_text(json.dumps({"code": code, "cellules": cellules}, indent=1, sort_keys=True),
                                            encoding="utf-8", newline="\n")
    return publies


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.rendu_s57",
                                        description="Carte marine S-57 du poste instructeur, rendue depuis les "
                                                    "cellules du paquet de la zone.")
    analyseur.add_argument("--zone", default="essai", help="zone de la bibliothèque (défaut : essai)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # console Windows (cp1252)
    try:
        publies = rendre_paquet(args.zone)
    except ValueError as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 2
    if not publies:
        print(f"Attention : aucune cellule rendue (dossier {DOSSIER_CELLULES} du paquet de la zone {args.zone})")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
