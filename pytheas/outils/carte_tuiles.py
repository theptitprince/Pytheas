# ETDEL © 2026 — carte des postes en tuiles (J11c) : grille des fonds fine, terres détaillées, bâtiments, ouvrages
"""Carte des postes d'une grande zone découpée en tuiles carrées, chargées par les cabines selon la position du navire
et la vue affichée (`phileas/poste/carte_tuiles.gd`). Python calcule (découpe, triangulation, échantillonnage de la
grille), Godot affiche.

Appelé par l'atelier de zones (`pytheas.outils.construire_zone`, partie carte) :

    construire(zone, brut, paquet, journal) -> [{"chemin": "carte/tuiles/index.json", "role": "carte_tuiles", ...}]

écrit `paquet/carte/tuiles/index.json` (rôle publié `carte_tuiles`) et une tuile `paquet/carte/tuiles/<i>_<j>.json` par
case de la grille ; les anciennes tuiles du dossier sont retirées. `carte/zone_affichage.json` (rôle « affichage ») reste
la vue d'ensemble de la zone : `allegement_affichage` la ramène à une grille plus lâche et à des terres simplifiées,
sans les bâtiments, qui passent dans les tuiles.

Tuile (i, j) : n ∈ [n_min + i·T, n_min + (i + 1)·T], e ∈ [e_min + j·T, e_min + (j + 1)·T] (T = taille_tuile, multiple
du pas de la grille ; tuiles du bord bornées à l'emprise de la zone). Fichier d'une tuile (JSON, UTF-8, LF ; positions en
m dans le plan de calcul, au décimètre, listes plates n, e, n, e…) :
    format, zone, i, j, n_min, n_max, e_min, e_max,
    bathymetrie : {n_min, e_min, pas, lignes, colonnes, cotes} (nœuds n_min + k·pas de la tuile, bords compris : deux
        tuiles voisines partagent leur rangée commune ; cotes au zéro hydrographique, m, au décimètre) ; absente sans
        bathymétrie ;
    terres : {s: sommets, t: triangles} (dessus des terres à trous, triangles découpés au carré de la tuile) ;
    cotes : segments du trait de côte et des bords des bassins (paires de points) dans la tuile ;
    batiments : {s, t, b} (aplats triangulés et segments des bords) des bâtiments dont le centre est dans la tuile ;
    ouvrages : [{nom, genre, p}] (polylignes des quais, jetées, défenses dont le centre est dans la tuile).
Index (JSON) :
    format, zone, titre, taille_tuile, n_min, e_min, n_max, e_max, lignes, colonnes, pas_grille, isobathes,
    reference_verticale, attributions, mention ;
    tuiles : [{i, j, n_c, e_c, chemin, taille, sha256, contenu: {terres, batiments, ouvrages}}].

Section facultative [carte] de zone.toml (valeurs par défaut ici) : taille_tuile_m, pas_grille_tuiles_m (défaut :
[atelier] pas_grille_affichage_m), pas_grille_ensemble_m, tolerance_terres_ensemble_m.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from pytheas.commun.bathymetrie import DECIMALES_COTES
from pytheas.commun.zone import Zone
from pytheas.outils.triangulation import trianguler

FORMAT_TUILES = 1
ROLE_CARTE_TUILES = "carte_tuiles"
DOSSIER_TUILES = "carte/tuiles"
FICHIER_INDEX = f"{DOSSIER_TUILES}/index.json"
DECIMALES = 1                     # m : positions au décimètre
# ESTIME, choix d'affichage : tuiles d'environ 5 km (2,7 milles) de côté : une vue de 3 milles autour du navire en charge
# quatre à neuf ; grille des fonds des tuiles au pas d'affichage de l'atelier (60 m par défaut), vue d'ensemble au
# quadruple ; terres de la vue d'ensemble simplifiées à 10 m (un demi-pixel quand la zone entière tient à l'écran).
TAILLE_TUILE = 5000.0
PAS_GRILLE_TUILES = 60.0
FACTEUR_ENSEMBLE = 4
TOLERANCE_TERRES_ENSEMBLE = 10.0
AIRE_MIN_ENSEMBLE = 100.0         # m² : îlots et bassins plus petits omis de la vue d'ensemble (ESTIME)
MENTION_NAVIGATION = "Ne pas utiliser pour la navigation"


def _arrondi(valeur: float) -> float:
    return round(float(valeur), DECIMALES) + 0.0


def reglages(brut: dict) -> dict:
    """Réglages de la carte en tuiles : section [carte] de zone.toml, défauts ci-dessus."""
    carte = brut.get("carte", {}) if isinstance(brut.get("carte", {}), dict) else {}
    atelier = brut.get("atelier", {})
    pas = float(carte.get("pas_grille_tuiles_m", atelier.get("pas_grille_affichage_m", PAS_GRILLE_TUILES)))
    taille = float(carte.get("taille_tuile_m", TAILLE_TUILE))
    taille = pas * max(1, round(taille / pas))                # multiple du pas : rangées partagées au bord
    return {"taille_tuile": taille, "pas_grille": pas,
            "pas_grille_ensemble": float(carte.get("pas_grille_ensemble_m", FACTEUR_ENSEMBLE * pas)),
            "tolerance_terres_ensemble": float(carte.get("tolerance_terres_ensemble_m", TOLERANCE_TERRES_ENSEMBLE))}


class _Tuile:
    def __init__(self, i: int, j: int, n_min: float, n_max: float, e_min: float, e_max: float) -> None:
        self.i, self.j = i, j
        self.n_min, self.n_max, self.e_min, self.e_max = n_min, n_max, e_min, e_max
        self.terres_s: list[float] = []
        self.terres_t: list[int] = []
        self.cotes: list[float] = []
        self.batiments_s: list[float] = []
        self.batiments_t: list[int] = []
        self.batiments_b: list[float] = []
        self.ouvrages: list[dict] = []
        self.nombre_terres = 0
        self.nombre_batiments = 0

    def sommet_terre(self, n: float, e: float) -> int:
        self.terres_s += [_arrondi(n), _arrondi(e)]
        return len(self.terres_s) // 2 - 1


class _Grille:
    """Grille des tuiles sur l'emprise de la zone."""

    def __init__(self, zone: Zone, taille: float) -> None:
        self.zone = zone
        self.taille = taille
        self.lignes = max(1, int(math.ceil((zone.n_max - zone.n_min) / taille - 1e-9)))
        self.colonnes = max(1, int(math.ceil((zone.e_max - zone.e_min) / taille - 1e-9)))
        self.tuiles: dict[tuple[int, int], _Tuile] = {}
        for i in range(self.lignes):
            for j in range(self.colonnes):
                self.tuiles[(i, j)] = _Tuile(i, j, zone.n_min + i * taille, min(zone.n_min + (i + 1) * taille, zone.n_max),
                                             zone.e_min + j * taille, min(zone.e_min + (j + 1) * taille, zone.e_max))

    def indice(self, n: float, e: float) -> tuple[int, int]:
        i = min(max(int(math.floor((n - self.zone.n_min) / self.taille)), 0), self.lignes - 1)
        j = min(max(int(math.floor((e - self.zone.e_min) / self.taille)), 0), self.colonnes - 1)
        return i, j

    def plage(self, n0: float, n1: float, e0: float, e1: float) -> list[_Tuile]:
        """Tuiles qui recoupent la boîte [n0, n1] × [e0, e1] (rien hors de la grille)."""
        if n1 < self.zone.n_min or n0 > self.zone.n_max or e1 < self.zone.e_min or e0 > self.zone.e_max:
            return []
        i0, j0 = self.indice(n0, e0)
        i1, j1 = self.indice(n1, e1)
        return [self.tuiles[(i, j)] for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]


