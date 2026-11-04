# ETDEL © 2026 — extrait OpenStreetMap / OpenSeaMap figé → éléments d'une zone (terres, balisage, feux, ouvrages, décor)
"""Lecture d'un extrait OpenStreetMap au format JSON de l'API Overpass (`out body; >; out skel qt;`) et traduction en
éléments de zone, dans le schéma de zone.toml (`pytheas.commun.bibliotheque`, positions WGS84 à 10⁻⁷ degré près),
pour l'atelier de zones (`pytheas.outils.construire_zone`). Rien n'est reconstitué de mémoire : chaque élément vient
d'un objet de l'extrait (identifiant OSM noté dans le rapport) ; une valeur absente de l'extrait et nécessaire au
simulateur (portée d'un feu, hauteur d'un bâtiment…) prend une valeur ESTIME du paramétrage de la zone, comptée dans le
rapport (`Rapport.estimes`) et signalée dans la table (`estimees`) ; un objet inutilisable est listé (`Rapport.manques`).

Traductions (étiquettes OpenStreetMap et OpenSeaMap : https://wiki.openstreetmap.org/wiki/Seamarks) :
- terres : chemins natural=coastline (terre à gauche du sens de parcours) raccordés par leurs nœuds, découpés par
  l'emprise de la zone, refermés en suivant le bord de l'emprise dans le sens trigonométrique (terre à gauche) ; îles
  (anneaux fermés dans l'emprise) ; bassins enclos (natural=water de genre dock, basin, harbour, canal, lock, bay, ou
  waterway=dock, dont le centre est dans une terre) : trous de la terre qui les contient ;
- jetées et appontements (man_made=pier, groyne, breakwater) : surface fermée non flottante → terre de genre
  « jetee » ; ligne, ou surface flottante → ouvrage (largeur : étiquette width, sinon ESTIME) ;
- bâtiments (building=*) dans la bande des `distance_batiments_m` le long du trait de côte : hauteur (height,
  building:levels × hauteur_etage_m, sinon ESTIME), pied à l'altitude du terrain du MNT ;
- balisage (seamark:type=buoy_* et beacon_*) : genre AISM, forme, couleurs, feu ; feux (seamark:light:*, une ou
  plusieurs lumières numérotées) : caractère, couleur, période, groupe, portée, hauteur, secteurs, phases (séquence
  seamark:light:sequence quand elle est donnée, sinon durées conventionnelles ESTIME) ;
- amers (phares, châteaux d'eau, cheminées, clochers, tours, silos) et objets de la carte S-57 seulement (zones
  réglementées, chenaux, câbles, postes à quai, ducs-d'Albe, grues, stations…).
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.geo import PlanCalcul

DECIMALES_DEGRES = 7


@dataclass
class Extrait:
    """Extrait Overpass : nœuds (id → lat, lon), étiquettes des nœuds, chemins (id → nœuds, étiquettes), relations
    (id → membres, étiquettes), date des données (osm3s.timestamp_osm_base)."""

    noeuds: dict[int, tuple[float, float]]
    etiquettes_noeuds: dict[int, dict]
    chemins: dict[int, tuple[list[int], dict]]
    relations: dict[int, tuple[list[dict], dict]]
    date: str = ""


def lire_overpass(chemin: str | Path) -> Extrait:
    donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    return extrait_depuis_json(donnees)


def extrait_depuis_json(donnees: dict) -> Extrait:
    noeuds, etiquettes, chemins, relations = {}, {}, {}, {}
    for element in donnees.get("elements", []):
        nature, identifiant = element.get("type"), int(element.get("id", 0))
        if nature == "node":
            noeuds[identifiant] = (float(element["lat"]), float(element["lon"]))
            if element.get("tags"):
                etiquettes[identifiant] = dict(element["tags"])
        elif nature == "way":
            # Un chemin peut figurer deux fois (sortie « body » avec ses étiquettes, puis « skel » sans elles, quand
            # il est membre d'une relation) : les étiquettes déjà lues sont gardées.
            deja = chemins.get(identifiant, ([], {}))[1]
            chemins[identifiant] = ([int(n) for n in element.get("nodes", [])], dict(element.get("tags", {})) or deja)
        elif nature == "relation":
            deja = relations.get(identifiant, ([], {}))[1]
            relations[identifiant] = (list(element.get("members", [])), dict(element.get("tags", {})) or deja)
    return Extrait(noeuds, etiquettes, chemins, relations, str(donnees.get("osm3s", {}).get("timestamp_osm_base", "")))


@dataclass
class Rapport:
    """Ce que l'atelier a tiré de l'extrait : comptes par sorte d'élément, valeurs ESTIME employées (sorte → nombre),
    objets inutilisables (texte avec identifiant OSM)."""

    comptes: dict[str, int] = field(default_factory=dict)
    estimes: dict[str, int] = field(default_factory=dict)
    manques: list[str] = field(default_factory=list)

    def compter(self, sorte: str, nombre: int = 1) -> None:
        self.comptes[sorte] = self.comptes.get(sorte, 0) + nombre

    def estimer(self, sorte: str) -> None:
        self.estimes[sorte] = self.estimes.get(sorte, 0) + 1


# --- Géométrie plane (x = e vers l'Est, y = n vers le Nord) ------------------------------------------------------
def aire(anneau: np.ndarray) -> float:
    """Aire algébrique (> 0 : sens trigonométrique) d'un anneau (k, 2) en (x, y)."""
    x, y = anneau[:, 0] - anneau[0, 0], anneau[:, 1] - anneau[0, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def dans_anneau(x: float, y: float, anneau: np.ndarray) -> bool:
    x1, y1 = anneau[:, 0], anneau[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    coupe = (y1 > y) != (y2 > y)
    if not coupe.any():
        return False
    xc = x1[coupe] + (y - y1[coupe]) * (x2[coupe] - x1[coupe]) / (y2[coupe] - y1[coupe])
    return bool(np.count_nonzero(x < xc) % 2)


def centre_interieur(anneau: np.ndarray) -> tuple[float, float]:
    """Point intérieur d'un anneau : milieu du plus large intervalle intérieur sur l'horizontale médiane."""
    y0 = 0.5 * (anneau[:, 1].min() + anneau[:, 1].max()) + 1.234567e-6
    x1, y1 = anneau[:, 0], anneau[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    coupe = (y1 > y0) != (y2 > y0)
    xs = np.sort(x1[coupe] + (y0 - y1[coupe]) * (x2[coupe] - x1[coupe]) / (y2[coupe] - y1[coupe]))
    meilleur, largeur = (float(anneau[0, 0]), float(anneau[0, 1])), -1.0
    for k in range(0, len(xs) - 1, 2):
        if xs[k + 1] - xs[k] > largeur:
            largeur = xs[k + 1] - xs[k]
            meilleur = (0.5 * (xs[k] + xs[k + 1]), y0)
    return meilleur


def douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
    if len(points) < 3 or tolerance <= 0.0:
        return points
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
        longueur = math.hypot(*ab)
        ecarts = (np.hypot(*(milieu - a).T) if longueur == 0.0 else
                  np.abs(ab[0] * (milieu[:, 1] - a[1]) - ab[1] * (milieu[:, 0] - a[0])) / longueur)
        k = int(np.argmax(ecarts))
        if ecarts[k] > tolerance:
            garder[debut + 1 + k] = True
            piles += [(debut, debut + 1 + k), (debut + 1 + k, fin)]
    return points[garder]


def elargir(points: np.ndarray, largeur: float) -> np.ndarray:
    """Polyligne (k, 2) élargie de `largeur` (moitié de chaque côté) : contour fermé (premier point répété), côté
    gauche à l'aller puis côté droit au retour, décalages des sommets selon la bissectrice des deux segments."""
    garder = np.ones(len(points), dtype=bool)
    garder[1:] = np.any(np.diff(points, axis=0) != 0.0, axis=1)
    points = points[garder]
    if len(points) < 2:
        return np.zeros((0, 2))
    directions = np.diff(points, axis=0)
    directions /= np.hypot(directions[:, 0], directions[:, 1])[:, None]
    normales = np.column_stack((-directions[:, 1], directions[:, 0]))
    decalages = np.empty_like(points)
    decalages[0], decalages[-1] = normales[0], normales[-1]
    for k in range(1, len(points) - 1):
        moyenne = normales[k - 1] + normales[k]
        norme = np.hypot(*moyenne)
        if norme < 1e-6:
            decalages[k] = normales[k]
            continue
        moyenne /= norme
        decalages[k] = moyenne / max(float(np.dot(moyenne, normales[k])), 0.3)
    demi = 0.5 * largeur
    gauche = points + demi * decalages
    droite = points - demi * decalages
    return np.vstack((gauche, droite[::-1], gauche[:1]))


def _dedans_rect(x: float, y: float, rect: tuple[float, float, float, float]) -> bool:
    x0, y0, x1, y1 = rect
    return x0 <= x <= x1 and y0 <= y <= y1


def _coupe_segment(p: np.ndarray, q: np.ndarray, rect) -> tuple[float, float] | None:
    """Liang-Barsky : paramètres (t0, t1) de la partie du segment p→q dans le rectangle, ou None."""
    x0, y0, x1, y1 = rect
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pk == 0.0:
            if qk < 0.0:
                return None
            continue
        r = qk / pk
        if pk < 0.0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return t0, t1


def decouper_ligne(points: np.ndarray, rect) -> list[np.ndarray]:
    """Morceaux d'une polyligne dans le rectangle (x0, y0, x1, y1) ; chaque morceau commence et finit sur le bord,
    sauf aux extrémités de la polyligne qui seraient dans le rectangle."""
    morceaux, courant = [], []
    for k in range(len(points) - 1):
        p, q = points[k], points[k + 1]
        coupe = _coupe_segment(p, q, rect)
        if coupe is None:
            if courant:
                morceaux.append(np.array(courant))
                courant = []
            continue
        t0, t1 = coupe
        a = p + t0 * (q - p)
        b = p + t1 * (q - p)
        if not courant:
            courant = [a]
        elif t0 > 0.0:
            morceaux.append(np.array(courant))
            courant = [a]
        courant.append(b)
        if t1 < 1.0:
            morceaux.append(np.array(courant))
            courant = []
    if courant:
        morceaux.append(np.array(courant))
    propres = []
    for morceau in morceaux:
        garder = np.ones(len(morceau), dtype=bool)
        garder[1:] = np.any(np.diff(morceau, axis=0) != 0.0, axis=1)
        morceau = morceau[garder]
        if len(morceau) >= 2:
            propres.append(morceau)
    return propres


def _abscisse_bord(point, rect) -> float:
    """Abscisse curviligne sur le bord du rectangle, dans le sens trigonométrique depuis le coin (x0, y0)."""
    x0, y0, x1, y1 = rect
    largeur, hauteur = x1 - x0, y1 - y0
    x, y = float(point[0]), float(point[1])
    distances = {"bas": abs(y - y0), "droite": abs(x - x1), "haut": abs(y - y1), "gauche": abs(x - x0)}
    cote = min(distances, key=distances.get)
    if cote == "bas":
        return min(max(x - x0, 0.0), largeur)
    if cote == "droite":
        return largeur + min(max(y - y0, 0.0), hauteur)
    if cote == "haut":
        return largeur + hauteur + min(max(x1 - x, 0.0), largeur)
    return 2.0 * largeur + hauteur + min(max(y1 - y, 0.0), hauteur)


def anneaux_terre(chaines: list[np.ndarray], rect) -> tuple[list[np.ndarray], list[np.ndarray], int]:
    """Terres d'un trait de côte (terre à gauche) découpé par le rectangle : (anneaux de terre en sens trigonométrique,
    anneaux d'eau enclos, morceaux inutilisables). Les morceaux qui traversent l'emprise sont refermés le long du bord,
    dans le sens trigonométrique (le rectangle à gauche), jusqu'à l'entrée du morceau suivant."""
    x0, y0, x1, y1 = rect
    perimetre = 2.0 * ((x1 - x0) + (y1 - y0))
    coins = [(0.0, (x0, y0)), (x1 - x0, (x1, y0)), ((x1 - x0) + (y1 - y0), (x1, y1)),
             (2.0 * (x1 - x0) + (y1 - y0), (x0, y1))]
    terres, eaux, rejets = [], [], 0
    morceaux = []
    for chaine in chaines:
        fermee = len(chaine) > 3 and np.array_equal(chaine[0], chaine[-1])
        if fermee and all(_dedans_rect(x, y, rect) for x, y in chaine):
            anneau = chaine[:-1]
            (terres if aire(anneau) > 0.0 else eaux).append(anneau)
            continue
        if fermee:                      # anneau qui traverse le bord : commencé hors du rectangle
            dehors = next((k for k, (x, y) in enumerate(chaine) if not _dedans_rect(x, y, rect)), None)
            chaine = np.vstack((chaine[dehors:-1], chaine[:dehors + 1]))
        for morceau in decouper_ligne(chaine, rect):
            debut_sur_bord = _sur_bord(morceau[0], rect)
            fin_sur_bord = _sur_bord(morceau[-1], rect)
            if debut_sur_bord and fin_sur_bord:
                morceaux.append(morceau)
            else:
                rejets += 1
    restants = list(range(len(morceaux)))
    entrees = [_abscisse_bord(m[0], rect) for m in morceaux]
    sorties = [_abscisse_bord(m[-1], rect) for m in morceaux]
    while restants:
        premier = restants.pop(0)
        anneau = [morceaux[premier]]
        courant = premier
        for _ in range(len(morceaux) + 1):
            t_sortie = sorties[courant]
            candidats = restants + [premier]
            suivant = min(candidats, key=lambda k: ((entrees[k] - t_sortie) % perimetre) or perimetre)
            ecart = (entrees[suivant] - t_sortie) % perimetre
            for t_coin, coin in sorted(coins, key=lambda c: (c[0] - t_sortie) % perimetre):
                if 0.0 < (t_coin - t_sortie) % perimetre < ecart:
                    anneau.append(np.array([coin]))
            if suivant == premier:
                break
            restants.remove(suivant)
            anneau.append(morceaux[suivant])
            courant = suivant
        points = np.vstack(anneau)
        garder = np.ones(len(points), dtype=bool)
        garder[1:] = np.any(np.diff(points, axis=0) != 0.0, axis=1)
        points = points[garder]
        if len(points) > 1 and np.array_equal(points[0], points[-1]):
            points = points[:-1]
        if len(points) >= 3 and aire(points) > 0.0:
            terres.append(points)
        else:
            rejets += 1
    return terres, eaux, rejets


def _sur_bord(point, rect, tolerance: float = 1e-6) -> bool:
    x0, y0, x1, y1 = rect
    x, y = float(point[0]), float(point[1])
    return min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y1)) <= tolerance


def raccorder(chemins: list[list[int]]) -> list[list[int]]:
    """Chemins (listes d'identifiants de nœuds) raccordés bout à bout dans leur sens : chaînes ouvertes et anneaux."""
    restants = [list(c) for c in chemins if len(c) >= 2]
    chaines = []
    while restants:
        chaine = restants.pop(0)
        progres = True
        while progres and chaine[0] != chaine[-1]:
            progres = False
            for k, autre in enumerate(restants):
                if autre[0] == chaine[-1]:
                    chaine = chaine + autre[1:]
                elif autre[-1] == chaine[0]:
                    chaine = autre + chaine[1:]
                else:
                    continue
                restants.pop(k)
                progres = True
                break
        chaines.append(chaine)
    return chaines


def raccorder_sans_sens(chemins: list[list[int]]) -> list[list[int]]:
    """Comme `raccorder`, en retournant un chemin au besoin (membres d'un multipolygone)."""
    restants = [list(c) for c in chemins if len(c) >= 2]
    anneaux = []
    while restants:
        chaine = restants.pop(0)
        progres = True
        while progres and chaine[0] != chaine[-1]:
            progres = False
            for k, autre in enumerate(restants):
                if autre[0] == chaine[-1]:
                    chaine = chaine + autre[1:]
                elif autre[-1] == chaine[-1]:
                    chaine = chaine + autre[::-1][1:]
                elif autre[-1] == chaine[0]:
                    chaine = autre + chaine[1:]
                elif autre[0] == chaine[0]:
                    chaine = autre[::-1] + chaine[1:]
                else:
                    continue
                restants.pop(k)
                progres = True
                break
        if chaine[0] == chaine[-1] and len(chaine) >= 4:
            anneaux.append(chaine)
    return anneaux


# --- Étiquettes ---------------------------------------------------------------------------------------------------
COULEURS_OSM = {"white": "blanc", "red": "rouge", "green": "vert", "yellow": "jaune", "black": "noir",
                "orange": "orange", "blue": "bleu", "grey": "gris", "brown": "brun", "violet": "violet"}
COULEURS_FEU = {"white": "blanc", "red": "rouge", "green": "vert", "yellow": "jaune"}
LETTRES_COULEURS = {"blanc": "W", "rouge": "R", "vert": "G", "jaune": "Y"}
FORMES_OSM = {"pillar": "charpente", "can": "cylindrique", "conical": "conique", "spar": "espar",
              "spherical": "spherique", "barrel": "tonne", "super-buoy": "super_bouee", "ice_buoy": "bouee_glace",
              "tower": "tourelle", "lattice": "treillis", "pile": "pieu", "post": "pieu", "stake": "perche",
              "pole": "perche", "perch": "perche", "withy": "perche", "cairn": "cairn", "buoyant": "bouee"}
CARACTERES_OSM = {"F": "F", "Fl": "Fl", "LFl": "LFl", "Q": "Q", "VQ": "VQ", "UQ": "UQ", "Iso": "Iso", "Oc": "Oc",
                  "IQ": "IQ", "IVQ": "IVQ", "Mo": "Mo", "Al": "Al", "Q+LFl": "Q+LFl", "VQ+LFl": "VQ+LFl"}


def nombre_osm(texte: str | None) -> float | None:
    """« 12 », « 12.5 », « 12,5 m » → nombre ; None si absent ou illisible."""
    if texte is None:
        return None
    trouve = re.match(r"^\s*(-?\d+(?:[.,]\d+)?)", str(texte))
    return float(trouve.group(1).replace(",", ".")) if trouve else None


def couleurs_osm(texte: str | None) -> str:
    """« black;yellow » → « noir,jaune » (couleurs inconnues ou vides omises)."""
    if not texte:
        return ""
    return ",".join(COULEURS_OSM[c.strip()] for c in str(texte).split(";") if c.strip() in COULEURS_OSM)


def sequence_en_phases(sequence: str) -> list[float] | None:
    """seamark:light:sequence « 0.4+(2.1)+0.4+(7.1) » → [0.4, 2.1, 0.4, 7.1] (lumière, obscurité, …) ; None si
    illisible ou de nombre impair."""
    morceaux = [m.strip() for m in str(sequence).split("+") if m.strip()]
    phases = []
    for morceau in morceaux:
        valeur = nombre_osm(morceau.strip("() "))
        if valeur is None or valeur <= 0.0:
            return None
        phases.append(valeur)
    return phases if phases and len(phases) % 2 == 0 else None


def phases_conventionnelles(caractere: str, groupe: int, periode: float | None, parametres: dict) -> list[float]:
    """Durées lumière/obscurité d'un feu sans séquence publiée, d'après son caractère (AISM, Recommandation E-110) ;
    ESTIME : durée d'un éclat, d'un éclat long et d'une occultation (`parametres`), le reste de la période en obscurité
    (ou en lumière pour un feu à occultations)."""
    eclat = float(parametres.get("duree_eclat_s", 0.5))
    eclat_long = float(parametres.get("duree_eclat_long_s", 2.0))
    occultation = float(parametres.get("duree_occultation_s", 1.0))
    if caractere == "F":
        return []
    if caractere in ("Q", "VQ", "UQ", "IQ", "IVQ"):
        demi = {"Q": 0.5, "VQ": 0.25, "UQ": 0.125, "IQ": 0.5, "IVQ": 0.25}[caractere]    # 60, 120, 240 par min
        if periode is None or groupe <= 1:
            return [demi, demi]
        phases = [demi, demi] * groupe
        phases[-1] = max(periode - demi * (2 * groupe - 1), demi)
        return phases
    if periode is None or periode <= 0.0:
        return []
    if caractere == "Iso":
        return [periode / 2.0, periode / 2.0]
    groupe = max(groupe, 1)
    intervalle = float(parametres.get("intervalle_groupe_s", 1.0))
    if caractere == "Oc":
        # Lumière longue, puis `groupe` occultations séparées par des lumières de `intervalle`.
        lumiere = periode - groupe * occultation - (groupe - 1) * intervalle
        if lumiere <= 0.0:
            return [periode * 0.75, periode * 0.25]
        phases = []
        for k in range(groupe):
            phases += [lumiere if k == 0 else intervalle, occultation]
        return phases
    duree = eclat_long if caractere == "LFl" else eclat
    phases = []
    for k in range(groupe):
        phases += [duree, intervalle]
    phases[-1] = max(periode - sum(phases[:-1]), duree)
    return phases


def texte_caractere(caractere: str, groupe: str, couleurs: list[str], periode: float | None) -> str:
    """« Fl », « 2 », ['rouge'], 6 → « Fl(2) R 6s » (texte du Livre des feux)."""
    rythme = caractere + (f"({groupe})" if groupe and caractere not in ("F",) and groupe not in ("1",) else "")
    lettres = "".join(LETTRES_COULEURS.get(c, "") for c in couleurs)
    morceaux = [rythme] + ([lettres] if lettres else []) + ([f"{periode:g}s"] if periode else [])
    return " ".join(morceaux)


# --- Constructeur des éléments ---------------------------------------------------------------------------------------
GENRES_BOUEES = {"buoy_lateral": "laterale", "beacon_lateral": "laterale", "buoy_cardinal": "cardinale",
                 "beacon_cardinal": "cardinale", "buoy_safe_water": "eaux_saines", "beacon_safe_water": "eaux_saines",
                 "buoy_isolated_danger": "danger_isole", "beacon_isolated_danger": "danger_isole",
                 "buoy_special_purpose": "speciale", "beacon_special_purpose": "speciale"}
NOMS_AMERS = {"phare": "Phare", "chateau_eau": "Château d'eau", "cheminee": "Cheminée", "tour": "Tour", "silo": "Silo"}
CARDINALES = {"north": "cardinale_nord", "east": "cardinale_est", "south": "cardinale_sud", "west": "cardinale_ouest"}
LATERALES = {"port": "laterale_babord", "starboard": "laterale_tribord"}
EAUX_ENCLOSES = {"dock", "basin", "harbour", "canal", "lock", "bay"}
# J11c : fleuve en amont de la fin du trait de côte (la Seine au-delà de 0,364 E dans l'extrait) : polygones
# natural=water + water=river (et waterway=riverbank), découpés en morceaux contigus dans OpenStreetMap, gardés en trous
# de la terre ; un morceau qui touche le trait de côte (ligne de fermeture commune) ou un morceau voisin (bords communs)
# est gardé : les bords confondus se comptent deux fois dans la règle pair-impair, l'eau reste continue.
EAUX_FLEUVE = {"river", "stream_pool", "oxbow"}
PART_FLEUVE_DANS_TERRE = 0.9     # part des sommets d'un morceau de fleuve dans la terre pour le garder (ESTIME)
# Objets de la carte S-57 seulement (seamark:type OpenSeaMap → classe S-57 ; points, lignes ou surfaces).
CLASSES_CARTE = {"restricted_area": "RESARE", "dumping_ground": "DMPGRD", "inshore_traffic_zone": "ISTZNE",
                 "separation_zone": "TSEZNE", "separation_line": "TSELNE", "separation_lane": "TSSLPT",
                 "cable_submarine": "CBLSUB", "pipeline_submarine": "PIPSOL", "harbour": "HRBFAC",
                 "pilot_boarding": "PILBOP", "berth": "BERTHS", "mooring": "MORFAC", "crane": "CRANES",
                 "radar_station": "RADSTA", "signal_station_traffic": "SISTAT", "rescue_station": "RSCSTA",
                 "gate": "GATCON", "lock_basin": "LOKBSN", "pile": "PILPNT", "building": "BUISGL", "tank": "SILTNK",
                 "anchorage": "ACHARE", "fairway": "FAIRWY", "dredged_area": "DRGARE", "recommended_track": "RECTRC",
                 "navigation_line": "NAVLNE", "wreck": "WRECKS", "obstruction": "OBSTRN", "rock": "UWTROC",
                 "communication_area": None}


class ConstructeurOSM:
    """Éléments d'une zone tirés d'un extrait : `construire()` → (éléments au schéma de zone.toml, rapport)."""

    def __init__(self, extrait: Extrait, plan: PlanCalcul, emprise: dict, parametres: dict,
                 altitude_terrain=None) -> None:
        self.x = extrait
        self.plan = plan
        self.rect = (float(emprise["e_min"]), float(emprise["n_min"]), float(emprise["e_max"]), float(emprise["n_max"]))
        self.p = dict(parametres)
        # altitude_terrain(lat, lon) → altitude (m au-dessus du ZH) du terrain, ou None : pied des bâtiments.
        self.altitude_terrain = altitude_terrain
        self.rapport = Rapport()
        self.noms: set[str] = set()

    # --- Outils ---
    def plan_de(self, ids: list[int]) -> np.ndarray:
        """Points (x = e, y = n) des nœuds connus d'un chemin."""
        latlon = np.array([self.x.noeuds[i] for i in ids if i in self.x.noeuds], dtype=float)
        if latlon.size == 0:
            return np.zeros((0, 2))
        n, e = self.plan.vers_plan(latlon[:, 0], latlon[:, 1])
        return np.column_stack((np.atleast_1d(e), np.atleast_1d(n)))

    def wgs84(self, points: np.ndarray) -> list[list[float]]:
        lat, lon = self.plan.vers_wgs84(points[:, 1], points[:, 0])
        return [[round(float(a), DECIMALES_DEGRES), round(float(b), DECIMALES_DEGRES)]
                for a, b in zip(np.atleast_1d(lat), np.atleast_1d(lon))]

    def dans_emprise(self, lat: float, lon: float) -> bool:
        n, e = self.plan.vers_plan(lat, lon)
        return _dedans_rect(float(e), float(n), self.rect)

    def nom_unique(self, nom: str) -> str:
        base, k = nom, 2
        while nom in self.noms:
            nom = f"{base} ({k})"
            k += 1
        self.noms.add(nom)
        return nom

    def anneau_chemin(self, ids: list[int]) -> np.ndarray | None:
        if len(ids) < 4 or ids[0] != ids[-1]:
            return None
        points = self.plan_de(ids[:-1])
        return points if len(points) >= 3 else None

    # --- Construction ---
    def construire(self) -> tuple[dict, Rapport]:
        terres = self.terres()
        elements = {"terres": terres, "balises": [], "feux": [], "amers": [], "batiments": [], "ouvrages": [],
                    "alignements": [], "carte": {"points": [], "lignes": [], "surfaces": []}}
        nombre_terres = len(terres)
        self.jetees(elements)
        corriger_jetees = getattr(self, "corriger_jetees", None)
        if corriger_jetees is not None:              # 0.23.0 : une jetée d'OSM ne referme pas une ouverture de la carte
            elements["terres"] = terres[:nombre_terres] + corriger_jetees(terres[nombre_terres:])
        self.balisage(elements)
        self.amers(elements)
        self.batiments(elements)
        self.objets_carte(elements)
        return elements, self.rapport

    def terres(self) -> list[dict]:
        p = self.p
        cotes = [ids for ids, tags in self.x.chemins.values() if tags.get("natural") == "coastline"]
        chaines = [self.plan_de(c) for c in raccorder(cotes)]
        chaines = [douglas_peucker(c, float(p.get("simplification_cote_m", 0.5))) if not np.array_equal(c[0], c[-1])
                   else c for c in chaines if len(c) >= 2]
        terres, eaux, rejets = anneaux_terre(chaines, self.rect)
        if rejets:
            self.rapport.manques.append(f"trait de côte : {rejets} morceau(x) sans raccord au bord de l'emprise, ignorés")
        # Bassins enclos : natural=water (genres d'eau portuaires) et waterway=dock, chemins fermés et multipolygones.
        candidats = []
        for identifiant, (ids, tags) in self.x.chemins.items():
            if self._eau_enclose(tags) or self._fleuve(tags):
                anneau = self.anneau_chemin(ids)
                if anneau is not None and self._fleuve(tags):      # J11c : fleuve coupé au bord de l'emprise
                    anneau = self._surface_dans_emprise(anneau)
                if anneau is not None:
                    candidats.append((f"chemin {identifiant}", tags.get("name", ""), anneau, self._fleuve(tags)))
        for identifiant, (membres, tags) in self.x.relations.items():
            if (self._eau_enclose(tags) or self._fleuve(tags)) and tags.get("type") == "multipolygon":
                exterieurs = [self.x.chemins[m["ref"]][0] for m in membres
                              if m.get("type") == "way" and m.get("role", "outer") in ("outer", "")
                              and m["ref"] in self.x.chemins]
                for anneau_ids in raccorder_sans_sens(exterieurs):
                    anneau = self.anneau_chemin(anneau_ids)
                    if anneau is not None and self._fleuve(tags):
                        anneau = self._surface_dans_emprise(anneau)
                    if anneau is not None:
                        candidats.append((f"relation {identifiant}", tags.get("name", ""), anneau,
                                          self._fleuve(tags)))
        aire_min = float(p.get("aire_bassin_min_m2", 1000.0))
        candidats = [c for c in candidats if abs(aire(c[2])) >= aire_min]
        candidats.sort(key=lambda c: -abs(aire(c[2])))
        trous: dict[int, list[np.ndarray]] = {}
        gardes: list[np.ndarray] = []
        for origine, nom, anneau, fleuve in candidats:
            cx, cy = centre_interieur(anneau)
            hote = next((k for k, t in enumerate(terres) if dans_anneau(cx, cy, t)), None)
            if hote is None:
                continue                              # eau hors de la terre : déjà de l'eau par le trait de côte
            if any(dans_anneau(cx, cy, g) for g in gardes):
                continue                              # bassin déjà compté (polygones superposés)
            if fleuve:
                # Morceau de fleuve : sommets sur la ligne de fermeture du trait de côte ou sur le bord d'un morceau
                # voisin admis (la règle pair-impair est indécise sur un bord).
                echantillon = anneau[::max(1, len(anneau) // 200)]
                dedans = sum(dans_anneau(x, y, terres[hote]) for x, y in echantillon)
                if dedans < PART_FLEUVE_DANS_TERRE * len(echantillon):
                    self.rapport.manques.append(f"fleuve {nom or '(sans nom)'} ({origine}) : hors de la terre, ignoré")
                    continue
                gardes.append(anneau)
                trous.setdefault(hote, []).append(anneau)
                self.rapport.compter("morceaux de fleuve")
                continue
            if not all(dans_anneau(x, y, terres[hote]) for x, y in anneau[::max(1, len(anneau) // 50)]):
                self.rapport.manques.append(f"bassin {nom or '(sans nom)'} ({origine}) : à cheval sur le trait de "
                                            f"côte, ignoré")
                continue
            if any(dans_anneau(x, y, g) for g in gardes for x, y in anneau[::max(1, len(anneau) // 20)]):
                continue
            gardes.append(anneau)
            trous.setdefault(hote, []).append(anneau)
            self.rapport.compter("bassins enclos")
        altitude = float(p.get("altitude_terre_m", 10.0))
        sortie = []
        for k, anneau in enumerate(terres):
            self.rapport.compter("terres")
            sortie.append({"nom": self.nom_unique(p.get("nom_terre", "Terre") if k == 0 else
                                                  f"{p.get('nom_terre', 'Terre')} {k + 1}"),
                           "genre": "cote", "altitude": altitude, "points": self.wgs84(anneau),
                           "trous": [self.wgs84(t) for t in trous.get(k, [])]})
        for anneau in eaux:
            self.rapport.manques.append("anneau d'eau enclos dans le trait de côte : ignoré (non traité)")
        self._anneaux_terre = terres
        corriger = getattr(self, "corriger_terres", None)
        if corriger is not None:                     # 0.23.0 : corrections des ports (pytheas.outils.ports_shom)
            sortie = corriger(sortie)
            self._anneaux_terre = [self.plan_points(t["points"]) for t in sortie]
        return sortie

    def plan_points(self, points: list) -> np.ndarray:
        latlon = np.asarray(points, dtype=float)
        n, e = self.plan.vers_plan(latlon[:, 0], latlon[:, 1])
        return np.column_stack((e, n))

    @staticmethod
    def _eau_enclose(tags: dict) -> bool:
        return (tags.get("natural") == "water" and tags.get("water") in EAUX_ENCLOSES) or \
            tags.get("waterway") == "dock" or (tags.get("natural") == "water" and "harbour" in tags)

    @staticmethod
    def _fleuve(tags: dict) -> bool:
        """J11c : morceau de fleuve (natural=water + water=river, ou waterway=riverbank)."""
        return (tags.get("natural") == "water" and tags.get("water") in EAUX_FLEUVE) or \
            tags.get("waterway") == "riverbank"

    def a_terre(self, x: float, y: float) -> bool:
        return any(dans_anneau(x, y, t) for t in getattr(self, "_anneaux_terre", []))

    def jetees(self, elements: dict) -> None:
        p = self.p
        for identifiant, (ids, tags) in self.x.chemins.items():
            genre = tags.get("man_made")
            if genre not in ("pier", "groyne", "breakwater"):
                continue
            points = self.plan_de(ids)
            if len(points) < 2 or not any(_dedans_rect(x, y, self.rect) for x, y in points):
                continue
            nom = tags.get("name", "") or tags.get("seamark:name", "")
            flottant = tags.get("floating") == "yes"
            ferme = len(ids) >= 4 and ids[0] == ids[-1]
            hauteur = nombre_osm(tags.get("height"))
            if ferme and not flottant and abs(aire(points[:-1])) > 1.0:
                anneau = points[:-1]
                if aire(anneau) < 0.0:
                    anneau = anneau[::-1]
                elements["terres"].append({"nom": self.nom_unique(nom or "Jetée"), "genre": "jetee",
                                           "altitude": float(p.get("altitude_jetee_m", 10.0)),
                                           "points": self.wgs84(anneau)})
                self.rapport.estimer("altitude des jetées (surfaces)")
                self.rapport.compter("jetées (surfaces)")
                continue
            largeur = nombre_osm(tags.get("width"))
            if largeur is None:
                largeur = float(p.get("largeur_ouvrage_m", {"groyne": 2.0}.get(genre, 3.0))
                                if not isinstance(p.get("largeur_ouvrage_m"), dict)
                                else p["largeur_ouvrage_m"].get(genre, 3.0))
                self.rapport.estimer("largeur des jetées, épis et appontements (lignes)")
            if hauteur is None:
                hauteur = float(p.get("hauteur_ouvrage_m", 2.0))
                self.rapport.estimer("hauteur des ouvrages")
            sorte = {"pier": "appontement" if flottant else "jetee", "groyne": "epi", "breakwater": "digue"}[genre]
            # Ouvrage dans l'eau des deux côtés : contour fermé (ligne élargie de sa largeur), obstacle plein pour les
            # contacts (pytheas.serveur.physique.contact), comme un duc-d'Albe.
            contour = points if ferme else elargir(points, largeur)
            if len(contour) < 4:
                continue
            anneau = self.wgs84(contour)
            if anneau[0] != anneau[-1]:
                anneau.append(list(anneau[0]))
            elements["ouvrages"].append({"nom": nom, "genre": sorte, "base": float(p.get("base_ouvrage_m", 8.0)),
                                         "hauteur": hauteur, "largeur": largeur, "points": anneau})
            self.rapport.compter(f"ouvrages ({sorte})")

    # --- Balisage et feux ---
    def feux_de(self, tags: dict, nom: str) -> list[dict]:
        """Feux d'un objet OpenSeaMap (seamark:light:* ou seamark:light:<n>:*), regroupés par caractère : un feu par
        caractère, ses lumières de couleurs différentes devenant ses secteurs."""
        lumieres = {}
        for cle, valeur in tags.items():
            trouve = re.match(r"^seamark:light:(?:(\d+):)?([a-z_]+)$", cle)
            if trouve:
                lumieres.setdefault(trouve.group(1) or "0", {})[trouve.group(2)] = valeur
        feux: dict[tuple, dict] = {}
        for _, l in sorted(lumieres.items()):
            caractere = CARACTERES_OSM.get(str(l.get("character", "")).strip())
            if caractere is None:
                if l:
                    self.rapport.manques.append(f"feu de {nom} : caractère « {l.get('character', '')} » non traité")
                continue
            if l.get("exhibition") == "fog":
                self.rapport.manques.append(f"feu de {nom} : allumé par temps de brume seulement, non représenté")
                continue
            couleurs = [COULEURS_FEU[c] for c in str(l.get("colour", "")).split(";") if c in COULEURS_FEU]
            if not couleurs:
                self.rapport.manques.append(f"feu de {nom} : couleur absente, non représenté")
                continue
            groupe = str(l.get("group", "")).strip()
            periode = nombre_osm(l.get("period"))
            cle = (caractere, groupe, periode)
            feu = feux.get(cle)
            if feu is None:
                estimees = []
                portee = nombre_osm(l.get("range"))
                if portee is None or portee <= 0.0:
                    portee = float(self.p.get("portee_defaut_milles", 3.0))
                    estimees.append("portee_milles")
                    self.rapport.estimer("portée nominale des feux")
                hauteur = nombre_osm(l.get("height"))
                if hauteur is None:
                    hauteur = float(self.p.get("hauteur_feu_bouee_m", 4.0))
                    estimees.append("hauteur")
                    self.rapport.estimer("hauteur des feux")
                phases = sequence_en_phases(l["sequence"]) if l.get("sequence") else None
                if phases is None:
                    phases = phases_conventionnelles(caractere, int(nombre_osm(groupe) or 1), periode, self.p)
                    if caractere != "F":
                        estimees.append("phases")
                        self.rapport.estimer("phases des feux (sans séquence publiée)")
                if caractere == "Al":
                    estimees.append("phases")
                feu = {"hauteur": hauteur, "couleur": couleurs[0], "portee_milles": portee, "phases": phases,
                       "caractere": texte_caractere(caractere, groupe, couleurs, periode), "secteurs": []}
                if estimees:
                    feu["estimees"] = sorted(set(estimees))
                if l.get("reference"):
                    feu["reference"] = str(l["reference"])
                feux[cle] = feu
            debut, fin = nombre_osm(l.get("sector_start")), nombre_osm(l.get("sector_end"))
            if debut is not None and fin is not None:
                feu["secteurs"].append({"debut_deg": debut % 360.0, "fin_deg": fin % 360.0, "couleur": couleurs[0]})
                portee = nombre_osm(l.get("range"))
                if portee is not None and portee > feu["portee_milles"]:
                    feu["portee_milles"] = portee
            elif l.get("orientation") and l.get("category") == "directional":
                orientation = nombre_osm(l["orientation"])
                if orientation is not None:
                    # Feu directionnel sans secteur publié : secteur de ±2° autour de son orientation (ESTIME).
                    demi = float(self.p.get("demi_secteur_directionnel_deg", 2.0))
                    feu["secteurs"].append({"debut_deg": (orientation - demi) % 360.0,
                                            "fin_deg": (orientation + demi) % 360.0, "couleur": couleurs[0]})
                    self.rapport.estimer("secteurs des feux directionnels")
        sortie = list(feux.values())
        for feu in sortie:
            if feu["secteurs"]:
                couleurs = {s["couleur"] for s in feu["secteurs"]}
                lettres = "".join(LETTRES_COULEURS[c] for c in ("blanc", "rouge", "vert", "jaune") if c in couleurs)
                feu["caractere"] = re.sub(r" [WRGY]+ ", f" {lettres} ", feu["caractere"]) \
                    if re.search(r" [WRGY]+ ", feu["caractere"]) else feu["caractere"]
        return sortie

    def balisage(self, elements: dict) -> None:
        for identifiant, tags in sorted(self.x.etiquettes_noeuds.items()):
            sorte = tags.get("seamark:type", "")
            lat, lon = self.x.noeuds[identifiant]
            if not self.dans_emprise(lat, lon):
                continue
            nom_osm = tags.get("seamark:name") or tags.get("name") or ""
            if sorte in GENRES_BOUEES:
                self._marque(elements, identifiant, tags, sorte, lat, lon, nom_osm)
            elif sorte in ("light_minor", "light_major", "landmark", "light_vessel", "light_float") or (
                    tags.get("man_made") == "lighthouse" and any(k.startswith("seamark:light") for k in tags)):
                self._feu_a_terre(elements, identifiant, tags, sorte, lat, lon, nom_osm)
        for identifiant, (ids, tags) in self.x.chemins.items():
            sorte = tags.get("seamark:type", "")
            if sorte in ("landmark", "light_minor", "light_major") and any(k.startswith("seamark:light") for k in tags):
                points = self.plan_de(ids[:-1] if ids[0] == ids[-1] else ids)
                if len(points) == 0:
                    continue
                centre = points.mean(axis=0)
                lat, lon = self.plan.vers_wgs84(centre[1], centre[0])
                if self.dans_emprise(float(lat), float(lon)):
                    self._feu_a_terre(elements, identifiant, tags, sorte, round(float(lat), DECIMALES_DEGRES),
                                      round(float(lon), DECIMALES_DEGRES), tags.get("seamark:name") or
                                      tags.get("name") or "")

    def _marque(self, elements, identifiant, tags, sorte, lat, lon, nom_osm) -> None:
        famille = GENRES_BOUEES[sorte]
        cle = sorte
        categorie = tags.get(f"seamark:{cle}:category", "")
        if famille == "laterale":
            genre = LATERALES.get(categorie)
        elif famille == "cardinale":
            genre = CARDINALES.get(categorie)
        else:
            genre = famille
        if genre is None:
            self.rapport.manques.append(f"{sorte} sans catégorie (nœud OSM {identifiant}, {lat:.5f} N "
                                        f"{lon:.5f} E{', ' + nom_osm if nom_osm else ''}) : nature inconnue, "
                                        f"portée sur la carte seulement")
            elements["carte"]["points"].append({"classe": "BCNLAT" if sorte.startswith("beacon") else "BOYLAT",
                                                "lat": lat, "lon": lon, "attributs": {"OBJNAM": nom_osm} if nom_osm
                                                else {}, "source": f"node/{identifiant}"})
            return
        forme = FORMES_OSM.get(tags.get(f"seamark:{cle}:shape", ""), "")
        if not forme:
            forme = "tourelle" if sorte.startswith("beacon") else ""
        balise = {"nom": self.nom_unique(nom_osm or genre.replace("_", " ").capitalize()),
                  "genre": genre, "lat": lat, "lon": lon, "forme": forme,
                  "couleurs": couleurs_osm(tags.get(f"seamark:{cle}:colour"))}
        feux = self.feux_de(tags, balise["nom"])
        if feux:
            balise["feu"] = feux[0]
            for k, autre in enumerate(feux[1:], 2):
                elements["feux"].append({"nom": self.nom_unique(f"{balise['nom']} feu {k}"), "lat": lat, "lon": lon,
                                         "support": "tourelle" if sorte.startswith("beacon") else "mat", **autre})
        elements["balises"].append(balise)
        self.rapport.compter("balises")
        if feux:
            self.rapport.compter("feux (balises)", len(feux))
        if not nom_osm:
            self.rapport.manques.append(f"{sorte} {genre} sans nom (nœud OSM {identifiant}) : nommée d'après son genre")

    def _feu_a_terre(self, elements, identifiant, tags, sorte, lat, lon, nom_osm) -> None:
        nom = nom_osm or "Feu"
        feux = self.feux_de(tags, nom)
        categorie = tags.get("seamark:landmark:category", "")
        support = "phare" if tags.get("man_made") == "lighthouse" or categorie == "tower" else (
            "tourelle" if categorie in ("tower",) else "mat")
        for k, feu in enumerate(feux):
            elements["feux"].append({"nom": self.nom_unique(nom if k == 0 else f"{nom} {k + 1}"), "lat": lat,
                                     "lon": lon, "support": support, **feu})
            self.rapport.compter("feux à terre")
        hauteur = nombre_osm(tags.get("height")) or nombre_osm(tags.get("seamark:landmark:height"))
        if sorte == "landmark" and hauteur:
            elements["amers"].append({"nom": self.nom_unique(f"{nom} (amer)"),
                                      "genre": "phare" if support == "phare" else "tour", "lat": lat, "lon": lon,
                                      "base": 0.0, "hauteur": hauteur})
            self.rapport.compter("amers")

    # --- Amers ---
    def amers(self, elements: dict) -> None:
        genres = {"lighthouse": "phare", "water_tower": "chateau_eau", "chimney": "cheminee", "tower": "tour",
                  "silo": "silo"}
        deja = {(a["lat"], a["lon"]) for a in elements["amers"]} | {(f["lat"], f["lon"]) for f in elements["feux"]}
        objets = [(i, [i], t, "node") for i, t in self.x.etiquettes_noeuds.items()]
        objets += [(i, ids, t, "way") for i, (ids, t) in self.x.chemins.items()]
        for identifiant, ids, tags, nature in objets:
            genre = genres.get(tags.get("man_made", ""))
            if genre is None or tags.get("tower:type") in ("communication", "lighting"):
                continue
            if genre == "tour" and tags.get("tower:type") not in ("bell_tower", "observation", None):
                continue
            hauteur = nombre_osm(tags.get("height"))
            if hauteur is None:
                continue                                  # amer sans hauteur : non représenté (rien d'inventé)
            points = self.plan_de(ids[:-1] if nature == "way" and len(ids) > 1 and ids[0] == ids[-1] else ids)
            if len(points) == 0:
                continue
            centre = points.mean(axis=0)
            lat, lon = self.plan.vers_wgs84(centre[1], centre[0])
            lat, lon = round(float(lat), DECIMALES_DEGRES), round(float(lon), DECIMALES_DEGRES)
            if not _dedans_rect(centre[0], centre[1], self.rect) or (lat, lon) in deja:
                continue
            nom = tags.get("name") or tags.get("seamark:name") or NOMS_AMERS.get(genre, genre)
            base = self.altitude_terrain(lat, lon) if self.altitude_terrain else None
            elements["amers"].append({"nom": self.nom_unique(nom), "genre": genre, "lat": lat, "lon": lon,
                                      "base": max(0.0, round(base, 1)) if base is not None else 0.0,
                                      "hauteur": hauteur})
            self.rapport.compter("amers")

    # --- Bâtiments ---
    def batiments(self, elements: dict) -> None:
        p = self.p
        distance = float(p.get("distance_batiments_m", 600.0))
        etage = float(p.get("hauteur_etage_m", 3.0))
        defaut = float(p.get("hauteur_batiment_m", 8.0))
        cotes = np.vstack(self._anneaux_terre) if getattr(self, "_anneaux_terre", None) else np.zeros((0, 2))
        # Bord de l'emprise exclu : seuls les points du vrai trait de côte comptent.
        x0, y0, x1, y1 = self.rect
        if len(cotes):
            loin_du_bord = np.minimum.reduce([cotes[:, 0] - x0, x1 - cotes[:, 0], cotes[:, 1] - y0,
                                              y1 - cotes[:, 1]]) > 1.0
            cotes = cotes[loin_du_bord]
        cellule = max(distance, 50.0)
        grille: dict[tuple[int, int], list[int]] = {}
        for k, (x, y) in enumerate(cotes):
            grille.setdefault((int(x // cellule), int(y // cellule)), []).append(k)
        for identifiant, (ids, tags) in self.x.chemins.items():
            if "building" not in tags or tags.get("building") in ("roof", "no") or len(ids) < 4 or ids[0] != ids[-1]:
                continue
            anneau = self.plan_de(ids[:-1])
            if len(anneau) < 3 or abs(aire(anneau)) < 1.0:
                continue
            cx, cy = anneau.mean(axis=0)
            if not _dedans_rect(cx, cy, self.rect):
                continue
            proches = [k for i in (-1, 0, 1) for j in (-1, 0, 1)
                       for k in grille.get((int(cx // cellule) + i, int(cy // cellule) + j), [])]
            if not proches or float(np.min(np.hypot(cotes[proches, 0] - cx, cotes[proches, 1] - cy))) > distance:
                continue
            hauteur = nombre_osm(tags.get("height"))
            if hauteur is None:
                niveaux = nombre_osm(tags.get("building:levels"))
                if niveaux is not None and niveaux > 0:
                    hauteur = niveaux * etage
                    self.rapport.estimer("hauteur des bâtiments (niveaux × hauteur d'étage)")
                else:
                    hauteur = defaut
                    self.rapport.estimer("hauteur des bâtiments (sans hauteur ni niveaux)")
            if hauteur <= 0.0:
                continue
            lat, lon = self.plan.vers_wgs84(cy, cx)
            base = self.altitude_terrain(float(lat), float(lon)) if self.altitude_terrain else None
            if base is None:
                base = float(p.get("altitude_terre_m", 10.0))
                self.rapport.estimer("pied des bâtiments hors du MNT")
            elements["batiments"].append({"nom": tags.get("name", ""), "genre": tags.get("building", ""),
                                          "base": max(0.0, round(float(base), 1)), "hauteur": round(hauteur, 1),
                                          "points": self.wgs84(anneau if aire(anneau) > 0 else anneau[::-1])})
            self.rapport.compter("bâtiments")

    # --- Objets de la carte seulement ---
    def objets_carte(self, elements: dict) -> None:
        carte = elements["carte"]
        for identifiant, tags in sorted(self.x.etiquettes_noeuds.items()):
            sorte = tags.get("seamark:type", "")
            classe = CLASSES_CARTE.get(sorte)
            if classe is None:
                continue
            lat, lon = self.x.noeuds[identifiant]
            if not self.dans_emprise(lat, lon):
                continue
            carte["points"].append({"classe": classe, "lat": lat, "lon": lon,
                                    "attributs": self._attributs_carte(sorte, tags), "source": f"node/{identifiant}"})
            self.rapport.compter(f"carte : {classe}")
        for identifiant, (ids, tags) in self.x.chemins.items():
            sorte = tags.get("seamark:type", "")
            classe = CLASSES_CARTE.get(sorte)
            if classe is None or sorte in ("landmark",):
                continue
            points = self.plan_de(ids)
            if len(points) < 2:
                continue
            morceaux = decouper_ligne(points, self.rect) if not (ids[0] == ids[-1] and len(ids) >= 4) else []
            attributs = self._attributs_carte(sorte, tags)
            if ids[0] == ids[-1] and len(ids) >= 4:
                anneau = self._surface_dans_emprise(points[:-1])
                if anneau is None:
                    continue
                carte["surfaces"].append({"classe": classe, "anneaux": [self.wgs84(anneau)], "attributs": attributs,
                                          "source": f"way/{identifiant}"})
            else:
                for morceau in morceaux:
                    carte["lignes"].append({"classe": classe, "points": self.wgs84(morceau), "attributs": attributs,
                                            "source": f"way/{identifiant}"})
            self.rapport.compter(f"carte : {classe}")
        for identifiant, (membres, tags) in self.x.relations.items():
            sorte = tags.get("seamark:type", "")
            classe = CLASSES_CARTE.get(sorte)
            if classe is None or tags.get("type") != "multipolygon":
                continue
            exterieurs = [self.x.chemins[m["ref"]][0] for m in membres if m.get("type") == "way"
                          and m.get("role", "outer") in ("outer", "") and m["ref"] in self.x.chemins]
            for anneau_ids in raccorder_sans_sens(exterieurs):
                anneau = self._surface_dans_emprise(self.plan_de(anneau_ids[:-1]))
                if anneau is not None:
                    carte["surfaces"].append({"classe": classe, "anneaux": [self.wgs84(anneau)],
                                              "attributs": self._attributs_carte(sorte, tags),
                                              "source": f"relation/{identifiant}"})
                    self.rapport.compter(f"carte : {classe}")

    def _surface_dans_emprise(self, anneau: np.ndarray) -> np.ndarray | None:
        """Anneau découpé par l'emprise (Sutherland-Hodgman) ; None s'il en sort entièrement."""
        x0, y0, x1, y1 = self.rect
        sortie = [tuple(p) for p in anneau]
        for dedans, coupe in ((lambda p: p[0] >= x0, lambda p, q: (x0, p[1] + (q[1] - p[1]) * (x0 - p[0]) / (q[0] - p[0]))),
                              (lambda p: p[0] <= x1, lambda p, q: (x1, p[1] + (q[1] - p[1]) * (x1 - p[0]) / (q[0] - p[0]))),
                              (lambda p: p[1] >= y0, lambda p, q: (p[0] + (q[0] - p[0]) * (y0 - p[1]) / (q[1] - p[1]), y0)),
                              (lambda p: p[1] <= y1, lambda p, q: (p[0] + (q[0] - p[0]) * (y1 - p[1]) / (q[1] - p[1]), y1))):
            entree, sortie = sortie, []
            for k, q in enumerate(entree):
                p = entree[k - 1]
                if dedans(q):
                    if not dedans(p):
                        sortie.append(coupe(p, q))
                    sortie.append(q)
                elif dedans(p):
                    sortie.append(coupe(p, q))
            if not sortie:
                return None
        resultat = np.array(sortie, dtype=float)
        return resultat if len(resultat) >= 3 and abs(aire(resultat)) > 1.0 else None

    @staticmethod
    def _attributs_carte(sorte: str, tags: dict) -> dict:
        attributs = {}
        nom = tags.get("seamark:name") or tags.get("name")
        if sorte == "berth" and nom and not nom.lower().startswith("calais"):
            nom = f"Poste {nom}"
        elif sorte == "berth" and nom:
            nom = re.sub(r"^Calais,?\s*", "", nom)
            nom = nom if nom.lower().startswith("poste") else f"Poste {nom}"
        if nom:
            attributs["OBJNAM"] = nom
        informations = [tags[k] for k in ("seamark:information", "name") if tags.get(k) and tags[k] != nom]
        if informations:
            attributs["INFORM"] = "; ".join(informations)[:250]
        if sorte == "mooring":
            categorie = tags.get("seamark:mooring:category")
            attributs["CATMOR"] = {"dolphin": "1", "bollard": "3", "post": "5", "buoy": "7"}.get(categorie, "")
        if sorte == "restricted_area":
            restriction = tags.get("seamark:restricted_area:restriction", "")
            attributs["RESTRN"] = {"no_anchoring": "1", "restricted_anchoring": "2", "no_entry": "7",
                                   "no_dumping": "", "no_construction": ""}.get(restriction.split(";")[0], "")
        return {cle: valeur for cle, valeur in attributs.items() if valeur}
