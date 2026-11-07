# ETDEL © 2026 — atelier de zones : corrections des ports d'après les extraits de la carte et le relevé, hors dépôt
"""Corrections des ports appliquées par l'atelier (`construire_zone`) quand `donnees/shom_extraits/` existe ; sans ce
dossier la zone se construit comme avant, d'OpenStreetMap et des MNT seuls. Ce module ne contient que le code ; la carte
n'est jamais relue ici (`pytheas.outils.raster_shom` écrit les extraits, et lui seul lit `modeles_tiers/Shom`).

Entrées, jamais versionnées :
- `ports.toml` : relevé fait à l'image, par port : limites (polygones qui bornent le port), plans d'eau (point, nom, cote
  au ZH, nature), zones à contour (souilles, postes), noms de quais et d'ouvrages, passages d'écluses ;
- `<zone>/<port>.json` : ouvertures, ajouts et passages (polygones WGS84) ;
- `<zone>/<port>_classes.npz` : classes de la carte (découvrant, trois teintes d'eau) ;
- `<zone>/chenal_*.json` : axe d'un chenal de fleuve (`trace` des chenaux et lits de [atelier]).

Cote d'une case d'eau d'un port. La couleur de la carte donne une borne (`COTE_CLASSE`, ESTIME : borne basse de la teinte,
isobathes 5 et 10 de la carte) ; un plan d'eau coté donne sa cote aux teintes moyenne et claire ; une zone à contour
prime. Découvrant : cote au-dessus du zéro, jamais plus haute que `DECOUVRANT_MAX`. Sinon la grille n'est jamais remblayée :
un levé plus profond reste. Écluses ouvertes (décision d'ETDEL) : les bassins suivent la marée de la zone.
"""

from __future__ import annotations

import json
import tomllib
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.outils import raster_shom
from pytheas.outils.raster_shom import DECOUVRANT, EAU, EAU_BLANC, EAU_PALE, Georef

COTE_CLASSE = {EAU: 3.0, EAU_PALE: 5.0, EAU_BLANC: 10.0}    # ESTIME : borne basse de la teinte (m sous le ZH)
DECOUVRANT_DEFAUT = -0.5    # ESTIME : estran de port sans sonde, 0,5 m au-dessus du ZH
DECOUVRANT_MAX = -4.0       # ESTIME : les altitudes de la surface de l'eau et du sol des MNT sont bornées à 4 m
CASES_QUAI = 2              # cases de terre, le long de l'eau du port, qui reprennent sa cote (grille bilinéaire au quai)
RAS_DU_ZERO = 0.3           # ESTIME : cote d'une case qui ne découvre pas sur la carte alors que le levé la disait découvrante


@dataclass
class PortsZone:
    zone: str
    dossier: Path
    ports: dict = field(default_factory=dict)      # port → {releve, corrections, classes, georef}
    surfaces: list = field(default_factory=list)

    def signature(self) -> list:
        """Noms, tailles et dates des extraits : un extrait nouveau fait reconstruire la partie physique."""
        signature = []
        for chemin in sorted([*self.dossier.glob("ports.toml"), *(self.dossier / self.zone).glob("*")]):
            if chemin.is_file() and chemin.name != "terres_osm.json" and not chemin.name.endswith(".png"):
                etat = chemin.stat()
                signature.append([chemin.name, etat.st_size, int(etat.st_mtime)])
        return signature


def charger(donnees: Path, zone: str) -> PortsZone | None:
    """Extraits d'une zone, ou None s'ils n'existent pas (`donnees` : `donnees/telechargements`)."""
    dossier = Path(donnees).parent / "shom_extraits"
    fichier = dossier / "ports.toml"
    if not fichier.is_file() or not (dossier / zone).is_dir():
        return None
    releve = tomllib.loads(fichier.read_text(encoding="utf-8"))
    ports = PortsZone(zone, dossier)
    for port in raster_shom.PORTS_PAR_ZONE.get(zone, ()):
        chemin = dossier / zone / f"{port}.json"
        if not chemin.is_file():
            continue
        entree = {"releve": releve.get(port, {}), "corrections": json.loads(chemin.read_text(encoding="utf-8"))}
        classes = dossier / zone / f"{port}_classes.npz"
        if classes.is_file():
            with np.load(classes) as d:
                entree["classes"] = d["classes"]
                entree["georef"] = Georef(*(int(x) for x in d["georef"]))
        ports.ports[port] = entree
    return ports if ports.ports else None