def _decouper_polygone(points: list[tuple[float, float]], n0: float, n1: float, e0: float, e1: float
                       ) -> list[tuple[float, float]]:
    """Polygone convexe (n, e) découpé au rectangle (Sutherland-Hodgman)."""
    for axe, borne, signe in ((0, n0, 1.0), (0, n1, -1.0), (1, e0, 1.0), (1, e1, -1.0)):
        if not points:
            return []
        sortie = []
        for k, courant in enumerate(points):
            precedent = points[k - 1]
            dedans_c = signe * (courant[axe] - borne) >= 0.0
            dedans_p = signe * (precedent[axe] - borne) >= 0.0
            if dedans_c != dedans_p:
                t = (borne - precedent[axe]) / (courant[axe] - precedent[axe])
                point = [precedent[0] + t * (courant[0] - precedent[0]), precedent[1] + t * (courant[1] - precedent[1])]
                point[axe] = borne
                sortie.append((point[0], point[1]))
            if dedans_c:
                sortie.append(courant)
        points = sortie
    return points


def _borner_segment(p, q, n0, n1, e0, e1):
    """Segment borné au rectangle (Liang-Barsky) ; None s'il est dehors."""
    t0, t1 = 0.0, 1.0
    dn, de = q[0] - p[0], q[1] - p[1]
    for pente, ecart in ((-dn, p[0] - n0), (dn, n1 - p[0]), (-de, p[1] - e0), (de, e1 - p[1])):
        if pente == 0.0:
            if ecart < 0.0:
                return None
            continue
        t = ecart / pente
        if pente < 0.0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (p[0] + t0 * dn, p[1] + t0 * de), (p[0] + t1 * dn, p[1] + t1 * de)


