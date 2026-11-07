# ETDEL © 2026 — atelier de zones : données vectorielles ouvertes du SHOM (balisage, ports, épaves), import par boîte de port
"""Données vectorielles du SHOM, déjà en classes S-57, téléchargées dans `donnees/telechargements/` :
`shom_balisage` (Licence Ouverte 2.0, https://dx.doi.org/10.17183/DOI_BALISAGE_MARITIME), `shom_ports` (Licence
Ouverte 2.0), `shom_epaves` (CC BY-SA 4.0, https://dx.doi.org/10.17183/EPAVES_OBSTRUCTIONS). La limite transversale de la
mer (`shom_ltm`) est une limite juridique en travers des estuaires, pas un trait de côte : elle n'a aucun objet dans les
boîtes des ports et n'est pas employée.

    python -m pytheas.outils.vectoriel_shom            # écrit donnees/shom_extraits/vectoriel/<port>.json et le bilan

Lecture SHP et DBF sans dépendance. Ce module ne contient que le code : les extraits, jamais versionnés, restent dans
`donnees/`. Sans ces extraits l'atelier garde l'extrait OpenStreetMap / OpenSeaMap (`appliquer_balisage` ne fait rien).

Priorité (décision d'ETDEL du 03/11/2026) : balisage et épaves du vectoriel SHOM dans les boîtes des ports, OSM ailleurs ;
tout objet OSM sans équivalent SHOM reste, et est compté.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import re
import struct
import sys
from pathlib import Path

from pytheas.commun.chemins import RACINE
from pytheas.outils.osm_extrait import phases_conventionnelles, texte_caractere
from pytheas.outils.raster_shom import PORTS_CARTE_DIRECTE

# Boîtes (lat_min, lon_min, lat_max, lon_max) ; ESTIME, choix de conception : la surface des ports, rien de plus.
BOITES = {
    "le_havre": (49.44, 0.08, 49.505, 0.295), "honfleur": (49.41, 0.215, 49.435, 0.26),
    "trouville_deauville": (49.35, 0.055, 49.38, 0.10), "antifer": (49.635, 0.10, 49.70, 0.19),
    "calais": (50.945, 1.82, 50.992, 1.93), "gravelines": (50.98, 2.085, 51.015, 2.135),
    "dunkerque_ouest": (50.99, 2.13, 51.05, 2.30), "dunkerque_est": (51.02, 2.30, 51.075, 2.42),
    "seine": (49.415, 0.295, 49.54, 0.76),
}
BOITES_PAR_ZONE = {
    "baie_de_seine": ("le_havre", "honfleur", "trouville_deauville", "antifer", "seine"),
    "pas_de_calais": ("calais", "gravelines", "dunkerque_ouest", "dunkerque_est"),
    "calais": ("calais",),
}
SOURCES = {"balisage": "shom_balisage", "ports": "shom_ports", "epaves": "shom_epaves"}
MENTIONS = {"balisage": "Shom, 2026. https://dx.doi.org/10.17183/DOI_BALISAGE_MARITIME, Licence Ouverte 2.0",
            "ports": "Shom, 2021. Informations portuaires, Licence Ouverte 2.0",
            "epaves": "©Shom, Épaves et obstructions, révision du 17/02/2026, CC BY-SA 4.0"}

# S-57 : LITCHR → caractère du Livre des feux ; COLOUR → couleur de `carte_s57.COULEURS`.
LITCHR = {1: "F", 2: "Fl", 3: "LFl", 4: "Q", 5: "VQ", 6: "UQ", 7: "Iso", 8: "Oc", 9: "IQ", 10: "IVQ", 12: "Mo",
          25: "Q+LFl", 26: "VQ+LFl", 28: "Al"}
COULEUR = {"1": "blanc", "3": "rouge", "4": "vert", "6": "jaune", "9": "jaune", "11": "jaune", "10": "violet"}
COULEURS_MARQUE = {"1": "blanc", "2": "noir", "3": "rouge", "4": "vert", "5": "bleu", "6": "jaune", "7": "gris"}
FORMES_BOUEE = {1: "conique", 2: "cylindrique", 3: "spherique", 4: "charpente", 5: "espar", 6: "tonne", 7: "super_bouee"}
FORMES_BALISE = {1: "perche", 3: "tourelle", 4: "treillis", 5: "pieu", 6: "cairn", 2: "perche", 7: "tourelle"}
CARDINALES = {1: "cardinale_nord", 2: "cardinale_est", 3: "cardinale_sud", 4: "cardinale_ouest"}
LATERALES = {1: "laterale_babord", 2: "laterale_tribord"}
GENRE_COUCHE = {"BOYSPP": "speciale", "BCNSPP": "speciale", "BOYISD": "danger_isole", "BCNISD": "danger_isole",
                "BOYSAW": "eaux_saines"}
COUCHES_MARQUES = ("BOYLAT", "BOYCAR", "BOYSPP", "BOYISD", "BOYSAW", "BCNLAT", "BCNCAR", "BCNSPP", "BCNISD")
CATLIT_BRUME = "10"                 # CATLIT 10 : feu allumé par temps de brume seulement
RAYON_MEME_POINT_M = 4.0            # feux et marques regroupés (position au 1/10 000 de minute dans la source)
RAYON_FEU_M = 40.0                  # un feu OSM à moins de cette distance d'un feu SHOM en est le double
RAYON_BOUEE_M = 130.0               # marque flottante : 53 à 115 m mesurés entre OSM et SHOM (positions OSM arrondies)
HAUTEUR_FEU_ESTIME_M = 4.0          # ESTIME : feu de bouée sans hauteur publiée (hauteur_feu_bouee_m des zones)
PORTEE_FEU_ESTIME_M = 3.0           # ESTIME : feu sans portée publiée (portee_defaut_milles des zones)
PARAMETRES_PHASES = {"duree_eclat_s": 0.5, "duree_eclat_long_s": 2.0, "duree_occultation_s": 1.0,
                     "intervalle_groupe_s": 1.0}     # mêmes valeurs ESTIME que [atelier] des zones


# --- Lecture SHP et DBF ---------------------------------------------------------------------------------------------
def lire_dbf(chemin: Path) -> list[dict]:
    b = chemin.read_bytes()
    nombre, entete, longueur = struct.unpack("<xxxxIHH", b[:12])
    champs = [(b[k:k + 11].split(b"\0")[0].decode("latin1"), chr(b[k + 11]), b[k + 16]) for k in range(32, entete - 1, 32)]
    cpg = chemin.with_suffix(".cpg")
    codage = "cp1252" if cpg.exists() and "1252" in cpg.read_text(errors="ignore") else "utf-8"
    lignes = []
    for r in range(nombre):
        o = entete + r * longueur + 1
        ligne = {}
        for nom, sorte, taille in champs:
            brut = b[o:o + taille]
            o += taille
            texte = brut.decode(codage, "replace").strip()
            if not texte:
                continue
            if sorte in "NF":
                try:
                    valeur = float(texte)
                    ligne[nom.lower()] = int(valeur) if valeur == int(valeur) else valeur
                    continue
                except ValueError:
                    pass
            ligne[nom.lower()] = texte
        lignes.append(ligne)
    return lignes


def lire_shp(chemin: Path) -> list:
    """Géométries : ("point", (x, y)), ("points", [...]), ("ligne", [[...]]), ("surface", [[...]]) ou None."""
    b = chemin.read_bytes()
    o, sortie = 100, []
    while o < len(b):
        longueur = struct.unpack(">I", b[o + 4:o + 8])[0]
        sorte = struct.unpack("<i", b[o + 8:o + 12])[0]
        q = o + 12
        if sorte == 0:
            geometrie = None
        elif sorte in (1, 11, 21):
            geometrie = ("point", struct.unpack("<dd", b[q:q + 16]))
        elif sorte in (3, 13, 23, 5, 15, 25):
            n_parties, n_points = struct.unpack("<ii", b[q + 32:q + 40])
            parties = list(struct.unpack(f"<{n_parties}i", b[q + 40:q + 40 + 4 * n_parties])) + [n_points]
            v = q + 40 + 4 * n_parties
            valeurs = struct.unpack(f"<{2 * n_points}d", b[v:v + 16 * n_points])
            xy = list(zip(valeurs[0::2], valeurs[1::2]))
            geometrie = ("ligne" if sorte in (3, 13, 23) else "surface",
                         [xy[parties[i]:parties[i + 1]] for i in range(n_parties)])
        elif sorte in (8, 18, 28):
            n_points = struct.unpack("<i", b[q + 32:q + 36])[0]
            valeurs = struct.unpack(f"<{2 * n_points}d", b[q + 36:q + 36 + 16 * n_points])
            geometrie = ("points", list(zip(valeurs[0::2], valeurs[1::2])))
        else:
            raise ValueError(f"{chemin.name} : forme SHP {sorte} non lue")
        sortie.append(geometrie)
        o += 8 + 2 * longueur
    return sortie


def lire_source(dossier: Path) -> dict[str, tuple[list, list]]:
    couches = {}
    for fichier in sorted(glob.glob(str(dossier / "extrait" / "**" / "*.shp"), recursive=True)):
        p = Path(fichier)
        couches[p.stem.upper().replace("_DIFF", "")] = (lire_shp(p), lire_dbf(p.with_suffix(".dbf")))
    return couches


def _dans_boite(geometrie, boite) -> bool:
    if geometrie is None:
        return False
    lat_min, lon_min, lat_max, lon_max = boite
    if geometrie[0] == "point":
        return lat_min <= geometrie[1][1] <= lat_max and lon_min <= geometrie[1][0] <= lon_max
    points = geometrie[1] if geometrie[0] == "points" else [q for r in geometrie[1] for q in r]
    return any(lat_min <= y <= lat_max and lon_min <= x <= lon_max for x, y in points)


def _geo(geometrie) -> dict:
    if geometrie[0] == "point":
        return {"genre": "point", "lat": round(geometrie[1][1], 7), "lon": round(geometrie[1][0], 7)}
    if geometrie[0] == "points":
        return {"genre": "points", "points": [[round(y, 7), round(x, 7)] for x, y in geometrie[1]]}
    return {"genre": geometrie[0], "anneaux": [[[round(y, 7), round(x, 7)] for x, y in r] for r in geometrie[1]]}


def extraire(telechargements: Path, sortie: Path, journal=print) -> dict:
    """Écrit `<port>.json` (objets de la boîte par source et par couche) ; rend le nombre d'objets par boîte."""
    sources = {nom: lire_source(telechargements / dossier) for nom, dossier in SOURCES.items()
               if (telechargements / dossier / "extrait").is_dir()}
    sortie.mkdir(parents=True, exist_ok=True)
    comptes = {}
    for port, boite in BOITES.items():
        objets = {}
        for nom, couches in sources.items():
            for couche, (geometries, lignes) in couches.items():
                dedans = [{**_geo(g), "attributs": a} for g, a in zip(geometries, lignes) if _dans_boite(g, boite)]
                if dedans:
                    objets.setdefault(nom, {})[couche] = dedans
        (sortie / f"{port}.json").write_text(
            json.dumps({"port": port, "boite": boite, "mentions": {k: MENTIONS[k] for k in sources},
                        "restriction": "ne pas utiliser pour la navigation", "objets": objets},
                       ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
        comptes[port] = {c: len(v) for o in objets.values() for c, v in o.items()}
        journal(f"{port} : {comptes[port]}")
    return comptes


# --- Conversion vers les éléments du paquet ---------------------------------------------------------------------------
def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    return math.hypot((lat1 - lat2) * 111200.0, (lon1 - lon2) * 111200.0 * math.cos(math.radians(lat1)))


def _liste(valeur) -> list[str]:
    return [x.strip() for x in str(valeur or "").split(",") if x.strip()]


def _caractere(a: dict) -> tuple[str, str, float | None]:
    trouve = re.match(r"\(([^)]*)\)", str(a.get("siggrp", "") or ""))    # « (6)(1) » : premier groupe
    groupe = trouve.group(1) if trouve else ""
    periode = a.get("sigper")
    return LITCHR.get(a.get("litchr"), "F"), "" if groupe in ("", "1") else groupe, \
        None if periode in (None, "") else float(periode)


def _feu(lumieres: list[dict], parametres: dict | None = None) -> dict:
    """Feu du format du paquet (caractère, couleur, phases, hauteur, portée, secteurs) depuis ses objets LIGHTS de même
    caractère : un objet par secteur. Hauteur ou portée absentes : ESTIME, nommées dans `estimees`."""
    a = lumieres[0]
    caractere, groupe, periode = _caractere(a)
    couleurs = []
    for l in lumieres:
        for c in _liste(l.get("colour")):
            nom = COULEUR.get(c)
            if nom and nom not in couleurs:
                couleurs.append(nom)
    couleurs = couleurs or ["blanc"]
    hauteurs = [float(l["height"]) for l in lumieres if l.get("height") not in (None, "")]
    portees = [float(l["valnmr"]) for l in lumieres if l.get("valnmr") not in (None, "")]
    estimees = ([] if hauteurs else ["hauteur"]) + ([] if portees else ["portee_milles"])
    secteurs = []
    for l in lumieres:
        if l.get("sectr1") in (None, "") or l.get("sectr2") in (None, ""):
            continue
        for c in _liste(l.get("colour"))[:1]:
            secteurs.append({"debut_deg": float(l["sectr1"]) % 360.0, "fin_deg": float(l["sectr2"]) % 360.0,
                             "couleur": COULEUR.get(c, "blanc")})
    base = caractere.split("+")[0]
    try:
        n_groupe = int(groupe) if groupe.isdigit() else 1
    except ValueError:
        n_groupe = 1
    phases = phases_conventionnelles(base, n_groupe, periode, parametres or PARAMETRES_PHASES)
    if not phases and base == "Al":
        phases = []
    return {"caractere": texte_caractere(caractere, groupe, couleurs, periode), "couleur": couleurs[0],
            "phases": phases, "hauteur": max(hauteurs) if hauteurs else HAUTEUR_FEU_ESTIME_M,
            "portee_milles": max(portees) if portees else PORTEE_FEU_ESTIME_M, "secteurs": secteurs,
            "estimees": estimees, "support": "mat"}


def _groupes_feux(objets: list[dict]) -> list[dict]:
    """Objets LIGHTS regroupés par position et par caractère ; feux de brume à part (carte seulement)."""
    groupes: list[dict] = []
    for o in objets:
        a = o["attributs"]
        cle = _caractere(a)
        brume = CATLIT_BRUME in _liste(a.get("catlit"))
        for g in groupes:
            if g["cle"] == cle and g["brume"] == brume and distance_m(g["lat"], g["lon"], o["lat"], o["lon"]) <= RAYON_MEME_POINT_M:
                g["lumieres"].append(a)
                break
        else:
            groupes.append({"cle": cle, "brume": brume, "lat": o["lat"], "lon": o["lon"], "lumieres": [a]})
    return groupes


def _marque(couche: str, o: dict) -> dict:
    a = o["attributs"]
    if couche.endswith("LAT"):
        genre = LATERALES.get(a.get("catlam"), "laterale_tribord" if "4" in _liste(a.get("colour"))[:1] else "laterale_babord")
    elif couche.endswith("CAR"):
        genre = CARDINALES.get(a.get("catcam"), "cardinale_nord")
    else:
        genre = GENRE_COUCHE[couche]
    if couche.startswith("BOY"):
        forme = FORMES_BOUEE.get(a.get("boyshp"), "charpente")
    else:
        forme = FORMES_BALISE.get(a.get("bcnshp"), "perche")
    couleurs = [COULEURS_MARQUE[c] for c in _liste(a.get("colour")) if c in COULEURS_MARQUE]
    marque = {"genre": genre, "forme": forme, "lat": o["lat"], "lon": o["lon"], "nom": str(a.get("objnam") or "")}
    if couleurs:
        marque["couleurs"] = ",".join(couleurs)
    return marque


def appliquer_balisage(elements: dict, extraits: Path, ports: tuple[str, ...], rapport=None) -> dict:
    """Remplace feux et marques OSM des boîtes par ceux du SHOM. Un objet OSM garde sa place s'il n'a pas de double au
    SHOM (compté) ; le SHOM ne donnant pas de nom aux feux, un feu reprend le nom de son double OSM."""
    bilan = {}
    noms_pris = {f["nom"] for f in elements["feux"]} | {b["nom"] for b in elements["balises"]}

    def unique(nom: str) -> str:
        base, k = nom, 2
        while nom in noms_pris:
            nom = f"{base} ({k})"
            k += 1
        noms_pris.add(nom)
        return nom

    for port in ports:
        chemin = extraits / f"{port}.json"
        if not chemin.is_file():
            continue
        boite = BOITES[port]
        objets = json.loads(chemin.read_text(encoding="utf-8"))["objets"].get("balisage", {})
        dans = lambda x: boite[0] <= x["lat"] <= boite[2] and boite[1] <= x["lon"] <= boite[3]
        feux_osm = [f for f in elements["feux"] if dans(f)]
        balises_osm = [b for b in elements["balises"] if dans(b)]
        groupes = _groupes_feux([o for o in objets.get("LIGHTS", []) if o["genre"] == "point"])
        marques = [(c, o) for c in COUCHES_MARQUES for o in objets.get(c, []) if o["genre"] == "point"]
        nouvelles, utilises, retires_f, retires_b = [], set(), set(), set()
        for couche, o in marques:
            marque = _marque(couche, o)
            double = min(balises_osm, key=lambda b: distance_m(b["lat"], b["lon"], o["lat"], o["lon"]), default=None)
            if double is not None and distance_m(double["lat"], double["lon"], o["lat"], o["lon"]) <= RAYON_BOUEE_M:
                if id(double) not in retires_b:
                    retires_b.add(id(double))
                    noms_pris.discard(double["nom"])
                marque["nom"] = marque["nom"] or double["nom"]
            marque["nom"] = unique(marque["nom"] or marque["genre"].replace("_", " ").capitalize())
            for g in groupes:
                if not g["brume"] and id(g) not in utilises and "feu" not in marque \
                        and distance_m(g["lat"], g["lon"], o["lat"], o["lon"]) <= RAYON_MEME_POINT_M:
                    marque["feu"] = _feu(g["lumieres"])
                    utilises.add(id(g))
            nouvelles.append(marque)
        nouveaux = []
        for g in groupes:
            double = min(feux_osm, key=lambda f: distance_m(f["lat"], f["lon"], g["lat"], g["lon"]), default=None)
            nom = ""
            if double is not None and distance_m(double["lat"], double["lon"], g["lat"], g["lon"]) <= RAYON_FEU_M:
                if id(double) not in retires_f:          # aussi quand le feu du SHOM est porté par une marque
                    retires_f.add(id(double))
                    noms_pris.discard(double["nom"])
                nom = double["nom"]
            if id(g) in utilises:
                continue
            feu = _feu(g["lumieres"])
            if nom:
                for cle in ("support", "reference"):
                    if cle in double:
                        feu[cle] = double[cle]
            if g["brume"]:
                elements["carte"]["points"].append({
                    "classe": "LIGHTS", "lat": g["lat"], "lon": g["lon"], "source": "SHOM balisage",
                    "attributs": {k.upper(): str(g["lumieres"][0][k]) for k in
                                  ("litchr", "siggrp", "sigper", "colour", "catlit", "height", "valnmr")
                                  if g["lumieres"][0].get(k) not in (None, "")}})
                continue
            feu["nom"] = unique(nom or f"Feu {feu['caractere']}")
            feu["lat"], feu["lon"] = g["lat"], g["lon"]
            nouveaux.append(feu)
        seuls_f = [f["nom"] for f in feux_osm if id(f) not in retires_f]
        seuls_b = [b["nom"] for b in balises_osm if id(b) not in retires_b]
        if port in PORTS_CARTE_DIRECTE:      # OSM en dernier recours (ETDEL, 05/11/2026) : le SHOM décrit tout le balisage du port
            retires_f |= {id(f) for f in feux_osm}
            retires_b |= {id(b) for b in balises_osm}
        elements["feux"] = [f for f in elements["feux"] if id(f) not in retires_f] + nouveaux
        elements["balises"] = [b for b in elements["balises"] if id(b) not in retires_b] + nouvelles
        bilan[port] = {"feux_shom": len(groupes), "marques_shom": len(nouvelles), "feux_osm": len(feux_osm),
                       "marques_osm": len(balises_osm), "feux_osm_seuls": seuls_f, "marques_osm_seules": seuls_b}
    return bilan


def appliquer_epaves(elements: dict, extraits: Path, ports: tuple[str, ...]) -> int:
    """Épaves et obstructions du SHOM (CC BY-SA 4.0) dans la carte, à la place de celles d'OSM dans les boîtes. VALSOU :
    brassiage au ZH ; INFORM : nature tirée de la source."""
    total = 0
    points = elements["carte"]["points"]
    for port in ports:
        chemin = extraits / f"{port}.json"
        if not chemin.is_file():
            continue
        boite = BOITES[port]
        objets = json.loads(chemin.read_text(encoding="utf-8"))["objets"].get("epaves", {})
        points[:] = [p for p in points if not (p["classe"] in ("WRECKS", "OBSTRN")
                                               and boite[0] <= p["lat"] <= boite[2] and boite[1] <= p["lon"] <= boite[3])]
        for couche, classe in (("WRECKS", "WRECKS"), ("OBSTRN", "OBSTRN")):
            for o in objets.get(couche, []):
                if o["genre"] != "point":
                    continue
                a = o["attributs"]
                attributs = {}
                if a.get("brassiage") not in (None, ""):
                    attributs["VALSOU"] = f"{float(a['brassiage']):g}"
                nature = a.get("type_obj") or a.get("caract_obj") or a.get("caract_bat")
                if nature:
                    attributs["INFORM"] = re.sub(r"\s+", " ", str(nature))[:120]
                points.append({"classe": classe, "lat": o["lat"], "lon": o["lon"], "attributs": attributs,
                               "source": "SHOM épaves"})
                total += 1
    return total


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.vectoriel_shom",
                                        description="Extrait par boîte de port le vectoriel ouvert du SHOM.")
    analyseur.add_argument("--donnees", type=Path, default=RACINE / "donnees" / "telechargements")
    analyseur.add_argument("--sortie", type=Path, default=RACINE / "donnees" / "shom_extraits" / "vectoriel")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    extraire(args.donnees, args.sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