def traces(donnees: Path, zone: str) -> dict:
    """Axes de chenaux relevés sur la carte (`<zone>/chenal_*.json` : liste de [lat, lon]), par nom de fichier."""
    dossier = Path(donnees).parent / "shom_extraits" / zone
    sortie = {}
    if dossier.is_dir():
        for chemin in sorted(dossier.glob("chenal_*.json")):
            sortie[chemin.stem] = json.loads(chemin.read_text(encoding="utf-8"))
    return sortie


def corriger_terres(ports: PortsZone, terres: list[dict], plan) -> list[dict]:
    """Terres de l'extrait OSM après ouvertures, ajouts et passages de tous les ports de la zone."""
    ouvertures, ajouts = [], []
    for entree in ports.ports.values():
        c = entree["corrections"]
        if "directe" in c:          # terres de la carte seule : plus aucune terre d'OSM dans la boîte du port
            ouvertures.append(c["directe"]["boite_ouverte"])
            ajouts += c["directe"]["terres"]
            continue
        ouvertures += c.get("ouvertures", []) + c.get("passages", [])
        ajouts += c.get("ajouts", [])
    return raster_shom.corriger_terres(terres, ouvertures, ajouts, plan)


def _dans_anneau(lat: np.ndarray, lon: np.ndarray, anneau: list) -> np.ndarray:
    a = np.asarray(anneau, dtype=float)
    y1, x1 = a[:, 0], a[:, 1]
    y2, x2 = np.roll(y1, -1), np.roll(x1, -1)
    dedans = np.zeros(lat.shape, dtype=bool)
    for k in range(len(a)):
        coupe = (y1[k] > lat) != (y2[k] > lat)
        if coupe.any():
            xc = x1[k] + (lat - y1[k]) * (x2[k] - x1[k]) / (y2[k] - y1[k] if y2[k] != y1[k] else 1e-12)
            dedans ^= coupe & (lon < xc)
    return dedans


def corriger_jetees(ports: PortsZone, terres: list[dict], plan) -> list[dict]:
    """Jetées et terre-pleins d'OSM (ajoutés aux terres après elles) : ouvertures et passages seulement."""
    ouvertures = []
    for entree in ports.ports.values():
        c = entree["corrections"]
        if "directe" in c:
            ouvertures.append(c["directe"]["boite_ouverte"])
            continue
        ouvertures += c.get("ouvertures", []) + c.get("passages", [])
    return raster_shom.corriger_terres(terres, ouvertures, [], plan)