def _terres(grille: _Grille, journal) -> None:
    """Dessus des terres (triangulés une fois par terre, triangles découpés aux tuiles) et trait de côte."""
    for numero, terre in enumerate(grille.zone.terres):
        anneaux = [terre.points] + list(terre.trous)
        sommets, triangles = trianguler([[(float(n), float(e)) for n, e in a] for a in anneaux])
        locaux: dict[tuple[int, int, int], int] = {}          # (i, j, sommet) → indice dans la tuile
        touchees: set[tuple[int, int]] = set()
        for k in range(0, len(triangles), 3):
            coins = [sommets[triangles[k]], sommets[triangles[k + 1]], sommets[triangles[k + 2]]]
            ns = [c[0] for c in coins]
            es = [c[1] for c in coins]
            for tuile in grille.plage(min(ns), max(ns), min(es), max(es)):
                dedans = all(tuile.n_min <= c[0] <= tuile.n_max and tuile.e_min <= c[1] <= tuile.e_max for c in coins)
                touchees.add((tuile.i, tuile.j))
                if dedans:                                 # triangle entier : sommets partagés
                    indices = []
                    for rang in range(3):
                        cle = (tuile.i, tuile.j, triangles[k + rang])
                        if cle not in locaux:
                            locaux[cle] = tuile.sommet_terre(*coins[rang])
                        indices.append(locaux[cle])
                    tuile.terres_t += indices
                    continue
                morceau = _decouper_polygone(coins, tuile.n_min, tuile.n_max, tuile.e_min, tuile.e_max)
                if len(morceau) < 3:
                    continue
                indices = [tuile.sommet_terre(n, e) for n, e in morceau]
                for r in range(1, len(indices) - 1):          # éventail (polygone convexe)
                    tuile.terres_t += [indices[0], indices[r], indices[r + 1]]
        for anneau in anneaux:
            for k in range(len(anneau)):
                p = (float(anneau[k][0]), float(anneau[k][1]))
                q = (float(anneau[(k + 1) % len(anneau)][0]), float(anneau[(k + 1) % len(anneau)][1]))
                for tuile in grille.plage(min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])):
                    borne = _borner_segment(p, q, tuile.n_min, tuile.n_max, tuile.e_min, tuile.e_max)
                    if borne is not None and borne[0] != borne[1]:
                        tuile.cotes += [_arrondi(borne[0][0]), _arrondi(borne[0][1]), _arrondi(borne[1][0]),
                                        _arrondi(borne[1][1])]
        for cle in touchees:
            grille.tuiles[cle].nombre_terres += 1
    journal(f"Carte en tuiles : {len(grille.zone.terres)} terre(s) découpée(s)")