def appliquer_fonds(ports: PortsZone, cotes: np.ndarray, terre: np.ndarray, plan, n0: float, e0: float, pas: float,
                    journal) -> tuple[np.ndarray, list[str]]:
    """Cotes des plans d'eau des ports dans `cotes` (sur place) ; rend aussi la grille finale où les cases de quai ont
    pris la cote de l'eau voisine (`cotes` garde les altitudes du sol, pour les terres et les bâtiments)."""
    lignes, colonnes = cotes.shape
    finale = cotes.copy()
    rapport = []
    for port, entree in ports.ports.items():
        releve = entree["releve"]
        plans = releve.get("bassins", [])
        limites = releve.get("limites", [])
        if not limites:
            continue
        # Cases d'eau dans les limites du port (polygones du relevé : le port, jamais la mer au large des ouvrages).
        points = np.vstack([np.asarray(l, dtype=float) for l in limites])
        coins_n, coins_e = plan.vers_plan(points[:, 0], points[:, 1])
        marge = 3
        i0 = max(int((float(np.min(coins_n)) - n0) / pas) - marge, 0)
        i1 = min(int((float(np.max(coins_n)) - n0) / pas) + marge, lignes - 1)
        j0 = max(int((float(np.min(coins_e)) - e0) / pas) - marge, 0)
        j1 = min(int((float(np.max(coins_e)) - e0) / pas) + marge, colonnes - 1)
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        lat_bloc, lon_bloc = plan.vers_wgs84((n0 + pas * I).ravel(), (e0 + pas * J).ravel())
        lat_bloc, lon_bloc = np.asarray(lat_bloc).reshape(I.shape), np.asarray(lon_bloc).reshape(I.shape)
        dans = np.zeros(I.shape, dtype=bool)
        for limite in limites:
            dans |= _dans_anneau(lat_bloc, lon_bloc, limite)
        region = np.zeros(cotes.shape, dtype=bool)
        region[i0:i1 + 1, j0:j1 + 1] = dans & ~terre[i0:i1 + 1, j0:j1 + 1]
        if not region.any():
            continue
        # Parcours depuis les plans d'eau : chaque case d'eau prend le plan d'eau le plus proche par l'eau.
        rang = np.full(cotes.shape, -1, dtype=np.int32)
        file = deque()
        for k, bassin in enumerate(plans):
            n, e = plan.vers_plan(float(bassin["lat"]), float(bassin["lon"]))
            i, j = int(round((float(n) - n0) / pas)), int(round((float(e) - e0) / pas))
            trouve = None
            for rayon in range(0, 6):
                bloc = [(a, b) for a in range(i - rayon, i + rayon + 1) for b in range(j - rayon, j + rayon + 1)
                        if 0 <= a < lignes and 0 <= b < colonnes and region[a, b]]
                if bloc:
                    trouve = bloc[0]
                    break
            if trouve is None:
                rapport.append(f"{port} : plan d'eau {bassin.get('nom', '')} en terre sur la grille, ignoré")
                continue
            if rang[trouve] < 0:
                rang[trouve] = k
                file.append(trouve)
        while file:
            i, j = file.popleft()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < lignes and 0 <= b < colonnes and region[a, b] and rang[a, b] < 0:
                    rang[a, b] = rang[i, j]
                    file.append((a, b))
        ii, jj = np.nonzero(region)
        lat, lon = plan.vers_wgs84(n0 + pas * ii, e0 + pas * jj)
        lat, lon = np.asarray(lat), np.asarray(lon)
        classes = np.full(ii.shape, EAU_BLANC, dtype=np.uint8)
        if "classes" in entree:
            pi, pj = entree["georef"].vers_pixel(lat, lon)
            pi, pj = np.round(pi).astype(int), np.round(pj).astype(int)
            forme = entree["classes"].shape
            ok = (pi >= 0) & (pi < forme[0]) & (pj >= 0) & (pj < forme[1])
            classes[ok] = entree["classes"][pi[ok], pj[ok]]
        valeurs = np.vectorize(lambda c: COTE_CLASSE.get(int(c), 3.0))(classes).astype(float)
        rangs = rang[ii, jj]
        for k, bassin in enumerate(plans):
            choix = rangs == k
            cote = bassin.get("cote")
            valeur = np.vectorize(lambda c: COTE_CLASSE.get(int(c), 3.0))(classes[choix]).astype(float) \
                if choix.any() else np.empty(0)
            if cote is not None and choix.any():
                claires = np.isin(classes[choix], (EAU, EAU_PALE, EAU_BLANC) if bassin.get("bleu") else (EAU_PALE, EAU_BLANC))
                valeur[claires] = float(cote)
                # Teinte des petits fonds dans un plan d'eau coté à moins de 3 m : sa cote, pas la borne de la teinte.
                valeur = np.minimum(valeur, max(float(cote), 0.0)) if float(cote) < 3.0 else valeur
            valeurs[choix] = valeur
        anciennes = cotes[ii, jj].astype(float)
        nouvelles = np.maximum(anciennes, valeurs)
        vert = classes == DECOUVRANT
        nouvelles[vert] = np.clip(np.minimum(anciennes[vert], DECOUVRANT_DEFAUT), DECOUVRANT_MAX, DECOUVRANT_DEFAUT)
        for zone in releve.get("zones", []):
            dedans = _dans_anneau(lat, lon, zone["anneau"]) & ~vert
            if zone.get("force", False):
                nouvelles[dedans] = float(zone["cote"])
            else:
                nouvelles[dedans] = np.maximum(anciennes[dedans], float(zone["cote"]))
            if zone.get("nom") or zone.get("drgare", True):
                ports.surfaces.append({
                    "classe": "DRGARE", "anneaux": [[[float(a), float(b)] for a, b in zone["anneau"]]],
                    "attributs": {"OBJNAM": str(zone.get("nom", "")), "DRVAL1": f"{float(zone['cote']):g}", "VERDAT": "23",
                                  "INFORM": str(zone.get("nature", "cartes SHOM en raster"))[:250]},
                    "source": "relevé des cartes SHOM"})
        cotes[ii, jj] = nouvelles.astype(cotes.dtype)
        finale[ii, jj] = nouvelles.astype(cotes.dtype)
        # Cases de quai : la grille est bilinéaire ; le navire à quai ne doit pas lire l'altitude de la terre voisine.
        bord = region.copy()
        for _ in range(CASES_QUAI):
            fronts = (np.roll(bord, 1, 0) | np.roll(bord, -1, 0) | np.roll(bord, 1, 1) | np.roll(bord, -1, 1)) & ~bord & terre
            fi, fj = np.nonzero(fronts)
            for a, b in zip(fi.tolist(), fj.tolist()):
                voisins = [(x, y) for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1))
                           if 0 <= x < lignes and 0 <= y < colonnes and bord[x, y]]
                if voisins:
                    finale[a, b] = float(np.mean([finale[x, y] for x, y in voisins]))
            bord |= fronts
        texte = (f"{port} : {int(region.sum())} case(s) d'eau du port cotées d'après la carte ({len(plans)} plan(s) d'eau, "
                 f"{len(releve.get('zones', []))} zone(s) à contour, {int(vert.sum())} case(s) découvrantes)")
        journal(texte)
        rapport.append(texte)
    rapport += _estran_carte(ports, cotes, finale, terre, plan, n0, e0, pas, journal)
    return finale, rapport