def _decor(grille: _Grille) -> None:
    """Bâtiments (aplats et bords) et ouvrages (polylignes), rangés dans la tuile de leur centre."""
    decor = grille.zone.decor or {}
    for batiment in decor.get("batiments", []):
        points = [(float(n), float(e)) for n, e in batiment["points"]]
        if len(points) > 1 and points[0] == points[-1]:
            points.pop()
        if len(points) < 3:
            continue
        ns = [p[0] for p in points]
        es = [p[1] for p in points]
        centre = (0.5 * (min(ns) + max(ns)), 0.5 * (min(es) + max(es)))
        if not grille.zone.dans_emprise(*centre):
            continue
        tuile = grille.tuiles[grille.indice(*centre)]
        sommets, triangles = trianguler([points])
        base = len(tuile.batiments_s) // 2
        for n, e in sommets:
            tuile.batiments_s += [_arrondi(n), _arrondi(e)]
        tuile.batiments_t += [base + t for t in triangles]
        for k in range(len(points)):
            a, b = points[k], points[(k + 1) % len(points)]
            tuile.batiments_b += [_arrondi(a[0]), _arrondi(a[1]), _arrondi(b[0]), _arrondi(b[1])]
        tuile.nombre_batiments += 1
    for ouvrage in decor.get("ouvrages", []):
        points = [(float(n), float(e)) for n, e in ouvrage["points"]]
        if len(points) < 2:
            continue
        ns = [p[0] for p in points]
        es = [p[1] for p in points]
        centre = (0.5 * (min(ns) + max(ns)), 0.5 * (min(es) + max(es)))
        if not grille.zone.dans_emprise(*centre):
            continue
        tuile = grille.tuiles[grille.indice(*centre)]
        tuile.ouvrages.append({"nom": str(ouvrage.get("nom", "")), "genre": str(ouvrage.get("genre", "")),
                               "p": [_arrondi(v) for p in points for v in p]})


def _bathymetrie(zone: Zone, tuile: _Tuile, pas: float) -> dict | None:
    """Grille de la tuile : nœuds n_min + k·pas de la tuile jusqu'à son bord (compris), cotes au ZH."""
    if zone.bathymetrie is None:
        return None
    lignes = int(math.ceil((tuile.n_max - tuile.n_min) / pas - 1e-6)) + 1
    colonnes = int(math.ceil((tuile.e_max - tuile.e_min) / pas - 1e-6)) + 1
    axe_n = tuile.n_min + pas * np.arange(lignes)
    axe_e = tuile.e_min + pas * np.arange(colonnes)
    N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
    cotes = np.round(zone.bathymetrie.cotes_carte(N, E), DECIMALES_COTES)
    return {"n_min": _arrondi(tuile.n_min), "e_min": _arrondi(tuile.e_min), "pas": pas, "lignes": lignes,
            "colonnes": colonnes, "cotes": [float(x) + 0.0 for x in cotes.ravel()]}


def _sha256(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _json(donnees: dict) -> bytes:
    return json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def construire(zone: Zone, brut: dict, paquet: Path, journal=print) -> list[dict]:
    """Tuiles et index de la carte des postes (voir l'en-tête) ; rend les fichiers publiés aux postes."""
    r = reglages(brut)
    dossier = Path(paquet) / DOSSIER_TUILES
    dossier.mkdir(parents=True, exist_ok=True)
    for ancien in dossier.glob("*.json"):
        ancien.unlink()
    grille = _Grille(zone, r["taille_tuile"])
    _terres(grille, journal)
    _decor(grille)
    nom = zone.nom
    entrees = []
    total = 0
    for (i, j), tuile in sorted(grille.tuiles.items()):
        donnees = {"format": FORMAT_TUILES, "zone": nom, "i": i, "j": j, "n_min": _arrondi(tuile.n_min),
                   "n_max": _arrondi(tuile.n_max), "e_min": _arrondi(tuile.e_min), "e_max": _arrondi(tuile.e_max)}
        bathymetrie = _bathymetrie(zone, tuile, r["pas_grille"])
        if bathymetrie is not None:
            donnees["bathymetrie"] = bathymetrie
        donnees["terres"] = {"s": tuile.terres_s, "t": tuile.terres_t}
        donnees["cotes"] = tuile.cotes
        donnees["batiments"] = {"s": tuile.batiments_s, "t": tuile.batiments_t, "b": tuile.batiments_b}
        donnees["ouvrages"] = tuile.ouvrages
        octets = _json(donnees)
        relatif = f"{DOSSIER_TUILES}/{i}_{j}.json"
        (Path(paquet) / relatif).write_bytes(octets)
        total += len(octets)
        entrees.append({"i": i, "j": j, "n_c": _arrondi(0.5 * (tuile.n_min + tuile.n_max)),
                        "e_c": _arrondi(0.5 * (tuile.e_min + tuile.e_max)), "chemin": relatif, "taille": len(octets),
                        "sha256": _sha256(octets),
                        "contenu": {"terres": tuile.nombre_terres, "batiments": tuile.nombre_batiments,
                                    "ouvrages": len(tuile.ouvrages)}})
    verticale = brut.get("verticale", {})
    reference = "zéro hydrographique de la zone"
    if "site" in verticale and "zh_ign69" in verticale:
        reference = f"ZH de {verticale['site']} ({float(verticale['zh_ign69']):+.3f} m IGN69)".replace(".", ",")
    attributions = list(zone.attributions)
    index = {"format": FORMAT_TUILES, "zone": nom, "titre": zone.titre, "taille_tuile": r["taille_tuile"],
             "n_min": zone.n_min, "e_min": zone.e_min, "n_max": zone.n_max, "e_max": zone.e_max,
             "lignes": grille.lignes, "colonnes": grille.colonnes, "pas_grille": r["pas_grille"],
             "isobathes": [] if zone.bathymetrie is None else list(zone.bathymetrie.isobathes),
             "reference_verticale": reference, "attributions": attributions,
             "mention": MENTION_NAVIGATION, "tuiles": entrees}
    (Path(paquet) / FICHIER_INDEX).write_bytes(_json(index))
    journal(f"Carte en tuiles : {len(entrees)} tuiles de {r['taille_tuile']:g} m ({grille.lignes} × {grille.colonnes}), "
            f"grille au pas de {r['pas_grille']:g} m, {total} octets")
    return [{"chemin": FICHIER_INDEX, "role": ROLE_CARTE_TUILES, "titre": f"{zone.titre} — carte en tuiles",
             "echelle": 0}]


def _simplifier_anneau(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Anneau (k, 2) simplifié par Douglas-Peucker, fermé implicitement (coupé au point le plus loin du premier)."""
    if len(points) <= 4 or tolerance <= 0.0:
        return points
    loin = int(np.argmax(np.hypot(*(points - points[0]).T)))
    if loin == 0:
        return points[:3]
    premier = _douglas_peucker(points[:loin + 1], tolerance)
    second = _douglas_peucker(np.vstack((points[loin:], points[:1])), tolerance)
    return np.vstack((premier[:-1], second[:-1]))


def _douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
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


def _aire(anneau: np.ndarray) -> float:
    x, y = anneau[:, 0], anneau[:, 1]
    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)))


def allegement_affichage(message: dict, zone: Zone, brut: dict, garder_batiments: bool = False) -> dict:
    """Vue d'ensemble de la carte des postes (`carte/zone_affichage.json`) quand la zone a sa carte en tuiles : même
    message « zone » complet, mais grille au pas `pas_grille_ensemble` (défaut : quatre fois celui des tuiles), terres
    simplifiées à `tolerance_terres_ensemble` (îlots et bassins de moins de AIRE_MIN_ENSEMBLE m² omis) et retriangulées,
    bâtiments retirés (ils sont dans les tuiles ; `garder_batiments` les garde). Balisage, feux, amers, ouvrages et
    alignements restent : ils sont légers et servent aussi au décor 3D simple. `message` n'est pas modifié."""
    r = reglages(brut)
    sortie = dict(message)
    if zone.bathymetrie is not None:
        sortie["bathymetrie"] = zone.bathymetrie.message(r["pas_grille_ensemble"])
    terres = []
    for terre in zone.terres:
        points = _simplifier_anneau(np.asarray(terre.points, dtype=float), r["tolerance_terres_ensemble"])
        if len(points) < 3 or _aire(points) < AIRE_MIN_ENSEMBLE:
            continue
        trous = [t for t in (_simplifier_anneau(np.asarray(a, dtype=float), r["tolerance_terres_ensemble"])
                             for a in terre.trous) if len(t) >= 3 and _aire(t) >= AIRE_MIN_ENSEMBLE]
        entree = {"nom": terre.nom, "points": np.round(points, 2).tolist(), "genre": terre.genre,
                  "altitude": terre.altitude}
        if trous:
            entree["trous"] = [np.round(t, 2).tolist() for t in trous]
        _, triangles = trianguler([[(p[1], p[0]) for p in entree["points"]]]
                                  + [[(p[1], p[0]) for p in t] for t in entree.get("trous", [])])
        if triangles:
            entree["triangles"] = triangles
        terres.append(entree)
    sortie["terres"] = terres
    if "decor" in sortie and not garder_batiments:
        sortie["decor"] = {**sortie["decor"], "batiments": []}
    return sortie