def _estran_carte(ports: PortsZone, cotes: np.ndarray, finale: np.ndarray, terre: np.ndarray, plan, n0: float, e0: float,
                  pas: float, journal) -> list[str]:
    """Ports aux terres de la carte seule : plages et bancs de toute la boîte, hors des limites du port comprises. Le
    découvrant de la carte découvre ; hors de lui, un levé qui découvrirait est ramené au ras du zéro."""
    rapport = []
    for port, entree in ports.ports.items():
        c = entree.get("corrections", {})
        if "directe" not in c or "classes" not in entree:
            continue
        la0, lo0, la1, lo1 = c["boite"]
        coins_n, coins_e = plan.vers_plan(np.array([la0, la0, la1, la1]), np.array([lo0, lo1, lo0, lo1]))
        i0, i1 = max(int((float(np.min(coins_n)) - n0) / pas), 0), min(int((float(np.max(coins_n)) - n0) / pas) + 1, cotes.shape[0])
        j0, j1 = max(int((float(np.min(coins_e)) - e0) / pas), 0), min(int((float(np.max(coins_e)) - e0) / pas) + 1, cotes.shape[1])
        I, J = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
        ici = ~terre[i0:i1, j0:j1]
        ii, jj = I[ici], J[ici]
        lat, lon = plan.vers_wgs84(n0 + pas * ii, e0 + pas * jj)
        pi, pj = entree["georef"].vers_pixel(np.asarray(lat), np.asarray(lon))
        pi, pj = np.round(pi).astype(int), np.round(pj).astype(int)
        forme = entree["classes"].shape
        ok = (pi >= 0) & (pi < forme[0]) & (pj >= 0) & (pj < forme[1])
        ii, jj, pi, pj = ii[ok], jj[ok], pi[ok], pj[ok]
        classes = entree["classes"][pi, pj]
        vert = classes == DECOUVRANT
        anciennes = cotes[ii, jj].astype(float)
        nouvelles = anciennes.copy()
        nouvelles[vert] = np.clip(np.minimum(anciennes[vert], DECOUVRANT_DEFAUT), DECOUVRANT_MAX, DECOUVRANT_DEFAUT)
        mouillee = np.isin(classes, (EAU, EAU_PALE, EAU_BLANC)) & (anciennes < RAS_DU_ZERO)
        nouvelles[mouillee] = RAS_DU_ZERO
        cotes[ii, jj] = nouvelles.astype(cotes.dtype)
        finale[ii, jj] = nouvelles.astype(cotes.dtype)
        texte = (f"{port} : estran de la carte sur toute la boîte, {int(vert.sum())} case(s) découvrantes, "
                 f"{int(mouillee.sum())} case(s) d'eau de la carte ramenées au ras du zéro")
        journal(texte)
        rapport.append(texte)
    return rapport


def objets_carte(ports: PortsZone, elements: dict) -> int:
    """Noms des plans d'eau (SEAARE), des quais et des ouvrages (LNDRGN) et zones cotées (DRGARE) dans la carte."""
    total = 0
    for port, entree in ports.ports.items():
        releve = entree["releve"]
        for bassin in releve.get("bassins", []):
            if bassin.get("nom"):
                elements["carte"]["points"].append({"classe": "SEAARE", "lat": float(bassin["lat"]), "lon": float(bassin["lon"]),
                                                    "attributs": {"OBJNAM": bassin["nom"]}, "source": "relevé des cartes SHOM"})
                total += 1
        for nom in releve.get("noms", []):
            elements["carte"]["points"].append({"classe": "LNDRGN", "lat": float(nom["lat"]), "lon": float(nom["lon"]),
                                                "attributs": {"OBJNAM": nom["nom"]}, "source": "relevé des cartes SHOM"})
            total += 1
    elements["carte"]["surfaces"] += ports.surfaces
    # Plans d'eau aux cotes de la carte ou ESTIME : aucune sonde tirée de la grille (Antifer : levé HOMONIM gardé).
    elements["carte"]["sans_sondes"] = [limite for port, entree in ports.ports.items() if port != "antifer"
                                        for limite in entree["releve"].get("limites", [])]
    return total
